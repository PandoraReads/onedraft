"""One text effect edit is one project write, even for a whole track."""
from pathlib import Path

import caption_effects
import delivery_guard
from track_engine import _atomic


def _words(line):
    return {str(w).strip() for w in [*(line.get("marks") or []), *(line.get("keywords") or []),
                                     *(line.get("kw_fx") or {})] if str(w).strip()}


def _without_keyword(line, word):
    def keep(values):
        return [v for v in values or [] if str(v).strip() != word]

    def replace_fields(obj, fields):
        return {**{k:v for k,v in obj.items() if k not in fields}, **{k:v for k,v in fields.items() if v}}

    visual = line.get("visual") or {}
    fx = {k:v for k,v in (line.get("kw_fx") or {}).items() if k.strip() != word}
    result = replace_fields(line, {"marks":keep(line.get("marks")), "keywords":keep(line.get("keywords")), "kw_fx":fx})
    if visual.get("keywords"):
        return {**result, "visual":replace_fields(visual, {"keywords":keep(visual["keywords"])})}
    return result


def _styled(line, words, fx):
    current = line.get("kw_fx") or {}
    keep = {k:v for k,v in current.items() if k.strip() not in words}
    def replacement(word):
        other = {k:v for k,v in (current.get(word) or {}).items() if k not in caption_effects.FIELDS}
        # An explicit empty intro disables the legacy default pop-in.
        return {**other, "anim_in":"", **fx}
    result = {**keep, **{w:replacement(w) for w in sorted(words) if fx}}
    return {**{k:v for k,v in line.items() if k!="kw_fx"}, **({"kw_fx":result} if result else {})}


def _source(P,p):
    src = Path(p.get("script_src") or "")
    if len(src.parts)!=3 or src.parts[0]!="scripts" or src.name!="script.json":
        return None
    root = P.PROJECTS.parent
    path = (root/src).resolve()
    if path.is_file() and path.parent.parent == (root/"scripts").resolve() and path.name=="script.json":
        return path
    return None


def _keywords(P,pid,p,body,fx,all_clips):
    lid, word = body.get("id"), body.get("word")
    if not isinstance(word,str) or not word.strip() or not isinstance(lid,str):
        raise ValueError("请先选择重点词")
    path = P.pdir(pid)/(p.get("script") or "script.json")
    if not path.is_file() or path.resolve().parent != P.pdir(pid).resolve() or path.name == "project.json":
        raise ValueError("请检查项目导演稿")
    sc = P.jload(path)
    row = next((l for l in sc["lines"] if l["id"]==lid),None)
    remove = body["act"]=="remove_keyword"
    if not row or (word not in _words(row) and not (remove and word in ((row.get("visual") or {}).get("keywords") or []))):
        raise ValueError("该重点词已变更，请重新打开片段")
    targets = {(l["id"],l.get("text")):_words(l) for l in sc["lines"] if _words(l)} if all_clips else {(lid,row.get("text")):{word}}

    def changed(line, linked=False):
        words = targets.get((line["id"],line.get("text")))
        if not words:
            return line
        if remove:
            return _without_keyword(line,word)
        return _styled(line,words & _words(line) if linked else words,fx)

    linked = _source(P,p)
    draft = P.jload(linked,None) if linked else None
    edited = {**sc,"lines":[changed(l) for l in sc["lines"]]}
    same = draft and any((l.get("id"),l.get("text")) in targets for l in draft.get("lines",[]))
    _atomic(path,edited)
    try:
        if same:
            _atomic(linked,{**draft,"lines":[changed(l,True) for l in draft["lines"]]})
    except Exception:
        _atomic(path,sc)
        raise
    return {"count":sum(map(len,targets.values())), "synced":bool(same), "linked":bool(p.get("script_src"))}


def _captions(P,pid,p,track,index,fx,all_clips):
    if track=="cap2":
        bi = P.bilingual_view(pid,p)
        rows = bi["items"] if bi["enabled"] else []
        style = bi.get("style") or {}
    else:
        rows = (P.jload(P.W(pid)/"captions.json",{}) or {}).get("captions") or []
        style = p.get("caption_style") or {}
    if type(index) is not int or not 0<=index<len(rows) or not rows[index].get("text"):
        raise ValueError("字幕已变化，请重新选择片段")
    result = caption_effects.edit(style,rows[index],fx,all_clips)
    patch = ({"bilingual":{**p["bilingual"],"style":result}} if track=="cap2" else {"caption_style":result})
    _atomic(P.pdir(pid)/"project.json",{**p,**patch})
    return {"count":sum(bool(r.get("text")) for r in rows) if all_clips else 1}


def update(P,pid,p,body):
    """Called inside the track lock after checking the revision and rendering state."""
    if body["act"]=="remove_keyword":
        result = _keywords(P,pid,p,body,{},False)
    else:
        track,scope,raw = body.get("track"),body.get("scope"),body.get("value")
        if track not in ("kw","cap","cap2") or scope not in ("one","all"):
            raise ValueError("请选择当前片段或所在文字轨道")
        if not isinstance(raw,dict) or any(k not in caption_effects.FIELDS or not isinstance(v,str)
                or len(v)>160 or not v.isprintable() for k,v in raw.items()):
            raise ValueError("花字或动画参数无效")
        fx = {k:v.strip() for k,v in raw.items() if v.strip()}
        result = (_keywords(P,pid,p,body,fx,scope=="all") if track=="kw"
                  else _captions(P,pid,p,track,body.get("index"),fx,scope=="all"))
    delivery_guard.invalidate(P,pid)
    return {"ok":True,**result}
