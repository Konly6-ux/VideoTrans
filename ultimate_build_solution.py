#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
终极构建解决方案
自动完成依赖安装、依赖扫描、完整打包和安装包制作
确保用户安装后可以直接使用，无任何模块缺失
"""

import os
import sys
import shutil
import subprocess
import json
import time
from pathlib import Path
from typing import List, Dict, Optional
import importlib.util

class UltimateBuildSolution:
    """终极构建解决方案"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.dist_dir = self.project_root / "dist"
        self.build_dir = self.project_root / "build"
        self.temp_dir = self.project_root / "temp_build"
        
        # 构建配置
        self.app_name = "Mimi定制版"
        self.main_script = "sp.py"
        self.icon_file = "icon.ico"
        self.version = "1.0.0"
        
        print("[START] 初始化终极构建解决方案...")
        print(f"📁 项目根目录: {self.project_root}")
    
    def step1_check_environment(self) -> bool:
        """步骤1: 检查构建环境"""
        print("\n[SEARCH] 步骤1: 检查构建环境...")
        
        # 检查Python版本
        python_version = sys.version_info
        print(f"🐍 Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        if python_version < (3, 8):
            print("[ERROR] Python版本过低，需要3.8或更高版本")
            return False
        
        # 检查必要文件
        required_files = [self.main_script, "requirements_deployment.txt"]
        missing_files = []
        
        for file in required_files:
            if not (self.project_root / file).exists():
                missing_files.append(file)
        
        if missing_files:
            print(f"[ERROR] 缺少必要文件: {missing_files}")
            return False
        
        # 检查必要目录
        required_dirs = ["videotrans"]
        for dir_name in required_dirs:
            if not (self.project_root / dir_name).exists():
                print(f"[ERROR] 缺少必要目录: {dir_name}")
                return False
        
        print("[OK] 环境检查完成")
        return True
    
    def step2_install_dependencies(self) -> bool:
        """步骤2: 安装依赖"""
        print("\n[PACKAGE] 步骤2: 安装依赖...")
        
        try:
            # 升级pip
            print("[UP] 升级pip...")
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                         check=True, capture_output=True)
            
            # 安装依赖
            print("[DOWNLOAD] 安装项目依赖...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements_deployment.txt"
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"[ERROR] 依赖安装失败: {result.stderr}")
                # 尝试逐个安装
                print("[REFRESH] 尝试逐个安装依赖...")
                return self._install_dependencies_individually()
            
            print("[OK] 依赖安装完成")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] 安装依赖时出错: {e}")
            return False
    
    def _install_dependencies_individually(self) -> bool:
        """逐个安装依赖包"""
        try:
            with open("requirements_deployment.txt", "r", encoding="utf-8") as f:
                requirements = f.readlines()
            
            failed_packages = []
            
            for requirement in requirements:
                requirement = requirement.strip()
                if not requirement or requirement.startswith("#"):
                    continue
                
                try:
                    print(f"  [PACKAGE] 安装: {requirement}")
                    subprocess.run([
                        sys.executable, "-m", "pip", "install", requirement
                    ], check=True, capture_output=True)
                    
                except subprocess.CalledProcessError:
                    print(f"  [WARN] 安装失败: {requirement}")
                    failed_packages.append(requirement)
            
            if failed_packages:
                print(f"[WARN] 以下包安装失败: {failed_packages}")
                print("[WARN] 继续构建，但可能影响某些功能")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 逐个安装依赖失败: {e}")
            return False
    
    def step3_scan_dependencies(self) -> bool:
        """步骤3: 扫描项目依赖"""
        print("\n[SEARCH] 步骤3: 扫描项目依赖...")
        
        try:
            # 运行依赖扫描器
            print("🕵️ 运行自动依赖扫描...")
            result = subprocess.run([sys.executable, "auto_dependency_scanner.py"], 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"[WARN] 依赖扫描出现警告: {result.stderr}")
            
            # 检查生成的文件
            if (self.project_root / "hiddenimports.py").exists():
                print("[OK] 隐藏导入列表生成完成")
            else:
                print("[WARN] 隐藏导入列表未生成，使用默认配置")
                self._create_default_hiddenimports()
            
            return True
            
        except Exception as e:
            print(f"[WARN] 依赖扫描失败: {e}")
            print("[REFRESH] 使用默认隐藏导入配置")
            self._create_default_hiddenimports()
            return True
    
    def _create_default_hiddenimports(self):
        """创建默认的隐藏导入列表"""
        default_hiddenimports = [
            # 核心依赖
            'PySide6', 'PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets',
            'PySide6.QtMultimedia', 'PySide6.QtNetwork',
            
            # 音视频处理
            'pydub', 'soundfile', 'librosa', 'opencv-python', 'cv2',
            'pillow', 'PIL', 'moviepy', 'imageio', 'pyaudio',
            
            # 科学计算
            'numpy', 'scipy', 'scikit-learn', 'pandas',
            
            # AI和机器学习
                        # CUDA和GPU加速
            'torch.cuda', 'torch.cuda.amp', 'torch.backends.cudnn',
            'torch._C', 'torch._C._cuda', 'torch.cuda.nccl',
            'nvidia', 'nvidia.cuda_runtime', 'nvidia.cudnn',
            'cupy', 'pycuda', 'numba.cuda',
            
            # TensorRT和加速库
            'tensorrt', 'onnxruntime', 'onnxruntime.capi',
            
            'torch', 'torch.nn', 'torch.optim', 'torch.utils',
            'torchaudio', 'transformers', 'faster_whisper',
            'whisper', 'openai', 'anthropic',
            
            # 网络和API
            'requests', 'aiohttp', 'httpx', 'urllib3',
            'certifi', 'charset_normalizer', 'idna',
            
            # 云服务
            'google.cloud', 'google.generativeai', 'azure.cognitiveservices',
            'baidu_aip', 'tencentcloud_sdk_python', 'edge_tts',
            'elevenlabs', 'gtts',
            
            # 系统和工具
            'psutil', 'tqdm', 'plyer', 'srt', 'chardet',
            'zhconv', 'jieba', 'pypinyin', 'py7zr',
            
            # 数据库和配置
            'sqlalchemy', 'sqlite3', 'json', 'yaml', 'toml',
            'configparser', 'pickle',
            
            # 加密和安全
            'cryptography', 'keyring',
            
            # Web服务
            'flask', 'waitress', 'gradio_client',
            
            # 包管理
            'pkg_resources', 'setuptools', 'wheel', 'packaging',
            
            # Windows相关
            'win32api', 'win32con', 'win32file', 'win32process',
            'pywintypes', 'msvcrt', 'winsound',
        ]
        
        with open("hiddenimports.py", "w", encoding="utf-8") as f:
            f.write("# 默认隐藏导入列表\n\n")
            f.write("HIDDENIMPORTS = [\n")
            for module in default_hiddenimports:
                f.write(f"    '{module}',\n")
            f.write("]\n")
    
    def step4_create_spec_file(self) -> bool:
        """步骤4: 创建PyInstaller规格文件"""
        print("\n[NOTE] 步骤4: 创建PyInstaller规格文件...")
        
        try:
            # 读取隐藏导入
            hiddenimports = []
            try:
                if (self.project_root / "hiddenimports.py").exists():
                    spec = importlib.util.spec_from_file_location("hiddenimports", "hiddenimports.py")
                    hiddenimports_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(hiddenimports_module)
                    hiddenimports = hiddenimports_module.HIDDENIMPORTS
            except Exception as e:
                print(f"[WARN] 读取隐藏导入失败: {e}")
                hiddenimports = []
            
            # 创建spec文件内容
            spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

