#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 最终安装程序制作工具
解决所有依赖问题，创建真正的Windows安装程序
"""

import os
import sys
import shutil
import subprocess
import json
import time
from pathlib import Path

class FinalInstallerCreator:
    def __init__(self):
        self.project_root = Path.cwd()
        self.build_dir = self.project_root / "final_build"
        self.dist_dir = self.project_root / "final_dist"
        
    def clean_previous_builds(self):
        """清理之前的构建文件"""
        print("🧹 清理之前的构建文件...")
        
        # 清理目录
        for dir_path in [self.build_dir, self.dist_dir, "build", "dist"]:
            if os.path.exists(dir_path):
                shutil.rmtree(dir_path, ignore_errors=True)
                print(f"   [OK] 已清理: {dir_path}")
        
        # 清理文件
        for file_pattern in ["*.spec", "VideoTrans*.exe"]:
            for file_path in self.project_root.glob(file_pattern):
                try:
                    os.remove(file_path)
                    print(f"   [OK] 已删除: {file_path}")
                except:
                    pass
    
    def create_final_spec(self):
        """创建最终的PyInstaller配置文件"""
        print("[NOTE] 创建最终PyInstaller配置...")
        
        spec_content = '''# -*- mode: python ; coding: utf-8 -*-
"""
VideoTrans 最终构建配置
解决cfg.json缺失问题，包含所有必要组件
"""

import os
import sys
from pathlib import Path

# 确保路径正确
project_root = os.path.dirname(os.path.abspath(SPEC))

# 数据文件列表
datas = [
    # === 核心配置文件 ===
    ('mimi_custom', 'mimi_custom'),  # 包含cfg.json的完整目录
    
    # === 授权系统 ===
    ('videotrans/license', 'videotrans/license'),
    ('deployment', 'deployment'),
    
    # === 语言和界面 ===
    ('videotrans/language', 'videotrans/language'),
    ('videotrans/styles', 'videotrans/styles'),
    ('videotrans/ui', 'videotrans/ui'),
    
    # === 提示词和配置 ===
    ('videotrans/prompts', 'videotrans/prompts'),
    
    # === 文档和许可 ===
    ('使用说明.md', '.'),
    ('LICENSE', '.'),
    ('README.md', '.'),
    
    # === 图标和资源 ===
    ('icon.ico', '.'),
    ('*.png', '.'),
    ('splash_screen.png', '.'),
]

# 二进制文件
binaries = []

# FFmpeg处理
ffmpeg_files = [
    'ffmpeg/ffmpeg.exe',
    'ffmpeg/ffprobe.exe'
]

for ffmpeg_file in ffmpeg_files:
    if os.path.exists(ffmpeg_file):
        binaries.append((ffmpeg_file, 'ffmpeg/'))
        print(f"INFO: 添加FFmpeg文件: {ffmpeg_file}")

# 隐藏导入
hiddenimports = [
    # 核心模块
    'videotrans',
    'videotrans.license',
    'videotrans.license.license_manager',
    'videotrans.license.license_dialog',
    
    # GUI框架
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtWidgets',
    'PySide6.QtGui',
    'PySide6.QtNetwork',
    
    # 网络和加密
    'requests',
    'urllib3',
    'cryptography',
    'cryptography.fernet',
    
    # 数据库
    'sqlite3',
    'sqlalchemy',
    'flask',
    'flask_sqlalchemy',
    
    # AI和处理
    'torch',
    'torchvision',
    'torchaudio',
    'numpy',
    'cv2',
    'PIL',
    'edge_tts',
    
    # 音频视频处理
    'pydub',
    'soundfile',
    'av',
    
    # 其他重要模块
    'json',
    'configparser',
    'threading',
    'multiprocessing',
    'queue',
    'asyncio',
]

# 分析配置
a = Analysis(
    ['sp.py'],
    pathex=[project_root],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'jupyter',
        'notebook',
        'IPython',
        'pytest',
        'sphinx',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

# 处理PyZ
pyz = PYZ(a.pure, a.zipped_data, cipher=None)

# 创建可执行文件
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='VideoTrans',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 不显示控制台窗口
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
    version_file=None,
)

# 收集所有文件
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='VideoTrans'
)
'''
        
        # 写入spec文件
        spec_path = self.project_root / "VideoTrans_Final.spec"
        with open(spec_path, 'w', encoding='utf-8') as f:
            f.write(spec_content)
        
        print(f"   [OK] 已创建: {spec_path}")
        return spec_path
    
    def install_dependencies(self):
        """安装或检查依赖"""
        print("[PACKAGE] 检查和安装依赖...")
        
        required_packages = [
            'pyinstaller',
            'requests',
            'cryptography',
            'flask',
            'flask-sqlalchemy',
        ]
        
        for package in required_packages:
            try:
                result = subprocess.run([
                    sys.executable, '-m', 'pip', 'install', package
                ], capture_output=True, text=True, check=True)
                print(f"   [OK] {package}: 已安装/更新")
            except subprocess.CalledProcessError as e:
                print(f"   [WARN] {package}: 安装失败 - {e}")
    
    def build_executable(self, spec_path):
        """构建可执行文件"""
        print("🔨 构建可执行文件...")
        print("   ⏳ 这可能需要几分钟时间，请耐心等待...")
        
        try:
            result = subprocess.run([
                sys.executable, '-m', 'PyInstaller', 
                '--clean', '--noconfirm', str(spec_path)
            ], check=True, capture_output=True, text=True)
            
            print("   [OK] 可执行文件构建成功!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"   [ERROR] 构建失败: {e}")
            print(f"   错误输出: {e.stderr}")
            return False
    
    def create_nsis_script(self):
        """创建NSIS安装程序脚本"""
        print("[NOTE] 创建NSIS安装程序脚本...")
        
        nsis_script = '''# VideoTrans Mimi定制版 - 最终安装程序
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
InstallDir "$PROGRAMFILES64\\${APP_NAME}"
InstallDirRegKey HKLM "Software\\${APP_NAME}" "InstallDir"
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
!define MUI_FINISHPAGE_RUN "$INSTDIR\\${APP_EXE}"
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
    File /r "dist\\VideoTrans\\*"
    
    # 确保mimi_custom目录存在
    CreateDirectory "$INSTDIR\\mimi_custom"
    
    # 复制配置文件 (如果存在)
    !ifexist "mimi_custom\\cfg.json"
        File /oname=$INSTDIR\\mimi_custom\\cfg.json "mimi_custom\\cfg.json"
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
    WriteUninstaller "$INSTDIR\\Uninstall.exe"
    
    # 注册表项
    WriteRegStr HKLM "Software\\${APP_NAME}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "Software\\${APP_NAME}" "Version" "${APP_VERSION}"
    
    # 添加到控制面板
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "UninstallString" "$INSTDIR\\Uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayIcon" "$INSTDIR\\${APP_EXE}"
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoModify" 1
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoRepair" 1
    
    # 计算大小
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

# 桌面快捷方式
Section "桌面快捷方式" SecDesktop
    CreateShortCut "$DESKTOP\\${APP_NAME}.lnk" "$INSTDIR\\${APP_EXE}" \\
        "" "$INSTDIR\\${APP_EXE}" 0 SW_SHOWNORMAL \\
        "" "${APP_DESCRIPTION}"
SectionEnd

# 开始菜单
Section "开始菜单快捷方式" SecStartMenu
    CreateDirectory "$SMPROGRAMS\\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\${APP_NAME}.lnk" \\
        "$INSTDIR\\${APP_EXE}" "" "$INSTDIR\\${APP_EXE}" 0
    
    !ifexist "$INSTDIR\\使用说明.md"
        CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\使用说明.lnk" \\
            "$INSTDIR\\使用说明.md"
    !endif
    
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\卸载 ${APP_NAME}.lnk" \\
        "$INSTDIR\\Uninstall.exe"
SectionEnd

# 授权管理工具
Section "授权管理工具" SecAuthTools
    # 创建启动脚本
    FileOpen $0 "$INSTDIR\\启动授权服务器.bat" w
    FileWrite $0 "@echo off$\\r$\\n"
    FileWrite $0 "echo 启动VideoTrans授权服务器...$\\r$\\n"
    FileWrite $0 "cd /d \\"$INSTDIR\\"$\\r$\\n"
    FileWrite $0 "python deployment\\server\\app_local.py$\\r$\\n"
    FileWrite $0 "pause$\\r$\\n"
    FileClose $0
    
    FileOpen $0 "$INSTDIR\\管理工具.bat" w
    FileWrite $0 "@echo off$\\r$\\n"
    FileWrite $0 "echo 启动VideoTrans管理工具...$\\r$\\n"
    FileWrite $0 "cd /d \\"$INSTDIR\\"$\\r$\\n"
    FileWrite $0 "python admin_tools.py$\\r$\\n"
    FileWrite $0 "pause$\\r$\\n"
    FileClose $0
    
    # 添加到开始菜单
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\启动授权服务器.lnk" \\
        "$INSTDIR\\启动授权服务器.bat"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\管理工具.lnk" \\
        "$INSTDIR\\管理工具.bat"
SectionEnd

# 组件描述
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} \\
        "VideoTrans核心程序和所有必要依赖（必须安装）"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} \\
        "在桌面创建快捷方式"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecStartMenu} \\
        "在开始菜单创建程序组"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecAuthTools} \\
        "授权服务器和管理工具快捷方式"
!insertmacro MUI_FUNCTION_DESCRIPTION_END

# 安装前检查
Function .onInit
    # 检查是否已安装
    ReadRegStr $R0 HKLM \\
        "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" \\
        "UninstallString"
    StrCmp $R0 "" done
    
    MessageBox MB_OKCANCEL|MB_ICONEXCLAMATION \\
        "${APP_NAME} 已经安装。$\\n$\\n点击确定卸载旧版本并继续安装新版本。" \\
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
    Delete "$INSTDIR\\${APP_EXE}"
    Delete "$INSTDIR\\Uninstall.exe"
    Delete "$INSTDIR\\*.md"
    Delete "$INSTDIR\\*.bat"
    RMDir /r "$INSTDIR\\_internal"
    RMDir /r "$INSTDIR\\mimi_custom"
    RMDir /r "$INSTDIR\\deployment"
    RMDir /r "$INSTDIR\\videotrans"
    RMDir /r "$INSTDIR\\ffmpeg"
    RMDir "$INSTDIR"
    
    # 删除快捷方式
    Delete "$DESKTOP\\${APP_NAME}.lnk"
    RMDir /r "$SMPROGRAMS\\${APP_NAME}"
    
    # 删除注册表
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}"
    DeleteRegKey HKLM "Software\\${APP_NAME}"
    
SectionEnd
'''
        
        nsis_path = self.project_root / "installer_final.nsi"
        with open(nsis_path, 'w', encoding='utf-8') as f:
            f.write(nsis_script)
        
        print(f"   [OK] 已创建NSIS脚本: {nsis_path}")
        return nsis_path
    
    def verify_cfg_json(self):
        """验证cfg.json文件存在"""
        print("[SEARCH] 验证cfg.json文件...")
        
        cfg_paths = [
            "mimi_custom/cfg.json",
            "dist/VideoTrans/mimi_custom/cfg.json",
            "dist/VideoTrans/_internal/mimi_custom/cfg.json"
        ]
        
        found_cfg = False
        for cfg_path in cfg_paths:
            if os.path.exists(cfg_path):
                print(f"   [OK] 找到配置文件: {cfg_path}")
                found_cfg = True
                
                # 检查文件内容
                try:
                    with open(cfg_path, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    print(f"   [OK] 配置文件格式正确，包含 {len(config)} 个配置项")
                except Exception as e:
                    print(f"   [WARN] 配置文件格式问题: {e}")
        
        if not found_cfg:
            print("   [WARN] 未找到cfg.json，创建默认配置...")
            self.create_default_cfg()
    
    def create_default_cfg(self):
        """创建默认的cfg.json文件"""
        default_config = {
            "last_dir": "",
            "cuda": False,
            "lang": "zh",
            "theme": "light",
            "voice_rate": "+0%",
            "video_rate": 1.0,
            "separate_model": "uvr5",
            "whisper_model": "base",
            "whisper_type": "openai",
            "tts_type": "edge",
            "translator": "google",
            "proxy": "",
            "ffmpeg_cmd": "",
            "app_mode": "biaozhun"
        }
        
        os.makedirs("mimi_custom", exist_ok=True)
        cfg_path = "mimi_custom/cfg.json"
        
        with open(cfg_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, ensure_ascii=False, indent=2)
        
        print(f"   [OK] 已创建默认配置: {cfg_path}")
    
    def create_installation_guide(self):
        """创建安装说明文档"""
        print("📋 创建安装说明...")
        
        guide_content = """# VideoTrans Mimi定制版 - 安装使用指南

