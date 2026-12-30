"""OneDraft · 项目级悬浮 Agent 引擎。

能力：
- 读取当前项目的完整上下文（project.json、script.json、broll.json、raw 素材列表、可用版式、当前选中时间线块）；
- 复用 workbench/ai.py 多模型配置，支持前端实时切换 provider；
- 输出自然语言回复 + 结构化变更提案（ops），前端以 Diff 卡片展示；
- 用户确认后原子执行变更，并自动保存快照支持一键撤销（undo）。
"""
import copy, json, re, time
from pathlib import Path

import ai
import od_paths as OP
import pipeline as P
import project_controls as controls

MAX_HISTORY = 40
MAX_UNDO = 15


def _hist_path(pid):
    return P.W(pid) / "agent_history.json"


def _load_hist(pid):
    d = P.jload(_hist_path(pid), {})
    if not isinstance(d, dict):
        d = {}
    d.setdefault("messages", [])
    d.setdefault("snapshots", {})
    return d


def _save_hist(pid, d):
    d["messages"] = (d.get("messages") or [])[-MAX_HISTORY:]
    snaps = d.get("snapshots") or {}
    if len(snaps) > MAX_UNDO:
        keys = list(snaps.keys())[-MAX_UNDO:]
        d["snapshots"] = {k: snaps[k] for k in keys}
    P.W(pid).mkdir(parents=True, exist_ok=True)
    P.jsave(_hist_path(pid), d)


def history(pid):
    d = _load_hist(pid)
    return {"ok": True, "messages": d.get("messages") or []}


def clear_history(pid):
    d = _load_hist(pid)
    d["messages"] = []
    _save_hist(pid, d)
    return {"ok": True, "messages": []}


def _available_layouts():
    cat = (OP.layout_catalog() or {})
    out = []
    for x in cat.get("layouts") or []:
        name = x.get("name")
        if name:
            out.append(f"{name}({x.get('label', '')})")
    return out


def _build_context(pid, sel_block=None, sel_blocks=None):
    p = P.load(pid)
    sc = P._script(pid, p) or {}
    broll = P.jload(P.W(pid) / "broll.json", {}) or {}
    raw_dir = P.pdir(pid) / "raw"
    raw_files = sorted(
        f.name for f in raw_dir.iterdir()
        if f.is_file() and not f.name.startswith(".")
    ) if raw_dir.exists() else []

    lines_summary = []
    for ln in (sc.get("lines") or [])[:120]:
        lid = ln.get("id", "")
        vis = ln.get("visual") or {"type": "aroll"}
        br = broll.get(lid) or {}
        item = {
            "id": lid,
            "text": (ln.get("text") or "")[:140],
            "visual_type": vis.get("type", "aroll"),
        }
        if vis.get("type") == "layout":
            item["layout"] = vis.get("layout", "")
        if vis.get("type") == "broll":
            item["broll_query"] = vis.get("zh") or vis.get("query") or ""
        if br.get("local"):
            item["broll_local"] = br["local"]
        elif br.get("pick"):
            item["broll_pick"] = (br["pick"] or {}).get("site", "素材站")
        elif br.get("motion"):
            item["broll_motion"] = True
        if br.get("off"):
            item["broll_off"] = True
        for key in ("keywords","marks","sticker","chapter"):
            if ln.get(key):
                item[key]=ln[key]
        if vis.get("title"):
            item["title"]=vis["title"]
        if ln.get("camera"):
            item["camera"] = ln["camera"]
        if ln.get("sfx"):
            item["sfx"] = ln["sfx"]
        if ln.get("aroll_fx"):
            item["aroll_fx"] = ln["aroll_fx"]
        if ln.get("transition"):
            item["transition"] = ln["transition"]
        lines_summary.append(item)

    import edit_accents
    import drafts
    bi_v = P.bilingual_view(pid, p)
    ctx = {
        "project": {
            "id": pid,
            "title": p.get("title", ""),
            "aspect": p.get("aspect", "9x16"),
            "style": p.get("style", ""),
            "mode": p.get("mode", ""),
            "has_script": bool(sc),
            "editor": controls.context(P,pid,p,sc),
            "bilingual": {
                "enabled": bi_v.get("enabled", False),
                "lang": bi_v.get("lang", "English"),
                "order": bi_v.get("order", "main_top"),
                "translated_count": len(bi_v.get("items") or []),
                "stale_count": bi_v.get("stale_count", 0),
            },
        },
        "selected_block": sel_block or None,
        "selected_blocks": sel_blocks or [],
        "raw_files": raw_files[:40],
        "available_layouts": _available_layouts(),
        "lines": lines_summary,
        "available_transitions": list(edit_accents.TRANSITIONS),
        "available_aroll_fx": [*edit_accents.LOCAL,*[x["title"] for x in drafts.downloaded_assets("人物特效") if not x["vip"]]]
                              if p.get("mode","talking")=="talking" else [],
    }
    if P.TP.active(sc):
        from track_motion import capabilities
        used = {s.get("layout") for s in sc.get("motion_shots",[])}
        modes = {l["name"]:(l.get("capabilities") or capabilities(l))["modes"]
                 for l in P.TE.catalog(P).get("layouts",[]) if l.get("name") in used}
        return {**ctx, "independent_tracks":P.TP.lanes(sc), "motion_modes":modes,
                "editing_rules":"独立轨道用 id 和 to 表示起止句。已有跨句镜头请指定完整范围及 clip_id。"
                                "素材用 broll_local、broll_add、broll_remove，动效用 set_layout，不使用 broll_ai_image。"}
    return ctx


SYSTEM_PROMPT = """你是 OneDraft 视频剪辑工作台的项目级导演 Agent。用户正在项目页里边看预览和时间线边与你对话，希望你能“指哪打哪”地修改当前视频项目。

你必须严格返回一个 JSON 对象，格式如下：
{
  "reply": "简洁、直接、有导演感的中文回复（说明分析结论或你拟执行的修改）",
  "ops": [
    {
      "op": "操作名",
      "id": "句号，如 L1（项目级操作可省略）",
      "summary": "给用户看的一句话中文变更摘要（简短清晰）",
      ...其他该操作所需参数
    }
  ]
}

支持的操作（op）与精确参数：
1. set_camera：设置或清除 A-Roll 运镜
   - id: 句号（如 "L2"）
   - value: "punch_in"（切近放大 1.15x） | "push_in"（缓推放大 1.12x） | "pull_out"（缓拉远） | ""（清除运镜）
2. set_line_text：修改导演稿中的口播文案。单改字幕使用 set_caption
   - id: 句号
   - text: 修改后的新文案
3. set_sfx：添加或删除音效
   - id: 句号
   - act: "set" | "delete"
   - name: 音效名称（如 "叮"、"划过"、"重音"）
4. set_aroll_fx：设置或清除出镜画面特效
   - id: 句号
   - value: 从 available_aroll_fx 选取，只用于全屏口播，或 "" 清除
5. set_transition：设置或清除转场
   - id: 句号
   - value: 从 available_transitions 选取，或 "" 清除
6. broll_add：把某句设为 B-Roll 素材画面
   - id: 句号
   - query: 想要的画面描述（中文或英文）
7. broll_remove：把某句从 B-Roll 改回口播画面（A-Roll）
   - id: 句号
8. broll_local：把 raw_files 中已有的本地视频或图片绑定到某句 B-Roll
   - id: 句号
   - file: 必须精确匹配 raw_files 里的文件名
9. broll_ai_image：调用 AI 生图 API 为某句生成一张新配图并绑定为 B-Roll
   - id: 句号
   - prompt: 60-120字中文生图提示词（描写画面主体、环境、构图、光线、质感，不要堆砌文字）
   - style: 可选风格（如 "电影写实质感"、"极简编辑插画"）
10. set_layout：给某句设置或移除 Motion 版式
   - id: 句号
   - act: "save" | "remove"
   - layout: 版式名（act=="save" 时必填，须来自 available_layouts）
   - data: 版式所需字段 dict（可选；data.bg 可设 "transparent" 透明叠加口播 / "paper" 或 "white" 实底）
   - 独立轨道的实底配口播小窗，分别用 mode=full 的 set_layout 和 set_presenter，旧稿的单句布局可用 pip=true。
11. polish_captions：对全片字幕执行一次 AI 精修（只修错字不改时间戳）
12. update_project：修改项目级参数
   - style / aspect / title / motion_transparent（布尔值，口播动效默认透明叠加或实底缩小屏）/ look（外观预设名）/ bgm（背景音乐名，空字符串关闭）/ bgm_volume（0~1 浮点）/ pip_on_broll（布尔值，B-roll 时口播是否画中画）
13. trigger_recut：触发重新剪辑/渲染（仅在用户明确要求重新剪辑或重新渲染时使用）
   - stages: 例如 ["layouts", "broll", "timeline", "preview"]
14. create_project：新建一个独立的视频项目（不影响当前项目）
   - title: 新项目标题（必填；若用户未给出标题，不要编造，在 reply 中追问并令 ops=[]）
   - aspect: "9x16"（竖版，默认） | "16x9"（横版）
   - mode: "talking"（口播，默认） | "tts"（配音+素材） | "screencast"（纯录屏）
   - style: 可选风格包名
15. create_draft：在草稿箱新建一条选题草稿
   - topic: 选题标题（必填；若用户未给出选题，不要编造，在 reply 中追问并令 ops=[]）
   - aspect: "9x16"（竖版，默认） | "16x9"（横版）
   - note: 可选备注或大纲思路
16. bilingual_captions：开启/关闭双语字幕、切换翻译目标语言或触发 AI 翻译/同步
   - enabled: true | false（可选）
   - lang: 目标语言（如 "English"、"日本語"、"한국어"、"繁體中文"、"Español" 或其他语言名）
   - act: "translate"（全量翻译） | "sync"（增量同步未译或已改句子） | "config"（仅改开关或样式/顺序，不调用 AI 翻译）
   - order: "main_top"（主上译下） | "bi_top"（译上主下）（可选）
17. push_jianying：把当前项目一键导出/推送到剪映草稿（仅在用户明确要求导出剪映时使用）
18. craft_custom_html_motion：不受现有素材库版式限制，让 AI 自由编写独立 HTML + CSS + GSAP/SVG 动画并渲染应用到指定句子（支持单句或批量多句）
   - id: 单个句号（如 "L3"），与 ids 二选一
   - ids: 多个句号数组（如 ["L3", "L4", "L5"]），批量为多句分别生成定制 HTML 动效
   - prompt: 画面创意、动画节奏、视觉元素或配色要求
   - apply: 是否渲染完成后直接采纳落地（默认 true）

规则：
- 如果用户只是提问、咨询或讨论（不需要改项目），ops 返回空数组 []。
- 如果用户说了“这句”、“当前句”、“这里”，优先指向 selected_block.id；若未选中则根据上下文判断或在 reply 中说明。
- 如果上下文中 selected_blocks 包含多个模块（用户已在时间线上框选/多选），且用户说了“这些”、“选中的”、“批量”、“全部”，请对 selected_blocks 中所有对应的句子/模块批量生成变更 ops（生成自由 HTML 动效可直接用 craft_custom_html_motion 的 ids 数组）。
- 每次尽量精准、克制，不要改动用户没提到的无关句子。
- 只输出合法 JSON，不要输出 markdown 代码块之外的闲话。"""


