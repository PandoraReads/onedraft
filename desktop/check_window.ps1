<#
.SYNOPSIS
在 Windows 上把装好的 OneDraft 起起来，确认它开出了自己的窗口、服务在应答，再关掉。

.DESCRIPTION
.github/workflows/build-windows.yml 在静默安装之后跑它；本机想看一眼装好的应用能不能开窗口也可以用。做的事：
  1. 用清过的环境起 OneDraft.exe：用户目录、草稿目录、数据目录都指到一个临时「家」里，不碰这台机器上真实的配置和数据，
     PATH 上也只剩系统目录（装了什么都用不上）
  2. 等服务应答 /api/config，核对是应用版（is_desktop）、Windows 平台、版本号对、数据目录落在临时「家」里
  3. 等包里的 Chromium 开出窗口（任务栏上能看见的那种），打印窗口标题和进程路径；-Shot 时再截一张整屏
  4. 关窗，等 OneDraft.exe 退出，确认安装目录下没有残留的进程，删掉临时「家」
任何一步不成立都非零退出。
窗口能不能真的画出来取决于这个脚本跑在不是交互式的登录会话里：会话里没有桌面时第 3 步会不过。

.PARAMETER AppDir
程序目录（OneDraft.exe 所在的目录）。默认安装位置是 %LOCALAPPDATA%\Programs\OneDraft。

.PARAMETER Shot
截图保存到哪（PNG，可选）。不传就不截。

.PARAMETER Port
让 OneDraft 用的端口（OC_PORT），默认 8899。这个端口上已经有东西在应答时脚本不跑。

.PARAMETER Version
期望的版本号（可选）。传了就核对 /api/config 报的 version。

.EXAMPLE
powershell -ExecutionPolicy Bypass -File desktop\check_window.ps1 -AppDir "$env:LOCALAPPDATA\Programs\OneDraft" -Version 0.3.0
#>
param(
    [Parameter(Mandatory = $true)][string]$AppDir,
    [string]$Shot = "",
    [int]$Port = 8899,
    [string]$Version = ""
)

