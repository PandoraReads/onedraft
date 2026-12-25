<#
.SYNOPSIS
在 Windows 上打包 OneDraft 应用版，并生成安装程序（OneDraft-<版本>-win64.exe）。

.DESCRIPTION
和 macOS 的 desktop/build_macos.sh 对应，在 Windows 上做这几件事（产物都放在构建目录里，不动仓库，也不动系统里装的东西）：
  1. 准备 Python 3.12（64 位）：-Python 指定的、PATH 上合适的、或构建目录里装过的；都没有就把 python.org 的安装包装进构建目录
  2. 建虚拟环境，装 requirements.txt、certifi、PyInstaller
  3. 下载 Chromium（Playwright 用的那份完整版：渲染版式和应用窗口都用它）
  4. 用 micromamba 取 conda-forge 的 ffmpeg（带 subtitles / drawtext 滤镜）和它依赖的 dll
  5. 收集资源：OneDraft 自己的代码、转写模型、ffmpeg、Chromium、图标、yt-dlp、根证书
  6. PyInstaller 冻结 desktop/launcher.py → dist\OneDraft\OneDraft.exe + _internal\（Python 运行时和第三方库）
  7. 把资源和整份标准库的源码放进 _internal，写 version.txt 和 licenses\
  8. 在纯净环境里跑自检、体检、示例项目；比对打包前后仓库有没有被改动
  9. 用 Inno Setup 生成安装程序，放进仓库的 dist\
任何一步不过就终止，不出不可用的包。

.PARAMETER Version
版本号（0.3.0 这样的三段数字，带不带开头的 v 都行）。不传时依次用环境变量 ONEDRAFT_VERSION、当天的日期。

.PARAMETER BuildDir
构建目录：Python、虚拟环境、Chromium、ffmpeg、中间产物都放这里。默认 desktop\.build。
要短：Windows 上路径超过 260 字符会出各种问题，仓库在很深的目录下时指到 C:\od 这种地方。

.PARAMETER Python
用来打包的 Python 3.12（64 位）的 python.exe。不传时先看 PATH 上的 python 合不合适，再看构建目录里装过的。

.PARAMETER Iscc
Inno Setup 的 ISCC.exe。不传时在 PATH 和常见安装位置里找 Inno Setup 7 / 6。

.PARAMETER SkipInstaller
只出程序目录（构建目录下的 dist\OneDraft），不生成安装程序，也就不需要 Inno Setup。

.PARAMETER SkipSmoke
跳过最后「在应用包里跑示例项目」那一步（要跑好几分钟）。自检和体检照跑。

.EXAMPLE
powershell -ExecutionPolicy Bypass -File desktop\build_windows.ps1 -Version 0.3.0 -BuildDir C:\od

.EXAMPLE
powershell -ExecutionPolicy Bypass -File desktop\build_windows.ps1 -SkipInstaller -BuildDir C:\od
#>
param(
    [string]$Version = "",
    [string]$BuildDir = "",
    [string]$Python = "",
    [string]$Iscc = "",
    [switch]$SkipInstaller,
    [switch]$SkipSmoke
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # Invoke-WebRequest 画进度条非常慢
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}
if ($env:OS -ne "Windows_NT") { throw "这个脚本要在 Windows 上跑（macOS 用 bash desktop/build_macos.sh）" }

