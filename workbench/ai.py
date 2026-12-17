"""OneDraft · AI 模型层（12-10）：工作台直接调模型，写稿、拆解、检测都在这里走。

- 接口：OpenAI 兼容的 /chat/completions（DeepSeek、智谱 GLM、Kimi、通义、豆包、OpenAI 都是这种）。
- 12-15：DeepSeek 默认换 deepseek-flash（deepseek-chat 是旧名，官方计划 2026-07-24 停用），默认关思考、支持看图，输出上限 65536。
- 配置：<配置目录>/ai_config.json（不在项目文件夹里，Key 不会跟着项目走；配置目录见 od_paths.py，设置页「关于」里能看到）。
  {"providers": {"deepseek": {"base_url", "model", "key", "key_env"}, "glm": {...}},
   "tasks": {"voice": "deepseek", "director": "deepseek", ...}}
- Key：先读配置里填的；没填就读环境变量（如 DEEPSEEK_API_KEY）。
  （可选）config.json 里把 scan_shell_keys 设为 true，才会去 ~/.zshrc 等文件里找 export 那一行；默认关闭。
- 每次调用记到 <配置目录>/ai_usage.jsonl（任务、模型、token、耗时），设置页能看累计。
"""
import base64, json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

CONF_DIR = OP.CONF_DIR
CONF = CONF_DIR / "ai_config.json"
USAGE = CONF_DIR / "ai_usage.jsonl"