$ErrorActionPreference = "Stop"
if ($env:OS -ne "Windows_NT") { throw "这个脚本要在 Windows 上跑" }
$AppDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($AppDir).TrimEnd("\")
$EXE = Join-Path $AppDir "OneDraft.exe"
$CHROMIUM = Join-Path $AppDir "_internal\chromium"
if (-not (Test-Path -LiteralPath $EXE -PathType Leaf)) { throw "找不到 $EXE（-AppDir 要指到 OneDraft.exe 所在的目录）" }
$script:failed = @()

function Quote-Arg([string]$a) {
    # 按CommandLineToArgvW的规矩给参数加引号：含空白或引号才加；引号前的反斜杠要加倍，结尾的反斜杠也要加倍
    if ($a -ne "" -and $a -notmatch '[\s"]') { return $a }
    $q = $a -replace '(\\*)"', '$1$1\"'
    $q = $q -replace '(\\+)$', '$1$1'
    return '"' + $q + '"'
}

function Get-ProcessesUnder([string]$dir) {
    # 映像在 dir 下的全部进程（OneDraft.exe、包里的 Chromium、Playwright 的 node.exe……），不按进程名找：用户自己开的 chrome.exe 不算
    $prefix = $dir.TrimEnd("\") + "\"
    foreach ($p in Get-Process -ErrorAction SilentlyContinue) {
        try { if ($p.Path -and $p.Path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { $p } } catch {}
    }
}

function Get-Config {
    # 直接问本地服务要 /api/config。不走系统代理（.Proxy = $null），连不上就返回 $null
    try {
        $req = [Net.HttpWebRequest]::Create("http://127.0.0.1:$Port/api/config")
        $req.Proxy = $null
        $req.Timeout = 3000
        $req.ReadWriteTimeout = 3000
        $resp = $req.GetResponse()
        try {
            $sr = New-Object IO.StreamReader($resp.GetResponseStream(), [Text.Encoding]::UTF8)
            return $sr.ReadToEnd()
        } finally { $resp.Close() }
    } catch { return $null }
}

# 这个端口上不能已经有东西在应答：不然等下量到的是上一次没退干净的那个
if (Get-Config) { throw "端口 $Port 上已经有东西在应答（上一次的 OneDraft 没退？），换一个 -Port" }
$left = @(Get-ProcessesUnder $AppDir)
if ($left.Count -gt 0) {   # 上一次没退干净的先结束掉（launcher 启动时也会做这件事，这里是为了等下「没有残留进程」的结论是干净的）
    $left | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
}

# 临时「家」：这一轮的用户目录、草稿目录、数据目录都在里面，跑完删掉
$tempRoot = [IO.Path]::GetTempPath().TrimEnd("\")
$home1 = Join-Path $tempRoot ("od-win-check-" + [Guid]::NewGuid().ToString("N").Substring(0, 8))
foreach ($d in "$home1\AppData\Local\Temp", "$home1\AppData\Roaming", "$home1\Documents\OneDraft", "$home1\drafts", "$home1\cwd") {
    New-Item -ItemType Directory -Force -Path $d | Out-Null
}

# 环境变量：只留系统自带的几项，用户相关的全部指到临时「家」
$e = @{}
foreach ($k in "SystemRoot", "WINDIR", "SystemDrive", "ComSpec", "PATHEXT", "OS", "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS",
               "ProgramData", "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "CommonProgramFiles", "CommonProgramFiles(x86)", "CommonProgramW6432") {
    $v = [Environment]::GetEnvironmentVariable($k)
    if ($v) { $e[$k] = $v }
}
$win = if ($e.ContainsKey("SystemRoot")) { $e["SystemRoot"] } else { "C:\Windows" }
if (-not $e.ContainsKey("ComSpec")) { $e["ComSpec"] = "$win\System32\cmd.exe" }
$e["PATH"] = "$win\System32;$win;$win\System32\Wbem"
$e["USERPROFILE"] = $home1
$e["LOCALAPPDATA"] = "$home1\AppData\Local"
$e["APPDATA"] = "$home1\AppData\Roaming"
$e["TEMP"] = "$home1\AppData\Local\Temp"
$e["TMP"] = $e["TEMP"]
$root = [IO.Path]::GetPathRoot($home1)
$e["HOMEDRIVE"] = $root.TrimEnd("\")
$e["HOMEPATH"] = $home1.Substring($root.Length - 1)
$e["USERNAME"] = "onedraft-check"
$e["OC_PORT"] = "$Port"
$e["OC_DRAFTS"] = "$home1\drafts"
$e["ONEDRAFT_DATA_DIR"] = "$home1\Documents\OneDraft"
$e["ONEDRAFT_DESKTOP_DEBUG"] = "1"     # 不把运行日志写进文件，启动器的输出留在标准输出上，这个脚本才读得到
$e["ONEDRAFT_AUTOCLOSE"] = "240"       # 看门狗：这个脚本自己没走到最后，窗口过 4 分钟也会自己关
$e["PYTHONUNBUFFERED"] = "1"           # 启动器是用 os._exit 退出的，缓冲里的输出会丢；不缓冲的话「窗口：…」那一行能读到

$p = $null
$ot = $null; $et = $null
try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $EXE
    $psi.Arguments = ""
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [Text.Encoding]::UTF8
    $psi.StandardErrorEncoding = [Text.Encoding]::UTF8
    $psi.WorkingDirectory = "$home1\cwd"
    $psi.EnvironmentVariables.Clear()
    foreach ($k in $e.Keys) { $psi.EnvironmentVariables[$k] = [string]$e[$k] }
    $p = [Diagnostics.Process]::Start($psi)
    $ot = $p.StandardOutput.ReadToEndAsync()
    $et = $p.StandardError.ReadToEndAsync()
    Write-Host "   已启动：$EXE（端口 $Port）"

    # ── 1. 服务应答 ──
    $deadline = (Get-Date).AddSeconds(60)
    $cfg = $null
    while ((Get-Date) -lt $deadline -and -not $p.HasExited) {
        $t = Get-Config
        if ($t) {
            try { $cfg = $t | ConvertFrom-Json } catch { $cfg = $null }
            if ($cfg) { break }
        }
        Start-Sleep -Milliseconds 500
    }
    if (-not $cfg) {
        $script:failed += "60 秒内服务没有应答 http://127.0.0.1:$Port/api/config（进程" + $(if ($p.HasExited) { "已经退出，退出码 $($p.ExitCode)" } else { "还在跑" }) + "）"
    } else {
        if ($cfg.is_desktop -ne $true) { $script:failed += "/api/config 的 is_desktop 不是 true（$($cfg.is_desktop)）：起的是源码版，不是应用包" }
        if ($cfg.platform -ne "win32") { $script:failed += "/api/config 的 platform 是 $($cfg.platform)，应为 win32" }
        if ($Version -and "$($cfg.version)" -ne $Version) { $script:failed += "/api/config 报的版本是 $($cfg.version)，应为 $Version" }
        if ("$($cfg.data_root)" -ine "$home1\Documents\OneDraft") { $script:failed += "数据目录是 $($cfg.data_root)，没有落到临时目录 $home1\Documents\OneDraft（会碰到真实数据）" }
        if ("$($cfg.conf_dir)" -ine "$home1\AppData\Local\OneDraft") { $script:failed += "配置目录是 $($cfg.conf_dir)，没有落到临时目录 $home1\AppData\Local\OneDraft（会碰到真实配置）" }
        Write-Host "   版本：$($cfg.version)$(if ($Version) { "（要求 $Version）" })"
        Write-Host "   数据目录：$($cfg.data_root)"
        Write-Host "   配置目录：$($cfg.conf_dir)"
    }

    # ── 2. 窗口 ──
    $w = $null
    if ($cfg) {
        $deadline = (Get-Date).AddSeconds(45)
        while ((Get-Date) -lt $deadline -and -not $p.HasExited) {
            $w = Get-ProcessesUnder $CHROMIUM | Where-Object { $_.MainWindowHandle -ne [IntPtr]::Zero } | Select-Object -First 1
            if ($w) { break }
            Start-Sleep -Milliseconds 500
        }
        if (-not $w) {
            $script:failed += "45 秒内没看到包里的 Chromium 开出窗口（$CHROMIUM 下没有带窗口句柄的进程）"
            foreach ($q in @(Get-ProcessesUnder $CHROMIUM)) {
                try { Write-Host "   包里的 Chromium 进程 $($q.Id)：窗口句柄 $($q.MainWindowHandle)，会话 $($q.SessionId)" } catch {}
            }
        } else {
            foreach ($path in @("/", "/web/app.js", "/web/app.css")) {
                try {
                    $resp = Invoke-WebRequest -Uri "http://127.0.0.1:$Port$path" -UseBasicParsing -TimeoutSec 8
                    Write-Host "HTTP $path $($resp.StatusCode) $($resp.RawContentLength) title=$($resp.Content -match '<title>OneDraft')"
                } catch { Write-Host "HTTP failed $path $_" }
            }
            Start-Sleep -Seconds 10
            $w.Refresh()
            Write-Host "Original title $($w.MainWindowTitle)"
            Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | ForEach-Object { Write-Host ($_.CommandLine.Substring(0,[math]::Min(130,$_.CommandLine.Length))) }
            $file = $w.Path
            $n = 0
            foreach ($opts in @('--disable-background-mode','--disable-gpu','--disable-extensions','--disable-gpu --disable-extensions')) {
                $n++
                $profile = "C:\od\test-profile-$n"
                $proc = Start-Process $file -ArgumentList "--app=http://127.0.0.1:$Port/ --no-first-run --no-default-browser-check --user-data-dir=$profile --enable-logging --log-file=C:\od\check$n.log $opts" -PassThru
                Start-Sleep -Seconds 7
                $proc.Refresh()
                Write-Host "Probe $opts $($proc.MainWindowTitle)"
                if (Test-Path "C:\od\check$n.log") { Get-Content "C:\od\check$n.log" -Tail 6 | ForEach-Object { Write-Host $_.Substring(0,[math]::Min(230,$_.Length)) } }
                if (-not $proc.HasExited) { $null = $proc.CloseMainWindow(); $null = $proc.WaitForExit(3000) }
            }
            $w.Refresh()
            if ($w.MainWindowTitle -notmatch 'OneDraft') { $script:failed += "OneDraft page did not load" }
            Start-Sleep -Seconds 10
            $w.Refresh()
            Write-Host "   窗口：$($w.Path)"
            Write-Host "   窗口标题：「$($w.MainWindowTitle)」"
        }
        Write-Host "   （这个脚本跑在会话 $((Get-Process -Id $PID).SessionId)；会话里没有桌面时窗口句柄是 0）"
    }

    # ── 3. 截图 ──
    if ($Shot -and $w) {
        try {
            Add-Type -AssemblyName System.Windows.Forms, System.Drawing
            Start-Sleep -Seconds 6   # 等页面画完
            $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
            $bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height)
            $g = [System.Drawing.Graphics]::FromImage($bmp)
            try {
                $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
                $dir = Split-Path -Parent $Shot
                if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
                $bmp.Save($Shot, [System.Drawing.Imaging.ImageFormat]::Png)
            } finally { $g.Dispose(); $bmp.Dispose() }
            Write-Host "   截图：$Shot"
        } catch { Write-Host "   ⚠ 截图没存成：$($_.Exception.Message)" }
    }

    # ── 4. 关窗、等退出 ──
    if ($w) { $null = $w.CloseMainWindow() }
    if ($p.HasExited -or $p.WaitForExit(30000)) {
        Write-Host "   关窗后 OneDraft.exe 自己退出了（退出码 $($p.ExitCode)）"
    } else {
        $script:failed += "关窗 30 秒后 OneDraft.exe 还没退出"
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        $null = $p.WaitForExit(10000)
    }
} finally {
    # 不管中间出了什么事：进程结束了、临时「家」删掉
    if ($p -and -not $p.HasExited) {
        & taskkill.exe /PID $p.Id /T /F | Out-Null
        $null = $p.WaitForExit(10000)
    }
    @(Get-ProcessesUnder $AppDir) | Stop-Process -Force -ErrorAction SilentlyContinue
    if ($ot) { $null = $ot.Wait(15000) }
    if ($et) { $null = $et.Wait(15000) }
    if ($home1.StartsWith($tempRoot + "\", [StringComparison]::OrdinalIgnoreCase) -and (Split-Path -Leaf $home1).StartsWith("od-win-check-")) {
        Start-Sleep -Seconds 2   # 包里的 Chromium 退出后要过一下才放开用户目录上的占用
        Remove-Item -LiteralPath $home1 -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# 启动器的输出：「窗口：<exe>」这一行说明窗口是谁开的（包里的 Chromium 起不来时它会退回到系统里的 Chrome / Edge）
$out = ""; $err = ""
if ($ot -and $ot.IsCompleted -and -not $ot.IsFaulted) { $out = $ot.Result }
if ($et -and $et.IsCompleted -and -not $et.IsFaulted) { $err = $et.Result }
$winLine = @($out -split "`r?`n" | Where-Object { $_ -match "窗口：|改用系统默认浏览器" }) | Select-Object -First 1
if ($winLine) {
    Write-Host "   启动器：$($winLine.Trim())"
    $who = ($winLine -replace "^.*窗口：", "").Trim()
    if ($winLine -match "窗口：" -and -not $who.StartsWith($CHROMIUM + "\", [StringComparison]::OrdinalIgnoreCase)) { $script:failed += "窗口不是包里的 Chromium 开的，退回到了系统浏览器：$who" }
    if ($winLine -match "改用系统默认浏览器") { $script:failed += "包里的 Chromium 和系统的 Chrome / Edge 都打不开，改用了系统默认浏览器" }
}
foreach ($l in (@($out -split "`r?`n") + @($err -split "`r?`n") | Where-Object { $_.Trim() -ne "" } | Select-Object -Last 40)) { Write-Host "   │ $l" }

Start-Sleep -Seconds 3
$left = @(Get-ProcessesUnder $AppDir)
if ($left.Count -gt 0) {
    foreach ($q in $left) { try { Write-Host "   残留进程：$($q.Path)" } catch {} }
    $left | Stop-Process -Force -ErrorAction SilentlyContinue
    $script:failed += "OneDraft.exe 退出后安装目录下还有 $($left.Count) 个进程活着"
}
if (Test-Path -LiteralPath $home1) { $script:failed += "临时目录没删掉：$home1" }

Write-Host ""
if ($script:failed.Count -gt 0) {
    foreach ($f in $script:failed) { Write-Host "✗ $f" }
    exit 1
}
Write-Host "✓ 装好的 OneDraft 起得来、开得出自己的窗口、关窗后退出干净"
