"""OneDraft · 账号绑定用的浏览器（12-10）。由 accounts.py 用子进程调用，不直接给人用。

  python accounts_browser.py login <平台> <登录态目录>   弹出浏览器窗口，用户扫码登录；登录成功自动关窗
  python accounts_browser.py fetch <平台> <登录态目录> <原始数据目录>   用保存的登录态打开创作者后台几页，把接口返回的 JSON 全存下来

最后一行输出一个 JSON：{"ok": true/false, ...}。每个平台的登录态是独立的浏览器资料夹（配置目录的 browser/<平台>），只在本机。
"""
import json, sys, time
from pathlib import Path
from urllib.parse import urlsplit

if str(Path(__file__).resolve().parent) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parent))
import od_paths as OP

PLAT = {
    "xhs": {"login": "https://creator.xiaohongshu.com/login", "host": "xiaohongshu.com",
            "pages": ["https://creator.xiaohongshu.com/new/home", "https://creator.xiaohongshu.com/statistics/account", "https://creator.xiaohongshu.com/statistics/data-analysis"],
            "bad": ["/login"]},
    "douyin": {"login": "https://creator.douyin.com/", "host": "douyin.com",
               "pages": ["https://creator.douyin.com/creator-micro/home", "https://creator.douyin.com/creator-micro/data-center/operation", "https://creator.douyin.com/creator-micro/revenue"],
               "bad": ["/login", "passport"], "need": "creator-micro"},
    "bili": {"login": "https://passport.bilibili.com/login?gourl=https%3A%2F%2Fmember.bilibili.com%2Fplatform%2Fhome", "host": "bilibili.com",
             "pages": ["https://member.bilibili.com/platform/home", "https://member.bilibili.com/platform/data-up/video/dataCenter/fans", "https://member.bilibili.com/platform/allowance/upMission"],
             "bad": ["passport.bilibili.com"], "cookie": "SESSDATA"},
    "wx": {"login": "https://channels.weixin.qq.com/login.html", "host": "weixin.qq.com",
           "pages": ["https://channels.weixin.qq.com/platform", "https://channels.weixin.qq.com/platform/statistic/follower", "https://channels.weixin.qq.com/platform/statistic/post"],
           "bad": ["login"], "need": "/platform"},
}
ARGS = ["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"]
BROWSER = {"executable_path": OP.chrome_exe()} if OP.chrome_exe() else {}   # 应用版用内置浏览器；源码运行有 Chrome 就用 Chrome


def out(o):
    print(json.dumps(o, ensure_ascii=False)); sys.stdout.flush()


def _site(page, cfg):
    url = urlsplit(page.url or "")
    host = url.hostname or ""
    return url.scheme == "https" and (host == cfg["host"] or host.endswith("." + cfg["host"]))


def _session(ctx, cfg):
    """只检测创作者后台可用的登录标记，不把凭据带出浏览器进程。"""
    name = cfg.get("cookie")
    return bool(name) and any(c["name"] == name and c.get("value")
                              for c in ctx.cookies([cfg["pages"][0]]))


def logged_in(ctx, page, cfg):
    if page.is_closed() or not _site(page, cfg):
        return False
    url = urlsplit(page.url)
    location = (url.hostname or "") + url.path
    if any(b in location for b in cfg["bad"]):
        return False
    if cfg.get("need") and cfg["need"] not in url.path:
        return False
    return not cfg.get("cookie") or _session(ctx, cfg)


def wait_for_login(ctx, plat, had_session, timeout=300):
    """用浏览器事件循环等待跳转，原标签页关闭时继续检查新开的登录页。"""
    from playwright.sync_api import Error
    cfg = PLAT[plat]
    deadline = time.monotonic() + timeout
    closed = {"ok": False, "msg": "登录窗口已关闭，可重新扫码绑定"}
    while time.monotonic() < deadline:
        pages = [p for p in ctx.pages if not p.is_closed()]
        if not pages:
            return closed
        try:
            # Python 的 sleep 会阻塞同步版 Playwright 派发导航和关窗事件。
            pages[0].wait_for_timeout(min(500, max(1, (deadline - time.monotonic()) * 1000)))
            active = [p for p in ctx.pages if not p.is_closed() and _site(p, cfg)]
            if any(logged_in(ctx, p, cfg) for p in active):
                return {"ok": True}
            # B 站扫码有时只更新登录态，原页仍停留在 passport。
            if plat == "bili" and not had_session and _session(ctx, cfg) and any(
                    urlsplit(p.url).hostname == "passport.bilibili.com" for p in active):
                return {"ok": True}
        except Error as exc:
            if pages[0].is_closed():
                continue
            if "closed" in str(exc).lower():
                return closed
            raise
    return {"ok": False, "msg": "登录超时，请重新扫码绑定"}


def login(plat, prof):
    from playwright.sync_api import sync_playwright
    cfg = PLAT[plat]
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(prof, headless=False, args=ARGS, viewport={"width": 1200, "height": 820}, locale="zh-CN", **BROWSER)
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            had_session = _session(ctx, cfg)
            page.goto(cfg["login"], wait_until="domcontentloaded", timeout=45000)
            result = wait_for_login(ctx, plat, had_session)
        finally:
            ctx.close()
        out(result)


def fetch(plat, prof, raw):
    from playwright.sync_api import sync_playwright
    cfg = PLAT[plat]; Path(raw).mkdir(parents=True, exist_ok=True)
    got = []
    with sync_playwright() as p:
        # 有头但放在屏幕外：比无头模式更不容易被风控当成机器人，也不会挡着用户
        ctx = p.chromium.launch_persistent_context(prof, headless=False, args=ARGS + ["--window-position=-2600,-2600"], viewport={"width": 1280, "height": 900}, locale="zh-CN", **BROWSER)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        def on_resp(r):
            try:
                if cfg["host"] not in r.url or "json" not in (r.headers.get("content-type") or ""): return
                body = r.json()
                fn = f"{len(got):03d}.json"
                (Path(raw) / fn).write_text(json.dumps({"url": r.url, "body": body}, ensure_ascii=False), encoding="utf-8")
                got.append(r.url)
            except Exception: pass
        page.on("response", on_resp)
        expired = False
        for u in cfg["pages"]:
            try:
                page.goto(u, wait_until="domcontentloaded", timeout=45000)
                try: page.wait_for_load_state("networkidle", timeout=15000)
                except Exception: pass
                page.wait_for_timeout(3000)
                if not logged_in(ctx, page, cfg): expired = True; break
            except Exception: pass
        ctx.close()
    if expired: return out({"ok": False, "expired": True, "msg": "登录过期了，点「重新绑定」扫码", "n": len(got)})
    return out({"ok": True, "n": len(got)})


if __name__ == "__main__":
    act, plat, prof = sys.argv[1], sys.argv[2], sys.argv[3]
    try:
        login(plat, prof) if act == "login" else fetch(plat, prof, sys.argv[4])
    except Exception as e:
        out({"ok": False, "msg": f"{type(e).__name__}: {str(e)[:300]}"})
