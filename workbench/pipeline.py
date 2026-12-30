"""剪辑工作台 · 流水线：项目文件夹里的口播 + 录屏 + 文案 → 剪映草稿。
每个阶段的产物都写在 projects/<id>/work/ 下，状态写在 status.json，工作台网页轮询显示。
阶段：转写 → 粗剪 → 字幕 → 对齐文案 → 渲染版式 → 生成时间线 → 预览 →（确认后）推送剪映
"""
import copy, difflib, hashlib, json, os, re, shutil, subprocess, sys, threading, time, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

ROOT = OP.CODE_ROOT   # 程序根目录（只读资源：engine/、motion/）
sys.path.insert(0, str(ROOT / "engine"))
from shot_plan import layout_runs, shot_data
import track_plan as TP
import track_engine as TE
import track_switches as switches
import delivery_guard as delivery
import caption_flow
import caption_effects
import window_style
import chapter_policy
import outro_timing

PY = sys.executable
TOOLS = ROOT / "motion" / "tools"
PROJECTS = OP.PROJECTS   # 用户数据目录下的 projects/（源码运行 = 仓库根目录；.app = ~/Documents/OneDraft）
CANVAS = {"9x16": (1080, 1920), "16x9": (1920, 1080), "3x4": (1080, 1440), "1x1": (1080, 1080)}

STAGES = [
    ("transcribe", "转写口播"),
    ("plan", "AI 剪辑方案"),   # 12-15 成片重剪：从转写挑保留区间、生成剪切（只对 mode=rework 生效，其他项目自动跳过）
    ("roughcut", "粗剪"),
    ("captions", "字幕"),
    ("align", "对齐文案"),
    ("layouts", "渲染版式"),
    ("broll", "配素材"),
    ("timeline", "生成时间线"),
    ("preview", "合成预览"),
    ("push", "推送剪映"),
]
AUTO = [s for s, _ in STAGES if s != "push"]          # 一键剪辑：到预览为止，推送由作者确认

_running = {}      # pid -> thread
_queued = set()    # 等待空位的项目
_lock = threading.Lock()
try:
    MAX_PAR = int(json.loads((ROOT / "workbench" / "config.json").read_text(encoding="utf-8")).get("max_parallel", 2))
except Exception:
    MAX_PAR = 2
_slots = threading.Semaphore(MAX_PAR)   # 同时最多跑几个项目（转写、渲染都吃 CPU）


# ---------------- 项目读写 ----------------
def pdir(pid): return PROJECTS / pid
def load(pid): return json.load(open(pdir(pid) / "project.json", encoding="utf-8"))
def save(pid, p): json.dump(p, open(pdir(pid) / "project.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def jload(f, default=None):
    try: return json.loads(Path(f).read_text(encoding="utf-8"))
    except Exception: return default
def jsave(f, o):
    Path(f).parent.mkdir(parents=True, exist_ok=True)
    json.dump(o, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def status(pid):
    st = jload(pdir(pid) / "status.json", None) or {}
    st.setdefault("stages", {}); st.setdefault("log", [])
    for s, name in STAGES:
        st["stages"].setdefault(s, {"state": "todo"})
        st["stages"][s]["name"] = name
    st["running"] = pid in _running and _running[pid].is_alive()
    st["queued"] = pid in _queued
    st["order"] = [s for s, _ in STAGES]
    return st


def _log(pid, st, msg):
    st["log"].append(f"{time.strftime('%H:%M:%S')}  {msg}")
    st["log"] = st["log"][-300:]
    jsave(pdir(pid) / "status.json", st)


def create(title, aspect="9x16", style="", script_src=None, mode="talking", video_type="auto"):
    import director
    director.options({"video_type":video_type})
    sc = {}
    PROJECTS.mkdir(exist_ok=True)
    pid = time.strftime("%m%d-") + re.sub(r"[^\w一-鿿-]+", "", title)[:24]
    base, k = pid, 2
    while pdir(pid).exists(): pid = f"{base}-{k}"; k += 1
    (pdir(pid) / "raw").mkdir(parents=True)
    (pdir(pid) / "work").mkdir()
    p = {"id": pid, "title": title, "aspect": aspect, "style": style or "handdrawn-notes", "style_custom": bool(style), "mode": mode, "aroll": "", "camera": "", "camera_offset": 0,
         "screens": {}, "script": "", "gap_keep": 1.5,
         "bgm": "知识科普类纯音乐", "bgm_volume": 0.22, "look": "口播·常用", "pip_on_broll": True, "motion_transparent": mode == "talking", "created": time.strftime("%Y-%m-%d %H:%M")}
    if mode == "tts": p.update(look="", pip_on_broll=False, aroll_fx_off=True, motion_transparent=False)   # 配音 + 素材：没有真人画面，不美颜、不缩小窗
    if mode == "rework": p.update(look="", pip_on_broll=False, motion_transparent=False)   # 12-15 成片重剪：素材就是一条成片，没有出镜画面可美颜 / 缩小窗
    if script_src:
        shutil.copy(OP.resolve(script_src), pdir(pid) / "script.json"); p["script"] = "script.json"; p["script_src"] = str(script_src)   # 12-11 记住来自哪份草稿：B-roll 改动要同步回去
        sc = jload(pdir(pid) / "script.json", {})
        if TP.active(sc):
            TE._atomic(pdir(pid)/"script.imported.json",sc)
        p["aspect"] = sc.get("aspect", aspect)
        if sc.get("packaging_preset"): p["packaging"] = director.pack_id(sc["packaging_preset"])
        style_hint = (sc.get("style_pack") or "").split("（")[0].strip()
        if style_hint and (ROOT / "motion/styles" / f"{style_hint}.css").exists():
            p["style"] = style_hint
            pkg_sp = (packaging_of(p, sc) or {}).get("style_pack")
            p["style_custom"] = bool(pkg_sp and style_hint != pkg_sp)
        p["screens"] = {} if mode == "screencast" else {k: "" for k in screen_needs(sc)}
    kind = video_type if video_type != "auto" else (sc.get("video_type") or director.choose({"topic":title,"record_mode":mode},sc))
    p["video_type"] = kind if kind in director.PROFILES else "explainer"
    if not p.get("packaging") and (not script_src or video_type != "auto" or sc.get("video_type")):
        p["packaging"] = director.PROFILES[p["video_type"]]["pack"]
        if not p["style_custom"]:
            p["style"] = packaging_of(p,sc).get("style_pack") or p["style"]
    save(pid, p)
    return pid


def derive(src_pid, title=None, aspect=None, style=None, mode=None):
    """二创：从已有项目复制出新项目（换画幅 / 风格等）。素材和剪辑方案独立保存；
    转写、粗剪、字幕、对齐结果直接沿用，从「渲染版式」开始重跑即可。"""
    sp = load(src_pid)
    pid = create(title or f"{sp['title']}·二创", aspect or sp["aspect"], style or sp.get("style", "neo-brutal"), None, mode or sp.get("mode", "talking"))
    p = load(pid)
    if not sp.get("packaging"):
        p.pop("packaging",None)
    if sp.get("video_type"):
        p["video_type"] = sp["video_type"]
    for k in ("aroll", "camera", "camera_offset", "screens", "bgm", "bgm_volume", "bgm_volume_custom",
              "look", "pip_on_broll", "pip_on_broll_forced", "motion_transparent", "gap_keep", "frame", "bg_card",
              "packaging", "pkg_over", "caption_style", "caption_variant", "bilingual",
              "voice", "voice_speed", "voice_audio", "voice_origin", "voice_note", "track_mutes", "footage_mutes", "key_pause", "pace", "beat_cut",
              "tts_hash", "tts_audio_hash", "tts_bg", "motion_check", "aroll_fx_off", "stickers_off", "style_custom"):
        if k in sp: p[k] = sp[k]
    p.update(aspect=aspect or sp["aspect"], style=(style if style else sp.get("style")), derived_from=src_pid)
    if style is not None:
        p["style_custom"] = bool(style)
    if sp.get("script"):
        shutil.copy(pdir(src_pid) / sp["script"], pdir(pid) / "script.json"); p["script"] = "script.json"
    for f in (pdir(src_pid) / "raw").iterdir():
        if f.is_file() and not f.is_symlink() and not f.name.startswith("."):
            shutil.copy2(f, pdir(pid)/"raw"/f.name)
    for name in ("assembly.json","captions_fix.json"):
        src = pdir(src_pid)/name
        if src.is_file() and not src.is_symlink():
            shutil.copy2(src,pdir(pid)/name)
    keep = ["transcript.json", "roughcut.json", "transcript_cut.json", "captions.json", "captions_bi.json", "align.json", "aroll16k.wav", "broll.json"]
    for f in keep:
        if (W(src_pid) / f).exists(): shutil.copy2(W(src_pid) / f, W(pid) / f)
    if (W(src_pid) / "broll").exists():
        bd = W(pid) / "broll"; bd.mkdir(exist_ok=True)
        for f in (W(src_pid) / "broll").iterdir():
            if f.is_file():
                shutil.copy2(f, bd / f.name)
    if sp.get("tts_audio_hash"):
        audio = W(src_pid)/f"配音-{sp['tts_audio_hash']}.mp3"
        if audio.is_file():
            shutil.copy2(audio,W(pid)/audio.name)
    save(pid, p)
    delivery.copy_indexes(sys.modules[__name__], src_pid, pid)
    sst = status(src_pid); st = {"stages": {}, "log": [f"{time.strftime('%H:%M:%S')}  从「{sp['title']}」二创：沿用转写、粗剪、字幕、对齐"]}
    for s, _ in STAGES:
        st["stages"][s] = {"state": "done", "msg": "沿用原项目"} if s in ("transcribe", "roughcut", "captions", "align") and sst["stages"][s].get("state") in ("done", "skipped") else {"state": "todo"}
    jsave(pdir(pid) / "status.json", st)
    return pid


def screen_needs(script):
    if TP.active(script):
        return list(dict.fromkeys(TP.slot(c) for c in script.get("screen_shots",[]) if not c.get("source")))
    keys = []
    for l in script.get("lines", []):
        v = l.get("visual") or {}
        if v.get("type") == "screen":
            k = (v.get("need") or l["id"]).split("：")[0].split(":")[0].strip()
            k = re.sub(r"\s*后半$", "", k)
            if k not in keys: keys.append(k)
    return keys


def screen_key(line):
    v = line.get("visual") or {}
    k = (v.get("need") or line["id"]).split("：")[0].split(":")[0].strip()
    return re.sub(r"\s*后半$", "", k)


def screen_slot(v):
    """12-15 录屏位的值，两种形态都认：老格式是文件名字符串（起点 0），
    新格式 {"file": 文件名, "start": 起点秒, "why": 起点理由（AI 找起点时写）}。返回 (文件名, 起点秒)。"""
    if isinstance(v, dict): return str(v.get("file") or ""), float(v.get("start") or 0)
    return (str(v) if v else ""), 0.0


def screen_slots(v):
    """12-18 录屏位支持一位多条素材：值可以是上面两种单值，也可以是
    [{"file", "start", "why"}, ...] 列表（按顺序接续播，前一条播完自动换下一条）。返回 [(文件名, 起点秒), ...]。"""
    if isinstance(v, list):
        return [(str(x.get("file") or ""), float(x.get("start") or 0)) for x in v if isinstance(x, dict) and x.get("file")]
    fn, s = screen_slot(v)
    return [(fn, s)] if fn else []


def list_projects():
    PROJECTS.mkdir(exist_ok=True)
    out = []
    for d in sorted(PROJECTS.iterdir(), reverse=True):
        if (d / "project.json").exists():
            p = jload(d / "project.json", {}); st = status(d.name)
            done = sum(1 for s in st["stages"].values() if s.get("state") == "done")
            err = any(s.get("state") == "error" for s in st["stages"].values())
            prev = st["stages"]["preview"].get("state") == "done"; pushed = st["stages"]["push"].get("state") == "done"
            if p.get("mode")=="footage":
                import assembly, cut_index
                folder=d/"work"/"footage"
                info=jload(folder/"ready.json",{}) or {}
                prev=info.get("settings")==assembly.settings(p) and (folder/"preview.mp4").is_file()
                if prev:
                    try:
                        prev=all((d/"raw"/name).is_file() and cut_index.signature(d/"raw"/name)==stamp
                                 for name,stamp in info["stamps"].items() if Path(name).name==name)
                    except OSError:
                        prev=False
                pushed=prev and bool(info.get("draft"))
                st={**st,"draft":info.get("draft") if pushed else None}
                done=int(prev)+int(pushed)
                err=err and not prev
            phase = ("queued" if st["queued"] else "running" if st["running"] else "error" if err else
                     "pushed" if pushed else "to_push" if prev else "todo")
            out.append({**p, "done": done, "total": 2 if p.get("mode")=="footage" else len(STAGES), "running": st["running"], "queued": st["queued"],
                        "draft": st.get("draft"), "phase": phase})
    return out


RAW_EXTENSIONS = frozenset({".mp4", ".mov", ".m4v", ".mkv", ".webm", ".m4a", ".mp3", ".wav", ".png", ".jpg", ".jpeg", ".webp"})


def raw_files(pid):
    exts = RAW_EXTENSIONS
    if not (pdir(pid) / "raw").exists(): return []
    p = jload(pdir(pid) / "project.json", {}) or {}
    hide = {"配音口播.mp4", "配音.mp3"} - ({p.get("voice_audio")} if p.get("voice_audio") else set()) if p.get("mode") == "tts" else set()
    if p.get("tts_hash"):
        hide = hide | {f.name for f in (pdir(pid)/"raw").glob("配音口播-*.mp4")
                       if re.fullmatch(r"配音口播-[0-9a-f]{12}\.mp4",f.name)}
    return sorted(f.name for f in (pdir(pid) / "raw").iterdir() if not f.name.startswith(".od-") and f.suffix.lower() in exts and f.name not in hide)


# ---------------- 运行 ----------------
def run(pid, stages=None):
    with _lock:
        if pid in _running and _running[pid].is_alive():
            return False
        stages = list(stages) if stages else list(AUTO)
        project = load(pid)
        if TTS(project) and "preview" in stages and status(pid).get("source_dirty"):
            stages = list(AUTO) + (["push"] if "push" in stages else [])
        elif project.get("mode")=="footage":
            stages = (["preview"] if stages != ["push"] else []) + (["push"] if "push" in stages else [])
        elif any(s in stages for s in ("broll", "timeline", "preview")) and not (W(pid) / "roughcut.json").exists():
            # 新项目还没跑过前置阶段（转写 / 粗剪 / 字幕 / 对齐）时，直接点局部重剪自动补齐前置阶段
            need_push = "push" in stages
            stages = list(AUTO) + (["push"] if need_push else [])
        import contextvars
        th = threading.Thread(target=contextvars.copy_context().run, args=(_run,pid,stages),daemon=True)
        _running[pid] = th; th.start()
    return True


def _run(pid, stages):
    st = status(pid)
    for s in stages:
        st["stages"][s] = {"state": "todo"}
    jsave(pdir(pid) / "status.json", st)
    with _lock: _queued.add(pid)
    if not _slots.acquire(blocking=False):
        _log(pid, st, f"排队中：已有 {MAX_PAR} 个项目在跑，空出来就自动开始")
        _slots.acquire()
    with _lock: _queued.discard(pid)
    try:
        from model_usage import operation
        with operation(target=pid):
            _run_stages(pid, stages, st)
    finally:
        _slots.release()


def _run_stages(pid, stages, st):
    for s in stages:
        if s=="push":
            st["draft"] = ""
        if s=="preview":
            st["stages"]["push"] = {"state":"todo"}
            st.pop("draft",None)
        st["stages"][s] = {"state": "running", "started": time.time()}
        _log(pid, st, f"开始：{dict(STAGES)[s]}")
        try:
            if load(pid).get("mode")=="footage":
                import assembly
                msg = assembly.pipeline(sys.modules[__name__],pid,st,s)
            else:
                msg = globals()["stage_" + s](pid, st)
            st["stages"][s] = {"state": "done", "ended": time.time(), "msg": msg or ""}
            _log(pid, st, f"完成：{dict(STAGES)[s]}　{msg or ''}")
        except Skip as e:
            st["stages"][s] = {"state": "skipped", "msg": str(e)}
            _log(pid, st, f"跳过：{dict(STAGES)[s]}　{e}")
        except Exception as e:
            st["stages"][s] = {"state": "error", "msg": str(e)}
            _log(pid, st, f"出错：{dict(STAGES)[s]}　{e}")
            _log(pid, st, traceback.format_exc()[-1500:])
            break


class Skip(Exception): pass


def sh(cmd, pid=None, st=None, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)   # ffmpeg / 脚本的输出是 UTF-8
    if r.returncode != 0:
        msg = (r.stderr or r.stdout)[-1200:].strip()
        if not msg: msg = "处理被系统中止（可能是内存不够或素材太大）" if r.returncode < 0 else f"命令失败（退出码 {r.returncode}）"
        raise RuntimeError(msg)
    return r.stdout


def W(pid): return pdir(pid) / "work"


# ---------------- 阶段 ----------------
def TTS(p): return p.get("mode") == "tts"


def _tts_wrap(pid, p, audio, out):
    """配音音频 + 纯黑底包装成「口播视频」（转写、粗剪、字幕、对齐全按视频走）。"""
    Wd, Ht = CANVAS[p["aspect"]]
    vin = ["-f", "lavfi", "-i", f"color=c=black:s={Wd}x{Ht}:r=30"]
    with delivery.output(out) as temp:
        sh(["ffmpeg", "-v", "error", "-y", *vin, "-i", str(audio), "-vf", f"scale={Wd}:{Ht},fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
            "-tune", "stillimage", "-c:a", "aac", "-b:a", "160k", "-shortest", str(temp)])


def own_voice_hash(src, aspect):
    """本地配音封装缓存按音频文件和画幅判断是否可复用。"""
    stat = src.stat()
    bg_sig = json.dumps([aspect, "black"], ensure_ascii=False)
    signature = f"own|{src.name}|{stat.st_size}|{stat.st_mtime_ns}|{bg_sig}"
    return hashlib.md5(signature.encode()).hexdigest()[:12]


def tts_aroll(pid, p):
    import voice_source
    request = sys.modules["studio"].ACTIVE.get() if "studio" in sys.modules else None
    return voice_source.render(sys.modules[__name__], pid, p, request)


def _voice_track(pid, p, request):
    import voice_source
    import tts as TT
    import uuid
    out = pdir(pid) / "raw" / f"配音口播-{uuid.uuid4().hex[:12]}.mp4"
    previous = pdir(pid) / "raw" / (p.get("aroll") or "")
    sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    bg_sig = json.dumps([p["aspect"], "black"], ensure_ascii=False)
    cur = p.get("voice_audio") or ""
    if cur:
        src = pdir(pid) / "raw" / cur   # 12-18 用自己的配音音频：包装成口播视频，不调 MiniMax
        if not src.exists(): raise RuntimeError(f"配音音频「{cur}」不在 raw/ 里（到项目页时间线的「音频」块里重新选一下）")
        h = own_voice_hash(src, p["aspect"])
        if p.get("tts_hash") == h and previous.is_file() and previous.name.startswith("配音口播-"): return "配音没变，沿用"
        _tts_wrap(pid, p, src, out)
        save(pid, {**load(pid), "aroll":out.name, "tts_hash":h, "tts_bg":"black", "voice_audio":cur})
        return f"使用音频「{cur}」"
    if not sc: raise RuntimeError("配音 + 素材模式要先有文案（从草稿建项目）")
    prov = TT.active_provider()
    text = TT.script_text(sc["lines"], provider=prov); voice = p.get("voice") or TT.cfg(prov).get("default_voice") or ""
    audio_h = hashlib.md5(f"{prov}|{text}|{voice}|{p.get('voice_speed', 1)}".encode()).hexdigest()[:12]
    h = hashlib.md5(f"{audio_h}|{bg_sig}".encode()).hexdigest()[:12]
    if p.get("tts_hash") == h and previous.is_file() and previous.name.startswith("配音口播-"): return "配音没变，沿用"
    mp3 = W(pid) / f"配音-{audio_h}.mp3"
    reused_audio = p.get("tts_audio_hash") == audio_h and mp3.exists()
    if not reused_audio and p.get("tts_audio_hash")==audio_h:
        old = pdir(pid)/"raw"/"配音.mp3"
        if old.is_file():
            shutil.copy2(old,mp3)
            reused_audio = True
    if not reused_audio:
        with delivery.output(mp3) as temp:
            r = voice_source.synthesize(sys.modules[__name__], request, prov, text, voice, float(p.get("voice_speed", 1)), temp)
    _tts_wrap(pid, p, mp3, out)
    save(pid, {**load(pid), "aroll":out.name, "tts_hash":h, "tts_audio_hash":audio_h, "tts_bg":"black",
               "voice_audio":"", "voice_origin":"service", "voice_note":""})
    return "画幅或背景变了，已重新封装配音视频" if reused_audio else f"配音 {r['chars']} 字"


def stage_transcribe(pid, st):
    p = load(pid)
    if TTS(p):
        m = tts_aroll(pid, p); _log(pid, st, f"配音：{m}"); p = load(pid)
    if not p.get("aroll"):
        raise RuntimeError("还没指定讲解录屏（在项目页的时间线里选一个）" if SC(p) else "还没指定口播视频（在项目页的时间线里选一个）")
    src = pdir(pid) / "raw" / p["aroll"]
    wav = W(pid) / "aroll16k.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", "16000", str(wav)])
    sh([PY, str(TOOLS / "transcribe.py"), str(wav), str(W(pid) / "transcript.json")])
    shift_clock(W(pid) / "transcript.json", audio_late_start(src))   # 12-17：转写的时间改成原素材里的时间（见 shift_clock）
    tr = jload(W(pid) / "transcript.json")
    if not tr.get("segments"):   # 12-24：以前 0 句也往下走，粗剪「保留 0 段、成片 0.0 秒」还算完成，到预览才炸
        raise RuntimeError(f"转写出来是空的：「{p['aroll']}」里没听到人声（检查这条素材有没有声音、是不是选错了文件）")
    if not TTS(p):
        st.pop("source_dirty",None)
    late = [round(g["tokens"][0]["asr_start"] - g["tokens"][0]["start"], 2) for g in tr["segments"]
            if g.get("tokens") and "asr_start" in g["tokens"][0] and g["tokens"][0]["asr_start"] - g["tokens"][0]["start"] >= 0.1]
    return f"{len(tr['segments'])} 句" + (f"，{len(late)} 句开头识别晚了、已按实际出声校正" if late else "")


def SC(p): return p.get("mode") == "screencast"


REWORK_PROMPT = """你在精简重剪一条已完成的视频。转写按时间给出，请挑出成片要保留的区间，其余删掉。
{note}
要求：
- start / end 用转写里的秒数；区间按时间顺序、不重叠；每段 2 秒以上。
- 保留钩子、干货、结论、行动号召；删口误、重复、停顿废话、跑题、过长的铺垫。
- 区间切成 3–12 段，每段是一个完整的意思（半句话不要；一句话从中间断开就整句保留或整句删）。
- 每段标 role（hook / pain / concept / point / demo / pitfall / summary / cta 里选最贴的）和 0–3 个 keywords（这句的字幕重点词，必须是原句里出现的词）。
- 不用你改写任何话：保留区间的内容就是原话，工作台按区间直接切。
- 第一段尽量保留原钩子；最后一段保留行动号召或结论。
只输出 JSON：{{"topic": "这条视频讲什么（20字内）", "summary": "一句话说明你怎么剪的", "keep": [{{"start": 0.5, "end": 8.2, "why": "钩子", "role": "hook", "keywords": ["词1"]}}]}}
"""


def stage_plan(pid, st):
    """12-15 成片重剪：转写成稿 → AI 挑保留区间 → 直接生成 cuts / 重映射转写 / 项目 script.json。
    只对 mode=rework 生效（其他项目自动跳过，流水线照旧）。"""
    p = load(pid)
    if p.get("mode") != "rework": raise Skip("只对「成片重剪」项目生效")
    tr = jload(W(pid) / "transcript.json") or {}
    segs = []
    for s in tr.get("segments") or []:
        txt = (s.get("text_punct") or s.get("text") or "").strip()
        if txt and s.get("tokens"): segs.append({"start": round(float(s["start"]), 2), "end": round(float(s["end"]), 2), "text": txt})
    if not segs: raise RuntimeError("转写是空的：成片里没识别到人声（背景音乐太重会这样），做不了重剪")
    dur = media_dur(pdir(pid) / "raw" / p["aroll"]) if p.get("aroll") else segs[-1]["end"]
    note = (p.get("rework_note") or "").strip()
    _log(pid, st, f"AI 正在读 {len(segs)} 段转写、定保留区间…")
    import ai
    prompt = (REWORK_PROMPT.format(note="作者的要求：" + note if note else "（没有特别要求：去掉口误、重复、废话和过长铺垫，保住钩子和干货，成片尽量紧凑）")
              + "\n【转写】\n" + json.dumps(segs, ensure_ascii=False)[:60000])
    r = ai.chat_json("rework", "你是剪辑师，只输出 JSON。", prompt)
    keep, prev_end = [], -1.0
    for k in r.get("keep") or []:
        try: s0, s1 = float(k.get("start")), float(k.get("end"))
        except (TypeError, ValueError): continue
        s0, s1 = max(s0, prev_end, 0.0), min(s1, dur)
        if s1 - s0 < 0.8: continue
        keep.append({"start": round(s0, 2), "end": round(s1, 2), "why": str(k.get("why") or "")[:100],
                     "role": k.get("role") if k.get("role") in ("hook", "pain", "concept", "point", "demo", "pitfall", "summary", "cta") else "point",
                     "keywords": [str(x)[:14] for x in (k.get("keywords") or []) if str(x).strip()][:6]})
        prev_end = s1
    if not keep: raise ai.AIError("AI 没给出可用的保留区间：在「重剪要求」里写得更具体（保留哪些、目标多长），再点「AI 重新剪」")
    kept = sum(k["end"] - k["start"] for k in keep)
    cuts = [{"src_start": k["start"], "src_end": k["end"]} for k in keep]   # 无变速，时间线平移
    new_segs, seg, acc = [], None, 0.0
    for k in keep:
        base = acc
        seg_dur = k["end"] - k["start"]
        for s in tr.get("segments") or []:
            toks = [t for t in (s.get("tokens") or []) if k["start"] - 0.01 <= float(t.get("start", -1)) < k["end"]]
            if not toks: continue
            shifted = [{"t": t["t"], "start": round(base + float(t["start"]) - k["start"], 3)} for t in toks]
            if seg and shifted[0]["start"] - seg["tokens"][-1]["start"] < 0.8:
                seg["tokens"] += shifted; seg["end"] = round(base + seg_dur, 2)
            else:
                seg = {"start": round(shifted[0]["start"], 2), "end": round(base + seg_dur, 2), "text": "", "tokens": shifted}
                new_segs.append(seg)
        acc += seg_dur
    for s in new_segs: s["text"] = "".join(t["t"] for t in s["tokens"])
    rc = {"cuts": cuts, "transcript": {"segments": new_segs}, "removed": [], "takes": [],
          "report": {"mode": "rework", "kept": round(kept, 1), "cut_secs": round(dur - kept, 1), "ranges": keep}}
    jsave(W(pid) / "roughcut.json", rc); jsave(W(pid) / "transcript_cut.json", rc["transcript"])
    try:   # 12-24 保留段试听：方案定稿前先拼一段音频蒙太奇，耳朵确认保留区间没剪错再跑全链
        li, lfc = [], []
        for i, k in enumerate(keep):
            li += ["-ss", f"{k['start']:.2f}", "-t", f"{k['end'] - k['start']:.2f}", "-i", str(pdir(pid) / "raw" / p["aroll"])]
            lfc.append(f"[{i}:a]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
        lfc.append("".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]")
        sh(["ffmpeg", "-v", "error", "-y", *li, "-filter_complex", ";".join(lfc), "-map", "[out]",
            "-c:a", "aac", "-b:a", "128k", str(W(pid) / "rework_listen.m4a")])
    except Exception as ex:
        _log(pid, st, f"保留段试听没生成（不影响方案）：{str(ex)[:120]}")
    lines = []
    for i, k in enumerate(keep, 1):
        txt = "".join(s["text"] for s in segs if k["start"] - 0.3 <= s["start"] < k["end"]) or k["why"] or f"片段{i}"
        lines.append({"id": f"L{i}", "role": k["role"], "text": txt[:400], "keywords": k["keywords"]})
    sc = {"id": pid, "mode": "rework", "topic": str(r.get("topic") or p["title"])[:60], "aspect": p["aspect"], "platform": "成片重剪",
          "record_mode": "talking", "chapters": [], "packaging_preset": (packaging_of(p) or {}).get("id", "od-explain"), "lines": lines,
          "notes": "AI 精简重剪：" + str(r.get("summary") or "")[:200]}
    if TP.active(_script(pid,p)):
        previous = pdir(pid)/p["script"]
        shutil.copy2(previous,previous.with_name(f"script.tracks-{time.time_ns()}.json"))
    jsave(pdir(pid) / "script.json", sc)
    p["script"] = p.get("script") or "script.json"; save(pid, p)
    jsave(W(pid) / "plan.json", {"topic": sc["topic"], "note": note, "kept": round(kept, 1), "dropped": round(dur - kept, 1),
                                 "ranges": keep, "summary": str(r.get("summary") or "")[:200], "at": time.strftime("%Y-%m-%d %H:%M")})
    return f"保留 {kept:.0f} 秒 / 删掉 {dur - kept:.0f} 秒（{len(keep)} 段）；字幕和对齐都按新时间轴重算"


def key_line_at(pid, sc):
    """剪辑设计的重点句在源素材里从第几秒开始（给粗剪留拍用）。和 stage_align 同一套归一化：先在转写全文里精确找
    （重录过就是最后一次说的），找不到再拿转写的每一段 / 相邻两段模糊比，取覆盖最多的、一样多取后说的。对不上返回 None。"""
    ed = (sc or {}).get("edit_design") or {}
    line = next((l for l in (sc or {}).get("lines", []) if l.get("id") == ed.get("key_line") and l.get("text")), None)
    tr = jload(W(pid) / "transcript.json") if line else None
    if not tr: return None
    norm = lambda s: re.sub(r"[\s，。？！；、,.?!;：:“”\"'（）()《》—…·]", "", s).lower()
    segs = [g for g in tr["segments"] if g.get("tokens")]
    toks = [t for g in segs for t in g["tokens"]]
    T = "".join(norm(t["t"]) for t in toks); tmap = []
    for i, t in enumerate(toks):
        tmap += [i] * len(norm(t["t"]))
    S = norm(line["text"])
    if not S or not T: return None
    at, i = -1, T.find(S)
    while i >= 0: at = i; i = T.find(S, i + 1)
    if at < 0:
        rng, pos, best = [], 0, (0.0, -1)
        for g in segs:
            n = len(norm("".join(t["t"] for t in g["tokens"]))); rng.append((pos, pos + n)); pos += n
        for j, (a, b) in enumerate(rng):
            for e in {b, rng[j + 1][1] if j + 1 < len(rng) else b}:
                bl = [x for x in difflib.SequenceMatcher(None, S, T[a:e], autojunk=False).get_matching_blocks() if x.size]
                cov = sum(x.size for x in bl) / len(S)
                if cov >= 0.6:
                    fb = next((x for x in bl if x.a == 0), None) or next((x for x in bl if x.size >= 2), bl[0])   # 从这句开头匹配上的最好
                    best = max(best, (cov, a + fb.b))
        if best[1] < 0: return None
        at = best[1]
    return round(toks[tmap[at]]["start"], 3)


def shift_clock(fn, sec):
    """转写的时间整体晚 sec 秒（= 原素材的音轨比文件晚开始多少，见 audio_late_start），并把 sec 记在顶层 audio_shift 里。
    不用「wav 前面补静音」的办法：补了以后分句的边界会挪一点，个别句首的字会识别丢（实测「问题」只剩「题」）。wav 本身还是从音轨第一个
    采样算起，量声音的时候要减回去（voice_edges）。"""
    tr = jload(fn) or {}
    for g in tr.get("segments", []):
        g["start"] = round(g["start"] + sec, 2); g["end"] = round(g["end"] + sec, 2)
        for t in g.get("tokens", []):
            t["start"] = round(t["start"] + sec, 2)
            if "asr_start" in t: t["asr_start"] = round(t["asr_start"] + sec, 2)   # 识别给的原时间跟着挪
    tr["audio_shift"] = round(sec, 3); jsave(fn, tr)


def audio_late_start(src):
    """文件的音轨比整个文件晚开始多少秒（相机拍的 MOV 常见 0.1 秒左右）。从音轨第一个采样抽出来的 wav，第 0 秒其实是文件的这一秒，
    不加这个差的话转写的时间比剪切、成片用的早这么多。量不到按 0 算。"""
    try:
        o = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time", "-show_entries", "format=start_time",
                           "-of", "json", str(src)]))
        a = next(float(s["start_time"]) for s in o["streams"] if s.get("codec_type") == "audio" and s.get("start_time") not in (None, "N/A"))
        return max(0.0, a - float((o.get("format") or {}).get("start_time") or 0))
    except Exception:
        return 0.0


