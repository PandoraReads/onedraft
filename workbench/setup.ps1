# OneDraft · Windows / Linux 一键安装（PowerShell；源码运行，浏览器打开工作台）
# 用法：右键「使用 PowerShell 运行」，或终端里执行  powershell -ExecutionPolicy Bypass -File workbench/setup.ps1
# 装完启动：.venv\Scripts\python onedraft.py serve   （会自动打开 http://127.0.0.1:8766）
# 可选环境变量：PYTHON（用哪个 python 建 venv）、SKIP_FFMPEG_FETCH=1（不自动补装 ffmpeg）
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

Write-Host "== 1/5 检查 Python =="
$PY = $null
foreach ($c in @("python3.12", "python3.11", "python3.13", "python3", "python")) {
  if (Get-Command $c -ErrorAction SilentlyContinue) {
    $v = & $c -c "import sys; print(1 if sys.version_info >= (3,10) else 0)"
    if ($v -eq "1") { $PY = $c; break }
  }
}
if (-not $PY) {
  Write-Host "没找到 Python 3.10+：winget install -e --id Python.Python.3.12（装完重开终端再跑本脚本）"
  if (Get-Command winget -ErrorAction SilentlyContinue) { winget install -e --id Python.Python.3.12 } else { Write-Host "请先手动安装 Python：https://www.python.org/downloads/" }
  Read-Host "装好 Python 后按回车退出"; exit 1
}
Write-Host "Python: $PY (& $PY -V)"

Write-Host "== 2/5 建虚拟环境并装依赖 =="
if (-not (Test-Path ".venv/Scripts/python.exe")) { & $PY -m venv .venv }
& .venv\Scripts\python -m pip install -q -U pip wheel
& .venv\Scripts\python -m pip install -q -r requirements.txt
$env:PYTHONUTF8 = "1"   # Windows 控制台默认不是 UTF-8：统一编码，避免读带中文的素材出问题

Write-Host "== 3/5 ffmpeg（粗剪 / 合成要用，且要带字幕滤镜）=="
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
$hasSub = $false
if ($ff) {
  $flt = & ffmpeg -hide_banner -filters 2>$null | Select-String " subtitles "
  $hasSub = [bool]$flt
}
if (Test-Path ".tools/ffmpeg/bin/ffmpeg.exe") {
  Write-Host "OK 用 .tools\ffmpeg 里带字幕滤镜的那份（启动时自动先用它）"
} elseif ($hasSub) {
  Write-Host "OK 系统里的 ffmpeg 带字幕滤镜：$($ff.Source)"
} elseif ($env:SKIP_FFMPEG_FETCH -eq "1") {
  Write-Host "警告：ffmpeg 没带字幕滤镜（SKIP_FFMPEG_FETCH=1 跳过了补装）：预览成片里不会有字幕"
} else {
  Write-Host "安装 ffmpeg（winget；装的是完整版，带字幕滤镜）"
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install -e --id Gyan.FFmpeg
    Write-Host "装完请重开终端让 PATH 生效，再跑一次本脚本；或者手动下载：https://www.gyan.dev/ffmpeg/builds/（release-full 版）"
  } else {
    Write-Host "没有 winget：手动下载 https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-full.7z ，解压出 ffmpeg.exe / ffprobe.exe 放到 .tools\ffmpeg\bin\ 下"
  }
}

Write-Host "== 4/5 转写模型（只在第一次下载，约 310 MB）=="
& .venv\Scripts\python tools/fetch_models.py "$env:USERPROFILE\.onedraft\models"

Write-Host "== 5/5 浏览器（版式渲染用）=="
if (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") {
  Write-Host "OK 用系统里的 Chrome"
} else {
  Write-Host "下载渲染用的 Chromium（约 150 MB）"
  & .venv\Scripts\python -m playwright install chromium
}

Write-Host ""
& .venv\Scripts\python onedraft.py doctor
Write-Host ""
Write-Host "装好了。启动：.venv\Scripts\python onedraft.py serve"
Read-Host "按回车关闭"