block_cipher = None

# 数据文件配置
datas = [
    ('videotrans', 'videotrans'),
    ('mimi_custom', 'mimi_custom'),
    ('ffmpeg', 'ffmpeg'),
    ('models', 'models'),
    ('cache', 'cache'),
    ('output', 'output'),
    ('logs', 'logs'),
    ('docs', 'docs'),
    ('*.ico', '.'),
    ('*.png', '.'),
    ('*.jpg', '.'),
    ('*.json', '.'),
    ('*.txt', '.'),
    ('*.md', '.'),
    ('LICENSE', '.'),
]

# 隐藏导入配置
hiddenimports = {hiddenimports}

# 二进制文件
binaries = []

# FFmpeg二进制文件
ffmpeg_dir = Path('ffmpeg')
if ffmpeg_dir.exists():
    for ffmpeg_subdir in ffmpeg_dir.rglob('*'):
        if ffmpeg_subdir.is_dir() and 'bin' in ffmpeg_subdir.name:
            for exe_file in ffmpeg_subdir.glob('*.exe'):
                binaries.append((str(exe_file), 'ffmpeg/'))
# CUDA DLL文件
import os
cuda_paths = [
    os.path.join(os.environ.get('CUDA_PATH', ''), 'bin'),
    os.path.join(os.environ.get('CUDA_PATH_V11_8', ''), 'bin'),
    os.path.join(os.environ.get('CUDA_PATH_V12_0', ''), 'bin'),
    'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v11.8\bin',
    'C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.0\bin',
]