def audio_offset(pid, p):
    """12-17 之前转写的老项目用：那时转写的时间没加音轨晚开始的差，剪切前要加上。
    现在转写时就加了（transcript.json 里有 audio_shift），不用再加。"""
    return round(audio_late_start(pdir(pid) / "raw" / p["aroll"]), 3)


def voice_edges(pid, t_asr):
    """重点句实际出声、上一句实际收声的秒数（转写用的时间轴，读 work/aroll16k.wav）：转写的字时间戳和真开口差零点几秒
    （常偏晚；跨停顿时也会偏早，相机口播上实测早 0.2 秒多），留拍要按实际出声算。按 10 毫秒一帧看能量：比这 2.4 秒里的底噪
    高 12 dB 算有声，连着几帧都有声才算说话；出声点先在字时间之前找（出声点到字时间要一直有声音，不是上一句的尾巴），
    找不到再往后找第一个起头。量不出来返回 (t_asr, None)。"""
    import math, wave
    from array import array
    sh_ = (jload(W(pid) / "transcript.json") or {}).get("audio_shift") or 0.0   # 转写的时间加过音轨晚开始的差，wav 里还是从 0 算：减回去再量
    try:
        w = wave.open(str(W(pid) / "aroll16k.wav")); sr = w.getframerate(); n = sr // 100
        t0 = max(0.0, t_asr - sh_ - 1.2); w.setpos(int(t0 * sr))
        x = array("h"); x.frombytes(w.readframes(int(2.4 * sr)))
        e = [20 * math.log10(math.sqrt(sum(v * v for v in x[i:i + n]) / n) / 32768 + 1e-9) for i in range(0, len(x) - n, n)]
        if len(e) < 100: return t_asr, None
        v = [q > max(sorted(e)[len(e) // 5] + 12, -40) for q in e]     # 比底噪（最安静的 20% 的上界）高 12 dB 算有声
        run = lambda k: sum(v[k:k + 6]) >= 4
        holds = lambda k: sum(v[k:k + 30]) >= 21                       # 起头之后 0.3 秒至少七成有声，才算一句话的开头
        ia = min(len(e) - 1, int((t_asr - sh_ - t0) / 0.01)); hi = min(len(e), ia + 10)
        k0 = next((k for k in range(max(0, ia - 60), min(hi, len(e) - 30)) if run(k) and holds(k) and sum(v[k:hi]) >= 0.7 * (hi - k)), None)
        if k0 is None:   # 12-24 字时间比真开口早：往后找第一个起头（前面 0.1 秒基本没声）
            k0 = next((k for k in range(max(10, ia - 2), min(len(e) - 30, ia + 60)) if run(k) and holds(k) and sum(v[k - 10:k]) <= 3), None)
        if k0 is None: return t_asr, None
        on = next((k for k in range(k0, k0 + 6) if v[k]), k0)
        pe = next((j for j in range(on - 5, max(3, on - 125), -1) if v[j] and run(j - 5)), None)   # 上一句的尾巴：往回找，单帧的杂音（咳、咔哒）不算
        return round(t0 + sh_ + on * 0.01, 3), (round(t0 + sh_ + pe * 0.01, 3) if pe is not None else None)
    except Exception:
        return t_asr, None


def _gap_motion(src, st, en):
    """12-24 录屏即口播：空隙里哪一段在干等、哪一段在操作。每 0.25 秒抽一帧灰度小图（48×27），看隔着 0.5 秒的两帧
    平均绝对差（0–255）：≥ 1 算画面在变，≥ 8 是大动作。在真实录屏上量过：干等（光标停着、小角色动画）0–0.5，
    对话框打字 / 窗口缩放切换 1–4，切窗口 / 整页滚动 10 以上。
    返回 [[起, 止, 倍速上限], …]，首尾相接盖住 [st, en]：连着在变的并成一段，小操作 2.5x、带大动作 1.6x，中间没变的 4.0x；
    切点算在变化前的那一帧上（最多比实际早 0.25 秒，宁可不把操作当干等）。
    量不出来返回 []（roughcut 按没给检测处理）。"""
    fps, lag = 4, 2   # lag 帧 = 0.5 秒：比的是半秒里的变化，和采样密度无关
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0.0, st):.2f}", "-t", f"{max(0.5, en - st):.2f}",
                            "-i", str(src), "-vf", f"fps={fps},scale=48:27,format=gray", "-f", "rawvideo", "-"],
                           capture_output=True, timeout=60)
        buf = r.stdout; w, h = 48, 27; sz = w * h; nf = len(buf) // sz
        if nf < lag + 2: return []
        fr = [buf[i * sz:(i + 1) * sz] for i in range(nf)]
        step = 1.0 / fps; t0 = max(0.0, st)
        act = [False] * nf; big = [False] * nf
        for i in range(nf - lag):
            d = sum(abs(x - y) for x, y in zip(fr[i], fr[i + lag])) / sz
            if d >= 1.0:   # 变化落在第 i 到 i+lag 帧之间，算在靠后的两帧上：切点最多比实际早 0.25 秒，不会把操作当成干等
                act[i + lag - 1] = act[i + lag] = True
                if d >= 8: big[i + lag - 1] = big[i + lag] = True
        out = []; j = 0
        while j < nf:   # 连着在变的帧 = 一段操作，没变的 = 干等
            k = j
            while k + 1 < nf and act[k + 1] == act[j]: k += 1
            out.append([round(t0 + j * step, 3), round(min(en, t0 + (k + 1) * step), 3),
                        (1.6 if any(big[j:k + 1]) else 2.5) if act[j] else 4.0])
            j = k + 1
        out[0][0] = round(t0, 3); out[-1][1] = round(en, 3)
        # 首尾不到半秒的干等（第一帧没有可比的、末尾凑不满一个间隔）并进旁边的操作段
        while len(out) > 1 and out[0][2] == 4.0 and out[0][1] - out[0][0] < 0.5:
            out[1][0] = out[0][0]; out.pop(0)
        while len(out) > 1 and out[-1][2] == 4.0 and out[-1][1] - out[-1][0] < 0.5:
            out[-2][1] = out[-1][1]; out.pop()
        return out
    except Exception:
        return []


def _motion_plan(g0, g1, runs, min_idle=2.0):
    """把一个空隙里的运动分段（_gap_motion）压成最多三段「操作 / 干等 / 操作」，给 roughcut 的 --motion-gaps：
    只把最长的一段干等（≥ min_idle 秒）单独拎出来 4 倍速，它前后的零碎干等并进旁边的操作段（都按其中最保守的档）；
    没有够长的干等，整个空隙一个速度。返回的段首尾相接盖住 [g0, g1]（检测只量了中间，两头并入首尾段）。"""
    if not runs: return []
    idle = [(i, b - a) for i, (a, b, sp) in enumerate(runs) if sp >= 4.0]
    i0 = max(idle, key=lambda x: x[1])[0] if idle else None
    if i0 is None or runs[i0][1] - runs[i0][0] < min_idle:
        return [[round(g0, 2), round(g1, 2), min(sp for _, _, sp in runs)]]   # 全是干等时 min 就是 4.0
    last = i0 == len(runs) - 1   # 干等是最后一段时一直延到空隙末尾（检测只量到末尾前 0.3 秒）
    out = []
    if i0: out.append([round(g0, 2), round(runs[i0][0], 2), min(sp for _, _, sp in runs[:i0])])
    out.append([round(runs[i0][0] if i0 else g0, 2), round(g1 if last else runs[i0][1], 2), 4.0])
    if not last: out.append([round(runs[i0][1], 2), round(g1, 2), min(sp for _, _, sp in runs[i0 + 1:])])
    return out


def stage_roughcut(pid, st):
    p = load(pid)
    if p.get("mode") == "rework":
        if (W(pid) / "roughcut.json").exists(): raise Skip("剪辑方案已含粗剪")
    cmd = [PY, str(TOOLS / "roughcut.py"), str(W(pid) / "transcript.json"), str(W(pid) / "roughcut.json")]
    if SC(p):   # 录屏即口播：不说话时多半在操作，空隙加速而不是剪掉
        gap_keep = float(p.get("gap_keep", 1.5))
        cmd += ["--mode", "screencast", "--gap-keep", str(gap_keep), "--src-dur", f"{media_dur(pdir(pid) / 'raw' / p['aroll']):.3f}"]
        try:   # 12-24 运动感知加速：每个值得加速的空隙抽帧算运动强度，动的画面保守加速、静止等待狠加速
            tr0 = jload(W(pid) / "transcript.json") or {}
            tk0 = [t for g in tr0.get("segments", []) for t in g.get("tokens", [])]
            sp0 = []
            for t in tk0:
                if sp0 and t["start"] - sp0[-1][1] <= 0.6: sp0[-1][1] = t["start"] + 0.3
                else: sp0.append([t["start"], t["start"] + 0.3])
            srcv = pdir(pid) / "raw" / p["aroll"]; mgap = []; plans = []
            for (_, pe), (ns, _) in zip(sp0, sp0[1:]):   # 只测句子之间的空隙：开头、结尾的静音粗剪本来只留 1 秒，不加速
                if gap_keep + 0.5 <= ns - pe < 120:   # 值得加速的空隙才测；超长等待（人走开了）不测，粗剪按老的统一加速
                    plan = _motion_plan(pe, ns, _gap_motion(srcv, pe + 0.3, ns - 0.3))
                    mgap += plan
                    if plan: plans.append((pe, plan))
            if mgap:
                jsave(W(pid) / "gap_motion.json", mgap)
                cmd += ["--motion-gaps", str(W(pid) / "gap_motion.json")]
                tier = lambda sp: "快" if sp >= 4 else ("中" if sp >= 2.5 else "慢")
                _log(pid, st, f"空隙运动检测 {len(plans)} 处：" + "、".join(
                    f"{int(at)}s " + "/".join(f"{tier(sp)}({sp}x)" for _, _, sp in pl) for at, pl in plans[:10]) + ("…" if len(plans) > 10 else ""))
        except Exception as ex:
            _log(pid, st, f"空隙运动检测没跑成，按老办法统一加速：{str(ex)[:100]}")
    elif not SC(p):   # 12-24 起配音（tts）模式也留拍：配音是连续合成的、句间有自然停顿，粗剪在同一位置往前留 --pause 秒即可
        sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
        k_at = key_line_at(pid, sc)
        if k_at is not None:
            on, pe = voice_edges(pid, k_at)
            off = 0.0 if "audio_shift" in (jload(W(pid) / "transcript.json") or {}) else audio_offset(pid, p)   # 老项目的转写没加音轨晚开始的差，才要加
            cmd += ["--keep-pause-at", f"{on + off:.3f}", "--pause", str(p.get("key_pause", 0.45))]
            if pe is not None: cmd += ["--speech-end", f"{pe + off:.3f}"]
            if k_at - on > 0.05: _log(pid, st, f"剪辑设计：转写里重点句的字时间比实际出声晚 {k_at - on:.2f} 秒，留拍按实际出声算")
        elif ((sc or {}).get("edit_design") or {}).get("key_line"):
            _log(pid, st, "剪辑设计：重点句没在转写里对上，这次不留拍（这句多半被改过或没说）")
    out = sh(cmd)
    rc = jload(W(pid) / "roughcut.json")
    jsave(W(pid) / "transcript_cut.json", rc["transcript"])
    kp = (rc.get("report") or {}).get("key_pause")
    if kp: _log(pid, st, f"剪辑设计：重点句前{'自然停顿' if kp.get('natural') else '留拍'} {kp['kept']:.2f} 秒"
                       + ("（重点句紧跟上一句、中间没有剪点，自然停顿有多少留多少）" if kp.get("natural") else ""))
    return out.strip().splitlines()[0] if out.strip() else ""


def _caption_fixes(pid):
    path = pdir(pid) / "captions_fix.json"
    if path.is_symlink():
        raise ValueError("captions_fix.json 不能是符号链接")
    fixes = jload(path) if path.exists() else {}
    if not isinstance(fixes, dict) or not all(k.strip() and isinstance(v, str) for k, v in fixes.items()):
        raise ValueError("captions_fix.json 应为非空词语到修正文字的映射")
    corrections = json.dumps({k:v for k,v in fixes.items() if k != "_说明"}, ensure_ascii=False)
    if len(corrections) > 16000:
        raise ValueError("captions_fix.json 词表太长，请只保留本项目的纠错词")
    vocab = jload(ROOT/"engine/presets/vocab.json",{}) or {}
    return {**vocab.get("fixes",{}),**json.loads(corrections)}


def _caption_pass(pid,p,sc,style,refresh=False):
    path = W(pid)/"captions.json"
    previous = (jload(path,{}) or {}) if refresh else {}
    lines = (sc or {}).get("lines",[])
    canvas = CANVAS.get(p.get("aspect"),(1080,1920))
    limit = caption_flow.budget(canvas,style)
    key = TE._digest([caption_flow.VERSION,limit,[line.get("text") for line in lines]])
    if refresh and key==previous.get("flow"):
        return
    tr = jload(W(pid)/"transcript_cut.json",{})
    if refresh and not any(s.get("tokens") for s in tr.get("segments",[])):
        return
    if not tr and not refresh:
        raise ValueError("缺少粗剪后的转写，请先完成粗剪")
    prior = previous.get("captions",[])
    captions = caption_flow.generate(tr,lines,limit,_caption_fixes(pid),prior)
    if captions is None or (prior and not captions):
        return
    if prior and prior!=captions:
        backup = W(pid)/("captions.before-reflow-"+TE._digest(previous)[:12]+".json")
        if not backup.exists():
            TE._atomic(backup,previous)
    TE._atomic(path,{**previous,"captions":captions,"flow":key})
    return len(captions)


def stage_captions(pid, st):
    p = jload(pdir(pid)/"project.json",{}) or {}
    sc = _script(pid,p)
    style = _caption_style(p,sc,packaging_of(p,sc) or {})
    count = _caption_pass(pid,p,sc,style)
    if TTS(p) and all(st.get("stages",{}).get(step,{}).get("state")=="done" for step in ("transcribe","roughcut")):
        st.pop("source_dirty",None)
    return f"{count} 条"


def stage_align(pid, st):
    """文案每句 ↔ 剪辑后时间轴：字符级序列匹配（容忍口语化改动、识别错字）。"""
    p = load(pid)
    sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    if not sc: raise Skip("没有文案，按纯口播处理")
    tr = jload(W(pid) / "transcript_cut.json")
    toks = [t for g in tr["segments"] for t in g.get("tokens", [])]
    norm = lambda s: re.sub(r"[\s，。？！；、,.?!;：:“”\"'（）()《》—…·]", "", s).lower()
    T = "".join(norm(t["t"]) for t in toks); tmap = []
    for i, t in enumerate(toks):
        tmap += [i] * len(norm(t["t"]))
    card = outro_timing.terminal_card(p,sc)
    lines = [l for l in sc["lines"] if l.get("text") or (card and l is sc["lines"][-1])]
    S = ""; owner = []
    for li, l in enumerate(lines):
        n = norm(l["text"]); S += n; owner += [li] * len(n)
    sm = difflib.SequenceMatcher(None, S, T, autojunk=False)
    hits = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            hits.setdefault(owner[a + k], []).append(tmap[b + k])
    total = toks[-1]["start"] + 0.4 if toks else 0
    res = []
    for li, l in enumerate(lines):
        h = hits.get(li, [])
        ratio = len(h) / max(1, len(norm(l["text"])))
        if h and ratio >= 0.25:
            res.append({"id": l["id"], "start": round(toks[min(h)]["start"], 2), "end": round(toks[max(h)]["start"] + 0.35, 2), "match": round(ratio, 2)})
        else:
            res.append({"id": l["id"], "start": None, "end": None, "match": round(ratio, 2)})
    # 没对上的句子：在前后两句之间按字数比例分配时间
    i = 0
    while i < len(res):
        if res[i]["start"] is not None: i += 1; continue
        j = i
        while j < len(res) and res[j]["start"] is None: j += 1
        lo = res[i - 1]["end"] if i > 0 else 0.0
        hi = res[j]["start"] if j < len(res) else total
        hi = max(hi, lo + 0.5 * (j - i))
        lens = [max(1, len(norm(lines[k]["text"]))) for k in range(i, j)]; tot = sum(lens); t = lo
        for k in range(i, j):
            d_ = (hi - lo) * lens[k - i] / tot
            res[k].update(start=round(t, 2), end=round(t + d_, 2), guess=True); t += d_
        i = j
    # 句子边界：每句延伸到下一句开头（画面不留空）
    for i, r in enumerate(res):
        nxt = res[i + 1]["start"] if i + 1 < len(res) else total
        r["span_end"] = round(max(nxt, r["start"] + 0.3), 2)
    if card:
        cuts = (jload(W(pid)/"roughcut.json",{}) or {}).get("cuts") or []
        res = outro_timing.schedule(res,p,sc,outro_timing.length(cuts),
                                    max((seg.get("end",0) for seg in tr["segments"]),default=0))
    jsave(W(pid) / "align.json", res)
    miss = sum(1 for r in res if r.get("guess"))
    silent = int(bool(res and res[-1].get("outro") and lines[-1].get("text","").strip() in ("","—","-")))
    spoken = len(res)-silent
    return (f"{spoken} 句，{spoken - miss} 句精确对上" + (f"，{miss} 句估算" if miss else "")
            + ("，无声片尾独立计时" if silent else ""))


def available_style(name):
    """旧工程可能保存已下架的主题。只在渲染时回退，保留原工程设置。"""
    if not isinstance(name, str) or not name or Path(name).name != name:
        return None
    return name if (ROOT / "motion/styles" / f"{name}.css").is_file() else None


def style_name(p):
    """版式风格：项目里手动选过（style_custom）就用项目的；否则跟随包装预设的 style_pack。"""
    if not p.get("style_custom"):
        try:
            sp = (packaging_of(p) or {}).get("style_pack")
            if available_style(sp): return sp
        except Exception: pass
    return available_style(p.get("style")) or "handdrawn-notes"


def _style_css(p, override=None):
    name = available_style(override) or style_name(p)
    return str(ROOT / "motion/styles" / f"{name}.css")


def _layout_is_transparent(p, v, layout_name=""):
    """判定该版式是否按真透明底（Alpha 通道）叠加在口播上，而不是实底 + 口播缩小屏（PiP）。
    优先级：
      1. vertical-frame 硬编码装饰底框，永不透明
      2. 导演稿显式要求口播缩小屏（visual.pip=True / visual.overlay=False）或显式指定实底（bg in paper/white）→ False
      3. 显式指定透明叠加（bg == transparent 或 visual.overlay=True）→ True
      4. 显式指定旧绿幕（bg == green）→ False（走 chroma 抠绿）
      5. 自动默认：仅当口播模式且有真实口播视频（aroll）且项目未关闭 motion_transparent 时为 True
    """
    v = v or {}
    lname = (layout_name or v.get("layout") or "").strip()
    if lname in ("vertical-frame","brand-outro"):
        return False
    raw_bg = str((v.get("data") or {}).get("bg") or "").strip()
    if v.get("pip") is True or v.get("overlay") is False or raw_bg in ("paper", "white"):
        return False
    if raw_bg == "transparent" or v.get("overlay") is True:
        return True
    if raw_bg == "green":
        return False
    return p.get("mode", "talking") == "talking" and bool(p.get("aroll")) and p.get("motion_transparent", True) is not False


def render_layout(name, style_css, aspect, data, out):
    """渲染（带缓存：数据、风格、画幅、模板代码不变就不重渲染）。透明底输出 ProRes 4444 .mov。"""
    tpl = OP.template_dir(name)
    is_trans = str((data or {}).get("bg") or "").strip() == "transparent"
    ext = ".mov" if is_trans else ".mp4"
    sig = json.dumps([name, Path(style_css).read_text(), aspect, data, (tpl / "template.html").read_text(),
                      (ROOT / "motion/templates/_shared/ink.js").read_text(),
                      (ROOT / "motion/templates/_shared/base.css").read_text()], ensure_ascii=False, sort_keys=True)
    if (tpl / "runtime.js").is_file():
        sig += (tpl / "runtime.js").read_text(encoding="utf-8")
    if "<!--OD_EFFECTS_NATIVE-->" in (tpl / "template.html").read_text(encoding="utf-8"):
        sig += (ROOT / "motion/templates/_shared/effects-native.js").read_text(encoding="utf-8")
    if name.startswith("effects-viz-gallery--"):
        sig += (ROOT / "motion/templates/_shared/viz-gallery.js").read_text(encoding="utf-8")
    if data.get("_object_events"):
        sig += (ROOT/"motion/templates/_shared/object-events.js").read_text(encoding="utf-8")
    if data.get("_movement"):
        sig += (ROOT/"motion/templates/_shared/movement.js").read_text(encoding="utf-8")
    if name in ("lesson-board","transfer-board","evidence-focus"):
        sig += (ROOT/"motion/templates/_shared/lesson.html").read_text(encoding="utf-8")
    elif data.get("_page_seconds"):
        sig += (ROOT/"motion/templates/_shared/page-window.js").read_text(encoding="utf-8")
    if data.get("_shot_cues"):
        sig += (ROOT/"motion/templates/_shared/shot-cues.js").read_text(encoding="utf-8")
    h = hashlib.md5(sig.encode()).hexdigest()[:12]
    cache = OP.WORK / "render_cache" / f"{name}_{aspect}_{h}{ext}"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        df = cache.with_suffix(".json"); jsave(df, data)
        sh([PY, str(TOOLS / "render_motion.py"), str(tpl), style_css, aspect, str(df), str(cache)])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(cache, out)
    return out


def snapshot_layout(name, style_css, aspect, data, out_png, t=30):
    tpl = OP.template_dir(name)
    tmp = Path(out_png).with_suffix(""); df = tmp.with_suffix(".data.json"); jsave(df, data)
    sh([PY, str(TOOLS / "render_motion.py"), str(tpl), style_css, aspect, str(df), str(tmp), "--snapshot", str(t)])
    f = sorted(tmp.glob("*.png"))[0]; shutil.move(str(f), out_png); shutil.rmtree(tmp, ignore_errors=True); df.unlink()


def stage_layouts(pid, st):
    p = load(pid)
    sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    if not sc: raise Skip("没有文案")
    tracked = TP.active(sc)
    track_count = TE.motions(sys.modules[__name__],pid,p,sc,st) if tracked else 0
    if tracked:
        sc = {**sc,"lines":TP.clean_lines(sc)}
    css, asp = _style_css(p), p["aspect"]
    out = W(pid) / "layouts"; out.mkdir(exist_ok=True); n = 0
    # 12-09：一条视频里换底色。visual.style 单独指定的优先；没指定、且本片用 BotOffice 系列时，按章节轮换章节色（没有章节就每两个版式换一次）
    fam = ["botoffice", "botoffice-pink", "botoffice-yellow", "botoffice-mint", "botoffice-sky", "botoffice-lilac"]
    rotate = style_name(p) in fam and sc.get("style_rotate", p.get("style_rotate", True)) is not False
    chap, chap_of = 1, {}
    for l in sc["lines"]:
        chap = int(l.get("chapter") or chap); chap_of[l["id"]] = chap
    has_ch = bool(sc.get("chapters"))
    aligned = {a["id"]: a for a in (jload(W(pid) / "align.json", []) or [])}
    runs = layout_runs(sc, aligned)
    if runs:
        import rhythm
        import pace_plan
        transcript=jload(W(pid)/"transcript_cut.json",{}) or {}
        tokens=[t for s in transcript.get("segments",[]) for t in s.get("tokens",[])]
        clock=rhythm.project_clock(p,max((a["span_end"] for a in aligned.values()),default=0),tokens,sc,aligned)
        quiet,_=rhythm.protected(sc,aligned)
    continued = {lid for ids in runs.values() for lid in ids[1:]}
    by_id = {line["id"]: line for line in sc["lines"]}
    lays = [] if "motion:1" in p.get("track_mutes", []) else [l for l in sc["lines"] if (l.get("visual") or {}).get("type") == "layout" and l["id"] not in continued]
    def css_for(i, l):
        st_ = (l.get("visual") or {}).get("style")
        if st_ and (ROOT / "motion/styles" / f"{st_}.css").exists(): return str(ROOT / "motion/styles" / f"{st_}.css")
        if rotate:
            k = (chap_of.get(l["id"], 1) - 1) if has_ch else i // 2
            return str(ROOT / "motion/styles" / f"{fam[k % len(fam)]}.css")
        return css
    for i, l in enumerate(lays):
        v = l["visual"]
        ids = runs.get(l["id"])
        data = shot_data(ids, by_id, aligned) if ids else dict(v.get("data") or {})
        if ids:
            data=pace_plan.page_cues(data,aligned[ids[0]]["start"],clock,quiet)
        fx_ = ((packaging_of(p, sc) or {}).get("layouts") or {}).get("title_fx")   # 包装统一的标题入场动效（版式自己写了就不覆盖）
        if fx_: data.setdefault("title_fx", fx_)
        if v["layout"] in ("chapter-bar", "guide-card"): data.setdefault("bg", "transparent")
        is_trans = _layout_is_transparent(p, {**v, "data": data}, v["layout"])
        if is_trans:
            data["bg"] = "transparent"
            target = out / f"{l['id']}.mov"

        else:
            if data.get("bg") == "transparent": data.pop("bg", None)
            target = out / f"{l['id']}.mp4"

        # 时间线按「实际文件后缀」判透明：只留渲染目标这一种文件，别让旧的另一种后缀留下来把判断搞乱
        for ext in (".mp4", ".mov"):
            stale = out / f"{l['id']}{ext}"
            if stale != target and stale.exists(): stale.unlink()
        _log(pid, st, f"　渲染 {l['id']} {v['layout']}{'（透明叠加）' if is_trans else ''}（{i + 1}/{len(lays)}）")
        import motion_versions
        shot = {"id":"S_"+l["id"],"layout":v["layout"]}
        motion_versions.render(sys.modules[__name__],pid,p,shot,css_for(i,l),data,target)
        target.with_suffix(".mp4" if is_trans else ".mov").unlink(missing_ok=True)
        n += 1
    cuts = (jload(W(pid)/"roughcut.json",{}) or {}).get("cuts",[])
    duration = sum((c["src_end"]-c["src_start"])/c.get("speed",1) for c in cuts)
    final = next(reversed(aligned.values()),{})
    if final.get("outro"):
        duration = final["span_end"]
    marks = [(l["chapter"],aligned[l["id"]]["start"]) for l in sc["lines"]
             if l.get("chapter") and l["id"] in aligned]
    chs = chapter_policy.prepare(sys.modules[__name__],pid,p,sc,marks,duration)
    return f"{n + track_count} 个版式" + (f"，{len(chs)} 个章节条" if chs else "")


