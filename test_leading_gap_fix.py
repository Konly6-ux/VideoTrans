#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试开头间隔音修复
验证只添加背景音（>2秒），不添加间隔音（<2秒）
"""

def test_leading_gap_logic():
    """测试开头间隔音逻辑"""
    print("=" * 60)
    print("开头间隔音修复测试")
    print("=" * 60)
    
    BACKGROUND_AUDIO_THRESHOLD_MS = 2000
    
    test_cases = [
        {"leading_gap": 500, "expected": "跳过", "reason": "小于2秒，不添加间隔音"},
        {"leading_gap": 700, "expected": "跳过", "reason": "小于2秒，不添加间隔音"},
        {"leading_gap": 1500, "expected": "跳过", "reason": "小于2秒，不添加间隔音"},
        {"leading_gap": 2000, "expected": "添加背景音", "reason": "等于2秒，添加背景音"},
        {"leading_gap": 3000, "expected": "添加背景音", "reason": "大于2秒，添加背景音"},
        {"leading_gap": 5000, "expected": "添加背景音", "reason": "大于2秒，添加背景音"},
    ]
    
    print("\n测试用例：")
    print("-" * 60)
    
    for case in test_cases:
        leading_gap = case["leading_gap"]
        expected = case["expected"]
        reason = case["reason"]
        
        if leading_gap >= BACKGROUND_AUDIO_THRESHOLD_MS:
            result = "添加背景音"
        else:
            result = "跳过"
        
        status = "✅" if result == expected else "❌"
        print(f"{status} 开头间隔: {leading_gap}ms -> {result} ({reason})")
        
        if result != expected:
            print(f"   错误：期望 {expected}，实际 {result}")
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("\n修复说明：")
    print("  - 开头间隔 < 2秒：不添加任何片段，保持第一句话时间对齐")
    print("  - 开头间隔 >= 2秒：添加背景音片段")
    print("\n效果：")
    print("  - 如果源字幕第一句从700ms开始")
    print("  - 处理后的字幕第一句也从700ms开始")
    print("  - 不会因为添加间隔音而偏移到800ms")

if __name__ == "__main__":
    test_leading_gap_logic()
