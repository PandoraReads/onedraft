"""剪映素材按「名字或 ID」写进草稿：转场、视频入场/出场/组合动画、文字入场/出场/循环动画、贴纸、花字、气泡。

先找 pyJianYingDraft 内置枚举（按名字）；找不到就查目录 jianying_assets.json（motion/catalog/；应用版在配置目录 catalog/ 下，是这台机器的剪映扫出来的）
（工作台读剪映资源库时生成，带 md5、默认时长、方向），现场造元数据写进去。
字幕模板 / 文字模板依赖一整套子资源，暂不支持写入（用 花字 + 气泡 + 文字动画 组合出同样的效果）。
"""
import json, os, sys, uuid
from pathlib import Path
import pyJianYingDraft as d
from pyJianYingDraft.metadata.effect_meta import TransitionMeta, AnimationMeta
from pyJianYingDraft.animation import Animation, VideoAnimation, Text_animation, SegmentAnimations
from pyJianYingDraft.video_segment import Transition

ROOT = Path(__file__).resolve().parents[1]
_WB = ROOT / "workbench"
if _WB.is_dir() and str(_WB) not in sys.path: sys.path.insert(0, str(_WB))   # 剪映各目录的位置在 workbench/od_paths.py
import od_paths as OP

_CAT = None
EFFECT_CACHE = os.environ.get("OC_EFFECT_CACHE") or OP.jianying_cache_dir("effect")   # 剪映特效缓存（本机真实路径，写进草稿的 path）


def cat_file(name):
    """目录文件在哪：应用版在这台机器上刷新出来的那份放在配置目录（workbench/od_paths.py 的 catalog_path），没有就用程序目录里的。"""
    try:
        import od_paths as OP
        return OP.catalog_path(name)
    except Exception:
        return ROOT / "motion" / "catalog" / name


def catalog():
    global _CAT
    if _CAT is None:
        f = cat_file("jianying_assets.json")
        _CAT = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        fm = ROOT / "motion/catalog/jianying_assets_manual.json"   # 手动补充（刷新剪映素材不会覆盖）
        if fm.exists():
            for k, arr in json.loads(fm.read_text(encoding="utf-8")).items():
                if isinstance(arr, list):
                    have = {x["id"] for x in _CAT.get(k, [])}
                    _CAT.setdefault(k, []).extend(x for x in arr if x["id"] not in have)
    return _CAT


def person_rows(db):
    """Read effect metadata even when the corresponding panel thumbnail has expired."""
    columns = {r[1] for r in db.execute("pragma table_info(effect)")}
    if not {"effect_id","effect_type","md5","title","is_vip"} <= columns:
        return {}
    query = ("select effect_id,title,md5,is_vip,third_resource_id from effect where effect_type=?"
             if "third_resource_id" in columns else
             "select effect_id,title,md5,is_vip,null from effect where effect_type=?")
    return {str(eid):{"type":8,"title":title,"md5":digest,
                      "vip":str(vip).lower() not in ("0","false"),
                      **({"res":str(res)} if res and str(res)!="0" else {})}
            for eid,title,digest,vip,res in db.execute(query,(8,)) if eid and title and digest}


def downloaded(row):
    import re
    eid, digest = str(row.get("id","")), str(row.get("md5",""))
    if not eid.isdigit() or not re.fullmatch(r"[0-9a-fA-F]{32}",digest):
        return False
    return any((Path(base)/eid/digest/"config.json").is_file()
               for base in (EFFECT_CACHE,Path.home()/"mnt/effect"))


def merge_people(previous,fresh):
    """Retain downloaded entries when a cached panel response contains only a partial list."""
    saved = {str(x["id"]):x for x in previous if downloaded(x)}
    current = {str(x["id"]):x for x in fresh}
    def resolve_item(key):
        old, new = saved.get(key), current.get(key)
        if old and (not new or not downloaded(new)):
            return old
        return new
    return [resolve_item(k) for k in dict.fromkeys([*current,*saved])]


def invalidate_catalog():
    global _CAT
    _CAT = None


