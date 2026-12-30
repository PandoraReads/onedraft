"""OneDraft · AI 模型层（12-10）：工作台直接调模型，写稿、拆解、检测都在这里走。

- 接口：OpenAI 兼容的 /chat/completions（DeepSeek、智谱 GLM、Kimi、通义、豆包、OpenAI 都是这种）。
- 默认模型、七个功能和独立任务分配由 model_routes 统一解析。
- 配置：<配置目录>/ai_config.json（不在项目文件夹里，Key 不会跟着项目走；配置目录见 od_paths.py，设置页「关于」里能看到）。
  连接保存在 providers，分配保存在 routing，旧版 tasks 在首次保存时迁移。
- Key：先读配置里填的；没填就读环境变量（如 DEEPSEEK_API_KEY）。
  （可选）config.json 里把 scan_shell_keys 设为 true，才会去 ~/.zshrc 等文件里找 export 那一行；默认关闭。
- 每次调用记到 <配置目录>/ai_usage.jsonl（任务、模型、token、耗时），设置页能看累计。
"""
import base64, glob, json, os, re, shlex, shutil, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
import tempfile
import threading
if __package__:
    from . import model_routes as routes, model_usage as usage_log
else:
    import model_routes as routes
    import model_usage as usage_log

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

TASKS = routes.TASKS
_save_lock = threading.Lock()


class AIError(RuntimeError):
    pass