def stack_bg(P, asp):
    """上屏下人的背景图：包装里 screens.bg = [上方颜色, 下方颜色]，竖向渐变 + 一点颗粒和暗角。"""
    from PIL import Image, ImageFilter
    import random
    cols = (P.get("screens") or {}).get("bg") or ["#141A33", "#5A1A2B"]
    Wd, Ht = CANVAS[asp]
    out = OP.WORK / f"stackbg_{hashlib.md5(json.dumps([cols, asp]).encode()).hexdigest()[:10]}.png"
    if out.exists(): return OP.rel(out)
    c = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in cols]
    im = Image.new("RGB", (Wd, Ht)); px = im.load()
    for y in range(Ht):
        r = y / (Ht - 1); r = r * r * (3 - 2 * r)
        row = tuple(int(c[0][k] + (c[1][k] - c[0][k]) * r) for k in range(3))
        for x in range(Wd): px[x, y] = row
    rnd = random.Random(7); noise = Image.new("L", (Wd // 2, Ht // 2))
    noise.putdata([rnd.randint(0, 255) for _ in range((Wd // 2) * (Ht // 2))])
    noise = noise.resize((Wd, Ht)).filter(ImageFilter.GaussianBlur(0.6))
    im = Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.035)
    out.parent.mkdir(parents=True, exist_ok=True); im.save(out)
    return OP.rel(out)


def frame_png(pid, p):
    import persona as PN
    """竖版装饰框（录屏放在窗口里）。按项目生成，不带旧示例里的栏目名；款式 / 配色可在 project.json 的 frame 里改。"""
    css, st_nm = _style_css(p), style_name(p)
    fr = {"frame": "tape", "palette": "cream", "title": "", "subtitle": "", "brand": PN.handle(), **(p.get("frame") or {})}
    f = W(pid) / f"frame_{hashlib.md5(json.dumps([st_nm, fr], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]}.png"
    if not f.exists():
        snapshot_layout("vertical-frame", css, "9x16", fr, str(f), t=60)
    return OP.rel(f)


def media_dur(f):
    out = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)])
    return float(out.strip() or 0)


def media_dims(f):
    """探测视频/图片的显示宽高 (w, h)，自动处理竖拍旋转标签。失败返回 (0, 0)。"""
    try:
        out = sh(["ffprobe", "-v", "error", "-select_streams", "v:0",
                  "-show_entries", "stream=width,height:stream_tags=rotate:stream_side_data=rotation",
                  "-of", "json", str(f)])
        info = json.loads(out or "{}")
        st0 = (info.get("streams") or [{}])[0]
        w, h = int(st0.get("width") or 0), int(st0.get("height") or 0)
        rot = 0
        tags = st0.get("tags") or {}
        if tags.get("rotate"):
            try: rot = int(float(tags["rotate"]))
            except Exception: rot = 0
        for sd in (st0.get("side_data_list") or []):
            if sd.get("rotation") is not None:
                try: rot = int(float(sd["rotation"]))
                except Exception: pass
        if abs(rot) % 180 == 90:
            w, h = h, w
        return (w, h)
    except Exception:
        return (0, 0)


def _aspect_mismatch(vw, vh, Wd, Ht, thresh=1.25):
    """素材宽高比与目标画布比例差异是否超过阈值（默认 1.25）。"""
    if not vw or not vh or not Wd or not Ht:
        return False
    r_src = float(vw) / float(vh)
    r_can = float(Wd) / float(Ht)
    return max(r_src / r_can, r_can / r_src) > thresh


def _bg_card_mod():
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import bg_card
    return bg_card


def _bg_card_cfg(p):
    return _bg_card_mod().normalize_cfg(p.get("bg_card"))


_cache = {}   # 文件路径 -> (mtime_ns, 大小, 结果)。项目页每 2.5 秒取一次全貌：文件没变就不重复 ffprobe / 读盘解析


def _cached(f, make):
    """按文件读一样东西并缓存，文件变了（修改时间或大小不同）才重读；读不了返回 None。"""
    try:
        st_ = f.stat()
        if _cache.get(str(f), (0, 0, None))[:2] != (st_.st_mtime_ns, st_.st_size):
            _cache[str(f)] = (st_.st_mtime_ns, st_.st_size, make(f))
        return _cache[str(f)][2]
    except Exception:
        return None


def src_view(pid, p):
    """12-21 时间线画布的「原片时间轴」：没有逐句时间的项目（没选文案的口播 / 录屏即口播不选文案 / 成片重剪出方案之前）按主素材自己的时间画。
    给主素材时长、转写的每一句、粗剪保留 / 加速 / 剪掉的区间（都是原片时间）。没有主素材、或文件读不出来时长，返回 None。"""
    f = pdir(pid) / "raw" / p["aroll"] if p.get("aroll") else None
    if not f or not f.exists():
        return None
    d = _cached(f, media_dur)
    if not d or d != d:   # 读不出时长（None / 0 / NaN）
        return None
    r2 = lambda x: round(float(x), 2)
    segs = [{"start": r2(g["start"]), "end": r2(g["end"]), "text": (g.get("text_punct") or g.get("text") or "").strip()[:60]}
            for g in ((_cached(W(pid) / "transcript.json", lambda x: jload(x, {}) or {}) or {}).get("segments") or [])
            if g.get("start") is not None and (g.get("text_punct") or g.get("text"))]
    rc = _cached(W(pid) / "roughcut.json", lambda x: jload(x, {}) or {}) or {}
    return {"dur": r2(d), "segs": segs,
            "cuts": [{"s": r2(c["src_start"]), "e": r2(c["src_end"]), "v": c.get("speed")} for c in (rc.get("cuts") or [])],
            "removed": [{"s": r2(x["start"]), "e": r2(x["end"])} for x in (rc.get("removed") or [])]}


def _cut_clip(src, e, need, out, lid, Wd, Ht, bg_win=None, bg_fit="cover"):
    """素材 / 本地视频 / 静态图片（含 AI 生图）→ 裁成画布或背景卡窗口尺寸的静音片段。图片自动加 1.0→1.08x 缓慢推近动效。"""
    dst = out / f"{lid}.mp4"
    sw, sh_ = media_dims(src)
    if sw and sh_:
        e["src_dims"] = [sw, sh_]
    tw = max(16, int(bg_win["w"]) // 2 * 2) if bg_win else Wd
    th = max(16, int(bg_win["h"]) // 2 * 2) if bg_win else Ht
    fit_mode = bg_fit if bg_win else "cover"
    is_img = src.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
    key = f"{src.name}|{need}|{tw}x{th}|{fit_mode}|{e.get('offset')}|{'img' if is_img else 'vid'}"
    if dst.exists() and e.get("built") == key: return
    if is_img:
        frames = max(30, int(round(float(need) * 30)))
        if fit_mode == "contain":
            zf = f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:black,fps=30,setsar=1,format=yuv420p"
            sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(src), "-t", str(need),
                "-vf", zf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dst)])
        else:
            zf = f"scale={tw*2}:{th*2}:force_original_aspect_ratio=increase,crop={tw*2}:{th*2},zoompan=z='min(1.0+0.08*on/{frames},1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={tw}x{th}:fps=30,setsar=1,format=yuv420p"
            sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", str(need),
                "-vf", zf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dst)])
    else:
        md = media_dur(src); off = e.get("offset")
        if off is None: off = round(max(0.0, min(1.5, (md - need) / 3)), 2) if md > need else 0.0
        vf = (f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:black,fps=30,setsar=1,format=yuv420p"
              if fit_mode == "contain" else
              f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},fps=30,setsar=1,format=yuv420p")
        sh(["ffmpeg", "-v", "error", "-y", "-ss", str(off), "-i", str(src), "-t", str(need),
            "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dst)])
    e["built"] = key


MOTION_CHECK_PROMPT = """这是给短视频渲染的同一支动态图文画面的三帧截图（按时间顺序）。请体检：
1) 有没有大面积的纯绿色色块，或明显没填内容的空白占位框？
2) 有没有文字超出卡片边界、被截断、或互相重叠到看不清？
3) 构图是否大体居中、可读？
只输出 JSON：{"pass": true 或 false, "issues": ["问题1", "问题2"]}（pass 为 false 才写 issues，最多 3 条，中文）。"""


def _motion_check(vid):
    """12-18 动效自检：渲染出的片段抽三帧给视觉模型体检（绿幕空框 / 文字超框 / 构图）。
    返回 (ok, issues)；视觉模型没配或调用失败返回未检查状态——不阻塞流水线，只等于跳过自检。"""
    import ai
    if not ai.config()["tasks"]["motion_check"]:
        return None, ["未开启动效自检"]
    frames = []
    try:
        md = media_dur(vid)
        for i, at in enumerate((0.25, 0.55, 0.85)):
            f = vid.with_name(f"{vid.stem}_chk{i}.jpg")
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{md * at:.2f}", "-i", str(vid), "-frames:v", "1", "-vf", "scale=360:-2", str(f)])
            frames.append(f)
        r = ai.chat_json_msgs("motion_check", [{"role": "user", "content": [ai.image_part(f) for f in frames] +
                                                     [{"type": "text", "text": MOTION_CHECK_PROMPT}]}],
                              retries=0, max_tokens=800, timeout=120)
        if not isinstance(r.get("pass"),bool):
            return None, ["检查结果无效"]
        return r["pass"], [str(x)[:80] for x in (r.get("issues") or [])][:3]
    except Exception:
        return None, ["动效自检失败，请检查模型连接或画面"]
    finally:
        for f in frames:
            try: f.unlink()
            except OSError: pass


def _motion_clip(pid, p, l, e, need, out, prev_layout=""):
    """12-15 动效补位：AI 选一个版式、填上这句的真实内容，渲染成动画片段充当 B-roll。
    产物和素材站片段同路径（work/broll/<句id>.mp4），时间线零改动直接用；版式短了补末帧、长了截掉。
    12-18 自检（项目设置 motion_check，默认开）：
    · 同类信息沿用已建立的版式，体检失败时再换；
    · 渲染后抽三帧给视觉模型体检（绿幕空框 / 文字超框），不合格带着问题重选一次版式重渲；
    · 视觉模型没配或调用失败只跳过视觉检查，不阻塞流水线。检查结果记在 broll.json 的 m_check。"""
    import ai
    import writer as WR
    lid = l["id"]; content_key = f"{lid}|{l.get('text', '')}|{round(need, 1)}"
    title_fx = ((packaging_of(p) or {}).get("layouts") or {}).get("title_fx") or ""
    build_key = f"{content_key}|{style_name(p)}|{p['aspect']}|{title_fx}"
    dst = out / f"{lid}.mp4"
    if e.get("m_mode") == "custom_html" and e.get("m_html"):
        if e.get("m_built") == build_key and dst.exists() and not e.get("stale"): return
        _render_custom_html_clip(pid, p, lid, e["m_html"], need, dst)
        e["m_built"] = build_key
        e["m_layout"] = "custom-html"
        return
    if e.get("m_built") == build_key and dst.exists(): return
    cat = {x["name"]: {v["id"] for v in x.get("vars", [])} | set(x.get("hidden_vars", []))
           for x in (OP.layout_catalog() or {}).get("layouts", [])}

    def pick(avoid=(), issues=()):
        extra = ""
        if prev_layout: extra += f"\n上一个镜头刚用了「{prev_layout}」版式，讲同一对象时优先延续构图，表达任务改变再换。"
        if avoid: extra += "\n不要再选这些版式（刚试过有问题）：" + "、".join(avoid) + "。"
        if issues: extra += "\n上一版画面有这些问题，这次要避免：" + "；".join(issues) + "。"
        r = ai.chat_json("motion", "你给短视频配动态图文画面，只输出 JSON。",
                         f"这句口播：「{l.get('text', '')}」" + (f"（想要的画面：{e.get('zh')}）" if e.get("zh") else "") +
                         f"\n这句在成片里约 {need:.1f} 秒。从下面的版式里选一个最适合把这句内容放上屏幕的，按它的变量填这句的真实内容"
                         "（数字、对比、步骤、清单、金句优先做成版式；纯情绪句用大字标题类）。\n可用版式（名字 + 变量）：\n" + WR.layouts_text()[:12000] +
                         extra + "\n只输出 JSON：{\"layout\": \"版式名\", \"data\": {按变量填}}")
        name = (r.get("layout") or "").strip()
        if name not in cat: raise RuntimeError(f"AI 选的版式「{name or '（空）'}」不在版式库里")
        return name, _clean_layout_data(r.get("data"), cat[name])

    def render():
        data = dict(e["m_data"] or {})
        if title_fx: data.setdefault("title_fx", title_fx)
        render_layout(e["m_layout"], _style_css(p), p["aspect"], data, tmp)

    if not e.get("m_data") or e.get("m_key") != content_key:
        e["m_layout"], e["m_data"], e["m_key"] = *pick(), content_key
    tmp = out / f"{lid}_motion.mp4"
    render()
    used, chk = [e["m_layout"]], {}
    if p.get("motion_check", True):
        ok, iss = _motion_check(tmp)
        chk.update(ok=ok, issues=iss)
        if ok is False:   # 体检不过：带着问题重选一次，再检一次；仍不过就用这版并如实记录
            try:
                e["m_layout"], e["m_data"] = pick(avoid=used, issues=iss)
                render(); used.append(e["m_layout"])
                ok2, iss2 = _motion_check(tmp)
                chk.update(ok=ok2, issues=iss2, fixed=(chk.get("fixed") or "体检不过，已换版式重渲"))
            except Exception:
                chk["fixed"] = "体检不过，重选版式失败"
    e["m_check"] = chk
    md = media_dur(tmp)
    if md < need - 0.05:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", f"tpad=stop_mode=clone:stop_duration={need - md + 0.2:.2f},fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dst)])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-t", f"{need:.2f}", "-vf", "fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(dst)])
    tmp.unlink(missing_ok=True)
    e["m_built"] = build_key


def _layout_vars_prompt(meta):
    """给 AI 填版式变量时的清晰说明：排除 bg（由风格包控制），附带每个变量的 label 与示例格式。"""
    parts = []
    for v in (meta or {}).get("vars") or []:
        vid = v.get("id")
        if not vid or vid == "bg": continue
        lbl = str(v.get("label") or "").strip()[:60]
        dflt = v.get("default")
        ex = ""
        if dflt not in (None, ""):
            s = dflt if isinstance(dflt, str) else json.dumps(dflt, ensure_ascii=False)
            ex = f"（示例：{s[:120]}）"
        parts.append(f"- {vid}：{lbl}{ex}")
    return "\n".join(parts) if parts else "（无变量）"


def _clean_layout_data(data, allowed):
    """过滤版式变量，并清洗非法的 bg（只允许 paper / green / white / transparent，避免 AI 填 CSS 渐变导致 DOM classList 报错）。"""
    out = {}
    for k, v in (data or {}).items():
        if k not in allowed: continue
        if k == "bg":
            sv = str(v or "").strip()
            if sv in ("paper", "green", "white", "transparent"): out["bg"] = sv
            continue
        out[k] = v
    return out



_CUSTOM_HTML_SYS = """你是顶尖的动态图形（Motion Graphics）前端动画工程师，为 OneDraft 短视频生成独立的单文件 HTML 动效模板（由无头浏览器按帧渲染为视频）。
只输出合法 JSON：{"html": "完整 HTML 代码", "summary": "一句中文说明"}。
必须严格遵守以下渲染协议：
1. 必须包含 <div id="root" data-width="__W__" data-height="__H__" data-duration="__DUR__"> 容器，根样式宽高使用 __W__px 和 __H__px（渲染器会自动替换为实际画布像素与时长，如 1080px × 1920px 或 1920px × 1080px）。
2. 引入同目录公共样式与 GSAP：<link rel="stylesheet" href="base.css">、<link rel="stylesheet" href="style.css"> 与 <script src="gsap.min.js"></script>（不要写 ../_shared/；也可在 <style> 中使用主题 CSS 变量 var(--paper)、var(--card)、var(--ink)、var(--marker)、var(--pen-red)、var(--shadow-color)）。
3. 必须注册时间轴：window.__timelines = window.__timelines || {}; const tl = gsap.timeline({ paused: true }); ... window.__timelines['root'] = tl;
4. 禁止使用外部网络字体/图片/CDN 链接（渲染环境离线），矢量图形请直接用内联 <svg> + CSS/GSAP 动画实现。
5. 文字排布必须清晰可读，留足安全边距（四周至少 8% 留白，竖屏底部留出 18% 给字幕），大字标题简洁有力，动画节奏紧凑流畅（进场 → 强调 → 稳定停留）。"""


def _validate_custom_html(html_code):
    code = (html_code or "").strip()
    if not code:
        raise ValueError("AI 未生成有效的 HTML 代码")
    if 'id="root"' not in code and "id='root'" not in code:
        raise ValueError('生成的 HTML 缺少 id="root" 容器')
    if "__timelines" not in code:
        raise ValueError("生成的 HTML 缺少 window.__timelines['root'] 时间轴注册")
    return code


def _generate_custom_html(l, p, need, prompt="", prev_issues=None):
    import ai
    asp = p.get("aspect", "9x16")
    W_px, H_px = CANVAS.get(asp, (1080, 1920))
    orient = "竖屏 9:16（底部预留字幕安全区）" if H_px > W_px else "横屏 16:9"
    retry_note = ""
    if prev_issues:
        retry_note = "\n\n【上一版视觉自检发现以下问题，请务必修复】：\n- " + "\n- ".join(str(x) for x in prev_issues)
    user_msg = (
        f"画幅：{orient}（{W_px}×{H_px}），时长约 {need:.1f} 秒。\n"
        f"当前风格包：{style_name(p)}（请优先使用 var(--paper)、var(--card)、var(--ink)、var(--marker)、var(--pen-red) 等 CSS 变量以融入全片风格）。\n"
        f"这句口播：「{l.get('text', '')}」\n"
        + (f"用户的创意与动效要求：{prompt}\n" if prompt else "请根据这句口播的核心信息，自由设计最有表现力的动态图文 / 信息图 / SVG 动画。\n")
        + "注意：不要照搬单一模板，请用精致的排版层级、内联 SVG 图形、GSAP 弹性/缓动时间轴，确保在 0.3s 内出现视觉主体，在总时长内节奏完整。"
        + retry_note
    )
    r = ai.chat_json("motion_html", _CUSTOM_HTML_SYS, user_msg)
    html_code = _validate_custom_html((r or {}).get("html") or "")
    return html_code, (r or {}).get("summary") or "AI 自由编写 HTML 动效"


def _render_custom_html_clip(pid, p, lid, html_code, need, out_mp4):
    """把自定义 HTML 动效代码写入项目临时模板目录，调用 render_motion.py 渲染并规整到 need 秒。"""
    code = _validate_custom_html(html_code)
    out_dir = W(pid) / "broll"
    out_dir.mkdir(parents=True, exist_ok=True)
    tpl_dir = out_dir / f"_html_{lid}"
    tpl_dir.mkdir(parents=True, exist_ok=True)
    shared_dir = ROOT / "motion/templates/_shared"
    if shared_dir.exists():
        local_shared = out_dir / "_shared"
        if not local_shared.exists():
            shutil.copytree(shared_dir, local_shared, dirs_exist_ok=True)
    (tpl_dir / "template.html").write_text(code, encoding="utf-8")
    df = tpl_dir / "data.json"
    jsave(df, {"_shot_seconds": need})
    tmp = out_dir / f"{lid}_custom_raw.mp4"
    sh([PY, str(TOOLS / "render_motion.py"), str(tpl_dir), _style_css(p), p["aspect"], str(df), str(tmp)])
    md = media_dur(tmp)
    if md < need - 0.05:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf",
            f"tpad=stop_mode=clone:stop_duration={need - md + 0.2:.2f},fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out_mp4)])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-t", f"{need:.2f}", "-vf", "fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out_mp4)])
    tmp.unlink(missing_ok=True)
    return out_mp4


def motion_craft(pid, b):
    """12-18 动效工坊：单句精修（时间线画布详情栏「重新生成动效」）。两段式：
    draft：按提示词 / 指定版式（空 = 让 AI 选）渲染一版预览到 work/broll/<句id>_draft.mp4，不碰正式产物；
    apply：把刚预览的这版落地为正式动效（挪成 work/broll/<句id>.mp4 + 写回 broll.json），
    采纳后页面自动点时间线工具条的「按现在的选择重新剪」（broll 阶段会因 m_built 缓存直接跳过重渲，只重跑时间线→预览）。"""
    import ai
    import writer as WR
    lid = (b.get("id") or "").strip()
    p = load(pid); sc = _script(pid, p)
    if not sc: raise ValueError("这个项目没有文案")
    l = next((x for x in sc["lines"] if x["id"] == lid), None)
    if not l: raise ValueError(f"找不到句子 {lid}")
    S = jload(W(pid) / "broll.json", {}) or {}
    e = S.setdefault(lid, {})
    a = {x["id"]: x for x in (jload(W(pid) / "align.json", []) or [])}.get(lid)
    need = round(max(1.0, (a["span_end"] - a["start"]) if a else 3.0) + 0.3, 2)
    lays = (OP.layout_catalog() or {}).get("layouts", [])
    by_lay = {x["name"]: x for x in lays}
    cat = {x["name"]: {v["id"] for v in x.get("vars", [])} | set(x.get("hidden_vars", [])) for x in lays}
    out = W(pid) / "broll"; out.mkdir(exist_ok=True)
    draft = out / f"{lid}_draft.mp4"
    title_fx = ((packaging_of(p, sc) or {}).get("layouts") or {}).get("title_fx") or ""
    if b.get("act") == "save_to_library":
        html_src = (b.get("html") or (e.get("m_draft") or {}).get("html") or e.get("m_html") or "").strip()
        html_src = _validate_custom_html(html_src)
        raw_slug = (b.get("name") or b.get("id_slug") or f"custom-{lid.lower()}-{int(time.time()) % 10000}").strip().lower()
        slug = re.sub(r"[^a-z0-9-]+", "-", raw_slug).strip("-")
        if not slug or len(slug) < 2:
            raise ValueError("版式 ID 需要至少 2 个小写字母/数字/连字符")
        dst = OP.custom_templates_dir() / slug
        if dst.exists() and not b.get("overwrite"):
            raise ValueError(f"素材库已存在同名版式「{slug}」，请换一个 ID 或勾选覆盖")
        dst.mkdir(parents=True, exist_ok=True)
        (dst / "template.html").write_text(html_src, encoding="utf-8")
        (dst / "examples").mkdir(exist_ok=True)
        jsave(dst / "examples" / "demo.json", b.get("demo_data") or {})
        label = (b.get("label") or f"自定义动效·{lid}").strip()
        meta_obj = {
            "label": label,
            "duration": round(float(b.get("duration") or need or 4.0), 1),
            "tone": (b.get("tone") or "AI自定义").strip(),
            "intents": b.get("intents") if isinstance(b.get("intents"), list) else [],
            "when": (b.get("when") or (e.get("m_draft") or {}).get("prompt") or e.get("m_prompt") or l.get("text", "")[:40]).strip(),
            "custom": True,
        }
        jsave(dst / "meta.json", meta_obj)
        import os as _os, sys as _sys
        if not getattr(OP, "IS_FROZEN", False) and _os.access(ROOT / "motion" / "catalog", _os.W_OK):
            td = str(ROOT / "motion" / "tools")
            if td not in _sys.path: _sys.path.insert(0, td)
            try:
                import layout_catalog
                layout_catalog.main()
            except Exception:
                pass
        return {"ok": True, "id": slug, "label": label, "msg": f"已存入素材库版式「{label}」（{slug}）"}
    if b.get("apply"):
        d = e.get("m_draft")
        if not d: raise ValueError("先渲染一版预览再采纳")
        if not draft.exists(): raise ValueError("预览文件不见了，重新渲染一版再采纳")
        import motion_versions
        if e.get("motion"):
            motion_versions.record_broll(sys.modules[__name__],pid,p,lid,e.get("m_layout"),out / f"{lid}.mp4")
        shutil.move(str(draft), str(out / f"{lid}.mp4"))
        motion_versions.record_broll(sys.modules[__name__],pid,p,lid,d.get("layout") or "custom-html",out / f"{lid}.mp4")
        content_key = f"{lid}|{l.get('text', '')}|{round(need, 1)}"
        build_key = f"{content_key}|{style_name(p)}|{p['aspect']}|{title_fx}"
        if d.get("mode") == "custom_html":
            (out / f"{lid}_custom.html").write_text(d.get("html") or "", encoding="utf-8")
            e.update(m_mode="custom_html", m_layout="custom-html", m_html=d.get("html") or "", m_data={},
                     m_prompt=d.get("prompt", ""), m_check=d.get("check"), m_built=build_key, m_key=content_key,
                     motion=True, off=False, m_why="AI 自由 HTML 动效", err="", stale=True)
        else:
            e.update(m_mode="template", m_layout=d["layout"], m_data=d["data"], m_prompt=d.get("prompt", ""),
                     m_built=build_key, m_key=content_key, motion=True, off=False, m_why="工坊精修", err="", stale=True)
            e.pop("m_html", None)
            e.pop("m_check", None)
        e.pop("pick", None)
        jsave(W(pid) / "broll.json", S)
        return {"ok": True, "msg": "已采纳这版动效", "layout": d["layout"], "mode": d.get("mode", "template")}
    mode = (b.get("mode") or "template").strip()
    if mode == "custom_html":
        prompt = (b.get("prompt") or "").strip()
        html_code, summary = _generate_custom_html(l, p, need, prompt=prompt)
        _render_custom_html_clip(pid, p, lid, html_code, need, draft)
        chk_ok, chk_issues = None, ["未执行动效自检"]
        if p.get("motion_check", True):
            try:
                chk_ok, chk_issues = _motion_check(draft)
                if chk_ok is False and chk_issues:
                    html_code, summary = _generate_custom_html(l, p, need, prompt=prompt, prev_issues=chk_issues)
                    _render_custom_html_clip(pid, p, lid, html_code, need, draft)
                    chk_ok, chk_issues = _motion_check(draft)
            except Exception:
                chk_ok, chk_issues = None, ["未执行动效自检"]
        chk = {"ok": chk_ok, "issues": list(chk_issues or [])}
        e["m_draft"] = {"mode": "custom_html", "layout": "custom-html", "html": html_code, "data": {}, "prompt": prompt, "check": chk}
        jsave(W(pid) / "broll.json", S)
        return {"ok": True, "mode": "custom_html", "layout": "custom-html", "summary": summary, "html": html_code,
                "need": need, "check": chk, "preview": f"/files/projects/{pid}/work/broll/{lid}_draft.mp4?v={int(time.time())}"}
    prompt = (b.get("prompt") or "").strip()
    layout = (b.get("layout") or "").strip()
    if layout and layout not in cat: raise ValueError(f"版式「{layout}」不在版式库里")
    if layout:
        meta = by_lay.get(layout) or {}
        r = ai.chat_json("motion", "你给短视频填动态图文内容，只输出 JSON。",
                         f"这句口播：「{l.get('text', '')}」" + (f"\n想要的画面 / 要求：{prompt}" if prompt else "") +
                         f"\n使用版式「{layout}」（{meta.get('label', '')}），变量说明与格式示例：\n{_layout_vars_prompt(meta)}"
                         "\n严格按照示例的字段名和数据结构（数组/对象）填这句的真实内容，不要填 bg 字段。只输出 JSON：{\"data\": {按变量填}}")
        data = _clean_layout_data(r.get("data"), cat[layout])
    else:
        cand_txt = ""
        try:
            an = motion_analyze(pid, {"id": lid, "prompt": prompt})
            recs = an.get("recommendations") or []
            if recs:
                rows_txt = []
                for rc in recs:
                    meta = by_lay.get(rc["name"]) or {}
                    vs = "；".join(f"{v['id']}={v.get('label', '')[:50]}" for v in meta.get("vars", []) if v.get("id") != "bg")
                    rows_txt.append(f"- {rc['name']}（{rc['label']} · {rc.get('tone', '')}）：{rc.get('when', '')}｜变量：{vs or '无'}")
                cand_txt = f"决策库判定意图：「{an.get('intent_name', '')}」（{an.get('reason', '')}），推荐动效提示词：{an.get('prompt', '')}\n候选版式（优先从中选一个）：\n" + "\n".join(rows_txt)
                if not prompt and an.get("prompt"): prompt = an["prompt"]
        except Exception:
            cand_txt = ""
        r = ai.chat_json("motion", "你给短视频配动态图文画面，只输出 JSON。",
                         f"这句口播：「{l.get('text', '')}」" + (f"\n想要的画面 / 要求：{prompt}" if prompt else "") +
                         f"\n这句在成片里约 {need:.1f} 秒。从下面的版式里选一个最适合把这句内容放上屏幕的，按它的变量填这句的真实内容"
                         "（数字、对比、步骤、清单、金句优先做成版式；纯情绪句用大字标题类；不要填 bg 字段）。\n" + (cand_txt or ("可用版式（名字 + 变量）：\n" + WR.layouts_text()[:12000])) +
                         "\n只输出 JSON：{\"layout\": \"版式名\", \"data\": {按变量填}}")
        layout = (r.get("layout") or "").strip()
        if layout not in cat: raise ValueError(f"AI 选的版式「{layout or '（空）'}」不在版式库里")
        data = _clean_layout_data(r.get("data"), cat[layout])
    render_data = dict(data)
    if title_fx: render_data.setdefault("title_fx", title_fx)
    tmp = out / f"{lid}_draft_raw.mp4"
    render_layout(layout, _style_css(p), p["aspect"], render_data, tmp)
    md = media_dur(tmp)
    if md < need - 0.05:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", f"tpad=stop_mode=clone:stop_duration={need - md + 0.2:.2f},fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(draft)])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-t", f"{need:.2f}", "-vf", "fps=30,format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(draft)])
    tmp.unlink(missing_ok=True)
    e["m_draft"] = {"layout": layout, "data": data, "prompt": prompt}
    jsave(W(pid) / "broll.json", S)
    return {"ok": True, "layout": layout, "data": data, "need": need,
            "preview": f"/files/projects/{pid}/work/broll/{lid}_draft.mp4"}


