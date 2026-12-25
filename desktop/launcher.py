#!/usr/bin/env python3
"""OneDraft 应用版入口（PyInstaller 打包后的主程序；desktop/build_macos.sh 和 desktop/build_windows.ps1 用）。

两种用法：
  OneDraft                         打开应用窗口，里面就是工作台。本地服务跑在后台线程，关窗即退出。
  OneDraft <脚本.py> [参数…]         内部用：工作台把转写、渲染版式等工具脚本当子进程跑。应用包里没有独立的
                                   python，就由本程序代为执行，行为和 `python 脚本.py` 一致。

OneDraft 自己的代码（workbench/ engine/ motion/ …）不打进可执行文件，原样放在程序目录下运行——
源码运行和应用版跑的是同一份文件。打进包的只有 Python 运行时、第三方库、ffmpeg、Chromium 和转写模型。
  macOS：程序目录是 OneDraft.app/Contents/Resources（PyInstaller 的依赖在 Contents/Frameworks）。
  Windows：程序目录是 OneDraft.exe 旁边的 _internal（PyInstaller 的依赖也在那里）。

窗口：macOS 用 pywebview（系统的 WKWebView）。Windows 不另装 WebView2 / pythonnet，直接拿包里的 Chromium
以应用窗口模式（没有地址栏和标签页）打开工作台，关掉这个窗口应用就退出。

开发时也能直接跑：python3 desktop/launcher.py（macOS 需要 pip install pywebview；Windows 用系统里的 Chrome / Edge）
"""
import os
import sys

APP = "OneDraft"
_WIN_MUTEX = None   # Windows：单实例互斥量的句柄。进程活着就一直拿着，句柄一关锁就没了
_WIN_JOB = None     # Windows：「退出时结束全部子进程」的 Job 句柄，同样不能关


def run_tool_script():
    """代替 `python <脚本>`：把 argv 改成脚本看到的样子再执行。图形应用没有终端，标准输出可能没接上，这里补上。"""
    script = sys.argv[1]
    sys.argv = sys.argv[1:]
    for name, fd in (("stdout", 1), ("stderr", 2)):
        if getattr(sys, name, None) is not None: continue
        try:
            os.fstat(fd)   # 输出被父进程接走时（工作台起子进程都这样）句柄是有效的，接着用它；Windows 的窗口程序没有控制台、也没人接输出时句柄无效
            stream = os.fdopen(fd, "w", buffering=1, encoding="utf-8")
        except OSError:
            stream = None
        for path in (os.path.join(log_dir(), "tools.log"), os.devnull):   # 没人接就追加到运行日志；连日志都打不开就丢掉
            if stream is not None: break
            try:
                if os.path.dirname(path): os.makedirs(os.path.dirname(path), exist_ok=True)
                stream = open(path, "a", buffering=1, encoding="utf-8")
            except OSError:
                continue
        setattr(sys, name, stream)   # 不留 None：脚本里一句 print 就会崩
    import runpy
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:   # 脚本 sys.exit("一句提示")：只把提示打出来、退出码 1（窗口版程序不拦的话会吐一整页 traceback）
        if e.code is None or isinstance(e.code, int): raise
        try:
            (sys.stderr or sys.stdout).write(f"{e.code}\n")
        except Exception:
            pass
        sys.exit(1)
    sys.exit(0)


def resources_dir():
    """OneDraft 自己的文件所在的目录。macOS 应用包里是 Contents/Resources（PyInstaller 的依赖在
    Contents/Frameworks，sys._MEIPASS 指的是那里，只有指向 Resources 的软链接）；Windows 版里就是 _internal。"""
    if getattr(sys, "frozen", False) and sys.platform == "darwin":
        res = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))), "Resources")
        if os.path.isfile(os.path.join(res, "onedraft.py")): return res
    return getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))


