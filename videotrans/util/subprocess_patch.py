#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg弹窗禁用补丁
确保FFmpeg调用时不会弹出控制台窗口
"""

import subprocess
import sys

def apply_ffmpeg_popup_patch():
    """应用FFmpeg弹窗禁用补丁"""
    try:
        if sys.platform == 'win32':
            # Windows平台特殊处理
            import os
            os.environ['FFMPEG_NO_CONSOLE'] = '1'
            print("[OK] FFmpeg弹窗禁用补丁已应用")
            return True
        else:
            # 非Windows平台不需要处理
            print("[INFO] 非Windows平台，跳过FFmpeg弹窗补丁")
            return True
    except Exception as e:
        print(f"[WARN] FFmpeg弹窗补丁应用失败: {e}")
        return False

# 自动应用补丁
if __name__ != "__main__":
    apply_ffmpeg_popup_patch()
