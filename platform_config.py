# 平台配置文件
# 自动检测平台，避免硬编码路径

import os
import sys
import platform

# 自动检测平台信息
def detect_platform():
    """自动检测当前平台"""
    system = platform.system().lower()
    if system == "darwin":
        return "macos"
    elif system == "windows":
        return "windows"
    elif system == "linux":
        return "linux"
    else:
        return "unknown"

# 动态获取Python可执行文件路径
def get_python_executable():
    """动态获取Python可执行文件路径"""
    return sys.executable

# 平台信息
PLATFORM = detect_platform()
PYTHON_VERSION = platform.python_version()
PYTHON_EXECUTABLE = get_python_executable()

# 环境变量设置
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['PYTHONWARNINGS'] = 'ignore'

# 平台特定设置
if PLATFORM == "macos":
    os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
elif PLATFORM == "windows":
    os.environ['PYTHONIOENCODING'] = 'utf-8'
elif PLATFORM == "linux":
    os.environ['PYTHONIOENCODING'] = 'utf-8'

print(f"[OK] 平台配置已加载: {PLATFORM}")
print(f"[OK] Python版本: {PYTHON_VERSION}")
print(f"[OK] Python路径: {PYTHON_EXECUTABLE}")
