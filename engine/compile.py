"""OpenCut 统一编译器：timeline.json -> 剪映草稿
用法：python3 engine/compile.py <timeline.json> [--name 草稿名]
格式说明见 engine/SCHEMA.md"""
import os, sys, json, uuid, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyJianYingDraft as d
from pyJianYingDraft import Timerange as TR
from paths import resolve, to_mac, DRAFTS
import audio_lib, tts, look, audio_prep
import caption_flow
import caption_effects
from native_titles import title_segment
import pack_presets as PK, jy_meta as JM
from pip import pip
import window_style
from window_art import presenter_segment

US = 1_000_000
CANVAS = {"9x16": (1080, 1920), "16x9": (1920, 1080), "3x4": (1080, 1440), "1x1": (1080, 1080)}
H2 = lambda h: tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
us = lambda sec: int(round(sec * US))
log = []

def free_name(name):
    n, i = name, 2
    while os.path.exists(os.path.join(DRAFTS, n)):
        n = f"{name}_v{i}"; i += 1
    return n

def place(W, H, vw, vh, win, fit="contain"):
    """把素材放进画布上的窗口 {x,y,w,h}（像素），返回 ClipSettings。win=None 表示铺满（剪映默认适应画布）。"""
    if not win:
        return d.ClipSettings()
    f = min(W / vw, H / vh); fw, fh = vw * f, vh * f
    s = max(win["w"] / fw, win["h"] / fh) if fit == "cover" else min(win["w"] / fw, win["h"] / fh)
    return d.ClipSettings(scale_x=s, scale_y=s,
                          transform_x=(win["x"] + win["w"] / 2 - W / 2) / (W / 2),
                          transform_y=(H / 2 - (win["y"] + win["h"] / 2)) / (H / 2))

def interp(kfs, t):
    """关键帧之间线性插值，返回 {scale, tx, ty}"""
    if t <= kfs[0]["t"]: return {k: kfs[0][k] for k in ("scale", "tx", "ty")}
    for a, b in zip(kfs, kfs[1:]):
        if a["t"] <= t <= b["t"]:
            r = (t - a["t"]) / max(b["t"] - a["t"], 1e-6)
            return {k: a[k] + (b[k] - a[k]) * r for k in ("scale", "tx", "ty")}
    return {k: kfs[-1][k] for k in ("scale", "tx", "ty")}

def camera_keyframes(cfg, W, H):
    """调用 motion/tools/camera.py：按圈注的目标框规划推近 / 平移 / 拉远。"""
    import subprocess, tempfile
    A = load_json(cfg["annotations"]); A = A.get("annotations", A) if isinstance(A.get("annotations"), dict) else A
    tmp = tempfile.mkdtemp(); fi, fo = tmp + "/ann.json", tmp + "/cam.json"
    json.dump(A, open(fi, "w", encoding="utf-8"), ensure_ascii=False)
    cmd = [sys.executable, resolve("motion/tools/camera.py"), fi, fo, "--canvas", f"{W}x{H}",
           "--max-zoom", str(cfg.get("max_zoom", 1.8)), "--min-zoom", str(cfg.get("min_zoom", 1.2)),
           "--fill", str(cfg.get("fill", 0.7))]
    subprocess.run(cmd, check=True, capture_output=True)
    return json.load(open(fo, encoding="utf-8"))["keyframes"]

def load_json(p):
    return json.load(open(resolve(p), encoding="utf-8"))

def plan_sfx(tl, tokens=None, events=None):
    """把时间线的音效落成带时刻的列表：显式 sfx（文案写的、转场音、版式进场音）+ sfx_auto 按规则自动补的
    （口播关键词、标题弹入、圈注）。compile 推剪映和低清预览混音共用这一份，保证预览听到的和成片一致。
    tokens 是剪辑后时间轴的逐字时间戳（关键词音效定位用）；events 是标题弹入时刻 [(t0, ...)]。"""
    sfx = [dict(x) for x in (tl.get("sfx") or [])]
    auto = tl.get("sfx_auto")
    import rhythm
    if not auto:
        return rhythm.timed_effects(tl,sfx)
    rules = load_json(auto.get("rules", "engine/presets/sfx_rules.json"))
    for k_ in ("min_gap", "same_sound_gap", "volume"):   # 包装预设的音效密度覆盖默认规则
        if auto.get(k_) is not None: rules[k_] = auto[k_]
    rules["events"] = dict(rules.get("events") or {}, **(auto.get("events") or {}))
    tokens = tokens or []
    cix = []   # 第几个字符 → 第几个字时间戳（英文字母、空格一个字时间戳里不止一个字符，直接拿字符位置当序号会错后一两秒）
    for k_, t_ in enumerate(tokens): cix += [k_] * len(t_.get("t") or "")
    text = "".join(t["t"] for t in tokens)
    cands = []
    for kw, snd in (rules.get("keywords") or {}).items():
        i = text.find(kw)
        while i >= 0:
            if i < len(cix): cands.append((tokens[cix[i]]["start"], 2, snd, f"口播「{kw}」"))
            i = text.find(kw, i + 1)
    if auto.get("annotations"):
        A = load_json(auto["annotations"]).get("annotations", [])
        if isinstance(A, dict): A = A.get("annotations", [])
        for a in A:
            key = "annotation_" + a.get("preset", "") if ("annotation_" + a.get("preset", "")) in rules["events"] else "annotation"
            cands.append((a["in"], 1, rules["events"][key], f"圈注「{a.get('label','')}」"))
    if auto.get("titles", True):
        for t0, _ in (events or []): cands.append((t0 + 0.1, 1, rules["events"]["title"], "标题弹入"))
    # 优先级高的先占位（口播关键词 > 画面事件），再按防吵规则过滤
    cands.sort(key=lambda c: (-c[1], c[0])); kept = []
    skip = [tuple(x) for x in auto.get("skip") or []]   # 12-17 剪辑设计：留素句 / 重点句的区间 [起, 止] 里不自动响
    for t0, pr, snd, why in cands:
        if any(a - 0.2 <= t0 <= b for a, b in skip): continue
        if any(abs(t0 - k[0]) < rules["min_gap"] for k in kept): continue
        if any(k[2] == snd and abs(t0 - k[0]) < rules["same_sound_gap"] for k in kept): continue
        kept.append((t0, pr, snd, why))
    for t0, pr, snd, why in kept:
        sfx.append({"sound": snd, "at": t0, "volume": rules["volume"], "why": why})
    return rhythm.timed_effects(tl,sfx)


