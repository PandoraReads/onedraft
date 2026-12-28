"""OneDraft 统一路径与配置解析：区分「只读程序资源」与「可写用户数据 / 配置」。

- CODE_ROOT：程序资源根目录（engine/、motion/、workbench/web、prompts 等只读文件）。
  源码运行时取仓库根目录；应用版指向包内的程序目录（macOS 是 .app 里的 Resources，Windows 是 _internal，只读）。
- DATA_ROOT：可写的项目与素材库（projects/、scripts/、breakdown/、_work/、_inbox/、collect/）。
  源码运行默认放仓库根目录（可用 ONEDRAFT_DATA_DIR 覆盖）；应用版默认放「文档」里的 OneDraft（macOS 是 ~/Documents/OneDraft）。
- CONF_DIR：API Key、账号登录态、素材缓存、用户配置覆盖等私有数据。
  源码运行默认 ~/.onedraft；应用版 macOS 默认 ~/Library/Application Support/OneDraft，Windows 默认 %LOCALAPPDATA%/OneDraft
  （可用 ONEDRAFT_HOME 覆盖）。

配置分两层：包内 workbench/config.json 是默认值（只读），CONF_DIR/config.json 是用户在设置页改过的值，读取时后者覆盖前者。
"""
import json
import locale
import os
import re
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
    # Windows 版：依赖和 OneDraft 自己的文件一起放在程序目录旁的 _internal（就是 sys._MEIPASS），不用再找
    return Path(sys._MEIPASS)


CODE_ROOT = _code_root().resolve()


def _documents_dir():
    """用户的「文档」文件夹。Windows 上它不一定在 ~/Documents（开了 OneDrive 的文件夹备份时在 OneDrive\\Documents 下），问系统要。"""
    if sys.platform == "win32":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value: return Path(buf.value)   # 5 = CSIDL_PERSONAL（文档）
        except Exception:
            pass
    return Path.home() / "Documents"


DATA_ROOT = (_env_path("ONEDRAFT_DATA_DIR") or (_documents_dir() / "OneDraft" if IS_FROZEN else CODE_ROOT)).resolve()

if IS_FROZEN and sys.platform == "darwin":
    _default_conf = Path.home() / "Library" / "Application Support" / "OneDraft"
elif IS_FROZEN and sys.platform == "win32":   # 程序目录升级时会被整个替换，别的账户也可能用同一份：配置放登录用户自己的 AppData\Local
    _default_conf = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "OneDraft"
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


def ffmpeg_filter_path(p):
    r"""路径写进 ffmpeg 滤镜参数时的写法（subtitles=…，两边的单引号由调用处加）。ffmpeg 读滤镜参数要拆两层，两层里冒号都是选项分隔符、
    引号外面的反斜杠都是转义符、单引号里的字符才算原样（实测 ffmpeg 8）：冒号写成「\:」；单引号在引号里转义不了，要先闭引号、
    转义这个单引号、再开引号，并且留一个反斜杠给第二层（'\'' 前面再加一个 \）——写成这样：it\''\''s；路径里原有的反斜杠写成两个。
    Windows 路径里的反斜杠会被当转义符吃掉（C:\Users 变成 C:Users、\r 变成回车），先换成正斜杠。"""
    s = str(p).replace("\\", "/") if os.name == "nt" else str(p).replace("\\", "\\\\")
    return s.replace("'", "\\'\\''").replace(":", "\\:")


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

# 渲染版式用的浏览器。应用版：打包脚本（desktop/build_macos.sh、build_windows.ps1）把 Playwright 的 Chromium 放在程序目录的 chromium/ 下；源码运行：先用系统里的 Chrome，没有再用 Playwright 自己下载的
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
    for exe in sorted(BUNDLED_CHROMIUM.glob("chromium*/chrome-win*/chrome.exe")):   # Windows：chromium-<版本>/chrome-win/chrome.exe（新版构建叫 chrome-win64）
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
        if not _is_utf8_locale(cur):
            for name in ("en_US.UTF-8", "C.UTF-8", "zh_CN.UTF-8"):
                try:
                    cur = locale.setlocale(locale.LC_CTYPE, name) or ""
                    break
                except locale.Error:
                    continue
        if _is_utf8_locale(cur): os.environ.setdefault("LC_CTYPE", cur)
        return cur
    except Exception:
        return ""