## [START] 安装步骤

### 1. 运行安装程序
1. 双击 `VideoTrans_完整安装包_v1.0.exe`
2. 如果出现安全警告，点击"更多信息" → "仍要运行"
3. 选择安装目录（推荐默认位置）
4. 选择要安装的组件（推荐全选）
5. 等待安装完成（约5-10分钟）

### 2. 首次启动
1. 使用桌面快捷方式或开始菜单启动程序
2. 首次运行会要求输入卡密
3. 输入有效卡密后程序会自动激活
4. 激活成功后即可正常使用

## 🎫 卡密管理

### 可用卡密类型
- **7天体验版**: 适合新用户试用
- **30天标准版**: 适合日常使用
- **90天专业版**: 适合重度用户
- **365天企业版**: 适合商业用途

### 管理工具
- **启动授权服务器**: 运行本地授权验证
- **管理工具**: 查看系统状态和生成新卡密

## [TOOLS] 功能说明

### 主要功能
1. **视频翻译**: 自动识别语音并翻译
2. **语音合成**: 高质量的多语言配音
3. **字幕生成**: 自动生成多语言字幕
4. **批量处理**: 支持多文件批量操作

### 支持格式
- **输入格式**: MP4, AVI, MOV, MKV等
- **输出格式**: MP4, AVI等
- **字幕格式**: SRT, VTT等

