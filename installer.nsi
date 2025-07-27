; VideoTrans Mimi定制版 完整安装程序
; 生成专业的Windows安装程序，包含所有依赖

!define APP_NAME "VideoTrans Mimi定制版"
!define APP_VERSION "1.0"
!define APP_PUBLISHER "VideoTrans Team"
!define APP_URL "https://videotrans.com"
!define APP_DESCRIPTION "专业的视频翻译和配音工具"
!define APP_EXE "VideoTrans.exe"

; 安装程序属性
Name "${APP_NAME}"
OutFile "VideoTrans_Setup_v${APP_VERSION}.exe"
InstallDir "$PROGRAMFILES64\${APP_NAME}"
InstallDirRegKey HKLM "Software\${APP_NAME}" "InstallDir"
RequestExecutionLevel admin

; 界面设置
!include "MUI2.nsh"
!include "FileFunc.nsh"
!define MUI_ABORTWARNING
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP "logo_banner.png"
!define MUI_WELCOMEFINISHPAGE_BITMAP "splash_screen.png"

; 安装页面
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "立即启动 ${APP_NAME}"
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; 语言
!insertmacro MUI_LANGUAGE "SimpChinese"

; 版本信息
VIProductVersion "1.0.0.0"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileDescription" "${APP_DESCRIPTION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileVersion" "1.0.0.0"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "LegalCopyright" "© 2025 ${APP_PUBLISHER}"

; 安装程序图标
Icon "icon.ico"

Section "核心程序" SecCore
    SectionIn RO  ; 必须安装
    
    SetOutPath "$INSTDIR"
    
    ; 显示安装进度
    DetailPrint "正在安装核心程序文件..."
    
    ; 复制主程序
    File "dist\VideoTrans\VideoTrans.exe"
    
    ; 复制所有依赖文件
    DetailPrint "正在安装程序依赖..."
    SetOutPath "$INSTDIR\_internal"
    File /r "dist\VideoTrans\_internal\*"
    
    ; 复制配置文件
    SetOutPath "$INSTDIR"
    DetailPrint "正在安装配置文件..."
    File /nonfatal "使用说明.md"
    File /nonfatal "LICENSE"
    File /nonfatal "icon.ico"
    
    ; 复制mimi_custom配置
    DetailPrint "正在安装自定义配置..."
    SetOutPath "$INSTDIR\mimi_custom"
    File /r /x "*.pyc" "mimi_custom\*"
    
    ; 复制授权系统
    DetailPrint "正在安装授权系统..."
    SetOutPath "$INSTDIR\deployment"
    File /r /x "*.pyc" "deployment\*"
    
    ; 创建卸载程序
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    
    ; 注册表项
    WriteRegStr HKLM "Software\${APP_NAME}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "Software\${APP_NAME}" "Version" "${APP_VERSION}"
    WriteRegStr HKLM "Software\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    
    ; 添加到程序列表
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "URLInfoAbout" "${APP_URL}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayIcon" "$INSTDIR\${APP_EXE}"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "NoRepair" 1
    
    ; 计算安装大小
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

Section "桌面快捷方式" SecDesktop
    CreateShortCut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0 SW_SHOWNORMAL "" "${APP_DESCRIPTION}"
SectionEnd

Section "开始菜单快捷方式" SecStartMenu
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0 SW_SHOWNORMAL "" "${APP_DESCRIPTION}"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\使用说明.lnk" "$INSTDIR\使用说明.md" "" "" 0
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\卸载 ${APP_NAME}.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\Uninstall.exe" 0
SectionEnd

Section "授权服务器" SecAuthServer
    ; 创建授权服务器启动脚本
    FileOpen $0 "$INSTDIR\start_auth_server.bat" w
    FileWrite $0 "@echo off$\r$\n"
    FileWrite $0 "chcp 65001 > nul$\r$\n"
    FileWrite $0 "echo 正在启动VideoTrans授权服务器...$\r$\n"
    FileWrite $0 "cd /d $\"$INSTDIR$\"$\r$\n"
    FileWrite $0 "python deployment\server\app_local.py$\r$\n"
    FileWrite $0 "pause$\r$\n"
    FileClose $0
    
    ; 创建管理工具启动脚本
    FileOpen $0 "$INSTDIR\admin_tools.bat" w
    FileWrite $0 "@echo off$\r$\n"
    FileWrite $0 "chcp 65001 > nul$\r$\n"
    FileWrite $0 "echo 正在启动VideoTrans管理工具...$\r$\n"
    FileWrite $0 "cd /d $\"$INSTDIR$\"$\r$\n"
    FileWrite $0 "python admin_tools.py$\r$\n"
    FileWrite $0 "pause$\r$\n"
    FileClose $0
    
    ; 创建服务启动快捷方式
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\启动授权服务器.lnk" "$INSTDIR\start_auth_server.bat" "" "" 0
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\管理工具.lnk" "$INSTDIR\admin_tools.bat" "" "" 0
SectionEnd

Section "文件关联" SecFileAssoc
    ; 关联.mp4视频文件
    WriteRegStr HKCR ".mp4\OpenWithList\${APP_EXE}" "" ""
    WriteRegStr HKCR "Applications\${APP_EXE}\shell\open\command" "" '"$INSTDIR\${APP_EXE}" "%1"'
    WriteRegStr HKCR "Applications\${APP_EXE}" "FriendlyAppName" "${APP_NAME}"
    
    ; 关联.srt字幕文件
    WriteRegStr HKCR ".srt\OpenWithList\${APP_EXE}" "" ""
SectionEnd

; 组件描述
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} "VideoTrans核心程序文件和所有必要依赖（必须安装）"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "在桌面创建快捷方式"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecStartMenu} "在开始菜单创建程序组"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecAuthServer} "授权服务器和管理工具"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecFileAssoc} "关联视频和字幕文件"
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; 安装前检查
Function .onInit
    ; 检查是否已安装
    ReadRegStr $R0 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "UninstallString"
    StrCmp $R0 "" done
    
    MessageBox MB_OKCANCEL|MB_ICONEXCLAMATION "${APP_NAME} 已经安装。$\n$\n点击 '确定' 卸载之前的版本，然后继续安装。$\n点击 '取消' 取消安装。" IDOK uninst
    Abort
    
    uninst:
        ClearErrors
        ExecWait '$R0 _?=$INSTDIR'
        
        IfErrors no_remove_uninstaller done
            no_remove_uninstaller:
    
    done:
