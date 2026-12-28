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
import base64, glob, json, os, re, shlex, shutil, subprocess, sys, time, urllib.request, urllib.error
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
# 设置页「添加模型 / 套餐」可选的服务商与本地 Agent 订阅：
# group: cli（本地 Agent CLI 订阅，免 API Key）| coding_plan（包月 Coding / Token 套餐通道）| api（常规按量 API）
CLI_BIN_ALIASES = {
    "trae": ["traecli", "trae-cli", "trae"],
    "qoder": ["qodercli", "qoder"],
    "cursor": ["cursor-agent", "agent"],
    "kiro": ["kiro-cli", "kiro"],
}

PRESETS = [
    # --- 本地 Agent CLI 订阅（22 家常用 CLI + 自定义，免 API Key 直接吃本机订阅/套餐）---
    {"id": "claude_cli", "name": "Claude Code", "kind": "cli", "group": "cli", "cli": "claude", "model": "", "cli_cmd": "", "vision": False, "note": "Anthropic claude（Pro/Max 订阅，可选填 sonnet / opus）"},
    {"id": "agy_cli", "name": "Antigravity CLI (agy)", "kind": "cli", "group": "cli", "cli": "agy", "model": "", "cli_cmd": "", "vision": False, "note": "Google Antigravity 终端 Agent（agy -p，走 Google 账号额度）"},
    {"id": "codex_cli", "name": "Codex CLI", "kind": "cli", "group": "cli", "cli": "codex", "model": "", "cli_cmd": "", "vision": False, "note": "OpenAI codex（ChatGPT Plus/Pro 订阅，可选填 gpt-5.3-codex）"},
    {"id": "gemini_cli", "name": "Gemini CLI", "kind": "cli", "group": "cli", "cli": "gemini", "model": "", "cli_cmd": "", "vision": False, "note": "Google gemini（走 Google 账号 / AI Pro 订阅）"},
    {"id": "copilot_cli", "name": "GitHub Copilot CLI", "kind": "cli", "group": "cli", "cli": "copilot", "model": "", "cli_cmd": "", "vision": False, "note": "GitHub copilot（走 Copilot Pro / Enterprise 订阅）"},
    {"id": "trae_cli", "name": "TRAE CLI（字节）", "kind": "cli", "group": "cli", "cli": "trae", "model": "", "cli_cmd": "", "vision": False, "note": "字节跳动 traecli / trae-cli（走 TRAE 账号订阅）"},
    {"id": "zcode_cli", "name": "ZCode CLI（智谱）", "kind": "cli", "group": "cli", "cli": "zcode", "model": "", "cli_cmd": "", "vision": False, "note": "智谱 zcode（走 GLM Coding 订阅 / 引擎配置）"},
    {"id": "codebuddy_cli", "name": "CodeBuddy CLI（腾讯）", "kind": "cli", "group": "cli", "cli": "codebuddy", "model": "", "cli_cmd": "", "vision": False, "note": "腾讯 codebuddy（走 CodeBuddy 订阅额度）"},
    {"id": "qoder_cli", "name": "Qoder CLI（阿里）", "kind": "cli", "group": "cli", "cli": "qoder", "model": "", "cli_cmd": "", "vision": False, "note": "阿里 qodercli / qoder（走 Qoder 订阅额度）"},
    {"id": "qwen_cli", "name": "Qwen Code CLI（通义）", "kind": "cli", "group": "cli", "cli": "qwen", "model": "", "cli_cmd": "", "vision": False, "note": "通义千问 qwen（支持免费 OAuth 额度或百炼套餐）"},
    {"id": "kimi_cli", "name": "Kimi Code CLI（月之暗面）", "kind": "cli", "group": "cli", "cli": "kimi", "model": "", "cli_cmd": "", "vision": False, "note": "月之暗面 kimi（走 Kimi Code 订阅额度）"},
    {"id": "iflow_cli", "name": "iFlow CLI（心流）", "kind": "cli", "group": "cli", "cli": "iflow", "model": "", "cli_cmd": "", "vision": False, "note": "心流 iflow（支持多模型免费/套餐额度）"},
    {"id": "cursor_cli", "name": "Cursor Agent CLI", "kind": "cli", "group": "cli", "cli": "cursor", "model": "", "cli_cmd": "", "vision": False, "note": "Cursor cursor-agent / agent（走 Cursor Pro 订阅）"},
    {"id": "kiro_cli", "name": "Kiro CLI（AWS）", "kind": "cli", "group": "cli", "cli": "kiro", "model": "", "cli_cmd": "", "vision": False, "note": "AWS kiro-cli（走 Kiro 账号订阅额度）"},
    {"id": "opencode_cli", "name": "OpenCode CLI", "kind": "cli", "group": "cli", "cli": "opencode", "model": "", "cli_cmd": "", "vision": False, "note": "开源 opencode（走本机已绑定的订阅或模型）"},
    {"id": "cline_cli", "name": "Cline CLI", "kind": "cli", "group": "cli", "cli": "cline", "model": "", "cli_cmd": "", "vision": False, "note": "Cline cline（走 ClinePass 或本机已登录 provider）"},
    {"id": "amp_cli", "name": "Amp CLI（Sourcegraph）", "kind": "cli", "group": "cli", "cli": "amp", "model": "", "cli_cmd": "", "vision": False, "note": "Sourcegraph amp（走 Amp 订阅额度）"},
    {"id": "droid_cli", "name": "Factory Droid CLI", "kind": "cli", "group": "cli", "cli": "droid", "model": "", "cli_cmd": "", "vision": False, "note": "Factory droid（droid exec，走 Factory 订阅）"},
    {"id": "goose_cli", "name": "Goose CLI（Block）", "kind": "cli", "group": "cli", "cli": "goose", "model": "", "cli_cmd": "", "vision": False, "note": "Block 开源 goose（goose run -t）"},
    {"id": "auggie_cli", "name": "Auggie CLI（Augment）", "kind": "cli", "group": "cli", "cli": "auggie", "model": "", "cli_cmd": "", "vision": False, "note": "Augment Code auggie（走 Augment 订阅额度）"},
    {"id": "aider_cli", "name": "Aider CLI", "kind": "cli", "group": "cli", "cli": "aider", "model": "", "cli_cmd": "", "vision": False, "note": "经典开源 aider（使用本机 ~/.aider.conf.yml 配置）"},
    {"id": "crush_cli", "name": "Crush CLI（Charm）", "kind": "cli", "group": "cli", "cli": "crush", "model": "", "cli_cmd": "", "vision": False, "note": "Charm 开源 crush（crush run）"},
    {"id": "custom_cli", "name": "自定义本地 Agent CLI", "kind": "cli", "group": "cli", "cli": "custom", "model": "", "cli_cmd": "", "vision": False, "note": "任意本机命令（支持 {model} / {prompt}，默认 stdin 传提示词）"},
    # --- 包月 Coding / Token 套餐（专属套餐地址，不扣普通按量 API 余额）---
    {"id": "glm_coding", "name": "智谱 GLM Coding Plan", "kind": "http", "group": "coding_plan", "base_url": "https://open.bigmodel.cn/api/coding/paas/v4/chat/completions", "model": "glm-4.7", "key_env": "ZHIPU_API_KEY", "vision": False, "note": "智谱 Coding 套餐专属通道，不扣普通按量余额"},
    {"id": "bailian_coding", "name": "阿里云百炼 Coding Plan", "kind": "http", "group": "coding_plan", "base_url": "https://coding.dashscope.aliyuncs.com/v1/chat/completions", "model": "qwen3-coder-plus", "key_env": "DASHSCOPE_API_KEY", "vision": False, "note": "阿里云百炼 Coding Plan 专属通道"},
    {"id": "ark_coding", "name": "火山方舟 Coding Plan", "kind": "http", "group": "coding_plan", "base_url": "https://ark.cn-beijing.volces.com/api/coding/v3/chat/completions", "model": "", "key_env": "ARK_API_KEY", "vision": False, "note": "火山方舟 Coding 套餐专属通道（填套餐模型名或接入点）"},
    {"id": "kimi_coding", "name": "Kimi Coding 套餐", "kind": "http", "group": "coding_plan", "base_url": "https://api.kimi.com/coding/v1/chat/completions", "model": "kimi-for-coding", "key_env": "MOONSHOT_API_KEY", "vision": False, "note": "Kimi Coding / Token 套餐专属通道"},
    {"id": "minimax_coding", "name": "MiniMax Coding 套餐", "kind": "http", "group": "coding_plan", "base_url": "https://api.minimaxi.com/v1/chat/completions", "model": "MiniMax-M2.5", "key_env": "MINIMAX_API_KEY", "vision": False, "note": "MiniMax Token / Coding 套餐通道"},
    # --- 常规按量 API ---
    {"id": "kimi", "name": "Kimi（月之暗面）", "kind": "http", "group": "api", "base_url": "https://api.moonshot.cn/v1/chat/completions", "model": "kimi-k3", "key_env": "MOONSHOT_API_KEY", "vision": False, "note": "长文、中文写作"},
    {"id": "qwen", "name": "通义千问（阿里百炼）", "kind": "http", "group": "api", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions", "model": "qwen-plus", "key_env": "DASHSCOPE_API_KEY", "vision": False, "note": "中文写作、便宜"},
    {"id": "qwen_vl", "name": "通义千问 VL（视觉）", "kind": "http", "group": "api", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions", "model": "qwen-vl-max", "key_env": "DASHSCOPE_API_KEY", "vision": True, "note": "能看图：深度拆解、AI 挑片"},
    {"id": "doubao", "name": "豆包（火山方舟）", "kind": "http", "group": "api", "base_url": "https://ark.cn-beijing.volces.com/api/v3/chat/completions", "model": "", "key_env": "ARK_API_KEY", "vision": False, "note": "模型名填控制台里的接入点 ID 或模型 ID"},
    {"id": "openai", "name": "OpenAI", "kind": "http", "group": "api", "base_url": "https://api.openai.com/v1/chat/completions", "model": "", "key_env": "OPENAI_API_KEY", "vision": True, "note": "要能访问海外网络"},
    {"id": "siliconflow", "name": "硅基流动", "kind": "http", "group": "api", "base_url": "https://api.siliconflow.cn/v1/chat/completions", "model": "", "key_env": "SILICONFLOW_API_KEY", "vision": False, "note": "一个 Key 用多家开源模型"},
    {"id": "openrouter", "name": "OpenRouter", "kind": "http", "group": "api", "base_url": "https://openrouter.ai/api/v1/chat/completions", "model": "", "key_env": "OPENROUTER_API_KEY", "vision": False, "note": "一个 Key 用海外多家模型"},
    {"id": "custom", "name": "自定义（OpenAI 兼容）", "kind": "http", "group": "api", "base_url": "", "model": "", "key_env": "", "vision": False, "note": "其他兼容 OpenAI 接口的服务"},
]

TASKS = {   # 任务 → 中文名、默认服务商
    "voice": ("口播稿", "deepseek"), "director": ("导演稿", "deepseek"), "publish": ("发布文案", "deepseek"),
    "cover": ("封面提示词", "deepseek"), "teardown": ("AI 拆解报告", "deepseek"), "fit": ("对标检测", "deepseek"),
    "deep": ("深度拆解（看图）", "glm"), "review": ("复盘结论", "deepseek"), "intake": ("首页理解输入", "deepseek"),
    "learn": ("学偏好", "deepseek"), "revise": ("按要求改稿", "deepseek"),   # 12-15：从 voice 拆出来，日志和设置页能分开看、分开调
    "screen": ("找录屏起点", "deepseek"), "motion": ("默认动效（版式匹配）", "deepseek"), "rework": ("成片重剪方案", "deepseek"),   # 12-15 项目模块：素材驱动
    "motion_html": ("AI 动效（自由 HTML）", ""),   # 自由编写 HTML/SVG/GSAP 动效；留空则跟随默认模型
    "titles": ("重起标题", "deepseek"),   # 12-17：口播稿的标题没过程序自检时，只重起标题和封面大字
    "project_agent": ("项目导演 Agent", "deepseek"),   # 项目页底部悬浮 Agent，支持自然语言改时间线/运镜/配图/版式
    "caption_translate": ("字幕翻译", ""),   # 双语字幕翻译模型；留空则自动跟随默认模型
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
    raw_tasks = c.get("tasks") or {}
    tasks = {k: (raw_tasks[k] if k in raw_tasks and raw_tasks[k] is not None else d) for k, (_, d) in TASKS.items()}
    for k, (_, d) in TASKS.items():
        if d and not tasks.get(k):
            tasks[k] = d
    return {"providers": prov, "tasks": tasks}


def save_config(b):
    """设置页保存：只改传进来的字段。key 传空字符串 = 不改；传 "-" = 清掉。"""
    c = _read(CONF, {}) or {}
    c.setdefault("providers", {}); c.setdefault("tasks", {})
    for k, v in (b.get("providers") or {}).items():
        cur = c["providers"].setdefault(k, {})
        for f in ("name", "base_url", "key_env", "vision", "max_tokens", "thinking", "json_object", "kind", "group", "cli"):
            if f in v and v[f] not in (None, ""): cur[f] = v[f]
        # model 和 cli_cmd 允许显式清空（比如 CLI 留空用默认模型/自动查找路径）
        for f in ("model", "cli_cmd"):
            if f in v and v[f] is not None: cur[f] = str(v[f]).strip()
        if v.get("key") == "-": cur.pop("key", None)
        elif v.get("key"): cur["key"] = v["key"].strip()
    for k, v in (b.get("tasks") or {}).items():
        if k not in TASKS: continue
        if v == "" and TASKS[k][1] == "":
            c["tasks"][k] = ""
        elif v:
            c["tasks"][k] = v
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


_SHELL_PATH_CACHE = None


def _shell_path():
    """读取用户登录/交互 shell 的完整 PATH（缓存一次），避免双击启动漏掉 nvm / pnpm / mise / .zshrc 里的命令。"""
    global _SHELL_PATH_CACHE
    if _SHELL_PATH_CACHE is not None:
        return _SHELL_PATH_CACHE
    out = ""
    for args in (["/bin/zsh", "-ilc", 'printf "%s" "$PATH"'], ["/bin/zsh", "-lc", 'printf "%s" "$PATH"']):
        try:
            r = subprocess.run(args, capture_output=True, text=True, timeout=4)
            cand = (r.stdout or "").strip().splitlines()
            if cand and os.pathsep in cand[-1]:
                out = cand[-1].strip()
                break
        except Exception:
            continue
    _SHELL_PATH_CACHE = out
    return out


def _expanded_env():
    """构造包含用户 shell PATH + Homebrew / nvm / pnpm / Codex.app 等常见目录的环境变量。"""
    env = os.environ.copy()
    home = str(Path.home())
    extra = [
        "/opt/homebrew/bin", "/usr/local/bin",
        f"{home}/.local/bin", f"{home}/.npm-global/bin", f"{home}/.bun/bin",
        f"{home}/.volta/bin", f"{home}/.claude/local", f"{home}/.codex/bin",
        f"{home}/Library/pnpm", f"{home}/.local/share/pnpm", f"{home}/.pnpm-global/bin",
        f"{home}/.yarn/bin", f"{home}/.cargo/bin",
        f"{home}/.mise/shims", f"{home}/.local/share/mise/shims",
        f"{home}/.asdf/shims", f"{home}/.nodenv/shims",
        "/Applications/Codex.app/Contents/Resources",
    ]
    for pat in (
        f"{home}/.nvm/versions/node/*/bin",
        f"{home}/.fnm/node-versions/*/installation/bin",
        f"{home}/.local/share/fnm/node-versions/*/installation/bin",
        f"{home}/Library/Application Support/fnm/node-versions/*/installation/bin",
    ):
        extra.extend(sorted(glob.glob(pat), reverse=True))
    sh_p = _shell_path()
    cur = env.get("PATH", "")
    raw_parts = (sh_p.split(os.pathsep) if sh_p else []) + extra + cur.split(os.pathsep)
    parts = [x for x in raw_parts if x and os.path.isdir(x)]
    seen = []
    for x in parts:
        if x not in seen: seen.append(x)
    env["PATH"] = os.pathsep.join(seen)
    return env


def resolve_cli(p):
    """解析本地 Agent CLI 可执行文件路径（支持多别名探测）；返回 (found, path_or_cmd)。"""
    env = _expanded_env()
    custom = (p.get("cli_cmd") or "").strip()
    cli = (p.get("cli") or "").strip()
    if custom:
        toks = shlex.split(custom)
        if not toks: return False, ""
        exe = os.path.expanduser(toks[0])
        if os.path.isabs(exe) and os.path.isfile(exe) and os.access(exe, os.X_OK):
            return True, exe
        found = shutil.which(exe, path=env["PATH"])
        return bool(found), found or exe
    if cli and cli != "custom":
        cands = CLI_BIN_ALIASES.get(cli) or [cli]
        for name in cands:
            found = shutil.which(name, path=env["PATH"])
            if found: return True, found
        return False, cands[0]
    return False, ""


def public_config():
    """给设置页看：Key 只露后 4 位；CLI 模式同时返回本机命令探测结果。"""
    c = config()
    def_pid = c["tasks"].get("voice") or "deepseek"
    out = {"providers": {}, "tasks": c["tasks"], "task_names": {k: n for k, (n, _) in TASKS.items()}, "default_provider": def_pid}
    for k, p in c["providers"].items():
        is_cli = p.get("kind") == "cli"
        if is_cli:
            found, cpath = resolve_cli(p)
            out["providers"][k] = {
                **{f: p.get(f) for f in ("name", "base_url", "model", "key_env", "vision", "max_tokens", "kind", "group", "cli", "cli_cmd")},
                "builtin": k in PROVIDERS_DEFAULT,
                "has_key": found, "key_tail": "", "key_src": cpath if found else "",
                "cli_found": found, "cli_path": cpath,
            }
        else:
            key, src = key_of(k, p)
            out["providers"][k] = {
                **{f: p.get(f) for f in ("name", "base_url", "model", "key_env", "vision", "max_tokens", "kind", "group", "cli", "cli_cmd")},
                "builtin": k in PROVIDERS_DEFAULT,
                "has_key": bool(key), "key_tail": key[-4:] if key else "", "key_src": src,
            }
    presets_out = []
    for x in PRESETS:
        item = dict(x)
        if item.get("kind") == "cli" and item.get("cli") != "custom":
            found, cpath = resolve_cli(item)
            item["cli_found"] = found
            item["cli_path"] = cpath
        presets_out.append(item)
    out["usage"] = usage_summary(); out["presets"] = presets_out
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


def _flatten_messages_for_cli(messages, json_mode=False):
    parts = []
    for m in messages:
        role = (m.get("role") or "user").upper()
        content = m.get("content")
        if isinstance(content, list):
            txt = "\n".join(x.get("text", "") for x in content if isinstance(x, dict) and x.get("type") == "text")
        else:
            txt = str(content or "")
        if txt.strip():
            parts.append(f"[{role}]\n{txt.strip()}")
    if json_mode:
        parts.append("[FORMAT REQUIREMENT]\n只输出一个合法 JSON 对象，不要输出任何额外说明或代码块围栏。")
    return "\n\n".join(parts)


def _chat_cli(task, pid, p, messages, json_mode=False, on_text=None, timeout=240):
    """通过本机 Agent CLI 订阅执行对话（Claude Code / Codex / Gemini CLI / OpenCode / 自定义）。"""
    found, exe = resolve_cli(p)
    cli = (p.get("cli") or "").strip()
    custom = (p.get("cli_cmd") or "").strip()
    model = (p.get("model") or "").strip()
    if not found:
        hint = f"未检测到本地命令「{exe or cli or 'CLI'}」：请先在本机终端安装并登录，或在「常用设置 → AI 模型」填写完整可执行路径。"
        raise AIError(hint)
    prompt = _flatten_messages_for_cli(messages, json_mode=json_mode)
    env = _expanded_env()
    use_stdin = True
    if custom and (cli == "custom" or " " in custom):
        has_p = "{prompt}" in custom
        toks = [t.replace("{model}", model).replace("{prompt}", prompt) for t in shlex.split(custom)]
        toks[0] = exe
        argv = [t for t in toks if t != ""]
        if has_p: use_stdin = False
    elif cli == "claude":
        argv = [exe, "--output-format", "text", "--tools", ""]
        if model: argv += ["--model", model]
        argv.append("-p")
    elif cli == "agy":
        argv = [exe, "--output-format", "text"]
        if model: argv += ["--model", model]
        argv.append(f"-p={prompt}")
        use_stdin = False
    elif cli == "codex":
        argv = [exe, "exec", "--skip-git-repo-check"]
        if model: argv += ["-m", model]
        argv.append("-")
    elif cli == "gemini":
        argv = [exe, "-p", ""]
        if model: argv += ["-m", model]
    elif cli == "kiro":
        argv = [exe, "chat", "--no-interactive"]
        if model: argv += ["--model", model]
    elif cli == "amp":
        argv = [exe, "-x"]
        if model: argv += ["--model", model]
    elif cli == "copilot":
        argv = [exe, "-p", prompt]
        if model: argv += ["--model", model]
        use_stdin = False
    elif cli == "trae":
        bname = os.path.basename(exe).lower()
        if bname == "trae-cli":
            argv = [exe, "run", prompt]
            if model: argv += ["--model", model]
        else:
            argv = [exe, "exec", "--skip-git-repo-check"]
            if model: argv += ["-m", model]
            argv.append(prompt)
        use_stdin = False
    elif cli == "zcode":
        argv = [exe, "--prompt", prompt]
        if model: argv += ["--model", model]
        use_stdin = False
    elif cli in ("codebuddy", "qoder", "cursor", "cline"):
        argv = [exe, "-p", prompt]
        if model and cli != "cline": argv += ["--model", model]
        use_stdin = False
    elif cli in ("qwen", "kimi", "iflow"):
        argv = [exe, "-p", prompt]
        if model: argv += ["-m", model]
        use_stdin = False
    elif cli in ("opencode", "crush"):
        argv = [exe, "run"]
        if model: argv += ["-m", model]
        argv.append(prompt)
        use_stdin = False
    elif cli == "droid":
        argv = [exe, "exec", prompt]
        if model: argv += ["-m", model]
        use_stdin = False
    elif cli == "goose":
        argv = [exe, "run", "-t", prompt]
        use_stdin = False
    elif cli == "auggie":
        argv = [exe, "--print", prompt]
        if model: argv += ["--model", model]
        use_stdin = False
    elif cli == "aider":
        argv = [exe, "--message", prompt, "--yes", "--no-auto-commits"]
        if model: argv += ["--model", model]
        use_stdin = False
    else:
        argv = [exe, "-p", prompt]
        if model: argv += ["--model", model]
        use_stdin = False

    t0 = time.time()
    try:
        r = subprocess.run(
            argv,
            input=(prompt if use_stdin else None),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired:
        _log(task, f"cli:{cli}:{model or 'default'}", {}, time.time() - t0, False, "CLI 超时")
        raise AIError(f"本地 Agent CLI（{p.get('name', pid)}）响应超时（>{timeout}s）")
    except Exception as e:
        _log(task, f"cli:{cli}:{model or 'default'}", {}, time.time() - t0, False, str(e))
        raise AIError(f"启动本地 Agent CLI 失败：{e}")

    out = (r.stdout or "").strip()
    err = (r.stderr or "").strip()
    if r.returncode != 0:
        detail = (err or out)[:400]
        _log(task, f"cli:{cli}:{model or 'default'}", {}, time.time() - t0, False, detail)
        raise AIError(f"本地 Agent CLI 执行失败（exit {r.returncode}）：{detail or '请先在终端确认已登录该订阅账号'}")
    if not out:
        _log(task, f"cli:{cli}:{model or 'default'}", {}, time.time() - t0, False, "空输出")
        raise AIError(f"本地 Agent CLI 返回了空内容：{err[:200]}")
    cleaned = strip_think(out)
    if on_text: on_text(cleaned)
    _log(task, f"cli:{cli}:{model or 'default'}", {}, time.time() - t0, True)
    return cleaned


def chat(task, messages, json_mode=False, on_text=None, max_tokens=None, temperature=0.4, timeout=300, provider=None, max_rounds=3):
    """调一次模型，返回完整文本。on_text(累计文本) 用于流式显示。输出被截断时自动「接着写」最多 max_rounds 轮。"""
    c = config(); pid = provider or c["tasks"].get(task) or (c["tasks"].get("motion") if task == "motion_html" else "") or c["tasks"].get("voice") or "deepseek"
    p = c["providers"].get(pid)
    if not p: raise AIError(f"没有配置服务商「{pid}」")
    if p.get("kind") == "cli":
        return _chat_cli(task, pid, p, messages, json_mode=json_mode, on_text=on_text, timeout=timeout)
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
    全部重试仍失败时，把最后一次原始输出存到 ~/.opencut/last_parse_fail_<task>.txt 方便诊断。"""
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
