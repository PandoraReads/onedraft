"""Keep immutable renders per project and shot, separate from replaceable work files."""
import hashlib
from pathlib import Path
import re
import shutil
from threading import Lock
from urllib.parse import urlencode, quote

import track_engine as tracks
from delivery_guard import output


def _key(footage):
    return "footage_motion_picks" if footage else "motion_picks"


def _folder(P, pid, cid, footage):
    if not isinstance(cid, str) or not re.fullmatch(r"[\w-]{1,96}", cid):
        raise ValueError("动效分镜编号无效")
    root = P.pdir(pid) / "motion_versions"
    result = root / (("cut-" if footage else "shot-") + cid)
    if root.is_symlink() or result.is_symlink() or (result / "index.json").is_symlink():
        raise ValueError("动效目录无效")
    return result


def _read(P, folder):
    return P.jload(folder / "index.json", {}) or {}


def _file(folder, version):
    if not isinstance(version, str) or not re.fullmatch(r"[a-f0-9]{32}\.(mp4|mov)", version):
        raise ValueError("动效文件名无效")
    path = folder / version
    if path.is_symlink():
        raise ValueError("动效文件无效")
    return path


def _prior(P, pid, cid, footage):
    work = P.W(pid)
    if footage:
        folder = work / "footage"
        doc = P.jload(folder / "timeline.json", {}) or {}
        source = next((o.get("src") for o in doc.get("overlays", []) if o.get("clip_id")==cid), "")
        paths = [folder/Path(source).name] if source and re.fullmatch(r"motion-[a-f0-9]{20}\.(mov|mp4)", Path(source).name) else []
    else:
        paths = [work/"tracks"/("motion-"+cid+ext) for ext in (".mov",".mp4")]
        if cid.startswith("S_"):
            paths += [work/"layouts"/(cid[2:]+ext) for ext in (".mov",".mp4")]
            if not any(f.is_file() for f in paths):
                info = (P.jload(work/"broll.json",{}) or {}).get(cid[2:],{}) or {}
                if info.get("motion"):
                    paths += [work/"broll"/(cid[2:]+".mp4")]
    files = [path for path in paths if path.is_file() and not path.is_symlink()
             and path.resolve().parent.parent == work.resolve() and path.stat().st_size]
    return max(files, key=lambda f:f.stat().st_mtime_ns, default=None)


def _record(P,folder,p,shot,src,previous=False):
    if not src.is_file() or not src.stat().st_size:
        return
    with src.open("rb") as file:
        version = hashlib.file_digest(file, "sha256").hexdigest()[:32] + src.suffix
    dest = _file(folder,version)
    state = _read(P,folder)
    if not dest.exists():
        folder.mkdir(parents=True,exist_ok=True)
        recycled = folder/"recycle"/version
        if not recycled.parent.is_symlink() and not recycled.is_symlink() and recycled.is_file():
            recycled.rename(dest)
        else:
            with output(dest,exclusive=True) as temp:
                shutil.copyfile(src,temp)
    if state.get("latest")==version:
        return
    items = state.get("items",[])
    if not any(row["version"]==version for row in items):
        number=max((x.get("number",i) for i,x in enumerate(items,1)),default=0)+1
        entry = {"number":number,"version":version, "layout":"" if previous else shot.get("layout",""),
                 "aspect":p["aspect"],"at":int(src.stat().st_mtime)}
        items = [*items,entry]
    tracks._atomic(folder/"index.json", {"latest":version,"items":items,"generation":state.get("generation",0)+1})


def record_broll(P,pid,p,lid,layout,src):
    shot = {"id":"S_"+lid,"layout":layout}
    folder = _folder(P,pid,shot["id"],False)
    _record(P,folder,p,shot,src)


def render(P,pid,p,shot,css,data,dest,*,footage=False):
    cid = shot["id"]
    folder = _folder(P,pid,cid,footage)
    if not (folder/"index.json").exists():
        prior = _prior(P,pid,cid,footage)
        if prior:
            _record(P,folder,p,shot,prior,previous=True)
    muted = set(p.get("footage_mutes" if footage else "track_mutes",[]))
    has_captions = "cap" not in muted or ("cap2" not in muted and (p.get("bilingual") or {}).get("enabled"))
    if (p["aspect"]=="9x16" and shot.get("mode","full")=="full" and has_captions
            and data.get("bg") not in ("green","transparent")):
        data = {**data,"_caption_safe":True}
    from lens import movement
    data={**data,"_movement":movement(p.get("packaging")),"_samples":shot.get("samples",1)}
    P.render_layout(shot["layout"],css,p["aspect"],data,dest)
    _record(P,folder,p,shot,dest)


def _picked(p,cid,state,footage):
    choice = (p.get(_key(footage)) or {}).get(cid) or {}
    if (choice.get("generation")==state.get("generation") and choice.get("aspect")==p["aspect"]
            and choice.get("latest")==state.get("latest")):
        return choice.get("version") or state["latest"]
    return state["latest"]