def compile_timeline(tl, name=None):
    W, H = CANVAS[tl.get("canvas", "9x16")]
    name = free_name(name or tl["name"])
    s = d.DraftFolder(DRAFTS).create_draft(name, W, H, fps=tl.get("fps", 30))
    T = {}
    def track(kind, label):
        if label not in T:
            s.append_track(d.TrackSpec(getattr(d.TrackType, kind), label)); T[label] = label
        return label

    # ---------- 时长 ----------
    narr_mat = None; speech = []; tokens = []
    nar = tl.get("narration") or {}
    if nar.get("tts"):
        t = nar["tts"]
        try:
            r = tts.synthesize(t["text"], t.get("voice", ""), resolve(t.get("out", "_work/tts_out.mp3")), t.get("provider", "minimax"))
            nar = dict(nar, src=r["audio"])
        except tts.NotConfigured as e:
            log.append(f"⚠ 配音跳过：{e}")
    if nar.get("src"):
        narr_mat = d.AudioMaterial(audio_prep.prepare(resolve(nar["src"]), nar.get("prep")))
    if nar.get("transcript"):
        tr = load_json(nar["transcript"])
        speech = [(g["start"], g["end"]) for g in tr["segments"]]
        tokens = [t for g in tr["segments"] for t in g.get("tokens", [])]
        if tokens:  # 用逐字时间戳算说话区间（字间隔 > 0.6 秒视为停顿）
            speech = []
            for t in tokens:
                if speech and t["start"] - speech[-1][1] <= 0.6: speech[-1][1] = t["start"] + 0.3
                else: speech.append([t["start"], t["start"] + 0.3])

    rec = tl.get("recording"); segs = None; rec_mat = None
    if rec:
        rec_mat = d.VideoMaterial(resolve(rec["src"]))
        if rec.get("aligned"):
            segs = load_json(rec["aligned"])["segments"]
        elif rec.get("cuts"):
            segs = [dict({"speed": 1.0}, **c) for c in rec["cuts"]]
        else:
            segs = [{"src_start": 0, "src_end": rec_mat.duration / US, "speed": 1.0}]
        if rec.get("camera") and any(abs(g["speed"] - 1) > 1e-3 for g in segs):
            import bake  # 放大聚焦 + 变速：先渲染成原速单段，避免剪映关键帧时间错位
            looks_ = [g.get("look") for g in segs]
            rec_mat = d.VideoMaterial(bake.bake_speed(resolve(rec["src"]), segs))
            segs = [{"src_start": 0, "src_end": rec_mat.duration / US, "speed": 1.0, "look": looks_[0]}]
            log.append("录屏：已预渲染变速（放大聚焦需要）")
    arolls = tl.get("aroll") or []
    if isinstance(arolls, dict): arolls = [arolls]
    for b in arolls:
        b["_mat"] = d.VideoMaterial(resolve(b["src"]))
        if b.get("roughcut"): b["cuts"] = load_json(b["roughcut"])["cuts"]   # motion/tools/roughcut.py 的结果
        b["_cuts"] = b.get("cuts") or [{"src_start": 0, "src_end": b["_mat"].duration / US}]
        b.setdefault("audio_prep", {"denoise": "light", "loudnorm": -16})  # 口播声音默认处理（测试 15 认可）
    total = tl.get("duration")
    if total is None:
        cands = []
        for b in arolls:
            cands.append(b.get("start", 0) + sum((c["src_end"] - c["src_start"]) / c.get("speed", 1.0) for c in b["_cuts"]))
        if segs: cands.append(rec.get("start", 0) + sum((min(g["src_end"] * US, rec_mat.duration) - g["src_start"] * US) / g["speed"] for g in segs) / US)
        if narr_mat: cands.append(narr_mat.duration / US)
        for bl in tl.get("broll", []): pass
        if tl.get("broll"):
            cands.append(sum(min(d.VideoMaterial(resolve(b["src"])).duration / US, b.get("dur", 1e9)) for b in tl["broll"]))
        total = max(cands) if cands else 10
    TOTAL = us(total)

    # ---------- 背景 / 装饰框 ----------
    bg = tl.get("background")
    if bg:
        tk = track("video", "背景"); t0 = 0
        if bg.get("intro"):
            im = d.VideoMaterial(resolve(bg["intro"])); t0 = min(im.duration, TOTAL)
            s.add_segment(d.VideoSegment(im, TR(0, t0), volume=0), tk)
        if bg.get("still") and t0 < TOTAL:
            s.add_segment(d.VideoSegment(resolve(bg["still"]), TR(t0, TOTAL - t0)), tk)
        elif bg.get("loop") and t0 < TOTAL:
            lm = d.VideoMaterial(resolve(bg["loop"]))
            cur_bg = t0
            while cur_bg < TOTAL:
                du = min(lm.duration, TOTAL - cur_bg)
                if du <= 0:
                    break
                s.add_segment(d.VideoSegment(lm, TR(cur_bg, du), source_timerange=TR(0, du), volume=0), tk)
                cur_bg += du

    # ---------- B-roll 序列（motion 版式等全屏片段，按顺序排） ----------
    cur_b = 0
    for bi, bl in enumerate(tl.get("broll", [])):
        m = d.VideoMaterial(resolve(bl["src"])); st = us(bl["start"]) if "start" in bl else cur_b
        du = min(m.duration, us(bl["dur"]) if "dur" in bl else m.duration)
        seg = d.VideoSegment(m, TR(st, du), volume=0, clip_settings=place(W, H, m.width, m.height, bl.get("window")))
        if bl.get("transition") and bi > 0: pass
        s.add_segment(seg, track("video", "B-roll")); cur_b = st + du
    if tl.get("broll") and tl.get("duration") is None and cur_b / US > total:
        log.append(f"B-roll 总长 {cur_b/US:.1f}s")

    used_transitions = set()
    deferred_pip = []
    window_assets = os.path.join(DRAFTS,name,"Resources","presenter")
    # ---------- 口播（A-roll）：剪辑点 + 画面处理 + 声音预处理 ----------
    # 录屏即口播：aroll 是讲解录屏（look 为空、可带 fill/window），cuts 可带 speed（操作空隙加速），
    # pip_src 是同步录的摄像头文件，按同样的剪辑点做成小窗。
    for b in arolls:
        m = b["_mat"]; tk = track("video", b.get("track", "口播")); cur = us(b.get("start", 0))
        asrc = audio_prep.prepare(resolve(b["src"]), b["audio_prep"]) if b.get("audio_prep") else None
        amat = d.AudioMaterial(asrc) if asrc else None
        pm = d.VideoMaterial(resolve(b["pip_src"])) if b.get("pip_src") else m
        presenter_runs = window_style.runs(b.get("pip") or {},b.get("pip_spans",[]))
        pip_dt = us(b.get("pip_offset", 0))   # 摄像头相对录屏的时间差（秒，摄像头晚开始为正）
        # 包装预设的章节转场 + 出镜运镜（camera_spans）：边界落在某段中间时切开，转场和缩放才准确落点
        cuts_, t_ = [], b.get("start", 0)
        cams = b.get("camera_spans") or []
        camera_edges = {float(x[k]) for x in cams for k in ("start","end") if x.get(k) is not None}
        split_pts = sorted(camera_edges | {x["at"] for x in tl.get("transitions", [])})
        for c in b["_cuts"]:
            sp_ = c.get("speed", 1.0); d_ = (c["src_end"] - c["src_start"]) / sp_; a_ = c["src_start"]
            for at in split_pts:
                guard = 1 / tl.get("fps", 30) if at in camera_edges else .3
                if t_ + guard < at < t_ + d_ - guard:
                    mid = a_ + (at - t_) * sp_; cuts_.append(dict(c, src_start=a_, src_end=mid)); d_ -= at - t_; t_ = at; a_ = mid
            cuts_.append(dict(c, src_start=a_)); t_ += d_
        for c in cuts_:
            sp = c.get("speed", 1.0)
            ss = us(c["src_start"]); sdur = min(us(c["src_end"]), m.duration) - ss
            dur = round(sdur / sp)
            if "cut_end" in b and len(cuts_) == 1:
                # Quantize absolute boundaries together so repeated cuts stay contiguous.
                dur = us(b["cut_end"]) - cur
                if dur <= 0 or sdur <= 0:
                    raise ValueError("画面区间不足，请检查原片")
                sp = sdur / dur
            if dur <= 0: continue
            cs = place(W, H, m.width, m.height, b.get("window"), b.get("fit", "contain"))
            if b.get("hide_video"):
                cs.alpha = 0.0
            mid_t = (cur + dur / 2) / US
            cam_sp = next((x for x in cams if float(x["start"]) <= mid_t <= float(x["end"])), None)
            if cam_sp and cam_sp.get("mode") == "punch_in":
                sc_ = float(cam_sp.get("scale", 1.15))
                cs.scale_x = round((cs.scale_x or 1.0) * sc_, 4)
                cs.scale_y = round((cs.scale_y or 1.0) * sc_, 4)
                log.append(f"  运镜 {cur/US:.1f}s：硬切放大 {sc_:.2f}x")
            seg = d.VideoSegment(m, TR(cur, dur), source_timerange=TR(ss, sdur), speed=sp,
                                 volume=0 if amat else b.get("volume", 1.0),
                                 clip_settings=cs)
            if cam_sp and cam_sp.get("mode") in ("push_in", "pull_out"):
                cm_ = cam_sp["mode"]
                span_d = max(0.05, float(cam_sp["end"]) - float(cam_sp["start"]))
                p0 = max(0.0, min(1.0, (cur / US - float(cam_sp["start"])) / span_d))
                p1 = max(0.0, min(1.0, ((cur + dur) / US - float(cam_sp["start"])) / span_d))
                base_s = cs.scale_x or 1.0
                f_s = float(cam_sp.get("from", 1.0 if cm_ == "push_in" else 1.12))
                t_s = float(cam_sp.get("to", 1.12 if cm_ == "push_in" else 1.0))
                s0 = round(base_s * (f_s + (t_s - f_s) * p0), 4)
                s1 = round(base_s * (f_s + (t_s - f_s) * p1), 4)
                seg.add_keyframe(d.KeyframeProperty.uniform_scale, 0, s0)
                seg.add_keyframe(d.KeyframeProperty.uniform_scale, dur, s1)
                log.append(f"  运镜 {cur/US:.1f}s：{'缓推' if cm_ == 'push_in' else '缓拉'} {s0:.2f}x→{s1:.2f}x")
            done = look.apply(seg, c.get("look", b.get("look", {"preset": "口播·常用"})))  # 不写 look 时默认用常用美颜
            if done: log.append(f"  口播 {cur/US:.1f}s：" + "、".join(done))
            fill = b.get("fill")
            if fill == "blur": seg.add_background_filling("blur", b.get("blur", 0.375))
            elif fill: seg.add_background_filling("color", color=fill if len(fill) == 9 else fill + "FF")
            for tr_ in tl.get("transitions", []):   # 包装预设：章节切换处加转场（加在前一段上）
                if (seg.transition is None and tr_["name"] not in used_transitions
                        and abs((cur + dur) / US - tr_["at"]) < 0.31):
                    try: JM.transition(seg, tr_["name"], tr_.get("dur")); used_transitions.add(tr_["name"]); log.append(f"  转场 {tr_['at']:.1f}s {tr_['name']}")
                    except Exception as e: log.append(f"转场跳过 {tr_['name']}：{e}")
            s.add_segment(seg, tk)
            if amat:
                # 声音轨常比画面短一点（录制时音轨先停 / 预处理后时长略变）：截到声音实际长度，别越界
                asdur = min(ss + sdur, amat.duration) - ss
                while asdur > 0 and round(asdur / sp) > dur: asdur -= 1
                if asdur > 0:
                    s.add_segment(d.AudioSegment(amat, TR(cur, round(asdur / sp)), source_timerange=TR(ss, asdur), speed=sp,
                                                 volume=b.get("volume", 1.0)), track("audio", "口播声音"))
            # 小窗：在指定时段把同一段口播（或同步的摄像头）缩成小窗
            for a0,a1,ppx in presenter_runs:
                t0, t1 = max(us(a0), cur), min(us(a1), cur + dur)
                if t1 - t0 < 33333: continue
                pss = ss + int((t0 - cur) * sp) - (pip_dt if b.get("pip_src") else 0)
                if pss < 0:   # 摄像头比录屏晚开：从摄像头开头对齐的位置开始
                    t0 += int(-pss / sp); pss = 0
                pdur = min(int((t1 - t0) * sp), pm.duration - pss)   # 摄像头先停：小窗到此为止
                while pdur > 0 and round(pdur / sp) > t1 - t0: pdur -= 1
                if pdur < 33333: continue
                ps,rim = presenter_segment(pm,ppx,(W,H),TR(pss,pdur),TR(t0,round(pdur/sp)),
                                       a0,a1,window_assets,sp)
                look.apply(ps, b.get("pip_look", c.get("look", b.get("look", {"preset": "口播·常用"}))))
                deferred_pip.append((ps,rim))
            cur += dur

    # ---------- 录屏（分段变速） ----------
    rec_cs = lambda: d.ClipSettings()
    cam = []
    if rec and rec.get("camera"):
        cam = camera_keyframes(rec["camera"], W, H)
        log.append(f"放大聚焦：{len(cam)} 个关键帧，时基={rec['camera'].get('time_base', 'timeline')}")
    def apply_cam(seg, S, D, sp, base):
        """把画面时间上的镜头关键帧写进片段；base=source 时按素材时间（×变速倍率）写。"""
        if not cam: return
        pts = [k for k in cam if S < us(k["t"]) < S + D]
        edge = [dict(interp(cam, S / US), t=S / US), dict(interp(cam, (S + D) / US), t=(S + D) / US)]
        for k in [edge[0]] + pts + [edge[1]]:
            off = int(round((us(k["t"]) - S) * (sp if base == "source" else 1)))
            off = min(off, int(D * (sp if base == "source" else 1)))
            seg.add_keyframe(d.KeyframeProperty.uniform_scale, off, k["scale"])
            seg.add_keyframe(d.KeyframeProperty.position_x, off, k["tx"])
            seg.add_keyframe(d.KeyframeProperty.position_y, off, k["ty"])
    if rec:
        win = rec.get("window")
        rec_cs = lambda: place(W, H, rec_mat.width, rec_mat.height, win)
        tk = track("video", "录屏"); cur = us(rec.get("start", 0))
        for g in segs:
            ss = us(g["src_start"]); se = min(us(g["src_end"]), rec_mat.duration)
            dur = int(round((se - ss) / g["speed"]))
            if cur + dur > TOTAL: dur = TOTAL - cur
            if dur <= 0: break
            seg = d.VideoSegment(rec_mat, TR(cur, dur), source_timerange=TR(ss, int(dur * g["speed"])),
                                 speed=g["speed"], volume=rec.get("volume", 0), clip_settings=rec_cs())
            done = look.apply(seg, g.get("look", rec.get("look")))
            if done: log.append(f"  录屏 {cur/US:.1f}s：" + "、".join(done))
            # 黑边默认用模糊背景；"fill": false 关闭；只在没有装饰框背景时生效
            fill = rec.get("fill", "blur" if not bg and not rec.get("window") else None)
            if isinstance(fill, list): fill = fill[min(len(fill) - 1, segs.index(g))]
            if fill == "blur": seg.add_background_filling("blur", rec.get("blur", 0.375))
            elif fill: seg.add_background_filling("color", color=fill if len(fill) == 9 else fill + "FF")
            apply_cam(seg, cur, dur, g["speed"], rec.get("camera", {}).get("time_base", "timeline"))
            s.add_segment(seg, tk)
            cur += dur
        log.append(f"录屏：{len(segs)} 段")

    # ---------- 叠加（圈注、motion B-roll） ----------
    for i, ov in enumerate(tl.get("overlays", [])):
        tk = track("video", ov.get("track", f"叠加{i+1}"))
        m = d.VideoMaterial(resolve(ov["src"]))
        st = us(ov.get("start", 0)); so = us(ov.get("source_start", 0))
        du = min(m.duration - so, us(ov["end"]) - st if "end" in ov else m.duration, TOTAL - st)
        if du <= 0: continue
        if ov.get("presenter"):
            seg,rim = presenter_segment(m,ov["presenter"],(W,H),TR(so,du),TR(st,du),
                                    st/US,(st+du)/US,window_assets)
            if rim is not None:
                s.add_segment(rim,track("video","小窗素材装饰"))
            s.add_segment(seg,tk)
            continue
        cs = rec_cs() if ov.get("fit") == "recording" else place(W, H, m.width, m.height, ov.get("window"), ov.get("fit", "contain"))
        seg = d.VideoSegment(m, TR(st, du), source_timerange=TR(so, du) if so else None, volume=0, clip_settings=cs)
        if ov.get("fit") == "recording" and cam: apply_cam(seg, st, du, 1.0, "timeline")
        bl = ov.get("blend", "normal")
        if bl == "multiply": seg.set_mix_mode(d.MixModeType.正片叠底)
        elif bl == "screen": seg.set_mix_mode(d.MixModeType.滤色)
        elif bl == "chroma": seg.add_chroma(ov.get("key", "#00FF00FF"), intensity=50, edge_smooth=10, spill=50)
        PK.overlay_anim(seg, ov)
        s.add_segment(seg, tk)

    # Each independent sound can bridge picture cuts without changing the source video.
    for audio in tl.get("location_audio", []):
        source = d.AudioMaterial(resolve(audio["src"]))
        start = us(audio["start"])
        length = min(us(audio["end"])-start, source.duration, TOTAL-start)
        if length>0:
            s.add_segment(d.AudioSegment(source,TR(start,length),volume=audio["volume"]),
                          track("audio",audio["track"]))

    # ---------- 口播小窗 ----------
    for ps,rim in deferred_pip:
        if rim is not None:
            s.add_segment(rim,track("video","小窗装饰"))
        s.add_segment(ps,track("video","口播小窗"))
    p = tl.get("pip")
    if p:
        tk = track("video", "口播小窗"); m = d.VideoMaterial(resolve(p["src"]))
        seg = d.VideoSegment(m, TR(0, min(TOTAL, m.duration)), volume=p.get("volume", 0))
        pip(seg, (W, H), (m.width, m.height), p.get("corner", "br"), p.get("shape", "circle"),
            size_px=p.get("size_px", 300), margin_px=p.get("margin_px", 60), face_dy=p.get("face_dy", 0))
        look.apply(seg, p.get("look"))
        s.add_segment(seg, tk)

    # ---------- 标题（剪映原生文字：预设 / 花字 / 气泡） ----------
    events = []
    for t in tl.get("titles", []):
        tk = track("text", "关键词" if t.get("kw") else "标题")
        st = us(t.get("start", 0)); en = us(t["end"]) if "end" in t else TOTAL
        seg = title_segment(t["text"], TR(st, en - st), t.get("preset", "撞色描边"), t.get("y", 265), (W, H),settings=t)
        PK.style_title(seg, t, (W, H))
        s.add_segment(seg, tk)
        if not t.get("kw"):
            events.append((t.get("start", 0), "title"))

    # ---------- 画面特效（剪映人物 / 画面特效，按时间段放在特效轨上：人物白边描边等） ----------
    for fx in tl.get("effects", []):
        nm = fx["name"]
        st_, en_ = us(fx["start"]), min(us(fx["end"]), TOTAL)
        if en_ - st_ < 200000: continue
        try:
            sg = JM.effect_segment(nm, TR(st_, en_ - st_), fx.get("params"))
            JM.put_effect(s, sg, track("effect", fx.get("track", "人物特效")))
            log.append(f"  特效 {fx['start']:.1f}s {nm}（{fx.get('why', '手动')}）")
            if getattr(sg, "not_cached", False):
                log.append(f"⚠ 人物特效「{nm}」还没在剪映里下载过，草稿里会显示不完整：在剪映「特效 → 人物特效」里点一下它（下载完成），再重新推送草稿")
        except Exception as e:
            log.append(f"特效跳过「{nm}」：{e}")

    # ---------- 贴纸（剪映贴纸库：导演稿手写 + 按口播关键词自动贴） ----------
    cix = []   # 第几个字符 → 第几个字时间戳：英文字母、空格这种一个字时间戳里不止一个字符，直接拿字符位置当序号会错后一两秒（12-17）
    for k_, t_ in enumerate(tokens): cix += [k_] * len(t_["t"])
    stk = list(tl.get("stickers", []))
    sa = tl.get("sticker_auto") or {}
    SR = None
    if stk or sa.get("density") not in (None, "off"):
        SR = load_json(sa.get("rules", "engine/presets/sticker_rules.json"))
    if SR and sa.get("density") not in (None, "off") and tokens:
        cfg = SR["density"].get(sa["density"]) or SR["density"]["low"]; fl = sa.get("flavor", "手绘")
        skip = [tuple(x) for x in sa.get("skip", [])]
        text = "".join(t["t"] for t in tokens); cands = []
        for c in SR["categories"]:
            for kw in c["kw"]:
                i = text.find(kw)
                while i >= 0:
                    if i < len(cix): cands.append((tokens[cix[i]]["start"], c["pick"].get(fl) or c["pick"]["手绘"], c.get("pos", "tr"), f"口播「{kw}」"))
                    i = text.find(kw, i + len(kw))
        cands.sort(); kept = [x["at"] for x in stk]; used = {}
        import rhythm
        for t0, nm, pos, why in cands:
            if any(a - 0.2 <= t0 <= b for a, b in skip): continue
            t0=rhythm.sticker_at(tl.get("rhythm"),t0,skip)
            if any(a - 0.2 <= t0 <= b for a, b in skip): continue
            if any(abs(t0 - k) < cfg["min_gap"] for k in kept): continue
            if sum(1 for k in kept if abs(t0 - k) < 30) >= cfg["max_per_min"] / 2: continue
            if used.get(nm, -99) > t0 - 30: continue   # 同一张贴纸 30 秒内不重复
            kept.append(t0); used[nm] = t0; stk.append({"name": nm, "at": round(t0, 2), "pos": pos, "why": why})
    if stk and SR:
        from presenter_clearance import sticker as safe_sticker
        tk = track("sticker", "贴纸"); P_ = SR["positions"]
        last_end = -1
        for x in sorted(stk, key=lambda x: x["at"]):
            du = x.get("dur", SR["dur"]); st_ = max(x["at"], last_end + 0.05)
            if us(st_) >= TOTAL: continue
            du = min(du, TOTAL / US - st_)
            if du < 0.4: continue
            placement = safe_sticker(tl,st_,st_+du,P_.get(x.get("pos","tr"),P_["tr"]),x.get("scale",SR["scale"]))
            if not placement:
                log.append(f"贴纸 {x['name']} 无安全位置，已跳过")
                continue
            px,py,sc_ = placement
            try:
                seg = JM.sticker(x["name"], st_, du, d.ClipSettings(transform_x=px, transform_y=py, scale_x=sc_, scale_y=sc_))
                s.add_segment(seg, tk); last_end = st_ + du
                log.append(f"  贴纸 {st_:.1f}s {x['name']}（{x.get('why', '手动')}）")
            except Exception as e:
                log.append(f"贴纸跳过 {x['name']}：{e}")

    # ---------- 说明文字（测试 / 提示用） ----------
    for lb in tl.get("labels", []):
        tk = track("text", "说明"); st = us(lb["start"]); du = us(lb["end"]) - st
        s.add_segment(d.TextSegment(lb["text"], TR(st, du), font=d.FontType["新青年体"],
            style=d.TextStyle(size=lb.get("size", 10), color=H2(lb.get("color", "#2B2622")), align=1),
            border=d.TextBorder(color=(1, 1, 1), width=40),
            clip_settings=d.ClipSettings(transform_y=(H / 2 - lb.get("y", 200)) / (H / 2))), tk)

    # ---------- 字幕 ----------
    cap = tl.get("captions")
    if cap:
        tk = track("text", "字幕"); n = 0
        items = load_json(cap["src"])["captions"]
        y = cap.get("y", H - 160 if W > H else 1330)
        for c in items:
            st = us(c["start"]); du = max(us(c["end"]) - st, 1)
            if st >= TOTAL: continue
            du = min(du, TOTAL - st)
            # 字体 / 描边 / 底色 / 重点词颜色 / 入场动画来自包装预设；karaoke = 逐字点亮（对标拆解 dbs4 M15）
            try: seg = PK.caption_segment(c["text"], TR(st, du), dict(caption_effects.for_segment(cap,c), y=y), (W, H), caption_flow.keywords_for(cap, c))
            except Exception as e:
                log.append(f"字幕样式跳过「{c['text']}」：{e}")
                seg = d.TextSegment(c["text"], TR(st, du), style=d.TextStyle(size=cap.get("size", 9), color=H2(cap.get("color", "#2B2622")), bold=True, align=1),
                                    border=d.TextBorder(color=H2(cap.get("border", "#FFFFFF")), width=30), clip_settings=d.ClipSettings(transform_y=(H / 2 - y) / (H / 2)))
            try: s.add_segment(seg, tk); n += 1
            except Exception as e: log.append(f"字幕跳过「{c['text']}」：{e}")
        log.append(f"字幕：{n} 条" + ("（卡拉OK 逐字点亮）" if cap.get("karaoke") else ""))

    # ---------- 译文字幕（双语第二字幕轨） ----------
    cap_bi = tl.get("captions_bi")
    if cap_bi:
        tk = track("text", "译文字幕"); n_bi = 0
        items_bi = load_json(cap_bi["src"])["captions"]
        y_bi = cap_bi.get("y", (H - 100 if W > H else 1410))
        for c in items_bi:
            txt_bi = (c.get("text") or "").strip()
            if not txt_bi: continue
            st = us(c["start"]); du = max(us(c["end"]) - st, 1)
            if st >= TOTAL: continue
            du = min(du, TOTAL - st)
            try: seg = PK.caption_segment(txt_bi, TR(st, du), dict(caption_effects.for_segment(cap_bi,c), y=y_bi), (W, H), [])
            except Exception as e:
                log.append(f"译文字幕样式跳过「{txt_bi}」：{e}")
                seg = d.TextSegment(txt_bi, TR(st, du), style=d.TextStyle(size=cap_bi.get("size", 7), color=H2(cap_bi.get("color", "#FFFFFF")), bold=False, align=1),
                                    border=d.TextBorder(color=H2(cap_bi.get("border", "#000000")), width=25), clip_settings=d.ClipSettings(transform_y=(H / 2 - y_bi) / (H / 2)))
            try: s.add_segment(seg, tk); n_bi += 1
            except Exception as e: log.append(f"译文字幕跳过「{txt_bi}」：{e}")
        log.append(f"译文字幕：{n_bi} 条")

    # ---------- 讲解 / 配音 ----------
    if narr_mat:
        tk = track("audio", "讲解")
        s.add_segment(d.AudioSegment(narr_mat, TR(0, min(TOTAL, narr_mat.duration)), volume=nar.get("volume", 1.0)), tk)

    # ---------- 背景音乐（剪映音乐库，说话时自动压低） ----------
    bgm = tl.get("bgm")
    if bgm:
        tk = track("audio", "背景音乐")
        m = audio_lib.material(bgm["music"], "music")
        lo, hi = bgm.get("volume", 0.3), bgm.get("gap_volume", bgm.get("volume", 0.3) * 1.8)
        gap = bgm.get("gap_min", 1.5)
        cur = 0; pieces = []
        if m.duration <= 0:
            raise ValueError("配乐文件时长无效")
        while cur < TOTAL:
            offset = us(bgm.get("offset",0)) % m.duration if not cur else 0
            du = min(m.duration-offset, TOTAL-cur)
            seg = d.AudioSegment(m, TR(cur,du), source_timerange=TR(offset,du), volume=1.0)
            pieces.append((cur,du,seg))
            cur += du
        # 讲解的停顿 ≥ gap 秒时，音乐抬起来
        gaps = []; prev = 0
        for a, b in speech + [(total, total)]:
            if a - prev >= gap: gaps.append((prev, a))
            prev = max(prev, b)
        quiet = (tl.get("edit") or {}).get("quiet")   # 12-17 剪辑设计：重点句前的静音 [起, 止]，音乐先收到 qv、第一个字落定时回来
        qv = lo * (tl.get("edit") or {}).get("quiet_volume", 0.35)
        for st, du, seg in pieces:
            kfs = []   # 关键帧先收集、按时间排好再写（留拍的点和停顿抬升的点可能交错）
            def kf(sec, v):
                off = us(sec) - st
                if 0 <= off <= du: kfs.append((off, v))
            kf(st / US, lo if speech else hi)
            for a, b in gaps:
                if quiet and abs(b - quiet[1]) < 0.3: continue   # 和留拍重叠的停顿不抬音乐
                kf(a + 0.3, lo); kf(a + 0.8, hi); kf(b - 0.5, hi); kf(b - 0.1, lo)
            if quiet:
                kf(quiet[0] - 0.1, lo); kf(quiet[0], qv); kf(quiet[1] - 0.05, qv); kf(quiet[1], lo)
            kf((st + du) / US, lo if speech else hi)
            for off, v in sorted(kfs): seg.add_keyframe(off, v)
        fi, fo = bgm.get("fade_in", 500000), bgm.get("fade_out", 1500000)
        if len(pieces) == 1: pieces[0][2].add_fade(fi, fo)
        else: pieces[0][2].add_fade(fi, 0); pieces[-1][2].add_fade(0, fo)
        for _, _, seg in pieces: s.add_segment(seg, tk)
        log.append(f"背景音乐：{m.material_name}，说话时 {lo}，停顿时 {hi}（停顿 {len(gaps)} 处）"
                   + (f"；重点句前 {quiet[0]}–{quiet[1]} 秒先收到 {qv:.2f}" if quiet else ""))

    # ---------- 音效（手动 + 自动） ----------
    sfx = plan_sfx(tl, tokens, events)
    if sfx:
        tk = track("audio", "音效")
        for x in sorted(sfx, key=lambda x: x["at"]):
            try: m = audio_lib.material(x["sound"], "sound")
            except Exception as e: log.append(f"音效跳过 {x['sound']}：{e}"); continue
            st = us(x["at"])
            if st >= TOTAL: continue
            du = min(m.duration, TOTAL - st, us(x.get("max_len", 2.5)))
            try:
                s.add_segment(d.AudioSegment(m, TR(st, du), volume=x.get("volume", 0.8)), tk)
                log.append(f"  音效 {x['at']:.2f}s {x['sound']}（{x.get('why','手动')}）")
            except Exception as e:
                log.append(f"音效跳过 {x['sound']}@{x['at']}：{e}")

    if any(b.get("pip_spans") for b in arolls) or any(ov.get("presenter") for ov in tl.get("overlays",[])):
        import window_timing
        window_timing.check(tl,json.loads(s.dumps()))
    # Keep draft references readable for version cleanup after Jianying takes ownership.
    refs = [os.path.basename(o["src"]) for o in tl.get("overlays",[])
            if "motion_versions" in os.path.normpath(o["src"]).split(os.sep)]
    resources = os.path.join(DRAFTS,name,"Resources")
    os.makedirs(resources,exist_ok=True)
    with open(os.path.join(resources,"onedraft-motion.json"),"w",encoding="utf-8") as registry:
        json.dump(refs,registry)
    s.save()
    n = look.patch_draft(os.path.join(DRAFTS, name, "draft_content.json"))
    if n: log.append(f"美颜素材：{n} 条")
    fix_paths(name)
    return name

def fix_paths(name):
    root = os.path.join(DRAFTS, name)
    fn = os.path.join(root, "draft_content.json")
    c = open(fn, encoding="utf-8").read(); open(fn, "w", encoding="utf-8").write(to_mac(c))
    mf = os.path.join(root, "draft_meta_info.json"); m = json.load(open(mf, encoding="utf-8"))
    macR = to_mac(DRAFTS)
    m.update(draft_fold_path=macR + "/" + name, draft_name=name, draft_root_path=macR, draft_id=str(uuid.uuid4()).upper())
    now = int(time.time() * 1e6); m["tm_draft_create"] = now; m["tm_draft_modified"] = now
    json.dump(m, open(mf, "w", encoding="utf-8"), ensure_ascii=False)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("timeline"); ap.add_argument("--name")
    a = ap.parse_args()
    tl = json.load(open(a.timeline, encoding="utf-8"))
    n = compile_timeline(tl, a.name)
    print("草稿：", n); print("\n".join(log))
