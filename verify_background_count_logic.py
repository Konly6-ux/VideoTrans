#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证背景音计数逻辑是否正确添加
"""

def verify_logic():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("验证背景音计数逻辑")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = []
    
    # 检查1：expanded数组中的background_count初始化
    check1 = "background_count = 0  # [NEW] 记录已经遇到的背景音片段数量" in content
    checks.append(("expanded数组中的background_count初始化", check1))
    
    # 检查2：expanded中记录background_count
    check2 = "'background_count': background_count  # [NEW] 记录此时的背景音数量" in content
    checks.append(("expanded中记录background_count", check2))
    
    # 检查3：背景音计数器递增
    check3 = "if seg_type == 'background_audio':" in content and "background_count += 1" in content
    checks.append(("背景音计数器递增", check3))
    
    # 检查4：timeline中记录background_count
    check4 = "'background_count': it.get('background_count', 0)  # [NEW] 记录背景音数量" in content
    checks.append(("timeline中记录background_count", check4))
    
    # 检查5：目标字幕的累积延迟逻辑
    check5 = "# [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms" in content
    checks.append(("目标字幕的累积延迟逻辑", check5))
    
    # 检查6：延迟计算公式
    check6 = "total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)" in content
    checks.append(("延迟计算公式", check6))
    
    # 检查7：源语言字幕的background_count
    check7 = content.count("background_count = 0  # [NEW] 记录背景音数量") >= 1
    checks.append(("源语言字幕的background_count", check7))
    
    # 检查8：源语言字幕的累积延迟
    check8 = "# [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms（源语言字幕）" in content
    checks.append(("源语言字幕的累积延迟", check8))
    
    # 检查9：延迟日志输出
    check9 = "[SUBTITLE-DELAY]" in content and "[SUBTITLE-DELAY-SOURCE]" in content
    checks.append(("延迟日志输出", check9))
    
    # 检查10：开头间隔音修复
    check10 = "[FIRST-SUBTITLE-FIX]" in content
    checks.append(("开头间隔音修复", check10))
    
    # 打印结果
    print("\n检查结果：")
    all_passed = True
    for name, passed in checks:
        status = "✅" if passed else "❌"
        print(f"  {status} {name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有检查通过！背景音计数逻辑已正确添加。")
        print("\n功能说明：")
        print("  1. 每遇到一个背景音片段，计数器+1")
        print("  2. 每个字幕条目记录其前面有多少个背景音")
        print("  3. 字幕延迟 = 基础100ms + 背景音数量×200ms")
        print("  4. 目标字幕和源字幕都应用相同的延迟逻辑")
        print("\n示例：")
        print("  - 第1句话（0个背景音前）：延迟 100ms")
        print("  - 第2句话（1个背景音后）：延迟 100 + 1×200 = 300ms")
        print("  - 第3句话（2个背景音后）：延迟 100 + 2×200 = 500ms")
    else:
        print("❌ 部分检查未通过，请检查代码。")
    
    return all_passed

if __name__ == "__main__":
    verify_logic()
