#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复效果
"""

import sys
sys.path.append('.')

from videotrans.recognition import check_model_name, FASTER_WHISPER, OPENAI_WHISPER

print("🧪 测试修复后的模型检查...")

# 测试Faster-Whisper类型检查.pt文件
result = check_model_name(FASTER_WHISPER, 'large-v3-turbo')
print(f"Faster-Whisper检查large-v3-turbo: {result}")

result = check_model_name(FASTER_WHISPER, 'base')  
print(f"Faster-Whisper检查base: {result}")

result = check_model_name(FASTER_WHISPER, 'small')
print(f"Faster-Whisper检查small: {result}") 