"""Safety checks shared by local rendering, source imports and draft delivery."""
from contextlib import contextmanager
import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from track_engine import _atomic, _digest


@contextmanager
def output(path, exclusive=False):
    with NamedTemporaryFile(dir=path.parent, prefix=".od-", suffix=path.suffix, delete=False) as f:
        temp = Path(f.name)
    try:
        yield temp
        if not temp.stat().st_size:
            raise ValueError("写入结果为空，已保留原文件")
        if exclusive:
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def receive(path, stream, size, exclusive=False):
    if size <= 0:
        raise ValueError("不能导入空文件")
    with output(path,exclusive) as temp, temp.open("wb") as writer:
        left = size
        while left:
            data = stream.read(min(1 << 20,left))
            if not data:
                raise ValueError("导入中断，原素材未改动，请重试")
            writer.write(data)
            left -= len(data)


def copy_indexes(P, src, dest):
    """Only reuse source indexes and their frames. Render outputs belong to the original."""
    from cut_index import cache, signature
    old = P.W(src)/"footage"
    if not old.is_dir():
        return
    import shutil
    new = cache(P,dest)
    for name in P.raw_files(dest):
        key = signature(P.pdir(dest)/"raw"/name)
        for path in [old/(key+".json"), *old.glob(key+"_*.jpg")]:
            if path.is_file() and not path.is_symlink():
                shutil.copy2(path,new/path.name)


def picture(tl, align):
    from paths import resolve
    def visible(item):
        track = item.get("track","")
        if item.get("blend") not in (None,"normal","") or item.get("window") or not item.get("src"):
            return False
        if track not in ("录屏","素材","口播画面","版式","B-roll") and not track.startswith("动效 "):
            return False
        path = Path(resolve(item["src"]))
        return path.is_file() and path.stat().st_size > 0

    def missing(a,b):
        ids = [key for key,row in align.items() if row["start"]<b and row.get("span_end",row.get("end",0))>a]
        raise ValueError(f"配音缺少全屏画面 {a:.2f}–{b:.2f} 秒 {'、'.join(ids)}，请开启或补齐素材、录屏或全屏动效")

    end = 0
    for item in sorted(filter(visible,tl.get("overlays",[])),key=lambda o:o["start"]):
        if item["start"] > end + .034:
            missing(end,min(item["start"],tl["duration"]))
        end = max(end,item["end"])
    if not end or end < tl["duration"] - .034:
        missing(end,tl["duration"])


def stamp(path):
    if not path.is_file():
        return None
    stat = path.stat()
    return [stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns]


def raw_versions(P,pid):
    files = [f for f in (P.pdir(pid)/"raw").glob("*") if not f.name.startswith(".") and f.is_file()]
    generated = {f.name for f in files if re.fullmatch(r"ai_(?:image|video|motion(?:_[\w-]{1,80}_\d+x\d+)?)_[a-f0-9]{32}\.(?:png|jpg|webp|mp4)", f.name)}
    # A generated candidate does not affect delivery until a project input references it.
    if generated:
        p = P.load(pid)
        refs = json.dumps([p, P._script(pid,p), P.jload(P.W(pid)/"broll.json", {})],ensure_ascii=False)
        generated = {name for name in generated if name not in refs}
    return {f.name:stamp(f) for f in files if f.name not in generated}


def revision(P,pid,p):
    settings = {k:v for k,v in p.items() if k not in ("archived","archived_at","updated_at","title","test","demo")}
    work = ("roughcut.json","align.json","captions.json","captions_bi.json","transcript_cut.json","broll.json")
    # Never deliver a cached timeline made with the previous narration clock.
    return _digest(["narration-v2", settings, P._script(pid,p), raw_versions(P,pid),
                    [stamp(P.W(pid)/name) for name in work],stamp(P.pdir(pid)/"captions_fix.json")])