def prepare():
    """应用版的程序目录（macOS 是 Contents/Resources，Windows 是 _internal）：把包内的 ffmpeg 加进 PATH。"""
    res = resources_dir()
    os.environ.setdefault("OC_NO_BROWSER", "1")   # 界面在自己的窗口里，不用再开系统浏览器
    sys.dont_write_bytecode = True   # 程序目录只读，也不往里写 __pycache__
    # 包里的 OpenSSL 不带根证书，默认路径指向的是「装过 python.org Python」的机器才有的文件。
    # 不指到包里带的这份，调大模型 API 的 HTTPS 请求会全部校验失败。要在别人 import ssl 之前设好。
    for ca in (os.path.join(res, "ssl", "cert.pem"), "/etc/ssl/cert.pem"):
        if os.path.isfile(ca):
            os.environ.setdefault("SSL_CERT_FILE", ca)
            break
    for sub in ("workbench",):
        p = os.path.join(res, sub)
        if p not in sys.path: sys.path.insert(0, p)
    conf_dir = None
    try:
        import od_paths as OP
        OP.ensure_utf8_locale()   # 双击启动的图形应用没有 LANG：不补的话 libmediainfo 打不开带中文的文件名
        conf_dir = str(OP.CONF_DIR)
    except Exception:
        pass
    if os.name == "nt":
        _win_no_console_children()
        _win_ffmpeg_fonts(res, conf_dir)
    for sub in ("bin",):
        p = os.path.join(res, sub)
        if os.path.isdir(p): os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", os.path.join(res, "chromium"))
    # OneDraft 自己的代码是运行时才加载的，PyInstaller 分析不到它 import 了什么，带进包的标准库难免有漏。
    # 包里另放了整份标准库的源码兜底：包里已有的模块还是先用包里的，这条路径排在最后。
    # 自己的模块别和标准库 / 第三方包重名（冻结后先查包里的，重名会拿到别人的）：desktop/selfcheck.py 会查。
    std = os.path.join(res, "stdlib")
    if os.path.isdir(std) and std not in sys.path: sys.path.append(std)
    return res


def _win_no_console_children():
    """Windows：应用是没有控制台的窗口程序，它再起 ffmpeg 这类命令行程序时系统会给每个子进程新开一个黑色窗口，一闪一闪。
    让之后起的子进程都不带窗口（subprocess 的 CREATE_NO_WINDOW；对 Chromium 这种本来就没窗口的程序没有影响）。"""
    try:
        import subprocess
        if getattr(subprocess.Popen, "_od_no_console", False): return
        init = subprocess.Popen.__init__
        no_window = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000); detached = getattr(subprocess, "DETACHED_PROCESS", 0x00000008)

        def _init(self, *a, **kw):
            flags = kw.get("creationflags", 0) or 0
            if not flags & detached: kw["creationflags"] = flags | no_window
            init(self, *a, **kw)
        _init._od_no_console = True
        subprocess.Popen.__init__ = _init
    except Exception:
        pass


def _win_ffmpeg_fonts(res, conf_dir):
    """Windows：包里的 ffmpeg（BtbN 的构建）烧字幕（libass）找字体有两套：系统的 DirectWrite，和 fontconfig。fontconfig 这份构建自己不带
    指向系统字体目录的配置文件，不给它一份就一个字体也用不上。给它写一份（顺带把剪映 / 苹果的字体名换成 Windows 上最接近的），
    缓存放配置目录下（程序目录只读；缓存写不了的话每跑一次 ffmpeg 都要重新扫一遍字体）。"""
    try:
        if not conf_dir: return
        local = os.environ.get("LOCALAPPDATA") or ""
        win = os.environ.get("WINDIR") or os.environ.get("SystemRoot") or r"C:\Windows"
        cache = os.path.join(conf_dir, "cache", "fontconfig")
        from xml.sax.saxutils import escape
        prefer = lambda family, alts: (f'  <alias><family>{family}</family><prefer>'
                                       + "".join(f"<family>{a}</family>" for a in alts) + "</prefer></alias>\n")
        conf = ('<?xml version="1.0"?>\n<!-- OneDraft 自动生成（desktop/launcher.py）：给包里的 ffmpeg 找字体用，可以删，下次启动会重建。 -->\n'
                "<fontconfig>\n"
                f"  <dir>{escape(win.replace(chr(92), '/'))}/Fonts</dir>\n"
                f"  <dir>{escape(os.path.join(local, 'Microsoft', 'Windows', 'Fonts').replace(chr(92), '/'))}</dir>\n"
                f"  <cachedir>{escape(cache.replace(chr(92), '/'))}</cachedir>\n"
                + prefer("sans-serif", ["Microsoft YaHei", "Segoe UI", "SimHei"])
                + prefer("serif", ["SimSun", "Times New Roman"])
                + prefer("monospace", ["Consolas", "Microsoft YaHei"])
                # 剪映字体名、苹果自带的字体名在这台机器上没有：换成 Windows 上最接近的
                + "".join(prefer(f, ["Microsoft YaHei"]) for f in ("PingFang SC", "Hiragino Sans GB", "STHeiti", "Noto Sans CJK SC", "Source Han Sans SC", "思源黑体"))
                + "".join(prefer(f, ["SimSun"]) for f in ("Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC"))
                + "</fontconfig>\n")
        path = os.path.join(conf_dir, "cache", "fonts.conf")
        try:
            with open(path, encoding="utf-8") as r:
                if r.read() == conf:
                    os.environ.setdefault("FONTCONFIG_FILE", path); return
        except OSError:
            pass
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as w: w.write(conf)
        os.environ.setdefault("FONTCONFIG_FILE", path)
    except Exception:
        pass