FunctionEnd

; 安装完成后的处理
Function .onInstSuccess
    ; 显示安装完成信息
    DetailPrint "安装完成！"
    DetailPrint "程序位置: $INSTDIR\${APP_EXE}"
    DetailPrint "授权服务器: $INSTDIR\start_auth_server.bat"
    DetailPrint "管理工具: $INSTDIR\admin_tools.bat"
FunctionEnd

; 卸载程序
Section "Uninstall"
    ; 停止可能运行的进程
    KillProcDLL::KillProc "VideoTrans.exe"
    KillProcDLL::KillProc "python.exe"
    
    ; 删除文件和目录
    Delete "$INSTDIR\${APP_EXE}"
    Delete "$INSTDIR\Uninstall.exe"
    Delete "$INSTDIR\*.md"
    Delete "$INSTDIR\*.ico"
    Delete "$INSTDIR\*.bat"
    RMDir /r "$INSTDIR\_internal"
    RMDir /r "$INSTDIR\mimi_custom"
    RMDir /r "$INSTDIR\deployment"
    RMDir "$INSTDIR"
    
    ; 删除快捷方式
    Delete "$DESKTOP\${APP_NAME}.lnk"
    RMDir /r "$SMPROGRAMS\${APP_NAME}"
    
    ; 删除注册表项
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
    DeleteRegKey HKLM "Software\${APP_NAME}"
    
    ; 删除文件关联
    DeleteRegKey HKCR ".mp4\OpenWithList\${APP_EXE}"
    DeleteRegKey HKCR ".srt\OpenWithList\${APP_EXE}"
    DeleteRegKey HKCR "Applications\${APP_EXE}"
    
SectionEnd 