def resolve(P,pid,p,cid,default,*,footage=False):
    """Use the same selected source in preview and draft. A new render resets the choice."""
    if cid not in (p.get(_key(footage)) or {}):
        return default
    folder = _folder(P,pid,cid,footage)
    state = _read(P,folder)
    if not state:
        raise ValueError("动效版本记录缺失，请重新渲染")
    picked = _picked(p,cid,state,footage)
    if picked == state["latest"]:
        return default
    path = _file(folder,picked)
    if path.suffix != default.suffix or not path.is_file():
        raise ValueError("选中的动效文件缺失或合成方式已改变，请切换到最新版本")
    return path


def _group(P,pid,p,shot,footage):
    cid = shot["id"]
    folder = _folder(P,pid,cid,footage)
    state = _read(P,folder)
    if not state:
        old = _prior(P,pid,cid,footage)
        if not old:
            return None
        state = {"latest":"prior"+old.suffix,"generation":0,
                 "items":[{"version":"prior"+old.suffix,"layout":shot.get("layout",""),
                           "aspect":p["aspect"],"at":int(old.stat().st_mtime)}]}
    picked = _picked(p,cid,state,footage)

    def describe(row,index):
        ver = row["version"]
        query = urlencode({"shot":cid,"version":ver,"cut":int(footage)})
        same = row["aspect"]==p["aspect"] and Path(ver).suffix==Path(state["latest"]).suffix
        exists = ver.startswith("prior.") or _file(folder,ver).is_file()
        return {**row,"number":row.get("number",index+1),"selected":ver==picked,"latest":ver==state["latest"],
                "available":exists,"compatible":same,
                "url":"/api/projects/"+quote(pid,safe="")+"/motion-preview?"+query}
    trash = folder/"recycle"
    if trash.is_symlink():
        raise ValueError("动效回收站路径无效")
    rows = [describe(r,i) for i,r in enumerate(state["items"])
            if r["version"].startswith("prior.") or not _file(trash,r["version"]).is_file()]
    return {"id":cid,"from":shot["from"],"to":shot["to"],"items":rows,
            "revision":tracks._digest([cid,shot,rows,state["generation"],p["aspect"]])}


def view(P,pid,p,shots,*,footage=False):
    if not shots:
        return []
    if footage:
        rows = (P.jload(P.pdir(pid)/"assembly.json",{}) or {}).get("plan",{}).get("clips",[])
    else:
        rows = (P._script(pid,p) or {}).get("lines",[])
    positions = {line.get("id"):i for i,line in enumerate(rows)}
    valid = [s for s in shots if isinstance(s,dict) and "from" in s and "to" in s
             and isinstance(s.get("id"),str) and re.fullmatch(r"[\w-]{1,96}",s["id"])]
    ordered = sorted(valid,key=lambda x:positions.get(x["from"],len(rows)))
    return [group for s in ordered
            if (group:=_group(P,pid,p,s,footage))]


def materials(P,pid,p,tr,files):
    """AI motion videos remain ordinary pool assets. Only link them to their own material."""
    assets = {}
    for name in files:
        match = re.fullmatch(r"ai_motion_([\w-]{1,80})_(\d+x\d+)_([a-f0-9]{32})\.mp4",name)
        if not match:
            continue
        path = P.pdir(pid)/"raw"/name
        if path.is_symlink() or not path.is_file():
            continue
        assets.setdefault(match[1],[]).append((path.stat().st_mtime_ns,name,match[2]))

    def group(clip):
        rows = sorted(assets[clip["id"]])
        items = [{"version":name,"number":index+1,"latest":index==len(rows)-1,
                  "selected":name==clip.get("source"),"layout":"AI 生动效","available":True,
                  "compatible":aspect==p["aspect"],"aspect":aspect,
                  "poster":"/api/projects/"+quote(pid,safe="")+"/source-poster?name="+quote(name,safe=""),
                  "url":"/files/projects/"+quote(pid,safe="")+"/raw/"+quote(name,safe="")}
                 for index,(_,name,aspect) in enumerate(rows)]
        return {"material":True,"id":clip["id"],"from":clip["from"],"to":clip["to"],
                "revision":tracks._digest([tr["revision"],clip,rows,p["aspect"]]),"items":items}
    return [group(clip) for clip in tr["materials"] if clip["id"] in assets]


def _use_material(P,pid,body):
    tr = tracks.view(P,pid)
    groups = materials(P,pid,P.load(pid),tr,P.raw_files(pid))
    group = next((g for g in groups if g["id"]==body.get("id") and g["revision"]==body.get("revision")),None)
    if not group or not any(v["version"]==body.get("version") and v["compatible"] for v in group["items"]):
        raise ValueError("候选或片段已变更，请刷新后再选")
    clip = next(c for c in tr["materials"] if c["id"]==group["id"])
    fields = {k:v for k,v in clip.items() if k in ("id","from","to","fit")}
    return tracks.update(P,pid,{"act":"save","track":"materials","revision":tr["revision"],
                                "clip":{**fields,"type":"video","source":body["version"]}})


