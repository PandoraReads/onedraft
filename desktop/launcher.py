#!/usr/bin/env python3
"""OneDraft 应用版入口（PyInstaller 打包后的主程序，desktop/build_macos.sh 用）。

两种用法：
  OneDraft                         打开原生窗口，里面就是工作台。本地服务跑在后台线程，关窗即退出。
  OneDraft <脚本.py> [参数…]         内部用：工作台把转写、渲染版式等工具脚本当子进程跑。应用包里没有独立的
                                   python，就由本程序代为执行，行为和 `python 脚本.py` 一致。

OneDraft 自己的代码（workbench/ engine/ motion/ …）不打进可执行文件，原样放在 Contents/Resources 下运行——
源码运行和应用版跑的是同一份文件。打进包的只有 Python 运行时、第三方库、ffmpeg、Chromium 和转写模型。

开发时也能直接跑：python3 desktop/launcher.py（需要 pip install pywebview）
"""
import os
import sys

APP = "OneDraft"


def run_tool_script():
    """代替 `python <脚本>`：把 argv 改成脚本看到的样子再执行。图形应用没有终端，标准输出可能没接上，这里补上。"""
    script = sys.argv[1]
    sys.argv = sys.argv[1:]
    for name, fd in (("stdout", 1), ("stderr", 2)):
        if getattr(sys, name, None) is None:
            try:
                setattr(sys, name, os.fdopen(fd, "w", buffering=1, encoding="utf-8"))
            except OSError:
                pass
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
    Contents/Frameworks，sys._MEIPASS 指的是那里，只有指向 Resources 的软链接）。"""
    if getattr(sys, "frozen", False) and sys.platform == "darwin":
        res = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))), "Resources")
        if os.path.isfile(os.path.join(res, "onedraft.py")): return res
    return getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))


def prepare():
    """应用版的程序目录 = Contents/Resources；把包内的 ffmpeg 加进 PATH。"""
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
    try:
        import od_paths as OP
        OP.ensure_utf8_locale()   # 双击启动的图形应用没有 LANG：不补的话 libmediainfo 打不开带中文的文件名
    except Exception:
        pass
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


def redirect_output():
    """图形应用没有终端：把运行日志写到 ~/Library/Logs/OneDraft/onedraft.log（排查问题用）。"""
    try:
        d = os.path.join(os.path.expanduser("~"), "Library", "Logs", APP)
        os.makedirs(d, exist_ok=True)
        f = os.path.join(d, "onedraft.log")
        if os.path.exists(f) and os.path.getsize(f) > 5_000_000: os.remove(f)
        mode = "a"
        sys.stdout = open(f, mode, buffering=1, encoding="utf-8")
        sys.stderr = open(f, mode, buffering=1, encoding="utf-8")
        sys.stdout.write(f"\n===== {APP} 启动 =====\n")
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


def single_instance(conf_dir, url):
    """同一个数据目录同时只开一个：已经在运行就把它的地址在浏览器里打开，然后退出。返回 None 表示有另一个实例。"""
    import fcntl
    try:
        os.makedirs(conf_dir, exist_ok=True)
        path = os.path.join(conf_dir, "running.lock")
        fh = open(path, "a+")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fh.seek(0); fh.truncate(); fh.write(url); fh.flush()
        return fh   # 留着别关：关了锁就没了
    except OSError:
        try:
            with open(os.path.join(conf_dir, "running.lock"), encoding="utf-8") as r: other = r.read().strip()
        except Exception:
            other = ""
        if other.startswith("http://127.0.0.1"):
            import webbrowser
            webbrowser.open(other)
        return None


def quit_app(srv):
    """关窗：停掉服务，再结束整个进程组（把正在跑的 ffmpeg / Chromium 一起带走，不留后台进程）。"""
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


def main():
    prepare()   # 包内的 ffmpeg、Chromium、根证书：工具脚本和主程序都要用，先设好
    if len(sys.argv) > 1 and sys.argv[1].endswith(".py"):
        if os.path.isfile(sys.argv[1]): run_tool_script()
        sys.exit(f"找不到脚本：{sys.argv[1]}（按绝对路径传，例如 OneDraft.app/Contents/MacOS/OneDraft /path/to/onedraft.py doctor）")   # 别悄悄改成开窗口
    res = resources_dir()
    if getattr(sys, "frozen", False) and not os.environ.get("ONEDRAFT_DESKTOP_DEBUG"):
        redirect_output()
    import od_paths as OP
    port = free_port(int(os.environ.get("OC_PORT", "8766")))
    url = f"http://127.0.0.1:{port}"
    lock = single_instance(OP.CONF_DIR, url)
    if lock is None:
        print(f"{APP} 已经在运行：{url}"); sys.exit(0)
    import server
    srv = server.create_server(port)   # 端口是自己挑的，所以不经过环境变量，直接传进去
    print(f"{APP} 已启动：{url}")
    try:
        open_window(srv, port)
    except ImportError as e:   # 没装 pywebview（开发时）：退回到系统浏览器
        print("没有 pywebview，改用系统浏览器：", e)
        import webbrowser
        webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            quit_app(srv)
    os._exit(0)


if __name__ == "__main__":
    main()