for cuda_path in cuda_paths:
    if os.path.exists(cuda_path):
        for dll_file in Path(cuda_path).glob('*.dll'):
            if any(name in dll_file.name.lower() for name in ['cudart', 'cublas', 'cufft', 'curand', 'cusolver', 'cusparse', 'cudnn', 'nccl', 'nvrtc']):
                binaries.append((str(dll_file), '.'))
                print(f"  [CUDA] 收集DLL: {dll_file.name}")


a = Analysis(
    ['{self.main_script}'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=['runtime_hook_cuda.py'],
    excludes=[
        'matplotlib', 'tkinter', 'jupyter', 'IPython', 'notebook',
        'spyder', 'anaconda', 'conda', 'pytest', 'unittest',
        'doctest', 'pdb', 'profile', 'cProfile', 'pstats',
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
    name='{self.app_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示控制台窗口
    uac_admin=False,  # 不请求管理员权限
    uac_uiaccess=False,  # 不请求UI访问权限
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{self.icon_file}' if Path('{self.icon_file}').exists() else None,
    version_file=None,
)
'''
            
            with open("ultimate_build.spec", "w", encoding="utf-8") as f:
                f.write(spec_content)
            
            print("[OK] PyInstaller规格文件创建完成")
            return True
            
        except Exception as e:
            print(f"[ERROR] 创建规格文件失败: {e}")
            return False
    
    def step5_build_executable(self) -> bool:
        """步骤5: 构建可执行文件"""
        print("\n🔨 步骤5: 构建可执行文件...")
        
        try:
            # 清理旧的构建文件
            print("🧹 清理旧的构建文件...")
            for dir_path in [self.dist_dir, self.build_dir]:
                if dir_path.exists():
                    shutil.rmtree(dir_path)
            
            # 运行PyInstaller
            print("[FAST] 开始PyInstaller构建...")
            start_time = time.time()
            
            result = subprocess.run([
                sys.executable, "-m", "PyInstaller",
                "--noconfirm",
                "--clean",
                "ultimate_build.spec"
            ], capture_output=True, text=True)
            
            build_time = time.time() - start_time
            
            if result.returncode == 0:
                print(f"[OK] 构建成功完成！耗时: {build_time:.1f}秒")
                
                # 检查生成的文件
                exe_files = list(self.dist_dir.glob("*.exe"))
                if exe_files:
                    exe_file = exe_files[0]
                    file_size = exe_file.stat().st_size / (1024 * 1024)
                    print(f"[PACKAGE] 生成的可执行文件: {exe_file.name}")
                    print(f"📏 文件大小: {file_size:.2f} MB")
                    return True
                else:
                    print("[ERROR] 未找到生成的可执行文件")
                    return False
            else:
                print("[ERROR] 构建失败！")
                print("错误详情:")
                print(result.stderr)
                return False
                
        except Exception as e:
            print(f"[ERROR] 构建过程出错: {e}")
            return False
    
    def step6_create_installer_package(self) -> bool:
        """步骤6: 创建安装包"""
        print("\n[PACKAGE] 步骤6: 创建安装包...")
        
        try:
            # 创建安装包目录
            package_dir = self.project_root / f"{self.app_name}_安装包"
            if package_dir.exists():
                shutil.rmtree(package_dir)
            package_dir.mkdir()
            
            # 复制可执行文件
            exe_files = list(self.dist_dir.glob("*.exe"))
            if not exe_files:
                print("[ERROR] 未找到可执行文件")
                return False
            
            exe_file = exe_files[0]
            shutil.copy2(exe_file, package_dir / f"{self.app_name}.exe")
            
            # 复制必要的资源文件
            resource_items = [
                ("models", "models"),
                ("ffmpeg", "ffmpeg"),
                ("docs", "docs"),
                ("LICENSE", "LICENSE.txt"),
                ("README.md", "README.md"),
            ]
            
            for src, dst in resource_items:
                src_path = self.project_root / src
                dst_path = package_dir / dst
                
                if src_path.exists():
                    if src_path.is_dir():
                        shutil.copytree(src_path, dst_path, ignore=shutil.ignore_patterns(
                            '__pycache__', '*.pyc', '*.pyo', '.git', '.gitignore'
                        ))
                    else:
                        shutil.copy2(src_path, dst_path)
                    print(f"  📁 复制: {src} -> {dst}")
            
            # 创建启动脚本
            self._create_launcher_scripts(package_dir)
            
            # 创建安装说明
            self._create_installation_guide(package_dir)
            
            # 创建配置文件
            self._create_config_files(package_dir)
            
            print(f"[OK] 安装包创建完成: {package_dir}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 创建安装包失败: {e}")
            return False
    
    def _create_launcher_scripts(self, package_dir: Path):
        """创建启动脚本"""
        # Windows启动脚本
        launcher_bat = f'''@echo off
title {self.app_name}
echo 正在启动{self.app_name}...
cd /d "%~dp0"
if exist "{self.app_name}.exe" (
    "{self.app_name}.exe"
) else (
    echo 错误：未找到{self.app_name}.exe文件
    pause
)
'''
        
        with open(package_dir / f"启动{self.app_name}.bat", "w", encoding="gbk") as f:
            f.write(launcher_bat)
        
        # 管理员启动脚本
        admin_launcher = f'''@echo off
title {self.app_name} (管理员模式)
echo 正在以管理员权限启动{self.app_name}...
cd /d "%~dp0"
powershell -Command "Start-Process '.\\{self.app_name}.exe' -Verb RunAs"
'''
        
        with open(package_dir / f"管理员启动{self.app_name}.bat", "w", encoding="gbk") as f:
            f.write(admin_launcher)
    
    def _create_installation_guide(self, package_dir: Path):
        """创建安装说明"""
        guide_content = f"""# {self.app_name} 安装和使用说明

## 系统要求
- Windows 10/11 (64位)
- 至少4GB内存
- 至少2GB可用磁盘空间

## 安装步骤
1. 解压此安装包到任意目录
2. 双击"启动{self.app_name}.bat"运行程序
3. 首次运行会自动创建必要的配置文件

## 文件说明
- `{self.app_name}.exe` - 主程序文件
- `启动{self.app_name}.bat` - 普通启动脚本
- `管理员启动{self.app_name}.bat` - 管理员权限启动脚本
- `models/` - AI模型文件目录
- `ffmpeg/` - 视频处理工具目录
- `docs/` - 文档目录

## 使用说明
1. 启动程序后，首次使用需要下载AI模型
2. 根据界面提示配置相关设置
3. 导入视频文件开始处理

## 常见问题
1. 如果程序无法启动，请尝试管理员权限启动
2. 如果提示缺少模型，请检查models目录
3. 如果处理失败，请查看logs目录中的日志文件

## 技术支持
- 版本: {self.version}
- 构建时间: {time.strftime('%Y-%m-%d %H:%M:%S')}

## 注意事项
- 请勿删除程序目录中的任何文件
- 建议在处理大文件时关闭其他占用内存的程序
- 定期清理cache目录中的临时文件
"""
        
        with open(package_dir / "安装和使用说明.txt", "w", encoding="utf-8") as f:
            f.write(guide_content)
    
    def _create_config_files(self, package_dir: Path):
        """创建配置文件"""
        # 创建默认配置
        config_dir = package_dir / "config"
        config_dir.mkdir(exist_ok=True)
        
        default_config = {
            "version": self.version,
            "app_name": self.app_name,
            "auto_update": True,
            "log_level": "INFO",
            "max_cache_size": "2GB",
            "temp_dir": "./cache",
            "models_dir": "./models",
            "output_dir": "./output"
        }
        
        with open(config_dir / "default.json", "w", encoding="utf-8") as f:
            json.dump(default_config, f, ensure_ascii=False, indent=2)
    
    def step7_final_verification(self) -> bool:
        """步骤7: 最终验证"""
        print("\n[OK] 步骤7: 最终验证...")
        
        try:
            package_dir = self.project_root / f"{self.app_name}_安装包"
            
            # 检查关键文件
            required_files = [
                f"{self.app_name}.exe",
                f"启动{self.app_name}.bat",
                "安装和使用说明.txt"
            ]
            
            missing_files = []
            for file in required_files:
                if not (package_dir / file).exists():
                    missing_files.append(file)
            
            if missing_files:
                print(f"[ERROR] 安装包缺少关键文件: {missing_files}")
                return False
            
            # 计算安装包大小
            total_size = 0
            for file_path in package_dir.rglob("*"):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
            
            total_size_mb = total_size / (1024 * 1024)
            print(f"[PACKAGE] 安装包总大小: {total_size_mb:.2f} MB")
            
            print("[OK] 最终验证完成")
            return True
            
        except Exception as e:
            print(f"[ERROR] 最终验证失败: {e}")
            return False
    
    def run_complete_build(self) -> bool:
        """运行完整的构建流程"""
        print(f"[START] 开始{self.app_name}完整构建流程...")
        print("=" * 60)
        
        steps = [
            ("检查环境", self.step1_check_environment),
            ("安装依赖", self.step2_install_dependencies),
            ("扫描依赖", self.step3_scan_dependencies),
            ("创建规格文件", self.step4_create_spec_file),
            ("构建可执行文件", self.step5_build_executable),
            ("创建安装包", self.step6_create_installer_package),
            ("最终验证", self.step7_final_verification),
        ]
        
        for i, (step_name, step_func) in enumerate(steps, 1):
            print(f"\n[REFRESH] 执行步骤 {i}/7: {step_name}")
            if not step_func():
                print(f"[ERROR] 步骤失败: {step_name}")
                return False
            print(f"[OK] 步骤完成: {step_name}")
        
        print("\n" + "=" * 60)
        print(f"[SUCCESS] {self.app_name}构建完成！")
        print(f"📁 安装包位置: {self.project_root / f'{self.app_name}_安装包'}")
        print("📋 接下来的步骤:")
        print("1. 测试安装包中的程序是否正常运行")
        print("2. 检查所有功能是否正常工作")
        print("3. 如有问题，查看日志文件分析原因")
        
        return True

def main():
    """主函数"""
    builder = UltimateBuildSolution()
    success = builder.run_complete_build()
    
    if success:
        print("\n🎊 构建成功完成！")
        sys.exit(0)
    else:
        print("\n💥 构建失败！")
        sys.exit(1)

if __name__ == "__main__":
    main() 