"""模型任务目录。空的普通任务继承上层，空的可选任务关闭。"""

GROUPS = {
    "write": ("文稿创作", "口播、改稿、标题、发布文案与素材生成提示词"),
    "plan": ("全片规划", "组织段落，决定哪些话共用镜头、何时切镜"),
    "compose": ("导演稿编排", "落实包装、版式参数、四轨范围与镜内变化"),
    "motion": ("版式动效", "单独选版式、补动效或生成自由 HTML 动效"),
    "assist": ("日常辅助", "理解输入、整理原稿、素材搜索词、录屏定位与字幕"),
    "analysis": ("对标与复盘", "文字拆解、对标判断、发布复盘与写作偏好"),
    "assistant": ("工作台助手", "首页与项目等页面的对话，独立工具沿用各自设置"),
}
# 所属功能、显示名称、旧配置继承来源
TASKS = {
    "voice": ("write", "撰写口播稿", "voice"),
    "revise": ("write", "按要求改稿", "revise"),
    "titles": ("write", "重起标题与封面大字", "titles"),
    "publish": ("write", "发布文案", "publish"),
    "cover": ("write", "封面提示词", "cover"),
    "image_prompt": ("write", "素材生成提示词", "director"),
    "director_plan": ("plan", "整片分镜与镜内事件规划", "director_plan"),
    "rework": ("plan", "成片重剪方案", "rework"),
    "broll_plan": ("plan", "规划空镜插入位置", "director"),
    "director": ("compose", "生成完整导演稿", "director"),
    "director_repair": ("compose", "检查后返修（最多两轮）", "director"),
    "director_partial": ("compose", "局部重配镜头", "director"),
    "motion": ("motion", "选版式与填内容", "motion"),
    "motion_html": ("motion", "自由 HTML 动效", "motion_html"),
    "intake": ("assist", "理解输入与提炼选题", "intake"),
    "own_parse": ("assist", "已有原稿断句与标注", "voice"),
    "material_query": ("assist", "素材搜索词生成与翻译", "intake"),
    "material_batch": ("assist", "批量补素材搜索词", "director"),
    "screen": ("assist", "按转写定位录屏起点", "screen"),
    "captions_polish": ("assist", "字幕精修（每批 60 条）", "voice"),
    "caption_translate": ("assist", "字幕翻译（每批 50 条）", "caption_translate"),
    "teardown": ("analysis", "快速拆解报告", "teardown"),
    "fit": ("analysis", "纯文字对标判断", "fit"),
    "review": ("analysis", "发布后的数据复盘", "review"),
    "learn": ("analysis", "学习写作偏好", "learn"),
    "project_agent": ("assistant", "工作台助手", "project_agent"),
    "deep": ("optional", "看图深度拆解", "deep"),
    "fit_image": ("optional", "带评论截图的对标判断", "deep"),
    "source_vision": ("optional", "本地素材理解 · 发送选定关键帧 · 每次确认", "source_vision"),
    "asset_pick": ("optional", "看候选帧挑素材", "deep"),
    "motion_check": ("optional", "动效自检（可能重做并复检）", "deep"),
    "director_review": ("optional", "分镜审阅 · 文字 · 每次确认", "director_review"),
    "director_vision": ("optional", "关键帧审阅 · 图片 · 每次确认", "director_vision"),
}
OPTIONAL = frozenset(k for k, v in TASKS.items() if v[0] == "optional")
VISION = OPTIONAL - {"director_review"}
CONFIRM = {"director_review", "director_vision", "source_vision"}
DEFAULT = "@default"


def read(raw):
    if "routing" in raw:
        return raw["routing"]
    if not raw:
        return {"version": 2, "text": "", "vision": "", "groups": {}, "tasks": {}}
    old = raw.get("tasks") or {}

    def previous(key):
        if key in CONFIRM:
            return old.get(key) or ""
        if key in ("director_plan", "motion_html"):
            return old.get(key) or old.get("motion") or "deepseek"
        if key == "caption_translate":
            return old.get(key) or old.get("voice") or "deepseek"
        return old.get(key) or ("glm" if key == "deep" else "deepseek")

    text, vision = previous("voice"), previous("deep")
    values = {t: previous(v[2]) for t, v in TASKS.items()}
    main = {g: next(values[t] for t, v in TASKS.items() if v[0] == g) for g in GROUPS}
    groups = {g: p for g, p in main.items() if p != text}
    tasks = {t: p for t, p in values.items() if t not in OPTIONAL and p != main[TASKS[t][0]]}
    visual = {t: (DEFAULT if t not in CONFIRM else values[t]) for t in OPTIONAL}
    return {"version": 2, "text": text, "vision": vision, "groups": groups, "tasks": {**tasks, **visual}}


def supports_images(p):
    return p.get("kind") != "cli" and p.get("vision") is True


def resolve(routing, task):
    group = TASKS[task][0]
    choice = routing["tasks"].get(task, "")
    if task in OPTIONAL and not choice:
        return "", "已关闭"
    if choice and choice != DEFAULT:
        return choice, "单独指定"
    if routing["groups"].get(group):
        return routing["groups"][group], GROUPS[group][0]
    if task in VISION:
        return routing["vision"], "默认看图"
    return routing["text"], "默认文本"


def validate(r, providers, prior):
    if (
        not isinstance(r, dict)
        or r.keys() != {"version", "text", "vision", "groups", "tasks"}
        or r["version"] != 2
        or not isinstance(r["tasks"], dict)
        or not isinstance(r["groups"], dict)
        or r["tasks"].keys() - TASKS.keys()
        or r["groups"].keys() - GROUPS.keys()
    ):
        raise ValueError("模型分配格式不正确，请刷新页面")
    for name, items in (
        ("tasks", r["tasks"]),
        ("groups", r["groups"]),
        ("defaults", {k: r[k] for k in ("text", "vision")}),
    ):
        for k, pid in items.items():
            if not isinstance(pid, str):
                raise ValueError("模型连接应为字符串")
            if not pid or (pid == DEFAULT and k in OPTIONAL):
                continue
            old = prior.get(k) if name == "defaults" else prior[name].get(k)
            if pid == DEFAULT or (pid not in providers and pid != old):
                raise ValueError("请选择已添加的连接")
            if (k == "vision" or k in VISION) and not supports_images(providers.get(pid, {})) and pid != old:
                raise ValueError("请选择能传入图片的模型连接")


def describe(routing, providers):
    def item(t):
        group, label, _ = TASKS[t]
        pid, source = resolve(routing, t)
        p = providers.get(pid)
        issue = ""
        if source != "已关闭":
            if not pid:
                issue = "未指定模型"
            elif not p:
                issue = "连接不存在"
            elif t in VISION and not supports_images(p):
                issue = "连接不能传图"
            elif not p.get("has_key"):
                issue = "未检测到命令" if p.get("kind") == "cli" else "未配置密钥"
            elif p.get("kind") != "cli" and (not p.get("base_url") or not p.get("model")):
                issue = "连接配置不完整"
        return {
            "label": label,
            "group": group,
            "vision": t in VISION,
            "confirm": t in CONFIRM,
            "provider": pid,
            "source": source,
            "issue": issue,
        }

    return {t: item(t) for t in TASKS}
