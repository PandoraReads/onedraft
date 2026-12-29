"""Review edits against the last imported draft without overwriting local changes."""
import pipeline as P
import writer as W
from draft_integrity import lines, stale
from track_engine import _atomic, _assert_project, _digest, store_script
from track_plan import LANES, active, lanes

LABELS = dict(zip(LANES, ("素材","录屏","口播画面","动效分镜")))


def _path(pid,cid):
    _assert_project(P,pid)
    p = P.load(pid)
    if p.get("script_src")!=f"scripts/{cid}/script.json" or p.get("script")!="script.json":
        raise ValueError("此项目未关联本稿")
    return P.pdir(pid)/"script.json"


def _plan(cid,pid):
    path = _path(pid,cid)
    old = P.jload(path)
    source = P.jload(W.cdir(cid)/"script.json")
    if not active(source) or not active(old) or stale(source,W.get_voice(cid)):
        raise ValueError("请先确认口播并更新独立轨道导演稿")
    baseline = P.jload(path.parent/"script.imported.json",{}) or {}
    dest = {r["id"]:r for r in old["lines"]}
    original = {r["id"]:r for r in baseline.get("lines",[])}
    changes,skipped,updated = [],[],{}
    for row in source["lines"]:
        lid = row["id"]
        current = dest.get(lid)
        if not current or current["text"]!=row["text"]:
            skipped.append(lid)
            continue
        if row.get("kw_fx")==current.get("kw_fx"):
            continue
        if current.get("kw_fx")!=original.get(lid,{}).get("kw_fx"):
            skipped.append(lid)
            continue
        changes.append(lid)
        updated[lid] = {**{k:v for k,v in current.items() if k!="kw_fx"},
                        **({"kw_fx":row["kw_fx"]} if row.get("kw_fx") else {})}
    affected = [k for k in LANES if lanes(old)[k]!=lanes(source)[k]]
    available = set(P.raw_files(pid))
    missing = any(c.get("source") and c["source"] not in available for k in affected for c in lanes(source)[k])
    safe = (bool(baseline) and lines(old)==lines(source) and not missing and
            all(lanes(old)[k]==lanes(baseline)[k] for k in affected))
    changes_or_skipped = changes if safe else skipped
    changes_or_skipped.extend(LABELS[k] for k in affected)
    next_doc = {**old,**({k:lanes(source)[k] for k in affected} if safe else {}),
                "lines":[updated.get(r["id"],r) for r in old["lines"]]}
    detail = {"pid":pid,"title":P.load(pid)["title"],"changes":changes,"skipped":skipped,
              "revision":_digest([source,old,baseline,next_doc])}
    return detail,next_doc,source


def preview(cid):
    W.cdir(cid)
    results = []
    for pid in P.projects_of_draft(f"scripts/{cid}/script.json"):
        p = P.load(pid)
        if p.get("archived") or p.get("mode")=="footage" or not active(P._script(pid,p)):
            continue
        detail,_,_ = _plan(cid,pid)
        results.append(detail)
    return results


def apply(cid,body):
    pid = body.get("pid")
    with P._lock:
        path = _path(pid,cid)
        detail,doc,source = _plan(cid,pid)
        if detail["revision"]!=body.get("revision") or P.status(pid).get("running") or not detail["changes"]:
            raise ValueError("项目或草稿已变化，请重新核对")
        token = _digest(doc)
        _atomic(path.parent/"script.undo-import.json",{"revision":token,"script":P.jload(path),
                "baseline":P.jload(path.parent/"script.imported.json",{})})
        store_script(P,pid,path,doc)
        _atomic(path.parent/"script.imported.json",source)
        return {"pid":pid,"revision":token}


def undo(cid,body):
    pid=body.get("pid")
    with P._lock:
        path=_path(pid,cid)
        backup=path.parent/"script.undo-import.json"
        old=P.jload(backup,{}) or {}
        if (not old or old.get("revision")!=body.get("revision") or
                old["revision"]!=_digest(P.jload(path)) or P.status(pid).get("running")):
            raise ValueError("项目有新修改，已保留当前内容")
        store_script(P,pid,path,old["script"])
        _atomic(path.parent/"script.imported.json",old["baseline"])
        return {"ok":True}
