"""OneDraft 统一路径与配置解析：区分「只读程序资源」与「可写用户数据 / 配置」。

- CODE_ROOT：程序资源根目录（engine/、motion/、workbench/web、prompts 等只读文件）。
  源码运行时取仓库根目录；打包成 .app 时指向包内 Resources（只读）。
- DATA_ROOT：可写的项目与素材库（projects/、scripts/、breakdown/、_work/、_inbox/、collect/）。
  源码运行默认放仓库根目录（可用 ONEDRAFT_DATA_DIR 覆盖）；macOS 应用版默认放 ~/Documents/OneDraft。
- CONF_DIR：API Key、账号登录态、素材缓存、用户配置覆盖等私有数据。
  源码运行默认 ~/.onedraft；macOS 应用版默认 ~/Library/Application Support/OneDraft（可用 ONEDRAFT_HOME 覆盖）。

配置分两层：包内 workbench/config.json 是默认值（只读），CONF_DIR/config.json 是用户在设置页改过的值，读取时后者覆盖前者。
"""
import json
import locale
import os
import sys
from pathlib import Path

IS_FROZEN = bool(getattr(sys, "frozen", False)) or os.environ.get("ONEDRAFT_DESKTOP") == "1"


def _env_path(name):
    v = os.environ.get(name)
    return Path(v).expanduser() if v else None


def _code_root():
    """程序目录（只读资源：workbench/ engine/ motion/ bin/ chromium/ models/）。"""
    if _env_path("ONEDRAFT_CODE_ROOT"): return _env_path("ONEDRAFT_CODE_ROOT")
    if not hasattr(sys, "_MEIPASS"): return Path(__file__).resolve().parents[1]
    # macOS 应用包：PyInstaller 的依赖在 Contents/Frameworks（sys._MEIPASS 指的是那里），
    # OneDraft 自己的代码、ffmpeg、Chromium、模型在 Contents/Resources；前者里只有指向后者代码的软链接。
    if sys.platform == "darwin":
        res = Path(sys.executable).resolve().parent.parent / "Resources"
        if (res / "workbench" / "od_paths.py").is_file(): return res
    return Path(sys._MEIPASS)


CODE_ROOT = _code_root().resolve()

DATA_ROOT = (_env_path("ONEDRAFT_DATA_DIR") or (Path.home() / "Documents" / "OneDraft" if IS_FROZEN else CODE_ROOT)).resolve()

if IS_FROZEN and sys.platform == "darwin":
    _default_conf = Path.home() / "Library" / "Application Support" / "OneDraft"
else:
    _default_conf = Path.home() / ".onedraft"
CONF_DIR = (_env_path("ONEDRAFT_HOME") or _default_conf).resolve()

BUNDLE_MODELS = CODE_ROOT / "models"
MODELS_DIR = (
    _env_path("ONEDRAFT_MODELS") or _env_path("OC_MODELS")
    or (BUNDLE_MODELS if (BUNDLE_MODELS / "asr").exists() else CONF_DIR / "models")
).resolve()

PROJECTS = DATA_ROOT / "projects"
SCRIPTS = DATA_ROOT / "scripts"
BREAKDOWN = DATA_ROOT / "breakdown"
INBOX = DATA_ROOT / "_inbox"
WORK = DATA_ROOT / "_work"
DATA = DATA_ROOT / "_data"
COLLECT_DIR = DATA_ROOT / "collect"

# timeline.json / meta.json 里相对路径的约定：以这些名字开头的属于用户数据（按数据目录解析），其余属于程序资源（按程序目录解析）
DATA_TOP = ("projects", "scripts", "breakdown", "_inbox", "_work", "_data", "collect", "data")


def rel(p):
    """用户数据的路径写成相对数据目录的形式（给 timeline.json / meta.json 用，换机器 / 挪目录不失效）；不在数据目录下就写绝对路径。"""
    q = Path(p)
    if not q.is_absolute(): return str(q)
    try: return q.resolve().relative_to(DATA_ROOT).as_posix()
    except ValueError: return str(q)


def resolve(p):
    """timeline.json / meta.json 里的路径：绝对路径原样；相对路径按顶层目录名判断属于用户数据还是程序资源。"""
    if os.path.isabs(p): return p
    top = Path(p).parts[0] if Path(p).parts else ""
    if top in DATA_TOP: return str(DATA_ROOT / p)
    f = CODE_ROOT / p
    return str(f) if f.exists() else str(DATA_ROOT / p)

DEFAULT_CFG_FILE = CODE_ROOT / "workbench" / "config.json"