def stage_broll(pid, st):
    """导演稿里 visual.type = broll 的句子：去 Pexels / Pixabay 搜、（可选）AI 看预览帧挑片、下载，裁成画布尺寸的静音片段。
    12-15 起没有素材可用时自动用 AI 动效补位（work/broll/<id>.mp4 同路径，时间线无感）。
    状态存 work/broll.json：每句的搜索词、候选、选中的素材、是否关掉、本地替换文件。项目页时间线画布里逐句改素材，改的也是它。"""
    import media as MD
    p = load(pid); sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    if not sc: raise Skip("没有文案")
    if TP.active(sc):
        return TE.sources(sys.modules[__name__],pid,p,sc)
    al = {a["id"]: a for a in (jload(W(pid) / "align.json", []) or [])}
    lines = [l for l in sc["lines"] if (l.get("visual") or {}).get("type") == "broll" and l["id"] in al]
    S = jload(W(pid) / "broll.json", {}) or {}
    off = set(p.get("track_mutes", []))
    if TTS(p) and "materials" not in off:   # 配音 + 素材：没有真人画面，导演稿里本该出镜的句子也自动配素材（AI 一次给出搜索词）
        plain = [l for l in sc["lines"] if l["id"] in al and (l.get("visual") or {}).get("type") in (None, "aroll") and (l.get("text") or "").strip() not in ("", "—", "-")]
        need_q = [l for l in plain if not (S.get(l["id"]) or {}).get("query")]
        if need_q:
            try:
                import ai
                r = ai.chat_json("material_batch", "你给短视频配素材站空镜，只输出 JSON。",
                                 "下面每句口播配一个 Pexels 英文搜索词（1–3 个词，写镜头里能拍到的具体东西，不要品牌、名人），再给一个备用词。"
                                 "输出 {\"L1\": [\"主词\", \"备用词\"], ...}\n" + "\n".join(f"{l['id']}：{l['text']}" for l in need_q))
                for l in need_q:
                    qs = [q for q in (r.get(l["id"]) or []) if isinstance(q, str) and q.strip()]
                    if qs: S.setdefault(l["id"], {}).update(query=qs[0], alt=qs[1:], auto=True)
            except Exception as ex:
                _log(pid, st, f"自动补素材搜索词没成功：{ex}")
        lines += [l for l in plain if (S.get(l["id"]) or {}).get("auto")]
    lines = [l for l in lines if ("motion:1" if (S.get(l["id"]) or {}).get("motion") else "materials") not in off]
    if not lines: raise Skip("导演稿里没有配素材的句子")
    if not MD.public_config()["ready"] and not any((S.get(l["id"]) or {}).get("local") or (S.get(l["id"]) or {}).get("motion") for l in lines):
        if "motion:1" in off:
            raise Skip("素材站未配置，动效轨已关闭")
        for l in lines:   # 12-15 没 Key 也有兜底：这些句直接动效补位，不再整个阶段跳过
            S.setdefault(l["id"], {}).update(motion=True, m_why="没填素材站 Key，AI 用动效补")
        jsave(W(pid) / "broll.json", S)
    c = MD.config(); Wd, Ht = CANVAS[p["aspect"]]; out = W(pid) / "broll"; out.mkdir(exist_ok=True)
    bgc = _bg_card_cfg(p)
    bg_win = None
    if "bgcard" not in off and bgc["enabled"] and bgc["broll_mode"] != "full":
        aroll_dims = media_dims(pdir(pid) / "raw" / p["aroll"]) if (p.get("aroll") and not TTS(p)) else (0, 0)
        bg_win = _bg_card_mod().compute_window(bgc, p["aspect"], aroll_dims)
    def _broll_framed(src_f):
        if not bg_win:
            return False
        if bgc["broll_mode"] == "frame":
            return True
        sw, sh_ = media_dims(src_f)
        return _aspect_mismatch(sw, sh_, Wd, Ht)
    ok, miss, prev_layout = 0, [], ""   # 给后续动效提供构图参考
    for l in lines:
        a = al[l["id"]]; v = l.get("visual") or {}; need = round(max(1.0, a["span_end"] - a["start"]) + 0.3, 2)
        e = S.setdefault(l["id"], {}); e.update(text=l.get("text", ""), need=need, zh=v.get("zh", ""))
        if not e.get("query"): e["query"] = v.get("query") or ""
        if "alt" not in e: e["alt"] = v.get("alt") or []
        if e.get("off"): continue
        try:
            import motion_versions
            if e.get("motion"):
                motion_versions.record_broll(sys.modules[__name__],pid,p,l["id"],e.get("m_layout"),out / (l["id"]+".mp4"))
                e["bg_framed"] = False
                _motion_clip(pid, p, l, e, need, out, prev_layout=prev_layout)
            elif e.get("local"):
                src = pdir(pid) / "raw" / e["local"]
                if not src.exists(): raise RuntimeError(f"本地文件 {e['local']} 不见了")
                uf = _broll_framed(src); e["bg_framed"] = uf
                _cut_clip(src, e, need, out, l["id"], Wd, Ht, bg_win=bg_win if uf else None, bg_fit=bgc["fit"])
            else:
                if not e.get("pick"):
                    cands = []
                    for q in [e["query"]] + list(e["alt"]):
                        if q: cands = MD.search(q, p["aspect"], need)
                        if cands: break
                    e["cands"] = cands[:12]
                    long_ = [x for x in cands if x["dur"] >= need] or cands
                    if not long_ and "motion:1" in off:
                        raise RuntimeError("没有匹配素材，动效轨已关闭")
                    if not long_:   # 12-15 搜不到不再报错：动效兜底，之后在时间线画布里改词重搜还能换回真素材
                        e["motion"] = True; e["m_why"] = f"「{e['query'] or '这句'}」没搜到合适素材，AI 用动效补"
                    else:
                        if c.get("ai_pick"): pick, why = MD.ai_pick(l.get("text", ""), long_, v.get("zh", ""), W(pid) / "broll")
                        else: pick, why = long_[0], "素材站排第一的"
                        if pick: e["pick"], e["why"] = pick, why
                if e.get("motion"):
                    e["bg_framed"] = False
                    _motion_clip(pid, p, l, e, need, out, prev_layout=prev_layout)
                else:
                    if not e.get("pick"): raise RuntimeError("没挑到合适的素材：到项目页的时间线里点这句的素材块，换个搜索词或点「用 AI 动效」")
                    src = MD.fetch(e["pick"])
                    uf = _broll_framed(src); e["bg_framed"] = uf
                    _cut_clip(src, e, need, out, l["id"], Wd, Ht, bg_win=bg_win if uf else None, bg_fit=bgc["fit"])
            if e.get("motion"):
                motion_versions.record_broll(sys.modules[__name__],pid,p,l["id"],e.get("m_layout"),out / (l["id"]+".mp4"))
            e["err"] = ""; e.pop("stale", None); ok += 1   # 12-20 这句按现在的选择重新出了片段，「改过没重剪」的记号清掉
        except Exception as ex:
            e["err"] = str(ex)[:240]; miss.append(l["id"])
        if e.get("motion") and e.get("m_layout"): prev_layout = e["m_layout"]
        jsave(W(pid) / "broll.json", S)
    nm = sum(1 for l in lines if (S.get(l["id"]) or {}).get("motion") and not (S.get(l["id"]) or {}).get("off"))
    return f"配好 {ok} 段素材" + (f"（其中动效 {nm} 段）" if nm else "") + (f"；{len(miss)} 句没配上（{'、'.join(miss)}），先用口播画面" if miss else "")


def stage_timeline(pid, st):
    if st.get("source_dirty"):
        raise ValueError("主素材、配音或录制方式已变，请先从转写开始重新剪辑")
    p = load(pid); asp = p["aspect"]; Wd, Ht = CANVAS[asp]; portrait = Ht > Wd
    rel = lambda f: OP.rel(f)
    rc = jload(W(pid) / "roughcut.json")
    if not rc or not rc.get("cuts"):
        raise RuntimeError("还没有粗剪结果：请先点「一键剪辑」，或先完成「转写口播 → 粗剪」")
    if not p.get("aroll"):
        raise RuntimeError("还没有主视频/配音文件：请先完成「转写口播」或点「一键剪辑」")
    if TTS(p) and p.get("aroll") == "配音口播.mp4" and p.get("tts_bg") != "black":
        aud_f = pdir(pid) / "raw" / (p.get("voice_audio") or "配音.mp3")
        if aud_f.exists():
            import uuid
            dest = pdir(pid)/"raw"/f"配音口播-{uuid.uuid4().hex[:12]}.mp4"
            _tts_wrap(pid,p,aud_f,dest)
            p = {**p,"aroll":dest.name,"tts_bg":"black"}
            save(pid,p)
    total = sum((c["src_end"] - c["src_start"]) / c.get("speed", 1.0) for c in rc["cuts"])
    al = TE._align(sys.modules[__name__],pid)
    last_row = next(reversed(al.values()),{})
    card = last_row.get("outro")
    if card:
        total = last_row["span_end"]
    sc_mode = SC(p)
    tl = {"name": p["title"], "canvas": asp, "duration": round(total, 2),
          "aroll": {"src": rel(pdir(pid) / "raw" / p["aroll"]), "roughcut": rel(W(pid) / "roughcut.json"),
                    "look": {"preset": p.get("look", "口播·常用")} if p.get("look") else None, "pip": {"shape": "roundrect"}, "pip_spans": [], "camera_spans": []},
          "captions": {"src": rel(W(pid) / "captions.json")},
          "narration": {"transcript": rel(W(pid) / "transcript_cut.json")},
          "overlays": [], "titles": [], "sfx": [], "sfx_auto": {"titles": False}}
    bgc = _bg_card_cfg(p)
    bg_res = None; bg_win = None
    off = set(p.get("track_mutes", []))
    if bgc["enabled"] and "bgcard" not in off:
        aroll_dims = media_dims(pdir(pid) / "raw" / p["aroll"]) if (p.get("aroll") and not TTS(p)) else (0, 0)
        bg_res = _bg_card_mod().render_bg_card(bgc, asp, aroll_dims, cache_dir=OP.WORK / "render_cache" / "bgcard")
        bg_win = bg_res["window"]
        tl["background"] = {"loop": rel(Path(bg_res["loop"]))}
        if not TTS(p):
            tl["aroll"]["window"] = bg_win
            tl["aroll"]["fit"] = bgc["fit"]
    if sc_mode:
        A = tl["aroll"]; A["track"] = "讲解录屏"; A["look"] = {}
        A["pip"] = {"shape": "roundrect"}
        if not bg_res:
            if portrait:   # 竖版：横屏录屏放进装饰框窗口；装饰框作为背景垫在下面
                A["window"] = {"x": 40, "y": 470, "w": 1000, "h": 750}
                tl["background"] = {"still": frame_png(pid, p)}
            else:
                A["fill"] = "blur"
        if p.get("camera"):
            A["pip_src"] = rel(pdir(pid) / "raw" / p["camera"]); A["pip_offset"] = p.get("camera_offset", 0)
            if p.get("look"): A["pip_look"] = {"preset": p["look"]}
    if p.get("bgm"): tl["bgm"] = {"music": p["bgm"], "volume": p.get("bgm_volume", 0.22), "gap_volume": p.get("bgm_volume", 0.22) * 2}
    sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    track_doc = sc if TP.active(sc) else None
    if track_doc:
        sc = {**sc,"lines":TP.clean_lines(sc)}
    frames, screens, layouts, chapters, brolls = [], [], [], [], []
    try: KW_TOKS = [t_ for g_ in (jload(W(pid) / "transcript_cut.json", {}) or {}).get("segments", []) for t_ in g_.get("tokens", [])]
    except Exception: KW_TOKS = []
    BS = jload(W(pid) / "broll.json", {}) or {}
    if track_doc:
        BS = {}
    PKG = packaging_of(p, sc) or {}
    STK = (PKG.get("screens") or {}).get("layout") == "stack" and portrait and not sc_mode   # 上屏下人：录屏在上、口播小窗在下居中
    STK_WIN = {"x": 0, "y": 130, "w": 1080, "h": 760}
    if sc:
        lines = [l for l in sc["lines"] if l["id"] in al]
        runs = layout_runs(sc, al)
        continued = {lid for ids in runs.values() for lid in ids[1:]}
        cur_ch = None
        for l in lines:
            a = al[l["id"]]; v = l.get("visual") or {}; t0, t1 = a["start"], a["span_end"]
            if v.get("type") == "layout" and l["id"] not in continued and "motion:1" not in off:
                want_trans = _layout_is_transparent(p, v, v.get("layout", ""))
                f_mov = W(pid) / "layouts" / f"{l['id']}.mov"
                f_mp4 = W(pid) / "layouts" / f"{l['id']}.mp4"
                f = f_mov if (want_trans and f_mov.exists()) else (f_mp4 if f_mp4.exists() else f_mov)
                if f.exists():
                    import motion_versions
                    f = motion_versions.resolve(sys.modules[__name__],pid,p,"S_"+l["id"],f)
                    du = media_dur(f)
                    if l["id"] in runs:
                        du = min(du, al[runs[l["id"]][-1]]["span_end"] - t0)
                    elif (sc.get("edit_design") or {}).get("hold_layouts") is True:
                        du = min(du, t1 - t0)
                    elif sc_mode: du = min(du, max(2.5, a["end"] + 0.8 - t0))   # 录屏即口播：版式只在说这句时出现，别挡操作
                    actual_trans = f.suffix.lower() == ".mov" or (v.get("data") or {}).get("bg") == "transparent"
                    actual_green = (v.get("data") or {}).get("bg") == "green" and not actual_trans
                    over = actual_trans or actual_green
                    blend = "alpha" if actual_trans else ("chroma" if actual_green else "normal")
                    layouts.append({"src": rel(f), "start": t0, "dur": du, "id": l["id"], "over": over, "blend": blend})
            elif v.get("type") == "broll" or (TTS(p) and v.get("type") in (None, "aroll") and (BS.get(l["id"]) or {}).get("auto")):
                f = W(pid) / "broll" / f"{l['id']}.mp4"
                be = BS.get(l["id"]) or {}
                if f.exists() and not be.get("off") and ("motion:1" if be.get("motion") else "materials") not in off:
                    if be.get("motion"):
                        import motion_versions
                        f = motion_versions.resolve(sys.modules[__name__],pid,p,"S_"+l["id"],f)
                    bf = False
                    if bg_res and not be.get("motion") and bgc["broll_mode"] != "full":
                        if bgc["broll_mode"] == "frame":
                            bf = True
                        elif "bg_framed" in be:
                            bf = bool(be["bg_framed"])
                        else:
                            sd = be.get("src_dims")
                            sw, sh_ = (sd[0], sd[1]) if (isinstance(sd, list) and len(sd) == 2) else media_dims(f)
                            bf = _aspect_mismatch(sw, sh_, Wd, Ht)
                    bi_ = {"src": rel(f), "start": t0, "dur": min(media_dur(f), max(0.5, t1 - t0)), "id": l["id"]}
                    if bf:
                        bi_.update(window=bg_win, fit=bgc["fit"], _bg_framed=True)
                    brolls.append(bi_)
            elif v.get("type") == "screen" and not sc_mode and "screen_shots" not in off:
                k = screen_key(l)
                slots = screen_slots((p.get("screens") or {}).get(k))
                if slots:
                    screens.append({"srcs": [rel(pdir(pid) / "raw" / fn) for fn, _ in slots], "starts": [s0 for _, s0 in slots],
                                    "start": t0, "end": t1, "key": k, "id": l["id"]})
            tl["titles"].extend(caption_effects.keyword_titles(l,KW_TOKS,t0,min(t1,total),portrait))
            if v.get("title"):
                tl["titles"].append({"text": v["title"]["text"], "preset": v["title"].get("preset", "撞色描边"), "_own": bool(v["title"].get("preset")),
                                     "start": t0, "end": min(t1, t0 + 3.5), "y": 330 if portrait else 150})
            for snd in l.get("sfx", []):
                tl["sfx"].append({"sound": snd, "at": round(t0 + 0.05, 2), "why": f"文案 {l['id']}"})
            is_aroll_vis = v.get("type") in (None, "aroll") or (v.get("type") == "layout" and (_layout_is_transparent(p, v, v.get("layout", "")) or (v.get("data") or {}).get("bg") == "green"))
            if is_aroll_vis and t1 - t0 >= 1.5:
                tl.setdefault("_fxcand", []).append({"id": l["id"], "t0": round(t0, 2), "t1": round(t1, 2), "text": l.get("text", ""), "role": l.get("role"), "has": bool(l.get("aroll_fx"))})
            fx = l.get("aroll_fx")   # 口播画面特效（剪映人物特效，如「手绘描边」= 人物白边描边）：名字，或 {name, dur}
            if fx:
                fx = {"name": fx} if isinstance(fx, str) else dict(fx)
                tl.setdefault("effects", []).append({"name": fx["name"], "start": round(t0, 2), "end": round(t0 + float(fx.get("dur", t1 - t0)), 2), "why": f"文案 {l['id']}"})
            cam_ = l.get("camera")   # 出镜运镜：punch_in（硬切放大 1.15x）/ push_in（缓推 1.0→1.12x）/ pull_out（缓拉 1.12→1.0x）
            planned_camera = isinstance(cam_, dict) and cam_.get("planned")
            if cam_ and not planned_camera and not sc_mode and not TTS(p) and is_aroll_vis:
                cm = {"mode": cam_} if isinstance(cam_, str) else dict(cam_)
                mode = (cm.get("mode") or "").strip()
                if mode in ("punch_in", "push_in", "pull_out"):
                    sp_c = {"mode": mode, "start": round(t0, 2), "end": round(t1, 2), "id": l["id"]}
                    if mode == "punch_in":
                        sp_c["scale"] = float(cm.get("scale") or 1.15)
                    elif mode == "push_in":
                        sp_c["from"] = float(cm.get("from") or 1.0)
                        sp_c["to"] = float(cm.get("to") or 1.12)
                    else:
                        sp_c["from"] = float(cm.get("from") or 1.12)
                        sp_c["to"] = float(cm.get("to") or 1.0)
                    tl["aroll"]["camera_spans"].append(sp_c)
            stk = l.get("sticker")   # 导演稿手写贴纸：名字，或 {name, pos, dur, at(相对本句秒)}
            if stk:
                stk = {"name": stk} if isinstance(stk, str) else dict(stk)
                stk["at"] = round(t0 + float(stk.pop("at", 0.3)), 2); stk.setdefault("why", f"文案 {l['id']}")
                tl.setdefault("stickers", []).append(stk)
            if l.get("role") in ("cta", "pitfall"):
                tl.setdefault("_roles", []).append((l["role"], round(t0, 2), l["id"]))
            if l.get("chapter"):
                chapters.append((l["chapter"], t0))
            if l.get("transition") and t0 > 0.5:   # 12-10 导演稿逐段写转场：{"transition": "名字"} 或 {name, dur}；写了就用它，不用包装轮换的
                trx = {"name": l["transition"]} if isinstance(l["transition"], str) else dict(l["transition"])
                tl.setdefault("_ltrs", []).append({"at": round(t0, 2), "name": trx["name"], "dur": trx.get("dur"), "manual":trx.get("manual") is True, "why": f"导演稿 {l['id']}"})
        # 同一录屏连续几句：合并成一段，从录屏开头接着播
        merged = []
        for s_ in screens:
            if merged and merged[-1]["key"] == s_["key"] and abs(merged[-1]["end"] - s_["start"]) < 0.6:
                merged[-1]["end"] = s_["end"]
            else:
                merged.append(dict(s_))
        offs, key_started, slot_i = {}, {}, {}   # 12-15 游标按「文件」共享：一条录屏填多个位时接着播，不再从头重放
        seg_out = []                              # 12-18 一位配多条录屏：按列表顺序接续，上一条播完自动换下一条（从它自己的起点起）
        for s_ in merged:
            srcs, starts, key = s_["srcs"], s_["starts"], s_["key"]
            key_first = not key_started.get(key); idx = slot_i.get(key, 0)
            need, at = s_["end"] - s_["start"], s_["start"]
            while need > 0.05:
                if idx >= len(srcs): idx = len(srcs) - 1   # 素材用尽：钉在最后一条上
                src = srcs[idx]
                o = offs.get(src)
                if o is None: o = starts[idx] or 0.0
                elif key_first and starts[idx]: o = starts[idx]   # 位首次用素材且配了起点：接管游标（多位共用一条录屏时各自从自己的位置看）
                md = media_dur(OP.resolve(src)); remain = md - o
                if remain <= 0.3:
                    if idx + 1 < len(srcs): offs[src] = md; idx += 1; continue   # 这条播完了：换位内下一条
                    take = min(need, 0.5)   # 真没了：兜底 0.5 秒（老行为），残尾丢弃
                else:
                    take = min(need, remain)
                sc_framed = False; sc_fit = "contain"
                if bg_res:
                    if bgc["broll_mode"] == "full":
                        win = None
                    elif bgc["broll_mode"] == "frame":
                        win = bg_win; sc_framed = True; sc_fit = bgc["fit"]
                    else:
                        sw, sh_ = media_dims(OP.resolve(src))
                        if _aspect_mismatch(sw, sh_, Wd, Ht):
                            win = bg_win; sc_framed = True; sc_fit = bgc["fit"]
                        else:
                            win = None
                elif STK:   # 上屏下人：渐变背景 + 录屏放上半屏
                    frames.append({"src": stack_bg(PKG, asp), "start": at, "end": at + take, "track": "装饰框"})
                    win = STK_WIN
                elif portrait:   # 竖版：装饰框 + 录屏放进窗口
                    frames.append({"src": frame_png(pid, p), "start": at, "end": at + take, "track": "装饰框"})
                    win = {"x": 40, "y": 470, "w": 1000, "h": 750}
                else:
                    win = None
                tl["overlays_screens"] = True
                seg_out.append({"src": src, "start": at, "dur": take, "offset": o, "window": win, "fit": sc_fit, "_bg_framed": sc_framed, "key": key})
                offs[src] = o + take
                need -= take; at += take; key_first = False
                if remain <= 0.3 or (take >= remain - 0.05 and idx + 1 < len(srcs)): idx += 1   # 播完了（或兜底段出完）：下段换下一条；兜底段直接收尾
                if remain <= 0.3: break
            slot_i[key] = idx; key_started[key] = True
        screens = seg_out
        # 版式最多播到下一个画面事件（下一个版式或录屏）开始，不盖住后面的录屏
        layouts.sort(key=lambda x: x["start"])
        starts = sorted([x["start"] for x in layouts if not x.get("over")] + [s_["start"] for s_ in screens] + [b_["start"] for b_ in brolls])
        for x in layouts + brolls:
            nxt = next((t for t in starts if t > x["start"] + 0.05), total)
            floor = 0 if (sc.get("edit_design") or {}).get("hold_layouts") is True else .5
            x["dur"] = max(floor, min(x["dur"], nxt - x["start"]))
    if card:
        tl["outro"] = {"start":card["start"], "id":card["id"]}
    for f in frames:
        tl["overlays"].append(f)
    keep = lambda ov: ov["end"] - ov["start"] >= 0.3 and ov["start"] < total
    for s_ in screens:
        if s_.get("_bg_framed"):
            tl["overlays"].append({"src": s_["src"], "start": s_["start"], "end": s_["start"] + s_["dur"], "source_start": s_["offset"],
                                   "window": s_["window"], "fit": s_.get("fit", "contain"), "track": "录屏"})
    for b_ in brolls:
        if b_.get("_bg_framed"):
            tl["overlays"].append({"src": b_["src"], "start": b_["start"], "end": b_["start"] + b_["dur"],
                                   "window": b_["window"], "fit": b_.get("fit", "contain"), "track": "B-roll"})
    if bg_res:
        tl["overlays"].append({"src": rel(Path(bg_res["bezel"])), "start": 0, "end": total, "blend": "alpha", "track": "背景卡边框"})
    for s_ in screens:
        if not s_.get("_bg_framed"):
            tl["overlays"].append({"src": s_["src"], "start": s_["start"], "end": s_["start"] + s_["dur"], "source_start": s_["offset"],
                                   "window": s_["window"], "fit": s_.get("fit", "contain"), "track": "录屏"})
    for b_ in brolls:
        if not b_.get("_bg_framed"):
            tl["overlays"].append({"src": b_["src"], "start": b_["start"], "end": b_["start"] + b_["dur"], "track": "B-roll"})
    for x in layouts:
        if x.get("over"):   # 透明底（alpha）或绿幕（chroma）版式：直接叠加在口播 / 录屏上，不缩口播小窗
            tl["overlays"].append({"src": x["src"], "start": x["start"], "end": x["start"] + x["dur"], "blend": x.get("blend", "alpha"), "track": "叠加版式"})
        else:
            tl["overlays"].append({"src": x["src"], "start": x["start"], "end": x["start"] + x["dur"], "track": "版式"})
    for file,start,end in chapter_policy.prepare(sys.modules[__name__],pid,p,sc,chapters,total):
        tl["overlays"].append({"src":rel(file),"start":start,"end":end,"blend":"alpha","track":"章节条"})
    if sc_mode:
        tl["aroll"]["pip_spans"] = [(0, total)] if p.get("camera") else []
    elif p.get("pip_on_broll", True):
        big = (PKG.get("pip") or {}).get("stack") or {"corner": "bc", "size_px": 700, "ratio": 0.9, "margin_px": 60}
        big = {**big,**((p.get("pkg_over") or {}).get("pip") or {})}
        spans = [(s_["start"], s_["start"] + s_["dur"], big) if STK else (s_["start"], s_["start"] + s_["dur"]) for s_ in screens] + \
                [(x["start"], x["start"] + x["dur"]) for x in layouts if not x.get("over")] + [(b_["start"], b_["start"] + b_["dur"]) for b_ in brolls]
        tl["aroll"]["pip_spans"] = sorted(spans, key=lambda z: z[0])
    if chapters and sc:
        nm = sc.get("chapters") or []
        tl["chapter_times"] = [[k, nm[k - 1] if 0 < k <= len(nm) else f"第{k}章", round(t0, 2)] for k, t0 in sorted(chapters, key=lambda c: c[1])]
    apply_packaging(tl, p, sc, chapters, sc_mode)
    if sc and al and tl["captions"].get("keyword_list"):
        tl["captions"]["keyword_ranges"] = [
            [al[l["id"]]["start"],al[l["id"]]["span_end"],l.get("keywords") or []]
            for l in sc["lines"] if l["id"] in al]
    if track_doc:
        TE.compose(sys.modules[__name__],pid,p,track_doc,tl,al,rel)
        import director_review
        tl["visual_audit"] = director_review.audit(track_doc,al,tl)
        for item in tl["visual_audit"]:
            _log(pid, st, "视觉自检 · " + item)
    if "cap" not in off or _bilingual_cfg(p)["enabled"]:
        count = _caption_pass(pid,p,sc,tl["captions"],refresh=True)
        if count is not None and "log" in st:
            _log(pid,st,f"已按口播时间和画幅重新断句，共 {count} 条字幕")
    _apply_bilingual_to_tl(tl, pid, p, sc)
    if "log" in st and _bilingual_cfg(p)["enabled"] and "cap2" not in off:
        stale = bilingual_view(pid,p)["stale_count"]
        if stale:
            _log(pid,st,f"双语字幕有 {stale} 条待同步，已跳过不匹配的译文。请在字幕中同步译文。")
    note = apply_edit_design(tl, p, sc, al, rc, sc_mode)   # 12-17 剪辑设计：留素句上不留自动元素、重点句前音乐先收
    if note: _log(pid, st, note)
    if not tl["aroll"]["look"] and not sc_mode: tl["aroll"].pop("look")
    tl.pop("overlays_screens", None)
    import rhythm
    tl = switches.output(p,tl)
    import edit_accents
    if sc and p.get("mode","talking") == "talking":
        import camera_plan
        spans = camera_plan.resolve(sc,tl,al,KW_TOKS)
        tl = {**tl, "aroll":{**tl["aroll"], "camera_spans":spans}}
    tl = rhythm.arrange(tl,p,sc or {},al,KW_TOKS)
    if tl.get("rhythm"):
        _log(pid,st,"剪辑节奏 · "+rhythm.report(tl["rhythm"]))
        st["pace_report"]=rhythm.report(tl["rhythm"])
    else:
        st.pop("pace_report",None)
    import presenter_clearance
    tl = presenter_clearance.plan(tl,(Wd,Ht),p.get("mode","talking")=="talking",
                                  pdir(pid)/"raw"/p["aroll"],rc["cuts"])
    if sc_mode or TTS(p) or "main" in p.get("track_mutes",[]):
        if tl.get("effects"):
            tl = {**tl,"effects":[f for f in tl["effects"] if f["name"] not in edit_accents.LOCAL and f["name"] not in edit_accents.RETIRED]}
    else:
        tl = edit_accents.compose(tl,W(pid),rel)
    if card:
        outro_timing.verify(tl, lambda path: media_dur(OP.resolve(path)))
        spans = tl["aroll"].get("pip_spans",[])
        tl["aroll"]["pip_spans"] = [[a,min(b,card["start"]),*opts] for a,b,*opts in spans
                                    if a < card["start"]-.03]
        if "log" in st:
            _log(pid,st,f"品牌片尾 {total-card['start']:.2f} 秒，成片 {total:.2f} 秒")
    if TTS(p):
        delivery.picture(tl,al)
    tl = {**tl, "input_revision":delivery.revision(sys.modules[__name__],pid,load(pid))}
    TE._atomic(W(pid) / "timeline.json", tl)
    rep = edit_report(pid)   # 数据级自检：提醒进状态日志，明细在 work/edit_report.json
    for m_ in rep: _log(pid, st, f"剪辑自检：{m_}")
    extra = f"；自检 {sum(1 for m_ in rep if m_.startswith('△'))} 条提醒" if rep else ""
    if track_doc:
        return f"{total:.1f} 秒，动效 {len(track_doc.get('motion_shots', []))}、素材 {len(track_doc.get('materials', []))}、录屏 {len(track_doc.get('screen_shots', []))}" + extra
    if sc_mode:
        fast = sum(1 for c in rc["cuts"] if c.get("speed"))
        return f"{round(total, 1)} 秒（录屏即口播{'，' + str(fast) + ' 段操作加速' if fast else ''}）；版式 {len(layouts)}、标题 {len(tl['titles'])}、音效 {len(tl.get('sfx', []))}" + ("、摄像头小窗" if p.get("camera") else "") + extra
    return f"{round(total, 1)} 秒；版式 {len(layouts)}、录屏 {len(screens)}、素材 {len(brolls)}、标题 {len(tl['titles'])}、音效 {len(tl.get('sfx', []))}" + extra