def check_inputs(P,pid,tl):
    if not tl or tl.get("input_revision") != revision(P,pid,P.load(pid)):
        raise ValueError("素材、文稿或项目设置已变，请重新生成时间线和预览")


def preview_state(P,pid,tl):
    from paths import resolve
    check_inputs(P,pid,tl)
    preview = stamp(P.W(pid)/"preview.mp4")
    if not preview or not preview[0]:
        raise ValueError("请先生成预览")
    def refs(obj):
        if isinstance(obj,dict):
            for k,v in obj.items():
                if k in ("src","loop","pip_src","roughcut","transcript") and isinstance(v,str) and v:
                    yield v
                else:
                    yield from refs(v)
        if isinstance(obj,list):
            for v in obj:
                yield from refs(v)
    media = {name:stamp(Path(resolve(name))) for name in set(refs(tl))}
    if any(not stat for stat in media.values()):
        raise ValueError("时间线引用的文件已丢失，请重新生成预览")
    return {"timeline":_digest(tl),"preview":preview,"media":media}


def record_preview(P,pid,tl):
    _atomic(P.W(pid)/"preview_ready.json",preview_state(P,pid,tl))


def check_preview(P,pid,tl):
    if P.jload(P.W(pid)/"preview_ready.json",{}) != preview_state(P,pid,tl):
        raise ValueError("当前时间线与已看预览不一致，请先重新生成预览")


def receipt(result,tl,directory=None):
    import paths
    name = next((line.split("：",1)[1].strip() for line in result.splitlines() if line.startswith("草稿：")),"")
    if not name or name in (".","..") or Path(name).name!=name or chr(92) in name:
        raise ValueError("未能确认剪映草稿名，请检查草稿目录")
    if "字幕跳过" in result:
        raise ValueError("剪映草稿有字幕未写入，请核对字幕后重新推送")
    folder = Path(directory or paths.DRAFTS)
    try:
        data = json.loads((folder/name/"draft_content.json").read_text(encoding="utf-8"))
    except (OSError,ValueError) as exc:
        raise ValueError("未找到可读取的剪映草稿，请检查草稿目录") from exc
    if not isinstance(data,dict) or not isinstance(data.get("duration"),(int,float)) or abs(data["duration"]/1e6-tl["duration"])>.18:
        raise ValueError("剪映草稿时长与预览不符")
    tracks = [t for t in data.get("tracks",[]) if t.get("segments")]
    if not any(t.get("type")=="video" for t in tracks):
        raise ValueError("剪映草稿缺少视频轨道")
    from collections import Counter
    required = Counter(t["track"] for t in tl.get("overlays",[]) if t.get("track"))
    ar = tl.get("aroll") or {}
    import narration_guard
    import window_timing
    window_timing.check(tl,data)
    narration_guard.check_draft(ar, tracks)
    if isinstance(ar,dict) and ar.get("pip_spans"):
        required["口播小窗"] = 1
    for label,minimum in required.items():
        count = sum(len(t["segments"]) for t in tracks if t["type"]=="video" and t.get("name")==label)
        if count<minimum:
            raise ValueError("剪映草稿缺少画面片段："+label)
    for key,label in (("captions","字幕"),("captions_bi","译文字幕")):
        src = (tl.get(key) or {}).get("src")
        if src:
            caps = json.loads(Path(paths.resolve(src)).read_text(encoding="utf-8")).get("captions",[])
            count = sum(len(t["segments"]) for t in tracks if t.get("name")==label)
            if count < sum(bool((c.get("text") or "").strip()) and c.get("start",0)<tl["duration"] for c in caps):
                raise ValueError("剪映草稿缺少"+label+"片段")
    media = {row["id"]:row.get("path","") for key in ("videos","audios")
             for row in data.get("materials",{}).get(key,[])}
    for t in tracks:
        if t.get("type") not in ("video","audio"):
            continue
        for seg in t["segments"]:
            path = media.get(seg.get("material_id")) or ""
            for vm,mac in paths.MAP:
                path = path.replace(mac,vm)
            if not path or not Path(path).is_file():
                raise ValueError("剪映草稿缺少引用的媒体文件："+Path(path).name)
    return name