def log_dir():
    """运行日志的目录：macOS 是 ~/Library/Logs/OneDraft，Windows 是 %LOCALAPPDATA%\\OneDraft\\Logs。"""
    home = os.path.expanduser("~")
    if os.name == "nt":
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.join(home, "AppData", "Local"), APP, "Logs")
    return os.path.join(home, "Library", "Logs", APP)


def redirect_output():
    """图形应用没有终端：把运行日志写到日志目录下的 onedraft.log（排查问题用）。"""
    try:
        d = log_dir()
        os.makedirs(d, exist_ok=True)
        f = os.path.join(d, "onedraft.log")
        if os.path.exists(f) and os.path.getsize(f) > 5_000_000: os.remove(f)
        mode = "a"
        sys.stdout = open(f, mode, buffering=1, encoding="utf-8")
        sys.stderr = open(f, mode, buffering=1, encoding="utf-8")
        sys.stdout.write(f"\n===== {APP} 启动 =====\n")
    except Exception:
        pass


def alert(text):
    """启动失败时让用户看见原因（窗口程序没有终端，print 出来的东西没人看得到）。Windows 弹系统提示框；别的平台没有现成的办法，只写日志。"""
    if os.name != "nt": return
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, APP, 0x10 | 0x1000)   # 错误图标；置顶，别被别的窗口挡住
    except Exception:
        pass


def free_port(start):
    import socket
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port)); return port
            except OSError:
                continue
    return start


def _win_instance_mutex(conf_dir):
    """Windows：按数据目录起名的一个互斥量，拿到它的那个才是唯一实例。返回 True 表示拿到了。"""
    global _WIN_MUTEX
    import ctypes
    import hashlib
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.restype = wintypes.HANDLE
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    key = hashlib.sha256(os.path.normcase(os.path.abspath(conf_dir)).encode("utf-8")).hexdigest()[:32]
    ctypes.set_last_error(0)
    h = k32.CreateMutexW(None, False, f"Local\\OneDraft-{key}")   # Local：只管当前登录会话，别的账户登录时不冲突
    err = ctypes.get_last_error()
    if not h: return True   # 拿不到互斥量（不该发生）：宁可多开一个，也别启动不了
    if err == 183:   # ERROR_ALREADY_EXISTS：已经有一个在跑
        k32.CloseHandle(h); return False
    _WIN_MUTEX = h
    return True


