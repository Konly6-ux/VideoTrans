#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整依赖检查脚本 - 验证VideoTrans所有必需模块的安装状态
"""

import sys
import importlib
from pathlib import Path

# 核心依赖列表 - 使用实际的导入名称
CORE_DEPENDENCIES = [
    ('requests', 'requests'),
    ('numpy', 'numpy'), 
    ('PySide6', 'PySide6'),
    ('pydub', 'pydub'),
    ('soundfile', 'soundfile'),
    ('opencv-python', 'cv2'),  # opencv-python导入为cv2
    ('urllib3', 'urllib3'),
    ('faster-whisper', 'faster_whisper'),  # 带下划线
    ('zhconv', 'zhconv'),
    ('torch', 'torch'),
    ('numba', 'numba'),
    ('openai-whisper', 'whisper'),  # openai-whisper导入为whisper
    ('edge-tts', 'edge_tts'),  # 带下划线
    ('gtts', 'gtts'),
]

# 可选依赖列表
OPTIONAL_DEPENDENCIES = [
    ('funasr', 'funasr'),
    ('edge_tts', 'edge_tts'),
    ('gtts', 'gtts'),
]

def check_module(display_name: str, import_name: str) -> bool:
    """检查单个模块是否可以导入"""
    try:
        importlib.import_module(import_name)
        return True
    except ImportError:
        return False

def check_dependencies():
    """检查所有依赖的安装状态"""
    print("[SEARCH] 完整依赖检查报告")
    print("=" * 50)
    
    # 检查核心依赖
    print("\n[PACKAGE] 核心依赖检查:")
    core_missing = []
    for display_name, import_name in CORE_DEPENDENCIES:
        if check_module(display_name, import_name):
            print(f"  [OK] {display_name}")
        else:
            print(f"  [ERROR] {display_name}")
            core_missing.append(display_name)
    
    # 检查可选依赖
    print("\n[CONFIG] 可选依赖检查:")
    optional_missing = []
    for display_name, import_name in OPTIONAL_DEPENDENCIES:
        if check_module(display_name, import_name):
            print(f"  [OK] {display_name}")
        else:
            print(f"  [WARN] {display_name} (可选)")
            optional_missing.append(display_name)
    
    # 检查模型文件
    print("\n📁 模型文件检查:")
    models_dir = Path("models")
    if models_dir.exists():
        model_files = list(models_dir.glob("*.pt"))
        if model_files:
            for model_file in model_files:
                size_mb = model_file.stat().st_size / (1024 * 1024)
                print(f"  [OK] {model_file.name} ({size_mb:.1f} MB)")
        else:
            print("  [WARN] models目录存在但无.pt文件")
    else:
        print("  [ERROR] models目录不存在")
    
    # 总结
    print("\n[STATS] 检查总结:")
    if not core_missing:
        print("  [OK] 所有核心依赖已安装")
    else:
        print(f"  [ERROR] 缺少核心依赖: {', '.join(core_missing)}")
        print("  [TIP] 请运行: pip install " + " ".join(core_missing))
    
    if optional_missing:
        print(f"  [WARN] 缺少可选依赖: {', '.join(optional_missing)}")
    
    return len(core_missing) == 0

def main():
    """主函数"""
    success = check_dependencies()
    
    if success:
        print("\n[SUCCESS] 依赖检查通过！程序应该可以正常运行")
    else:
        print("\n[WARN] 依赖检查失败，请安装缺失的模块")
    
    return success

if __name__ == '__main__':
    main() 