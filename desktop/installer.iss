; OneDraft 的 Windows 安装程序脚本（Inno Setup 6.5 以上：简体中文语言文件是按 6.5.0+ 的消息写的；GitHub 的 Windows 机器上用 choco 的 innosetup 包，现在是 6.7.1）。由 desktop\build_windows.ps1 在打包的最后一步调用：
;   ISCC /DVersion=0.3.0 /DSourceDir=<构建目录>\dist\OneDraft /DOutDir=<仓库>\dist /DIconFile=<构建目录>\icon\OneDraft.ico desktop\installer.iss
; 出 <仓库>\dist\OneDraft-<版本>-win64.exe。手动跑也可以（不传 /D 时版本号是 0.0.0、程序目录取 ..\dist\OneDraft）。
;
; 几个取舍：
; · 装到当前用户的 %LOCALAPPDATA%\Programs\OneDraft 下，不要管理员权限（想给所有用户装：命令行加 /ALLUSERS）
; · 数据（文档\OneDraft）和配置（%LOCALAPPDATA%\OneDraft）不在安装目录里，卸载时原样保留
; · 不写 [UninstallDelete]：用户把安装目录指到一个已经有东西的文件夹时，卸载不能把别的东西删掉
; · 安装包没有代码签名证书：第一次运行时 Windows 会弹 SmartScreen，README 里写了怎么继续

#ifndef Version
  #define Version "0.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\dist\OneDraft"
#endif
#ifndef OutDir
  #define OutDir "..\dist"
#endif
#ifndef IconFile
  #define IconFile "..\desktop\.build\icon\OneDraft.ico"
#endif

[Setup]
; AppId 固定下来：以后升级安装认得出是同一个程序（换成别的值就会被当成另一个程序、装出第二份）
AppId={{d5d39228-919a-4579-9993-381d64ee7b0a
AppName=OneDraft
AppVersion={#Version}
AppVerName=OneDraft {#Version}
AppPublisher=Rae Pam
AppCopyright=Copyright (c) 2026 Rae Pam
AppPublisherURL=https://onedraft.app/
AppSupportURL=https://onedraft.app/
AppUpdatesURL=https://github.com/PandoraReads/onedraft/releases
VersionInfoVersion={#Version}.0
VersionInfoDescription=OneDraft 安装程序
VersionInfoProductName=OneDraft
VersionInfoProductVersion={#Version}
DefaultDirName={localappdata}\Programs\OneDraft
DefaultGroupName=OneDraft
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=commandline
; 只出 64 位包。要求 Windows 10 1903 起：OneDraft.exe 的清单里声明了 activeCodePage（进程按 UTF-8 处理中文），1903 之前的系统不认
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.18362
; 安装 / 卸载时 OneDraft 如果开着，请用户先关掉（卸载和升级不替用户重启程序）
CloseApplications=yes
RestartApplications=no
; 700 MB 左右的程序目录（Chromium、转写模型、ffmpeg），整包压缩：慢一些，小很多
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes
WizardStyle=modern
SetupIconFile={#IconFile}
UninstallDisplayIcon={app}\OneDraft.exe
OutputDir={#OutDir}
OutputBaseFilename=OneDraft-{#Version}-win64
LicenseFile=..\LICENSE
DisableDirPage=auto

[Languages]
; 简体中文界面靠同目录的 ChineseSimplified.isl（随仓库带着，来源见 THIRD_PARTY.md）。不写 "compiler:Languages\ChineseSimplified.isl"：
; 那个文件是 Inno Setup 7.0.2 才自带的，choco 的 innosetup 包（现在是 6.7.1）里没有，少了它下面 zh. 开头的自定义消息编译不过
Name: "zh"; MessagesFile: "ChineseSimplified.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
zh.DesktopIcon=创建桌面快捷方式(&D)
en.DesktopIcon=Create a &desktop icon
zh.RunApp=启动 OneDraft
en.RunApp=Launch OneDraft

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "*.pyc,*.pyo,__pycache__\*"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\OneDraft"; Filename: "{app}\OneDraft.exe"
Name: "{group}\{cm:UninstallProgram,OneDraft}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\OneDraft"; Filename: "{app}\OneDraft.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\OneDraft.exe"; Description: "{cm:RunApp}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  ChromiumDir: String;
  ResultCode: Integer;
begin
  if CurStep <> ssPostInstall then Exit;
  // Chromium 的受限进程需要读取并执行浏览器文件。仅授权安装包的浏览器目录。
  ChromiumDir := ExpandConstant('{app}\_internal\chromium');
  if not Exec(ExpandConstant('{sys}\icacls.exe'),
      '"' + ChromiumDir + '" /grant *S-1-15-2-2:(OI)(CI)(RX)',
      ExpandConstant('{sys}'), SW_HIDE, ewWaitUntilTerminated, ResultCode)
      or (ResultCode <> 0) then
    RaiseException(Format('Cannot set Chromium sandbox permissions (error %d).', [ResultCode]));
end;