# ───────── 参数和路径 ─────────
$ROOT = Split-Path -Parent $PSScriptRoot
$TOTAL = 7 + [int](-not $SkipInstaller)
if (-not $BuildDir) { $BuildDir = Join-Path $ROOT "desktop\.build" }
$BUILD = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($BuildDir).TrimEnd("\")
if ($BUILD.Length -le 3 -or $ROOT.StartsWith($BUILD + "\", [StringComparison]::OrdinalIgnoreCase)) { throw "构建目录不能是仓库本身或它的上一级：$BUILD" }
if (-not $Version) { $Version = $env:ONEDRAFT_VERSION }
if (-not $Version) { $Version = Get-Date -Format "yyyy.MM.dd" }
$Version = ($Version.Trim() -replace "^[vV]", "")
if ($Version -notmatch "^\d+\.\d+\.\d+$") { throw "版本号要像 0.3.0 这样的三段数字（现在是「$Version」）" }

$TOOLS   = Join-Path $ROOT "desktop\build_tools.py"
$VENV    = "$BUILD\venv"
$PY      = "$VENV\Scripts\python.exe"
$RS      = "$BUILD\resources"        # 要放进程序目录的资源
$RSAPP   = "$BUILD\resources-app"    # 交给 PyInstaller 的那一部分（不含 ffmpeg、Chromium、模型、证书：它会去分析数据目录里每个二进制的依赖并改写它们）
$DIST    = "$BUILD\dist"
$APPDIR  = "$DIST\OneDraft"
$INT     = "$APPDIR\_internal"       # Windows 版的程序目录：OneDraft.exe 旁边（PyInstaller 的依赖也在这里）
$EXE     = "$APPDIR\OneDraft.exe"
$OUT     = Join-Path $ROOT "dist"    # 安装程序放这里
$MODELS  = "$BUILD\models"
$MAMBA   = "$BUILD\mamba"            # micromamba 的包缓存：conda 包的许可文本从这里取
$FFENV   = "$BUILD\conda-ffmpeg"
$ICON    = "$BUILD\icon\OneDraft.ico"
$CH      = "$BUILD\selfcheck-home"   # 自检用的「用户的家」：每次从空目录开始
$UTF8    = New-Object System.Text.UTF8Encoding($false)

# ───────── 辅助函数 ─────────
$script:StepNo = 0
function Step([string]$title) {
    $script:StepNo++
    Write-Host ""
    Write-Host ("== {0}/{1} {2}" -f $script:StepNo, $TOTAL, $title)
}

function Run([string]$exe, [string[]]$arguments) {
    # 原生命令：不重定向它的 stderr（Windows PowerShell 5.1 在 $ErrorActionPreference = Stop 下会把那当成错误抛出来），只看退出码
    Push-Location $ROOT
    try { & $exe @arguments; $code = $LASTEXITCODE } finally { Pop-Location }
    if ($code -ne 0) { throw "「$exe $($arguments -join ' ')」没跑通（退出码 $code）" }
}

function Run-Tail([string]$exe, [string[]]$arguments, [int]$tail = 40) {
    # 输出很长、只在出错时才需要看全的命令：正常时只打最后几行
    Push-Location $ROOT
    try { $out = @(& $exe @arguments); $code = $LASTEXITCODE } finally { Pop-Location }
    $show = $out
    if ($code -eq 0 -and $out.Count -gt $tail) { $show = $out[($out.Count - $tail)..($out.Count - 1)] }
    foreach ($l in $show) { Write-Host "   $l" }
    if ($code -ne 0) { throw "「$exe $($arguments -join ' ')」没跑通（退出码 $code）" }
}

function Py([string[]]$arguments) {
    Push-Location $ROOT
    try { $out = & $script:PY @arguments; $code = $LASTEXITCODE } finally { Pop-Location }
    if ($code -ne 0) { throw "python $($arguments -join ' ') 没跑通（退出码 $code）" }
    return (@($out) -join "`n").Trim()
}

function Copy-Tree([string]$src, [string]$dst, [string[]]$more = @(), [switch]$NoEmptyDirs) {
    # robocopy：退出码是一位掩码，小于 8 都算成功（1 = 拷了文件，2 = 目标里有别的文件）
    if (-not (Test-Path -LiteralPath $src -PathType Container)) { throw "找不到目录：$src" }
    $a = @($src, $dst)
    if ($NoEmptyDirs) { $a += "/S" } else { $a += "/E" }
    $a += @("/R:2", "/W:1", "/NFL", "/NDL", "/NJH", "/NJS", "/NP") + $more
    & robocopy.exe @a | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy $src -> $dst 失败（退出码 $LASTEXITCODE）" }
}

function Remove-Tree([string]$path) {
    # 只删构建目录里面的东西
    if (-not $path.StartsWith($BUILD + "\", [StringComparison]::OrdinalIgnoreCase)) { throw "拒绝删除构建目录之外的路径：$path" }
    if (-not (Test-Path -LiteralPath $path)) { return }
    try { Remove-Item -LiteralPath $path -Recurse -Force -ErrorAction Stop }
    catch {
        Start-Process -FilePath "cmd.exe" -ArgumentList "/c rmdir /s /q `"$path`"" -Wait -WindowHidden | Out-Null
        if (Test-Path -LiteralPath $path) { throw "删不掉：$path" }
    }
}

function Quote-Arg([string]$a) {
    # 按CommandLineToArgvW的规矩给参数加引号：含空白或引号才加；引号前的反斜杠要加倍，结尾的反斜杠也要加倍
    if ($a -ne "" -and $a -notmatch '[\s"]') { return $a }
    $q = $a -replace '(\\*)"', '$1$1\"'
    $q = $q -replace '(\\+)$', '$1$1'
    return '"' + $q + '"'
}

function Get-CleanEnv([hashtable]$extra) {
    # 自检用的环境变量：只留系统自带的几项（目录、系统盘、架构），用户相关的全部指到 $CH 下，
    # PATH 只剩系统目录——这台机器上装过的 Python、ffmpeg、node 一概用不上，缺什么都会暴露出来
    $e = @{}
    foreach ($k in "SystemRoot", "WINDIR", "SystemDrive", "ComSpec", "PATHEXT", "OS", "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS",
                   "ProgramData", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "CommonProgramFiles", "CommonProgramFiles(x86)", "CommonProgramW6432") {
        $v = [Environment]::GetEnvironmentVariable($k)
        if ($v) { $e[$k] = $v }
    }
    $win = if ($e.ContainsKey("SystemRoot")) { $e["SystemRoot"] } else { "C:\Windows" }
    if (-not $e.ContainsKey("ComSpec")) { $e["ComSpec"] = "$win\System32\cmd.exe" }
    $e["PATH"] = "$win\System32;$win;$win\System32\Wbem"
    $home1 = "$CH\home"
    $e["USERPROFILE"] = $home1
    $e["LOCALAPPDATA"] = "$home1\AppData\Local"
    $e["APPDATA"] = "$home1\AppData\Roaming"
    $e["TEMP"] = "$home1\AppData\Local\Temp"
    $e["TMP"] = $e["TEMP"]
    $root = [IO.Path]::GetPathRoot($home1)
    $e["HOMEDRIVE"] = $root.TrimEnd("\")
    $e["HOMEPATH"] = $home1.Substring($root.Length - 1)
    $e["USERNAME"] = "onedraft-check"
    foreach ($k in $extra.Keys) { $e[$k] = $extra[$k] }
    return $e
}

function Start-Clean([string]$exe, [string[]]$arguments, [int]$timeoutMin, [hashtable]$extra = @{}) {
    # 在上面那套环境里起一个进程，等它结束，交回退出码和两个输出流。到时间没结束就连它的子进程一起结束掉。
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.Arguments = (($arguments | ForEach-Object { Quote-Arg ([string]$_) }) -join " ")
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [Text.Encoding]::UTF8
    $psi.StandardErrorEncoding = [Text.Encoding]::UTF8
    $psi.WorkingDirectory = $CH
    $psi.EnvironmentVariables.Clear()
    $envMap = Get-CleanEnv $extra
    foreach ($k in $envMap.Keys) { $psi.EnvironmentVariables[$k] = [string]$envMap[$k] }
    $p = [Diagnostics.Process]::Start($psi)
    $ot = $p.StandardOutput.ReadToEndAsync()
    $et = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($timeoutMin * 60 * 1000)) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        Get-BundleProcesses | Stop-Process -Force -ErrorAction SilentlyContinue
        throw "「$exe」超过 $timeoutMin 分钟没结束，已强行结束"
    }
    # 进程退了、但还有子进程占着输出管道的话，输出读不到头：把包里还活着的进程结束掉再读
    if (-not ($ot.Wait(30000) -and $et.Wait(30000))) {
        Write-Host "   ⚠ 有子进程还占着输出管道，先结束程序目录下还活着的进程"
        Get-BundleProcesses | Stop-Process -Force -ErrorAction SilentlyContinue
        $null = $ot.Wait(10000)
        $null = $et.Wait(10000)
    }
    $out = ""; $err = ""
    if ($ot.IsCompleted -and -not $ot.IsFaulted) { $out = $ot.Result }
    if ($et.IsCompleted -and -not $et.IsFaulted) { $err = $et.Result }
    return @{ Code = $p.ExitCode; Out = $out; Err = $err }
}

function Show-Result($r, [string]$what, [int]$tail = 400) {
    $lines = @((($r.Out + "`n" + $r.Err) -split "`r?`n") | Where-Object { $_.Trim() -ne "" })
    if ($lines.Count -gt $tail) { $lines = $lines[($lines.Count - $tail)..($lines.Count - 1)] }
    foreach ($l in $lines) { Write-Host "   $l" }
    if ($r.Code -ne 0) { throw "✗ $what 没过（退出码 $($r.Code)），打包终止（产物不可用）" }
}

function Get-BundleProcesses {
    # 映像在程序目录下的全部进程：OneDraft.exe、包里的 Chromium、Playwright 的 node.exe……
    $prefix = $APPDIR + "\"
    foreach ($p in Get-Process -ErrorAction SilentlyContinue) {
        try { if ($p.Path -and $p.Path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { $p } } catch {}
    }
}

function Get-TreeStamp([string]$root) {
    # 目录里每个文件的大小和修改时间：跑过自检之后再比一遍，有变化说明有代码往程序目录里写了东西
    $h = @{}
    $prefix = $root.TrimEnd("\") + "\"
    foreach ($f in Get-ChildItem -LiteralPath $root -Recurse -File -Force) {
        $h[$f.FullName.Substring($prefix.Length)] = "{0}|{1}" -f $f.Length, $f.LastWriteTimeUtc.Ticks
    }
    return $h
}

function Test-Py312([string]$exe) {
    if (-not $exe -or -not (Test-Path -LiteralPath $exe -PathType Leaf)) { return $false }
    try { $out = & $exe -c "import struct, sys; print('%d.%d' % sys.version_info[:2], struct.calcsize('P') * 8)"; $code = $LASTEXITCODE }
    catch { return $false }
    return ($code -eq 0 -and ("$out".Trim() -eq "3.12 64"))
}

function Find-Iscc {
    if ($Iscc) {
        if (-not (Test-Path -LiteralPath $Iscc -PathType Leaf)) { throw "找不到 ISCC.exe：$Iscc" }
        return (Resolve-Path -LiteralPath $Iscc).Path
    }
    # PATH 上有多份时只取第一份：Get-Command 会把它们全列出来，$c.Source 就成了个数组
    $c = Get-Command ISCC.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { return $c.Source }
    foreach ($base in ${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA) {
        if (-not $base) { continue }
        foreach ($ver in "Inno Setup 7", "Inno Setup 6") {
            $p = Join-Path (Join-Path $base $ver) "ISCC.exe"
            if (Test-Path -LiteralPath $p -PathType Leaf) { return $p }
        }
    }
    throw "没找到 Inno Setup（生成安装程序要用）：装 Inno Setup 7（或 choco install innosetup）；只出程序目录可以加 -SkipInstaller；也可以用 -Iscc 指定 ISCC.exe"
}

function Get-RepoStatus {
    # 仓库里已跟踪文件的状态：打包前后各看一次，有差别说明打包过程改了仓库里的文件
    if (-not (Test-Path -LiteralPath (Join-Path $ROOT ".git"))) { return "" }
    # 只要一份：GitHub 的 Windows 机器 PATH 上有四份 git.exe，全列出来的话 $git.Source 是拼起来的一串路径
    $git = Get-Command git.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $git) { return "" }
    Push-Location $ROOT
    try { return (@(& $git.Source status --porcelain --untracked-files=no) -join "`n").Trim() }
    finally { Pop-Location }
}

function Get-SizeMB([string]$dir) {
    return [math]::Round(((Get-ChildItem -LiteralPath $dir -Recurse -File -Force | Measure-Object -Property Length -Sum).Sum / 1MB), 0)
}

# ───────── 开工 ─────────
Write-Host "OneDraft $Version · Windows x64"
Write-Host "   仓库：$ROOT"
Write-Host "   构建：$BUILD"
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
$STATUS0 = Get-RepoStatus

# ───────── 1. Python、虚拟环境、Chromium ─────────
Step "构建环境：Python 3.12、虚拟环境、Chromium"
$BASEPY = $null
if ($Python) {
    if (-not (Test-Py312 $Python)) { throw "-Python 指定的不是 64 位的 Python 3.12：$Python" }
    $BASEPY = $Python
} else {
    # PATH 上的 python.exe 可能有好几个（微软商店的占位程序排在前面），逐个试
    foreach ($c in @(Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue)) {
        if (Test-Py312 $c.Source) { $BASEPY = $c.Source; break }
    }
}
if (-not $BASEPY -and (Test-Py312 "$BUILD\python\python.exe")) { $BASEPY = "$BUILD\python\python.exe" }
if (-not $BASEPY) {
    # 3.12 系列最后一个带 Windows 安装包的版本（和 macOS 的 desktop/fetch_python.sh 一致）。装进构建目录，不进 PATH、不建快捷方式
    $ver = "3.12.10"
    $mirror = if ($env:PYTHON_MIRROR) { $env:PYTHON_MIRROR.TrimEnd("/") } else { "https://www.python.org/ftp/python" }
    $arc = "$BUILD\python-installer.exe"
    Write-Host "→ 下载 Python $ver（$mirror）"
    Invoke-WebRequest -Uri "$mirror/$ver/python-$ver-amd64.exe" -OutFile $arc -UseBasicParsing
    Remove-Tree "$BUILD\python"
    $inst = Start-Process -FilePath $arc -ArgumentList "/quiet InstallAllUsers=0 TargetDir=`"$BUILD\python`" Include_launcher=0 PrependPath=0 Shortcuts=0 Include_test=0 Include_doc=0 Include_tcltk=0 AssociateFiles=0" -Wait -PassThru
    if ($inst.ExitCode -ne 0 -and $inst.ExitCode -ne 3010) { throw "Python 安装包没装成（退出码 $($inst.ExitCode)）" }
    $BASEPY = "$BUILD\python\python.exe"
}
if (-not (Test-Py312 $BASEPY)) { throw "打包要用 64 位的 Python 3.12：$BASEPY" }
Write-Host "   Python：$BASEPY"
if (-not (Test-Path -LiteralPath $PY -PathType Leaf)) { Run $BASEPY @("-m", "venv", $VENV) }
Run $PY @("-m", "pip", "install", "-q", "-U", "pip", "wheel")
Run $PY @("-m", "pip", "install", "-q", "-r", (Join-Path $ROOT "requirements.txt"), "certifi", "pyinstaller")
$pk = @((Py @("-m", "pip", "list", "--format=freeze", "--disable-pip-version-check")) -split "`n" | Where-Object { $_ -match "^(pyinstaller|numpy|sherpa.?onnx|playwright|pyJianYingDraft|pillow|pywebview)==" })
Write-Host ("   " + ($pk -join "  "))

$env:PLAYWRIGHT_BROWSERS_PATH = "$BUILD\ms-playwright"   # Chromium 放在构建目录里，不动用户缓存
$CHROME_REV = Py @($TOOLS, "chromium-revision")
$CHROME_SRC = "$BUILD\ms-playwright\chromium-$CHROME_REV"
if (-not (Test-Path -LiteralPath $CHROME_SRC -PathType Container)) { Run $PY @("-m", "playwright", "install", "chromium") }   # 只要完整版 Chromium
$CHROME_DIR = Get-ChildItem -Path "$CHROME_SRC\chrome-win*" -Directory | Select-Object -First 1   # chrome-win64（新版）/ chrome-win（旧版）
if (-not $CHROME_DIR -or -not (Test-Path -LiteralPath (Join-Path $CHROME_DIR.FullName "chrome.exe"))) { throw "✗ 没找到下载好的 Chromium：$CHROME_SRC" }
Write-Host "   Chromium：$CHROME_REV（$($CHROME_DIR.Name)）"

# ───────── 2. ffmpeg ─────────
Step "ffmpeg（带 subtitles / drawtext 滤镜的那份，conda-forge 的构建）和它依赖的 dll"
$MM = "$BUILD\mm\Library\bin\micromamba.exe"
if (-not (Test-Path -LiteralPath $MM -PathType Leaf)) {
    # 单文件的 conda，不需要装 Anaconda。这个地址给的是一个 tar.bz2（conda 包的格式），里面只有 Library/bin/micromamba.exe
    $arc = "$BUILD\micromamba.tar.bz2"
    Write-Host "→ 下载 micromamba"
    Invoke-WebRequest -Uri "https://micro.mamba.pm/api/micromamba/win-64/latest" -OutFile $arc -UseBasicParsing
    Remove-Tree "$BUILD\mm"
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $MM) | Out-Null
    Py @("-c", "import sys, tarfile; t = tarfile.open(sys.argv[1], 'r:bz2'); m = [x for x in t.getmembers() if x.name == 'Library/bin/micromamba.exe'][0]; open(sys.argv[2], 'wb').write(t.extractfile(m).read())", $arc, $MM) | Out-Null
}
$env:MAMBA_ROOT_PREFIX = $MAMBA
if (-not (Test-Path -LiteralPath "$FFENV\Library\bin\ffmpeg.exe" -PathType Leaf)) {
    Remove-Tree $FFENV
    Run $MM @("create", "-y", "-q", "-p", $FFENV, "-c", "conda-forge", "ffmpeg")
}

# ───────── 3. 资源 ─────────
Step "资源：代码、转写模型、ffmpeg、Chromium、图标、yt-dlp、根证书"
Remove-Tree $RS
New-Item -ItemType Directory -Force -Path $RS | Out-Null
$EXCL = @("/XD", "__pycache__", ".build", "icon", "renders", "/XF", ".DS_Store", "*.bak*")
foreach ($d in "workbench", "engine", "motion", "covers", "examples", "wbpipe", "tools") {
    Copy-Tree (Join-Path $ROOT $d) (Join-Path $RS $d) $EXCL
}
foreach ($f in "desktop\launcher.py", "onedraft.py", "AGENTS.md", "README.md", "THIRD_PARTY.md", "LICENSE") {
    Copy-Item -LiteralPath (Join-Path $ROOT $f) -Destination (Join-Path $RS (Split-Path -Leaf $f))
}
# 转写模型（模型来自 sherpa-onnx 的 GitHub Releases）
$SV = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09"
if (-not (Test-Path -LiteralPath "$MODELS\asr\$SV\model.int8.onnx" -PathType Leaf)) { Run $PY @((Join-Path $ROOT "tools\fetch_models.py"), $MODELS) }
Copy-Tree "$MODELS\asr" "$RS\models\asr"
# ffmpeg + 它依赖的 dll（Windows 按「可执行文件自己所在的目录」找 dll，所以全部放在一起）
$BIN = "$RS\bin"
New-Item -ItemType Directory -Force -Path $BIN | Out-Null
Get-ChildItem -LiteralPath "$FFENV\Library\bin" -Filter *.dll -File | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $BIN }
foreach ($f in "ffmpeg.exe", "ffprobe.exe") { Copy-Item -LiteralPath (Join-Path "$FFENV\Library\bin" $f) -Destination $BIN }
# Chromium
Copy-Tree $CHROME_DIR.Parent.FullName "$RS\chromium\chromium-$CHROME_REV"
# 图标（.ico 给 OneDraft.exe、快捷方式和安装程序用）
Remove-Tree (Split-Path -Parent $ICON)
Run $PY @((Join-Path $ROOT "desktop\make_icon.py"), (Split-Path -Parent $ICON))
# yt-dlp（B 站等视频站下载用，约 3 MB 的 zipapp，跑在包里的 Python 上）
Write-Host "→ 下载 yt-dlp"
Invoke-WebRequest -Uri "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp" -OutFile "$BIN\yt-dlp.py" -UseBasicParsing
Py @("-c", "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).testzip() is None or sys.exit(1)", "$BIN\yt-dlp.py") | Out-Null
# 根证书：包里的 OpenSSL 用它校验 HTTPS（见 desktop/launcher.py 的 prepare）
New-Item -ItemType Directory -Force -Path "$RS\ssl" | Out-Null
Copy-Item -LiteralPath (Py @("-c", "import certifi; print(certifi.where())")) -Destination "$RS\ssl\cert.pem"
Write-Host "   资源体积：$(Get-SizeMB $RS) MB"

# ───────── 4. PyInstaller ─────────
Step "冻结启动器（PyInstaller）：Python 运行时和第三方库 → dist\OneDraft"
# ffmpeg、Chromium、模型不交给 PyInstaller：它会去分析数据目录里每个二进制的依赖并改写它们，Chromium 这种自带整套框架的会被弄坏。
# 这三样（连同根证书）在 PyInstaller 跑完后原样拷进 _internal。
Remove-Tree $RSAPP
New-Item -ItemType Directory -Force -Path $RSAPP | Out-Null
Get-ChildItem -LiteralPath $RS | Where-Object { $_.Name -notin @("bin", "chromium", "models", "ssl") } | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $RSAPP -Recurse
}
Run $PY @($TOOLS, "win-manifest", "$BUILD\manifest.xml")            # PyInstaller 的默认清单 + activeCodePage=UTF-8（见 build_tools.py）
Run $PY @($TOOLS, "win-version-info", $Version, "$BUILD\version_info.txt")
# OneDraft 自己的模块不打进包（运行时从 _internal 里的源码加载），所以要把它们用到的标准库模块显式带上
$HID = @()
foreach ($m in ((Py @($TOOLS, "stdlib-imports", $ROOT)) -split "\s+")) { if ($m) { $HID += @("--hidden-import", $m) } }
$PI = @("-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--onedir", "--name", "OneDraft",
        "--icon", $ICON, "--version-file", "$BUILD\version_info.txt", "--manifest", "$BUILD\manifest.xml",
        "--add-data", "$RSAPP;.",
        "--collect-all", "numpy", "--collect-all", "sherpa_onnx", "--collect-all", "pyJianYingDraft", "--collect-all", "playwright",
        "--collect-all", "jieba", "--collect-all", "pymediainfo", "--collect-all", "PIL",
        "--hidden-import", "PIL.Image", "--hidden-import", "PIL.ImageDraw", "--hidden-import", "PIL.ImageFont", "--hidden-import", "PIL.ImageFilter",
        "--hidden-import", "PIL.features",
        "--collect-submodules", "html", "--collect-submodules", "xml",
        "--hidden-import", "netrc", "--hidden-import", "mimetypes", "--hidden-import", "http.cookies", "--hidden-import", "http.client",
        "--hidden-import", "email.utils") + $HID + @(
        # 窗口用的是包里的 Chromium（launcher.py 的 open_window_win），pywebview 在 Windows 上要带的 pythonnet / .NET 不打进来
        "--exclude-module", "tkinter", "--exclude-module", "matplotlib", "--exclude-module", "pytest", "--exclude-module", "IPython",
        "--exclude-module", "webview", "--exclude-module", "pythonnet", "--exclude-module", "clr", "--exclude-module", "clr_loader",
        "--distpath", $DIST, "--workpath", "$BUILD\pyinstaller", "--specpath", $BUILD,
        (Join-Path $ROOT "desktop\launcher.py"))
Remove-Tree $DIST
Run-Tail $PY $PI 60
if (-not (Test-Path -LiteralPath $EXE -PathType Leaf)) { throw "✗ PyInstaller 没有输出 $EXE" }

# ───────── 5. 收尾：程序目录 ─────────
Step "收尾：把资源、标准库源码、许可、版本号放进 _internal"
foreach ($d in "bin", "chromium", "models", "ssl") { Copy-Tree "$RS\$d" "$INT\$d" }
# 整份标准库的源码兜底（去掉测试、IDLE、tk、pip 这些用不到的）。OneDraft 自己的代码不打进可执行文件，
# PyInstaller 不知道它 import 了什么；上面按 ast 扫出来的 hidden-import 难免有漏，漏掉的从这里加载。
$STDLIB = Py @("-c", "import sysconfig; print(sysconfig.get_path('stdlib'))")
Copy-Tree $STDLIB "$INT\stdlib" @("*.py", "/XD", "__pycache__", "site-packages", "test", "idlelib", "tkinter", "turtledemo", "ensurepip", "lib2to3") -NoEmptyDirs
# 第三方许可全文
$LIC = "$INT\licenses"
New-Item -ItemType Directory -Force -Path $LIC | Out-Null
Copy-Item -LiteralPath (Join-Path $ROOT "THIRD_PARTY.md"), (Join-Path $ROOT "LICENSE") -Destination $LIC
Run $PY @((Join-Path $ROOT "desktop\collect_licenses.py"), $VENV, $LIC)
# conda-forge 的 ffmpeg 和它依赖的库：许可文本在 micromamba 的包缓存里（每个包的 info\licenses 或 info\LICENSE*）
$PKGS = "$MAMBA\pkgs"
$DST = "$LIC\conda-ffmpeg"
$n = 0
if (Test-Path -LiteralPath $PKGS -PathType Container) {
    New-Item -ItemType Directory -Force -Path $DST | Out-Null
    foreach ($pkg in Get-ChildItem -LiteralPath $PKGS -Directory) {
        $info = Join-Path $pkg.FullName "info"
        if (-not (Test-Path -LiteralPath $info -PathType Container)) { continue }
        $files = @()
        $licdir = Join-Path $info "licenses"
        if (Test-Path -LiteralPath $licdir -PathType Container) { $files += @(Get-ChildItem -LiteralPath $licdir -Recurse -File) }
        $files += @(Get-ChildItem -LiteralPath $info -File | Where-Object { $_.Name.ToUpperInvariant().StartsWith("LICENSE") -or $_.Name.ToUpperInvariant().StartsWith("COPYING") })
        if ($files.Count -gt 0) {
            $to = Join-Path $DST $pkg.Name
            New-Item -ItemType Directory -Force -Path $to | Out-Null
            foreach ($f in $files) { Copy-Item -LiteralPath $f.FullName -Destination $to }
            $n += $files.Count
        }
    }
}
if ($n -eq 0) { throw "✗ 一份 conda 包的许可文本都没找到（找的是 $PKGS\*\info 下的 licenses、LICENSE*、COPYING*）：ffmpeg 是 GPL 许可，发布时必须随包带上" }
Write-Host "   conda-forge 的许可文本：$n 个文件"
# 版本号（工作台的「关于」从 /api/config 读，见 workbench/server.py 的 app_version）
[IO.File]::WriteAllText("$INT\version.txt", $Version + "`n", $UTF8)
# Windows 上路径超过 260 字符会出问题：装到 C:\Users\<名字>\AppData\Local\Programs\OneDraft 下之后也要放得下
$prefix = $APPDIR + "\"
$longest = Get-ChildItem -LiteralPath $APPDIR -Recurse -File -Force | Sort-Object -Property { $_.FullName.Length } -Descending | Select-Object -First 1
$relLen = $longest.FullName.Length - $prefix.Length
Write-Host "   程序目录：$(Get-SizeMB $APPDIR) MB；最长的相对路径 $relLen 字符（$($longest.FullName.Substring($prefix.Length))）"
if ($relLen -ge 175) { throw "✗ 程序目录里有相对路径达到 $relLen 字符：安装到用户目录下之后会超过 260 字符" }

# ───────── 6. 自检 ─────────
Step "自检：在纯净环境里把打好的包跑一遍（没有 PATH 上的工具、没有用户配置）"
Remove-Tree $CH
foreach ($d in "$CH\drafts", "$CH\home\AppData\Local\Temp", "$CH\home\Documents\OneDraft") { New-Item -ItemType Directory -Force -Path $d | Out-Null }
$CLEAN = @{ OC_DRAFTS = "$CH\drafts"; OC_NO_BROWSER = "1"; ONEDRAFT_DATA_DIR = "$CH\home\Documents\OneDraft" }   # 每次都从干净的数据目录开始
$before = Get-TreeStamp $APPDIR
$STD_MODS = @((Py @($TOOLS, "stdlib-imports", $ROOT)) -split "\s+" | Where-Object { $_ })
$THIRD_MODS = @((Py @($TOOLS, "thirdparty-imports", $ROOT)) -split "\s+" | Where-Object { $_ -and $_ -notin @("yt_dlp", "webview", "pythonnet", "clr", "clr_loader") })
# yt_dlp 不作为模块打进包里（应用版带 bin\yt-dlp.py），自检清单里排除，改由 selfcheck 真跑一次验证
if ($STD_MODS.Count -eq 0 -or $THIRD_MODS.Count -eq 0) { throw "✗ 没扫出 OneDraft 用到的模块（标准库 $($STD_MODS.Count) 个、第三方 $($THIRD_MODS.Count) 个）：build_tools.py 的输出不对" }
Write-Host "   自检：标准库 $($STD_MODS.Count) 个、第三方 $($THIRD_MODS.Count) 个模块要能在包里导入（最多 20 分钟）"
$r = Start-Clean $EXE @("$ROOT\desktop\selfcheck.py", ($STD_MODS -join " "), ($THIRD_MODS -join " ")) 20 $CLEAN
Show-Result $r "应用包自检"
# 用户和 agent 在应用包里跑的命令行入口：体检要能过（服务启动和体检共用的那几步在这里真跑一遍）
$r = Start-Clean $EXE @("$INT\onedraft.py", "doctor") 10 $CLEAN
$n = @(($r.Out -split "`n") | Where-Object { $_.StartsWith("✓") }).Count
foreach ($l in ($r.Out -split "`n")) { if ($l.Trim()) { Write-Host "   $($l.TrimEnd())" } }
if ($r.Code -ne 0) {
    foreach ($l in ($r.Err -split "`n")) { if ($l.Trim()) { Write-Host "   $($l.TrimEnd())" } }
    throw "✗ 应用包里的 onedraft.py doctor 没过（退出码 $($r.Code)），打包终止"
}
Write-Host "   onedraft.py doctor：$n 项 ✓"
if (-not $SkipSmoke) {
    # 示例项目整条跑一遍并推送一份草稿
    Write-Host "   示例项目整条流水线跑一遍（最多 60 分钟）…"
    $r = Start-Clean $EXE @("$ROOT\desktop\smoke.py") 60 $CLEAN
    Show-Result $r "应用包里跑示例项目"
}
$after = Get-TreeStamp $APPDIR
$changed = @()
foreach ($k in $after.Keys) {
    if (-not $before.ContainsKey($k)) { $changed += "新增 $k" }
    elseif ($before[$k] -ne $after[$k]) { $changed += "改动 $k" }
}
if ($changed.Count -gt 0) {
    $changed | Select-Object -First 20 | ForEach-Object { Write-Host "   $_" }
    throw "✗ 跑过自检之后程序目录里有 $($changed.Count) 个文件变了（有代码往程序目录里写文件），打包终止"
}
Write-Host "   自检、体检$(if (-not $SkipSmoke) { '、示例项目' })都跑过，程序目录没有被改动"

if ($SkipInstaller) {
    $STATUS1 = Get-RepoStatus
    if ($STATUS1 -ne $STATUS0) { throw "✗ 打包过程改动了仓库里的文件（git status 和打包前不一样）" }
    Write-Host ""
    Write-Host "✓ 程序目录：$APPDIR（没有生成安装程序：-SkipInstaller）"
    return
}

# ───────── 7. 安装程序 ─────────
Step "安装程序（Inno Setup）→ $($OUT | Split-Path -Leaf)\OneDraft-$Version-win64.exe"
$iscc = Find-Iscc
Run $iscc @("/DVersion=$Version", "/DSourceDir=$APPDIR", "/DOutDir=$OUT", "/DIconFile=$ICON", (Join-Path $ROOT "desktop\installer.iss"))
$SETUP = Join-Path $OUT "OneDraft-$Version-win64.exe"
if (-not (Test-Path -LiteralPath $SETUP -PathType Leaf)) { throw "✗ 没找到安装程序：$SETUP" }
$fi = Get-Item -LiteralPath $SETUP
$vi = $fi.VersionInfo
Write-Host "   安装程序：$SETUP（$("{0:N0}" -f $fi.Length) 字节）"
Write-Host "   SHA-256：$((Get-FileHash -LiteralPath $SETUP -Algorithm SHA256).Hash.ToLowerInvariant())"
Write-Host "   文件属性里的版本：$($vi.ProductName) $($vi.ProductVersion)"
if (-not $vi.ProductVersion.StartsWith($Version)) { throw "✗ 安装程序文件属性里的版本不对：$($vi.ProductVersion)（应为 $Version）" }
# 程序本体的版本信息和清单（activeCodePage=UTF-8：中文 Windows 上进程的代码页不再跟着系统语言走）
$ev = (Get-Item -LiteralPath $EXE).VersionInfo.ProductVersion
if (-not $ev.StartsWith($Version)) { throw "✗ OneDraft.exe 文件属性里的版本不对：$ev（应为 $Version）" }
$bytes = [IO.File]::ReadAllBytes($EXE)
$text = [Text.Encoding]::GetEncoding(28591).GetString($bytes)   # 按字节原样转成字符串来找：清单在可执行文件里是 UTF-8 存的
if ($text -notmatch "activeCodePage") { throw "✗ OneDraft.exe 里没有带 activeCodePage 的清单（--manifest 没生效）" }

$STATUS1 = Get-RepoStatus
if ($STATUS1 -ne $STATUS0) { throw "✗ 打包过程改动了仓库里的文件（git status 和打包前不一样）" }
Write-Host ""
Write-Host "✓ 安装程序：$SETUP"
Write-Host "  试装：$SETUP /VERYSILENT /SUPPRESSMSGBOXES /NORESTART      看窗口：powershell -ExecutionPolicy Bypass -File desktop\check_window.ps1 -AppDir `$env:LOCALAPPDATA\Programs\OneDraft"
