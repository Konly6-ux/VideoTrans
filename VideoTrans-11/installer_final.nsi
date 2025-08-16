# VideoTrans Mimi定制版 - 最终安装程序
# 解决所有依赖问题的完整安装包

!define APP_NAME "VideoTrans Mimi定制版"
!define APP_VERSION "1.0"
!define APP_PUBLISHER "VideoTrans Team"
!define APP_URL "https://videotrans.com"
!define APP_DESCRIPTION "专业的视频翻译和配音工具 - 完整版"
!define APP_EXE "VideoTrans.exe"

# 安装程序属性
Name "${APP_NAME}"
OutFile "VideoTrans_完整安装包_v${APP_VERSION}.exe"
InstallDir "$PROGRAMFILES64\${APP_NAME}"
InstallDirRegKey HKLM "Software\${APP_NAME}" "InstallDir"
RequestExecutionLevel admin

# 界面设置
!include "MUI2.nsh"
!include "FileFunc.nsh"
!define MUI_ABORTWARNING
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"

# 如果有logo图片
!ifexist "logo_banner.png"
    !define MUI_HEADERIMAGE
    !define MUI_HEADERIMAGE_BITMAP "logo_banner.png"
!endif

!ifexist "splash_screen.png"
    !define MUI_WELCOMEFINISHPAGE_BITMAP "splash_screen.png"
!endif

# 安装页面
!insertmacro MUI_PAGE_WELCOME
!ifexist "LICENSE"
    !insertmacro MUI_PAGE_LICENSE "LICENSE"
!endif
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "立即启动 ${APP_NAME}"
!insertmacro MUI_PAGE_FINISH

# 卸载页面
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

# 语言
!insertmacro MUI_LANGUAGE "SimpChinese"

# 版本信息
VIProductVersion "1.0.0.0"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileDescription" "${APP_DESCRIPTION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileVersion" "1.0.0.0"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "LegalCopyright" "© 2025 ${APP_PUBLISHER}"

Icon "icon.ico"

# 核心程序安装
Section "核心程序 (必需)" SecCore
    SectionIn RO  # 必须安装
    
    SetOutPath "$INSTDIR"
    DetailPrint "正在安装VideoTrans核心程序..."
    
    # 复制主程序目录
    File /r "dist\VideoTrans\*"
    
    # 确保mimi_custom目录存在
    CreateDirectory "$INSTDIR\mimi_custom"
    
    # 复制配置文件 (如果存在)
    !ifexist "mimi_custom\cfg.json"
        File /oname=$INSTDIR\mimi_custom\cfg.json "mimi_custom\cfg.json"
        DetailPrint "已安装核心配置文件"
    !endif
    
    # 复制其他重要文件
    !ifexist "使用说明.md"
        File "使用说明.md"
    !endif
    
    !ifexist "LICENSE"
        File "LICENSE"
    !endif
    
    # 创建卸载程序
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    
    # 注册表项
    WriteRegStr HKLM "Software\${APP_NAME}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "Software\${APP_NAME}" "Version" "${APP_VERSION}"
    
    # 添加到控制面板
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayIcon" "$INSTDIR\${APP_EXE}"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "NoRepair" 1
    
    # 计算大小
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

# 桌面快捷方式
Section "桌面快捷方式" SecDesktop
    CreateShortCut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" \
        "" "$INSTDIR\${APP_EXE}" 0 SW_SHOWNORMAL \
        "" "${APP_DESCRIPTION}"
SectionEnd

# 开始菜单
Section "开始菜单快捷方式" SecStartMenu
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" \
        "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0
    
    !ifexist "$INSTDIR\使用说明.md"
        CreateShortCut "$SMPROGRAMS\${APP_NAME}\使用说明.lnk" \
            "$INSTDIR\使用说明.md"
    !endif
    
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\卸载 ${APP_NAME}.lnk" \
        "$INSTDIR\Uninstall.exe"
SectionEnd

# 授权管理工具
Section "授权管理工具" SecAuthTools
    # 创建启动脚本
    FileOpen $0 "$INSTDIR\启动授权服务器.bat" w
    FileWrite $0 "@echo off$\r$\n"
    FileWrite $0 "echo 启动VideoTrans授权服务器...$\r$\n"
    FileWrite $0 "cd /d \"$INSTDIR\"$\r$\n"
    FileWrite $0 "python deployment\server\app_local.py$\r$\n"
    FileWrite $0 "pause$\r$\n"
    FileClose $0
    
    FileOpen $0 "$INSTDIR\管理工具.bat" w
    FileWrite $0 "@echo off$\r$\n"
    FileWrite $0 "echo 启动VideoTrans管理工具...$\r$\n"
    FileWrite $0 "cd /d \"$INSTDIR\"$\r$\n"
    FileWrite $0 "python admin_tools.py$\r$\n"
    FileWrite $0 "pause$\r$\n"
    FileClose $0
    
    # 添加到开始菜单
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\启动授权服务器.lnk" \
        "$INSTDIR\启动授权服务器.bat"
    CreateShortCut "$SMPROGRAMS\${APP_NAME}\管理工具.lnk" \
        "$INSTDIR\管理工具.bat"
SectionEnd

# 组件描述
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} \
        "VideoTrans核心程序和所有必要依赖（必须安装）"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} \
        "在桌面创建快捷方式"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecStartMenu} \
        "在开始菜单创建程序组"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecAuthTools} \
        "授权服务器和管理工具快捷方式"
!insertmacro MUI_FUNCTION_DESCRIPTION_END

# 安装前检查
Function .onInit
    # 检查是否已安装
    ReadRegStr $R0 HKLM \
        "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
        "UninstallString"
    StrCmp $R0 "" done
    
    MessageBox MB_OKCANCEL|MB_ICONEXCLAMATION \
        "${APP_NAME} 已经安装。$\n$\n点击确定卸载旧版本并继续安装新版本。" \
        IDOK uninst
    Abort
    
    uninst:
        ClearErrors
        ExecWait '$R0 _?=$INSTDIR'
    
    done:
FunctionEnd

# 卸载程序
Section "Uninstall"
    # 删除文件
    Delete "$INSTDIR\${APP_EXE}"
    Delete "$INSTDIR\Uninstall.exe"
    Delete "$INSTDIR\*.md"
    Delete "$INSTDIR\*.bat"
    RMDir /r "$INSTDIR\_internal"
    RMDir /r "$INSTDIR\mimi_custom"
    RMDir /r "$INSTDIR\deployment"
    RMDir /r "$INSTDIR\videotrans"
    RMDir /r "$INSTDIR\ffmpeg"
    RMDir "$INSTDIR"
    
    # 删除快捷方式
    Delete "$DESKTOP\${APP_NAME}.lnk"
    RMDir /r "$SMPROGRAMS\${APP_NAME}"
    
    # 删除注册表
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
    DeleteRegKey HKLM "Software\${APP_NAME}"
    
SectionEnd