def find(kind, key, direction=None):
    """kind：转场 / 视频动画 / 文字动画 / 贴纸 / 花字 / 气泡 ……；key：ID 或名字。direction：in / out / group / loop。"""
    key = str(key).strip()
    arr = catalog().get(kind, [])
    hit = [x for x in arr if x["id"] == key] or [x for x in arr if x["title"] == key]
    if kind=="人物特效" and len(hit)>1:
        hit = sorted(hit,key=lambda x:(not downloaded(x),bool(x.get("vip"))))
    if direction: hit = [x for x in hit if x.get("dir") in (None, direction)] or hit
    return hit[0] if hit else None


class _M:   # 冒充枚举成员：pyJianYingDraft 只读 .value
    def __init__(self, v): self.value = v


def _enum(E, name):
    try: return getattr(E, name)
    except AttributeError: return None


def transition(seg, key, duration=None):
    """转场加在「前一个」片段上。duration 秒。"""
    dur = None if duration is None else int(duration * 1e6)
    e = _enum(d.TransitionType, key)
    if e: return seg.add_transition(e, duration=dur)
    it = find("转场", key)
    if not it: raise KeyError(f"找不到转场「{key}」：先在剪映转场面板里点一下，再到工作台刷新剪映素材")
    meta = TransitionMeta(it["title"], it.get("vip", False), it["id"], it["id"], it.get("md5", ""), it.get("dur", 0.5), it.get("overlap", True))
    seg.transition = Transition(_M(meta), dur)
    sub = f"{it['id']}/{it.get('md5', '')}"   # 用户上传类转场（如漫画翻页）可能要本机缓存路径
    if it.get("md5") and any(os.path.isdir(os.path.join(b, sub)) for b in (EFFECT_CACHE, os.path.expanduser("~/mnt/effect"))):
        _ex = seg.transition.export_json; pth = f"{EFFECT_CACHE}/{sub}"
        seg.transition.export_json = lambda: dict(_ex(), path=pth)
    seg.extra_material_refs.append(seg.transition.global_id)
    return seg


def _push(seg, anim):
    if seg.animations_instance is None:
        seg.animations_instance = SegmentAnimations()
        seg.extra_material_refs.append(seg.animations_instance.animation_id)
    seg.animations_instance.add_animation(anim)


def video_anim(seg, key, direction="in", duration=None):
    """视频片段入场（in）/ 出场（out）/ 组合（group）动画。duration 秒，组合动画默认铺满整段。"""
    E = {"in": d.IntroType, "out": d.OutroType, "group": d.GroupAnimationType}[direction]
    e = _enum(E, key)
    if e: return seg.add_animation(e, None if duration is None else int(duration * 1e6))
    it = find("视频动画", key, direction)
    if not it: raise KeyError(f"找不到视频动画「{key}」")
    total = seg.target_timerange.duration
    dur = total if direction == "group" else min(total, int((duration or it.get("dur", 0.5)) * 1e6))
    start = total - dur if direction == "out" else 0
    a = object.__new__(VideoAnimation)
    Animation.__init__(a, AnimationMeta(it["title"], it.get("vip", False), dur / 1e6, it["id"], it["id"], it.get("md5", "")), start, dur)
    a.animation_type = direction; a.is_video_animation = True
    _push(seg, a); return seg


def text_anim(seg, key, direction="in", duration=None):
    """文字入场（in）/ 出场（out）/ 循环（loop）动画。循环动画要最后加。"""
    E = {"in": d.TextIntro, "out": d.TextOutro, "loop": d.TextLoopAnim}[direction]
    e = _enum(E, key)
    if e and direction != "loop":
        return seg.add_animation(e, None if duration is None else int(duration * 1e6))
    it = None if e else find("文字动画", key, direction)
    if not it and not e: raise KeyError(f"找不到文字动画「{key}」")
    total = seg.target_timerange.duration
    ins = seg.animations_instance
    if direction == "loop":
        i = ins and ins.get_animation_trange("in"); o = ins and ins.get_animation_trange("out")
        start = i.start + i.duration if i else 0
        dur = total - start - (o.duration if o else 0)
        if dur <= 0:
            return seg
        if e:
            _push(seg, Text_animation(e, start, dur))
            return seg
    else:
        dur = min(total, int((duration or it.get("dur", 0.5)) * 1e6)); start = total - dur if direction == "out" else 0
    a = object.__new__(Text_animation)
    Animation.__init__(a, AnimationMeta(it["title"], it.get("vip", False), dur / 1e6, it["id"], it["id"], it.get("md5", "")), start, dur)
    a.animation_type = direction; a.is_video_animation = False
    _push(seg, a); return seg