def choose(P,pid,body,*,footage=False):
    tracks._assert_project(P,pid)
    if not isinstance(body,dict):
        raise ValueError("请选择动效版本")
    if body.get("material") is True and not footage:
        return _use_material(P,pid,body)
    with P._lock:
        if not footage and (P.status(pid).get("running") or P.status(pid).get("queued")):
            raise ValueError("项目正在处理，请稍后切换版本")
        p = P.load(pid)
        if footage:
            import assembly
            shots = assembly.read(P,pid)["plan"].get("motions",[])
        else:
            shots = tracks.view(P,pid)["motion_shots"]
        cid = body.get("id")
        shot = next((s for s in shots if s["id"]==cid),None)
        group = _group(P,pid,p,shot,footage) if shot else None
        if not group or group["revision"]!=body.get("revision"):
            raise ValueError("分镜或版本已变化，请刷新后再选")
        row = next((r for r in group["items"] if r["version"]==body.get("version")),None)
        if not row or not row["available"] or not row["compatible"]:
            raise ValueError("版本不可用，请选择相同画幅和透明模式的版本")
        if row["selected"]:
            return {"ok":True}
        state = _read(P,_folder(P,pid,cid,footage))
        key = _key(footage)
        others = {k:v for k,v in (p.get(key) or {}).items() if k!=cid}
        choice = {"version":row["version"],"generation":state["generation"],
                  "aspect":p["aspect"],"latest":state["latest"]}
        picks = others if row["latest"] else {**others,cid:choice}
        tracks._atomic(P.pdir(pid)/"project.json",{**p,key:picks})
        if footage:
            (P.W(pid)/"footage/ready.json").unlink(missing_ok=True)
        else:
            tracks.mark_changed(P,pid,switches_only=True)
        return {"ok":True}


# Browsers can request a range and the pool thumbnail of the same video simultaneously.
_proxy_locks = tuple(Lock() for _ in range(2))


def poster(P,pid,src,raw=False):
    """Local gallery still. A first-frame thumbnail often shows only the background."""
    import subprocess
    import cut_index
    tracks._assert_project(P,pid)
    if raw:
        src = cut_index.raw(P,pid,src)
        if src.suffix.lower()!=".mov":
            if not re.fullmatch(r"ai_motion_[\w-]{1,80}_\d+x\d+_[a-f0-9]{32}\.mp4",src.name):
                raise ValueError("不支持的预览素材")
            raw = False
    root = P.W(pid)/"motion_proxies"
    if root.is_symlink() or src.is_symlink() or not src.is_file():
        raise ValueError("缺少视频")
    root.mkdir(exist_ok=True,parents=True)
    out = root/(tracks._digest([str(src),cut_index.signature(src)])[:32]+".jpg")
    if out.is_symlink():
        raise ValueError("预览文件无效")
    with _proxy_locks[hash(out)%len(_proxy_locks)]:
        if not out.is_file():
            at = P.media_dur(src)*.74
            if raw:
                at = min(.5,at)
            with output(out) as temp:
                for second in (at,0):
                    result = subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{second:.3f}",
                                    "-i",str(src),"-an","-frames:v","1","-vf",
                                    "scale=512:640:force_original_aspect_ratio=decrease","-q:v","4",str(temp)],
                                   check=False,timeout=15,capture_output=True)
                    if not result.returncode and temp.stat().st_size:
                        break
                else:
                    raise ValueError("无法生成预览封面")
    return out


def preview(P,pid,cid,version,footage=False):
    tracks._assert_project(P,pid)
    folder = _folder(P,pid,cid,footage)
    if version in ("prior.mp4","prior.mov") and not _read(P,folder):
        src = _prior(P,pid,cid,footage)
    else:
        src = _file(folder,version)
    if not src or not src.is_file():
        raise ValueError("动效文件不存在")
    if src.suffix==".mp4":
        return src
    # ProRes 4444 is not playable in most browsers. Only the proxy gets a solid background.
    root = P.W(pid)/"motion_proxies"
    if root.is_symlink():
        raise ValueError("预览目录无效")
    root.mkdir(exist_ok=True,parents=True)
    out = root/(tracks._digest([str(src),src.stat().st_mtime_ns])[:32]+".mp4")
    if out.is_symlink():
        raise ValueError("预览文件无效")
    if out.is_file():
        return out
    with _proxy_locks[hash(out)%len(_proxy_locks)]:
        if out.is_file():
            return out
        width,height=P.media_dims(src)
        if min(width,height)<=0:
            raise ValueError("透明动效没有可用的画面")
        w,h = (max(2,round(v*270/max(width,height))*2) for v in (width,height))
        with output(out) as temp:
            P.sh(["ffmpeg","-v","error","-y","-i",str(src),"-f","lavfi","-i",f"color=c=0xb5bed0:s={w}x{h}:r=24",
                  "-filter_complex",f"[0:v]scale={w}:{h}:flags=bicubic,setsar=1[fg];[1:v][fg]overlay=shortest=1",
                  "-an","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-movflags","+faststart",str(temp)])
    return out