def _raw_config():
    if not CONF.exists():
        return {}
    raw = json.loads(CONF.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("模型配置文件无法解析，原文件已保留")
    return raw


def _providers(raw):
    return {
        **PROVIDERS_DEFAULT,
        **{k: {**PROVIDERS_DEFAULT.get(k, {}), **v} for k, v in raw.get("providers", {}).items()},
    }


def config():
    raw = _raw_config()
    routing = routes.read(raw)
    return {
        "providers": _providers(raw),
        "routing": routing,
        "legacy": bool(raw and "routing" not in raw),
        "tasks": {k: routes.resolve(routing, k)[0] for k in TASKS},
    }


def preview(routing):
    c = config()
    routes.validate(routing, c["providers"], c["routing"])
    return routes.describe(routing, _public_providers(c))


def _provider_update(cur, fields):
    if not isinstance(fields, dict):
        raise ValueError("请检查模型连接")
    allowed = (
        "name",
        "base_url",
        "key_env",
        "vision",
        "max_tokens",
        "thinking",
        "json_object",
        "kind",
        "group",
        "cli",
        "model",
        "cli_cmd",
        "key",
    )
    selected = {
        k: v for k, v in fields.items() if k in allowed and (v not in (None, "") or k in ("model", "cli_cmd"))
    }
    for k, v in selected.items():
        if k in ("vision", "json_object"):
            if not isinstance(v, bool):
                raise ValueError("请检查连接能力")
        elif k == "max_tokens":
            if not isinstance(v, int) or v <= 0:
                raise ValueError("请检查输出长度")
        elif not isinstance(v, str):
            raise ValueError("连接信息必须是文字")
    updated = {**cur, **selected}
    if selected.get("key") == "-":
        return {k: v for k, v in updated.items() if k != "key"}
    return updated


def _save_config(b):
    if (
        not isinstance(b, dict)
        or not isinstance(b.get("providers", {}), dict)
        or not isinstance(b.get("remove", []), list)
    ):
        raise ValueError("请检查模型设置")
    raw = _raw_config()
    prior = routes.read(raw)
    if "tasks" in b:
        known = {v[2] for v in TASKS.values()}
        if not isinstance(b["tasks"], dict) or b["tasks"].keys() - known:
            raise ValueError("未知的旧版任务")
        for pid in b["tasks"].values():
            if not isinstance(pid, str) or (
                pid and pid not in _providers(raw) and pid not in b.get("providers", {})
            ):
                raise ValueError("旧版任务的连接无效")
        if "routing" in raw or "routing" in b:
            raise ValueError("设置页已更新，请刷新")
        prior = routes.read({**raw, "tasks": {**raw.get("tasks", {}), **b["tasks"]}})
    routing = b.get("routing", prior)
    previous = raw.get("providers", {})
    changed = b.get("providers", {})
    if any(
        not isinstance(k, str)
        or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,100}", k)
        or k in ("__proto__", "constructor", "prototype")
        for k in [*changed, *b.get("remove", [])]
    ):
        raise ValueError("连接编号无效")
    providers = {**previous, **{k: _provider_update(previous.get(k, {}), v) for k, v in changed.items()}}
    removed = set(b.get("remove", [])) - PROVIDERS_DEFAULT.keys()
    keep = {k: v for k, v in providers.items() if k not in removed}
    routes.validate(routing, _providers({"providers": keep}), prior)
    used = {routing["text"], routing["vision"], *routing["tasks"].values(), *routing["groups"].values()}
    if removed & used:
        raise ValueError("该连接仍在使用，请先更改默认模型或功能分配并保存")
    updated = {**raw, "providers": keep, "routing": routing}
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    if raw and "routing" not in raw:
        backup = CONF.with_name(f"{CONF.name}.{time.time_ns()}.bak")
        with os.fdopen(os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
            f.write(CONF.read_bytes())
    fd, name = tempfile.mkstemp(dir=CONF_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(updated, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, CONF)
    finally:
        Path(name).unlink(missing_ok=True)


def save_config(b):
    with _save_lock:
        _save_config(b)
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


def _public_providers(c):
    out = {"providers": {}}
    for k, p in c["providers"].items():
        is_cli = p.get("kind") == "cli"
        if is_cli:
            found, cpath = resolve_cli(p)
            out["providers"][k] = {
                **{
                    f: p.get(f)
                    for f in (
                        "name",
                        "base_url",
                        "model",
                        "key_env",
                        "vision",
                        "max_tokens",
                        "kind",
                        "group",
                        "cli",
                        "cli_cmd",
                    )
                },
                "builtin": k in PROVIDERS_DEFAULT,
                "has_key": found,
                "key_tail": "",
                "key_src": cpath if found else "",
                "cli_found": found,
                "cli_path": cpath,
            }
        else:
            key, src = key_of(k, p)
            out["providers"][k] = {
                **{
                    f: p.get(f)
                    for f in (
                        "name",
                        "base_url",
                        "model",
                        "key_env",
                        "vision",
                        "max_tokens",
                        "kind",
                        "group",
                        "cli",
                        "cli_cmd",
                    )
                },
                "builtin": k in PROVIDERS_DEFAULT,
                "has_key": bool(key),
                "key_tail": key[-4:] if key else "",
                "key_src": src,
            }
    return out["providers"]


def public_config():
    c = config()
    out = {
        **c,
        "providers": _public_providers(c),
        "default_provider": c["routing"]["text"],
        "groups": routes.GROUPS,
        "task_names": {t: v[1] for t, v in TASKS.items()},
    }
    out["routes"] = routes.describe(c["routing"], out["providers"])
    presets_out = []
    for x in PRESETS:
        item = dict(x)
        if item.get("kind") == "cli" and item.get("cli") != "custom":
            found, cpath = resolve_cli(item)
            item["cli_found"] = found
            item["cli_path"] = cpath
        presets_out.append(item)
    out["usage"], out["recent"] = usage_log.history(USAGE)
    out["presets"] = presets_out
    return out


def usage_summary():
    return usage_log.history(USAGE)[0]


def _log(task, model, u, secs, ok, err="", continuation=0):
    usage_log.log(USAGE, task, model, u or {}, secs, ok, continuation)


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
        usage_log.log(USAGE, task, model, {}, 0, False, skipped="未检测到本地命令")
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


def chat(
    task,
    messages,
    json_mode=False,
    on_text=None,
    max_tokens=None,
    temperature=0.4,
    timeout=300,
    provider=None,
    max_rounds=3,
    confirmed=False,
    retry=0,
    batch=0,
):
    c = config()
    if provider is not None and not isinstance(provider, str):
        raise AIError("请选择有效的连接")
    if task == "test" and provider:
        pid, source = provider, "测试连接"
    elif task in TASKS:
        pid, source = routes.resolve(c["routing"], task)
        if provider:
            if task != "project_agent":
                raise AIError("该任务不支持临时切换模型")
            pid, source = provider, "本次指定"
    else:
        raise AIError("未注册的模型任务")
    import sys as _sys
    production=getattr(_sys.modules.get("studio"),"for_task",None)
    choice=production(task) if production else None
    if choice:
        pid,source=choice,"本次制作指定"
    with usage_log.request(pid, source, retry, batch):
        p = c["providers"].get(pid)

        def stop(message):
            usage_log.log(USAGE, task, "", {}, 0, False, skipped=message)
            raise AIError(message)

        if task in routes.CONFIRM and confirmed is not True:
            stop("请确认本次审片")
        if not pid:
            stop("该功能已关闭" if source == "已关闭" else "请先在常用设置中指定模型")
        if not p:
            stop("指定的连接已不存在，请重新选择")
        if production:
            _sys.modules["studio"].gate(task,pid,p)
        images = any(
            isinstance(m.get("content"), list)
            and any(
                isinstance(v, dict) and v.get("type") in ("image_url", "image", "input_image") for v in m["content"]
            )
            for m in messages
        )
        if (task in routes.VISION or images) and not routes.supports_images(p):
            stop("所选连接不能传图，请指定支持图片的模型")
        if task in routes.VISION and not images:
            stop("没有可供分析的图片")
        key = None
        if p.get("kind") != "cli":
            key, _ = key_of(pid, p)
            if not key or not p.get("model") or not p.get("base_url"):
                stop("连接未就绪，请检查密钥、地址和模型名")
        with usage_log.operation():
            return _send(
                task, pid, p, key, messages, json_mode, on_text, max_tokens, temperature, timeout, max_rounds
            )


def _send(task, pid, p, key, messages, json_mode, on_text, max_tokens, temperature, timeout, max_rounds):

    if p.get("kind") == "cli":
        return _chat_cli(task, pid, p, messages, json_mode=json_mode, on_text=on_text, timeout=timeout)
    msgs, full = list(messages), ""
    for rnd in range(max_rounds):
        t0, usage = time.time(), {}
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
        except AIError:
            _log(task, p["model"], usage, time.time() - t0, False, continuation=rnd)
            raise
        except Exception as e:
            _log(task, p["model"], usage, time.time() - t0, False, continuation=rnd)
            raise AIError(f"模型调用中断：{e}")
        _log(task, p["model"], usage, time.time() - t0, True, continuation=rnd)
        full += piece
        if finish != "length": break
        msgs = msgs + [{"role": "assistant", "content": piece}, {"role": "user", "content": "输出被截断了。请从断开的地方原样接着往下写，不要重复已经写过的内容，不要加任何解释。"}]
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
    with usage_log.operation():
        return _json_request(task,messages,on_text,retries,**kw)


def _json_request(task, messages, on_text, retries, **kw):
    """12-15：messages 已经拼好时用的 JSON 版本（带图的多模态调用走这里）；解析失败会把输出带回去重试。
    全部重试仍失败时，把最后一次原始输出存到 ~/.opencut/last_parse_fail_<task>.txt 方便诊断。"""
    msgs = list(messages); last = None
    for retry in range(retries + 1):
        txt = chat(task, msgs, json_mode=True, on_text=on_text, retry=retry, **kw)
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
    if not isinstance(pid,str) or not pid:
        raise ValueError("请指定测试连接")
    t0 = time.time()
    txt = chat("test", [{"role": "user", "content": "只回复两个字：收到"}], provider=pid, max_tokens=400, timeout=90, max_rounds=1)
    return {"ok": True, "reply": txt[:50], "secs": round(time.time() - t0, 1)}
