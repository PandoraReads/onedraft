"""OneDraft · 后台任务（12-10）：AI 生成、下载、拆解都在这里排队跑，关掉页面也不停。

三条队列各一个工作线程：ai（调模型）、dl（下载 / 抽帧等本机重活）、slow（12-15 加：生图收图这类可以慢慢等的），互不耽误。
页面通过 /api/jobs?target=xxx 拿进度；job["text"] 是模型正在写的内容（流式），用来边生成边显示。
"""
import threading, time, traceback, uuid, queue

JOBS = {}            # id → job
LATEST = {}          # (kind, target) → id
_Q = {"ai": queue.Queue(), "dl": queue.Queue(), "slow": queue.Queue()}
_LOCK = threading.Lock()
NAMES = {"voice": "生成口播稿", "director": "生成导演稿", "publish": "生成发布文案", "cover": "生成封面", "cover-plan": "写封面提示词",
         "ingest": "入库", "download": "下载视频", "teardown": "AI 拆解报告", "fit": "对标检测", "deep": "深度拆解", "review": "复盘结论",
         "revise": "按要求改稿", "screen-plan": "AI 找录屏起点", "motion-fill": "AI 动效补位",
         "titles": "重起标题"}   # 12-17：稿纸上点「重起标题」。口播稿生成完标题没过自检时的重起算在「生成口播稿」里，不单独立任务


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def submit(kind, target, fn, *args, lane="ai", **kw):
    """同一个对象的同一种任务正在排队或运行时，不重复提交，直接返回那个。"""
    with _LOCK:
        old = JOBS.get(LATEST.get((kind, target), ""))
        if old and old["status"] in ("queued", "running"): return public(old)
        j = {"id": uuid.uuid4().hex[:10], "kind": kind, "name": NAMES.get(kind, kind), "target": target, "status": "queued",
             "progress": "排队中", "text": "", "result": None, "error": "", "created": now(), "started": "", "ended": ""}
        JOBS[j["id"]] = j; LATEST[(kind, target)] = j["id"]
    _Q[lane].put((j, fn, args, kw))
    return public(j)


def public(j, with_text=True):
    if not j: return None
    o = {k: v for k, v in j.items() if k != "text" or with_text}
    if with_text and len(o.get("text") or "") > 60000: o["text"] = "…" + o["text"][-60000:]
    return o


def for_target(target, with_text=True):
    return [public(j, with_text) for (k, t), i in list(LATEST.items()) if t == target for j in [JOBS.get(i)] if j]


def active():
    return [public(j, False) for j in JOBS.values() if j["status"] in ("queued", "running")]


def get(jid): return public(JOBS.get(jid))


def _worker(lane):
    while True:
        j, fn, args, kw = _Q[lane].get()
        j.update(status="running", started=now(), progress="开始")
        try:
            from model_usage import operation
            with operation(j["id"],target=j["target"]):
                r = fn(j, *args, **kw)
            j.update(status="done", result=r, progress="完成")
        except Exception as e:
            j.update(status="error", error=str(e)[:800], progress="出错")
            traceback.print_exc()
        j["ended"] = now()
        # 只留最近 300 个
        if len(JOBS) > 300:
            for k in sorted(JOBS, key=lambda x: JOBS[x]["created"])[:len(JOBS) - 300]:
                if JOBS[k]["status"] not in ("queued", "running"): JOBS.pop(k, None)


def start():
    for lane in _Q: threading.Thread(target=_worker, args=(lane,), daemon=True).start()