def single_instance(conf_dir, url):
    """同一个数据目录同时只开一个：已经在运行就把它的窗口叫出来（叫不出来就用系统浏览器打开它的工作台），然后退出。
    返回 None 表示有另一个实例。"""
    import webbrowser
    lock = os.path.join(conf_dir, "running.lock")
    try:
        os.makedirs(conf_dir, exist_ok=True)
        if os.name == "nt":
            if not _win_instance_mutex(conf_dir):
                _show_running(lock, url)
                return None
            with open(lock, "w", encoding="utf-8") as fh: fh.write(url)
            return True
        import fcntl
        fh = open(lock, "a+")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fh.seek(0); fh.truncate(); fh.write(url); fh.flush()
        return fh   # 留着别关：关了锁就没了
    except OSError:
        try:
            with open(lock, encoding="utf-8") as r: other = r.read().strip()
        except Exception:
            other = ""
        if other.startswith("http://127.0.0.1"):
            webbrowser.open(other)
        return None


def _app_window_cmd(exe, url, profile):
    """拿 Chromium / Chrome / Edge 当应用窗口：没有地址栏和标签页，单独一份用户数据，不碰用户自己浏览器的配置。"""
    return [exe, f"--app={url}", "--window-size=1440,900", "--no-first-run", "--no-default-browser-check",
            "--disable-background-mode", "--disable-features=Translate,TranslateUI", f"--user-data-dir={profile}"]


def _system_browsers():
    """系统里装的 Chrome / Edge（包里的 Chromium 起不来时兜底）。"""
    env = os.environ
    out = []
    for base in (env.get("ProgramFiles"), env.get("ProgramFiles(x86)"), env.get("LOCALAPPDATA")):
        if base: out.append(os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"))
    for base in (env.get("ProgramFiles(x86)"), env.get("ProgramFiles")):
        if base: out.append(os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"))
    return [p for p in out if os.path.isfile(p)]


def _profile_dir():
    import od_paths as OP
    p = os.path.join(str(OP.CONF_DIR), "window-profile")   # 窗口用的浏览器配置目录：Cookie、缓存在这里，卸载时跟配置目录一起走
    os.makedirs(p, exist_ok=True)
    return p


def _show_running(lock, url):
    """已经有一个实例在跑：用同一个配置目录再开一次应用窗口，它会交给那个实例、多开一个窗口；做不到就用系统浏览器打开。"""
    try:
        with open(lock, encoding="utf-8") as r: url = r.read().strip() or url
    except Exception:
        pass
    if not url.startswith("http://127.0.0.1"): return
    try:
        import subprocess
        import od_paths as OP
        exe = OP.bundled_chromium() or next(iter(_system_browsers()), None)
        if exe:
            proc = subprocess.Popen(_app_window_cmd(exe, url, _profile_dir()), cwd=os.path.dirname(exe),
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                proc.wait(timeout=10)   # 交给已经在跑的那个实例后它自己就退出；等它交完再走
            except subprocess.TimeoutExpired:   # 它留着没退（比如原来那个实例已经不在了，它成了新的浏览器进程）：窗口开着就行
                pass
            return
    except Exception:
        pass
    import webbrowser
    webbrowser.open(url)


def quit_app(srv):
    """关窗：停掉服务，再结束整个进程组（把正在跑的 ffmpeg / Chromium 一起带走，不留后台进程）。
    Windows 上这件事由 _win_kill_children_on_exit 建的 Job 负责：主进程一退出，系统就把它带起来的子进程全部结束。"""
    try:
        srv.shutdown()
    except Exception:
        pass
    sys.stdout.flush(); sys.stderr.flush()
    if os.name == "posix" and os.getpgid(0) == os.getpid():
        import signal
        os.killpg(os.getpgrp(), signal.SIGTERM)
        import time
        time.sleep(1.5)
    os._exit(0)


def _win_kill_children_on_exit():
    """Windows：把本进程放进一个「关闭时结束全部子进程」的 Job。之后主进程不管是正常退出、崩溃还是被任务管理器结束，
    系统都会把它带起来的 ffmpeg、Chromium 一起结束。失败就算了（退出时能结束的直接子进程还是会结束）。"""
    global _WIN_JOB
    if os.name != "nt": return
    try:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        u64 = ctypes.c_ulonglong; sz = ctypes.c_size_t

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, u64) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount", "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]
        class BASIC_LIMIT(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong), ("LimitFlags", wintypes.DWORD),
                        ("MinimumWorkingSetSize", sz), ("MaximumWorkingSetSize", sz), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", sz), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]
        class EXTENDED_LIMIT(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BASIC_LIMIT), ("IoInfo", IO_COUNTERS), ("ProcessMemoryLimit", sz),
                        ("JobMemoryLimit", sz), ("PeakProcessMemoryUsed", sz), ("PeakJobMemoryUsed", sz)]
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        job = k32.CreateJobObjectW(None, None)
        info = EXTENDED_LIMIT(); info.BasicLimitInformation.LimitFlags = 0x2000   # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if job and k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) and k32.AssignProcessToJobObject(job, k32.GetCurrentProcess()):
            _WIN_JOB = job   # 一直开着：关了它，本进程和子进程就都被结束了
    except Exception:
        pass


