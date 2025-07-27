#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - Windows安装包构建脚本
使用PyInstaller打包成单一可执行文件
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

def create_spec_file():
    """创建PyInstaller配置文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 主程序分析
a = Analysis(
    ['sp.py'],
    pathex=[],
    binaries=[
        # FFmpeg二进制文件 - 调整路径
        ('ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe', 'ffmpeg/'),
        ('ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe', 'ffmpeg/'),
    ],
    datas=[
        # 模型文件
        ('models', 'models'),
        # 样式文件
        ('videotrans/styles', 'videotrans/styles'),
        # 语言文件
        ('videotrans/language', 'videotrans/language'),
        # 图标和资源
        ('*.ico', '.'),
        ('*.png', '.'),
        # 授权验证模块
        ('videotrans/license', 'videotrans/license'),
        # 提示模板
        ('videotrans/prompts', 'videotrans/prompts'),
    ],
    hiddenimports=[
        'videotrans.license.license_manager',
        'videotrans.license.license_dialog',
        'requests',
        'cryptography',
        'cryptography.fernet',
        'sqlite3',
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
        'numpy',
        'torch',
        'whisper',
        'edge_tts',
        'pydub',
        'soundfile',
        'cv2',
        'PIL',
        'moviepy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'tkinter',
        'jupyter',
        'IPython',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='VideoTrans',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',  # 程序图标
)
'''
    
    with open('VideoTrans.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("✅ PyInstaller配置文件已创建")

def create_installer_script():
    """创建NSIS安装程序脚本"""
    nsis_script = '''!define PRODUCT_NAME "VideoTrans Mimi定制版"
!define PRODUCT_VERSION "1.0"
!define PRODUCT_PUBLISHER "VideoTrans Team"
!define PRODUCT_WEB_SITE "https://videotrans.com"
!define PRODUCT_DIR_REGKEY "Software\\Microsoft\\Windows\\CurrentVersion\\App Paths\\VideoTrans.exe"
!define PRODUCT_UNINST_KEY "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${PRODUCT_NAME}"
!define PRODUCT_UNINST_ROOT_KEY "HKLM"

!include "MUI2.nsh"

; 安装包信息
Name "${PRODUCT_NAME}"
OutFile "VideoTrans_Setup_v${PRODUCT_VERSION}.exe"
InstallDir "$PROGRAMFILES\\VideoTrans"
InstallDirRegKey HKLM "${PRODUCT_DIR_REGKEY}" ""
ShowInstDetails show
ShowUnInstDetails show

; 界面设置
!define MUI_ABORTWARNING
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"

; 欢迎页面
!insertmacro MUI_PAGE_WELCOME
; 许可协议
!insertmacro MUI_PAGE_LICENSE "LICENSE"
; 选择安装目录
!insertmacro MUI_PAGE_DIRECTORY
; 安装确认
!insertmacro MUI_PAGE_INSTFILES
; 完成页面
!define MUI_FINISHPAGE_RUN "$INSTDIR\\VideoTrans.exe"
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_INSTFILES

; 语言
!insertmacro MUI_LANGUAGE "SimpChinese"

Section "主程序" SEC01
  SetOutPath "$INSTDIR"
  SetOverwrite ifnewer
  File "dist\\VideoTrans.exe"
  File "icon.ico"
  File "LICENSE"
  File "README.md"
  File "使用说明.md"
  
  ; 创建开始菜单快捷方式
  CreateDirectory "$SMPROGRAMS\\VideoTrans"
  CreateShortCut "$SMPROGRAMS\\VideoTrans\\VideoTrans.lnk" "$INSTDIR\\VideoTrans.exe"
  CreateShortCut "$SMPROGRAMS\\VideoTrans\\卸载.lnk" "$INSTDIR\\uninst.exe"
  
  ; 创建桌面快捷方式
  CreateShortCut "$DESKTOP\\VideoTrans.lnk" "$INSTDIR\\VideoTrans.exe"
SectionEnd

Section -AdditionalIcons
  WriteIniStr "$INSTDIR\\${PRODUCT_NAME}.url" "InternetShortcut" "URL" "${PRODUCT_WEB_SITE}"
  CreateShortCut "$SMPROGRAMS\\VideoTrans\\Website.lnk" "$INSTDIR\\${PRODUCT_NAME}.url"
SectionEnd

Section -Post
  WriteUninstaller "$INSTDIR\\uninst.exe"
  WriteRegStr HKLM "${PRODUCT_DIR_REGKEY}" "" "$INSTDIR\\VideoTrans.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayName" "$(^Name)"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "UninstallString" "$INSTDIR\\uninst.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayIcon" "$INSTDIR\\VideoTrans.exe"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "URLInfoAbout" "${PRODUCT_WEB_SITE}"
  WriteRegStr ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}" "Publisher" "${PRODUCT_PUBLISHER}"
SectionEnd

Function un.onUninstSuccess
  HideWindow
  MessageBox MB_ICONINFORMATION|MB_OK "$(^Name) 已成功地从你的计算机中移除。"
FunctionEnd

Function un.onInit
  MessageBox MB_ICONQUESTION|MB_YESNO|MB_DEFBUTTON2 "你确实要完全移除 $(^Name) ，其及所有的组件？" IDYES +2
  Abort
FunctionEnd

Section Uninstall
  Delete "$INSTDIR\\${PRODUCT_NAME}.url"
  Delete "$INSTDIR\\uninst.exe"
  Delete "$INSTDIR\\VideoTrans.exe"
  Delete "$INSTDIR\\icon.ico"
  Delete "$INSTDIR\\LICENSE"
  Delete "$INSTDIR\\README.md"
  Delete "$INSTDIR\\使用说明.md"

  Delete "$SMPROGRAMS\\VideoTrans\\Uninstall.lnk"
  Delete "$SMPROGRAMS\\VideoTrans\\Website.lnk"
  Delete "$SMPROGRAMS\\VideoTrans\\VideoTrans.lnk"
  Delete "$DESKTOP\\VideoTrans.lnk"

  RMDir "$SMPROGRAMS\\VideoTrans"
  RMDir "$INSTDIR"

  DeleteRegKey ${PRODUCT_UNINST_ROOT_KEY} "${PRODUCT_UNINST_KEY}"
  DeleteRegKey HKLM "${PRODUCT_DIR_REGKEY}"
  SetAutoClose true
SectionEnd
'''
    
    with open('installer.nsi', 'w', encoding='utf-8') as f:
        f.write(nsis_script)
    
    print("✅ NSIS安装程序脚本已创建")

def build_executable():
    """使用PyInstaller构建可执行文件"""
    print("🔍 检查PyInstaller...")
    
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
    except ImportError:
        print("⚠️ 正在安装PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "PyInstaller"], check=True)
    
    print("🚀 开始构建可执行文件...")
    
    # 清理旧的构建文件
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # 使用PyInstaller构建
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--clean",
        "--noconfirm", 
        "VideoTrans.spec"
    ]
    
    print(f"执行命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 可执行文件构建成功")
        
        # 检查文件大小
        exe_path = Path('dist/VideoTrans.exe')
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"📦 可执行文件大小: {size_mb:.1f} MB")
            print(f"📁 文件位置: {exe_path.absolute()}")
        else:
            print("❌ 可执行文件未找到")
            return False
    else:
        print("❌ 构建失败:")
        print(result.stderr)
        return False
    
    return True

def create_release_package():
    """创建发布包"""
    print("📦 创建发布包...")
    
    release_dir = Path('release')
    if release_dir.exists():
        shutil.rmtree(release_dir)
    release_dir.mkdir()
    
    # 复制可执行文件
    shutil.copy2('dist/VideoTrans.exe', release_dir / 'VideoTrans.exe')
    
    # 复制文档
    docs = ['LICENSE', 'README.md', '使用说明.md', 'icon.ico']
    for doc in docs:
        if os.path.exists(doc):
            shutil.copy2(doc, release_dir / doc)
    
    # 创建版本信息文件
    version_info = {
        'version': '1.0',
        'build_date': '2025-07-28',
        'features': [
            '智能视频翻译',
            '音色克隆技术', 
            '卡密验证系统',
            '在线自动更新',
            '多语言支持'
        ],
        'requirements': 'Windows 10/11 (64位)',
        'contact': 'support@videotrans.com'
    }
    
    with open(release_dir / 'version.json', 'w', encoding='utf-8') as f:
        json.dump(version_info, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 发布包已创建: {release_dir.absolute()}")
    return True

def main():
    """主构建流程"""
    print("🚀 VideoTrans Windows安装包构建器")
    print("=" * 50)
    
    # 检查必要文件
    if not os.path.exists('sp.py'):
        print("❌ 找不到主程序文件 sp.py")
        return False
    
    if not os.path.exists('icon.ico'):
        print("⚠️ 找不到图标文件 icon.ico，将使用默认图标")
    
    # 步骤1: 创建配置文件
    create_spec_file()
    
    # 步骤2: 构建可执行文件  
    if not build_executable():
        return False
    
    # 步骤3: 创建发布包
    create_release_package()
    
    # 步骤4: 创建安装程序脚本
    create_installer_script()
    
    print("\n🎉 构建完成！")
    print("\n📋 接下来的步骤:")
    print("1. ✅ 可执行文件: dist/VideoTrans.exe")
    print("2. ✅ 发布包: release/ 目录")
    print("3. 📝 安装程序脚本: installer.nsi")
    print("4. 💡 使用NSIS编译器生成安装包:")
    print("   - 下载并安装NSIS")
    print("   - 右键点击 installer.nsi → Compile NSIS Script")
    print("   - 生成 VideoTrans_Setup_v1.0.exe")
    
    return True

if __name__ == "__main__":
    main() 