def packaging_of(p, sc=None):
    """项目用哪套包装预设：项目里选的 > 导演稿里写的 > 默认。选「无」= none.json。
    12-11 单项微调：project.json 的 pkg_over 覆盖包装里的同名项（titles / stickers / sfx / chapter / aroll_fx / screens …）。"""
    import pack_presets as PK, copy
    pid_ = p.get("packaging") or (sc or {}).get("packaging_preset") or "od-explain"
    P = copy.deepcopy(PK.load(pid_) or PK.load("od-explain"))
    for k, v in (p.get("pkg_over") or {}).items():
        if isinstance(v, dict) and isinstance(P.get(k), dict): P[k] = {**P[k], **v}
        else: P[k] = v
    return P


def _caption_style(p, sc, P):
    cap = {}
    import pack_presets as PK_
    C = PK_.captions_of(P, p.get("caption_variant"))
    cs = p.get("caption_style") or {}   # 12-11 字幕样式单独选：别的包装里的字幕样式 + 花字 + 气泡底框 + 自定义字体/大小/动画
    if cs.get("pkg"): C = PK_.captions_of(PK_.load(cs["pkg"]) or P, cs.get("variant"))
    C = dict(C)
    if "bubble" in cs: C["bubble"] = cs["bubble"] or None
    if cs.get("font"):
        C["font"] = str(cs["font"]).strip()
        C["font_custom"] = True
        if isinstance(C.get("landscape"), dict):
            C["landscape"] = {k: v for k, v in C["landscape"].items() if k != "font"}
    if cs.get("size") not in (None, ""):
        try:
            sz = float(cs["size"])
            if sz > 0:
                C["size"] = sz
                C["size_custom"] = True
                if isinstance(C.get("landscape"), dict):
                    C["landscape"] = {k: v for k, v in C["landscape"].items() if k != "size"}
        except (TypeError, ValueError):
            pass
    C = caption_effects.resolve(C,cs)
    for k in ("font", "font_custom", "size", "size_custom", "color", "stroke", "bg", "keywords",
              "anim_in", "anim_dur", "anim_out", "anim_out_dur", "anim_loop", "clip_fx", "karaoke", "huazi", "bubble", "landscape", "y_ui", "scale"):
        if k in C: cap[k] = C[k]
    if sc: cap["keyword_list"] = sorted({k for l in sc.get("lines", []) for k in (l.get("keywords") or [])})
    return cap


def apply_packaging(tl, p, sc, chapters, sc_mode):
    """把包装预设展开进 timeline：字幕样式、标题、版式 / 录屏出入场、章节转场、小窗、音效密度、背景音乐音量。"""
    import pack_presets as PK
    P = packaging_of(p, sc)
    if not P:
        import transition_plan
        tl["transitions"] = transition_plan.timeline(p,sc,tl,[],{},tl.pop("_ltrs",[]),sc_mode)   # 12-10 没包装也照导演稿的转场
        return
    tl["captions"].update(_caption_style(p,sc,P))
    T = P.get("titles") or {}
    for t in tl["titles"]:
        if t.get("kw"): t.pop("_own", None); continue   # 12-11 重点词弹字：外观、动画都按导演稿里拖的来，不套包装的标题样式
        if not t.pop("_own", False) and T.get("preset"): t["preset"] = T["preset"]
        for k in ("huazi", "bubble", "size", "anim_in", "anim_loop", "anim_out"):
            if T.get(k) is not None:
                t[k] = T[k]
    if T.get("sfx"): tl["sfx_auto"]["titles"] = True; tl["sfx_auto"]["events"] = {"title": T["sfx"]}
    L, S = P.get("layouts") or {}, P.get("screens") or {}
    for ov in tl["overlays"]:
        src = L if ov.get("track") == "版式" else S if ov.get("track") == "录屏" else None
        if src:
            for k in ("anim_in", "anim_out"):
                if src.get(k): ov[k] = src[k]
        if ov.get("track") == "版式" and L.get("sfx"):
            tl["sfx"].append({"sound": L["sfx"], "at": round(ov["start"] + 0.05, 2), "why": "版式进场"})
    ch = P.get("chapter") or {}
    show_bar = (chapter_policy.enabled(p,sc,tl["duration"]) if "duration" in tl else ch.get("style")!="none")
    if not show_bar:
        tl["overlays"] = [o for o in tl["overlays"] if o.get("track")!="章节条"]
    ltrs = tl.pop("_ltrs", [])
    if chapters or ltrs:
        import transition_plan
        tl["transitions"] = transition_plan.timeline(p,sc,tl,chapters,ch,ltrs,sc_mode)
        try:   # 转场配音效（翻页 → 翻书声，推 / 滑 → 咻）
            TS = json.loads((ROOT / "engine/presets/transition_sfx.json").read_text(encoding="utf-8"))
            for tr in tl["transitions"]:
                snd = next((r[1] for r in TS["rules"] if re.search(r[0], tr["name"])), None)
                if snd: tl["sfx"].append({"sound": snd, "at": round(max(0, tr["at"] - TS.get("lead", 0.1)), 2), "why": f"转场 {tr['name']}"})
        except Exception:
            pass
    pp = P.get("pip") or {}
    overrides = (p.get("pkg_over") or {}).get("pip") or {}
    pip = window_style.resolve(pp,overrides,p.get("aspect") in ("9x16","3x4"))
    if any(o.get("track")=="章节条" for o in tl["overlays"]):
        pip = {**pip,"chapter_top":True}
    tl["aroll"]["pip"] = pip
    if pp.get("on_broll") is False and not sc_mode and not p.get("pip_on_broll_forced"): tl["aroll"]["pip_spans"] = []
    g, sg = PK.DENSITY.get((P.get("sfx") or {}).get("density", "mid"), PK.DENSITY["mid"])
    tl["sfx_auto"].update(min_gap=g, same_sound_gap=sg)
    bv = (P.get("bgm") or {}).get("volume")
    if tl.get("bgm") and bv and not p.get("bgm_volume_custom") and p.get("bgm_volume") in (None, 0.22):
        tl["bgm"].update(volume=bv, gap_volume=round(bv * 2, 2))
    # 贴纸：按口播关键词自动贴（版式全屏时不贴），引导关注 / 避坑句按角色贴
    SK = P.get("stickers") or {}
    roles = tl.pop("_roles", [])
    if SK.get("density", "off") != "off" and not p.get("stickers_off"):
        fl = SK.get("flavor", "手绘")
        tl["sticker_auto"] = {"density": SK["density"], "flavor": fl,
                              "skip": [[round(o["start"], 2), round(o["end"], 2)] for o in tl["overlays"] if o.get("track") == "版式"]}
        try:
            R = json.loads((ROOT / "engine/presets/sticker_rules.json").read_text(encoding="utf-8")).get("roles", {})
        except Exception:
            R = {}
        done = set()
        for role, t0, lid in roles:
            r = R.get(role)
            if not r or (r.get("first_only") and role in done): continue
            if any(x.get("why", "").endswith(lid) for x in tl.get("stickers", [])): continue
            done.add(role)
            tl.setdefault("stickers", []).append({"name": r["pick"].get(fl) or r["pick"]["手绘"], "at": round(t0 + 0.3, 2), "pos": r.get("pos", "br"),
                                                  "dur": r.get("dur", 2), "why": f"{role} {lid}"})
    auto_aroll_fx(tl, P, p)
    tl["packaging"] = P.get("id")


def auto_aroll_fx(tl, P, p):
    """默认只在导演稿无特效时补充。用户选择多样搭配后，保留既有特效并只填空位。"""
    cand = tl.pop("_fxcand", [])
    C = P.get("aroll_fx")
    if not C or C == "off" or p.get("aroll_fx_off") or not cand: return
    if not isinstance(C, dict): C = {}
    try:
        R = json.loads((ROOT / "engine/presets/aroll_fx_rules.json").read_text(encoding="utf-8"))
    except Exception:
        return
    if TTS(p) or SC(p): return
    existing = tl.get("effects",[])
    if (existing or any(c["has"] for c in cand)) and not C.get("varied"): return
    import edit_accents
    import drafts
    native = {x["title"] for x in drafts.downloaded_assets("人物特效") if not x["vip"]}
    varied = C.get("varied") is True
    allowed = set(C.get("only") or [r[1] for r in R["rules"]])
    mx = max(0,4-len(existing)) if varied else C.get("max", R.get("max", 3))
    gap = R.get("min_gap", 12)
    picks = []
    for c in cand:
        if len(picks) >= mx: break
        if c["has"] or any(f["start"]-gap<c["t0"]<max(f["start"]+gap,f["end"]) for f in existing): continue
        if any(abs(c["t0"] - q["t0"]) < gap for q, _ in picks): continue
        options = [nm for rx,nm in R["rules"] if (varied or nm in allowed)
                   and (re.search(rx,c["text"]) or c.get("role") in R.get("roles",{}).get(nm,[]))]
        if c is cand[0] and C.get("opening"):
            options = [C["opening"],*options]
        direct = [n for n in options if n in native or n in edit_accents.LOCAL]
        fallback = edit_accents.matches(c) if varied or options or not C.get("only") else []
        choices = [*fallback,*direct] if varied else [*direct,*fallback]
        used = {n for _,n in picks} | {f["name"] for f in existing}
        chosen = next((n for n in choices if n not in used),None)
        if chosen:
            picks.append((c,chosen))
    for c, nm in picks:
        tl.setdefault("effects", []).append({"name": nm, "start": c["t0"], "end": c["t1"], "why": f"自动 {c['id']}"})


def cut_time(rc, src):
    """源素材的第 src 秒在成片时间轴上是第几秒（不在保留区间里返回 None）。"""
    acc = 0.0
    for c in rc["cuts"]:
        sp = c.get("speed", 1.0)
        if c["src_start"] <= src <= c["src_end"]: return acc + (src - c["src_start"]) / sp
        acc += (c["src_end"] - c["src_start"]) / sp
    return None


def apply_edit_design(tl, p, sc, al, rc, sc_mode):
    """12-17 剪辑设计（导演稿顶层 edit_design）：重点句和留素句上不留自动加的东西——按角色贴的贴纸、自动补的人物特效、
    章节转场和它们的音效；导演稿手写的不动（那是契约，由 check_script.py 提醒）。推送时按关键词自动贴的贴纸、自动响的
    音效用 skip 挡开。重点句前粗剪留了拍，就把静音区间记进 tl["edit"]["quiet"]，推送时背景音乐在这里先收。返回一句给日志的话。"""
    ed = (sc or {}).get("edit_design") or {}
    k = ed.get("key_line")
    if not k or k not in al: return ""
    ids = [k] + [str(x) for x in (ed.get("plain_lines") or []) if str(x) in al]
    spans = [(al[x]["start"], al[x]["span_end"], x) for x in ids]        # 成片时间轴上的 [这句开头, 下一句开头]
    inn = lambda t: next((i for s, e, i in spans if s - 0.5 <= t <= e), None)
    written = lambda x: str(x.get("why", "")).startswith("文案")          # 导演稿手写的
    gone = {}
    def drop(key, test, name):
        if tl.get(key):
            keep_ = [x for x in tl[key] if not test(x)]
            if len(keep_) < len(tl[key]): gone[name] = gone.get(name, 0) + len(tl[key]) - len(keep_); tl[key] = keep_
    drop("stickers", lambda x: not written(x) and inn(x["at"]), "贴纸")
    drop("effects", lambda x: str(x.get("why", "")).startswith("自动") and inn(x["start"]), "人物特效")
    tr_gone = [tr for tr in tl.get("transitions", []) if not tr.get("why") and inn(tr["at"])]   # 没写 why 的是包装的章节转场
    if tr_gone:
        gone["转场"] = len(tr_gone)
        tl["transitions"] = [tr for tr in tl["transitions"] if tr not in tr_gone]
        drop("sfx", lambda x: any(x.get("why") == f"转场 {tr['name']}" and abs(x["at"] - tr["at"]) <= 1.0 for tr in tr_gone), "音效")
    drop("sfx", lambda x: not written(x) and inn(x["at"]), "音效")
    for key in ("sticker_auto", "sfx_auto"):   # 推送时按关键词自动贴 / 自动响的，也挡开这些区间
        if tl.get(key) is not None: tl[key]["skip"] = (tl[key].get("skip") or []) + [[round(s, 2), round(e, 2)] for s, e, _ in spans]
    kp = (rc.get("report") or {}).get("key_pause") or {}
    at = kp.get("at", kp.get("src"))   # 重点句实际出声在源素材里的秒数
    ct = cut_time(rc, at) if kp.get("kept") and at is not None else None
    hit = ct is not None and abs(ct - al[k]["start"]) <= 0.7 and not sc_mode   # 粗剪留的拍确实落在现在这句重点句前面（换了重点句没从粗剪重跑的不算）
    quiet = [round(max(0.0, ct - kp["kept"]), 2), round(ct, 2)] if hit and tl.get("bgm") else None
    pause = round(kp["kept"], 2) if hit else 0.0   # 粗剪实际留了多少（没有背景音乐也记着，自检才不会误报「没留拍」）
    tl["edit"] = {"key_line": k, "key_at": al[k]["start"], "plain": [[round(s, 2), round(e, 2), i] for s, e, i in spans], "quiet": quiet,
                  **({"pause": pause} if pause else {}), **({"natural": 1} if pause and kp.get("natural") else {})}
    how = "自然停了" if kp.get("natural") else "留拍"
    if quiet: mid = f"前{how} {quiet[1] - quiet[0]:.2f} 秒、推送时音乐先收"
    elif pause: mid = f"前{how} {pause:.2f} 秒（这条没有背景音乐，不用收）"
    elif kp.get("kept") and not sc_mode: mid = "前没留拍（粗剪留的拍不在现在这句前面：换了重点句就从「粗剪」起重跑）"
    else: mid = "前没留拍（从「粗剪」起重跑才有）"
    return (f"剪辑设计：重点句 {k} 在 {al[k]['start']:.1f} 秒，" + mid
            + (f"；去掉自动加的 {'、'.join(f'{n_} {c_}' for n_, c_ in gone.items())}" if gone else "") + f"；留素 {'、'.join(i for i in ids if i != k) or '无'}")