PROVIDERS_DEFAULT = {
    # 12-15：deepseek-chat 是旧名（官方计划 2026-07-24 停用），换成现行 deepseek-flash；flash 默认开思考，写稿要快，默认关掉；支持看图
    "deepseek": {"name": "DeepSeek", "base_url": "https://api.deepseek.com/chat/completions", "model": "deepseek-flash",
                 "key_env": "DEEPSEEK_API_KEY", "vision": True, "max_tokens": 65536, "thinking": "disabled", "json_object": True},
    # glm-4.1v-thinking-flash 只有 64K 上下文，换同为免费的 glm-4.6v-flash（128K 上下文 / 输出 32K）；glm 输出带 think，不强制 JSON
    "glm": {"name": "智谱 GLM（视觉）", "base_url": "https://open.bigmodel.cn/api/paas/v4/chat/completions",
            "model": "glm-4.6v-flash", "key_env": "ZHIPU_API_KEY", "vision": True, "max_tokens": 32768, "json_object": False},
}
# 12-11 设置页「添加模型」可选的服务商（都是 OpenAI 兼容的 /chat/completions；模型名以各家控制台为准）
PRESETS = [
    {"id": "kimi", "name": "Kimi（月之暗面）", "base_url": "https://api.moonshot.cn/v1/chat/completions", "model": "kimi-k3", "key_env": "MOONSHOT_API_KEY", "vision": False, "note": "长文、中文写作"},
    {"id": "qwen", "name": "通义千问（阿里百炼）", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions", "model": "qwen-plus", "key_env": "DASHSCOPE_API_KEY", "vision": False, "note": "中文写作、便宜"},
    {"id": "qwen_vl", "name": "通义千问 VL（视觉）", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions", "model": "qwen-vl-max", "key_env": "DASHSCOPE_API_KEY", "vision": True, "note": "能看图：深度拆解、AI 挑片"},
    {"id": "doubao", "name": "豆包（火山方舟）", "base_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions", "model": "", "key_env": "ARK_API_KEY", "vision": False, "note": "模型名填控制台里的接入点 ID 或模型 ID"},
    {"id": "openai", "name": "OpenAI", "base_url": "https://api.openai.com/v1/chat/completions", "model": "", "key_env": "OPENAI_API_KEY", "vision": True, "note": "要能访问海外网络"},
    {"id": "siliconflow", "name": "硅基流动", "base_url": "https://api.siliconflow.cn/v1/chat/completions", "model": "", "key_env": "SILICONFLOW_API_KEY", "vision": False, "note": "一个 Key 用多家开源模型"},
    {"id": "openrouter", "name": "OpenRouter", "base_url": "https://openrouter.ai/api/v1/chat/completions", "model": "", "key_env": "OPENROUTER_API_KEY", "vision": False, "note": "一个 Key 用海外多家模型"},
    {"id": "custom", "name": "自定义（OpenAI 兼容）", "base_url": "", "model": "", "key_env": "", "vision": False, "note": "其他兼容 OpenAI 接口的服务"},
]

TASKS = {   # 任务 → 中文名、默认服务商
    "voice": ("口播稿", "deepseek"), "director": ("导演稿", "deepseek"), "publish": ("发布文案", "deepseek"),
    "cover": ("封面提示词", "deepseek"), "teardown": ("AI 拆解报告", "deepseek"), "fit": ("对标检测", "deepseek"),
    "deep": ("深度拆解（看图）", "glm"), "review": ("复盘结论", "deepseek"), "intake": ("首页理解输入", "deepseek"),
    "learn": ("学偏好", "deepseek"), "revise": ("按要求改稿", "deepseek"),   # 12-15：从 voice 拆出来，日志和设置页能分开看、分开调
    "screen": ("找录屏起点", "deepseek"), "motion": ("动效补位", "deepseek"), "rework": ("成片重剪方案", "deepseek"),   # 12-15 项目模块：素材驱动
    "titles": ("重起标题", "deepseek"),   # 12-17：口播稿的标题没过程序自检时，只重起标题和封面大字
}


class AIError(RuntimeError):
    pass


def _read(p, d):
    try: return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception: return d


def config():
    c = _read(CONF, {}) or {}
    prov = {k: dict(v) for k, v in PROVIDERS_DEFAULT.items()}
    for k, v in (c.get("providers") or {}).items():
        prov[k] = {**prov.get(k, {}), **v}
    tasks = {k: (c.get("tasks") or {}).get(k) or d for k, (_, d) in TASKS.items()}
    return {"providers": prov, "tasks": tasks}


def save_config(b):
    """设置页保存：只改传进来的字段。key 传空字符串 = 不改；传 "-" = 清掉。"""
    c = _read(CONF, {}) or {}
    c.setdefault("providers", {}); c.setdefault("tasks", {})
    for k, v in (b.get("providers") or {}).items():
        cur = c["providers"].setdefault(k, {})
        for f in ("name", "base_url", "model", "key_env", "vision", "max_tokens", "thinking", "json_object"):
            if f in v and v[f] not in (None, ""): cur[f] = v[f]
        if v.get("key") == "-": cur.pop("key", None)
        elif v.get("key"): cur["key"] = v["key"].strip()
    for k, v in (b.get("tasks") or {}).items():
        if k in TASKS and v: c["tasks"][k] = v
    for k in b.get("remove") or []:   # 删掉自己加的服务商（内置的 DeepSeek / GLM 不能删）；用到它的任务改回默认
        if k in PROVIDERS_DEFAULT: continue
        c["providers"].pop(k, None)
        for t, pv in list(c["tasks"].items()):
            if pv == k: c["tasks"].pop(t)
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    CONF.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    try: os.chmod(CONF, 0o600)
    except Exception: pass
    return public_config()


def _key_from_shell(name):
    for f in (".zshrc", ".zprofile", ".zshenv", ".bash_profile", ".bashrc", ".profile"):
        p = Path.home() / f
        try: t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception: continue
        m = re.findall(rf"^\s*export\s+{re.escape(name)}\s*=\s*['\"]?([^'\"\s#]+)", t, re.M)
        if m: return m[-1]
    return ""


def key_of(pid, p=None):
    p = p or config()["providers"].get(pid) or {}
    if p.get("key"): return p["key"], "设置页填写"
    env = p.get("key_env") or ""
    if env and os.environ.get(env): return os.environ[env], f"环境变量 {env}"
    if env and OP.cfg().get("scan_shell_keys"):   # 默认不读 shell 配置文件；用户在 config.json 里明确打开才读
        k = _key_from_shell(env)
        if k: return k, f"shell 配置里的 {env}"
    return "", ""


def public_config():
    """给设置页看：Key 只露后 4 位。"""
    c = config(); out = {"providers": {}, "tasks": c["tasks"], "task_names": {k: n for k, (n, _) in TASKS.items()}}
    for k, p in c["providers"].items():
        key, src = key_of(k, p)
        out["providers"][k] = {**{f: p.get(f) for f in ("name", "base_url", "model", "key_env", "vision", "max_tokens")}, "builtin": k in PROVIDERS_DEFAULT,
                               "has_key": bool(key), "key_tail": key[-4:] if key else "", "key_src": src}
    out["usage"] = usage_summary(); out["presets"] = PRESETS
    return out


def usage_summary():
    tot = {}
    try:
        for ln in USAGE.read_text(encoding="utf-8").splitlines()[-5000:]:
            r = json.loads(ln); k = r.get("task", "?")
            t = tot.setdefault(k, {"calls": 0, "in": 0, "out": 0})
            t["calls"] += 1; t["in"] += r.get("in", 0); t["out"] += r.get("out", 0)
    except Exception: pass
    return tot


def _log(task, model, u, secs, ok, err=""):
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    with USAGE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "task": task, "model": model, "in": (u or {}).get("prompt_tokens", 0),
                            "out": (u or {}).get("completion_tokens", 0), "secs": round(secs, 1), "ok": ok, "err": err[:200]}, ensure_ascii=False) + "\n")


