# 平台配置文件
# 自动生成于 macos 平台

import os
import sys

# 平台信息
PLATFORM = "macos"
PYTHON_VERSION = "3.11.9 (v3.11.9:de54cf5be3, Apr  2 2024, 07:12:50) [Clang 13.0.0 (clang-1300.0.29.30)]"
PYTHON_EXECUTABLE = "/Users/mac/Desktop/test/venv/bin/python"

# 环境变量设置
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['PYTHONWARNINGS'] = 'ignore'

# 平台特定设置
if PLATFORM == "macos":
    os.environ['REQUESTS_CA_BUNDLE'] = '/System/Library/Frameworks/Security.framework/Versions/A/Resources/certificates'
elif PLATFORM == "windows":
    os.environ['PYTHONIOENCODING'] = 'utf-8'

print(f"[OK] 平台配置已加载: {PLATFORM}")
