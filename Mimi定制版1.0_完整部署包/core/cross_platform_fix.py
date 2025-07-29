#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
跨平台兼容性修复模块
确保在Mac和Windows系统上都能正常工作
"""

import os
import sys
import platform
import subprocess
from pathlib import Path

def detect_platform():
    """检测当前平台"""
    system = platform.system().lower()
    if system == "darwin":
        return "macos"
    elif system == "windows":
        return "windows"
    elif system == "linux":
        return "linux"
    else:
        return "unknown"

def setup_environment():
    """设置环境变量"""
    platform_type = detect_platform()
    print(f"[SEARCH] 检测到平台: {platform_type}")
    
    # 设置通用环境变量
    os.environ['PYTHONHTTPSVERIFY'] = '0'
    os.environ['PYTHONWARNINGS'] = 'ignore'
    
    if platform_type == "macos":
        setup_macos_environment()
    elif platform_type == "windows":
        setup_windows_environment()
    elif platform_type == "linux":
        setup_linux_environment()
    
    print("[OK] 环境变量设置完成")

def setup_macos_environment():
    """设置macOS环境"""
    print("[MACOS] 设置macOS环境...")
    
    # macOS特定的环境变量
    os.environ['DYLD_LIBRARY_PATH'] = os.environ.get('DYLD_LIBRARY_PATH', '')
    os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
    
    # 设置Python路径
    python_path = sys.executable
    if python_path:
        os.environ['PYTHON_EXECUTABLE'] = python_path
    
    print("[OK] macOS环境设置完成")

def setup_windows_environment():
    """设置Windows环境"""
    print("🪟 设置Windows环境...")
    
    # Windows特定的环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # 设置Python路径
    python_path = sys.executable
    if python_path:
        os.environ['PYTHON_EXECUTABLE'] = python_path
    
    print("[OK] Windows环境设置完成")

def setup_linux_environment():
    """设置Linux环境"""
    print("[LINUX] 设置Linux环境...")
    
    # Linux特定的环境变量
    os.environ['LD_LIBRARY_PATH'] = os.environ.get('LD_LIBRARY_PATH', '')
    
    print("[OK] Linux环境设置完成")

def check_ffmpeg():
    """检查ffmpeg是否可用"""
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("[OK] ffmpeg可用")
            return True
        else:
            print("[ERROR] ffmpeg不可用")
            return False
    except Exception as e:
        print(f"[ERROR] ffmpeg检查失败: {e}")
        return False

def check_python_packages():
    """检查必要的Python包"""
    required_packages = [
        'whisper',
        'torch',
        'numpy',
        'requests',
        'urllib3'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"[OK] {package} 已安装")
        except ImportError:
            print(f"[ERROR] {package} 未安装")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"[WARN] 缺少包: {', '.join(missing_packages)}")
        return False
    else:
        print("[OK] 所有必要的Python包都已安装")
        return True

def create_platform_config():
    """创建平台配置文件"""
    platform_type = detect_platform()
    
    config_content = f"""# 平台配置文件
# 自动生成于 {platform_type} 平台

import os
import sys

# 平台信息
PLATFORM = "{platform_type}"
PYTHON_VERSION = "{sys.version}"
PYTHON_EXECUTABLE = "{sys.executable}"

# 环境变量设置
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['PYTHONWARNINGS'] = 'ignore'

# 平台特定设置
if PLATFORM == "macos":
    os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
elif PLATFORM == "windows":
    os.environ['PYTHONIOENCODING'] = 'utf-8'

print(f"[OK] 平台配置已加载: {{PLATFORM}}")
"""
    
    config_file = Path("platform_config.py")
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"[OK] 平台配置文件已创建: {config_file}")
        return True
    except Exception as e:
        print(f"[ERROR] 创建平台配置文件失败: {e}")
        return False

def fix_path_issues():
    """修复路径问题"""
    platform_type = detect_platform()
    
    if platform_type == "windows":
        # Windows路径修复
        current_dir = os.getcwd()
        if current_dir not in os.environ['PATH']:
            os.environ['PATH'] = current_dir + os.pathsep + os.environ['PATH']
            print("[OK] Windows PATH已修复")
    
    elif platform_type == "macos":
        # macOS路径修复
        current_dir = os.getcwd()
        if current_dir not in os.environ['PATH']:
            os.environ['PATH'] = current_dir + os.pathsep + os.environ['PATH']
            print("[OK] macOS PATH已修复")

def setup_ssl_for_platform():
    """根据平台设置SSL"""
    platform_type = detect_platform()
    
    try:
        import urllib3
        import warnings
        
        # 禁用SSL警告
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        warnings.filterwarnings('ignore', message='Unverified HTTPS request')
        
        # 平台特定的SSL设置
        if platform_type == "macos":
            # macOS可能需要特殊的证书处理
            os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
        
        print(f"[OK] {platform_type} SSL设置完成")
        return True
    except Exception as e:
        print(f"[ERROR] SSL设置失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] 跨平台兼容性修复工具")
    print("=" * 50)
    
    # 检测平台
    platform_type = detect_platform()
    print(f"[AIM] 目标平台: {platform_type}")
    
    # 设置环境
    setup_environment()
    
    # 修复路径问题
    fix_path_issues()
    
    # 设置SSL
    setup_ssl_for_platform()
    
    # 检查ffmpeg
    check_ffmpeg()
    
    # 检查Python包
    check_python_packages()
    
    # 创建平台配置
    create_platform_config()
    
    print("=" * 50)
    print("[OK] 跨平台兼容性修复完成！")
    print(f"[TIP] 现在可以在 {platform_type} 平台上正常使用")

if __name__ == "__main__":
    main() 