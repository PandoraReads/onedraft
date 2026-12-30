"""Project-local, reversible clean-up of indexed renders. Never traverse raw footage."""
import json
from pathlib import Path
import re

import motion_versions as mv
import paths
import track_engine as te

_MEDIA = re.compile(r"[a-f0-9]{32}\.(?:mp4|mov)")


def projects(P):
    if not P.PROJECTS.is_dir():
        return []
    return [{"id":root.name,"title":(P.jload(root/"project.json",{}) or {}).get("title") or root.name}
            for root in sorted(P.PROJECTS.iterdir(),reverse=True)
            if not root.is_symlink() and (root/"project.json").is_file()
            and ((root/"motion_versions").is_dir() or (root/"work/motion_proxies").is_dir())]


def _references(root):
    refs=set()
    unknown=False
    def collect(file):
        if file.is_symlink():
            raise ValueError("无法确认引用，请检查项目路径")
        if file.is_file():
            refs.update(_MEDIA.findall(file.read_text(encoding="utf-8")))
    for rel in ("project.json","script.json","assembly.json","work/timeline.json","work/footage/timeline.json"):
        collect(root/rel)
    script=json.loads((root/"project.json").read_text(encoding="utf-8")).get("script")
    if script and script!="script.json" and (root/script).resolve().is_relative_to(root.resolve()):
        collect(root/script)
    # New drafts carry a small reference list even after the editor saves its own format.
    drafts=Path(paths.DRAFTS)
    for folder in drafts.iterdir() if drafts.is_dir() else ():
        if not folder.is_dir() or folder.is_symlink():
            continue
        ledger=folder/"Resources/onedraft-motion.json"
        doc=folder/"draft_content.json"
        if ledger.is_file():
            collect(ledger)
        if doc.is_file():
            with doc.open("rb") as stream:
                readable=stream.read(64).lstrip().startswith(b"{")
            if readable:
                collect(doc)
            elif not ledger.is_file():
                unknown=True
    return refs,unknown


def _cache(root):
    folder=root/"work/motion_proxies"
    if folder.is_symlink() or (root/"work").is_symlink():
        raise ValueError("预览缓存路径无效")
    return sorted(f for f in folder.iterdir() if re.fullmatch(r"[a-f0-9]{32}\.(mp4|jpg)",f.name)
                  and not f.is_symlink() and f.is_file()) if folder.is_dir() else []


def _scan(P,pid):
    project=P.pdir(pid)
    root=project/"motion_versions"
    if project.is_symlink() or root.is_symlink() or (project/"work").is_symlink():
        raise ValueError("动效目录无效")
    if not (project/"project.json").is_file():
        raise ValueError("项目不存在")
    refs,unknown=_references(project)
    rows=[]
    files={}
    protected=0
    for item in sorted(root.iterdir()) if root.is_dir() else ():
        match=re.fullmatch(r"(shot|cut)-([\w-]{1,96})",item.name)
        if not match:
            continue
        cut,cid=match[1]=="cut",match[2]
        folder=mv._folder(P,pid,cid,cut)
        index=folder/"index.json"
        if not index.is_file():
            continue
        doc=json.loads(index.read_text(encoding="utf-8"))
        trash=folder/"recycle"
        if trash.is_symlink() or not doc.get("latest"):
            raise ValueError("动效版本记录异常")
        for i,row in enumerate(doc["items"],1):
            ver=row["version"]
            active,archived=mv._file(folder,ver),mv._file(trash,ver)
            recycled=archived.is_file()
            locked=ver in refs or ver==doc["latest"]
            if locked:
                protected+=1
                if not recycled:
                    continue
            file=archived if recycled else active
            if not file.is_file() or (recycled and active.exists()):
                continue
            stat=file.stat()
            key=te._digest([item.name,ver,stat.st_mtime_ns,stat.st_size])
            files[key]=(active,archived,recycled,locked)
            rows.append({"id":key,"shot":cid,"cut":cut,"number":row.get("number",i),"layout":row.get("layout"),
                         "size":stat.st_size,"at":row.get("at"),"recycled":recycled,"locked":locked})
    cache=_cache(project)
    facts=[(f.name,f.stat().st_size,f.stat().st_mtime_ns) for f in cache]
    return {"items":rows,"cache":sum(s for _,s,_ in facts),"protected":protected,"unknown":unknown,
            "revision":te._digest([rows,facts,unknown])},files,cache


def _purge(P,active,archived):
    index=active.parent/"index.json"
    doc=mv._read(P,active.parent)
    kept=[{**x,"number":x.get("number",i)} for i,x in enumerate(doc["items"],1) if x["version"]!=active.name]
    if not kept or doc["latest"]==active.name:
        raise ValueError("不能清理最新版本")
    te._atomic(index,{**doc,"items":kept})
    try:
        archived.unlink()
    except OSError:
        te._atomic(index,doc)
        raise


def handle(P,pid,body):
    te._assert_project(P,pid)
    act=body.get("act") if isinstance(body,dict) else None
    if act not in ("scan","recycle","restore","purge","cache"):
        raise ValueError("清理操作无效")
    with P._lock:
        status=P.status(pid)
        if status.get("running") or status.get("queued"):
            raise ValueError("项目正在处理，请稍后清理")
        view,files,cache=_scan(P,pid)
        if act=="scan":
            return view
        if body.get("revision")!=view["revision"]:
            raise ValueError("版本或引用已变化，请刷新后重选")
        if act=="cache":
            for file in cache:
                file.unlink(missing_ok=True)
        else:
            keys=body.get("ids")
            if (not isinstance(keys,list) or not keys or
                    any(not isinstance(k,str) or k not in files or files[k][2]!=(act!="recycle") for k in keys)
                    or len(set(keys))!=len(keys)
                    or (act!="restore" and any(files[k][3] for k in keys))):
                raise ValueError("请选择可以处理的动效版本")
            for key in keys:
                active,archived,_,_=files[key]
                if act=="purge":
                    _purge(P,active,archived)
                elif act=="restore":
                    archived.rename(active)
                else:
                    archived.parent.mkdir(exist_ok=True)
                    active.rename(archived)
        return _scan(P,pid)[0]
