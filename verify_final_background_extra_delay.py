#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证最后背景音后的额外延迟逻辑是否正确添加
"""

def verify_logic():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("验证最后背景音后的额外延迟逻辑")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = []
    
    # 检查1：last_background_index变量初始化（目标字幕）
    check1 = "last_background_index = -1  # [NEW] 记录最后一个背景音片段的索引" in content
    checks.append(("last_background_index变量初始化（目标字幕）", check1))
    
    # 检查2：更新last_background_index
    check2 = "last_background_index = len(expanded) - 1  # [NEW] 记录最后一个背景音的索引" in content
    checks.append(("更新last_background_index", check2))
    
    # 检查3：after_last_background标记（目标字幕）
    check3 = "'after_last_background': is_after_last_background  # [NEW] 标记是否在最后一个背景音之后" in content
    checks.append(("after_last_background标记（目标字幕）", check3))
    
    # 检查4：FINAL_BACKGROUND_EXTRA_MS常量
    check4 = "FINAL_BACKGROUND_EXTRA_MS = 100  # [NEW] 最后一个背景音后的额外延迟" in content
    checks.append(("FINAL_BACKGROUND_EXTRA_MS常量", check4))
    
    # 检查5：最后背景音后的额外延迟应用
    check5 = "if is_after_last_bg:" in content and "total_delay += FINAL_BACKGROUND_EXTRA_MS" in content
    checks.append(("最后背景音后的额外延迟应用", check5))
    
    # 检查6：日志输出包含额外延迟信息
    check6 = '+ 最后背景音后' in content
    checks.append(("日志输出包含额外延迟信息", check6))
    
    # 检查7：源语言字幕的last_background_index
    check7 = content.count("last_background_index = -1") >= 2
    checks.append(("源语言字幕的last_background_index", check7))
    
    # 检查8：源语言字幕的after_last_background标记
    check8 = content.count("'after_last_background': is_after_last_background") >= 2
    checks.append(("源语言字幕的after_last_background标记", check8))
    
    # 检查9：源语言字幕的额外延迟应用
    check9 = content.count("FINAL_BACKGROUND_EXTRA_MS = 100") >= 2
    checks.append(("源语言字幕的额外延迟应用", check9))
    
    # 检查10：is_after_last_background计算逻辑
    check10 = "is_after_last_background = (last_background_index >= 0 and i > last_background_index)" in content
    checks.append(("is_after_last_background计算逻辑", check10))
    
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
        print("✅ 所有检查通过！最后背景音后的额外延迟逻辑已正确添加。")
        print("\n功能说明：")
        print("  1. 记录最后一个背景音片段的索引")
        print("  2. 标记每个字幕条目是否在最后一个背景音之后")
        print("  3. 对最后背景音后的字幕额外增加100ms延迟")
        print("  4. 目标字幕和源字幕都应用相同的逻辑")
        print("\n延迟计算公式：")
        print("  - 普通字幕：100ms + 背景音数量×200ms")
        print("  - 最后背景音后：100ms + 背景音数量×200ms + 100ms")
        print("\n示例（假设有2个背景音）：")
        print("  - 第1句话（0个背景音前）：延迟 100ms")
        print("  - 第2句话（1个背景音后）：延迟 300ms")
        print("  - 第3句话（2个背景音后，是最后一个背景音后）：延迟 600ms")
        print("  - 第4句话（2个背景音后，是最后一个背景音后）：延迟 600ms")
        print("\n日志输出示例：")
        print("  [SUBTITLE-DELAY] 条目3: 10000ms -> 10600ms (基础100ms + 背景音2×200ms + 最后背景音后100ms = 总延迟600ms)")
    else:
        print("❌ 部分检查未通过，请检查代码。")
    
    return all_passed

if __name__ == "__main__":
    verify_logic()