## [CONFIG] 故障排除

### 常见问题
1. **程序无法启动**: 确保授权服务器正在运行
2. **卡密验证失败**: 检查网络连接和卡密格式
3. **处理失败**: 确认输入文件格式和权限
4. **界面异常**: 重启程序或重新安装

### 技术支持
- 查看程序日志文件
- 使用管理工具诊断
- 参考详细文档

## 📞 联系方式

如需技术支持，请提供：
1. 错误描述和截图
2. 系统环境信息
3. 程序日志文件
4. 联系方式

---

**感谢使用VideoTrans Mimi定制版！**
"""
        
        guide_path = "安装使用指南.md"
        with open(guide_path, 'w', encoding='utf-8') as f:
            f.write(guide_content)
        
        print(f"   [OK] 已创建安装指南: {guide_path}")
    
    def run_full_build_process(self):
        """运行完整的构建流程"""
        print("[AIM] 开始VideoTrans最终安装程序制作流程")
        print("=" * 60)
        
        try:
            # 1. 清理
            self.clean_previous_builds()
            
            # 2. 验证配置文件
            self.verify_cfg_json()
            
            # 3. 安装依赖
            self.install_dependencies()
            
            # 4. 创建spec文件
            spec_path = self.create_final_spec()
            
            # 5. 构建可执行文件
            if not self.build_executable(spec_path):
                print("[ERROR] 构建失败，停止流程")
                return False
            
            # 6. 创建NSIS脚本
            nsis_path = self.create_nsis_script()
            
            # 7. 创建说明文档
            self.create_installation_guide()
            
            # 8. 最终状态报告
            self.print_final_status()
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 构建过程中发生错误: {e}")
            return False
    
    def print_final_status(self):
        """打印最终状态"""
        print("\n" + "=" * 60)
        print("[SUCCESS] VideoTrans 最终安装程序制作完成！")
        print("=" * 60)
        
        # 检查生成的文件
        if os.path.exists("dist/VideoTrans/VideoTrans.exe"):
            exe_size = os.path.getsize("dist/VideoTrans/VideoTrans.exe") / (1024*1024)
            print(f"[OK] 主程序: VideoTrans.exe ({exe_size:.1f} MB)")
        
        if os.path.exists("dist/VideoTrans"):
            total_size = sum(
                os.path.getsize(os.path.join(dirpath, filename))
                for dirpath, dirnames, filenames in os.walk("dist/VideoTrans")
                for filename in filenames
            ) / (1024*1024)
            print(f"[OK] 完整程序包: {total_size:.1f} MB")
        
        print("\n📋 下一步操作:")
        print("1. 下载NSIS: https://nsis.sourceforge.io/Download")
        print("2. 右键点击 installer_final.nsi → 'Compile NSIS Script'")
        print("3. 生成最终安装包: VideoTrans_完整安装包_v1.0.exe")
        
        print("\n[AIM] 生成的文件:")
        for file_name in [
            "dist/VideoTrans/VideoTrans.exe",
            "installer_final.nsi", 
            "安装使用指南.md",
            "VideoTrans_Final.spec"
        ]:
            if os.path.exists(file_name):
                print(f"   [OK] {file_name}")
            else:
                print(f"   [ERROR] {file_name}")

def main():
    """主函数"""
    creator = FinalInstallerCreator()
    success = creator.run_full_build_process()
    
    if success:
        print("\n[SUCCESS] 所有步骤完成！您现在可以创建Windows安装程序了！")
        return 0
    else:
        print("\n[ERROR] 构建过程中出现错误，请检查上述信息")
        return 1

if __name__ == "__main__":
    exit(main()) 