def image_part(path, max_side=1280):
    """本地图片 → data URL（大图先用 ffmpeg 缩到 max_side，省流量）。"""
    p = Path(path); data = p.read_bytes()
    if len(data) > 900_000:
        import subprocess, tempfile
        tmp = Path(tempfile.gettempdir()) / f"od_img_{abs(hash(str(p))) % 10**8}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p), "-vf", f"scale='min({max_side},iw)':-2", "-q:v", "4", str(tmp)], timeout=60)
        if tmp.exists(): data = tmp.read_bytes()
    mime = "image/png" if data[:4] == b"\x89PNG" else "image/webp" if data[8:12] == b"WEBP" else "image/jpeg"
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64.b64encode(data).decode()}"}}


def _post(url, key, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "ignore")[:400]
        if e.code in (401, 403): raise AIError(f"Key 不对或没有权限（{e.code}）：{msg}")
        if e.code == 402 or "Insufficient" in msg or "余额" in msg: raise AIError(f"账户余额不足：{msg}")
        if e.code == 429: raise AIError(f"请求太频繁或额度用完（429）：{msg}")
        raise AIError(f"模型接口报错 {e.code}：{msg}")
    except urllib.error.URLError as e:
        raise AIError(f"连不上模型接口：{e.reason}")


def chat(task, messages, json_mode=False, on_text=None, max_tokens=None, temperature=0.4, timeout=300, provider=None, max_rounds=3):
    """调一次模型，返回完整文本。on_text(累计文本) 用于流式显示。输出被截断时自动「接着写」最多 max_rounds 轮。"""
    c = config(); pid = provider or c["tasks"].get(task) or "deepseek"
    p = c["providers"].get(pid)
    if not p: raise AIError(f"没有配置服务商「{pid}」")
    key, _ = key_of(pid, p)
    if not key: raise AIError(f"「{p.get('name', pid)}」还没有 API Key：到「常用设置 → AI 模型」里填，或设置环境变量 {p.get('key_env')}")
    if not p.get("base_url") or not p.get("model"): raise AIError(f"「{p.get('name', pid)}」还没填{'接口地址' if not p.get('base_url') else '模型名'}：到「常用设置 → AI 模型」里补上")
    msgs = list(messages); full = ""; t0 = time.time(); usage = {}
    for rnd in range(max_rounds):
        body = {"model": p["model"], "messages": msgs, "stream": True, "temperature": temperature,
                "max_tokens": min(int(max_tokens or 10**6), int(p.get("max_tokens") or 8192))}   # 不超过这个模型允许的上限；写不完靠下面「接着写」
        if p.get("thinking") in ("disabled", "enabled"): body["thinking"] = {"type": p["thinking"]}   # 12-15：DeepSeek flash 默认开思考，这里按服务商配置关 / 开
        if json_mode and p.get("json_object", True) and rnd == 0: body["response_format"] = {"type": "json_object"}   # 接着写的轮次不能再强制完整 JSON；glm 带 think 不强制
        piece, finish = "", None
        try:
            with _post(p["base_url"], key, body, timeout) as resp:
                for raw in resp:
                    ln = raw.decode("utf-8", "ignore").strip()
                    if not ln.startswith("data:"): continue
                    d = ln[5:].strip()
                    if d == "[DONE]": break
                    try: j = json.loads(d)
                    except Exception: continue
                    if j.get("usage"):
                        for k_, v_ in j["usage"].items():
                            if isinstance(v_, int): usage[k_] = usage.get(k_, 0) + v_
                    ch = (j.get("choices") or [{}])[0]
                    delta = (ch.get("delta") or {}).get("content") or ""
                    if delta:
                        piece += delta
                        if on_text: on_text(full + piece)
                    finish = ch.get("finish_reason") or finish
        except AIError as e:
            _log(task, p["model"], usage, time.time() - t0, False, str(e)); raise
        except Exception as e:
            _log(task, p["model"], usage, time.time() - t0, False, str(e)); raise AIError(f"模型调用中断：{e}")
        full += piece
        if finish != "length": break
        msgs = msgs + [{"role": "assistant", "content": piece}, {"role": "user", "content": "输出被截断了。请从断开的地方原样接着往下写，不要重复已经写过的内容，不要加任何解释。"}]
    _log(task, p["model"], usage, time.time() - t0, True)
    return strip_think(full)