def chat(pid, body):
    body = body or {}
    msg = (body.get("message") or "").strip()
    if not msg:
        raise ValueError("先输入你想让 Agent 做什么")
    provider = (body.get("provider") or "").strip() or None
    sel_block = body.get("sel_block") or None
    sel_blocks = body.get("sel_blocks") if isinstance(body.get("sel_blocks"), list) else []

    revision = P.TE._digest(_snapshot_project(pid))
    ctx = _build_context(pid, sel_block=sel_block, sel_blocks=sel_blocks)
    hist = _load_hist(pid)

    # 拼装多轮上下文（最近 6 条对话）
    recent = []
    for m in (hist.get("messages") or [])[-6:]:
        role = m.get("role")
        if role == "user":
            recent.append({"role": "user", "content": m.get("text", "")})
        elif role == "agent":
            summary = m.get("text", "")
            if m.get("ops"):
                ops_desc = "；".join(o.get("summary", o.get("op", "")) for o in m["ops"])
                summary += f"\n[已提议操作：{ops_desc}]"
            recent.append({"role": "assistant", "content": summary})

    ctx_json = json.dumps(ctx, ensure_ascii=False)
    user_payload = (
        f"【当前项目实时状态】\n{ctx_json}\n\n"
        f"【用户指令】\n{msg}"
    )

    messages = [{"role": "system", "content": SYSTEM_PROMPT+controls.PROMPT}] + recent + [
        {"role": "user", "content": user_payload}
    ]

    res = ai.chat_json_msgs("project_agent", messages, provider=provider, temperature=0.35)
    if not isinstance(res, dict):
        raise ValueError("模型返回格式异常，请重试")

    reply = (res.get("reply") or "").strip() or "已整理好修改建议，请确认是否应用到时间线："
    raw_ops = res.get("ops") if isinstance(res.get("ops"), list) else []
    ops = []
    for o in raw_ops:
        if isinstance(o, dict) and o.get("op"):
            o = dict(o)
            if not o.get("summary"):
                o["summary"] = f"{o.get('id', '项目')} · {o.get('op')}"
            ops.append(o)

    now = int(time.time() * 1000)
    u_entry = {
        "id": f"u_{now}",
        "role": "user",
        "text": msg,
        "sel_block": sel_block,
        "at": time.strftime("%H:%M"),
    }
    a_entry = {
        "editor_revision":revision,
        "id": f"a_{now + 1}",
        "role": "agent",
        "text": reply,
        "ops": ops,
        "applied": False,
        "undone": False,
        "provider": provider or "",
        "at": time.strftime("%H:%M"),
    }
    hist["messages"].append(u_entry)
    hist["messages"].append(a_entry)
    _save_hist(pid, hist)
    return {"ok": True, "user_msg": u_entry, "agent_msg": a_entry}


def _snapshot_project(pid):
    p = P.load(pid)
    sc_rel = p.get("script") or ""
    sc_path = P.pdir(pid) / sc_rel if sc_rel else None
    w = P.W(pid)
    br_path = w / "broll.json"
    cap_path = w / "captions.json"
    bi_path = w / "captions_bi.json"
    return {
        "project": copy.deepcopy(p),
        "script_rel": sc_rel,
        "script": P.jload(sc_path) if (sc_path and sc_path.exists()) else None,
        "broll": P.jload(br_path) if br_path.exists() else None,
        "captions": P.jload(cap_path) if cap_path.exists() else None,
        "captions_bi": P.jload(bi_path) if bi_path.exists() else None,
    }


def _restore_snapshot(pid, snap):
    if not isinstance(snap, dict):
        raise ValueError("找不到可撤销的快照")
    if snap.get("project") is not None:
        P.save(pid, snap["project"])
    sc_rel = snap.get("script_rel") or ""
    if sc_rel and snap.get("script") is not None:
        P.jsave(P.pdir(pid) / sc_rel, snap["script"])
    if snap.get("linked_script"):
        import text_effects
        linked=text_effects._source(P,snap["project"])
        if linked:
            P.TE._atomic(linked,snap["linked_script"])
    w = P.W(pid)
    for fn, key in (("broll.json", "broll"), ("captions.json", "captions"), ("captions_bi.json", "captions_bi")):
        if key not in snap:
            continue
        fp = w / fn
        if snap.get(key) is not None:
            P.jsave(fp, snap[key])
        elif fp.exists():
            try:
                fp.unlink()
            except Exception:
                pass


def _exec_single_op(pid, o):
    op = (o.get("op") or "").strip()
    lid = (o.get("id") or "").strip()

    if op in controls.LOCAL and (op!="set_layout" or o.get("clip_id") or "mode" in o or P.TP.active(P._script(pid,P.load(pid)))):
        return controls.execute(P,pid,o)
    if op == "set_camera":
        val = (o.get("value") or "").strip()
        P.line_fx_act(pid, {"id": lid, "kind": "camera", "act": "set" if val else "delete", "name": val})
        return f"{lid} 运镜已更新为 {val or '无'}"

    if op == "set_line_text":
        p = P.load(pid)
        if not p.get("script"):
            raise ValueError("这个项目没有导演稿")
        sf = P.pdir(pid) / p["script"]
        sc = P.jload(sf) or {}
        ln = next((x for x in sc.get("lines", []) if x.get("id") == lid), None)
        if not ln:
            raise ValueError(f"找不到句子 {lid}")
        new_txt = (o.get("text") or "").strip()
        if not new_txt:
            raise ValueError("新文案不能为空")
        ln["text"] = new_txt
        P.jsave(sf, sc)
        try:
            df = P.draft_script(pid, p)
            if df:
                dsc = P.jload(df)
                if dsc and isinstance(dsc.get("lines"), list):
                    dln = next((x for x in dsc["lines"] if x.get("id") == lid), None)
                    if dln:
                        dln["text"] = new_txt
                        P.jsave(df, dsc)
        except Exception:
            pass
        return f"{lid} 文案已更新"

    if op == "set_sfx":
        act = (o.get("act") or "set").strip()
        name = (o.get("name") or "").strip()
        P.line_fx_act(pid, {"id": lid, "kind": "sfx", "act": act, "name": name})
        return f"{lid} 音效已{'删除' if act == 'delete' else '更新'}"

    if op == "set_aroll_fx":
        val = (o.get("value") or "").strip()
        P.line_fx_act(pid, {"id": lid, "kind": "aroll_fx", "act": "set" if val else "delete", "name": val})
        return f"{lid} 出镜特效已更新"

    if op == "set_transition":
        val = (o.get("value") or "").strip()
        P.line_fx_act(pid, {"id": lid, "kind": "transition", "act": "set" if val else "delete", "name": val})
        return f"{lid} 转场已更新"

    if op in ("broll_add","broll_remove","broll_local","broll_ai_image","set_layout"):
        script = P._script(pid,P.load(pid)) or {}
        if P.TP.active(script):
            from assistant_tracks import edit
            return edit(P,pid,o)

    if op == "broll_add":
        P.broll_act(pid, {"id": lid, "act": "add", "query": o.get("query") or ""})
        return f"{lid} 已切换为 B-Roll 素材句"

    if op == "broll_remove":
        P.broll_act(pid, {"id": lid, "act": "remove"})
        return f"{lid} 已恢复为口播画面"

    if op == "broll_local":
        fn = (o.get("file") or "").strip()
        # 确保该句处于 broll 模式
        p = P.load(pid)
        sc = P._script(pid, p) or {}
        ln = next((x for x in sc.get("lines", []) if x.get("id") == lid), None)
        if ln and (ln.get("visual") or {}).get("type") != "broll":
            P.broll_act(pid, {"id": lid, "act": "add", "query": ln.get("text", "")})
        P.broll_act(pid, {"id": lid, "act": "local", "file": fn})
        return f"{lid} 已绑定本地素材 {fn}"

    if op == "broll_ai_image":
        p = P.load(pid)
        sc = P._script(pid, p) or {}
        ln = next((x for x in sc.get("lines", []) if x.get("id") == lid), None)
        if ln and (ln.get("visual") or {}).get("type") != "broll":
            P.broll_act(pid, {"id": lid, "act": "add", "query": o.get("prompt") or ln.get("text", "")})
        P.broll_act(pid, {
            "id": lid,
            "act": "ai_image",
            "prompt": o.get("prompt") or "",
            "style": o.get("style") or "",
            "aspect": o.get("aspect") or p.get("aspect", "9x16"),
        })
        return f"{lid} 已生成并绑定 AI 配图"

    if op == "set_layout":
        act = (o.get("act") or "save").strip()
        payload = {"id": lid, "act": act}
        if act == "save":
            payload["layout"] = (o.get("layout") or "").strip()
            if isinstance(o.get("data"), dict):
                payload["data"] = o["data"]
            if o.get("pip") is True:
                payload["pip"] = True
            if "overlay" in o and o.get("overlay") is not None:
                payload["overlay"] = bool(o.get("overlay"))
        P.line_layout_act(pid, payload)
        return f"{lid} 版式已更新"

    if op == "polish_captions":
        P.captions_polish(pid)
        return "全片字幕已完成 AI 精修"

    if op == "trigger_recut":
        stages = o.get("stages") or ["layouts", "broll", "timeline", "preview"]
        ok = P.run(pid, stages)
        return "已触发增量重剪" if ok else "项目正在运行中，请稍候"

    if op == "push_jianying":
        ok = P.run(pid, ["push"])
        return "已启动导出到剪映任务" if ok else "项目正在运行中，请稍候"

    if op == "create_project":
        title = (o.get("title") or "").strip()
        if not title:
            raise ValueError("新项目标题不能为空")
        aspect = (o.get("aspect") or "9x16").strip()
        if aspect not in ("9x16", "16x9"):
            aspect = "9x16"
        mode = (o.get("mode") or "talking").strip()
        if mode not in ("talking", "tts", "screencast", "rework"):
            mode = "talking"
        style = (o.get("style") or "").strip()
        new_pid = P.create(title, aspect=aspect, style=style, script_src=None, mode=mode)
        return {"text": f"已新建项目：{title}", "link": {"kind": "project", "id": new_pid, "label": f"打开项目：{title}"}}

    if op == "create_draft":
        import drafts as D
        topic = (o.get("topic") or o.get("title") or "").strip()
        if not topic:
            raise ValueError("新草稿选题不能为空")
        aspect = (o.get("aspect") or "9x16").strip()
        if aspect not in ("9x16", "16x9"):
            aspect = "9x16"
        note = (o.get("note") or "").strip()
        res = D.new_topic({"topic": topic, "aspect": aspect, "note": note})
        new_cid = res.get("id", "")
        return {"text": f"已新建草稿：{topic}", "link": {"kind": "draft", "id": new_cid, "label": f"打开草稿：{topic}"}}

    if op == "bilingual_captions":
        payload = {"act": (o.get("act") or "translate").strip()}
        if "enabled" in o and o.get("enabled") is not None:
            payload["enabled"] = bool(o.get("enabled"))
        if o.get("lang"):
            payload["lang"] = str(o.get("lang")).strip()
        if o.get("order") in ("main_top", "bi_top"):
            payload["order"] = o["order"]
        res = P.captions_bilingual_act(pid, payload)
        lang_lbl = res.get("lang", "English")
        if payload["act"] == "config":
            return f"双语字幕设置已更新（{'开启' if res.get('enabled') else '关闭'} · {lang_lbl}）"
        return f"双语字幕（{lang_lbl}）已完成，共 {len(res.get('items') or [])} 条"

    if op == "craft_custom_html_motion":
        ids = o.get("ids") if isinstance(o.get("ids"), list) else ([o.get("id")] if o.get("id") else [])
        ids = [str(x).strip() for x in ids if str(x).strip()]
        if not ids:
            raise ValueError("缺少句号 id 或 ids")
        prompt = (o.get("prompt") or "").strip()
        do_apply = o.get("apply", True) is not False
        p = P.load(pid)
        sc = P._script(pid, p) or {}
        by_id = {ln.get("id"): ln for ln in (sc.get("lines") or [])}
        done_ids = []
        for lid in ids:
            ln = by_id.get(lid)
            if not ln:
                raise ValueError(f"找不到句子 {lid}")
            if ((ln.get("visual") or {}).get("type") or "aroll") != "broll":
                P.broll_act(pid, {"id": lid, "act": "add", "query": ""})
            P.motion_craft(pid, {"id": lid, "mode": "custom_html", "prompt": prompt})
            if do_apply:
                P.motion_craft(pid, {"id": lid, "apply": True})
            done_ids.append(lid)
        return f"已为 {'、'.join(done_ids)} 生成{'并采纳' if do_apply else '预览'} AI 自由 HTML 动效"

    raise ValueError(f"不支持的 Agent 操作：{op}")