def _win_kill_leftover_chromium(chromium_dir):
    """上次没退干净的包内 Chromium（它的窗口还开着，页面已经连不上；而且新的窗口会交给它、本进程跟着退出，
    看起来像双击没反应）先结束掉。不按进程名杀：用户自己装的 Chrome 也叫 chrome.exe，只认映像在包的 chromium 目录下的。"""
    if os.name != "nt" or not chromium_dir: return
    try:
        import ctypes
        import time
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)

        class ENTRY(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                        ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                        ("szExeFile", wintypes.WCHAR * 260)]
        k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
        k32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
        k32.CloseHandle.argtypes = [wintypes.HANDLE]
        mine = os.path.normcase(os.path.abspath(chromium_dir)) + os.sep
        for _ in range(15):   # 最多等 3 秒：要等它们真的退了，配置目录上的占用才放开
            left = 0
            snap = k32.CreateToolhelp32Snapshot(0x2, 0)   # TH32CS_SNAPPROCESS
            if not snap or snap == wintypes.HANDLE(-1).value: break
            e = ENTRY(); e.dwSize = ctypes.sizeof(ENTRY)
            more = k32.Process32FirstW(snap, ctypes.byref(e))
            while more:
                h = k32.OpenProcess(0x1000 | 0x0001, False, e.th32ProcessID)   # QUERY_LIMITED_INFORMATION | TERMINATE
                if h:
                    try:
                        buf = ctypes.create_unicode_buffer(1024); n = wintypes.DWORD(1024)
                        if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) and os.path.normcase(os.path.dirname(buf.value) + os.sep).startswith(mine):
                            k32.TerminateProcess(h, 1); left += 1
                    finally:
                        k32.CloseHandle(h)
                more = k32.Process32NextW(snap, ctypes.byref(e))
            k32.CloseHandle(snap)
            if not left: return
            time.sleep(0.2)
    except Exception:
        pass


def open_window(srv, port):
    import threading
    import webview
    url = f"http://127.0.0.1:{port}"
    webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True   # 新窗口的链接（拆解报告、外部网址）交给系统浏览器
    webview.settings["ALLOW_DOWNLOADS"] = True
    window = webview.create_window(APP, url, width=1440, height=900, min_size=(1080, 700), background_color="#F4F4F6",
                                   text_select=True)
    window.events.closed += lambda: quit_app(srv)
    threading.Thread(target=srv.serve_forever, daemon=True, name="http").start()
    if os.environ.get("ONEDRAFT_AUTOCLOSE"):   # 自检用：过这么多秒自己关窗，走的是和用户点关闭同一条退出路径
        timer = threading.Timer(float(os.environ["ONEDRAFT_AUTOCLOSE"]), window.destroy)
        timer.daemon = True; timer.start()
    webview.start()   # 阻塞到窗口关闭
    quit_app(srv)


