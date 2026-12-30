"""Local Markdown directing playbooks. Imported files are text, never programs."""
import hashlib
import json
import os
import re
import tempfile
import threading
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
import od_paths as OP
FOLDERS = (HERE/"director_skills",)
STATE = OP.CONF_DIR/"director_skills.json"
HEADINGS = ("方法","决策","示例","误区","工作台","验收")
STAGES = {"plan":("方法","决策","示例"),"compose":("工作台","决策","误区"),
          "review":("验收","误区"),"repair":("验收","工作台")}
BUDGET = 3400
MAX_SIZE = 48000
KINDS = {"all","vlog","tutorial","explainer","general","portrait","learning","social"}
_LOCK = threading.RLock()


def sections(text):
    bits = re.split(r"(?m)^##[ \t]+([^\n]+)\n",text)
    return {k.strip():v.strip() for k,v in zip(bits[1::2],bits[2::2]) if k.strip() in HEADINGS}


def _check(value,limit,empty=False):
    if not isinstance(value,str) or len(value)>limit or "\0" in value or (not empty and not value.strip()):
        raise ValueError(f"请检查文本，长度上限为 {limit} 字符")
    return value.strip()


def _split(text):
    text = _check(text,MAX_SIZE).lstrip("\ufeff").replace("\r\n","\n")
    if text.startswith("---\n"):
        parts = re.split(r"(?m)^---\s*$",text,maxsplit=2)
        if len(parts)!=3:
            raise ValueError("文件开头的元数据没有闭合")
        header,body = parts[1:]
        labels = dict(re.findall(r"(?m)^([a-z_]+):[ \t]*([^\n]+)",header))
        return labels,_check(body,MAX_SIZE)
    return {},_check(text,MAX_SIZE)


def _base():
    result = []
    for folder in FOLDERS:
        for path in sorted(folder.glob("*/SKILL.md")):
            if path.is_symlink() or path.parent.is_symlink():
                continue
            raw=path.read_text(encoding="utf-8")
            meta,body=_split(raw)
            if meta.get("name")!=path.parent.name or not all(sections(body).get(k) for k in HEADINGS):
                raise ValueError("内置导演技能不完整 "+path.parent.name)
            result.append({"id":meta["name"],"title":meta["title"],"group":meta["group"],
                "rule":meta["trigger"],"description":meta["description"],"keywords":"","kind":"all",
                "body":body,"version":1,"time":"内置","order":int(meta["order"])})
    if not result:
        raise ValueError("未找到内置导演技能，请检查安装目录")
    return {x["id"]:x for x in sorted(result,key=lambda x:x["order"])}


def _state():
    if not STATE.exists():
        return {}
    try:
        data=json.loads(STATE.read_text(encoding="utf-8"))
        if not isinstance(data,dict) or not all(isinstance(v,dict) and
                isinstance(v.get("versions"),list) and all(isinstance(x,dict) and isinstance(x.get("body"),str)
                for x in v["versions"]) for v in data.values()):
            raise ValueError
        return data
    except (OSError,ValueError,RecursionError) as exc:
        raise ValueError("导演技能配置无法读取，已保留原文件") from exc


def _store(data):
    STATE.parent.mkdir(parents=True,exist_ok=True)
    encoded=json.dumps(data,ensure_ascii=False,indent=1).encode("utf-8")
    if len(encoded)>16_000_000:
        raise ValueError("本地技能历史已达容量上限，原文件已保留")
    with tempfile.NamedTemporaryFile(dir=STATE.parent,delete=False) as f:
        path=Path(f.name)
        try:
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            path.unlink(missing_ok=True)
            raise
    try:
        os.replace(path,STATE)
    finally:
        path.unlink(missing_ok=True)