def apply_ops(pid, body):
    body = body or {}
    msg_id = (body.get("msg_id") or "").strip()
    hist = _load_hist(pid)
    msg = next((m for m in hist["messages"] if m.get("id") == msg_id), None)
    ops = body.get("ops") if isinstance(body.get("ops"), list) else (msg.get("ops") if msg else None)
    if not ops:
        raise ValueError("没有可执行的变更项")

    if P.status(pid).get("running"):
        raise ValueError("请等本轮剪辑结束后再应用修改")
    local = all(isinstance(item,dict) and item.get("op") in controls.LOCAL for item in ops)
    snap = _snapshot_project(pid)
    if local and msg and msg.get("editor_revision") and msg["editor_revision"]!=P.TE._digest(snap):
        raise ValueError("项目在提议后有变化，请按当前时间线重新提问")
    if any(item.get("op")=="remove_keyword" or (item.get("op")=="text_fx" and item.get("track")=="kw") for item in ops):
        import text_effects
        linked=text_effects._source(P,snap["project"])
        if linked:
            snap={**snap,"linked_script":P.jload(linked,None)}
    results = []
    links = []
    errors = []
    for o in ops:
        try:
            r = _exec_single_op(pid, o)
            if isinstance(r, dict):
                if r.get("text"):
                    results.append(r["text"])
                if r.get("link"):
                    links.append(r["link"])
            else:
                results.append(r)
        except Exception as ex:
            errors.append(f"{o.get('summary') or o.get('op')}：{ex}")

    if local and errors and results:
        _restore_snapshot(pid,snap)
        P.delivery.invalidate(P,pid)
        raise ValueError("本组调整已撤回，请检查参数。" + "、".join(errors))
    if not results and errors:
        raise ValueError("执行失败：" + "；".join(errors))

    undo_id = f"snap_{int(time.time() * 1000)}"
    if local:
        snap={**snap,"after_revision":P.TE._digest(_snapshot_project(pid))}
        if snap.get("linked_script"):
            snap={**snap,"linked_revision":P.TE._digest(P.jload(linked,None))}
    hist["snapshots"][undo_id] = snap
    if msg:
        msg["applied"] = True
        msg["undone"] = False
        msg["undo_id"] = undo_id
        msg["results"] = results
        msg["links"] = links
        msg["errors"] = errors
    _save_hist(pid, hist)
    return {
        "ok": True,
        "undo_id": undo_id,
        "results": results,
        "links": links,
        "errors": errors,
        "messages": hist["messages"],
    }


def undo(pid, body):
    body = body or {}
    msg_id = (body.get("msg_id") or "").strip()
    hist = _load_hist(pid)
    msg = next((m for m in hist["messages"] if m.get("id") == msg_id), None)
    undo_id = (body.get("undo_id") or (msg.get("undo_id") if msg else "") or "").strip()
    snap = (hist.get("snapshots") or {}).get(undo_id)
    if not snap:
        raise ValueError("没有找到可撤销的历史快照")
    if P.status(pid).get("running"):
        raise ValueError("请等本轮剪辑结束后再撤销")
    if snap.get("after_revision") and snap["after_revision"]!=P.TE._digest(_snapshot_project(pid)):
        raise ValueError("项目在本次调整后已改动，撤销会覆盖后续编辑")
    if snap.get("linked_revision"):
        import text_effects
        linked=text_effects._source(P,snap["project"])
        if not linked or snap["linked_revision"]!=P.TE._digest(P.jload(linked,None)):
            raise ValueError("关联导演稿已有新修改，已保留后续编辑")
    _restore_snapshot(pid, snap)
    P.delivery.invalidate(P,pid)
    if msg:
        msg["applied"] = False
        msg["undone"] = True
    _save_hist(pid, hist)
    return {"ok": True, "messages": hist["messages"]}
# =========================================================
# 统一多页面作用域（project / draft / home）
# =========================================================

def _scope_hist_path(scope, target_id=""):
    scope = (scope or "project").strip()
    tid = (target_id or "").strip()
    if scope == "project" and tid:
        return _hist_path(tid)
    if scope == "draft" and tid:
        return OP.SCRIPTS / tid / "agent_history.json"
    work_dir = OP.WORK
    work_dir.mkdir(parents=True, exist_ok=True)
    if scope == "draft":
        return work_dir / "agent_history_drafts.json"
    if scope == "review":
        return work_dir / "agent_history_review.json"
    if scope == "collect":
        return work_dir / "agent_history_collect.json"
    return work_dir / "agent_history_home.json"


def _load_hist_scoped(scope, target_id=""):
    d = P.jload(_scope_hist_path(scope, target_id), {})
    if not isinstance(d, dict):
        d = {}
    d.setdefault("messages", [])
    d.setdefault("snapshots", {})
    return d


def _save_hist_scoped(scope, target_id, d):
    d["messages"] = (d.get("messages") or [])[-MAX_HISTORY:]
    snaps = d.get("snapshots") or {}
    if len(snaps) > MAX_UNDO:
        keys = list(snaps.keys())[-MAX_UNDO:]
        d["snapshots"] = {k: snaps[k] for k in keys}
    hp = _scope_hist_path(scope, target_id)
    hp.parent.mkdir(parents=True, exist_ok=True)
    P.jsave(hp, d)


def history_scoped(scope, target_id=""):
    if scope == "project" and target_id:
        return history(target_id)
    d = _load_hist_scoped(scope, target_id)
    return {"ok": True, "messages": d.get("messages") or []}


def clear_history_scoped(scope, target_id=""):
    if scope == "project" and target_id:
        return clear_history(target_id)
    d = _load_hist_scoped(scope, target_id)
    d["messages"] = []
    _save_hist_scoped(scope, target_id, d)
    return {"ok": True, "messages": []}


def _build_draft_context(cid, sel_block=None, page_meta=None):
    import drafts as D
    import writer as WR
    page_meta = page_meta or {}
    if not cid:
        dl = D.list_drafts() or {}
        cards = dl.get("cards") if isinstance(dl, dict) else (dl if isinstance(dl, list) else [])
        active_cards = [x for x in cards if isinstance(x, dict) and not x.get("archived")]
        brief = [{
            "id": x.get("id", ""),
            "topic": x.get("topic") or x.get("title") or "",
            "stage": x.get("stage", ""),
            "aspect": x.get("aspect", ""),
            "voice_state": x.get("voice_state", ""),
            "has_director": bool(x.get("has_script")),
            "has_publish": bool(x.get("publish")),
        } for x in active_cards[:25]]
        return {
            "scope": "draft_list",
            "drafts_count": len(active_cards),
            "recent_drafts": brief,
        }

    st = WR.state(cid)
    meta = st.get("meta") or {}
    v = st.get("voice") or {}
    dd = st.get("director") or {}
    v_lines = [{
        "id": l.get("id", ""),
        "role": l.get("role", ""),
        "text": (l.get("text") or "")[:180],
        "marks": l.get("marks") or [],
    } for l in (v.get("lines") or [])[:120]]
    d_lines = [{
        "id": l.get("id", ""),
        "type": l.get("type", "aroll"),
        "layout": l.get("layout", ""),
        "camera": l.get("camera", ""),
        "sfx": l.get("sfx", ""),
        "visual": (l.get("visual") or l.get("broll") or "")[:120] if isinstance(l.get("visual") or l.get("broll"), str) else "",
        "bg": (l.get("data") or {}).get("bg", "") if isinstance(l.get("data"), dict) else "",
        "pip": bool(l.get("pip")),
        "text": (l.get("text") or "")[:120],
    } for l in (dd.get("lines") or [])[:80]]
    pub_sections = []
    pub_path = OP.SCRIPTS / cid / "发布文案.md"
    if pub_path.exists():
        try:
            parsed_pub = D.parse_publish(pub_path.read_text(encoding="utf-8", errors="ignore")) or []
            for sec in parsed_pub[:6]:
                fields = []
                for fld in (sec.get("fields") or [])[:6]:
                    fields.append({
                        "name": fld.get("name", ""),
                        "value": (fld.get("value") or "")[:400],
                    })
                pub_sections.append({"platform": sec.get("platform", ""), "fields": fields})
        except Exception:
            pass
    sel_ids = (sel_block or {}).get("ids") or []
    return {
        "scope": "draft",
        "draft_id": cid,
        "active_tab": page_meta.get("sub_tab") or "voice",
        "selected_line_ids": sel_ids,
        "meta": {
            "topic": meta.get("topic", ""),
            "note": (meta.get("note") or "")[:400],
            "aspect": meta.get("aspect", "9x16"),
            "platform": meta.get("platform") or [],
        },
        "voice": {
            "exists": bool(v),
            "confirmed": bool(v.get("confirmed_at")),
            "title_options": [(t.get("text") if isinstance(t, dict) else str(t)) for t in (v.get("title_options") or [])[:6]],
            "chapters": v.get("chapters") or [],
            "lines": v_lines,
        },
        "director": {
            "exists": bool(dd),
            "line_count": len(dd.get("lines") or []),
            "lines": d_lines[:60],
        },
        "has_publish": bool(st.get("has_publish")) or bool(pub_sections),
        "publish": pub_sections,
        "available_layouts": _available_layouts()[:60],
    }


def _build_home_context():
    import flows as FLW
    import drafts as D
    bd = FLW.board(15) or {}
    rows = [{
        "title": r.get("title", ""),
        "cid": r.get("cid", ""),
        "pid": r.get("pid", ""),
        "label": r.get("label", ""),
        "voice": r.get("voice", ""),
        "director": r.get("director", ""),
        "material": r.get("material", ""),
        "publish": r.get("publish", ""),
    } for r in (bd.get("rows") or [])[:15]]
    fs = FLW.list_flows() or []
    active_flows = [{
        "id": f.get("id", ""),
        "name": f.get("name", ""),
        "title": f.get("title", ""),
        "status": f.get("status", ""),
        "cid": f.get("cid", ""),
        "pid": f.get("pid", ""),
    } for f in fs[:10]]
    dl = D.list_drafts() or {}
    cards = dl.get("cards") if isinstance(dl, dict) else (dl if isinstance(dl, list) else [])
    active_drafts = [x for x in cards if isinstance(x, dict) and not x.get("archived")]
    return {
        "scope": "home",
        "board_total": bd.get("total", len(rows)),
        "video_board": rows,
        "recent_flows": active_flows,
        "drafts_total": len(active_drafts),
    }


