"""把单文件拆解报告导出为 PDF / PNG。

依赖本机 Chrome / Chromium / Edge 的 headless 模式，无需额外安装：
- PDF：--print-to-pdf
- PNG：先注入探针读回真实内容高度，再按整页高度截图（避免长报告被截断）
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
)

# 打印/截图时补的样式：保留底色、避免卡片被切断、展开折叠的逐句稿
PRINT_CSS = """<style id="export-css">
@page { size: A4; margin: 10mm 8mm; }
@media print {
  html, body { background: #ffffff !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .wrap { max-width: none !important; padding: 0 !important; margin: 0 !important; }
  details > summary { display: none !important; }
  details { display: block !important; }
  details > * { display: block !important; }
  /* 只保护小颗粒元素，长卡片允许跨页，避免整页留白 */
  tr, .rpt-stat, .lead { break-inside: avoid; }
  h2, h3 { break-after: avoid; }
  /* 结论卡左侧缩略图在打印里略收一点，给文字让位 */
  .lead-thumb { flex: 0 0 148px !important; width: 148px !important; }
}
</style>"""

SCREEN_WIDTH = 1100          # 截图与高度探测统一宽度
SCALE = 2                    # 2x 输出，等价 Retina 清晰度
PROBE = (
    "<script>window.addEventListener('load',function(){setTimeout(function(){"
    "document.title='H:'+document.documentElement.scrollHeight;},80)})</script>"
)


class ExportError(RuntimeError):
    pass


def find_chrome() -> str | None:
    env = os.environ.get("CHROME_BIN", "").strip()
    if env and Path(env).exists():
        return env
    for p in CHROME_CANDIDATES:
        if Path(p).exists():
            return p
    for name in ("google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser", "msedge", "brave-browser"):
        p = shutil.which(name)
        if p:
            return p
    return None


def available() -> tuple[bool, str]:
    chrome = find_chrome()
    if chrome:
        return True, chrome
    return False, "未找到 Chrome / Chromium，无法导出 PDF 或 PNG（HTML 导出不受影响）"


def _inject(html: str, extra: str) -> str:
    if "</head>" in html:
        return html.replace("</head>", extra + "</head>", 1)
    return extra + html


def _run(cmd: list[str], timeout: int) -> None:
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        raise ExportError(f"渲染超时（>{timeout}s）") from exc
    if proc.returncode != 0:
        tail = (proc.stderr or b"").decode("utf-8", "ignore").strip().splitlines()
        tail = [ln for ln in tail if "crashpad" not in ln and "CVDisplayLink" not in ln]
        raise ExportError("渲染失败：" + (tail[-1][:200] if tail else f"exit {proc.returncode}"))


def _base_cmd(chrome: str, profile: Path) -> list[str]:
    return [
        chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--no-first-run", "--no-default-browser-check", "--disable-extensions",
        "--hide-scrollbars", f"--user-data-dir={profile}",
        "--virtual-time-budget=8000",
    ]


def to_pdf(html: str, out: Path, timeout: int = 120) -> Path:
    chrome = find_chrome()
    if not chrome:
        raise ExportError("未找到 Chrome / Chromium，无法导出 PDF")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="rpt_pdf_") as td:
        root = Path(td)
        src = root / "report.html"
        src.write_text(_inject(html, PRINT_CSS), encoding="utf-8")
        profile = root / "prof"
        profile.mkdir()
        _run(_base_cmd(chrome, profile) + [
            "--no-pdf-header-footer", f"--print-to-pdf={out}", src.as_uri(),
        ], timeout)
    if not out.exists() or out.stat().st_size == 0:
        raise ExportError("PDF 生成失败（文件为空）")
    return out


def _probe_height(chrome: str, html: str, timeout: int) -> int:
    with tempfile.TemporaryDirectory(prefix="rpt_probe_") as td:
        root = Path(td)
        src = root / "probe.html"
        src.write_text(_inject(html, PROBE), encoding="utf-8")
        profile = root / "prof"
        profile.mkdir()
        cmd = _base_cmd(chrome, profile) + [
            f"--window-size={SCREEN_WIDTH},1000", "--dump-dom", src.as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=timeout)
        dom = (proc.stdout or b"").decode("utf-8", "ignore")
        m = re.search(r"<title>\s*H:(\d+)", dom)
        if not m:
            raise ExportError("无法测量报告高度，PNG 导出失败")
        return int(m.group(1))


def to_png(html: str, out: Path, timeout: int = 150) -> Path:
    chrome = find_chrome()
    if not chrome:
        raise ExportError("未找到 Chrome / Chromium，无法导出 PNG")
    out.parent.mkdir(parents=True, exist_ok=True)
    height = max(600, min(_probe_height(chrome, html, timeout) + 8, 20000))
    with tempfile.TemporaryDirectory(prefix="rpt_png_") as td:
        root = Path(td)
        src = root / "shot.html"
        src.write_text(_inject(html, PRINT_CSS), encoding="utf-8")
        profile = root / "prof"
        profile.mkdir()
        _run(_base_cmd(chrome, profile) + [
            f"--force-device-scale-factor={SCALE}",
            f"--window-size={SCREEN_WIDTH},{height}",
            f"--screenshot={out}", src.as_uri(),
        ], timeout)
    if not out.exists() or out.stat().st_size == 0:
        raise ExportError("PNG 生成失败（文件为空）")
    return out