def _book(base,state):
    def entry(key):
        saved=state.get(key,{})
        history=([base[key]] if key in base else [])+saved.get("versions",[])
        current=history[-1]
        return {**current,"enabled":saved.get("enabled",key in base) is True,
                "custom":key not in base,"history":[{"version":v["version"],"time":v["time"]} for v in history]}
    items=[entry(k) for k in dict.fromkeys([*base,*state]) if k in base or k.startswith("user-")]
    rev=hashlib.sha256(json.dumps(items,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    return {"items":items,"revision":rev}


def library():
    with _LOCK:
        return _book(_base(),_state())


def get(slug):
    for item in library()["items"]:
        if item["id"]==slug:
            return item
    raise ValueError("未找到导演技能")


def _custom(body,slug):
    labels,text=_split(body.get("body"))
    name=body.get("title") or labels.get("name") or text.splitlines()[0].lstrip("# ")[:45]
    title=_check(name,60)
    if "\n" in title:
        raise ValueError("名称必须在一行内")
    kind=body.get("kind","all")
    if not isinstance(kind,str) or kind not in KINDS:
        raise ValueError("请选择有效的视频类型")
    words=_check(body.get("keywords",""),200,True)
    return {"id":slug,"title":title,"body":text,"kind":kind,"keywords":words,"rule":"custom",
            "description":(labels.get("description") or text.splitlines()[0])[:110],"group":"自定义"}


def update(body):
    if not isinstance(body,dict):
        raise ValueError("请求格式不正确")
    with _LOCK:
        base,state=_base(),_state()
        book=_book(base,state)
        if body.get("revision")!=book["revision"]:
            raise ValueError("技能库已经更新，请刷新后重试")
        action=body.get("action")
        key="user-"+uuid.uuid4().hex if action=="import" else body.get("id")
        items={x["id"]:x for x in book["items"]}
        if not isinstance(key,str) or (action!="import" and key not in items):
            raise ValueError("未知的导演技能")
        custom=key not in base
        prev=state.get(key,{"versions":[],"enabled":not custom})
        changes=prev["versions"]
        history=changes if custom else [base[key],*changes]
        if action=="toggle":
            flag=body.get("enabled")
            if type(flag) is not bool or (flag and custom and body.get("approved") is not True):
                raise ValueError("启用前请确认已经检查自定义内容")
            new={**state,key:{**prev,"enabled":flag}}
        elif action=="remove" and custom:
            new={k:v for k,v in state.items() if k!=key}
        elif action in ("edit","import","restore","reset"):
            if action=="restore":
                n=body.get("version")
                if type(n) is not int or not 1<=n<=len(history):
                    raise ValueError("版本号无效")
                row=history[n-1]
            elif action=="reset":
                if custom:
                    raise ValueError("自定义技能没有内置版本")
                row=base[key]
            elif custom:
                row=_custom(body,key)
            else:
                _,text=_split(body.get("body"))
                if not all(sections(text).get(k) for k in HEADINGS):
                    raise ValueError("请保留内置技能的六个小节和内容")
                row={**base[key],"body":text}
            if any(x["title"]==row["title"] and x["id"]!=key for x in book["items"]):
                raise ValueError("已存在同名技能，请改名或编辑原条目")
            version={**row,"version":len(history)+1,"time":time.strftime("%Y-%m-%d %H:%M:%S")}
            enabled=(not custom and (action=="reset" or prev["enabled"]))
            new={**state,key:{"versions":[*changes,version],"enabled":enabled}}
        else:
            raise ValueError("不支持的技能操作")
        result=_book(base,new)
        _store(new)
        return {**result,"focus":key if key in new else ""}


def _matches(row,kind,mode,text):
    rule=row["rule"]
    if rule=="custom":
        words=[w.lower() for w in re.split(r"[,，、\n]",row["keywords"].strip()) if w.strip()]
        return row["kind"] in ("all",kind) and (not words or any(w.strip() in text.lower() for w in words))
    if rule in KINDS:
        return rule=="all" or rule==kind
    if rule=="footage":
        return mode=="footage"
    if rule=="sync":
        return mode=="footage" and (kind=="tutorial" or re.search("录屏|操作|核对",text))
    if rule=="talking":
        return mode=="talking"
    if rule=="screen":
        return mode=="screencast" or kind=="tutorial" or re.search("录屏|界面|点击|按钮|屏幕",text)
    if rule=="product":
        return kind=="tutorial" or re.search("产品|界面|软件|演示|功能",text)
    if rule=="knowledge":
        return kind=="explainer" or re.search("概念|原理|定义|原因",text)
    if rule=="lesson":
        return kind in ("tutorial","explainer") or mode=="screencast"
    if rule=="proof":
        return kind=="explainer" or re.search(r"数据|选择|比较|实测|验证|对比|评测|结论|证据|核对|成本",text)
    if rule=="data":
        return re.search(r"数据|对比|比较|数量|增长|比例|百分|趋势|\d+%",text)
    if rule=="media":
        return kind=="vlog" or mode=="tts" or re.search("素材|照片|图片|实拍|现场|镜头",text)
    if rule=="language":
        return re.search("英文|外语|单词|英语|阅读|语块|原句|句子|翻译|语法",text)
    return False


def select(kind,mode,text):
    candidates=[x for x in library()["items"] if x["enabled"] and _matches(x,kind,mode,text)]
    custom=[x for x in candidates if x["custom"]]
    return [x for x in candidates if not x["custom"]]+custom[:5]


def preview(body):
    """Exercise the real matcher without using drafts, external models or project files."""
    import director
    text=_check(body.get("text"),16000)
    mode=_check(body.get("mode","talking"),16)
    if mode not in ("talking","tts","screencast","footage"):
        raise ValueError("录制方式无效")
    kind=director.choose({"video_type":body.get("kind","auto"),"topic":text,"record_mode":mode},{})
    selected=select(kind,mode,text)
    return {"kind":kind,"items":[{k:row[k] for k in ("title","description","version")} for row in selected],
            "prompts":{stage:prompt(selected,stage) for stage in STAGES}}


def prompt(selected,stage):
    keys=STAGES[stage]
    def excerpt(row):
        parts=sections(row["body"])
        if row.get("custom"):
            return row["body"][:600]
        labels={"误区":"避免","方法":"方法","决策":"判断","工作台":"执行","示例":"例","验收":"复核"}
        return " ".join("["+labels[k]+"] "+parts[k] for k in keys)
    if not selected:
        return ""
    names=[f'【{r["title"]}】' for r in selected]
    available=BUDGET-sum(len(k)+1 for k in names)
    # Reserve at least one actionable instruction per matched skill.
    contents=[excerpt(r) for r in selected]
    cap=max(1,available//len(contents))
    lengths=[min(len(v),cap) for v in contents]
    spare=available-sum(lengths)
    def expand(i):
        nonlocal spare
        extra=min(spare,len(contents[i])-lengths[i])
        spare-=extra
        limit=lengths[i]+extra
        value=contents[i]
        if len(value)>limit:
            prefix=value[:limit-1]
            boundary=max(prefix.rfind("。"),prefix.rfind("？"))
            value=prefix[:boundary+1] if boundary>limit//2 else prefix+"…"
        return names[i]+value
    return "\n".join(expand(i) for i in range(len(selected)))[:BUDGET]


def _recorded(doc):
    """Use the recorded revision of active skills. Custom texts require current approval."""
    saved=(doc.get("visual_direction") or {}).get("skill_versions") or []
    if not isinstance(saved,list) or not saved:
        return []
    with _LOCK:
        base,state=_base(),_state()
        active={i["id"]:i for i in _book(base,state)["items"] if i["enabled"]}
        def matched(ref):
            if not isinstance(ref,dict) or not isinstance(ref.get("id"),str):
                return
            key,n=ref["id"],ref.get("version")
            row=active.get(key)
            if not row or type(n) is not int or not 1<=n<=row["version"]:
                return
            if n==row["version"]:
                return row
            if row["custom"]:
                return
            if n==1:
                return base[key]
            return state[key]["versions"][n-2]
        return list(filter(None,(matched(x) for x in saved[:40])))


def checklist(doc):
    return {item["title"]:sections(item["body"])["验收"] for item in _recorded(doc)
            if "验收" in sections(item["body"])}


def review_notes(doc):
    return prompt(_recorded(doc),"review")