DRAFT_SYSTEM_PROMPT = """你是 OneDraft 视频工作台的草稿写作 Agent。用户正在草稿页（或草稿编辑器）里与你对话，希望你能直接读取并修改当前草稿内容。

你必须严格返回一个 JSON 对象，格式如下：
{
  "reply": "简洁、直接、有编辑感的中文回复（说明分析结论或你拟执行的修改）",
  "ops": [
    {
      "op": "操作名",
      "summary": "给用户看的一句话中文变更摘要（简短清晰）",
      ...其他该操作所需参数
    }
  ]
}

支持的操作（op）与精确参数：
1. draft_edit_lines：直接修改当前草稿口播稿中的一句或多句文案
   - changes: [{"id": "L1", "after": "修改后的新句子"}, ...]
2. draft_insert_line：在某句后面插入一句新口播
   - after_id: 句号（如 "L2"）
   - text: 新句子文案
   - role: 可选（hook / pain / concept / point / demo / pitfall / summary / cta）
3. draft_delete_lines：删除指定句子
   - ids: ["L3", ...]
4. draft_set_titles：更新当前口播稿的备选标题列表（排第一的是主标题）
   - titles: ["主标题", "备选标题2", "备选标题3"]
5. draft_set_meta：修改草稿选题、备注或画幅
   - topic / note / aspect（"9x16" 或 "16x9"）
6. draft_edit_director：修改导演稿（script.json）中某一句或多句的画面/动效版式/运镜/音效/背景透明设置
   - changes: [{"id": "L1", "layout": "版式名（空字符串清除）", "camera": "运镜名", "sfx": "音效名", "visual": "画面描述", "bg": "transparent|paper", "pip": false, "text": "可选新文案"}, ...]
7. draft_save_publish：修改发布文案（发布文案.md）中某个平台的指定字段
   - section: 平台名（必须匹配 publish[].platform，如 "小红书"、"抖音"、"B站"、"视频号"）
   - field: 字段名（必须匹配 publish[].fields[].name，如 "标题"、"正文"、"简介"、"标签"）
   - value: 修改后的新文本内容
8. draft_trigger_ai：触发草稿页后台 AI 生成任务
   - act: "voice"（整篇重写口播稿） | "director"（生成/重写导演稿） | "titles"（重起标题） | "publish"（生成发布文案） | "cover"（生成封面）
7. create_draft：新建一条全新的选题草稿
   - topic: 新选题标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - note: 可选备注
8. create_project：新建一个独立的视频项目
   - title: 新项目标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - mode: "talking" | "tts" | "screencast"

规则：
- 如果用户在草稿编辑器里选中了句子（selected_line_ids 非空），并且说了“这段”“这几句”“选中的”，只改 selected_line_ids 里的句子。
- 如果用户只是咨询、讨论或要建议，ops 返回空数组 []。
- 修改口播句子时，直接给出改好后的完整句子放进 draft_edit_lines.changes，让用户一键确认生效。
- 只输出合法 JSON，不要输出 markdown 代码块之外的闲话。"""


HOME_SYSTEM_PROMPT = """你是 OneDraft 视频工作台的首页总控 Agent。用户正在首页浏览视频进度看板和 AI 任务，希望你能读取当前首页状态、解答进度问题，或帮 TA 快速新建草稿/项目。

你必须严格返回一个 JSON 对象，格式如下：
{
  "reply": "简洁、直接、有条理的中文回复",
  "ops": [
    {
      "op": "操作名",
      "summary": "给用户看的一句话中文变更摘要（简短清晰）",
      ...其他该操作所需参数
    }
  ]
}

支持的操作（op）与精确参数：
1. create_project：新建一个独立的视频项目
   - title: 新项目标题（必填；若用户未给出标题则在 reply 中追问并令 ops=[]）
   - aspect: "9x16"（默认） | "16x9"
   - mode: "talking"（口播，默认） | "tts"（配音+素材） | "screencast"（纯录屏）
   - style: 可选风格包名
2. home_start_flow：在首页启动一条 AI 写稿/复刻流水线（自动新建草稿并依次写口播稿、导演稿、发布文案）——【创建草稿/选题的默认操作】
   - text: 用户的完整选题描述、要求或对标链接（必填；若用户未给出选题则在 reply 中追问并令 ops=[]）
   - aspect: "9x16"（默认） | "16x9"
   - record_mode: "talking"（默认） | "tts" | "screencast"
3. create_draft：仅新建一条空白选题草稿（不触发 AI 写稿流水线）——【仅在用户明确要求「不走流水线 / 只建空草稿 / 先记选题不写稿」时使用】
   - topic: 选题标题（必填；若用户未给出选题则在 reply 中追问并令 ops=[]）
   - aspect: "9x16"（默认） | "16x9"
   - note: 可选备注或大纲思路

规则：
- 只要用户要求「创建草稿 / 新建草稿 / 新建选题草稿 / 起个稿 / 写一条视频」，默认一律返回 home_start_flow 走完整写稿流水线（不要用 create_draft）；只有当用户明确指定「不走流水线 / 只建空草稿 / 先存个选题不写稿」时，才用 create_draft。
- 如果用户只是问进度、问今天该先做什么、或者闲聊讨论，直接基于 video_board 和 recent_flows 回答，ops 返回空数组 []。
- 只输出合法 JSON，不要输出 markdown 代码块之外的闲话。"""


_LIB_CATALOG = {
    "opening_patterns": ("opening_patterns.json", "O"),
    "structures": ("structures.json", "S"),
    "title_formulas": ("title_formulas.json", "T"),
    "cover_templates": ("cover_templates.json", "C"),
    "packaging_presets": ("packaging_presets.json", "P"),
    "motion_effects": ("motion_effects.json", "M"),
}


def _build_review_context(page_meta=None):
    import review as RV
    import drafts as D
    page_meta = page_meta or {}
    rv = RV.review() or {}
    rows = []
    for r in (rv.get("rows") or [])[:30]:
        plats = {}
        for pl, info in (r.get("platforms") or {}).items():
            lat = (info or {}).get("latest") or {}
            plats[pl] = {
                "at": lat.get("at", ""),
                "播放": lat.get("播放"),
                "点赞": lat.get("点赞"),
                "收藏": lat.get("收藏"),
                "评论": lat.get("评论"),
                "涨粉": lat.get("涨粉"),
                "完播率": lat.get("完播率"),
                "平均观看时长": lat.get("平均观看时长"),
                "互动率": (info or {}).get("engage"),
            }
        rows.append({
            "cid": r.get("id", ""),
            "topic": r.get("topic", ""),
            "published_at": r.get("published_at", ""),
            "packaging": r.get("packaging", ""),
            "opening": r.get("opening", ""),
            "structure": r.get("structure", ""),
            "platforms": plats,
            "has_ai_review": bool(r.get("ai_review")),
        })
    dl = D.list_drafts() or {}
    cards = dl.get("cards") if isinstance(dl, dict) else (dl if isinstance(dl, list) else [])
    draft_brief = [{
        "cid": x.get("id", ""),
        "topic": x.get("topic") or x.get("title") or "",
        "stage": x.get("stage", ""),
    } for x in cards if isinstance(x, dict) and not x.get("archived")][:40]
    cr = RV.creation(30) or {}
    acc = RV.accounts() or {}
    acc_status = {}
    manual_income = []
    try:
        import accounts as ACC
        acc_status = ACC.status() or {}
        raw_acc = ACC.load() or {}
        manual_income = (raw_acc.get("manual_income") or [])[-20:]
    except Exception:
        pass
    return {
        "scope": "review",
        "sub_tab": page_meta.get("sub_tab") or "video",
        "metrics_allowed": RV.METRICS,
        "tracked_videos": rows,
        "compare_summary": rv.get("compare") or {},
        "creation_30d": {
            "total": (cr.get("summary") or {}).get("total"),
            "published": (cr.get("summary") or {}).get("published"),
        },
        "accounts_count": len(acc.get("accounts") or []) if isinstance(acc, dict) else 0,
        "accounts_summary": (acc.get("accounts") or [])[:10] if isinstance(acc, dict) else [],
        "accounts_bind_status": acc_status.get("platforms") if isinstance(acc_status, dict) else {},
        "manual_income_recent": manual_income,
        "all_active_drafts": draft_brief,
    }


def _find_motion_layout_dir(name):  # 返回合法的 motion/templates/<name> 目录（优先用户自定义目录）
    name = (name or "").strip()
    if not re.match(r"^[a-zA-Z0-9_-]{1,64}$", name):
        return None
    d = OP.template_dir(name)
    if d.is_dir() and (d / "template.html").exists():
        return d
    return None


def _writable_motion_layout_dir(name):  # 应用版不可写包内内置版式，修改前先复制一份到用户自定义目录覆盖
    d = _find_motion_layout_dir(name)
    if not d:
        return None
    if OP.IS_FROZEN:
        cust_root = OP.custom_templates_dir().resolve()
        if cust_root not in d.resolve().parents:
            dst = OP.custom_templates_dir() / d.name
            if not (dst / "template.html").exists():
                import shutil
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(d, dst, dirs_exist_ok=True)
            return dst
    return d


