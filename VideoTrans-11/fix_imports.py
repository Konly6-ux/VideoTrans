#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复导入问题 - 将mimi_custom导入重定向到videotrans
"""

import os
import sys
from pathlib import Path

def create_mimi_custom_alias():
    """创建mimi_custom模块别名，重定向到videotrans"""
    
    # 获取当前目录
    current_dir = Path.cwd()
    videotrans_dir = current_dir / "videotrans"
    
    # 创建mimi_custom目录
    mimi_custom_dir = current_dir / "mimi_custom"
    mimi_custom_dir.mkdir(exist_ok=True)
    
    # 创建__init__.py文件
    init_content = '''# -*- coding: utf-8 -*-
"""
mimi_custom模块 - 重定向到videotrans
"""

import sys
from pathlib import Path

# 添加videotrans到路径
current_dir = Path(__file__).parent.parent
videotrans_dir = current_dir / "videotrans"
if str(videotrans_dir) not in sys.path:
    sys.path.insert(0, str(videotrans_dir))

# 导入videotrans的所有模块
from videotrans import *
from videotrans.configure import config
from videotrans import recognition, translator, tts

# 设置ROOT_DIR
config.ROOT_DIR = str(current_dir)

# 导出所有必要的模块
__all__ = [
    'recognition', 'translator', 'tts', 'config',
    'configure', 'component', 'gui', 'language', 'mainwin',
    'process', 'prompts', 'separate', 'styles', 'task',
    'ui', 'util', 'winform'
]
'''
    
    with open(mimi_custom_dir / "__init__.py", "w", encoding="utf-8") as f:
        f.write(init_content)
    
    # 创建configure模块
    configure_dir = mimi_custom_dir / "configure"
    configure_dir.mkdir(exist_ok=True)
    
    configure_init = '''# -*- coding: utf-8 -*-
"""
mimi_custom.configure模块
"""

import sys
from pathlib import Path

# 添加videotrans到路径
current_dir = Path(__file__).parent.parent.parent
videotrans_dir = current_dir / "videotrans"
if str(videotrans_dir) not in sys.path:
    sys.path.insert(0, str(videotrans_dir))

# 导入videotrans的configure模块
from videotrans.configure import *
from videotrans.configure import config

# 设置ROOT_DIR
config.ROOT_DIR = str(current_dir)
'''
    
    with open(configure_dir / "__init__.py", "w", encoding="utf-8") as f:
        f.write(configure_init)
    
    # 创建其他必要的模块目录
    modules = [
        "component", "gui", "language", "mainwin", "process", 
        "prompts", "recognition", "separate", "styles", "task",
        "translator", "tts", "ui", "util", "winform"
    ]
    
    for module in modules:
        module_dir = mimi_custom_dir / module
        module_dir.mkdir(exist_ok=True)
        
        module_init = f'''# -*- coding: utf-8 -*-
"""
mimi_custom.{module}模块
"""

import sys
from pathlib import Path

# 添加videotrans到路径
current_dir = Path(__file__).parent.parent.parent
videotrans_dir = current_dir / "videotrans"
if str(videotrans_dir) not in sys.path:
    sys.path.insert(0, str(videotrans_dir))

# 导入videotrans的{module}模块
from videotrans.{module} import *
'''
        
        with open(module_dir / "__init__.py", "w", encoding="utf-8") as f:
            f.write(module_init)
    
    print("[OK] 已创建mimi_custom模块别名")
    return True

def fix_sp_py_imports():
    """修复sp.py中的导入问题"""
    
    sp_file = Path("sp.py")
    if not sp_file.exists():
        print("[ERROR] 未找到sp.py文件")
        return False
    
    # 读取文件内容
    with open(sp_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 替换导入语句
    old_imports = [
        "from mimi_custom import recognition, translator, tts",
        "from mimi_custom.configure import config",
        "from mimi_custom.tts._sovits import SoVITSTTS",
        "from mimi_custom.tts._rvc import RVCTTS", 
        "from mimi_custom.tts._gptsovits import GPTSoVITSTTS",
        "from mimi_custom.task.trans_create import TransCreate",
        "from mimi_custom.task.job import start_thread",
        "from mimi_custom.util import tools",
        "from mimi_custom.util.rewrite_dialog import RewriteConfigDialog",
        "from mimi_custom.util.text_to_audio_dialog import TextToAudioDialog",
        "from mimi_custom.util.api_config_dialog import GPTSoVITSConfigDialog",
        "from mimi_custom.util.gptsovits_server import gptsovits_server_manager"
    ]
    
    new_imports = [
        "from videotrans import recognition, translator, tts",
        "from videotrans.configure import config",
        "from videotrans.tts._sovits import SoVITSTTS",
        "from videotrans.tts._rvc import RVCTTS",
        "from videotrans.tts._gptsovits import GPTSoVITSTTS", 
        "from videotrans.task.trans_create import TransCreate",
        "from videotrans.task.job import start_thread",
        "from videotrans.util import tools",
        "from videotrans.util.rewrite_dialog import RewriteConfigDialog",
        "from videotrans.util.text_to_audio_dialog import TextToAudioDialog",
        "from videotrans.util.api_config_dialog import GPTSoVITSConfigDialog",
        "from videotrans.util.gptsovits_server import gptsovits_server_manager"
    ]
    
    # 执行替换
    for old, new in zip(old_imports, new_imports):
        content = content.replace(old, new)
    
    # 替换路径引用
    content = content.replace("./mimi_custom/", "./videotrans/")
    content = content.replace("mimi_custom/", "videotrans/")
    
    # 写回文件
    with open(sp_file, "w", encoding="utf-8") as f:
        f.write(content)
    
    print("[OK] 已修复sp.py中的导入问题")
    return True

def fix_videotrans_imports():
    """修复videotrans目录中的导入问题"""
    
    videotrans_dir = Path("videotrans")
    if not videotrans_dir.exists():
        print("[ERROR] 未找到videotrans目录")
        return False
    
    # 查找所有Python文件
    py_files = list(videotrans_dir.rglob("*.py"))
    
    for py_file in py_files:
        try:
            with open(py_file, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 替换mimi_custom导入
            if "mimi_custom" in content:
                content = content.replace("from mimi_custom", "from videotrans")
                content = content.replace("import mimi_custom", "import videotrans")
                
                with open(py_file, "w", encoding="utf-8") as f:
                    f.write(content)
                
                print(f"[OK] 已修复 {py_file}")
        except Exception as e:
            print(f"[WARN] 修复 {py_file} 时出错: {e}")
    
    return True

def main():
    """主函数"""
    print("[CONFIG] 开始修复导入问题...")
    
    # 方法1：创建mimi_custom别名
    print("\n[PACKAGE] 方法1：创建mimi_custom模块别名...")
    if create_mimi_custom_alias():
        print("[OK] mimi_custom别名创建成功")
    
    # 方法2：修复sp.py中的导入
    print("\n[CONFIG] 方法2：修复sp.py中的导入...")
    if fix_sp_py_imports():
        print("[OK] sp.py导入修复成功")
    
    # 方法3：修复videotrans中的导入
    print("\n[CONFIG] 方法3：修复videotrans中的导入...")
    if fix_videotrans_imports():
        print("[OK] videotrans导入修复成功")
    
    print("\n[SUCCESS] 导入问题修复完成！")
    print("[TIP] 现在可以尝试运行程序了")

if __name__ == "__main__":
    main() 