def _bgm_segments(segs, kv, fade):
    """预览的背景音乐：按音量分成首尾相接的几段拼成一条，返回滤镜链语句（用 ; 分开；{bi} 是音乐输入的下标）。
    segs = [(起, 止)]，每段一个音量 kv(段中点)（推剪映那边是关键帧，这里预览按段设）。
    12-24 多段时每段 atrim 后面必须跟 asetpts=PTS-STARTPTS：atrim 保留原来的时间戳，concat 接上这种段，第二段之后的全丢
    （实测：重点句留拍之后音乐直接没了；长停顿要抬音乐的项目也一样）。只有一个音量段时不用 split/concat，所以以前没暴露。"""
    tail = f"aformat=channel_layouts=mono:sample_rates=48000[bgmx]"
    if len(segs) == 1:
        a, b = segs[0]
        return f"[{{bi}}:a]atrim={a:.3f}:{b:.3f},volume={kv((a + b) / 2):.3f},{fade},{tail}"
    out = [f"[{{bi}}:a]asplit={len(segs)}" + "".join(f"[bgs{i}]" for i in range(len(segs)))]
    for i, (a, b) in enumerate(segs):
        out.append(f"[bgs{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,volume={kv((a + b) / 2):.3f}[bg{i}]")
    out.append("".join(f"[bg{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,{fade},{tail}")
    return ";".join(out)


def edit_report(pid):
    """跑数据级剪辑自检（motion/tools/edit_report.py），返回一行一条的提醒；自检出错也不挡时间线。"""
    try:
        out = sh([PY, str(TOOLS / "edit_report.py"), str(pdir(pid))])
    except Exception as e:
        return [f"△ 自检没跑成：{str(e)[-200:]}"]
    return [x.strip() for x in out.splitlines() if x.strip()]


def stage_preview(pid, st):
    """低清预览（不是剪映效果，只看结构和节奏）：口播剪辑 + 录屏 / 版式 / 章节条叠加 + 字幕。
    12-24 起混音和成片对齐：口播按出片同样的预处理（轻降噪 + 响度归一，audio_prep 缓存复用）、
    BGM 带「说话压低 / 停顿抬高 / 重点句前先收」、音效用 plan_sfx 同一份名单（与推剪映一致），
    转场 / 人物特效 / 贴纸这类只在剪映里发生的画面效果预览仍然没有。"""
    p = load(pid); tl = jload(W(pid) / "timeline.json"); asp = p["aspect"]; Wd, Ht = CANVAS[asp]
    TE.require_current(sys.modules[__name__],pid,p,tl)
    delivery.check_inputs(sys.modules[__name__],pid,tl)
    (W(pid)/"preview_ready.json").unlink(missing_ok=True)
    sc = 3 if Ht > Wd else 3; pw, ph = Wd // sc // 2 * 2, Ht // sc // 2 * 2
    rc = jload(W(pid) / "roughcut.json"); src = str(pdir(pid) / "raw" / p["aroll"])
    import audio_prep
    prep = tl["aroll"].get("audio_prep", {"denoise": "light", "loudnorm": -16})
    src_audio = audio_prep.prepare(src, prep)
    verify_voice = p.get("mode","talking") == "talking" and tl["aroll"].get("volume") != 0
    if verify_voice:
        import narration_guard
        narration_guard.check_prepared(src, src_audio)
    toks = [t for g in (jload(W(pid) / "transcript_cut.json", {}) or {}).get("segments", []) for t in g.get("tokens", [])]
    A = tl["aroll"]; win0 = A.get("window"); cam = OP.resolve(A["pip_src"]) if A.get("pip_src") else None
    # 每个剪辑段单独作为一路输入（-ss 快速定位），避免同一路输入多次 trim 时内存暴涨
    inputs = []; fc = []; vlabels = []; ni = 0
    n = len(rc["cuts"])
    acc = 0.0; done = 0   # 每段的帧数按「累计时长取整」定（12-17）：以前每段的帧数各自向上取整，每段多出小半帧，声画越往后越晚（9 段就晚 0.17 秒），结尾还被 -t 截掉
    for i, c in enumerate(rc["cuts"]):
        sp = c.get("speed", 1.0); d0 = c["src_end"] - c["src_start"]
        acc += d0 / sp; nf = max(1, int(acc * 30 + 0.5) - done); done += nf
        # 视频读原素材、音频读预处理后的（audio_prep 的 m4a 是纯音频，没有视频流，必须分两路输入）
        inputs += ["-ss", f"{c['src_start']:.3f}", "-t", f"{d0:.3f}", "-i", src,
                   "-ss", f"{c['src_start']:.3f}", "-t", f"{d0:.3f}", "-i", src_audio]
        vi = ni; ai_ = ni + 1; ni += 2
        vt = f"setpts=(PTS-STARTPTS)/{sp}"
        at = "aresample=48000:first_pts=0,asetpts=N/SR/TB" + (f",atempo={min(2.0, sp)}" + (f",atempo={sp / 2.0:.4f}" if sp > 2.0 else "") if sp != 1.0 else "") + f",apad=whole_len={nf*1600},atrim=end_sample={nf*1600},asetpts=N/SR/TB"
        # Concat chooses the longest input. Pin both streams to the same frame count.
        tail = f"fps=30,tpad=stop_mode=clone:stop={nf},trim=end_frame={nf},setpts=N/(30*TB)"
        fit0 = A.get("fit", "contain")
        if win0:
            ww, hh = max(16, win0["w"] // sc // 2 * 2), max(16, win0["h"] // sc // 2 * 2)
            if fit0 == "cover":
                fc.append(f"[{vi}:v]{vt},scale={ww}:{hh}:force_original_aspect_ratio=increase,crop={ww}:{hh},setsar=1,{tail}[v{i}]")
            else:
                fc.append(f"[{vi}:v]{vt},scale={ww}:{hh}:force_original_aspect_ratio=decrease,setsar=1,{tail}[v{i}]")
        else:
            fc.append(f"[{vi}:v]{vt},scale={pw}:{ph}:force_original_aspect_ratio=decrease,pad={pw}:{ph}:(ow-iw)/2:(oh-ih)/2,setsar=1,{tail}[v{i}]")
        if A.get("volume") == 0:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=end_sample={nf*1600}[a{i}]")
        else:
            fc.append(f"[{ai_}:a]{at}[a{i}]")
        if cam:
            dt = A.get("pip_offset", 0)
            inputs += ["-ss", f"{max(0, c['src_start'] - dt):.3f}", "-t", f"{d0:.3f}", "-i", str(cam)]; ci = ni; ni += 1
            fc.append(f"[{ci}:v]setpts=(PTS-STARTPTS)/{sp},scale=360:-2,{tail}[c{i}]")
        vlabels.append(f"[v{i}][a{i}]")
    # The card owns its final frames. Pad the base and silence only after the last cut.
    extra = round(tl["duration"]*30)-done if tl.get("outro") else 0
    if extra>0:
        fc.append("".join(vlabels) + f"concat=n={n}:v=1:a=1[spoken_v][spoken_a]")
        fc.append(f"[spoken_v]tpad=stop_mode=add:stop={extra}:color=black[main]")
        fc.append(f"[spoken_a]apad=pad_len={extra*1600}[aout]")
        done += extra
    else:
        fc.append("".join(vlabels) + f"concat=n={n}:v=1:a=1[main][aout]")
    bg_dict = tl.get("background") or {}
    if A.get("hide_video"):
        fc.append("[main]nullsink")
        if bg_dict.get("loop") or bg_dict.get("still"):
            src_key = "loop" if bg_dict.get("loop") else "still"
            opts = ["-stream_loop","-1"] if src_key == "loop" else ["-loop","1"]
            inputs += [*opts, "-t", f"{tl['duration']:.3f}", "-i", str(OP.resolve(bg_dict[src_key]))]
            fc.append(f"[{ni}:v]scale={pw}:{ph},setsar=1,fps=30[base0]")
            ni += 1
        else:
            fc.append(f"color=black:s={pw}x{ph}:r=30:d={done/30:.5f}[base0]")
    elif bg_dict.get("loop"):
        inputs += ["-stream_loop", "-1", "-t", f"{tl['duration']:.2f}", "-i", str(OP.resolve(bg_dict["loop"]))]
        bi = ni; ni += 1
        fc.append(f"[{bi}:v]scale={pw}:{ph},setsar=1,fps=30[bgv]")
        if win0:
            ww, hh, xx, yy = max(16, win0["w"] // sc // 2 * 2), max(16, win0["h"] // sc // 2 * 2), win0["x"] // sc, win0["y"] // sc
            fc.append(f"[bgv][main]overlay=x={xx}+({ww}-w)/2:y={yy}+({hh}-h)/2:shortest=1[base0]")
        else:
            fc.append("[main]nullsink")
            fc.append("[bgv]null[base0]")
    elif win0 and bg_dict.get("still"):   # 竖版录屏即口播：装饰框背景 + 录屏放进窗口
        inputs += ["-loop", "1", "-t", f"{tl['duration']:.2f}", "-i", str(OP.resolve(bg_dict["still"]))]
        bi = ni; ni += 1
        ww, hh, xx, yy = max(16, win0["w"] // sc // 2 * 2), max(16, win0["h"] // sc // 2 * 2), win0["x"] // sc, win0["y"] // sc
        fc.append(f"[{bi}:v]scale={pw}:{ph},setsar=1[bgv]")
        fc.append(f"[bgv][main]overlay=x={xx}+({ww}-w)/2:y={yy}+({hh}-h)/2:shortest=1[base0]")
    else:
        fc.append("[main]null[base0]")
    spans = A.get("pip_spans") or []
    if cam:
        fc.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[pipsrc]"); fc.append("[base0]null[base]")
    elif spans:
        fc.append("[base0]split[base][pipsrc]")
    else:
        fc.append("[base0]null[base]")
    last = "base"; k = ni
    if A.get("camera_spans") and not A.get("hide_video"):
        from preview_window import camera_filter
        zoom = camera_filter(A["camera_spans"],pw,ph)
        fc.append(f"[base]{zoom}[zoomed]")
        last = "zoomed"
    for ov in tl.get("overlays", []):
        f = str(OP.resolve(ov["src"])); is_img = f.lower().endswith((".png", ".jpg"))   # 相对路径按数据目录 / 程序目录解析（应用版里布局写在数据目录）
        dur = ov["end"] - ov["start"]
        inputs += (["-loop", "1", "-t", f"{dur:.2f}", "-i", f] if is_img else ["-ss", f"{ov.get('source_start', 0):.2f}", "-t", f"{dur:.2f}", "-i", f])
        if ov.get("presenter"):
            from window_preview import compose
            source = f"presenter{k}"
            fc.append(f"[{k}:v]setpts=PTS-STARTPTS+{ov['start']:.6f}/TB[{source}]")
            layers,pics,last,k=compose(last,source,ov["presenter"],[[ov["start"],ov["end"]]],
                                       (Wd,Ht),(Wd,Ht),sc,True,W(pid)/"presenter",k+1)
            fc.extend(layers)
            inputs.extend(pics)
            continue
        win = ov.get("window")
        if win:
            ww, hh, xx, yy = max(16, win["w"] // sc // 2 * 2), max(16, win["h"] // sc // 2 * 2), win["x"] // sc, win["y"] // sc
            if ov.get("fit") == "cover":
                fc.append(f"[{k}:v]scale={ww}:{hh}:force_original_aspect_ratio=increase,crop={ww}:{hh},setpts=PTS-STARTPTS+{ov['start']:.2f}/TB[o{k}]")
            else:
                fc.append(f"[{k}:v]scale={ww}:{hh}:force_original_aspect_ratio=decrease,setpts=PTS-STARTPTS+{ov['start']:.2f}/TB[o{k}]")
            pos = f"x={xx}+({ww}-w)/2:y={yy}+({hh}-h)/2"
        else:
            chain = f"[{k}:v]scale={pw}:{ph}:force_original_aspect_ratio=decrease"
            if ov.get("blend") == "chroma": chain += ",format=rgba,colorkey=0x00FF00:0.35:0.05"
            elif ov.get("blend") == "alpha": chain += ",format=rgba"
            fc.append(chain + f",setpts=PTS-STARTPTS+{ov['start']:.2f}/TB[o{k}]")
            pos = "x=(W-w)/2:y=0" if ov.get("blend") == "chroma" else "x=(W-w)/2:y=(H-h)/2"
        fc.append(f"[{last}][o{k}]overlay={pos}:enable='between(t,{ov['start']:.2f},{ov['end']:.2f})':eof_action=pass[l{k}]")
        last = f"l{k}"; k += 1
    if spans:
        from window_preview import compose
        dims = media_dims(cam or src)
        layers,pics,last,k=compose(last,"pipsrc",A.get("pip") or {},spans,
                                   (Wd,Ht),dims,sc,bool(cam),W(pid)/"presenter",k)
        fc.extend(layers)
        inputs.extend(pics)
    elif cam:
        fc.append("[pipsrc]nullsink")
    # 字幕（ASS：按 timeline.captions 套用包装里的颜色、描边、底框、字号、关键词高亮）
    cap_cfg = tl.get("captions") or {}
    caps = jload(OP.resolve(cap_cfg["src"]), {}).get("captions", []) if cap_cfg.get("src") else []
    ass = W(pid) / "preview.ass"; dflt_font = {"darwin": "PingFang SC", "win32": "Microsoft YaHei"}.get(sys.platform, "Noto Sans CJK SC")
    font = cap_cfg.get("font") if cap_cfg.get("font") and cap_cfg.get("font") != "系统" else dflt_font
    def _ass_col(hx, alpha=1.0):
        m = re.match(r"^#?([0-9a-fA-F]{6})$", str(hx or "").strip())
        if not m: return "&H00FFFFFF"
        h = m.group(1)
        a = max(0, min(255, int(round((1.0 - float(alpha)) * 255))))
        return f"&H{a:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper()
    pri_col = _ass_col(cap_cfg.get("color") or "#FFFFFF")
    bg_cfg = cap_cfg.get("bg") if isinstance(cap_cfg.get("bg"), dict) else None
    st_cfg = cap_cfg.get("stroke") if isinstance(cap_cfg.get("stroke"), dict) else None
    if bg_cfg and bg_cfg.get("color"):
        border_style = 3
        out_col = _ass_col(bg_cfg["color"], bg_cfg.get("alpha", 0.75))
        back_col = out_col
        out_w = 4
    elif st_cfg and st_cfg.get("color"):
        border_style = 1
        out_col = _ass_col(st_cfg["color"])
        back_col = "&H80000000"
        out_w = max(1, min(5, round(float(st_cfg.get("width") or 35) / 18)))
    else:
        border_style = 1; out_col = "&H00000000"; back_col = "&H80000000"; out_w = 2
    fsize = max(14, int(round(max(14, pw // 20) * (float(cap_cfg.get("size") or 9) / 9.0))))
    kw_cfg = cap_cfg.get("keywords") if isinstance(cap_cfg.get("keywords"), dict) else {}
    kw_col = _ass_col(kw_cfg.get("color")) if kw_cfg.get("color") else None
    def _fmt_cap(c):
        txt = c["text"]
        kw_list = sorted(filter(None, caption_flow.keywords_for(cap_cfg,c)), key=len, reverse=True)
        if not kw_col or not kw_list: return txt
        for w in kw_list:
            if w in txt: txt = txt.replace(w, f"{{\\c{kw_col}&}}{w}{{\\c{pri_col}&}}")
        return txt
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    if cap_cfg.get("y_ui") is not None:
        _yui = float(cap_cfg["y_ui"])
        _ty = _yui / float(Ht) if abs(_yui) > 2.0 else _yui
        yy = int(ph * max(0.12, min(0.92, 0.5 - _ty / 2.0)))
    else:
        yy = int(ph * (0.69 if Ht > Wd else 0.88))
    styles_lines = [f"Style: S,{font},{fsize},{pri_col},{out_col},{back_col},1,{border_style},{out_w},0,5"]
    def caption_line(c, label, y, cfg, txt):
        ratio = caption_flow.fit(c["text"],(Wd,Ht),cfg)
        percent = 100*ratio*float(cfg.get("scale") or 1)
        tags = f"{{\\pos({pw // 2},{y})\\q2\\fscx{percent:.2f}\\fscy{percent:.2f}}}"
        return f"Dialogue: 0,{ts(c['start'])},{ts(c['end'])},{label},,0,0,0,,{tags}{txt}"
    body = [caption_line(c,"S",yy,cap_cfg,_fmt_cap(c)) for c in caps]
    import title_preview
    body.extend(title_preview.dialogue(row,pw,ph,ts) for row in tl.get("titles",[]))
    bi_cfg = tl.get("captions_bi") or {}
    if bi_cfg and bi_cfg.get("src"):
        bi_caps = jload(OP.resolve(bi_cfg["src"]), {}).get("captions", [])
        if bi_caps:
            font2 = bi_cfg.get("font") if bi_cfg.get("font") and bi_cfg.get("font") != "系统" else dflt_font
            pri_col2 = _ass_col(bi_cfg.get("color") or cap_cfg.get("color") or "#FFFFFF")
            bg_cfg2 = bi_cfg.get("bg") if isinstance(bi_cfg.get("bg"), dict) else None
            st_cfg2 = bi_cfg.get("stroke") if isinstance(bi_cfg.get("stroke"), dict) else None
            if bg_cfg2 and bg_cfg2.get("color"):
                bs2 = 3; oc2 = _ass_col(bg_cfg2["color"], bg_cfg2.get("alpha", 0.75)); bc2 = oc2; ow2 = 3
            elif st_cfg2 and st_cfg2.get("color"):
                bs2 = 1; oc2 = _ass_col(st_cfg2["color"]); bc2 = "&H80000000"; ow2 = max(1, min(4, round(float(st_cfg2.get("width") or 30) / 18)))
            else:
                bs2 = border_style; oc2 = out_col; bc2 = back_col; ow2 = max(1, out_w - 1)
            fsize2 = max(11, int(round(max(14, pw // 20) * (float(bi_cfg.get("size") or (float(cap_cfg.get("size") or 9) * 0.72)) / 9.0))))
            styles_lines.append(f"Style: S2,{font2},{fsize2},{pri_col2},{oc2},{bc2},0,{bs2},{ow2},0,5")
            bi_gap = float(bi_cfg.get("gap") if bi_cfg.get("gap") is not None else 72)
            dy = max(14, int(round((fsize + fsize2) * 0.56 * (bi_gap / 72.0))))
            yy_bi = min(ph - 12, yy + dy) if bi_cfg.get("order", "main_top") == "main_top" else max(16, yy - dy)
            for c in bi_caps:
                t2 = str(c.get("text") or "").strip()
                if not t2: continue
                body.append(caption_line(c,"S2",yy_bi,bi_cfg,t2))
    ass.write_text(f"""[Script Info]
PlayResX: {pw}
PlayResY: {ph}
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment
""" + "\n".join(styles_lines) + """
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(body), encoding="utf-8")
    # 字幕（ASS）：有的 ffmpeg 编译时没带 libass（没有 subtitles 滤镜，homebrew 默认就没有）。先探测，
    # 没有就直接跳过字幕链：老办法是等 filtergraph 报错再兜底，但混音链让图变长后，关键错误会被报错截断顶出去、兜底失效。
    try:
        _fs = sh(["ffmpeg", "-hide_banner", "-filters"])
        has_subs = bool(re.search(r"^\s*\S+ +subtitles ", _fs, re.M))
    except Exception:
        has_subs = False
    no_caps = not has_subs
    import rhythm
    approx=rhythm.preview(tl.get("transitions",[]))
    if approx:
        fc.append(f"[{last}]{approx}[trapprox]")
        last="trapprox"
    sub_i = len(fc)   # 字幕链的下标：万一字幕滤镜报错，回退分支要替换它（它后面还有混音链，不能用 fc[-1]）
    if has_subs and body:
        fc.append(f"[{last}]subtitles='{OP.ffmpeg_filter_path(ass)}'[vout]")
    else:
        fc.append(f"[{last}]null[vout]")
    # ---- 混音：BGM（说话压低 / 口播停顿抬高 / 重点句前先收）+ 音效，规则与 engine/compile.py 推剪映时一致 ----
    ni = max(ni, k)   # 12-24：overlays 循环的输入下标用的是 k（它没同步 ni），混音段按 ni 追加音频输入前先对齐
    total_dur = max(done / 30, tl["duration"]); mix_notes = []
    mix_labels = ["[aout]"]
    try:
        import audio_lib
    except Exception:
        audio_lib = None
    bgm_f = tl.get("bgm")
    if bgm_f and audio_lib:
        try:
            _, _, bgm_path = audio_lib.lookup(bgm_f["music"])
            inputs += ["-stream_loop", "-1", "-i", bgm_path]; bi = ni; ni += 1
            lo = float(bgm_f.get("volume", 0.3)); hi = float(bgm_f.get("gap_volume", lo * 1.8))
            gap = float(bgm_f.get("gap_min", 1.5))
            speech = []   # 口播说话区间（与 compile.py 同一算法：字间隔 ≤0.6 秒算连着说）
            for t in toks:
                if speech and t["start"] - speech[-1][1] <= 0.6: speech[-1][1] = t["start"] + 0.3
                else: speech.append([t["start"], t["start"] + 0.3])
            gaps = []; prev = 0.0
            for a, b in speech + [(total_dur, total_dur)]:
                if a - prev >= gap: gaps.append((prev, a))
                prev = max(prev, b)
            quiet = (tl.get("edit") or {}).get("quiet")   # 剪辑设计：重点句前的静音 [起, 止]，音乐先收到 qv
            qv = lo * (tl.get("edit") or {}).get("quiet_volume", 0.35)
            kfs = [(0.0, lo if speech else hi)]
            for a, b in gaps:
                if quiet and abs(b - quiet[1]) < 0.3: continue   # 和留拍重叠的停顿不抬音乐
                kfs += [(a + 0.3, lo), (a + 0.8, hi), (b - 0.5, hi), (b - 0.1, lo)]
            if quiet:
                kfs += [(max(0.0, quiet[0] - 0.1), lo), (quiet[0], qv), (max(quiet[0], quiet[1] - 0.05), qv), (quiet[1], lo)]
            kfs.append((total_dur, lo if speech else hi)); kfs.sort()
            def kv(at):
                v = kfs[0][1]
                for tt, vv in kfs:
                    if tt <= at: v = vv
                    else: break
                return v
            pts = sorted({round(x, 3) for x in (list({k_[0] for k_ in kfs}) + [0.0, round(total_dur, 3)])})
            segs = [(a, b) for a, b in zip(pts, pts[1:]) if b - a > 0.001]
            fade = f"afade=t=in:st=0:d=0.5,afade=t=out:st={max(0.0, total_dur - 1.5):.2f}:d=1.5"
            bgm_chain=_bgm_segments(segs,kv,fade).replace("{bi}",str(bi))
            if bgm_f.get("offset"):
                trim=f"atrim=start={bgm_f['offset']:.4f},asetpts=PTS-STARTPTS,"
                bgm_chain=bgm_chain.replace(f"[{bi}:a]",f"[{bi}:a]"+trim,1)
            fc += bgm_chain.split(";")
            mix_labels.append("[bgmx]")
            mix_notes.append(f"BGM {bgm_f['music']}（说话 {lo} / 停顿 {hi} / 重点句先收 {qv:.2f}）")
        except Exception as ex:
            mix_notes.append(f"BGM 跳过（{str(ex)[:80]}）")
    sfx_list = []
    if audio_lib:
        try:
            import compile as CP   # engine/ 在 sys.path：plan_sfx 与推剪映同一份名单
            sfx_list = CP.plan_sfx(tl, toks, [(t.get("start", 0), "title") for t in tl.get("titles", []) if not t.get("kw")])
        except Exception:
            sfx_list = [dict(x) for x in (tl.get("sfx") or [])]
    smix = []
    for x in sfx_list:
        try:
            _, _, spath = audio_lib.lookup(x["sound"])
        except Exception:
            mix_notes.append(f"音效跳过 {x['sound']}"); continue
        at = float(x.get("at", 0))
        if at >= total_dur: continue
        inputs += ["-i", spath]; si = ni; ni += 1
        fc.append(f"[{si}:a]adelay={int(at * 1000)}|{int(at * 1000)},apad,atrim=0:{total_dur:.2f},"
                  f"volume={float(x.get('volume', 0.8)):.2f},aformat=channel_layouts=mono:sample_rates=48000[sx{si}]")
        smix.append(f"[sx{si}]")
    if smix:
        fc.append("".join(smix) + f"amix=inputs={len(smix)}:normalize=0[sfxmix]")
        mix_labels.append("[sfxmix]")
    aout_label = "aout"
    if len(mix_labels) > 1:
        fc.append("".join(mix_labels) + f"amix=inputs={len(mix_labels)}:normalize=0[amixed]")
        aout_label = "amixed"
    out = W(pid) / "preview.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"[{aout_label}]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-c:a", "aac", "-b:a", "96k", "-t", f"{max(done / 30, tl['duration']):.3f}", str(out)]
    from window_preview import render
    try:
        render(sh,cmd,W(pid))
    except RuntimeError as e:
        if "subtitles" in str(e) or "No such filter" in str(e):   # 探测漏了（比如半途换了 ffmpeg）：去掉字幕再合成
            fc[sub_i] = f"[{last}]null[vout]"; no_caps = True; cmd[cmd.index("-filter_complex") + 1] = ";".join(fc)
            render(sh,cmd,W(pid))
        else:
            raise
    duration = media_dur(out)
    if abs(duration-tl["duration"]) > .18:
        raise ValueError("预览时长与时间线不一致，请检查源视频和剪点")
    if verify_voice:
        narration_guard.check_preview(out)
    delivery.record_preview(sys.modules[__name__],pid,tl)
    st.pop("tracks_dirty",None)
    st.pop("switch_dirty",None)
    st["preview_warning"] = "预览未显示字幕，请检查 FFmpeg 字幕滤镜。剪映字幕仍会单独写入。" if no_caps and body else ""
    return f"{duration:.1f} 秒低清预览 {st['preview_warning']}" + (f"；混音 {'、'.join(mix_notes)}（部分转场仅近似预览，其他转场、人物特效和贴纸以剪映为准）" if mix_notes else "")


def stage_push(pid, st):
    if st.get("switch_dirty"):
        raise ValueError("轨道开关已改变，请先重新生成预览")
    p = load(pid)
    tl = jload(W(pid)/"timeline.json")
    TE.require_current(sys.modules[__name__],pid,p,tl)
    delivery.check_preview(sys.modules[__name__],pid,tl)
    r = sh([PY, str(ROOT / "engine/compile.py"), str(W(pid) / "timeline.json"), "--name", f"OC_{p['title']}"])
    name = delivery.receipt(r,tl)
    delivery.check_preview(sys.modules[__name__],pid,tl)
    st["draft"] = name; jsave(pdir(pid) / "status.json", st)
    msg = f"剪映草稿：{name}"
    try:
        pf = write_publish_copy(pid, p)
        if pf: msg += f"；发布文案：{pf}"
    except Exception as e:
        msg += f"；发布文案没写成：{e}"
    return msg


def write_publish_copy(pid, p):
    """推送剪映后：把文案 Skill 写的 发布文案.md 复制进项目，按真实剪辑时间填好 B站章节时间。"""
    tl = jload(W(pid) / "timeline.json", {}) or {}
    ct = tl.get("chapter_times") or []
    sc = jload(pdir(pid) / p["script"], None) if p.get("script") else None
    src = None
    if sc and (OP.SCRIPTS).exists():
        for f in sorted((OP.SCRIPTS).glob("*/script.json")):
            if (jload(f, {}) or {}).get("id") == sc.get("id") and (f.parent / "发布文案.md").exists():
                src = f.parent / "发布文案.md"; break
    mmss = lambda t: f"{int(t // 60):02d}:{int(t % 60):02d}"
    if src:
        txt = src.read_text(encoding="utf-8")
        for _, _, t0 in ct:
            if "（剪完补时间）" not in txt: break
            txt = txt.replace("（剪完补时间）", mmss(t0), 1)
    else:
        if not ct: return ""
        txt = f"# 发布文案 · {p['title']}\n\n（文案 Skill 没写发布文案，这里只有章节时间）\n"
    if ct:
        txt += "\n\n## 章节时间（按本次剪辑，B站简介 / 视频号章节可直接用）\n\n```\n" + "\n".join(f"{mmss(t0)} {n}" for _, n, t0 in ct) + "\n```\n"
    from draft_integrity import atomic_text
    out = pdir(pid) / "发布文案.md"
    marker = W(pid) / "publish_copy.json"
    last = (jload(marker,{}) or {}).get("digest")
    if out.exists() and TE._digest(out.read_text(encoding="utf-8")) != last:
        out = pdir(pid) / "发布文案-按剪辑更新.md"
        if out.exists():
            out = out.with_name(f"发布文案-按剪辑更新-{time.time_ns()}.md")
    atomic_text(out,txt)
    if out.name=="发布文案.md":
        TE._atomic(marker,{"digest":TE._digest(txt)})
    return OP.rel(out)


# ---------------- 12-11 项目页逐句素材（B-roll）：时间线画布的素材轨 + 详情栏调的接口 ----------------
def _script(pid, p):
    return jload(pdir(pid) / p["script"], None) if p.get("script") else None


def broll_view(pid):
    """素材数据：每句（素材句 + 可以改成素材的出镜句）的文字、搜索词、候选、选中、状态。"""
    import media as MD
    p = load(pid); sc = _script(pid, p); S = jload(W(pid) / "broll.json", {}) or {}
    al = {a["id"]: a for a in (jload(W(pid) / "align.json", []) or [])}
    rows = []
    for l in (sc or {}).get("lines", []):
        v = l.get("visual") or {}; t = v.get("type") or "aroll"; e = S.get(l["id"]) or {}
        if (l.get("text") or "").strip() in ("", "—", "-"): continue
        is_b = t == "broll" or (TTS(p) and t == "aroll" and e.get("auto"))
        f = W(pid) / "broll" / f"{l['id']}.mp4"
        rows.append({"id": l["id"], "text": l.get("text", ""), "type": t, "broll": is_b, "query": e.get("query") or v.get("query") or "", "alt": e.get("alt") or v.get("alt") or [],
                     "zh": v.get("zh", ""), "pick": e.get("pick"), "why": e.get("why") or (("AI 选这句：" + e["why_pick"]) if e.get("why_pick") else ""), "cands": e.get("cands") or [], "off": bool(e.get("off")), "local": e.get("local", ""),
                     "motion": bool(e.get("motion")), "m_mode": e.get("m_mode") or "template", "m_layout": e.get("m_layout") or "", "m_why": e.get("m_why") or "",
                     "m_check": e.get("m_check"), "m_prompt": e.get("m_prompt") or "", "stale": bool(e.get("stale")),   # 12-20 后三个给时间线画布用：素材块显示动效自检结果、动效工坊抽屉预填提示词、选了又改的句子提示去重新剪
                     "err": e.get("err", ""), "need": e.get("need") or (round(al[l["id"]]["span_end"] - al[l["id"]]["start"], 1) if l["id"] in al else None),
                     "clip": f"/files/projects/{pid}/work/broll/{l['id']}.mp4?v={int(f.stat().st_mtime)}" if f.exists() and is_b else ""})
    credits = sorted({(r["pick"]["site"], r["pick"].get("author", ""), r["pick"].get("page", "")) for r in rows if r["broll"] and r.get("pick") and not r["off"] and not r["local"]})
    import ai_image as AI_IMG
    mc = MD.public_config()
    icfg = (MD.config().get("ai_image") or {})
    return {"rows": rows, "ready": mc["ready"], "enabled_sites": mc.get("enabled_sites") or [],
            "pexafy_ready": bool(mc.get("pexafy_ready")),
            "ai_video_ready": mc["ai_video_ready"],
            "ai_video_model": (mc.get("ai_video") or {}).get("model", ""),
            "ai_image_ready": AI_IMG.is_ready(icfg),
            "ai_image_model": AI_IMG.resolve_config(icfg).get("model", ""),
            "ai_pick": MD.config().get("ai_pick", True), "tts": TTS(p),
            "credits": [{"site": a, "author": b, "page": c} for a, b, c in credits]}


def draft_script(pid, p=None):
    """项目来自哪份草稿的导演稿（scripts/<cid>/script.json）。老项目没记，按句子文字对上；对上后记进 project.json。"""
    p = p or load(pid)
    src = p.get("script_src")
    if src and (OP.DATA_ROOT / src).exists(): return OP.DATA_ROOT / src
    sc = _script(pid, p)
    if not sc: return None
    sig = [l.get("text") for l in sc.get("lines", [])][:6]
    for f in sorted((OP.SCRIPTS).glob("*/script.json"), key=lambda x: -x.stat().st_mtime):
        try: d = json.loads(f.read_text(encoding="utf-8"))
        except Exception: continue
        if [l.get("text") for l in d.get("lines", [])][:6] == sig:
            p["script_src"] = OP.rel(f); save(pid, p); return f
    return None


def sync_visuals(src_lines, dst_file, ids):
    """把几句的画面（visual）从一份导演稿抄到另一份；句子文字对不上的不抄。"""
    d = jload(dst_file, None)
    if TP.active(d):
        return 0
    if not d: return 0
    by = {l["id"]: l for l in src_lines}; n = 0
    for l in d.get("lines", []):
        s_ = by.get(l["id"])
        if l["id"] in ids and s_ and s_.get("text") == l.get("text"):
            l["visual"] = s_.get("visual")
            if s_.get("kw_fx"): l["kw_fx"] = s_["kw_fx"]
            else: l.pop("kw_fx", None)
            n += 1
    if n: jsave(dst_file, d)
    return n


def projects_of_draft(script_rel):
    """用这份草稿导演稿建的项目（导演稿页改了素材句，要同步过去）。"""
    out = []
    for f in PROJECTS.glob("*/project.json"):
        try: p = json.loads(f.read_text(encoding="utf-8"))
        except Exception: continue
        if p.get("script_src") == script_rel: out.append(f.parent.name)
    return out


def broll_auto(pid, p, sc, S):
    """AI 帮我挑：从现有导演稿的出镜句里挑适合配空镜的几句，写好搜索词，改成素材句。"""
    import ai, media as MD
    dens = MD.config().get("density", "中"); n = {"少": 3, "中": 5, "多": 8}.get(dens, 5)
    ls = [l for l in sc["lines"] if (l.get("text") or "").strip() not in ("", "—", "-")]
    cand = [l for i, l in enumerate(ls) if ((l.get("visual") or {}).get("type") or "aroll") == "aroll" and i > 0 and i < len(ls) - 1 and l.get("role") not in ("hook", "cta", "outro")]
    if not cand: raise ValueError("导演稿里没有可以改成素材的出镜句（第一句、结尾和已经有版式 / 录屏的句子不改）")
    txt = "\n".join(f"{l['id']}（{l.get('role') or ''}）：{l['text']}" for l in cand)
    r = ai.chat_json("broll_plan", "你是短视频导演，给口播视频配素材站空镜。只输出 JSON。",
                     f"下面是一条口播视频里还只有出镜画面的句子。挑出最适合配真实拍摄空镜（B-roll）的 {n} 句以内：痛点、场景描述、讲概念、情绪、转折类优先；"
                     f"要真实操作演示的、金句、需要观众看着人说的不选；不要连着 3 句都选。每句写 Pexels 英文搜索词（1–3 个词，写镜头里能拍到的具体东西，不要品牌、名人）、一个备用词、一句中文画面意思、一句为什么选它。\n"
                     f"输出 {{\"picks\": [{{\"id\": \"L3\", \"query\": \"...\", \"alt\": [\"...\"], \"zh\": \"...\", \"why\": \"...\"}}]}}\n\n{txt}")
    ok = {l["id"]: l for l in cand}; got = []
    for x in (r.get("picks") or [])[:n]:
        l = ok.get(x.get("id")); q = (x.get("query") or "").strip()
        if not l or not q: continue
        old = l.get("visual") or {"type": "aroll"}
        keep = {k: v for k, v in old.items() if k == "title"}
        l["visual"] = {"type": "broll", "query": q, "alt": [a for a in (x.get("alt") or []) if isinstance(a, str)][:2], "zh": x.get("zh") or "", **keep}
        S[l["id"]] = {"query": q, "alt": l["visual"]["alt"], "why_pick": x.get("why") or "", "prev": old}
        got.append(l["id"])
    if not got: raise ValueError("AI 没挑出合适的句子，可以手动在下面点「改成素材」")
    for lid in got:   # 先搜一批候选，时间线画布里马上能看到缩略图（Key 没填就跳过）
        try: S[lid]["cands"] = MD.search(S[lid]["query"], p["aspect"], 0)[:12]
        except Exception: pass
    return got


def broll_act(pid, b):
    import media as MD
    p = load(pid); S = jload(W(pid) / "broll.json", {}) or {}; lid = b.get("id"); act = b.get("act")
    if TP.active(_script(pid,p)):
        raise ValueError("请在独立素材或动效轨道编辑片段")
    e = S.setdefault(lid, {})
    changed = []
    if act == "auto":   # 名字冲突：老的「重新挑」叫 repick
        act = "repick"
    if act == "ai_pick":
        sc = _script(pid, p)
        if not sc: raise ValueError("这个项目没有文案")
        S.pop(lid, None); changed = broll_auto(pid, p, sc, S); jsave(pdir(pid) / p["script"], sc)
        res = None
    elif act in ("add", "remove"):   # 出镜句 ↔ 素材句：改的是项目里的 script.json
        sc = _script(pid, p)
        if not sc: raise ValueError("这个项目没有文案")
        l = next((x for x in sc["lines"] if x["id"] == lid), None)
        if not l: raise ValueError(f"找不到 {lid}")
        if act == "add":
            q = MD.to_query(b.get("query") or l.get("text", ""))
            old = l.get("visual") or {"type": "aroll"}
            keep = {k: v for k, v in old.items() if k == "title"}
            l["visual"] = {"type": "broll", "query": q, "alt": [], "zh": b.get("query") or "", **keep}
            e.clear(); e["query"] = q; e["stale"] = True
            if old.get("type") != "broll": e["prev"] = old   # 改回去时恢复原来的画面（版式 / 出镜大字）
        else:
            prev = (S.get(lid) or {}).get("prev")
            keep = {k: v for k, v in (l.get("visual") or {}).items() if k == "title"}
            l["visual"] = prev or {"type": "aroll", **keep}; S.pop(lid, None)
        jsave(pdir(pid) / p["script"], sc); changed = [lid]
    elif act == "search":
        q = MD.to_query(b.get("query") or e.get("query") or "")
        if not q: raise ValueError("先写搜索词")
        e["query"] = q; e["cands"] = MD.search(q, p["aspect"], float(e.get("need") or 0))[:12]
        if not e["cands"]: raise ValueError(f"「{q}」没搜到合适的素材（方向、清晰度、时长都要够），换个词试试")
    elif act == "pick":   # 12-20 起 pick / motion / repick / local / off / add 都记一笔 stale（改过、还没重新剪）；stage_broll 给这句重新出片后清掉
        c = next((x for x in e.get("cands") or [] if x["id"] == b.get("cand")), None)
        if not c: raise ValueError("这个候选已经不在列表里了，重新搜一次")
        e.update(pick=c, why="你选的", local="", off=False, err=""); e.pop("offset", None); e.pop("motion", None); e.pop("m_built", None); e["stale"] = True
    elif act == "motion":   # 12-15 用动效补这句：AI 选版式渲染成片段（重跑 broll 阶段时生成）
        e.update(motion=True, local="", off=False, err=""); e.pop("pick", None); e.pop("why", None); e.pop("m_built", None); e["stale"] = True
    elif act == "repick":   # 重新让 AI / 默认规则挑
        e.pop("pick", None); e.pop("why", None); e.pop("motion", None); e["stale"] = True
    elif act == "off": e["off"] = True; e["stale"] = True
    elif act == "on": e["off"] = False
    elif act == "local":
        fn = b.get("file") or ""
        if not (pdir(pid) / "raw" / fn).exists(): raise ValueError("先把文件放进项目素材文件夹")
        e.update(local=fn, off=False, err=""); e.pop("motion", None); e["stale"] = True
    elif act == "ai_video":
        import ai_video as AV
        sc = _script(pid, p)
        ln = next((x for x in (sc or {}).get("lines", []) if x["id"] == lid), None)
        prompt = (b.get("prompt") or e.get("query") or (ln or {}).get("text") or "").strip()
        if not prompt: raise ValueError("先填写 AI 视频提示词")
        cfg = (MD.config().get("ai_video") or {})
        dur = int(b.get("duration") or cfg.get("duration") or 5)
        safe_lid = re.sub(r"[^\w-]+", "_", str(lid or "clip"))
        fn = f"ai_{safe_lid}_{int(time.time())}.mp4"
        out_path = pdir(pid) / "raw" / fn
        AV.generate_video(prompt, aspect=p.get("aspect", "9x16"), duration=dur, out_path=out_path, cfg=cfg)
        e.update(local=fn, off=False, err="", ai_prompt=prompt, ai_model=cfg.get("model", ""), why="AI 生成视频")
        e.pop("motion", None); e.pop("pick", None); e.pop("m_built", None); e["stale"] = True
    elif act == "ai_image_prompt":
        import ai
        sc = _script(pid, p)
        lines_all = (sc or {}).get("lines") or []
        idx = next((i for i, x in enumerate(lines_all) if x.get("id") == lid), -1)
        ln = lines_all[idx] if idx >= 0 else {}
        prev_txt = lines_all[idx - 1].get("text", "") if idx > 0 else ""
        next_txt = lines_all[idx + 1].get("text", "") if 0 <= idx < len(lines_all) - 1 else ""
        cur_p = (b.get("prompt") or "").strip()
        aspect = (b.get("aspect") or p.get("aspect") or "9x16").strip()
        style = (b.get("style") or "").strip()
        tags = [str(x).strip() for x in (b.get("tags") or []) if str(x).strip()]
        sys_p = (
            "你是短视频视觉导演与 AI 生图提示词专家。请根据口播内容与上下文，写出一条适合 B-roll 配图的高质量生图提示词（中文）。"
            "要求：具体描写画面主体、场景环境、构图景别、光线氛围与质感，避免抽象说教；除非明确需要，不要在画面里放杂乱文字。"
            "只输出 JSON：{\"prompt\": \"完整的生图提示词（60–140字）\"}"
        )
        user_p = (
            f"视频主题：{p.get('title') or (sc or {}).get('topic') or ''}\n"
            f"目标画幅：{aspect}\n"
            + (f"指定风格：{style}\n" if style else "")
            + (f"画面要求：{'、'.join(tags)}\n" if tags else "")
            + (f"上一句口播：{prev_txt}\n" if prev_txt else "")
            + f"本句口播（{lid}）：{ln.get('text') or e.get('text') or ''}\n"
            + (f"下一句口播：{next_txt}\n" if next_txt else "")
            + (f"用户当前草稿/关键词：{cur_p or e.get('zh') or e.get('query') or ''}\n" if (cur_p or e.get("zh") or e.get("query")) else "")
            + "请直接输出一条画面感强、可直接用于 AI 生图的完整提示词。"
        )
        r = ai.chat_json("image_prompt", sys_p, user_p)
        gen_p = (r.get("prompt") or "").strip() if isinstance(r, dict) else ""
        if not gen_p:
            raise ValueError("AI 未生成有效提示词，请重试")
        return {"ok": True, "prompt": gen_p}
    elif act == "ai_image":
        import ai_image as AI_IMG
        sc = _script(pid, p)
        ln = next((x for x in (sc or {}).get("lines", []) if x["id"] == lid), None)
        raw_prompt = (b.get("prompt") or e.get("zh") or e.get("query") or (ln or {}).get("text") or "").strip()
        if not raw_prompt: raise ValueError("先填写 AI 生图提示词")
        aspect = (b.get("aspect") or p.get("aspect") or "9x16").strip()
        style = (b.get("style") or "").strip()
        tags = [str(x).strip() for x in (b.get("tags") or []) if str(x).strip()]
        extra_bits = [x for x in ([style] + tags) if x and x not in raw_prompt]
        final_prompt = raw_prompt + ("，" + "，".join(extra_bits) if extra_bits else "")
        cfg = (MD.config().get("ai_image") or {})
        safe_lid = re.sub(r"[^\w-]+", "_", str(lid or "img"))
        fn = f"aiimg_{safe_lid}_{int(time.time())}.png"
        out_path = pdir(pid) / "raw" / fn
        res = AI_IMG.generate_image(final_prompt, aspect=aspect, out_path=out_path, cfg=cfg)
        e.update(local=fn, off=False, err="", ai_prompt=final_prompt, ai_model=res.get("model", ""), why="AI 生成图片")
        e.pop("motion", None); e.pop("pick", None); e.pop("m_built", None); e["stale"] = True
    elif act == "pexafy_search":
        q = (b.get("query") or e.get("zh") or e.get("query") or "").strip()
        if not q: raise ValueError("先写搜索词")
        aspect = (b.get("aspect") or p.get("aspect") or "9x16").strip()
        items = MD.search_pexafy(q, aspect=aspect, n=18)
        return {"ok": True, "query": q, "items": items}
    elif act == "pexafy_pick":
        url = (b.get("url") or "").strip()
        if not (url.startswith("http://") or url.startswith("https://")):
            raise ValueError("图片地址无效")
        import urllib.parse as _up
        pth = _up.urlparse(url).path.lower()
        ext = next((x for x in (".png", ".webp", ".jpeg", ".jpg") if pth.endswith(x)), ".jpg")
        if ext == ".jpeg": ext = ".jpg"
        safe_lid = re.sub(r"[^\w-]+", "_", str(lid or "img"))
        fn = f"pexafy_{safe_lid}_{int(time.time())}{ext}"
        out_path = pdir(pid) / "raw" / fn
        MD.download_image(url, out_path)
        src_site = (b.get("source") or "Pexafy").strip()
        author = (b.get("author") or "").strip()
        why = f"Pexafy 免费图片（{src_site}{' · ' + author if author else ''}）"
        e.update(local=fn, off=False, err="", why=why)
        e.pop("motion", None); e.pop("pick", None); e.pop("m_built", None); e["stale"] = True
    else:
        raise ValueError(f"不认识的操作：{act}")
    S.pop(None, None); jsave(W(pid) / "broll.json", S)
    out = broll_view(pid)
    if changed:   # 同步回草稿的导演稿（导演稿页面也能看到这些素材句）
        try:
            f = draft_script(pid, load(pid)); sc = _script(pid, load(pid))
            out["synced"] = sync_visuals(sc["lines"], f, set(changed)) if f and sc else 0
        except Exception as ex: out["synced_err"] = str(ex)[:120]
        out["changed"] = changed
    return out


# ---------------- 12-15 素材驱动：AI 找录屏起点 / 动效补位 ----------------
def screen_transcript(pid, fn):
    """一条录屏的本机转写（缓存：文件名 + 大小 + mtime 变了才重转）。没有音轨的录屏返回空转写不报错。"""
    src = pdir(pid) / "raw" / fn
    ms = round(audio_late_start(src) * 1000)   # 录屏的音轨也可能比文件晚开始：转写时间同样加上这个差才是录屏文件里的秒数；没偏移的签名不变，旧缓存照用
    sig = hashlib.md5((f"{fn}|{src.stat().st_size}|{int(src.stat().st_mtime)}" + (f"|shift{ms}" if ms else "")).encode()).hexdigest()[:10]
    cache = W(pid) / "screen_transcripts" / f"{Path(fn).stem}_{sig}.json"
    cache.parent.mkdir(exist_ok=True)
    if cache.exists(): return jload(cache, {}) or {}
    wav = cache.with_suffix(".wav")
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    try:
        sh([PY, str(TOOLS / "transcribe.py"), str(wav), str(cache)])
        shift_clock(cache, ms / 1000)
    finally:
        try: wav.unlink()
        except OSError: pass
    return jload(cache, {}) or {}


def screen_plan(pid, keys=None):
    """12-15 AI 找录屏起点：长录屏被几个录屏位分着用（或某位该从中间看）时，
    按每个位要的画面在转写里定位起点，写回 screens（12-18 位配多条录屏时每条各一个起点，保持列表结构）。"""
    import ai
    p = load(pid); sc = _script(pid, p)
    if not sc: raise ValueError("这个项目没有文案")
    slots = {}
    for l in sc.get("lines", []):
        v = l.get("visual") or {}
        if v.get("type") == "screen":
            k = screen_key(l); slots.setdefault(k, v.get("need") or "")
    if TP.active(sc):
        slots = {TP.slot(c):c.get("need","") for c in sc.get("screen_shots",[]) if not c.get("source")}
    if keys: slots = {k: n for k, n in slots.items() if k in keys}
    use = {}
    for k, need in slots.items():
        fns = screen_slots((p.get("screens") or {}).get(k))
        if fns: use[k] = {"need": need, "files": [{"file": fn, "now": s} for fn, s in fns]}
    if not use: raise ValueError("还没有录屏位绑了文件：先在素材区把录屏拖到位上")
    trs = {}
    for u in use.values():
        for f_ in u["files"]:
            if f_["file"] not in trs:
                try: trs[f_["file"]] = screen_transcript(pid, f_["file"])
                except Exception as ex: trs[f_["file"]] = {"error": str(ex)[:120]}
    files_txt = []
    for fn, tr in trs.items():
        segs = [{"t": round(float(x.get("start") or 0), 1), "text": ((x.get("text_punct") or x.get("text") or "").strip())[:60]}
                for x in (tr.get("segments") or []) if (x.get("text_punct") or x.get("text") or "").strip()]
        head = f"录屏文件「{fn}」" + ("（没有声音 / 转写为空，只能保持原起点）" if tr.get("error") or not segs else "的转写：")
        files_txt.append(head + ("" if tr.get("error") or not segs else "\n" + json.dumps(segs, ensure_ascii=False)[:8000]))
    slots_txt = "\n".join(
        f"- 位「{k}」要的画面：{u['need'] or '（没写，按位名理解）'}；配了 {len(u['files'])} 条录屏（按顺序接着播）：" +
        "；".join(f"「{f_['file']}」（现在从 {f_['now']} 秒开始）" for f_ in u["files"])
        for k, u in use.items())
    r = ai.chat_json("screen", "你帮剪辑师定位录屏片段，只输出 JSON。",
                     "一条长录屏常常被文案里的几个「录屏位」分着用；有的位还配了不止一条录屏（按顺序接着播）。"
                     "请按每个位要的画面，在对应录屏文件的转写里找最合适的开始秒数——转写里从哪里开始讲 / 开始演示那个内容，就从那里稍微往前一点开始；找不到明显对应的就保持原起点。\n"
                     "【录屏文件】\n" + "\n\n".join(files_txt) + "\n【录屏位】\n" + slots_txt +
                     '\n只输出 JSON：{"starts": [{"key": "位名", "file": "录屏文件名", "start": 秒数, "why": "一句话理由"}]}，'
                     "每个位的每条录屏各一条（AI 没把握的条目可以不返回、保持原起点），start 是数字。")
    got = {}
    for x in r.get("starts") or []:
        k = x.get("key"); fn = x.get("file")
        if k not in use: continue
        tgt = next((f_ for f_ in use[k]["files"] if f_["file"] == fn), use[k]["files"][0])   # 没给 file（或给错）按第一条算
        try: got[(k, tgt["file"])] = {"file": tgt["file"], "start": round(max(0.0, float(x.get("start") or 0)), 1), "why": str(x.get("why") or "")[:80]}
        except (TypeError, ValueError): pass
    if not got: raise ai.AIError("AI 没给出起点建议，再试一次或在位上手动填起点")
    changed = []
    for (k, fn), g in got.items():
        cur = (p.get("screens") or {}).get(k)
        if isinstance(cur, list):   # 多条：更新列表里对应的那条，其他保持
            for f_ in cur:
                if (f_.get("file") or "") == fn: f_.update(g); changed.append(k); break
        else:   # 单条（老结构）：整体升级为 {file, start, why}
            fn0, _ = screen_slot(cur)
            if not fn0 or fn0 == fn: p["screens"][k] = g; changed.append(k)
    save(pid, p)
    changed = sorted(set(changed))
    return {"changed": changed, "starts": {k: g for (k, _), g in got.items()}}


def motion_fill(pid, keys=None):
    """12-15 没录屏的位用动效补：AI 把这些位的 screen 句改写成版式画面。
    只改项目自己的 script.json（句子 id / text 不动），改完重跑 layouts→timeline→preview 就出片。"""
    import ai
    p = load(pid)
    if not p.get("script"): raise ValueError("这个项目没有文案")
    f = pdir(pid) / p["script"]; sc = jload(f)
    empty = [k for k in screen_needs(sc) if not screen_slots((p.get("screens") or {}).get(k))]
    todo = [k for k in (keys or empty) if k in empty] if keys else empty
    if not todo: raise ValueError("没有需要补的录屏位（都有文件了，或在「常用设置」里选中要补的位）")
    if TP.active(sc):
        import writer as WR
        return TE.fill_slots(sys.modules[__name__],pid,f,sc,todo,ai,WR)
    lines = [l for l in sc.get("lines", []) if (l.get("visual") or {}).get("type") == "screen" and screen_key(l) in todo]
    if not lines: raise ValueError("这些位上没有录屏句")
    import writer as WR
    cat = {x["name"]: {v["id"] for v in x.get("vars", [])} | set(x.get("hidden_vars", []))
           for x in (OP.layout_catalog() or {}).get("layouts", [])}
    asks = "\n".join(f"- 位「{screen_key(l)}」｜句子 {l['id']}：「{l.get('text', '')}」（画面要求：{(l.get('visual') or {}).get('need', '')}）" for l in lines)
    r = ai.chat_json("motion", "你是短视频导演，只输出 JSON。",
                     "下面这些句子原本要配录屏，但录屏素材没有。同一录屏位优先延续同一版式和标题，只用稿中真实信息做说明，禁止伪造操作结果"
                     "（数字、对比、步骤、清单、金句优先做成版式；纯情绪句用大字标题类；这句如果是演示操作类、实在没有合适的版式，可选 layout 里最接近的说明版式）。\n"
                     "可用版式和变量：\n" + WR.layouts_text()[:16000] + "\n【要补的句子】\n" + asks +
                     '\n只输出 JSON：{"fills": [{"id": "L3", "layout": "版式名", "data": {按该版式变量填这句的真实内容}}]}，每句一条。')
    fills = {x.get("id"): x for x in r.get("fills") or []}
    miss = [l["id"] for l in lines if l["id"] not in fills]
    if miss:   # 12-15 模型有时对「演示类」句子交空卷：点名追问一轮
        lines2 = [l for l in lines if l["id"] in miss]
        asks2 = "\n".join(f"- {l['id']}：「{l.get('text', '')}」（{((l.get('visual') or {}).get('need') or '')}）" for l in lines2)
        try:
            r2 = ai.chat_json("motion", "你是短视频导演，只输出 JSON。",
                              "上一轮你有几句没给方案。每一句都必须给一个版式（拿不准就选定义卡 / 大字标题这类通用版式，data 用句子原词填）。\n"
                              "【这几句必须逐条给】\n" + asks2 + '\n只输出 JSON：{"fills": [{"id": "…", "layout": "…", "data": {…}}]}，一句不落。',
                              max_tokens=4000)
            for x in r2.get("fills") or []: fills.setdefault(x.get("id"), x)
        except ai.AIError: pass
    done, errs = [], []
    for l in lines:
        x = fills.get(l["id"])
        if not x: errs.append(f"{l['id']} 没有返回，跳过"); continue
        name = (x.get("layout") or "").strip()
        if name not in cat: errs.append(f"{l['id']} 版式「{name or '（空）'}」不在版式库里，跳过"); continue
        data = _clean_layout_data(x.get("data"), cat[name])
        l["visual"] = {"type": "layout", "layout": name, "data": data}
        done.append(l["id"])
    jsave(f, sc)
    return {"filled": done, "errors": errs, "keys": todo}


def _motion_decision_lib():
    """加载动效匹配决策库（layout_usage.json + layouts.json）：意图分类表 + 版式意图/调性/位置/适用场景映射。"""
    usage = OP.layout_usage() or {}
    cat = OP.layout_catalog() or {}
    intents = [x for x in (usage.get("intents") or []) if isinstance(x, dict) and x.get("id")]
    by_intent = {x["id"]: x for x in intents}
    iname = {x["id"]: x.get("name", x["id"]) for x in intents}
    u_lays = usage.get("layouts") or {}
    by_layout = {}
    for x in (cat.get("layouts") or []):
        nm = x.get("name")
        if not nm: continue
        u = u_lays.get(nm) or {}
        its = list(u.get("i") or x.get("intents") or [])
        by_layout[nm] = {
            "name": nm,
            "label": x.get("label") or nm,
            "vars": x.get("vars") or [],
            "hidden_vars": x.get("hidden_vars") or [],
            "intents": its,
            "intent_names": [iname.get(i, i) for i in its],
            "tone": u.get("t") or x.get("tone") or "",
            "slot": u.get("s") or x.get("slot") or "",
            "when": u.get("w") or x.get("when") or "",
            "example": u.get("x") or x.get("example") or "",
            "capabilities": x.get("capabilities") or {},
            "previewable": nm not in ("screen-annotate", "vertical-frame"),
        }
    return {"intents": intents, "by_intent": by_intent, "iname": iname, "by_layout": by_layout}


def _rank_motion_candidates(lib, intent_id, secondary_id="", tones=(), avoid=(), ai_picks=(), limit=5, preferred=()):
    """按决策库意图、包装偏好调性、AI 点评与同意图复用，对可用版式排序并返回前 limit 个推荐。"""
    by_layout = lib["by_layout"]
    by_intent = lib["by_intent"]
    tone_set = set(tones or ())
    avoid_set = set(avoid or ())
    reused = set(preferred or ()) - avoid_set
    ai_map = {}
    for idx, x in enumerate(ai_picks or ()):
        if isinstance(x, dict):
            nm = (x.get("layout") or x.get("name") or "").strip()
            if nm and nm not in ai_map: ai_map[nm] = (idx, str(x.get("why") or "").strip()[:80])
        elif isinstance(x, str) and x.strip() and x.strip() not in ai_map:
            ai_map[x.strip()] = (idx, "")

    prim_it = by_intent.get(intent_id) or {}
    sec_it = by_intent.get(secondary_id) or {}
    prim_picks = list(prim_it.get("picks") or [])
    sec_picks = list(sec_it.get("picks") or [])

    pool = []
    seen = set()
    def add_name(nm):
        if nm in seen or nm not in by_layout: return
        if not by_layout[nm].get("previewable", True): return
        seen.add(nm); pool.append(nm)

    for nm in ai_map: add_name(nm)
    for nm in prim_picks: add_name(nm)
    for nm, info in by_layout.items():
        if intent_id and intent_id in info["intents"]: add_name(nm)
    if secondary_id:
        for nm in sec_picks: add_name(nm)
        for nm, info in by_layout.items():
            if secondary_id in info["intents"]: add_name(nm)
    if not pool:
        for it in lib["intents"][:3]:
            for nm in (it.get("picks") or []): add_name(nm)

    def score(nm):
        info = by_layout[nm]
        sc = 0.0
        if nm in ai_map: sc += 40 - ai_map[nm][0] * 4
        if nm in prim_picks: sc += 32 - min(10, prim_picks.index(nm)) * 2.5
        if intent_id and intent_id in info["intents"]: sc += 16
        if secondary_id and nm in sec_picks: sc += 12 - min(6, sec_picks.index(nm)) * 1.5
        if secondary_id and secondary_id in info["intents"]: sc += 8
        if tone_set and info.get("tone") in tone_set: sc += 9
        if nm in reused and (nm in prim_picks or intent_id in info["intents"]): sc += 7
        if nm in avoid_set: sc -= 22
        return sc

    pool.sort(key=lambda nm: (-score(nm), nm))
    out = []
    for nm in pool[:limit]:
        info = by_layout[nm]
        why = (ai_map.get(nm) or (0, ""))[1] or info.get("when") or ""
        out.append({
            "name": nm,
            "label": info["label"],
            "tone": info["tone"],
            "slot": info["slot"],
            "when": info["when"],
            "intents": info["intents"],
            "intent_names": info["intent_names"],
            "why": why,
        })
    return out


def motion_analyze(pid, b):
    """AI 分析口播稿内容：生成动效提示词 + 按 24 类意图决策库判定意图并推荐 3–5 个匹配版式。"""
    import ai
    p = load(pid)
    sc = _script(pid, p)
    if not sc: raise ValueError("这个项目没有文案")
    lid = (b.get("id") or "").strip()
    lines = sc.get("lines") or []
    idx = next((i for i, x in enumerate(lines) if x.get("id") == lid), -1)
    if idx < 0: raise ValueError(f"找不到句子 {lid}")
    l = lines[idx]
    v = l.get("visual") or {}
    user_note = (b.get("prompt") or "").strip()
    lib = _motion_decision_lib()
    if not lib["intents"]: raise ValueError("决策库 layout_usage.json 为空或不存在")

    # 相邻句子已用版式（同意图优先沿用）
    neighbors = []
    for j in (idx - 1, idx + 1):
        if 0 <= j < len(lines):
            lv = lines[j].get("visual") or {}
            if lv.get("layout"): neighbors.append(lv["layout"])
    pkg = packaging_of(p, sc) or {}
    tones = list(pkg.get("layout_tones") or [])
    chs = sc.get("chapters") or []
    ch_num = l.get("chapter")
    ch_title = chs[ch_num - 1] if isinstance(ch_num, int) and 0 < ch_num <= len(chs) else ""
    prev_txt = lines[idx - 1].get("text", "")[:60] if idx > 0 else ""
    next_txt = lines[idx + 1].get("text", "")[:60] if idx + 1 < len(lines) else ""

    intents_brief = "\n".join(
        f"- {it['id']}（{it['name']}）：{it.get('signal', '')}｜代表版式：{'、'.join(f'{n}({lib["by_layout"].get(n, {}).get("label", n)})' for n in (it.get('picks') or [])[:6])}"
        for it in lib["intents"]
    )
    sys_msg = "你是短视频动效导演，负责根据口播稿内容判定表达意图、生成可直接用于生成动效画面的提示词，并从决策库挑选最匹配的版式。只输出 JSON。"
    user_msg = (
        f"【当前口播】{lid}（角色：{l.get('role') or '未标'}）：「{l.get('text', '')}」"
        + (f"\n【所属章节】{ch_title}" if ch_title else "")
        + (f"\n【上一句】{prev_txt}" if prev_txt else "")
        + (f"\n【下一句】{next_txt}" if next_txt else "")
        + (f"\n【导演稿原画面要求】{v.get('need')}" if v.get("need") else "")
        + (f"\n【用户补充要求】{user_note}" if user_note else "")
        + (f"\n【当前包装偏好调性】{'、'.join(tones)}" if tones else "")
        + (f"\n【相邻已用版式（同一表达任务可复用）】{'、'.join(neighbors)}" if neighbors else "")
        + f"\n【画幅】{p.get('aspect', '9x16')}｜【风格】{style_name(p)}"
        + "\n\n【动效匹配决策库（24 类意图）】\n" + intents_brief
        + "\n\n请完成三件事：\n"
        + "1. intent：从上面 24 个意图 id 中选 1 个最贴合这句口播的主意图（必填，必须精确匹配上面的 id）；如有次要意图填 secondary_intent，否则为空字符串。\n"
        + "2. prompt：写一段 25–60 字的中文「动效提示词」，说明画面应该呈现什么结构、突出哪些原句核心词/数字/对比关系、视觉层次怎么排（具体可直接给 AI 填版式，不要空话）。\n"
        + "3. picks：从主意图（及次要意图）的代表版式里挑 3 个最贴合这句口播的版式英文名，每条附一句 15 字以内的推荐理由 why。\n"
        + '只输出 JSON：{"intent": "意图id", "secondary_intent": "", "reason": "一句话说明为什么判到这类意图", "prompt": "动效提示词", "picks": [{"layout": "版式英文名", "why": "推荐理由"}]}'
    )
    import director
    kind = p.get("video_type") or sc.get("video_type")
    profile = director.profile_for(kind, pkg.get("id")) if kind in director.PROFILES else {}
    accents = profile.get("layouts", ())
    if profile:
        user_msg += "\n" + profile["guide"] + " 复用相邻镜头的构图和主题。"
        if accents:
            user_msg += "\n" + profile["example"]
    r = ai.chat_json("motion", sys_msg, user_msg)
    intent_id = (r.get("intent") or "").strip()
    if intent_id not in lib["by_intent"]:
        # 容错：若模型返回了中文意图名，反查 id
        rev = {it["name"]: it["id"] for it in lib["intents"]}
        intent_id = rev.get(intent_id) or lib["intents"][0]["id"]
    sec_id = (r.get("secondary_intent") or "").strip()
    if sec_id not in lib["by_intent"] or sec_id == intent_id:
        rev = {it["name"]: it["id"] for it in lib["intents"]}
        sec_id = rev.get(sec_id, "")
        if sec_id == intent_id: sec_id = ""
    recs = _rank_motion_candidates(lib, intent_id, sec_id, tones=tones, preferred=(*neighbors, *accents),
                                   ai_picks=r.get("picks") or [], limit=10 if accents else 5)
    if profile:
        recs = director.rank(recs, kind, False, pkg.get("id"))[:5]
    it_obj = lib["by_intent"][intent_id]
    return {
        "ok": True,
        "intent": intent_id,
        "intent_name": it_obj.get("name", intent_id),
        "intent_signal": it_obj.get("signal", ""),
        "secondary_intent": sec_id,
        "secondary_intent_name": (lib["by_intent"].get(sec_id) or {}).get("name", "") if sec_id else "",
        "reason": str(r.get("reason") or "").strip()[:120],
        "prompt": str(r.get("prompt") or "").strip()[:300],
        "recommendations": recs,
    }


def line_layout_act(pid, b):
    """项目页逐句修改 Motion 版式（script.json 中 visual.type == 'layout'）。
    支持：
      save    保存版式名、数据、可选单句风格到项目 script.json，并同步回关联草稿；
      remove  改回口播画面（aroll），同时清理已渲染的 work/layouts/<id>.mp4；
      ai_fill 按这句口播（和可选提示词）让 AI 生成该版式的 data，或按决策库重选版式 + 填 data（不直接写盘，确认保存后生效）。
    """
    p = load(pid)
    if not p.get("script"): raise ValueError("这个项目没有文案")
    f = pdir(pid) / p["script"]; sc = jload(f)
    if TP.active(sc):
        raise ValueError("跨句导演稿请点击动效分镜编辑")
    if not sc: raise ValueError("读不到项目的导演稿")
    lid = (b.get("id") or "").strip(); act = (b.get("act") or "").strip()
    l = next((x for x in sc.get("lines", []) if x.get("id") == lid), None)
    if not l: raise ValueError(f"找不到句子 {lid}")

    if act == "ai_fill":
        import ai, writer as WR
        lays = (OP.layout_catalog() or {}).get("layouts", [])
        by = {x["name"]: x for x in lays}
        cat = {x["name"]: {v["id"] for v in x.get("vars", [])} | set(x.get("hidden_vars", [])) for x in lays}
        layout = (b.get("layout") or "").strip()
        prompt = (b.get("prompt") or "").strip()
        if layout:
            if layout not in cat: raise ValueError(f"版式「{layout}」不在版式库里")
            meta = by[layout]
            r = ai.chat_json("motion", "你给短视频填动态图文内容，只输出 JSON。",
                             f"这句口播：「{l.get('text', '')}」" + (f"\n想要的效果 / 要求：{prompt}" if prompt else "") +
                             f"\n使用版式「{layout}」（{meta.get('label', '')}），变量说明与格式示例：\n{_layout_vars_prompt(meta)}"
                             "\n严格按照示例的字段名和数据结构（数组/对象）填这句的真实内容，不要填 bg 字段。只输出 JSON：{\"data\": {按变量填}}")
            data = _clean_layout_data(r.get("data"), cat[layout])
            return {"ok": True, "layout": layout, "data": data}
        cand_txt = ""
        analysis = None
        try:
            analysis = motion_analyze(pid, {"id": lid, "prompt": prompt})
            recs = analysis.get("recommendations") or []
            if recs:
                rows_txt = []
                for rc in recs:
                    meta = by.get(rc["name"]) or {}
                    vs = "；".join(f"{v['id']}={v.get('label', '')[:50]}" for v in meta.get("vars", []) if v.get("id") != "bg")
                    rows_txt.append(f"- {rc['name']}（{rc['label']} · {rc.get('tone', '')}）：{rc.get('when', '')}｜变量：{vs or '无'}")
                cand_txt = f"决策库判定意图：「{analysis.get('intent_name', '')}」（{analysis.get('reason', '')}），推荐动效提示词：{analysis.get('prompt', '')}\n候选版式（优先从中选 1 个）：\n" + "\n".join(rows_txt)
                if not prompt and analysis.get("prompt"): prompt = analysis["prompt"]
        except Exception:
            cand_txt = ""
        r = ai.chat_json("motion", "你给短视频配动态图文画面，只输出 JSON。",
                         f"这句口播：「{l.get('text', '')}」" + (f"\n想要的效果 / 要求：{prompt}" if prompt else "") +
                         "\n从下面的版式里选一个最适合把这句内容放上屏幕的，按它的变量填这句的真实内容"
                         "（数字、对比、步骤、清单、金句优先做成版式；纯情绪句用大字标题类；不要填 bg 字段）。\n" + (cand_txt or ("可用版式（名字 + 变量）：\n" + WR.layouts_text()[:14000])) +
                         "\n只输出 JSON：{\"layout\": \"版式名\", \"data\": {按变量填}}")
        layout = (r.get("layout") or "").strip()
        if layout not in cat: raise ValueError(f"AI 选的版式「{layout or '（空）'}」不在版式库里")
        data = _clean_layout_data(r.get("data"), cat[layout])
        out = {"ok": True, "layout": layout, "data": data}
        if analysis: out["analysis"] = analysis
        return out

    old = l.get("visual") or {}
    keep = {k: v for k, v in old.items() if k == "title"}
    if act == "save":
        layout = (b.get("layout") or "").strip()
        if not layout or not (OP.template_dir(layout) / "template.html").exists():
            raise ValueError(f"版式「{layout or '（空）'}」不存在")
        data = b.get("data")
        if data is None: data = {}
        if not isinstance(data, dict): raise ValueError("版式数据必须是 JSON 对象")
        if "bg" in data and str(data.get("bg") or "").strip() not in ("paper", "green", "white", "transparent"):
            data = {k: v for k, v in data.items() if k != "bg"}
        style = (b.get("style") or "").strip()
        if style and not (ROOT / "motion/styles" / f"{style}.css").exists():
            raise ValueError(f"风格「{style}」不存在")
        vis = {"type": "layout", "layout": layout, "data": data, **keep}
        if style: vis["style"] = style
        if b.get("pip") is True: vis["pip"] = True
        if b.get("overlay") is True: vis["overlay"] = True
        elif b.get("overlay") is False: vis["overlay"] = False
        l["visual"] = vis
    elif act == "remove":
        l["visual"] = {"type": "aroll", **keep}
        (W(pid) / "layouts" / f"{lid}.mp4").unlink(missing_ok=True)
        (W(pid) / "layouts" / f"{lid}.mov").unlink(missing_ok=True)
    else:
        raise ValueError(f"不认识的操作：{act}")

    jsave(f, sc)
    synced = 0
    try:
        df = draft_script(pid, p)
        if df: synced = sync_visuals(sc["lines"], df, {lid})
    except Exception:
        pass
    return {"ok": True, "visual": l["visual"], "synced": synced}


def _sync_fx_to_draft(src_lines, dst_file, ids):
    """把指定句子的特效字段（aroll_fx / sfx / sfx_reason / kw_fx / sticker / transition）同步回关联草稿。"""
    d = jload(dst_file, None)
    if not d: return 0
    by = {l["id"]: l for l in src_lines}; n = 0
    for l in d.get("lines", []):
        s_ = by.get(l["id"])
        if l["id"] in ids and s_ and s_.get("text") == l.get("text"):
            for k in ("aroll_fx", "camera", "sfx", "sfx_reason", "kw_fx", "marks", "keywords", "sticker", "transition"):
                if s_.get(k): l[k] = s_[k]
                else: l.pop(k, None)
            n += 1
    if n: jsave(dst_file, d)
    return n


def line_fx_act(pid, b):
    """时间线直接编辑导演稿元素（人物特效 / 音效 / 关键词 / 贴纸 / 转场）：删除、改选、挪到相邻句。"""
    p = load(pid)
    if not p.get("script"): raise ValueError("这个项目没有文案")
    f = pdir(pid) / p["script"]; sc = jload(f)
    if not sc: raise ValueError("读不到项目的导演稿")
    lines = sc.get("lines", [])
    lid = (b.get("id") or "").strip()
    kind = (b.get("kind") or "").strip()
    act = (b.get("act") or "").strip()
    if kind not in ("aroll_fx", "camera", "sfx", "kw_fx", "sticker", "transition"):
        raise ValueError(f"不支持的元素类型：{kind}")
    l = next((x for x in lines if x.get("id") == lid), None)
    if not l: raise ValueError(f"找不到句子 {lid}")

    touched = {lid}
    name = (b.get("name") or "").strip()
    old = (b.get("old") or "").strip()
    word = (b.get("word") or "").strip()

    if act == "delete":
        if kind == "sfx":
            cur = [x for x in (l.get("sfx") or []) if x != name]
            if cur: l["sfx"] = cur
            else:
                l.pop("sfx", None)
                l.pop("sfx_reason", None)
        elif kind == "kw_fx":
            fx = dict(l.get("kw_fx") or {})
            fx.pop(word, None)
            if fx: l["kw_fx"] = fx
            else: l.pop("kw_fx", None)
            for lk in ("marks", "keywords"):
                if isinstance(l.get(lk), list) and word in l[lk]:
                    nl = [x for x in l[lk] if x != word]
                    if nl: l[lk] = nl
                    else: l.pop(lk, None)
        else:
            l.pop(kind, None)
    elif act == "set":
        if kind == "sfx":
            if not name: raise ValueError("请选择或输入音效名称")
            cur = list(l.get("sfx") or [])
            if old and old in cur:
                cur[cur.index(old)] = name
            elif name not in cur:
                cur.append(name)
            l["sfx"] = cur
        elif kind == "kw_fx":
            if not word: raise ValueError("缺少关键词")
            val = b.get("value") or {}
            fx = dict(l.get("kw_fx") or {})
            if val: fx[word] = val
            else: fx.pop(word, None)
            if fx: l["kw_fx"] = fx
            else: l.pop("kw_fx", None)
        else:
            if kind == "camera" and isinstance(l.get(kind),dict) and name == l[kind].get("mode"):
                return {"ok":True,"synced":0,"touched":[]}
            if name and kind=="transition":
                import transition_plan
                l[kind]=transition_plan.check_manual(lines,lid,name)
            elif name: l[kind] = name
            else: l.pop(kind, None)
    elif act == "move":
        to_id = (b.get("to_id") or "").strip()
        dst = next((x for x in lines if x.get("id") == to_id), None)
        if not dst: raise ValueError(f"找不到目标句子 {to_id}")
        if dst is l: return {"ok": True, "synced": 0}
        touched.add(to_id)
        if kind == "sfx":
            val = name or old
            cur_src = [x for x in (l.get("sfx") or []) if x != val]
            if cur_src: l["sfx"] = cur_src
            else:
                l.pop("sfx", None)
                l.pop("sfx_reason", None)
            cur_dst = list(dst.get("sfx") or [])
            if val and val not in cur_dst: cur_dst.append(val)
            if cur_dst: dst["sfx"] = cur_dst
        elif kind == "kw_fx":
            fx_src = dict(l.get("kw_fx") or {})
            val = fx_src.pop(word, None)
            if fx_src: l["kw_fx"] = fx_src
            else: l.pop("kw_fx", None)
            if val is not None:
                fx_dst = dict(dst.get("kw_fx") or {})
                fx_dst[word] = val
                dst["kw_fx"] = fx_dst
            for lk in ("marks", "keywords"):
                if isinstance(l.get(lk), list) and word in l[lk]:
                    nl = [x for x in l[lk] if x != word]
                    if nl: l[lk] = nl
                    else: l.pop(lk, None)
                    dl = list(dst.get(lk) or [])
                    if word not in dl: dl.append(word)
                    dst[lk] = dl
        else:
            val = l.pop(kind, None)
            if kind == "camera" and isinstance(val,dict) and val.get("planned"):
                val = {**val, "until":to_id, "word":"", "why":"手动移动到当前句"}
            if val: dst[kind] = val
    else:
        raise ValueError(f"不认识的操作：{act}")

    jsave(f, sc)
    synced = 0
    try:
        df = draft_script(pid, p)
        if df: synced = _sync_fx_to_draft(lines, df, touched)
    except Exception:
        pass
    return {"ok": True, "synced": synced, "touched": sorted(touched)}




def captions_polish(pid):
    """用导演稿作为参考词典，让 AI 精修 captions.json 里的错别字、同音字、中英文大小写与标点，不改时间戳。"""
    p = load(pid)
    cf = W(pid) / "captions.json"
    data = jload(cf, None)
    if not data or not isinstance(data.get("captions"), list) or not data["captions"]:
        raise ValueError("还没有生成字幕，先点「↻ 对齐精确时间轴」或跑一次字幕步骤")
    caps = data["captions"]
    sc = _script(pid, p)
    ref_lines = [str(l.get("text") or "").strip() for l in (sc or {}).get("lines", []) if str(l.get("text") or "").strip()]
    ref_text = "\n".join(ref_lines)[:6000]
    import ai
    system = (
        "你是短视频字幕校对编辑。任务：根据可选的口播原稿参考，修正字幕中的同音错别字、专有名词、英文大小写和明显识别错误。"
        "严格要求：1) 返回 JSON 格式 {\"items\": [{\"i\": 序号, \"text\": \"修正后文字\"}]}；"
        "2) 只返回有修改的条目，没问题的不返回；3) 不要合并、拆分或增删句子，不要改动原本的口语表达，只修错字和术语；"
        "4) 保留原稿里的产品名、英文词和品牌名拼写。"
    )
    changed = 0
    chunk_size = 60
    for start in range(0, len(caps), chunk_size):
        batch = caps[start:start + chunk_size]
        lines = [f"{start + idx}: {c.get('text', '')}" for idx, c in enumerate(batch)]
        user_msg = (f"口播原稿参考：\n{ref_text}\n\n" if ref_text else "") + "待校对字幕：\n" + "\n".join(lines)
        res = ai.chat_json("captions_polish", system, user_msg, batch=start//chunk_size+1, temperature=0.1)
        items = (res or {}).get("items") if isinstance(res, dict) else []
        for it in (items or []):
            if not isinstance(it, dict): continue
            idx = it.get("i"); txt = str(it.get("text") or "").strip()
            if isinstance(idx, int) and start <= idx < start + len(batch) and txt and txt != caps[idx].get("text"):
                caps[idx]["text"] = txt
                changed += 1
    if changed:
        # Recheck boundaries after polishing, without starting another AI task.
        TE._atomic(cf,{k:v for k,v in data.items() if k!="flow"})
        style = _caption_style(p,sc,packaging_of(p,sc) or {})
        _caption_pass(pid,p,sc,style,refresh=True)
    return {"ok": True, "changed": changed, "total": len(caps)}


BILINGUAL_DEFAULT = {
    "enabled": False,
    "lang": "English",
    "order": "main_top",   # main_top（主上译下） | bi_top（译上主下）
    "gap": 72,
    "style": {},
}


def _bilingual_cfg(p):
    raw = p.get("bilingual") if isinstance(p.get("bilingual"), dict) else {}
    out = {
        "enabled": bool(raw.get("enabled", False)),
        "lang": str(raw.get("lang") or "English").strip() or "English",
        "order": raw.get("order") if raw.get("order") in ("main_top", "bi_top") else "main_top",
        "gap": 72.0,
        "style": dict(raw.get("style") or {}) if isinstance(raw.get("style"), dict) else {},
    }
    try:
        g = float(raw.get("gap", 72))
        out["gap"] = max(24.0, min(200.0, g))
    except (TypeError, ValueError):
        out["gap"] = 72.0
    return out


def _bilingual_store(pid):
    d = jload(W(pid) / "captions_bi.json", None)
    if not isinstance(d, dict) or not isinstance(d.get("langs"), dict):
        return {"langs": {}}
    return d


def _translations_for(main,previous):
    """Follow unchanged source text across insertions or splits, including manual edits."""
    old = [str(row.get("src") or "").strip() if isinstance(row,dict) else "" for row in previous]
    new = [str(row.get("text") or "").strip() for row in main]
    if old==new:
        return previous
    blocks = difflib.SequenceMatcher(None,old,new,autojunk=False).get_matching_blocks()
    match = {b+i:previous[a+i] for a,b,n in blocks for i in range(n) if old[a+i]}
    return [match.get(i,{}) for i in range(len(main))]


def bilingual_view(pid, p=None):
    p = p or load(pid)
    cfg = _bilingual_cfg(p)
    lang = cfg["lang"]
    main_caps = (jload(W(pid) / "captions.json", {}) or {}).get("captions") or []
    store = _bilingual_store(pid)
    langs_map = store.get("langs") or {}
    entry = langs_map.get(lang) if isinstance(langs_map.get(lang), dict) else {}
    stored_items = entry.get("items") if isinstance(entry.get("items"), list) else []
    localized = _translations_for(main_caps,stored_items)
    items_out = []
    stale_count = 0
    for idx, mc in enumerate(main_caps):
        mtxt = str(mc.get("text") or "").strip()
        st_it = localized[idx] if isinstance(localized[idx],dict) else None
        t_txt = str((st_it or {}).get("text") or "").strip()
        manual = bool((st_it or {}).get("manual", False))
        prev_src = str((st_it or {}).get("src") or "").strip()
        is_stale = (not t_txt) or prev_src != mtxt
        if is_stale and mtxt:
            stale_count += 1
        items_out.append({
            "i": idx,
            "start": mc.get("start", 0),
            "end": mc.get("end", 0),
            "text": t_txt,
            "src": mtxt,
            "manual": manual,
            "stale": bool(is_stale and mtxt),
        })
    return {
        **cfg,
        "items": items_out,
        "total_main": len(main_caps),
        "translated_count": sum(1 for x in items_out if x["text"]),
        "stale_count": stale_count if stored_items else (len(main_caps) if cfg["enabled"] else 0),
        "cached_langs": sorted(k for k, v in langs_map.items() if isinstance(v, dict) and v.get("items")),
        "updated_at": entry.get("updated_at") or "",
    }


def _bilingual_glossary(pid, p):
    terms = []
    try:
        v = jload(ROOT / "engine/presets/vocab.json", None)
        if isinstance(v, dict):
            for k, val in v.items():
                if isinstance(val, list): terms.extend(str(x).strip() for x in val if str(x).strip())
                elif isinstance(val, str) and val.strip(): terms.append(val.strip())
                elif k: terms.append(str(k).strip())
        elif isinstance(v, list):
            terms.extend(str(x).strip() for x in v if str(x).strip())
    except Exception:
        pass
    try:
        sc = _script(pid, p) or {}
        for ln in sc.get("lines") or []:
            for kw in ln.get("keywords") or []:
                if str(kw).strip(): terms.append(str(kw).strip())
    except Exception:
        pass
    seen = []
    for t in terms:
        if t and t not in seen:
            seen.append(t)
        if len(seen) >= 40:
            break
    return seen


def _translate_caption_pairs(pid, p, lang, pairs):
    if not pairs:
        return {}
    import ai
    glossary = _bilingual_glossary(pid, p)
    gloss_hint = ("\n专有名词/产品名参考（翻译时保持准确拼写或品牌原名）：" + "、".join(glossary)) if glossary else ""
    system = (
        f"你是资深短视频双语字幕译者。请把下面的主字幕逐条自然、地道、简练地翻译为【{lang}】。"
        "严格要求："
        "1) 只返回合法 JSON：{\"items\": [{\"i\": 序号, \"text\": \"译文\"}]}；"
        "2) 每一条序号都必须一一对应返回，不能合并、拆分、漏翻或加解释；"
        "3) 符合短视频字幕阅读习惯，口语自然、表达紧凑，避免生硬机翻；"
        "4) 保留产品名、品牌名、英文术语和数字准确。"
        + gloss_hint
    )
    out = {}
    chunk_size = 50
    for start in range(0, len(pairs), chunk_size):
        batch = pairs[start:start + chunk_size]
        lines = [f"{idx}: {txt}" for idx, txt in batch]
        user_msg = f"目标语言：{lang}\n待翻译字幕：\n" + "\n".join(lines)
        res = ai.chat_json("caption_translate", system, user_msg, batch=start//chunk_size+1, temperature=0.2)
        items = (res or {}).get("items") if isinstance(res, dict) else []
        for it in (items or []):
            if not isinstance(it, dict): continue
            idx = it.get("i")
            txt = str(it.get("text") or "").strip()
            if isinstance(idx, int) and txt:
                out[idx] = txt
    return out


def captions_bilingual_act(pid, body):
    """双语字幕操作：config（开关/语言/样式）| translate（全量翻译）| sync（增量同步）| retranslate_one | edit_one。"""
    body = body or {}
    act = str(body.get("act") or "config").strip()
    p = load(pid)
    cfg = _bilingual_cfg(p)

    if "enabled" in body and body.get("enabled") is not None:
        cfg["enabled"] = bool(body["enabled"])
    if body.get("lang"):
        cfg["lang"] = str(body["lang"]).strip() or cfg["lang"]
    if body.get("order") in ("main_top", "bi_top"):
        cfg["order"] = body["order"]
    if body.get("gap") is not None:
        try:
            cfg["gap"] = max(24.0, min(200.0, float(body["gap"])))
        except (TypeError, ValueError):
            pass
    if body.get("reset_style"):
        cfg["style"] = {}
    elif isinstance(body.get("style"), dict):
        st = dict(cfg.get("style") or {})
        for k, v in body["style"].items():
            if v in (None, ""):
                st.pop(k, None)
            else:
                st[k] = v
        cfg["style"] = st

    if act in ("translate", "sync") and "enabled" not in body:
        cfg["enabled"] = True

    p["bilingual"] = cfg
    save(pid, p)

    if act == "config":
        return {"ok": True, **bilingual_view(pid, p)}

    main_caps = (jload(W(pid) / "captions.json", {}) or {}).get("captions") or []
    if not main_caps:
        raise ValueError("还没有生成主字幕，先对齐时间轴或生成字幕后再翻译")

    lang = cfg["lang"]
    store = _bilingual_store(pid)
    entry = store["langs"].setdefault(lang, {"items": [], "updated_at": ""})
    prev = entry.get("items") if isinstance(entry.get("items"), list) else []

    localized = _translations_for(main_caps,prev)
    if prev and prev!=localized:
        backup = W(pid)/("captions_bi.before-reflow-"+TE._digest(store)[:12]+".json")
        if not backup.exists():
            TE._atomic(backup,store)
    aligned = []
    for idx, mc in enumerate(main_caps):
        old = localized[idx] if isinstance(localized[idx],dict) else {}
        aligned.append({
            "start": mc.get("start", 0),
            "end": mc.get("end", 0),
            "text": str(old.get("text") or "").strip(),
            "src": str(old.get("src") or "").strip(),
            "manual": bool(old.get("manual", False)),
        })

    if act == "edit_one":
        idx = body.get("index")
        if not isinstance(idx, int) or not (0 <= idx < len(aligned)):
            raise ValueError("字幕序号无效")
        aligned[idx]["text"] = str(body.get("text") or "").strip()
        aligned[idx]["src"] = str(main_caps[idx].get("text") or "").strip()
        aligned[idx]["manual"] = True
        entry["items"] = aligned
        entry["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        jsave(W(pid) / "captions_bi.json", store)
        return {"ok": True, **bilingual_view(pid, p)}

    if act == "retranslate_one":
        idx = body.get("index")
        if not isinstance(idx, int) or not (0 <= idx < len(aligned)):
            raise ValueError("字幕序号无效")
        mtxt = str(main_caps[idx].get("text") or "").strip()
        if not mtxt:
            raise ValueError("该条主字幕为空")
        tr_map = _translate_caption_pairs(pid, p, lang, [(idx, mtxt)])
        if idx in tr_map:
            aligned[idx]["text"] = tr_map[idx]
            aligned[idx]["src"] = mtxt
            aligned[idx]["manual"] = False
        entry["items"] = aligned
        entry["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        jsave(W(pid) / "captions_bi.json", store)
        return {"ok": True, **bilingual_view(pid, p)}

    if act in ("translate", "sync"):
        pairs = []
        for idx, mc in enumerate(main_caps):
            mtxt = str(mc.get("text") or "").strip()
            if not mtxt: continue
            if act == "translate":
                pairs.append((idx, mtxt))
            else:
                cur = aligned[idx]
                if (not cur["text"]) or cur["src"] != mtxt:
                    pairs.append((idx, mtxt))
        if pairs:
            tr_map = _translate_caption_pairs(pid, p, lang, pairs)
            for idx, mtxt in pairs:
                if idx in tr_map:
                    aligned[idx]["text"] = tr_map[idx]
                    aligned[idx]["src"] = mtxt
                    aligned[idx]["manual"] = False
        entry["items"] = aligned
        entry["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        jsave(W(pid) / "captions_bi.json", store)
        return {"ok": True, "translated_now": len(pairs), **bilingual_view(pid, p)}

    raise ValueError(f"不支持的双语字幕操作：{act}")


def _apply_bilingual_to_tl(tl, pid, p, sc=None):
    """开启双语字幕且有译文时，输出 work/captions_bi_active.json 并填充 tl['captions_bi']。"""
    bi = bilingual_view(pid, p)
    if not bi.get("enabled"):
        tl.pop("captions_bi", None)
        return
    items = [{"start": x["start"], "end": x["end"], "text": x["text"]} for x in (bi.get("items") or []) if x.get("text") and not x.get("stale")]
    if not items:
        tl.pop("captions_bi", None)
        return
    active_f = W(pid) / "captions_bi_active.json"
    jsave(active_f, {"lang": bi["lang"], "captions": items})

    main_cap = tl.get("captions") or {}
    st = bi.get("style") or {}
    cap_bi = {}
    if st.get("pkg"):
        try:
            import pack_presets as PK_
            P_bi = PK_.load(st["pkg"])
            if P_bi:
                cap_bi = dict(PK_.captions_of(P_bi, st.get("variant")))
        except Exception:
            pass
    if not cap_bi:
        for k in ("font", "color", "stroke", "bg", "scale"):
            if k in main_cap: cap_bi[k] = copy.deepcopy(main_cap[k])

    if "bubble" in st: cap_bi["bubble"] = st["bubble"] or None
    if st.get("font"):
        cap_bi["font"] = str(st["font"]).strip()
        cap_bi["font_custom"] = True
    if st.get("color"):
        cap_bi["color"] = str(st["color"]).strip()
    if st.get("size") not in (None, ""):
        try:
            sz = float(st["size"])
            if sz > 0:
                cap_bi["size"] = sz
                cap_bi["size_custom"] = True
        except (TypeError, ValueError):
            pass
    if not cap_bi.get("size_custom"):
        main_sz = float(main_cap.get("size") or 9.0)
        cap_bi["size"] = round(max(4.0, main_sz * 0.72), 1)
        cap_bi["size_custom"] = True
    cap_bi = caption_effects.resolve(cap_bi,st)

    gap = float(bi.get("gap") if bi.get("gap") is not None else 72.0)
    order = bi.get("order") or "main_top"
    if main_cap.get("y_ui") is not None:
        base_yui = float(main_cap["y_ui"])
        cap_bi["y_ui"] = round(base_yui - gap if order == "main_top" else base_yui + gap, 1)
    else:
        base_y = float(main_cap.get("y") or (920 if p.get("aspect") == "16x9" else 1330))
        cap_bi["y"] = round(base_y + gap if order == "main_top" else base_y - gap, 1)
    cap_bi["order"] = order
    cap_bi["gap"] = gap
    cap_bi["lang"] = bi["lang"]
    cap_bi["src"] = OP.rel(active_f)
    tl["captions_bi"] = cap_bi


def timeline_batch(pid, body):
    """时间线多选批量操作：对选中的多个轨道块统一应用动效、运镜、人物特效、音效、开关素材或删除特效。"""
    body = body or {}
    blocks = body.get("blocks") or []
    action = (body.get("action") or "").strip()
    value = body.get("value")
    prompt = (body.get("prompt") or "").strip()
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("请先在时间线上多选至少一个模块")
    if not action:
        raise ValueError("缺少批量操作类型 action")

    p = load(pid)
    sc = _script(pid, p) or {}
    by_id = {ln.get("id"): ln for ln in (sc.get("lines") or [])}

    # 提取去重后的句号列表（保留时间线顺序）
    line_ids = []
    seen_ids = set()
    for blk in blocks:
        if not isinstance(blk, dict):
            continue
        lid = str(blk.get("id") or "").strip()
        if lid and lid in by_id and lid not in seen_ids:
            seen_ids.add(lid)
            line_ids.append(lid)

    ok_n = 0
    errors = []

    if action == "delete_blocks":
        for blk in blocks:
            if not isinstance(blk, dict):
                continue
            k = (blk.get("kind") or "").strip()
            lid = str(blk.get("id") or "").strip()
            try:
                if k == "pfx" and lid:
                    line_fx_act(pid, {"id": lid, "kind": "aroll_fx", "act": "delete"})
                    ok_n += 1
                elif k == "camfx" and lid:
                    line_fx_act(pid, {"id": lid, "kind": "camera", "act": "delete"})
                    ok_n += 1
                elif k == "sfx" and lid:
                    line_fx_act(pid, {"id": lid, "kind": "sfx", "act": "delete", "name": blk.get("name") or ""})
                    ok_n += 1
                elif k == "kw" and lid:
                    line_fx_act(pid, {"id": lid, "kind": "kw_fx", "act": "delete", "word": blk.get("word") or ""})
                    ok_n += 1
                elif k == "fx" and lid:
                    broll_act(pid, {"id": lid, "act": "off"})
                    ok_n += 1
            except Exception as ex:
                errors.append(f"{lid or k}：{ex}")
        if not ok_n and errors:
            raise ValueError("；".join(errors[:3]))
        return {"ok": True, "count": ok_n, "errors": errors, "msg": f"已批量处理 {ok_n} 个模块"}

    if not line_ids:
        raise ValueError("选中的模块中没有可批量修改的导演稿句子")

    if action in ("broll_batch_search", "broll_batch_apply", "broll_auto_batch"):
        import media as MD
        from concurrent.futures import ThreadPoolExecutor
        S = jload(W(pid) / "broll.json", {}) or {}
        if not line_ids:
            raise ValueError("请先选中包含口播句或素材块的模块")

        if action in ("broll_batch_search", "broll_auto_batch"):
            override_q = bool(body.get("override_query"))
            limit = max(2, min(12, int(body.get("limit") or 6)))
            aspect = p.get("aspect", "9x16")

            def _search_one(lid):
                ln = by_id[lid]
                e = S.get(lid) or {}
                vis = ln.get("visual") or {}
                base_q = (e.get("query") or vis.get("query") or e.get("zh") or ln.get("text") or "").strip()
                if prompt and override_q:
                    raw_q = prompt
                elif prompt:
                    raw_q = f"{base_q} {prompt}".strip()
                else:
                    raw_q = base_q
                q = MD.to_query(raw_q)
                if not q:
                    return lid, "", [], "缺少搜索词"
                try:
                    cands = MD.search(q, aspect, float(e.get("need") or 0))[:limit]
                    return lid, q, cands, ("" if cands else f"「{q}」未搜到匹配素材")
                except Exception as ex:
                    return lid, q, [], str(ex)

            items = []
            with ThreadPoolExecutor(max_workers=4) as pool:
                results = list(pool.map(_search_one, line_ids))

            used_cands = set()
            sc_dirty = False
            for lid, q, cands, err in results:
                ln = by_id[lid]
                e = S.setdefault(lid, {})
                if q:
                    e["query"] = q
                if cands:
                    e["cands"] = cands
                    ok_n += 1
                elif err:
                    errors.append(f"{lid}：{err}")

                if action == "broll_auto_batch" and cands:
                    chosen = next((c for c in cands if c.get("id") not in used_cands), cands[0])
                    used_cands.add(chosen.get("id"))
                    old_vis = ln.get("visual") or {"type": "aroll"}
                    if old_vis.get("type") != "broll":
                        keep = {k: v for k, v in old_vis.items() if k == "title"}
                        ln["visual"] = {"type": "broll", "query": q, "alt": [], "zh": prompt or "", **keep}
                        e["prev"] = old_vis
                        sc_dirty = True
                    e.update(pick=chosen, why="批量自动配素材", local="", off=False, err="")
                    e.pop("offset", None); e.pop("motion", None); e.pop("m_built", None); e["stale"] = True

                items.append({
                    "id": lid,
                    "text": (ln.get("text") or "")[:64],
                    "query": q,
                    "cands": cands,
                    "current_id": (e.get("pick") or {}).get("id") or "",
                    "error": err,
                })

            if sc_dirty and p.get("script"):
                jsave(pdir(pid) / p["script"], sc)
            jsave(W(pid) / "broll.json", S)
            if action == "broll_auto_batch":
                if not ok_n and errors:
                    raise ValueError("批量自动配素材失败：" + "；".join(errors[:3]))
                return {"ok": True, "count": ok_n, "errors": errors, "msg": f"已自动为 {ok_n}/{len(line_ids)} 句匹配素材（重新生成预览后生效）"}
            return {"ok": True, "action": "broll_batch_search", "items": items, "count": ok_n, "total": len(line_ids), "errors": errors, "msg": f"已为 {ok_n}/{len(line_ids)} 句搜到候选素材"}

        # broll_batch_apply
        picks = body.get("picks") or []
        if not isinstance(picks, list) or not picks:
            raise ValueError("请先至少选择一条候选素材")
        sc_dirty = False
        for pk in picks:
            if not isinstance(pk, dict):
                continue
            lid = str(pk.get("id") or "").strip()
            cid = str(pk.get("cand") or "").strip()
            if not lid or lid not in by_id or not cid:
                continue
            ln = by_id[lid]
            e = S.setdefault(lid, {})
            c = next((x for x in (e.get("cands") or []) if x.get("id") == cid), None)
            if not c:
                errors.append(f"{lid}：候选已失效")
                continue
            old_vis = ln.get("visual") or {"type": "aroll"}
            if old_vis.get("type") != "broll":
                keep = {k: v for k, v in old_vis.items() if k == "title"}
                ln["visual"] = {"type": "broll", "query": e.get("query") or "", "alt": [], "zh": "", **keep}
                e["prev"] = old_vis
                sc_dirty = True
            e.update(pick=c, why="批量选片", local="", off=False, err="")
            e.pop("offset", None); e.pop("motion", None); e.pop("m_built", None); e["stale"] = True
            ok_n += 1
        if sc_dirty and p.get("script"):
            jsave(pdir(pid) / p["script"], sc)
        jsave(W(pid) / "broll.json", S)
        if not ok_n and errors:
            raise ValueError("批量应用素材失败：" + "；".join(errors[:3]))
        return {"ok": True, "action": "broll_batch_apply", "count": ok_n, "errors": errors, "msg": f"已为 {ok_n} 句应用素材（重新生成预览后生效）"}

    for lid in line_ids:
        ln = by_id[lid]
        try:
            if action == "broll_motion":
                if ((ln.get("visual") or {}).get("type") or "aroll") != "broll":
                    broll_act(pid, {"id": lid, "act": "add", "query": ""})
                broll_act(pid, {"id": lid, "act": "motion"})
            elif action == "broll_custom_html":
                if ((ln.get("visual") or {}).get("type") or "aroll") != "broll":
                    broll_act(pid, {"id": lid, "act": "add", "query": ""})
                motion_craft(pid, {"id": lid, "mode": "custom_html", "prompt": prompt})
                motion_craft(pid, {"id": lid, "apply": True})
            elif action in ("broll_off", "broll_on", "broll_remove"):
                broll_act(pid, {"id": lid, "act": action.replace("broll_", "")})
            elif action == "set_camera":
                cam = str(value or "punch_in").strip()
                line_fx_act(pid, {"id": lid, "kind": "camera", "act": "set", "name": cam})
            elif action == "clear_camera":
                line_fx_act(pid, {"id": lid, "kind": "camera", "act": "delete"})
            elif action == "set_aroll_fx":
                fx_nm = str(value or "").strip()
                if not fx_nm:
                    raise ValueError("请指定人物特效名称")
                line_fx_act(pid, {"id": lid, "kind": "aroll_fx", "act": "set", "name": fx_nm})
            elif action == "clear_aroll_fx":
                line_fx_act(pid, {"id": lid, "kind": "aroll_fx", "act": "delete"})
            elif action == "add_sfx":
                sfx_nm = str(value or "").strip()
                if not sfx_nm:
                    raise ValueError("请指定音效名称")
                line_fx_act(pid, {"id": lid, "kind": "sfx", "act": "add", "name": sfx_nm})
            elif action == "clear_sfx":
                for nm in list(ln.get("sfx") or []):
                    line_fx_act(pid, {"id": lid, "kind": "sfx", "act": "delete", "name": nm})
            else:
                raise ValueError(f"不支持的批量操作：{action}")
            ok_n += 1
        except Exception as ex:
            errors.append(f"{lid}：{ex}")

    if not ok_n and errors:
        raise ValueError("批量操作失败：" + "；".join(errors[:3]))
    return {"ok": True, "count": ok_n, "errors": errors, "msg": f"已批量完成 {ok_n}/{len(line_ids)} 句" + (f"（{len(errors)} 句跳过）" if errors else "")}