def _is_utf8_locale(name):
    """这个 locale 名字是不是 UTF-8。类 Unix 上是 *.UTF-8；Windows 上进程的代码页是 UTF-8 时（可执行文件的清单里写了 activeCodePage，
    源码运行是开了 PYTHONUTF8）名字是 *.65001 或 *.utf8。"""
    return (name or "").upper().rsplit(".", 1)[-1] in ("UTF-8", "UTF8", "65001")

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
    应用版：包里 bin/ 的那套（macOS 是 conda-forge 的构建，Windows 是 BtbN 的构建，都带 subtitles / drawtext 滤镜）。
    源码运行：setup.sh 装到 .tools/ffmpeg 的那套——只在系统里的 ffmpeg 没带字幕滤镜时才会装（Homebrew 现在的 ffmpeg 就没带），
    没装过就用系统里的。子进程继承 PATH。"""
    for d in (((CODE_ROOT / "bin"),) if IS_FROZEN else (CODE_ROOT / ".tools" / "ffmpeg" / "bin",)):
        if (d / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")).is_file():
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


# ---------------- 用户上传的自定义版式 / 包装预设 ----------------
# 应用版的程序目录带着签名、运行时不能改：在素材库里上传的自定义版式放 CONF_DIR/motion/templates/<id>/，
# 自定义包装预设放 CONF_DIR/presets/packaging/<id>.json，删除的先进数据目录的回收站。读的时候和内置的叠在一起
# （下面的函数），程序里的 motion/templates、layouts.json、layout_usage.json、engine/presets/packaging/ 不改写——
# 不然应用升级后，之前生成的那份还留在配置目录里，会把新内置的版式挡住。
CUSTOM_TRASH = WORK / "custom_trash"


def custom_templates_dir():
    """用户上传的自定义版式：每个版式一个目录（template.html、meta.json、examples/）。"""
    return CONF_DIR / "motion" / "templates"


def custom_packaging_dir():
    """用户上传的自定义包装预设：每个预设一个 <id>.json。"""
    return CONF_DIR / "presets" / "packaging"


def custom_audio_dir():
    """用户上传的自定义背景音乐 / 音效：文件和 index.json 都在这里（应用版的程序目录只读）。"""
    return CONF_DIR / "motion" / "custom_audio"


def custom_bg_cards_dir():
    """用户上传的自定义背景卡（MP4/图片及缩略图）：文件和 index.json 都在这里（应用版的程序目录只读）。"""
    return CONF_DIR / "motion" / "bg_cards"


def template_dir(name):
    """某个版式的目录：用户上传的优先，没有就用程序里的；都没有时给出程序里的位置（调用方自己判断存不存在）。
    版式名只认字母、数字、下划线和连字符（它来自导演稿），别的写法不去配置目录里找。"""
    own = CODE_ROOT / "motion" / "templates" / str(name)
    if isinstance(name, str) and re.fullmatch(r"[\w-]+", name):
        u = custom_templates_dir() / name
        if (u / "template.html").is_file(): return u
    return own


def template_dirs():
    """全部版式目录 [(路径, 是否用户上传的)]：内置的在前，用户上传的在后，各按名字排；同名的只用上传的那个。"""
    def ls(d):
        return sorted(d.iterdir()) if d.is_dir() else []
    up = [(x, True) for x in ls(custom_templates_dir()) if not x.name.startswith("_") and (x / "template.html").is_file()]
    taken = {x.name for x, _ in up}
    own = [(x, False) for x in ls(CODE_ROOT / "motion" / "templates")
           if not x.name.startswith("_") and x.name not in taken and (x / "template.html").is_file()]
    return own + up


# 渲染版式页面时工作台自己生成的文件：模板目录里同名的不会被带进页面，其余的（自定义版式自带的图片、脚本）原样拷过去
PAGE_FILES = {"template.html", "meta.yaml", "meta.json", "examples", "index.html", "gsap.min.js", "style.css",
              "base.css", "ink.js", "vars.js", "vars.json", "fonts", "README.txt", "README.md"}


def template_extra_files(tdir):
    """版式目录里要跟着模板一起带进页面的文件（按相对路径排）。不跟符号链接，不带点开头的和 __MACOSX 里的东西。"""
    out = []
    for f in sorted(Path(tdir).rglob("*")):
        rel = f.relative_to(tdir)
        if f.is_symlink() or not f.is_file() or rel.parts[0] in PAGE_FILES: continue
        if any(p.startswith(".") or p == "__MACOSX" for p in rel.parts): continue
        out.append(f)
    return out


def layout_usage():
    """版式用途表（motion/catalog/layout_usage.json）：程序里的那份 + 用户上传的版式（用途写在各自的 meta.json 里）。"""
    u = _load(CODE_ROOT / "motion" / "catalog" / "layout_usage.json") or {}
    u["layouts"] = dict(u["layouts"]) if isinstance(u.get("layouts"), dict) else {}
    for d, cus in template_dirs():
        if not cus: continue
        m = _load(d / "meta.json") or {}
        u["layouts"][d.name] = {"i": list(m.get("intents") or []), "t": m.get("tone", ""), "s": m.get("slot", ""),
                                "w": m.get("when", ""), "x": m.get("example", ""), "custom": True}
    return u


def layout_catalog():
    """版式目录（motion/catalog/layouts.json）：程序里的那份 + 用户上传的版式（条目由 motion/tools/layout_catalog.py 按 meta.json 现算）。"""
    cat = _load(CODE_ROOT / "motion" / "catalog" / "layouts.json") or {}
    cat["layouts"] = list(cat.get("layouts") or [])
    try:
        tools = CODE_ROOT / "motion" / "tools"
        if str(tools) not in sys.path: sys.path.insert(0, str(tools))
        import layout_catalog
        cat["layouts"] += layout_catalog.custom_entries()
    except Exception as e:
        print("自定义版式的目录条目读取失败：", e)
    return cat


def packaging_preset_files():
    """全部包装预设文件 [(路径, 是否用户上传的)]：内置的在前，用户上传的在后，各按文件名排；同名的只用上传的。"""
    def ls(d):
        return sorted(d.glob("*.json")) if d.is_dir() else []
    up = [(f, True) for f in ls(custom_packaging_dir())]
    taken = {f.stem for f, _ in up}
    return [(f, False) for f in ls(CODE_ROOT / "engine" / "presets" / "packaging") if f.stem not in taken] + up


def packaging_preset_path(pid):
    """某个包装预设的文件：用户上传的优先，没有就用程序里的；都没有时给出程序里的位置。
    ID 只认字母、数字、下划线和连字符（它来自 project.json，别的写法给一个不存在的文件，不去碰目录外面的东西）。"""
    if not isinstance(pid, str) or not re.fullmatch(r"[\w-]+", pid): pid = "_不存在_"
    f = custom_packaging_dir() / f"{pid}.json"
    return f if f.is_file() else CODE_ROOT / "engine" / "presets" / "packaging" / f"{pid}.json"


def jianying_drafts_dir():
    """剪映专业版草稿目录：设置页填的 > 环境变量 > 剪映的默认位置（没装剪映时就是这个路径，「推送剪映」会提示找不到目录）。"""
    for c in (os.environ.get("OC_DRAFTS"), cfg().get("drafts_dir")):
        if c: return str(Path(c).expanduser())
    if sys.platform == "win32":   # Windows 版剪映的默认草稿位置（没装剪映时就是这个路径，「推送剪映」会提示找不到目录）
        return str(Path.home() / "AppData/Local/JianyingPro/User Data/Projects/com.lveditor.draft")
    return str(Path.home() / "Movies" / "JianyingPro" / "User Data" / "Projects" / "com.lveditor.draft")


def jianying_exe():
    """装了的剪映专业版在哪；没装返回 None（设置页据此提示「推送剪映」要等装好剪映）。"""
    if sys.platform == "darwin":
        for p in ("/Applications", str(Path.home() / "Applications")):
            app = Path(p) / "JianyingPro.app"
            if app.exists(): return str(app)
    elif sys.platform == "win32":   # 剪映专业版 Windows 版默认装在登录用户自己的 AppData 下，也可以选装到 Program Files
        env = os.environ
        for exe in (Path(env.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "JianyingPro" / "Applications" / "JianyingPro.exe",
                    Path(env.get("ProgramFiles") or "C:/Program Files") / "JianyingPro" / "Applications" / "JianyingPro.exe",
                    Path(env.get("ProgramFiles(x86)") or "C:/Program Files (x86)") / "JianyingPro" / "Applications" / "JianyingPro.exe"):
            if exe.is_file(): return str(exe)
    return None


def jianying_cache_dir(sub):
    """剪映专业版缓存目录下的一格（music 音乐缓存、ressdk_db 本机资源库、effect 特效；写进草稿的路径用的是它的真实位置）。
    Windows 版剪映默认装在登录用户自己的 AppData 下。"""
    if sys.platform == "win32":
        return str(Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "JianyingPro" / "User Data" / "Cache" / sub)
    return str(Path.home() / "Movies" / "JianyingPro" / "User Data" / "Cache" / sub)


def cjk_font_file():
    """系统自带的中文字体文件（给 Pillow 在预览图上写中文用：版式预览、对标拆解的联系表）；找不到返回 None。"""
    win = Path(os.environ.get("WINDIR") or r"C:\Windows") / "Fonts"
    for p in ("/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
              win / "msyh.ttc", win / "msyhbd.ttc", win / "simhei.ttf", win / "simsun.ttc"):
        if os.path.isfile(p): return str(p)
    return None
