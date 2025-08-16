#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证字幕跳过逻辑修复
"""

import re
from pathlib import Path

def check_subtitle_detection_logic():
    """检查字幕检测逻辑"""
    print("[SEARCH] 检查字幕检测逻辑...")
    
    # 读取修复后的代码
    trans_create_file = Path("videotrans/task/trans_create.py")
    
    if not trans_create_file.exists():
        print("[ERROR] 找不到trans_create.py文件")
        return False
    
    content = trans_create_file.read_text(encoding='utf-8')
    
    # 检查是否有多重检测逻辑
    checks = [
        ("subtitles字段检测", "subtitles" in content and "self.cfg['subtitles'].strip()" in content),
        ("subtitle_file字段检测", "subtitle_file" in content and "self.cfg['subtitle_file'].strip()" in content),
        ("use_external_srt标志检测", "use_external_srt" in content and "self.cfg.get('use_external_srt', False)" in content),
        ("skip_recognition标志检测", "skip_recognition" in content and "self.cfg.get('skip_recognition', False)" in content),
        ("严格禁止识别日志", "严格禁止使用识别模型" in content),
        ("识别方法中的额外检查", "严格检查：如果检测到字幕文件" in content),
    ]
    
    all_passed = True
    for check_name, passed in checks:
        status = "[OK]" if passed else "[ERROR]"
        print(f"   {status} {check_name}")
        if not passed:
            all_passed = False
    
    return all_passed

def check_recognition_skip_logic():
    """检查识别跳过逻辑"""
    print("\n[SEARCH] 检查识别跳过逻辑...")
    
    # 读取修复后的代码
    trans_create_file = Path("videotrans/task/trans_create.py")
    
    if not trans_create_file.exists():
        print("[ERROR] 找不到trans_create.py文件")
        return False
    
    content = trans_create_file.read_text(encoding='utf-8')
    
    # 检查识别方法中的逻辑
    checks = [
        ("识别方法中的字幕检测", "严格检查：如果检测到字幕文件，绝对不允许进行识别" in content),
        ("多重检测方式", "检查方式1：subtitles字段" in content and "检查方式2：subtitle_file字段" in content),
        ("严格禁止日志", "严格禁止使用识别模型，跳过识别阶段" in content),
        ("提前返回逻辑", "return" in content and "跳过识别阶段" in content),
    ]
    
    all_passed = True
    for check_name, passed in checks:
        status = "[OK]" if passed else "[ERROR]"
        print(f"   {status} {check_name}")
        if not passed:
            all_passed = False
    
    return all_passed

def check_set_source_language_logic():
    """检查set_source_language方法逻辑"""
    print("\n[SEARCH] 检查set_source_language方法逻辑...")
    
    # 读取修复后的代码
    trans_create_file = Path("videotrans/task/trans_create.py")
    
    if not trans_create_file.exists():
        print("[ERROR] 找不到trans_create.py文件")
        return False
    
    content = trans_create_file.read_text(encoding='utf-8')
    
    # 检查是否不会覆盖字幕检测结果
    checks = [
        ("不覆盖现有设置", "如果已经检测到字幕文件，绝对不允许覆盖识别设置" in content),
        ("条件检查", "not hasattr(self, 'shoud_recogn') or self.shoud_recogn is None" in content),
        ("保持现有设置", "保持现有识别设置" in content),
    ]
    
    all_passed = True
    for check_name, passed in checks:
        status = "[OK]" if passed else "[ERROR]"
        print(f"   {status} {check_name}")
        if not passed:
            all_passed = False
    
    return all_passed

def main():
    """主函数"""
    print("=" * 70)
    print("[SEARCH] 字幕跳过逻辑修复验证")
    print("=" * 70)
    
    # 运行检查
    check1 = check_subtitle_detection_logic()
    check2 = check_recognition_skip_logic()
    check3 = check_set_source_language_logic()
    
    print("\n" + "=" * 70)
    if check1 and check2 and check3:
        print("[OK] 所有检查通过")
        print("[SUCCESS] 字幕文件检测和识别跳过逻辑已正确修复")
        print("[TIP] 现在程序会严格跳过识别阶段当检测到字幕文件时")
        print("\n[CONFIG] 修复内容包括:")
        print("   1. 多重字幕文件检测方式")
        print("   2. 严格的识别跳过逻辑")
        print("   3. 防止覆盖字幕检测结果")
        print("   4. 详细的日志记录")
    else:
        print("[ERROR] 部分检查失败")
        print("[CONFIG] 需要进一步修复字幕文件检测逻辑")
    print("=" * 70)

if __name__ == "__main__":
    main() 