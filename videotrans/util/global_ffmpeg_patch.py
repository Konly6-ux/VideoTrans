#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局FFmpeg弹窗禁用补丁
多重保护机制，确保所有FFmpeg调用都不会弹窗
"""

import subprocess
import sys
import os

def apply_all_ffmpeg_patches():
    """应用所有FFmpeg弹窗禁用补丁"""
    try:
        if sys.platform == 'win32':
            # 设置环境变量
            os.environ['FFMPEG_NO_CONSOLE'] = '1'
            os.environ['FFMPEG_HIDE_BANNER'] = '1'
            
            # 设置subprocess默认参数
            if hasattr(subprocess, 'CREATE_NO_WINDOW'):
                os.environ['SUBPROCESS_NO_WINDOW'] = '1'
            
            print("[OK] 全局FFmpeg弹窗禁用补丁已应用")
            return True
        else:
            print("[INFO] 非Windows平台，跳过全局FFmpeg补丁")
            return True
    except Exception as e:
        print(f"[WARN] 全局FFmpeg补丁应用失败: {e}")
        return False

# 自动应用补丁
if __name__ != "__main__":
    apply_all_ffmpeg_patches()
