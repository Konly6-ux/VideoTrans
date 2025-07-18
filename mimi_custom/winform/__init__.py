# -*- coding: utf-8 -*-
"""
mimi_custom.winform模块
"""

import sys
from pathlib import Path

# 添加videotrans到路径
current_dir = Path(__file__).parent.parent.parent
videotrans_dir = current_dir / "videotrans"
if str(videotrans_dir) not in sys.path:
    sys.path.insert(0, str(videotrans_dir))

# 导入videotrans的winform模块
from videotrans.winform import *
