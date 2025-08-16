# -*- coding: utf-8 -*-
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