def text_sequence(seg, style, intro=.3, outro=.3):
    """Fit the chosen animations inside the clip, leaving the middle for looping."""
    seconds = seg.target_timerange.duration / 1e6
    fade_in = "卡拉OK" if style.get("karaoke") else style.get("anim_in")
    fade_out, loop = style.get("anim_out"), style.get("anim_loop")
    if style.get("karaoke"):
        intro = seconds * float(style.get("karaoke_ratio", .95))
    requested = (intro if fade_in else 0) + (outro if fade_out else 0)
    available = seconds * (2/3 if loop else 1)
    scale = min(1, available/requested) if requested else 1
    for key, direction, time in ((fade_in,"in",intro*scale),(fade_out,"out",outro*scale),(loop,"loop",None)):
        if not key or (time is not None and time<.000001):
            continue
        try:
            text_anim(seg,key,direction,time)
        except (KeyError, ValueError, TypeError):
            continue
    return seg


def sticker(key, start, dur, clip=None):
    """贴纸片段（秒）。key：ID 或名字。"""
    it = find("贴纸", key)
    rid = it["id"] if it else str(key)
    return d.StickerSegment(rid, d.Timerange(int(start * 1e6), int(dur * 1e6)), clip_settings=clip)


def huazi_id(key):
    it = find("花字", key); return it["id"] if it else str(key)


def bubble_id(key):
    it = find("气泡", key); return it["id"] if it else str(key)




def effect_segment(key, timerange, params=None, variant="A", with_path=True):
    """特效轨上的人物 / 画面特效片段（作用全局）。key：名字或 ID。
    12-04 实测：pyJianYingDraft 内置名单里的人物特效 ID 已过期（撕纸拼贴等写进去不生效或整屏渲染），
    所以**先查本机目录**「人物特效」/「画面特效」（剪映资源库里读到的新 ID），找不到才用内置名单。
    写法 A（实测可用）：resource_id = third_resource_id（没有就用 ID），effect_id = ID。
    with_path：本机特效缓存里有这个特效时，把缓存路径写进草稿（用户上传类特效如「人物出场」可能需要）。"""
    from pyJianYingDraft.metadata.effect_meta import EffectMeta, EffectParam
    it, face = find("人物特效", key), True
    if not it: it, face = find("画面特效", key), False
    if not it:
        for E in (d.VideoCharacterEffectType, d.VideoSceneEffectType):
            e = _enum(E, str(key))
            if e: return d.EffectSegment(e, timerange, params)
        raise KeyError(f"找不到特效「{key}」：先在剪映人物特效面板里点一下，再到工作台刷新剪映素材")
    base = d.VideoCharacterEffectType.手绘描边 if face else list(d.VideoSceneEffectType)[0]
    seg = d.EffectSegment(base, timerange)
    res = (it.get("res") or it["id"]) if variant == "A" else it["id"]
    meta = EffectMeta(it["title"], it.get("vip", False), res, it["id"], it.get("md5", ""),
                      [EffectParam(k, dv, mn, mx) for k, dv, mn, mx in it.get("params", [])])
    ei = seg.effect_inst
    ei.name, ei.effect_id, ei.resource_id = it["title"], it["id"], res
    ei.adjust_params = meta.parse_params(params)
    sub = f"{it['id']}/{it.get('md5', '')}"
    cached = it.get("md5") and any(os.path.isdir(os.path.join(b, sub)) for b in (EFFECT_CACHE, os.path.expanduser("~/mnt/effect")))
    seg.not_cached = not cached   # 12-04 实测：没在剪映里下载过的人物特效写进草稿只出一半效果
    if with_path and cached:
        pth = f"{EFFECT_CACHE}/{sub}"
        _ex = ei.export_json
        ei.export_json = lambda: dict(_ex(), path=pth)
    return seg


def put_effect(script, seg, track_name):
    """把 effect_segment() 造的特效片段放进特效轨，并登记到素材表（只 add_segment 不会登记，剪映里就看不到特效）。"""
    script.add_segment(seg, track_name)
    if seg.effect_inst not in script.materials.video_effects:
        script.materials.video_effects.append(seg.effect_inst)
    return script
