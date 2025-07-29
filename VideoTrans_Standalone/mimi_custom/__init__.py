# -*- coding: utf-8 -*-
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