# 渲染版式用的浏览器。应用版：desktop/build_macos.sh 把 Playwright 的 Chromium 放在程序目录的 chromium/ 下；源码运行：先用系统里的 Chrome，没有再用 Playwright 自己下载的
CHROME_CANDIDATES = [os.environ.get("CHROME", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                     "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
                     str(Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"),
                     "C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"]
BUNDLED_CHROMIUM = CODE_ROOT / "chromium"


def bundled_chromium():
    """应用版包内置的 Chromium 可执行文件；没有返回 None。"""
    if not IS_FROZEN or not BUNDLED_CHROMIUM.exists(): return None
    # Playwright 的构建有时叫 Chromium.app，有时叫 Google Chrome for Testing.app：可执行文件和 .app 同名
    for app in sorted(BUNDLED_CHROMIUM.glob("chromium*/chrome-mac*/*.app")):
        exe = app / "Contents" / "MacOS" / app.stem
        if exe.is_file(): return str(exe)
    return None


def chrome_exe():
    """渲染版式用哪个浏览器：内置的 → 系统里的 Chrome（环境变量 CHROME 可以指定）→ None（用 Playwright 自己下载的 Chromium）。"""
    exe = bundled_chromium()
    if exe: return exe
    for c in CHROME_CANDIDATES:
        if c and os.path.exists(c): return c
    return None


class _LaunchedBrowser:
    """让 launch_persistent_context 的返回值用起来和 Browser 一样：new_page(viewport=...) / close() / with。
    BrowserContext.new_page() 不收 viewport，这里先建页再 set_viewport_size；close() 时把临时 profile 目录删掉。"""

    def __init__(self, ctx, prof):
        self._ctx, self._prof = ctx, prof

    def new_page(self, **kw):
        vp = kw.pop("viewport", None)
        pg = self._ctx.new_page(**kw)
        if vp: pg.set_viewport_size(vp)
        return pg

    def close(self):
        try: self._ctx.close()
        finally:
            import shutil
            shutil.rmtree(self._prof, ignore_errors=True)

    def __getattr__(self, name):
        return getattr(self._ctx, name)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def launch_chromium(pw, **kw):
    """后台起一个 Chromium / Chrome 打开本地页面。版式渲染、封面、截图都走这里，别处不用各自找浏览器。"""
    import tempfile
    kw = {"headless": True, "args": ["--allow-file-access-from-files", "--hide-scrollbars", "--force-color-profile=srgb", "--no-sandbox"], **kw}
    # 数据目录必须在包外：包是只读的（公证后往里写任何东西都会破坏签名），Chromium 默认会往 .app 里写首跑标记 / 配置。
    # Playwright 1.65+ 不允许在 launch(args) 里传 --user-data-dir，改用 launch_persistent_context(user_data_dir, ...)；
    # 每次起独立临时目录，避免并发渲染抢同一份 profile 的 SingletonLock，关掉时自动清理。
    WORK.mkdir(parents=True, exist_ok=True)
    prof = Path(tempfile.mkdtemp(prefix="chromium-profile-", dir=str(WORK)))
    kw["args"] = list(kw["args"]) + ["--crash-dumps-dir=" + str(prof)]
    exe = chrome_exe()
    if exe: kw["executable_path"] = exe
    try:
        ctx = pw.chromium.launch_persistent_context(str(prof), **kw)
    except Exception:
        import shutil
        shutil.rmtree(prof, ignore_errors=True)
        raise
    return _LaunchedBrowser(ctx, prof)


USER_CFG_FILE = CONF_DIR / "config.json"


def ensure_utf8_locale():
    """进程里不是 UTF-8 locale 时补一个，返回现在用的是什么。

    从 Finder 双击启动的图形应用没有 LANG，C 库停在 C locale：libmediainfo 这类按 locale 解释文件名的库
    就打不开带中文的路径（pymediainfo 读素材时长会失败，「推送剪映」跟着失败）。只改环境变量不够，
    进程起来之后再改 C 库不认，要直接切当前进程的 locale；环境变量也补上，子进程跟着生效。"""
    try:
        cur = locale.setlocale(locale.LC_CTYPE) or ""
        if not cur.upper().endswith("UTF-8"):
            for name in ("en_US.UTF-8", "C.UTF-8", "zh_CN.UTF-8"):
                try:
                    cur = locale.setlocale(locale.LC_CTYPE, name) or ""
                    break
                except locale.Error:
                    continue
        if cur.upper().endswith("UTF-8"): os.environ.setdefault("LC_CTYPE", cur)
        return cur
    except Exception:
        return ""

# 包内置的素材库（标题公式 / 封面模板 / 开头模式 / 结构模板 / 包装预设 / 动效），用户自己拆解攒的放 DATA_ROOT/breakdown/library
LIBRARY_KEYS = ("title_formulas", "cover_templates", "opening_patterns", "structures", "packaging_presets", "motion_effects")


def ensure_dirs():
    for d in (DATA_ROOT, PROJECTS, SCRIPTS, BREAKDOWN, INBOX, WORK, DATA, CONF_DIR):
        d.mkdir(parents=True, exist_ok=True)


def _load(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return {}


def cfg():
    """合并后的配置：包内默认值 + 用户覆盖。"""
    c = _load(DEFAULT_CFG_FILE)
    c.update(_load(USER_CFG_FILE))
    return c


def save_cfg(c):
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    USER_CFG_FILE.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def preset_path(key):
    """可编辑的预设（looks / sfx_rules / vocab）：用户改过的存 CONF_DIR/presets，没改过用包内默认。"""
    ov = CONF_DIR / "presets" / f"{key}.json"
    return ov if ov.exists() else CODE_ROOT / "engine" / "presets" / f"{key}.json"


def library_path(key):
    """素材库条目：用户自己攒的优先，没有就用包内置的。"""
    uf = BREAKDOWN / "library" / f"{key}.json"
    return uf if uf.exists() else CODE_ROOT / "engine" / "presets" / "library" / f"{key}.json"


def library_user_path(key):
    """用户素材库文件（可写）：还没有时先用包内置的条目铺一份，之后拆解攒下的新条目都追加到这份里。"""
    import shutil
    uf = BREAKDOWN / "library" / f"{key}.json"
    if not uf.exists():
        bf = CODE_ROOT / "engine" / "presets" / "library" / f"{key}.json"
        uf.parent.mkdir(parents=True, exist_ok=True)
        if bf.exists(): shutil.copy2(bf, uf)
    return uf


def integration_path(key):
    """可选的本机集成（如外部素材库数据库）路径：环境变量 ONEDRAFT_<KEY> 或 config.json 的 integrations.<key>，没配就不启用。"""
    v = os.environ.get("ONEDRAFT_" + key.upper()) or (cfg().get("integrations") or {}).get(key) or ""
    return Path(v).expanduser() if v else None


def setup_path():
    """把自带的 ffmpeg / ffprobe 加到 PATH 最前面（粗剪、合成、烧字幕都用它）。
    应用版：包里 bin/ 的那套（conda-forge 的构建，带 subtitles / drawtext 滤镜）。
    源码运行：setup.sh 装到 .tools/ffmpeg 的那套——只在系统里的 ffmpeg 没带字幕滤镜时才会装（Homebrew 现在的 ffmpeg 就没带），
    没装过就用系统里的。子进程继承 PATH。"""
    for d in (((CODE_ROOT / "bin"),) if IS_FROZEN else (CODE_ROOT / ".tools" / "ffmpeg" / "bin",)):
        if (d / "ffmpeg").is_file():
            cur = os.environ.get("PATH", "")
            if str(d) not in cur.split(os.pathsep): os.environ["PATH"] = str(d) + os.pathsep + cur
            break


def catalog_path(name):
    """motion/catalog 里某个文件实际在哪。应用版的程序目录带着签名、运行时不能改：刷新出来的剪映素材目录
    （jianying_assets.json）写在配置目录的 catalog/ 下，读的时候那里有的优先；没有（这台机器没装剪映，或者还没扫过）
    就用包里打包时带的那份。"""
    ov = CONF_DIR / "catalog" / name
    if IS_FROZEN and ov.is_file(): return ov
    return CODE_ROOT / "motion" / "catalog" / name


def catalog_write_path(name):
    """要重新生成的目录文件写到哪（读的时候用 catalog_path）。"""
    return CONF_DIR / "catalog" / name if IS_FROZEN else CODE_ROOT / "motion" / "catalog" / name


def jianying_drafts_dir():
    """剪映专业版草稿目录：设置页填的 > 环境变量 > 剪映的默认位置（没装剪映时就是这个路径，「推送剪映」会提示找不到目录）。"""
    for c in (os.environ.get("OC_DRAFTS"), cfg().get("drafts_dir")):
        if c: return str(Path(c).expanduser())
    if sys.platform == "win32":   # Windows 版剪映的默认草稿位置（没装剪映时就是这个路径，「推送剪映」会提示找不到目录）
        return str(Path.home() / "AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft")
    return str(Path.home() / "Movies" / "JianyingPro" / "User Data" / "Projects" / "com.lveditor.draft")