def open_window_win(srv, port):
    """Windows 的窗口：用包里的 Chromium 以应用窗口模式打开工作台；它一退出（用户关窗）应用就退出。
    包里的 Chromium 在这台机器上起不来（几秒内就退出了）就换系统里的 Chrome / Edge，再不行用默认浏览器打开。"""
    import subprocess
    import threading
    import od_paths as OP
    url = f"http://127.0.0.1:{port}"
    threading.Thread(target=srv.serve_forever, daemon=True, name="http").start()
    profile = _profile_dir()
    cands = [c for c in [OP.bundled_chromium()] + _system_browsers() if c]
    for exe in cands:
        if exe == cands[0] and exe.startswith(os.path.join(str(OP.CODE_ROOT), "chromium") + os.sep):
            _win_kill_leftover_chromium(os.path.join(str(OP.CODE_ROOT), "chromium"))
        try:
            proc = subprocess.Popen(_app_window_cmd(exe, url, profile), cwd=os.path.dirname(exe),
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            continue
        try:
            rc = proc.wait(timeout=4)   # 刚起就退出 = 这个浏览器在这台机器上用不了（不是用户关窗：关窗至少也得先看见窗口）
        except subprocess.TimeoutExpired:   # 4 秒没退 = 窗口开着，这就是要用的那个（subprocess 里超时抛的是 TimeoutExpired，没有 TimeoutError）
            rc = None
        if rc is None:
            if os.environ.get("ONEDRAFT_AUTOCLOSE"):   # 自检用：过这么多秒自己关窗，走的是和用户关窗同一条退出路径
                threading.Timer(float(os.environ["ONEDRAFT_AUTOCLOSE"]), proc.terminate).start()
            print(f"{APP} 窗口：{exe}")
            proc.wait()
            quit_app(srv)
    print("包里的 Chromium 和系统的 Chrome / Edge 都打不开，改用系统默认浏览器")
    import webbrowser
    webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        quit_app(srv)


def main():
    prepare()   # 包内的 ffmpeg、Chromium、根证书：工具脚本和主程序都要用，先设好
    example = (r"C:\Users\me\AppData\Local\Programs\OneDraft\OneDraft.exe C:\Users\me\AppData\Local\Programs\OneDraft\_internal\onedraft.py doctor"
               if os.name == "nt" else "OneDraft.app/Contents/MacOS/OneDraft /path/to/onedraft.py doctor")
    if len(sys.argv) > 1 and sys.argv[1].endswith(".py"):
        if os.path.isfile(sys.argv[1]): run_tool_script()
        sys.exit(f"找不到脚本：{sys.argv[1]}（按绝对路径传，例如 {example}）")   # 别悄悄改成开窗口
    res = resources_dir()
    if getattr(sys, "frozen", False) and not os.environ.get("ONEDRAFT_DESKTOP_DEBUG"):
        redirect_output()
    import od_paths as OP
    port = free_port(int(os.environ.get("OC_PORT", "8766")))
    url = f"http://127.0.0.1:{port}"
    lock = single_instance(OP.CONF_DIR, url)
    if lock is None:
        print(f"{APP} 已经在运行：{url}"); sys.exit(0)
    if os.name == "nt":
        _win_kill_children_on_exit()   # 要在起任何子进程之前（服务一启动就有后台线程在跑）
    try:
        import server
        srv = server.create_server(port)   # 端口是自己挑的，所以不经过环境变量，直接传进去
    except Exception as e:   # 起不来（比如端口全被占着）：把原因告诉用户，别双击了没反应
        import traceback
        traceback.print_exc()
        alert(f"{APP} 启动失败：{e}\n\n详细原因在日志里：{os.path.join(log_dir(), 'onedraft.log')}")
        sys.exit(1)
    print(f"{APP} 已启动：{url}")
    try:
        if os.name == "nt":
            open_window_win(srv, port)
        else:
            open_window(srv, port)
    except ImportError as e:   # 没装 pywebview（开发时）：退回到系统浏览器
        print("没有 pywebview，改用系统浏览器：", e)
        import webbrowser
        webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            quit_app(srv)
    except Exception:   # 开窗口这条路出了没料到的错：留下日志、告诉用户、整个退出。不这么做出错后进程会挂在后台
        import traceback   # （服务里的线程不是守护线程，主线程带着异常结束后解释器并不退出），没有窗口、占着端口，看不出来它在
        traceback.print_exc()
        if not os.environ.get("ONEDRAFT_AUTOCLOSE"):   # 自检的时候没人去点提示框
            alert(f"{APP} 的窗口出了问题，需要重新打开。\n\n详细原因在日志里：{os.path.join(log_dir(), 'onedraft.log')}")
        os._exit(1)
    os._exit(0)


if __name__ == "__main__":
    main()