def strip_think(t):
    t = re.sub(r"<think>.*?</think>", "", t or "", flags=re.S)
    m = re.search(r"<answer>(.*?)(</answer>|$)", t, re.S)
    if m: t = m.group(1)
    return t.replace("<|begin_of_box|>", "").replace("<|end_of_box|>", "").strip()


def _close_brackets(s):
    """生成中途被截断的 JSON：按后开先关补上缺的引号和括号，抢救前半部分。"""
    stack = []; pairs = {"}": "{", "]": "["}
    in_str = esc = False
    for ch in s:
        if in_str:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': in_str = False
            continue
        if ch == '"': in_str = True
        elif ch in "[{": stack.append(ch)
        elif ch in pairs and stack and stack[-1] == pairs[ch]: stack.pop()
    tail = '"' if in_str else ""
    for ch in reversed(stack): tail += "}" if ch == "{" else "]"
    return s + tail


def parse_json(t):
    """模型输出 → dict：去掉 ```json 包裹；再按宽容梯度兜底——
    ① 标准 loads ② 字符串里有真实换行 / 制表符（GLM 常见，12-16 深度拆解实测就坏在这）③ 截取首个完整 JSON 对象（后面还挂着别的话）④ 去尾逗号 ⑤ 括号补齐（中途截断时抢救前半部分）⑥ 截到最后一个完整右括号。"""
    s = strip_think(t)
    s = re.sub(r"^```(?:json)?\s*", "", s.strip()); s = re.sub(r"\s*```\s*$", "", s)
    i = min([x for x in (s.find("{"), s.find("[")) if x >= 0] or [0]); s = s[i:]
    for f in (lambda x: json.loads(x),
              lambda x: json.loads(x, strict=False),
              lambda x: json.JSONDecoder(strict=False).raw_decode(x)[0],
              lambda x: json.loads(re.sub(r",(\s*[}\]])", r"\1", x), strict=False),
              lambda x: json.loads(_close_brackets(x), strict=False)):
        try:
            o = f(s)
            if isinstance(o, (dict, list)): return o
        except Exception:
            continue
    for j in range(len(s) - 1, 0, -1):
        if s[j] in "}]":
            try: return json.loads(s[:j + 1], strict=False)
            except Exception: continue
    raise AIError("模型返回的不是合法 JSON（可以点「重新生成」再试一次）")


def chat_json_msgs(task, messages, on_text=None, retries=1, **kw):
    """12-15：messages 已经拼好时用的 JSON 版本（带图的多模态调用走这里）；解析失败会把输出带回去重试。
    全部重试仍失败时，把最后一次原始输出存到配置目录的 last_parse_fail_<task>.txt 方便诊断。"""
    msgs = list(messages); last = None
    for _ in range(retries + 1):
        txt = chat(task, msgs, json_mode=True, on_text=on_text, **kw)
        try: return parse_json(txt)
        except AIError as e:
            last = e; msgs = msgs + [{"role": "assistant", "content": txt[-4000:]}, {"role": "user", "content": "上面的输出不是合法 JSON。请只输出一个完整、合法的 JSON 对象，不要任何其它文字。"}]
    try:
        CONF_DIR.mkdir(parents=True, exist_ok=True)
        (CONF_DIR / f"last_parse_fail_{task}.txt").write_text((txt or "")[-20000:], encoding="utf-8")
    except Exception: pass
    raise last


def chat_json(task, system, user, on_text=None, retries=1, **kw):
    return chat_json_msgs(task, [{"role": "system", "content": system}, {"role": "user", "content": user}], on_text=on_text, retries=retries, **kw)


def test(pid):
    """设置页「测试连接」。"""
    t0 = time.time()
    txt = chat("test", [{"role": "user", "content": "只回复两个字：收到"}], provider=pid, max_tokens=400, timeout=90, max_rounds=1)
    return {"ok": True, "reply": txt[:50], "secs": round(time.time() - t0, 1)}