def _refresh_motion_catalog():
    import os, sys
    if OP.IS_FROZEN or not os.access(P.ROOT / "motion" / "catalog", os.W_OK):
        return
    tools_dir = str(P.ROOT / "motion" / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        import layout_catalog
        layout_catalog.main()
    except Exception:
        pass


def _build_collect_context(target_id="", page_meta=None):
    import collect as CL
    page_meta = page_meta or {}
    bd_root = OP.BREAKDOWN
    tid = (target_id or "").strip()
    pkind = (page_meta.get("pinned_kind") or "").strip()
    is_motion_focus = (pkind == "motion_layout") or (page_meta.get("sub_tab") == "library:layouts" and bool(_find_motion_layout_dir(tid)))
    entries = []
    if bd_root.exists():
        max_bd = 5 if is_motion_focus else 35
        for d in sorted(bd_root.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
            if not d.is_dir() or d.name in ("library", "_trash") or d.name.startswith("."):
                continue
            b = P.jload(d / "breakdown.json", {}) or {}
            if not b and not (d / "ai_report.md").exists() and not (d / "meta.json").exists():
                continue
            src = b.get("source") or {}
            entries.append({
                "id": d.name,
                "title": (b.get("title") or {}).get("text") or src.get("title") or d.name,
                "creator": src.get("creator", ""),
                "platform": src.get("platform", ""),
                "likes": src.get("likes"),
                "fit": (b.get("fit") or {}).get("verdict", ""),
                "has_deep": bool(b.get("deep") or b.get("candidates")),
                "has_report": (d / "ai_report.md").exists() or bool(b.get("ai_report")),
                "summary": (b.get("summary") or b.get("takeaways") or "")[:140] if isinstance(b.get("summary") or b.get("takeaways"), str) else "",
            })
            if len(entries) >= max_bd:
                break
    lib_summary = {}
    for cat, (fn, _pre) in _LIB_CATALOG.items():
        arr = P.jload(bd_root / "library" / fn, []) or []
        lib_summary[cat] = [{
            "id": x.get("id", ""),
            "name": x.get("name") or x.get("pattern") or "",
            "from": x.get("from", ""),
        } for x in arr[:(10 if is_motion_focus else 30)]]
    notes_brief = []
    try:
        np = CL.notes_payload() or {}
        for n in (np.get("notes") or [])[:(5 if is_motion_focus else 20)]:
            notes_brief.append({
                "id": n.get("id", ""),
                "title": (n.get("title") or "")[:80],
                "author": n.get("author", ""),
                "likes": n.get("likes"),
                "status": n.get("status", ""),
            })
    except Exception:
        pass
    focused_item = None
    if tid:
        ml_dir = _find_motion_layout_dir(tid) if is_motion_focus else None
        if ml_dir:
            tpl_raw = (ml_dir / "template.html").read_text(encoding="utf-8", errors="ignore")
            meta = P.jload(ml_dir / "meta.json", {}) or {}
            usage_all = OP.layout_usage() or {}
            usage = (usage_all.get("layouts") or {}).get(tid) or {}
            ex_dir = ml_dir / "examples"
            ex_files = sorted(ex_dir.glob("*.json")) if ex_dir.exists() else []
            ex_file = ex_files[0].name if ex_files else "demo.json"
            ex_data = P.jload(ex_files[0], {}) if ex_files else {}
            focused_item = {
                "kind": "motion_layout",
                "id": tid,
                "label": meta.get("label") or tid,
                "custom": bool(meta.get("custom")),
                "meta": meta,
                "usage": usage,
                "example_file": ex_file,
                "example_data": ex_data,
                "template_html": tpl_raw[:18000],
                "template_truncated": len(tpl_raw) > 18000,
            }
        else:
            ed = bd_root / tid
            if pkind != "collect" and ed.is_dir() and (ed / "breakdown.json").exists():
                fb = P.jload(ed / "breakdown.json", {}) or {}
                fm = P.jload(ed / "meta.json", {}) or {}
                fstats = P.jload(ed / "stats.json", {}) or {}
                ftext = (fb.get("parsed_text") or fstats.get("full_text") or "")[:4000]
                frep = (ed / "ai_report.md").read_text(encoding="utf-8", errors="ignore")[:2500] if (ed / "ai_report.md").exists() else ""
                focused_item = {
                    "kind": "breakdown",
                    "id": tid,
                    "title": (fb.get("title") or {}).get("text") or fm.get("title_original") or fm.get("title") or tid,
                    "source": fb.get("source") or {},
                    "summary": fb.get("summary") or "",
                    "takeaways": fb.get("takeaways") or [],
                    "ai_lead": (fb.get("ai_report") or {}).get("lead", "") if isinstance(fb.get("ai_report"), dict) else "",
                    "parsed_text": ftext,
                    "existing_report_md": frep,
                }
            else:
                try:
                    np = CL.notes_payload() or {}
                    hit = next((x for x in (np.get("notes") or []) if str(x.get("id", "")) == tid), None)
                    if hit:
                        focused_item = {
                            "kind": "collect",
                            "id": tid,
                            "title": hit.get("title") or "",
                            "author": hit.get("author") or "",
                            "url": hit.get("url") or "",
                            "likes": hit.get("likes"),
                            "status": hit.get("status") or "",
                            "content": (hit.get("content") or hit.get("desc") or "")[:4000],
                        }
                except Exception:
                    pass
    return {
        "scope": "collect",
        "sub_tab": page_meta.get("sub_tab") or "breakdowns",
        "focused_item": focused_item,
        "breakdowns": entries,
        "library": lib_summary,
        "collect_notes": notes_brief,
        "available_layouts": _available_layouts(),
    }


REVIEW_SYSTEM_PROMPT = """你是 OneDraft 视频工作台的复盘与数据增长 Agent。用户正在复盘页查看视频数据、创作节奏和账号增长，希望你能分析数据归因，或直接帮 TA 通过对话补录各平台数据快照、触发 AI 深度复盘、生成后续选题。"""
REVIEW_SYSTEM_PROMPT += """

你必须严格返回一个 JSON 对象，格式如下：
{
  "reply": "简洁、直接、有数据洞察的中文回复（先给结论，再列行动项）",
  "ops": [
    {
      "op": "操作名",
      "summary": "给用户看的一句话中文变更摘要（简短清晰）",
      ...其他该操作所需参数
    }
  ]
}

支持的操作（op）与精确参数：
1. review_add_snapshot：为某条视频补录或追加一条平台数据快照（写入 scripts/<cid>/stats.json）
   - cid: 视频对应的草稿 ID（必须匹配 tracked_videos 或 all_active_drafts 中的 cid；若用户只说标题，请先匹配最准确的 cid）
   - platform: 平台名（如 "小红书"、"抖音"、"B站"、"视频号"、"YouTube"）
   - vals: 指标字典，键必须来自 metrics_allowed（"播放"、"点赞"、"收藏"、"评论"、"分享"、"投币"、"弹幕"、"涨粉"、"完播率"、"平均观看时长"），支持数字或带单位字符串（如 "1.2万"、"42.5%"）
   - at: 可选记录时间（如 "2026-12-27 10:00"，不填则用当前时间）
2. review_trigger_ai：为某条已发视频启动后台 AI 深度复盘报告（生成 ai_review.json 并沉淀规律）
   - cid: 草稿 ID
3. review_refresh_auto：刷新所有 B 站已发布视频的公开播放/互动数据
4. review_add_income：补录一条平台外/月度收入记录
   - month: 月份，格式 "YYYY-MM"（如 "2026-12"）
   - amount: 金额数字（元）
   - platform: 平台名（如 "小红书"、"抖音"、"B站"、"视频号"、"平台外"）
   - src: 收入来源（如 "商单"、"橱窗"、"知识付费"、"其他"）
   - note: 可选备注
5. review_fetch_account：触发后台抓取某个已绑定平台的最新粉丝与账号数据
   - platform: "xhs" | "douyin" | "bili" | "wx"
6. create_draft：基于复盘结论新建一条跟进选题草稿
   - topic: 新选题标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - note: 复盘洞察与切入角度备注
5. create_project：新建一个独立的视频项目
   - title: 新项目标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - mode: "talking" | "tts" | "screencast"

规则：
- 补录数据时，如果用户没说清楚是哪条视频或哪个平台，不要猜测写入，在 reply 中追问并令 ops=[]。
- 如果用户只是问数据表现、横向对比、找高互动原因，直接结合 tracked_videos 与 compare_summary 给出结论，ops=[]。
- 只输出合法 JSON，不要输出 markdown 代码块之外的闲话。"""


COLLECT_SYSTEM_PROMPT = """你是 OneDraft 视频工作台的对标拆解与素材库管理 Agent。用户正在对标库、采集箱或素材库页面与你对话，希望你能直接拆解对标视频/文稿、输出结构化拆解报告，并把提炼出的开头结构、视频结构、标题公式、封面模板、包装预设或动效版式直接存入/更新到素材库。"""
COLLECT_SYSTEM_PROMPT += """

你必须严格返回一个 JSON 对象，格式如下：
{
  "reply": "简洁、直接、结构化的中文回复（拆解结论或拟写入素材库的条目说明）",
  "ops": [
    {
      "op": "操作名",
      "summary": "给用户看的一句话中文变更摘要（简短清晰）",
      ...其他该操作所需参数
    }
  ]
}

支持的操作（op）与精确参数：
1. library_upsert_item：向 breakdown/library 素材库新增或修改一条结构/开头/标题/封面/包装/动效记录
   - category: 必填，六选一："opening_patterns"（开头结构） | "structures"（视频结构） | "title_formulas"（标题公式） | "cover_templates"（封面模板） | "packaging_presets"（包装预设） | "motion_effects"（动效库）
   - id: 可选；传入已有 ID（如 "O01"、"S03"、"M12"）时更新该条；省略或留空时自动分配新编号新增
   - item: 条目字段 dict，按分类填写：
     * opening_patterns: {pattern, short_version, first_line_template, visual, from}
     * structures: {name, topic_types, roles, packaging, from}
     * title_formulas: {pattern, use, example, from}
     * cover_templates: {name, layout, text_rule, answers, from}
     * packaging_presets: {name, rules, style_pack, from}
     * motion_effects: {name, how, in, from}
2. library_delete_item：从素材库删除指定编号的条目
   - category: 同上六选一
   - id: 要删除的条目 ID（如 "O18"）
3. breakdown_save_report：把对话中完成的拆解报告保存到对标库（已有条目或新建条目）
   - bid: 对标条目 ID（匹配 breakdowns 中的 id；若为全新粘贴文稿可传新 slug 如 "bd-custom-01" 或留空自动生成）
   - title: 标题
   - creator: 可选博主名
   - platform: 可选平台
   - summary: 一句话核心结论
   - report_md: 完整的 Markdown 拆解报告正文（写入 ai_report.md）
   - takeaways: 可选要点列表 ["...", ...]
4. breakdown_trigger_ai：对已有对标条目触发后台 AI 任务
   - bid: 对标条目 ID（须来自 breakdowns）
   - act: "teardown"（基础拆解） | "fit"（适配度评估） | "deep"（深度拆解并提炼入库候选）
5. breakdown_to_topic：把某条对标直接转为选题草稿（会自动附带原对标的转写正文与引用）
   - bid: 对标条目 ID
   - intent: "topic"（参考切入点，默认） | "replicate"（复刻结构） | "derive"（二创改编）
   - topic: 可选自定义新选题标题
   - angle: 可选改编角度/备注
   - aspect: "9x16"（默认） | "16x9"
6. collect_ingest_link：把用户贴入的抖音/小红书/B站链接直接入库对标库并可选下载/AI拆解
   - text: 包含链接或分享口令的文本
   - auto: "none"（只入库） | "dl"（入库+下载） | "all"（入库+下载+AI拆解，默认）
7. collect_to_library：把采集页一条或多条笔记转入对标库
   - ids: 采集笔记 ID 数组，例如 ["n_xxx"]
8. collect_to_topic：把采集页一条或多条笔记直接转为草稿选题
   - ids: 采集笔记 ID 数组
   - intent: "topic" | "replicate" | "derive"（可选）
   - topic: 新选题标题（可选）
   - note: 改编思路备注（可选）
9. create_draft：新建一条选题草稿（适合基于刚拆解完的爆款结构直接起稿）
   - topic: 新选题标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - note: 结构/开头模板备注
10. motion_layout_update：直接修改当前锁定的 Motion 动效版式（template.html、默认示例数据 examples/*.json 或 meta.json）
   - name: 动效版式目录名（可省略，默认取 focused_item.id）
   - html_edits: 推荐！局部精准替换列表 [{"find": "原模板中的精确片段", "replace": "替换后的新片段"}]（每条 find 必须唯一匹配原 template.html）
   - template_html: 仅在大改重构时使用，传入完整新 template.html（必须保留 id="root"、__W__px、__H__px、window.__VARS__ 与 window.__timelines['root']）
   - demo_data: 可选 dict，合并更新默认预览示例数据（examples/*.json 中的文案/字段）
   - meta: 可选 dict，合并更新元信息（如 label、duration、tone、when、example、intents）
11. create_project：新建一个独立的视频项目
   - title: 新项目标题（必填）
   - aspect: "9x16"（默认） | "16x9"
   - mode: "talking" | "tts" | "screencast"
12. motion_layout_create：从零新建一个可复用的自定义 Motion 动效版式并入库到素材库
   - name: 版式英文目录 ID（必填，仅小写字母/数字/连字符，如 "cyber-kpi-burst"）
   - label: 中文展示名称（必填，如 "赛博数据爆发卡"）
   - template_html: 完整 template.html 代码（必填，必须含 id="root"、__W__px、__H__px、window.__VARS__ 与 window.__timelines['root']）
   - demo_data: 可选 dict，默认预览示例数据（写入 examples/demo.json）
   - meta: 可选 dict（duration、tone、intents、when、example）
   - overwrite: 可选 bool，是否覆盖同名自定义版式（默认 false）

规则：
- 当 focused_item.kind == "motion_layout" 时，用户已拖拽锁定该动效版式，修改动画节奏、字号、配色、排版、透明底适配或示例文案时，使用 motion_layout_update，优先用 html_edits 做精准局部替换，严禁破坏 id="root"、__W__px、__H__px、window.__VARS__ 和 window.__timelines['root']。
- 当用户贴入一段爆款脚本/视频内容并要求“拆解并存入结构库/开头库/动效库”时，可以在同一次回复里组合多个 ops（如 breakdown_save_report + library_upsert_item），让用户在 Diff 卡片里一次性审阅确认。
- 修改已有素材库条目时，优先匹配 library 里现有的 id。
- 如果用户只是询问或讨论，ops 返回 []。
- 只输出合法 JSON，不要输出 markdown 代码块之外的闲话。"""


def chat_scoped(scope, target_id, body):
    scope = (scope or "project").strip()
    tid = (target_id or "").strip()
    if scope == "project":
        if not tid:
            raise ValueError("当前未打开具体项目")
        return chat(tid, body)

    body = body or {}
    msg = (body.get("message") or "").strip()
    if not msg:
        raise ValueError("先输入你想让 Agent 做什么")
    provider = (body.get("provider") or "").strip() or None
    sel_block = body.get("sel_block") or None
    page_meta = body.get("page_meta") or None

    if scope == "draft":
        ctx = _build_draft_context(tid, sel_block=sel_block, page_meta=page_meta)
        sys_prompt = DRAFT_SYSTEM_PROMPT
    elif scope == "review":
        ctx = _build_review_context(page_meta=page_meta)
        sys_prompt = REVIEW_SYSTEM_PROMPT
    elif scope == "collect":
        ctx = _build_collect_context(target_id=tid, page_meta=page_meta)
        sys_prompt = COLLECT_SYSTEM_PROMPT
    else:
        ctx = _build_home_context()
        sys_prompt = HOME_SYSTEM_PROMPT

    hist = _load_hist_scoped(scope, tid)
    recent = []
    for m in (hist.get("messages") or [])[-6:]:
        role = m.get("role")
        if role == "user":
            recent.append({"role": "user", "content": m.get("text", "")})
        elif role == "agent":
            summary = m.get("text", "")
            if m.get("ops"):
                ops_desc = "；".join(o.get("summary", o.get("op", "")) for o in m["ops"])
                summary += f"\n[已提议操作：{ops_desc}]"
            recent.append({"role": "assistant", "content": summary})

    ctx_json = json.dumps(ctx, ensure_ascii=False)
    user_payload = f"【当前页面实时状态】\n{ctx_json}\n\n【用户指令】\n{msg}"
    messages = [{"role": "system", "content": sys_prompt}] + recent + [{"role": "user", "content": user_payload}]

    res = ai.chat_json_msgs("project_agent", messages, provider=provider, temperature=0.35)
    if not isinstance(res, dict):
        raise ValueError("模型返回格式异常，请重试")

    reply = (res.get("reply") or "").strip() or "已整理好建议，请确认是否执行："
    raw_ops = res.get("ops") if isinstance(res.get("ops"), list) else []
    ops = []
    for o in raw_ops:
        if isinstance(o, dict) and o.get("op"):
            o = dict(o)
            if not o.get("summary"):
                o["summary"] = str(o.get("op"))
            ops.append(o)

    now = int(time.time() * 1000)
    u_entry = {"id": f"u_{now}", "role": "user", "text": msg, "sel_block": sel_block, "at": time.strftime("%H:%M")}
    a_entry = {
        "id": f"a_{now + 1}",
        "role": "agent",
        "text": reply,
        "ops": ops,
        "applied": False,
        "undone": False,
        "provider": provider or "",
        "at": time.strftime("%H:%M"),
    }
    hist["messages"].append(u_entry)
    hist["messages"].append(a_entry)
    _save_hist_scoped(scope, tid, hist)
    return {"ok": True, "user_msg": u_entry, "agent_msg": a_entry}


def _snapshot_draft(cid):
    if not cid:
        return {}
    d = OP.SCRIPTS / cid
    pub_p = d / "发布文案.md"
    return {
        "cid": cid,
        "draft": P.jload(d / "draft.json") if (d / "draft.json").exists() else None,
        "voice": P.jload(d / "voice.json") if (d / "voice.json").exists() else None,
        "script": P.jload(d / "script.json") if (d / "script.json").exists() else None,
        "publish_md": pub_p.read_text(encoding="utf-8") if pub_p.exists() else None,
    }


def _restore_draft_snapshot(snap):
    cid = (snap or {}).get("cid")
    if not cid:
        raise ValueError("当前操作没有可撤销的草稿快照")
    d = OP.SCRIPTS / cid
    for fn, key in (("draft.json", "draft"), ("voice.json", "voice"), ("script.json", "script")):
        if snap.get(key) is not None:
            P.jsave(d / fn, snap[key])
    if "publish_md" in snap:
        pub_p = d / "发布文案.md"
        if snap.get("publish_md") is not None:
            pub_p.write_text(snap["publish_md"], encoding="utf-8")
        elif pub_p.exists():
            try:
                pub_p.unlink()
            except Exception:
                pass


def _exec_scoped_op(scope, tid, o):
    op = (o.get("op") or "").strip()

    if op == "create_project":
        title = (o.get("title") or "").strip()
        if not title:
            raise ValueError("新项目标题不能为空")
        aspect = (o.get("aspect") or "9x16").strip()
        if aspect not in ("9x16", "16x9"):
            aspect = "9x16"
        mode = (o.get("mode") or "talking").strip()
        if mode not in ("talking", "tts", "screencast", "rework"):
            mode = "talking"
        style = (o.get("style") or "").strip()
        new_pid = P.create(title, aspect=aspect, style=style, script_src=None, mode=mode)
        return {"text": f"已新建项目：{title}", "link": {"kind": "project", "id": new_pid, "label": f"打开项目：{title}"}}

    if op == "create_draft":
        import drafts as D
        topic = (o.get("topic") or o.get("title") or "").strip()
        if not topic:
            raise ValueError("新草稿选题不能为空")
        aspect = (o.get("aspect") or "9x16").strip()
        if aspect not in ("9x16", "16x9"):
            aspect = "9x16"
        note = (o.get("note") or "").strip()
        res = D.new_topic({"topic": topic, "aspect": aspect, "note": note})
        new_cid = res.get("id", "")
        return {"text": f"已新建草稿：{topic}", "link": {"kind": "draft", "id": new_cid, "label": f"打开草稿：{topic}"}}

    if op == "home_start_flow":
        import flows as FLW
        text = (o.get("text") or "").strip()
        if not text:
            raise ValueError("启动内容不能为空")
        aspect = (o.get("aspect") or "9x16").strip()
        rec = (o.get("record_mode") or "talking").strip()
        parsed = FLW.parse(text) or {}
        act = parsed.get("rec") or "topic"
        import studio
        brief=studio.intent(text[:2000])
        task=FLW.start({"text":text,"action":act,"aspect":o.get("aspect") or brief["aspect"],
                        "duration":str(brief["duration"] or "auto"),"video_type":brief["kind"],"record_mode":rec,"deep":False})
        return "已启动首页 AI 创作任务 "+task["id"]+"，可在下方「AI 任务」查看进度"

    if scope == "draft":
        if not tid:
            raise ValueError("请先点开一条具体草稿再修改内容")
        import writer as WR
        import drafts as D
        import jobs as JOBS

        if op == "draft_edit_lines":
            changes = o.get("changes") or []
            if not isinstance(changes, list) or not changes:
                raise ValueError("没有指定要修改的句子")
            r = WR.save_voice(tid, {"changes": changes})
            return f"已更新 {r.get('changed', len(changes))} 句口播文案"

        if op == "draft_insert_line":
            after_id = (o.get("after_id") or "").strip()
            text = (o.get("text") or "").strip()
            if not after_id or not text:
                raise ValueError("插入位置或句子内容不能为空")
            WR.save_voice(tid, {"insert_after": after_id, "text": text, "role": (o.get("role") or "point").strip()})
            return f"已在 {after_id} 后插入新句子"

        if op == "draft_delete_lines":
            ids = o.get("ids") or []
            if not ids:
                raise ValueError("没有指定要删除的句号")
            WR.save_voice(tid, {"delete": ids})
            return f"已删除 {len(ids)} 句口播"

        if op == "draft_set_titles":
            titles = o.get("titles") or []
            if not titles:
                raise ValueError("标题列表不能为空")
            opts = [{"text": str(t).strip()} for t in titles if str(t).strip()]
            WR.save_voice(tid, {"title_options": opts})
            return f"已更新 {len(opts)} 个备选标题并重新自检"

        if op == "draft_set_meta":
            payload = {}
            for k in ("topic", "note", "aspect"):
                if o.get(k) is not None:
                    payload[k] = o[k]
            D.save_meta(tid, payload)
            return "已更新草稿基础信息"

        if op == "draft_edit_director":
            changes = o.get("changes") or []
            if not isinstance(changes, list) or not changes:
                raise ValueError("没有指定要修改的导演稿句子")
            sf = OP.SCRIPTS / tid / "script.json"
            if not sf.exists():
                raise ValueError("当前草稿还没有导演稿（请先生成导演稿）")
            sc = P.jload(sf, {}) or {}
            lines = sc.get("lines") or []
            by_id = {str(l.get("id", "")): l for l in lines}
            changed = 0
            for ch in changes:
                if not isinstance(ch, dict):
                    continue
                lid = str(ch.get("id") or "").strip()
                ln = by_id.get(lid)
                if not ln:
                    continue
                for k in ("layout", "camera", "sfx", "visual", "text", "type"):
                    if k in ch and ch.get(k) is not None:
                        val = str(ch[k]).strip()
                        if val:
                            ln[k] = val
                        elif k in ln:
                            ln.pop(k, None)
                if "bg" in ch and ch.get("bg") is not None:
                    bg = str(ch["bg"]).strip()
                    ln.setdefault("data", {})
                    if isinstance(ln["data"], dict):
                        if bg:
                            ln["data"]["bg"] = bg
                        else:
                            ln["data"].pop("bg", None)
                if "pip" in ch and ch.get("pip") is not None:
                    ln["pip"] = bool(ch["pip"])
                changed += 1
            if not changed:
                raise ValueError("未匹配到指定的导演稿句号")
            P.jsave(sf, sc)
            return f"已更新导演稿 {changed} 句的画面/动效设置"

        if op == "draft_save_publish":
            sec = (o.get("section") or o.get("platform") or "").strip()
            field = (o.get("field") or "").strip()
            val = o.get("value")
            if not sec or not field or val is None:
                raise ValueError("修改发布文案需要 section（平台）、field（字段）和 value（新内容）")
            D.save_publish(tid, {"section": sec, "field": field, "value": str(val), "old": ""})
            return f"已更新 {sec} · {field}"

        if op == "draft_trigger_ai":
            act = (o.get("act") or "").strip()
            fn_map = {
                "voice": ("voice", WR.gen_voice, (tid,)),
                "director": ("director", WR.gen_director, (tid,)),
                "titles": ("titles", WR.regen_titles, (tid,)),
                "publish": ("publish", WR.gen_publish, (tid,)),
            }
            if act=="cover":
                raise ValueError("请在草稿的封面面板确认生图连接、张数及费用后生成")
            if act not in fn_map:
                raise ValueError(f"不支持的草稿 AI 任务：{act}")
            if act == "director":
                v = WR.get_voice(tid)
                if not v or not v.get("confirmed_at"):
                    raise ValueError("请先在草稿页确认口播稿")
            kind, fn, args = fn_map[act]
            JOBS.submit(kind, tid, fn, *args, lane="ai")
            return f"已启动后台 AI 任务（{act}），可在顶栏查看实时进度"

    if scope == "review":
        import review as RV
        import analyst as AN
        import jobs as JOBS

        if op == "review_add_snapshot":
            cid = (o.get("cid") or o.get("id") or "").strip()
            platform = (o.get("platform") or "").strip()
            vals = o.get("vals") if isinstance(o.get("vals"), dict) else {}
            if not cid or not platform or not vals:
                raise ValueError("补录数据需要 cid、platform 和 vals")
            RV.add_snapshot(cid, platform, vals, src="agent", at=o.get("at") or None)
            shown = "、".join(f"{k}:{v}" for k, v in list(vals.items())[:5])
            return f"已为 {cid} 补录 {platform} 数据（{shown}）"

        if op == "review_trigger_ai":
            cid = (o.get("cid") or o.get("id") or "").strip()
            if not cid:
                raise ValueError("缺少要复盘的草稿 cid")
            JOBS.submit("review", cid, AN.review, cid, lane="ai")
            return f"已启动 {cid} 的后台 AI 复盘任务"

        if op == "review_refresh_auto":
            r = RV.refresh_auto() or {}
            done_n = r.get("done", r.get("updated", 0))
            err_n = len(r.get("errors") or [])
            return f"已刷新 B 站自动数据（成功 {done_n} 条" + (f"，失败 {err_n} 条）" if err_n else "）")

        if op == "review_add_income":
            import accounts as ACC
            ACC.add_income({
                "month": (o.get("month") or "").strip(),
                "amount": o.get("amount"),
                "platform": (o.get("platform") or "平台外").strip(),
                "src": (o.get("src") or "其他").strip(),
                "note": (o.get("note") or "").strip(),
            })
            return f"已记录 {o.get('month', '')} {o.get('platform', '平台外')} 收入 ¥{o.get('amount', 0)}"

        if op == "review_fetch_account":
            import accounts as ACC
            pl = (o.get("platform") or "").strip()
            if pl not in ("xhs", "douyin", "bili", "wx"):
                raise ValueError("platform 须为 xhs / douyin / bili / wx")
            JOBS.submit("acc-fetch", "acc:" + pl, ACC.fetch, pl, lane="dl")
            return f"已启动 {pl} 账号后台数据拉取任务"

    if scope == "collect":
        import re
        import analyst as AN
        import jobs as JOBS
        import drafts as D

        if op == "library_upsert_item":
            cat = (o.get("category") or "").strip()
            if cat not in _LIB_CATALOG:
                raise ValueError(f"不支持的素材库分类：{cat}")
            fn, pre = _LIB_CATALOG[cat]
            fp = OP.BREAKDOWN / "library" / fn
            arr = P.jload(fp, []) or []
            item = o.get("item") if isinstance(o.get("item"), dict) else {}
            if not item:
                raise ValueError("缺少要写入的条目内容 item")
            iid = (o.get("id") or item.get("id") or "").strip()
            if iid:
                idx = next((i for i, x in enumerate(arr) if str(x.get("id", "")).strip() == iid), None)
                if idx is not None:
                    merged = {**arr[idx], **item, "id": iid}
                    arr[idx] = merged
                    P.jsave(fp, arr)
                    return f"已更新素材库 {cat} 条目 {iid}"
            if not iid:
                mx = max([int(re.sub(r"\D", "", str(x.get("id", "0"))) or 0) for x in arr] or [0])
                iid = f"{pre}{mx + 1:02d}"
            rec = {"id": iid, **{k: v for k, v in item.items() if k != "id"}}
            rec.setdefault("from", "agent")
            arr.append(rec)
            P.jsave(fp, arr)
            return f"已新增素材库 {cat} 条目 {iid}"

        if op == "library_delete_item":
            cat = (o.get("category") or "").strip()
            iid = (o.get("id") or "").strip()
            if cat not in _LIB_CATALOG or not iid:
                raise ValueError("删除素材库条目需要合法的 category 和 id")
            fn, _pre = _LIB_CATALOG[cat]
            fp = OP.BREAKDOWN / "library" / fn
            arr = P.jload(fp, []) or []
            nxt = [x for x in arr if str(x.get("id", "")).strip() != iid]
            if len(nxt) == len(arr):
                raise ValueError(f"素材库 {cat} 中找不到条目 {iid}")
            P.jsave(fp, nxt)
            return f"已从素材库 {cat} 删除 {iid}"

        if op == "breakdown_save_report":
            bid = re.sub(r"[^\w-]+", "", (o.get("bid") or "").strip())
            if not bid or bid in ("library", "_trash"):
                bid = f"bd-{time.strftime('%m%d-%H%M%S')}"
            ed = OP.BREAKDOWN / bid
            ed.mkdir(parents=True, exist_ok=True)
            bp = ed / "breakdown.json"
            b = P.jload(bp, {}) or {}
            b.setdefault("id", bid)
            if o.get("title"):
                b["title"] = {**(b.get("title") if isinstance(b.get("title"), dict) else {}), "text": str(o["title"]).strip()}
            src = b.get("source") if isinstance(b.get("source"), dict) else {}
            if o.get("creator"):
                src["creator"] = str(o["creator"]).strip()
            if o.get("platform"):
                src["platform"] = str(o["platform"]).strip()
            if src:
                b["source"] = src
            if o.get("summary"):
                b["summary"] = str(o["summary"]).strip()
            if isinstance(o.get("takeaways"), list):
                b["takeaways"] = [str(x).strip() for x in o["takeaways"] if str(x).strip()]
            rep_md = (o.get("report_md") or "").strip()
            if rep_md:
                (ed / "ai_report.md").write_text(rep_md, encoding="utf-8")
                title_txt = (b.get("title") or {}).get("text") or bid
                lead_txt = (o.get("summary") or "").strip()
                if not lead_txt:
                    for ln in rep_md.splitlines():
                        s = ln.strip().lstrip("#-* >")
                        if len(s) >= 8:
                            lead_txt = s[:140]
                            break
                (ed / "ai_report.html").write_text(_render_report_html(title_txt, lead_txt, rep_md, bid), encoding="utf-8")
                b["ai_report"] = {
                    "lead": lead_txt,
                    "report_md": "ai_report.md",
                    "source_label": "Agent 拆解",
                    "updated_at": time.strftime("%Y-%m-%d %H:%M"),
                }
            b["updated_at"] = time.strftime("%Y-%m-%d %H:%M")
            P.jsave(bp, b)
            return f"已保存对标拆解报告：{bid}"

        if op == "breakdown_trigger_ai":
            bid = (o.get("bid") or "").strip()
            act = (o.get("act") or "teardown").strip()
            if not bid:
                raise ValueError("缺少对标条目 bid")
            fn_map = {"teardown": AN.teardown, "fit": AN.fit, "deep": AN.deep}
            if act not in fn_map:
                raise ValueError(f"不支持的对标 AI 任务：{act}")
            JOBS.submit(f"bd_{act}", bid, fn_map[act], bid, lane="ai")
            return f"已启动 {bid} 的后台 AI 任务（{act}）"

        if op == "breakdown_to_topic":
            bid = (o.get("bid") or "").strip()
            ed = OP.BREAKDOWN / bid
            b = P.jload(ed / "breakdown.json", {}) or {}
            topic = (o.get("topic") or (b.get("title") or {}).get("text") or bid).strip()
            note = (o.get("angle") or o.get("note") or "").strip()
            intent = (o.get("intent") or "topic").strip()
            if intent not in ("topic", "replicate", "derive"):
                intent = "topic"
            aspect = (o.get("aspect") or "9x16").strip()
            if (ed / "breakdown.json").exists():
                res = D.from_breakdown(bid, {"intent": intent, "topic": topic, "note": note, "aspect": aspect})
            else:
                res = D.new_topic({"topic": topic, "aspect": aspect, "note": note or f"改编自对标 {bid}", "ref_breakdown": bid})
            new_cid = res.get("id", "")
            return {"text": f"已将对标 {bid} 转为选题草稿：{topic}", "link": {"kind": "draft", "id": new_cid, "label": f"打开草稿：{topic}"}}

        if op == "collect_ingest_link":
            txt = (o.get("text") or o.get("url") or "").strip()
            if not txt:
                raise ValueError("缺少要入库的链接或分享文本")
            auto = (o.get("auto") or "all").strip()
            if auto not in ("none", "dl", "all"):
                auto = "all"
            JOBS.submit("ingest", "ingest:" + str(abs(hash(txt)) % 10**8), AN.ingest_link, txt, auto, lane="dl")
            return f"已提交链接入库任务（模式：{auto}），可在右下角查看进度"

        if op == "collect_to_library":
            import collect as CL
            ids = o.get("ids") or ([o.get("id")] if o.get("id") else [])
            ids = [str(x).strip() for x in ids if str(x).strip()]
            if not ids:
                raise ValueError("缺少要转入对标库的采集笔记 ids")
            r = CL.to_library({"ids": ids}) or {}
            return f"已将 {len(r.get('added') or ids)} 条采集笔记转入对标库"

        if op == "collect_to_topic":
            import collect as CL
            ids = o.get("ids") or ([o.get("id")] if o.get("id") else [])
            ids = [str(x).strip() for x in ids if str(x).strip()]
            if not ids:
                raise ValueError("缺少要转选题的采集笔记 ids")
            intent = (o.get("intent") or "topic").strip()
            res = CL.to_topic({"ids": ids, "intent": intent, "topic": (o.get("topic") or "").strip(), "note": (o.get("note") or "").strip()}) or {}
            new_cid = res.get("id", "")
            label_t = (o.get("topic") or new_cid or "新选题").strip()
            return {"text": f"已将采集笔记转为选题草稿：{label_t}", "link": {"kind": "draft", "id": new_cid, "label": f"打开草稿：{label_t}"}}

        if op == "motion_layout_create":
            raw_name = (o.get("name") or "").strip().lower()
            lname = re.sub(r"[^a-z0-9-]+", "-", raw_name).strip("-")
            if not lname or len(lname) < 2:
                raise ValueError("版式 name 必须为至少 2 字符的小写英文/数字/连字符 slug")
            tpl_html = (o.get("template_html") or "").strip()
            if 'id="root"' not in tpl_html and "id='root'" not in tpl_html:
                raise ValueError('template_html 缺少 id="root" 容器，已拒绝创建')
            if "__timelines" not in tpl_html:
                raise ValueError("template_html 缺少 window.__timelines['root'] 时间轴注册，已拒绝创建")
            dst = OP.custom_templates_dir() / lname
            if dst.exists() and not o.get("overwrite"):
                raise ValueError(f"素材库已存在同名版式「{lname}」，请换一个 name 或设置 overwrite=true")
            dst.mkdir(parents=True, exist_ok=True)
            (dst / "template.html").write_text(tpl_html, encoding="utf-8")
            ex_dir = dst / "examples"
            ex_dir.mkdir(parents=True, exist_ok=True)
            P.jsave(ex_dir / "demo.json", o.get("demo_data") if isinstance(o.get("demo_data"), dict) else {})
            meta_in = o.get("meta") if isinstance(o.get("meta"), dict) else {}
            label = (o.get("label") or meta_in.get("label") or lname).strip()
            meta_obj = {
                "label": label,
                "duration": float(meta_in.get("duration") or 4.5),
                "tone": (meta_in.get("tone") or "AI创作").strip(),
                "intents": meta_in.get("intents") if isinstance(meta_in.get("intents"), list) else [],
                "when": (meta_in.get("when") or "").strip(),
                "example": (meta_in.get("example") or "").strip(),
                "custom": True,
            }
            P.jsave(dst / "meta.json", meta_obj)
            _refresh_motion_catalog()
            return {"text": f"已新建动效版式「{label}」（{lname}）并入库", "link": {"kind": "motion_layout", "id": lname, "label": f"预览版式：{label}"}}

        if op == "motion_layout_update":
            lname = (o.get("name") or tid or "").strip()
            ldir = _writable_motion_layout_dir(lname)
            if not ldir:
                raise ValueError(f"找不到动效版式：{lname or '(未指定)'}")
            tpl_p = ldir / "template.html"
            tpl_orig = tpl_p.read_text(encoding="utf-8")
            changed_parts = []

            new_html = None
            if isinstance(o.get("template_html"), str) and o["template_html"].strip():
                new_html = o["template_html"]
            elif isinstance(o.get("html_edits"), list) and o["html_edits"]:
                cur = tpl_orig
                applied_n = 0
                for ed in o["html_edits"]:
                    if not isinstance(ed, dict):
                        continue
                    find_s = ed.get("find")
                    rep_s = ed.get("replace")
                    if not isinstance(find_s, str) or not find_s or not isinstance(rep_s, str):
                        continue
                    if find_s not in cur:
                        raise ValueError(f"模板中未找到要替换的片段：{find_s[:40]}")
                    cur = cur.replace(find_s, rep_s, 1)
                    applied_n += 1
                if applied_n:
                    new_html = cur

            if new_html is not None:
                if 'id="root"' not in new_html and "id='root'" not in new_html:
                    raise ValueError("修改后的 template.html 缺少 id=\"root\" 容器，已拒绝写入")
                if "__timelines" not in new_html:
                    raise ValueError("修改后的 template.html 缺少 window.__timelines 时间轴注册，已拒绝写入")
                tpl_p.write_text(new_html, encoding="utf-8")
                changed_parts.append("模板代码")

            if isinstance(o.get("demo_data"), dict) and o["demo_data"]:
                ex_dir = ldir / "examples"
                ex_dir.mkdir(parents=True, exist_ok=True)
                ex_files = sorted(ex_dir.glob("*.json"))
                ex_p = ex_files[0] if ex_files else (ex_dir / "demo.json")
                cur_ex = P.jload(ex_p, {}) or {}
                if not isinstance(cur_ex, dict):
                    cur_ex = {}
                cur_ex.update(o["demo_data"])
                P.jsave(ex_p, cur_ex)
                changed_parts.append("示例数据")

            if isinstance(o.get("meta"), dict) and o["meta"]:
                meta_p = ldir / "meta.json"
                cur_meta = P.jload(meta_p, {}) or {}
                if not isinstance(cur_meta, dict):
                    cur_meta = {}
                for k in ("label", "duration", "tone", "intents", "slot", "when", "example"):
                    if k in o["meta"] and o["meta"][k] is not None:
                        cur_meta[k] = o["meta"][k]
                P.jsave(meta_p, cur_meta)
                import os as _os
                usage_p = P.ROOT / "motion" / "catalog" / "layout_usage.json"
                if not OP.IS_FROZEN and usage_p.exists() and _os.access(usage_p, _os.W_OK):
                    usage_all = P.jload(usage_p, {}) or {}
                    layouts_map = usage_all.setdefault("layouts", {})
                    u_entry = layouts_map.get(lname) if isinstance(layouts_map.get(lname), dict) else {}
                    if "intents" in cur_meta: u_entry["i"] = cur_meta["intents"]
                    if "tone" in cur_meta: u_entry["t"] = cur_meta["tone"]
                    if "slot" in cur_meta: u_entry["s"] = cur_meta["slot"]
                    if "when" in cur_meta: u_entry["w"] = cur_meta["when"]
                    if "example" in cur_meta: u_entry["x"] = cur_meta["example"]
                    layouts_map[lname] = u_entry
                    P.jsave(usage_p, usage_all)
                changed_parts.append("元信息")

            if not changed_parts:
                raise ValueError("motion_layout_update 未包含任何有效变更（html_edits / template_html / demo_data / meta）")
            _refresh_motion_catalog()
            return f"已更新动效版式 {lname}（{'、'.join(changed_parts)}）"

    raise ValueError(f"当前页面不支持操作：{op}")


def _snapshot_files(paths):
    files = {}
    for fp in paths:
        p = Path(fp)
        key = str(p)
        if key in files:
            continue
        files[key] = p.read_text(encoding="utf-8") if p.exists() else None
    return {"kind": "files", "files": files} if files else None


def _render_report_html(title, lead, md_text, bid=""):
    import html as _html
    lines = (md_text or "").splitlines()
    out = []
    in_ul = False
    for raw in lines:
        s = raw.strip()
        if not s:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            continue
        if s.startswith("### "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<h3>{_html.escape(s[4:])}</h3>")
        elif s.startswith("## "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<h2>{_html.escape(s[3:])}</h2>")
        elif s.startswith("# "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<h1>{_html.escape(s[2:])}</h1>")
        elif s.startswith(("- ", "* ")):
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", _html.escape(s[2:]))
            out.append(f"<li>{item}</li>")
        else:
            if in_ul: out.append("</ul>"); in_ul = False
            para = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", _html.escape(s))
            out.append(f"<p>{para}</p>")
    if in_ul:
        out.append("</ul>")
    body = "\n".join(out)
    lead_html = f'<div class="lead">{_html.escape(lead)}</div>' if lead else ""
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{_html.escape(title)}</title>
<style>body{{font-family:-apple-system,BlinkMacSystemFont,'PingFang SC',sans-serif;max-width:780px;margin:0 auto;padding:28px 24px 48px;color:#1b1a17;background:#faf9f6;line-height:1.75}}
.badge{{display:inline-block;font-size:12px;font-weight:700;color:#2b5ce6;background:#eef3ff;padding:3px 10px;border-radius:999px;margin-bottom:10px}}
h1{{font-size:24px;margin:0 0 12px}}h2{{font-size:18px;margin:24px 0 8px;border-left:3px solid #2b5ce6;padding-left:10px}}h3{{font-size:15.5px;margin:18px 0 6px}}
.lead{{background:#fff;border:1px solid #e7e4dc;border-radius:12px;padding:14px 16px;margin:12px 0 20px;font-weight:600}}
ul{{padding-left:20px}}li{{margin:6px 0}}p{{margin:10px 0}}</style></head>
<body><span class="badge">OneDraft Agent 拆解报告 · {_html.escape(bid)}</span><h1>{_html.escape(title)}</h1>{lead_html}{body}</body></html>"""


def _collect_op_files(scope, ops, tid=""):
    paths = []
    for o in ops:
        op = (o.get("op") or "").strip()
        if scope == "review":
            if op == "review_add_snapshot":
                cid = (o.get("cid") or o.get("id") or "").strip()
                if cid:
                    paths.append(OP.SCRIPTS / cid / "stats.json")
            elif op == "review_add_income":
                paths.append(OP.DATA / "accounts.json")
        elif scope == "collect":
            if op in ("library_upsert_item", "library_delete_item"):
                cat = (o.get("category") or "").strip()
                if cat in _LIB_CATALOG:
                    paths.append(OP.BREAKDOWN / "library" / _LIB_CATALOG[cat][0])
            elif op == "breakdown_save_report":
                bid = (o.get("bid") or "").strip()
                if bid and bid not in ("library", "_trash"):
                    ed = OP.BREAKDOWN / bid
                    paths.extend([ed / "breakdown.json", ed / "ai_report.md", ed / "ai_report.html"])
            elif op in ("motion_layout_update", "motion_layout_create"):
                lname = (o.get("name") or tid or "").strip()
                ldir = _writable_motion_layout_dir(lname)
                if ldir:
                    paths.extend([ldir / "template.html", ldir / "meta.json"])
                    if not OP.IS_FROZEN:
                        paths.append(P.ROOT / "motion" / "catalog" / "layout_usage.json")
                    ex_dir = ldir / "examples"
                    ex_files = sorted(ex_dir.glob("*.json")) if ex_dir.exists() else []
                    paths.append(ex_files[0] if ex_files else (ex_dir / "demo.json"))
    return _snapshot_files(paths)


def _restore_scoped_snapshot(snap):
    if isinstance(snap, dict) and snap.get("kind") == "files":
        touched_motion = False
        for fp, content in (snap.get("files") or {}).items():
            if "motion/templates" in fp or "motion\\templates" in fp:
                touched_motion = True
            p = Path(fp)
            if content is None:
                p.unlink(missing_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content, encoding="utf-8")
        if touched_motion:
            _refresh_motion_catalog()
        return
    _restore_draft_snapshot(snap)


def apply_ops_scoped(scope, target_id, body):
    scope = (scope or "project").strip()
    tid = (target_id or "").strip()
    if scope == "project" and tid:
        return apply_ops(tid, body)

    body = body or {}
    msg_id = (body.get("msg_id") or "").strip()
    hist = _load_hist_scoped(scope, tid)
    msg = next((m for m in hist["messages"] if m.get("id") == msg_id), None)
    ops = body.get("ops") if isinstance(body.get("ops"), list) else (msg.get("ops") if msg else None)
    if not ops:
        raise ValueError("没有可执行的变更项")

    if scope == "draft" and tid:
        snap = _snapshot_draft(tid)
    elif scope in ("review", "collect"):
        snap = _collect_op_files(scope, ops, tid=tid)
    else:
        snap = None
    results = []
    links = []
    errors = []
    for o in ops:
        try:
            r = _exec_scoped_op(scope, tid, o)
            if isinstance(r, dict):
                if r.get("text"):
                    results.append(r["text"])
                if r.get("link"):
                    links.append(r["link"])
            else:
                results.append(r)
        except Exception as ex:
            errors.append(f"{o.get('summary') or o.get('op')}：{ex}")

    if not results and errors:
        raise ValueError("执行失败：" + "；".join(errors))

    undo_id = ""
    if snap:
        undo_id = f"snap_{int(time.time() * 1000)}"
        hist["snapshots"][undo_id] = snap
    if msg:
        msg["applied"] = True
        msg["undone"] = False
        msg["undo_id"] = undo_id
        msg["results"] = results
        msg["links"] = links
        msg["errors"] = errors
    _save_hist_scoped(scope, tid, hist)
    bg_ops = {"draft_trigger_ai", "review_trigger_ai", "review_fetch_account", "breakdown_trigger_ai", "collect_ingest_link", "home_start_flow"}
    has_bg_job = any((o.get("op") or "") in bg_ops for o in ops)
    return {
        "ok": True,
        "undo_id": undo_id,
        "results": results,
        "links": links,
        "errors": errors,
        "has_bg_job": has_bg_job,
        "messages": hist["messages"],
    }


def undo_scoped(scope, target_id, body):
    scope = (scope or "project").strip()
    tid = (target_id or "").strip()
    if scope == "project" and tid:
        return undo(tid, body)

    body = body or {}
    msg_id = (body.get("msg_id") or "").strip()
    hist = _load_hist_scoped(scope, tid)
    msg = next((m for m in hist["messages"] if m.get("id") == msg_id), None)
    undo_id = (body.get("undo_id") or (msg.get("undo_id") if msg else "") or "").strip()
    snap = (hist.get("snapshots") or {}).get(undo_id)
    if not snap:
        raise ValueError("这条操作不支持撤销或没有历史快照")
    _restore_scoped_snapshot(snap)
    if msg:
        msg["applied"] = False
        msg["undone"] = True
    _save_hist_scoped(scope, tid, hist)
    return {"ok": True, "messages": hist["messages"]}
