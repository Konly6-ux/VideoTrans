#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 完整版 Windows 安装程序构建器
解决所有依赖问题，创建真正的Windows安装程序
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

class CompleteInstallerBuilder:
    def __init__(self):
        self.project_root = Path.cwd()
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.temp_dir = self.project_root / "temp_build"
        
    def clean_previous_builds(self):
        """清理之前的构建文件"""
        print("🧹 清理之前的构建文件...")
        
        dirs_to_clean = [self.build_dir, self.dist_dir, self.temp_dir]
        files_to_clean = [
            "VideoTrans.spec", "VideoTrans_Simple.spec", 
            "VideoTrans_Complete.spec", "installer.nsi"
        ]
        
        for dir_path in dirs_to_clean:
            if dir_path.exists():
                shutil.rmtree(dir_path)
                print(f"[OK] 已删除目录: {dir_path}")
        
        for file_name in files_to_clean:
            file_path = self.project_root / file_name
            if file_path.exists():
                file_path.unlink()
                print(f"[OK] 已删除文件: {file_path}")
    
    def check_dependencies(self):
        """检查所有必要的依赖文件"""
        print("[SEARCH] 检查项目依赖文件...")
        
        required_files = {
            "主程序": ["sp.py"],
            "配置文件": ["mimi_custom/cfg.json"],
            "FFmpeg工具": ["ffmpeg/ffmpeg.exe", "ffmpeg/ffprobe.exe"],
            "授权系统": ["videotrans/license/__init__.py"],
            "文档资源": ["使用说明.md", "LICENSE", "icon.ico"]
        }
        
        missing_files = []
        
        for category, files in required_files.items():
            print(f"\n📂 检查 {category}:")
            for file_path in files:
                full_path = self.project_root / file_path
                if full_path.exists():
                    print(f"  [OK] {file_path}")
                else:
                    print(f"  [ERROR] {file_path} (缺失)")
                    missing_files.append(file_path)
        
        if missing_files:
            print(f"\n[WARN] 发现 {len(missing_files)} 个缺失文件:")
            for file in missing_files:
                print(f"   - {file}")
            
            # 尝试自动修复
            self.auto_fix_missing_files(missing_files)
        
        return len(missing_files) == 0
    
    def auto_fix_missing_files(self, missing_files):
        """自动修复缺失的文件"""
        print("\n[CONFIG] 尝试自动修复缺失文件...")
        
        for file_path in missing_files:
            if file_path == "mimi_custom/cfg.json":
                self.create_default_cfg_json()
            elif file_path == "ffmpeg/ffmpeg.exe":
                print(f"[WARN] {file_path} 需要手动下载FFmpeg")
            elif file_path == "ffmpeg/ffprobe.exe":
                print(f"[WARN] {file_path} 需要手动下载FFmpeg")
    
    def create_default_cfg_json(self):
        """创建默认的cfg.json配置文件"""
        print("[NOTE] 创建默认cfg.json配置文件...")
        
        cfg_path = self.project_root / "mimi_custom"
        cfg_path.mkdir(exist_ok=True)
        
        default_config = {
            "ai302_models": "gpt-4o-mini,gpt-4o,qwen-max,glm-4",
            "homedir": str(Path.home() / "Videos" / "VideoTrans"),
            "lang": "",
            "is_queue": False,
            "crf": 25,
            "preset": "fast",
            "video_codec": 264,
            "audio_rate": 3,
            "video_rate": 1.5,
            "voice_autorate": True,
            "video_autorate": True,
            "fontsize": 16,
            "fontname": "黑体",
            "fontcolor": "&hffffff",
            "subtitle_position": 2,
            "proxy": ""
        }
        
        with open(cfg_path / "cfg.json", 'w', encoding='utf-8') as f:
            json.dump(default_config, f, ensure_ascii=False, indent=2)
        
        print("[OK] 默认cfg.json已创建")
    
    def create_complete_spec(self):
        """创建完整的PyInstaller配置文件"""
        print("[NOTE] 创建完整版PyInstaller配置文件...")
        
        spec_content = '''# -*- mode: python ; coding: utf-8 -*-
"""
VideoTrans 完整版 PyInstaller 配置文件
包含所有必要的依赖和资源文件
"""

import os
from pathlib import Path

block_cipher = None

# 获取项目根目录
project_root = Path.cwd()

# 定义所有需要包含的数据文件
datas = [
    # 核心配置文件（重要！）
    ('mimi_custom', 'mimi_custom'),
    
    # 授权系统
    ('videotrans/license', 'videotrans/license'),
    ('deployment', 'deployment'),
    
    # 完整的videotrans模块
    ('videotrans/language', 'videotrans/language'),
    ('videotrans/styles', 'videotrans/styles'),
    ('videotrans/configure', 'videotrans/configure'),
    ('videotrans/ui', 'videotrans/ui'),
    ('videotrans/winform', 'videotrans/winform'),
    ('videotrans/util', 'videotrans/util'),
    ('videotrans/task', 'videotrans/task'),
    ('videotrans/tts', 'videotrans/tts'),
    ('videotrans/translator', 'videotrans/translator'),
    ('videotrans/recognition', 'videotrans/recognition'),
    ('videotrans/separate', 'videotrans/separate'),
    ('videotrans/process', 'videotrans/process'),
    ('videotrans/mainwin', 'videotrans/mainwin'),
    ('videotrans/gui', 'videotrans/gui'),
    ('videotrans/component', 'videotrans/component'),
    ('videotrans/prompts', 'videotrans/prompts'),
    
    # 文档和资源
    ('icon.ico', '.'),
    ('*.png', '.'),
    ('使用说明.md', '.'),
    ('LICENSE', '.'),
    ('params.json.example', '.'),
    
    # AI模型目录（如果存在）
    ('models', 'models') if os.path.exists('models') else None,
    
    # 缓存目录结构
    ('cache', 'cache') if os.path.exists('cache') else None,
]

# 过滤掉None值
datas = [item for item in datas if item is not None]

# 定义二进制文件
binaries = []

# 检查并添加FFmpeg
if os.path.exists('ffmpeg/ffmpeg.exe'):
    binaries.append(('ffmpeg/ffmpeg.exe', 'ffmpeg/'))
if os.path.exists('ffmpeg/ffprobe.exe'):
    binaries.append(('ffmpeg/ffprobe.exe', 'ffmpeg/'))

# 检查并添加完整的ffmpeg目录
if os.path.exists('ffmpeg/ffmpeg-master-latest-win64-gpl/bin'):
    binaries.extend([
        ('ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe', 'ffmpeg/'),
        ('ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe', 'ffmpeg/'),
    ])

a = Analysis(
    ['sp.py'],
    pathex=[str(project_root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=[
        # 核心模块
        'videotrans',
        'videotrans.license',
        'videotrans.license.license_manager',
        'videotrans.license.license_dialog',
        'mimi_custom',
        
        # GUI框架
        'PySide6.QtCore',
        'PySide6.QtWidgets',
        'PySide6.QtGui',
        'PyQt5.QtCore',
        'PyQt5.QtWidgets', 
        'PyQt5.QtGui',
        
        # 网络和加密
        'requests',
        'urllib3',
        'cryptography',
        'cryptography.fernet',
        
        # 数据库
        'sqlite3',
        'sqlalchemy',
        
        # 媒体处理
        'ffmpeg',
        'moviepy',
        'pydub',
        
        # AI和机器学习
        'torch',
        'whisper',
        'transformers',
        'edge_tts',
        
        # 图像处理
        'PIL',
        'cv2',
        'numpy',
        
        # 系统和工具
        'json',
        'pathlib',
        'threading',
        'multiprocessing',
        'subprocess',
        'asyncio',
        'concurrent.futures',
        
        # 网络服务
        'flask',
        'flask_sqlalchemy',
        'pymysql',
        
        # 其他依赖
        'psutil',
        'packaging',
        'setuptools',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的模块以减小体积
        'tkinter',
        'matplotlib',
        'jupyter',
        'IPython',
        'pandas',
        'scipy',
        'sklearn',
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
    [],
    exclude_binaries=True,
    name='VideoTrans',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # 无控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='VideoTrans',
)
'''
        
        with open('VideoTrans_Complete.spec', 'w', encoding='utf-8') as f:
            f.write(spec_content)
        
        print("[OK] 完整版PyInstaller配置文件已创建")
    
    def install_pyinstaller(self):
        """安装PyInstaller及相关依赖"""
        print("[SEARCH] 检查PyInstaller...")
        
        try:
            import PyInstaller
            print("[OK] PyInstaller已安装")
            return True
        except ImportError:
            print("[WARN] 正在安装PyInstaller和相关依赖...")
            
            packages = [
                "PyInstaller>=5.0",
                "pyinstaller-hooks-contrib",
                "pefile",  # Windows PE文件处理
                "pywin32-ctypes",  # Windows API
            ]
            
            for package in packages:
                try:
                    subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)
                    print(f"[OK] 已安装: {package}")
                except subprocess.CalledProcessError as e:
                    print(f"[ERROR] 安装失败: {package} - {e}")
                    return False
            
            return True
    
    def build_executable(self):
        """构建可执行文件"""
        print("[START] 开始构建完整版可执行文件...")
        print("[TIME] 这可能需要10-30分钟，请耐心等待...")
        
        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--clean",
            "--noconfirm",
            "VideoTrans_Complete.spec"
        ]
        
        print(f"执行命令: {' '.join(cmd)}")
        
        try:
            # 使用实时输出
            process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            output_lines = []
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    line = output.strip()
                    output_lines.append(line)
                    # 显示重要的进度信息
                    if any(keyword in line.lower() for keyword in ['info:', 'building', 'analyzing', 'warning:']):
                        print(f"  {line}")
            
            rc = process.poll()
            
            if rc == 0:
                print("[OK] 可执行文件构建成功")
                
                # 检查生成的文件
                exe_path = self.dist_dir / "VideoTrans" / "VideoTrans.exe"
                if exe_path.exists():
                    size_mb = exe_path.stat().st_size / (1024 * 1024)
                    print(f"[PACKAGE] 可执行文件大小: {size_mb:.1f} MB")
                    print(f"📁 文件位置: {exe_path}")
                    return True
                else:
                    print("[ERROR] 可执行文件未找到")
                    return False
            else:
                print("[ERROR] 构建失败:")
                for line in output_lines[-20:]:  # 显示最后20行
                    print(f"  {line}")
                return False
                
        except Exception as e:
            print(f"[ERROR] 构建过程出错: {e}")
            return False
    
    def create_nsis_installer(self):
        """创建NSIS安装程序脚本"""
        print("[NOTE] 创建NSIS安装程序脚本...")
        
        nsis_script = '''
; VideoTrans 完整版 NSIS 安装脚本
; 生成专业的Windows安装程序

!define APP_NAME "VideoTrans Mimi定制版"
!define APP_VERSION "1.0"
!define APP_PUBLISHER "VideoTrans Team"
!define APP_URL "https://videotrans.com"
!define APP_DESCRIPTION "专业的视频翻译和配音工具"

; 安装程序属性
Name "${APP_NAME}"
OutFile "VideoTrans_Setup_v${APP_VERSION}.exe"
InstallDir "$PROGRAMFILES\\${APP_NAME}"
InstallDirRegKey HKLM "Software\\${APP_NAME}" "InstallDir"
RequestExecutionLevel admin

; 界面设置
!include "MUI2.nsh"
!define MUI_ABORTWARNING
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"

; 安装页面
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; 语言
!insertmacro MUI_LANGUAGE "SimpChinese"
!insertmacro MUI_LANGUAGE "English"

; 版本信息
VIProductVersion "1.0.0.0"
VIAddVersionKey "ProductName" "${APP_NAME}"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey "FileDescription" "${APP_DESCRIPTION}"
VIAddVersionKey "FileVersion" "1.0.0.0"

Section "核心程序" SecCore
    SectionIn RO  ; 必须安装
    
    SetOutPath "$INSTDIR"
    
    ; 复制所有文件
    File /r "dist\\VideoTrans\\*"
    
    ; 创建卸载程序
    WriteUninstaller "$INSTDIR\\Uninstall.exe"
    
    ; 注册表项
    WriteRegStr HKLM "Software\\${APP_NAME}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "Software\\${APP_NAME}" "Version" "${APP_VERSION}"
    
    ; 添加到程序列表
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "UninstallString" "$INSTDIR\\Uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "URLInfoAbout" "${APP_URL}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoModify" 1
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "NoRepair" 1
    
    ; 计算安装大小
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

Section "桌面快捷方式" SecDesktop
    CreateShortCut "$DESKTOP\\${APP_NAME}.lnk" "$INSTDIR\\VideoTrans.exe" "" "$INSTDIR\\VideoTrans.exe" 0
SectionEnd

Section "开始菜单快捷方式" SecStartMenu
    CreateDirectory "$SMPROGRAMS\\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\${APP_NAME}.lnk" "$INSTDIR\\VideoTrans.exe" "" "$INSTDIR\\VideoTrans.exe" 0
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\使用说明.lnk" "$INSTDIR\\使用说明.md" "" "" 0
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\卸载.lnk" "$INSTDIR\\Uninstall.exe" "" "$INSTDIR\\Uninstall.exe" 0
SectionEnd

Section "启动授权服务器" SecAuthServer
    ; 创建启动脚本
    FileOpen $0 "$INSTDIR\\start_auth_server.bat" w
    FileWrite $0 "@echo off$\\r$\\n"
    FileWrite $0 "cd /d $\\"$INSTDIR$\\"$\\r$\\n"
    FileWrite $0 "python deployment\\server\\app_local.py$\\r$\\n"
    FileClose $0
    
    ; 创建服务启动快捷方式
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\启动授权服务器.lnk" "$INSTDIR\\start_auth_server.bat" "" "" 0
SectionEnd

; 组件描述
!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} "VideoTrans核心程序文件（必须）"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} "在桌面创建快捷方式"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecStartMenu} "在开始菜单创建程序组"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecAuthServer} "授权服务器启动工具"
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; 安装完成后的处理
Function .onInstSuccess
    MessageBox MB_YESNO "安装完成！是否现在启动 ${APP_NAME}？" IDNO NoLaunch
    Exec "$INSTDIR\\VideoTrans.exe"
    NoLaunch:
FunctionEnd

; 卸载程序
Section "Uninstall"
    ; 删除文件和目录
    RMDir /r "$INSTDIR"
    
    ; 删除快捷方式
    Delete "$DESKTOP\\${APP_NAME}.lnk"
    RMDir /r "$SMPROGRAMS\\${APP_NAME}"
    
    ; 删除注册表项
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}"
    DeleteRegKey HKLM "Software\\${APP_NAME}"
    
SectionEnd

; 需要的插件
!include "FileFunc.nsh"
'''
        
        with open('installer.nsi', 'w', encoding='utf-8') as f:
            f.write(nsis_script)
        
        print("[OK] NSIS安装程序脚本已创建")
        
        # 检查NSIS是否已安装
        nsis_installed = self.check_nsis_installation()
        if not nsis_installed:
            print("\n[DOWNLOAD] 请下载并安装NSIS:")
            print("   官方网站: https://nsis.sourceforge.io/Download")
            print("   安装完成后右键点击 installer.nsi 选择 'Compile NSIS Script'")
        else:
            print("[OK] NSIS已安装，可以编译安装程序")
            return True
        
        return nsis_installed
    
    def check_nsis_installation(self):
        """检查NSIS是否已安装"""
        nsis_paths = [
            r"C:\Program Files (x86)\NSIS\makensis.exe",
            r"C:\Program Files\NSIS\makensis.exe",
            "makensis.exe"  # 如果在PATH中
        ]
        
        for nsis_path in nsis_paths:
            if os.path.exists(nsis_path) or shutil.which(nsis_path):
                return True
        
        return False
    
    def compile_nsis_installer(self):
        """编译NSIS安装程序"""
        if not self.check_nsis_installation():
            return False
        
        print("🔨 编译NSIS安装程序...")
        
        nsis_paths = [
            r"C:\Program Files (x86)\NSIS\makensis.exe",
            r"C:\Program Files\NSIS\makensis.exe",
            "makensis.exe"
        ]
        
        makensis_exe = None
        for nsis_path in nsis_paths:
            if os.path.exists(nsis_path):
                makensis_exe = nsis_path
                break
            elif shutil.which(nsis_path):
                makensis_exe = nsis_path
                break
        
        if not makensis_exe:
            print("[ERROR] 找不到NSIS编译器")
            return False
        
        try:
            result = subprocess.run([makensis_exe, "installer.nsi"], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("[OK] Windows安装程序编译成功")
                installer_path = Path("VideoTrans_Setup_v1.0.exe")
                if installer_path.exists():
                    size_mb = installer_path.stat().st_size / (1024 * 1024)
                    print(f"[PACKAGE] 安装程序大小: {size_mb:.1f} MB")
                    print(f"📁 安装程序位置: {installer_path.absolute()}")
                return True
            else:
                print("[ERROR] 编译失败:")
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"[ERROR] 编译过程出错: {e}")
            return False
    
    def run_complete_build(self):
        """执行完整的构建流程"""
        print("[START] VideoTrans 完整版 Windows 安装程序构建器")
        print("=" * 60)
        
        # 步骤1: 清理旧文件
        self.clean_previous_builds()
        
        # 步骤2: 检查依赖
        if not self.check_dependencies():
            print("[ERROR] 依赖检查失败，请解决缺失文件问题")
            return False
        
        # 步骤3: 创建配置文件
        self.create_complete_spec()
        
        # 步骤4: 安装PyInstaller
        if not self.install_pyinstaller():
            print("[ERROR] PyInstaller安装失败")
            return False
        
        # 步骤5: 构建可执行文件
        if not self.build_executable():
            print("[ERROR] 可执行文件构建失败")
            return False
        
        # 步骤6: 创建安装程序
        if not self.create_nsis_installer():
            print("[ERROR] 安装程序脚本创建失败")
            return False
        
        # 步骤7: 编译安装程序（如果NSIS可用）
        if self.check_nsis_installation():
            self.compile_nsis_installer()
        
        print("\n[SUCCESS] 完整版构建流程完成！")
        print("\n📋 生成的文件:")
        print("1. [OK] 可执行文件目录: dist/VideoTrans/")
        print("2. [OK] NSIS安装脚本: installer.nsi")
        if Path("VideoTrans_Setup_v1.0.exe").exists():
            print("3. [OK] Windows安装程序: VideoTrans_Setup_v1.0.exe")
        else:
            print("3. ⏳ Windows安装程序: 需要手动编译installer.nsi")
        
        print("\n[AIM] 接下来可以:")
        print("- 测试运行 dist/VideoTrans/VideoTrans.exe")
        print("- 安装测试 VideoTrans_Setup_v1.0.exe")
        print("- 分发安装程序给用户")
        
        return True

def main():
    builder = CompleteInstallerBuilder()
    success = builder.run_complete_build()
    
    if success:
        print("\n[OK] 构建成功完成！")
    else:
        print("\n[ERROR] 构建过程中出现错误")
        sys.exit(1)

if __name__ == "__main__":
    main() 