def invalidate(P,pid,source=False):
    """Retain the previous render on disk, invalidate its status and delivery permission."""
    st = P.status(pid)
    if st.get("running"):
        return
    steps = set(st["order"]) if source else {"timeline","preview","push"}
    stages = {k:({"state":"todo"} if k in steps else row) for k,row in st["stages"].items()}
    _atomic(P.pdir(pid)/"status.json",{**st,"stages":stages,"draft":"","preview_warning":"","tracks_dirty":True,
                                          "source_dirty":source or st.get("source_dirty",False)})
    (P.W(pid)/"preview_ready.json").unlink(missing_ok=True)


def update(P,pid,patch):
    if not isinstance(patch,dict):
        raise ValueError("无效的项目设置")
    for flag in ("pip_on_broll","pip_on_broll_forced"):
        if flag in patch and type(patch[flag]) is not bool:
            raise ValueError("小窗显示开关应为布尔值")
    if "pkg_over" in patch:
        from window_style import validate
        if not isinstance(patch["pkg_over"],dict):
            raise ValueError("包装设置格式有误")
        if "pip" in patch["pkg_over"]:
            validate(patch["pkg_over"]["pip"])
        if "titles" in patch["pkg_over"]:
            from project_controls import check
            titles=patch["pkg_over"]["titles"]
            if not isinstance(titles,dict):
                raise ValueError("标题设置格式有误")
            check("titles",{k:v for k,v in titles.items() if k in ("size","anim_in","anim_loop","anim_out") and v is not None})
    original = P.load(pid)
    if original.get("mode")=="tts" and any(k in patch for k in ("voice","voice_audio","voice_speed")):
        if any(k in patch and (not isinstance(patch[k],str) or len(patch[k])>512) for k in ("voice","voice_audio")):
            raise ValueError("配音参数无效")
        if "voice_speed" in patch and (type(patch["voice_speed"]) not in (float,int) or not 0.5<=patch["voice_speed"]<=2):
            raise ValueError("配音语速无效")
        if "voice_audio" in patch:
            name=patch["voice_audio"]
            if name and (name not in P.raw_files(pid) or (P.pdir(pid)/"raw"/name).is_symlink()):
                raise ValueError("请选择素材池中的配音文件")
            patch={**patch,"voice_origin":"file" if name else "service","voice_note":""}
        if patch.get("voice_audio",original.get("voice_audio")) and any(k in patch and patch[k]!=original.get(k) for k in ("voice","voice_speed")):
            raise ValueError("当前已指定配音文件，请先切换到配音服务再修改音色或语速")
    if "video_type" in patch:
        import director
        kind=director.options({"video_type":patch["video_type"]})["video_type"]
        if kind=="auto":
            kind=director.choose({"topic":original.get("title",""),"record_mode":original.get("mode")},P._script(pid,original) or {})
        patch={**patch,"video_type":kind}
    if "beat_cut" in patch and type(patch["beat_cut"]) is not bool:
        raise ValueError("卡点开关应为布尔值")
    if "beat_cut" in patch or "pace" in patch:
        import rhythm
        pace=rhythm.setting(patch)
        patch={**patch,"pace":pace,"beat_cut":pace!="natural"}
    changed = {k for k,v in patch.items() if original.get(k)!=v}
    rendering = changed - {"archived","archived_at","updated_at","title","test","demo"}
    source = bool(changed & {"aroll","mode","voice_audio","voice_speed","voice"})
    if rendering and P.status(pid).get("running"):
        raise ValueError("正在剪辑，请等本轮结束后再修改设置")
    P.save(pid,{**original,**patch})
    if rendering and original.get("mode")!="footage" and (P.W(pid)/"roughcut.json").exists():
        invalidate(P,pid,source)
