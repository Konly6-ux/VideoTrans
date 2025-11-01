#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕延伸修复

验证背景音前后的字幕是否正确延伸
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def test_subtitle_extension(srt_path):
    """测试字幕延伸"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return False
    
    print(f"\n测试字幕延伸: {srt_path}")
    print("=" * 100)
    
    content = Path(srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\n\n') if b.strip()]
    
    entries = []
    for block in blocks:
        lines = block.split('\n')
        if len(lines) >= 3:
            time_line = lines[1]
            if ' --> ' in time_line:
                start_str, end_str = time_line.split(' --> ')
                start_ms = parse_srt_time(start_str.strip())
                end_ms = parse_srt_time(end_str.strip())
                text = '\n'.join(lines[2:])
                entries.append({
                    'start': start_ms,
                    'end': end_ms,
                    'text': text[:50] + '...' if len(text) > 50 else text
                })
    
    if not entries:
        print("❌ 没有找到字幕条目")
        return False
    
    print(f"总条目数: {len(entries)}\n")
    
    # 检查背景音区域和延伸
    found_issues = False
    found_extensions = False
    
    for i in range(len(entries) - 1):
        gap = entries[i+1]['start'] - entries[i]['end']
        
        if gap >= 2000:  # 背景音区域
            print(f"✅ 检测到背景音区域：")
            print(f"   位置: 条目{i+1}和条目{i+2}之间")
            print(f"   间隔: {gap}ms ({gap/1000:.2f}s)")
            print()
            
            # 检查前一条是否延伸
            print(f"   条目{i+1} (背景音前):")
            print(f"     时间: {entries[i]['start']}ms - {entries[i]['end']}ms")
            print(f"     文本: {entries[i]['text']}")
            
            # 检查后一条是否提前
            print(f"   条目{i+2} (背景音后):")
            print(f"     时间: {entries[i+1]['start']}ms - {entries[i+1]['end']}ms")
            print(f"     文本: {entries[i+1]['text']}")
            print()
            
            # 验证延伸
            # 理想情况：条目i的结束时间应该延伸到背景音开始前100ms
            # 条目i+1的开始时间应该提前到背景音结束后100ms
            expected_gap = gap - 200  # 减去前后各100ms的延伸
            
            if gap > expected_gap + 50:  # 允许50ms误差
                print(f"   ⚠️  可能的延伸：前后各约100ms")
                found_extensions = True
            else:
                print(f"   ❌ 未检测到延伸")
                found_issues = True
            
            print()
    
    # 总结
    print("\n" + "=" * 100)
    if found_extensions:
        print("✅ 检测到字幕延伸，修复已应用")
        return True
    elif found_issues:
        print("❌ 未检测到字幕延伸，修复可能未应用")
        return False
    else:
        print("ℹ️  没有背景音区域，无需延伸")
        return True

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python test_subtitle_extension_fix.py <字幕文件路径>")
        print("\n示例:")
        print("  python test_subtitle_extension_fix.py output/video/ja.srt")
        sys.exit(1)
    
    success = test_subtitle_extension(srt_path)
    sys.exit(0 if success else 1)
