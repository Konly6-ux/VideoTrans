; Inno Setup 安装程序脚本 - Mimi定制版1.0
; 创建专业的Windows安装程序

[Setup]
; 基本信息
AppName=Mimi定制版
AppVersion=1.0
AppPublisher=Mimi定制版开发团队
AppPublisherURL=https://github.com/mimi-custom
AppSupportURL=https://github.com/mimi-custom/support
AppUpdatesURL=https://github.com/mimi-custom/updates
DefaultDirName={autopf}\Mimi定制版
DefaultGroupName=Mimi定制版
AllowNoIcons=yes
LicenseFile=LICENSE.txt
OutputDir=installer
OutputBaseFilename=Mimi定制版1.0安装程序
SetupIconFile=videotrans\styles\icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

; 安装程序外观
WizardImageFile=videotrans\styles\logo.png
WizardSmallImageFile=videotrans\styles\icon.png

; 版本信息
VersionInfoVersion=1.0.0.0
VersionInfoCompany=Mimi定制版开发团队
VersionInfoDescription=Mimi定制版 - 专业视频翻译配音工具
VersionInfoCopyright=Copyright (C) 2024 Mimi定制版开发团队
VersionInfoProductName=Mimi定制版
VersionInfoProductVersion=1.0.0.0

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
; 主程序文件
Source: "dist\sp.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "videotrans\styles\icon.ico"; DestDir: "{app}\styles"; Flags: ignoreversion
Source: "videotrans\styles\logo.png"; DestDir: "{app}\styles"; Flags: ignoreversion

; 核心模块
Source: "videotrans\*.py"; DestDir: "{app}\videotrans"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\*.txt"; DestDir: "{app}\videotrans"; Flags: ignoreversion
Source: "videotrans\*.json"; DestDir: "{app}\videotrans"; Flags: ignoreversion

; 子模块
Source: "videotrans\component\*"; DestDir: "{app}\videotrans\component"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\configure\*"; DestDir: "{app}\videotrans\configure"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\gui\*"; DestDir: "{app}\videotrans\gui"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\language\*"; DestDir: "{app}\videotrans\language"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\mainwin\*"; DestDir: "{app}\videotrans\mainwin"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\process\*"; DestDir: "{app}\videotrans\process"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\prompts\*"; DestDir: "{app}\videotrans\prompts"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\recognition\*"; DestDir: "{app}\videotrans\recognition"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\separate\*"; DestDir: "{app}\videotrans\separate"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\styles\*"; DestDir: "{app}\videotrans\styles"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\task\*"; DestDir: "{app}\videotrans\task"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\translator\*"; DestDir: "{app}\videotrans\translator"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\tts\*"; DestDir: "{app}\videotrans\tts"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\ui\*"; DestDir: "{app}\videotrans\ui"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\util\*"; DestDir: "{app}\videotrans\util"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "videotrans\winform\*"; DestDir: "{app}\videotrans\winform"; Flags: ignoreversion recursesubdirs createallsubdirs

; 文档
Source: "docs\*.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "docs\EN\*.md"; DestDir: "{app}\docs\EN"; Flags: ignoreversion
Source: "docs\ES\*.md"; DestDir: "{app}\docs\ES"; Flags: ignoreversion
Source: "docs\IT\*.md"; DestDir: "{app}\docs\IT"; Flags: ignoreversion
Source: "docs\pt-BR\*.md"; DestDir: "{app}\docs\pt-BR"; Flags: ignoreversion

; 工具脚本
Source: "*.py"; DestDir: "{app}"; Flags: ignoreversion; Excludes: "sp.py"

; 创建必要的目录
Source: "models\*"; DestDir: "{app}\models"; Flags: ignoreversion recursesubdirs createallsubdirs; Check: DirExists("models")

[Icons]
Name: "{group}\Mimi定制版"; Filename: "{app}\sp.exe"; IconFilename: "{app}\videotrans\styles\icon.ico"
Name: "{group}\{cm:UninstallProgram,Mimi定制版}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Mimi定制版"; Filename: "{app}\sp.exe"; IconFilename: "{app}\videotrans\styles\icon.ico"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\Mimi定制版"; Filename: "{app}\sp.exe"; IconFilename: "{app}\videotrans\styles\icon.ico"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\sp.exe"; Description: "{cm:LaunchProgram,Mimi定制版}"; Flags: nowait postinstall skipifsilent

[Code]
// 自定义安装前检查
function InitializeSetup(): Boolean;
begin
  Result := True;
  
  // 检查系统要求
  if not IsWin64 then
  begin
    MsgBox('此程序需要64位Windows系统。', mbError, MB_OK);
    Result := False;
    exit;
  end;
  
  // 检查Windows版本
  if GetWindowsVersion < $06010000 then // Windows 7
  begin
    MsgBox('此程序需要Windows 7或更高版本。', mbError, MB_OK);
    Result := False;
    exit;
  end;
end;

// 安装后处理
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    // 创建配置文件目录
    ForceDirectories(ExpandConstant('{userappdata}\Mimi定制版'));
    
    // 创建模型目录
    ForceDirectories(ExpandConstant('{app}\models'));
    
    // 创建缓存目录
    ForceDirectories(ExpandConstant('{app}\cache'));
    
    // 创建临时目录
    ForceDirectories(ExpandConstant('{app}\temp'));
  end;
end;

// 卸载前处理
function InitializeUninstall(): Boolean;
begin
  Result := True;
  
  // 询问用户是否保留配置文件
  if MsgBox('是否保留用户配置文件？' + #13#10 + '选择"是"将保留您的设置和模型文件。', mbConfirmation, MB_YESNO) = IDYES then
  begin
    // 保留配置文件
    Log('用户选择保留配置文件');
  end
  else
  begin
    // 删除配置文件
    DelTree(ExpandConstant('{userappdata}\Mimi定制版'), True, True, True);
    Log('已删除用户配置文件');
  end;
end; 