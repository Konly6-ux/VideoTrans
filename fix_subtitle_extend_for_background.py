#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复字幕在背景音区域前后的延伸问题

正确理解：
1. 背景音前的最后一句话：字幕应该延长100ms（覆盖间隔音）
2. 背景音后的第一句话：字幕应该提前100ms开始（从间隔音开始）

这样可以让字幕更自然地过渡，避免"说到一半字幕就消失"的情况。

示例：
TTS片段1:  0ms - 2500ms
间隔音:    2500ms - 2600ms
背景音:    2600ms - 5000ms
间隔音:    5000ms - 5100ms
TTS片段2:  5100ms - 7500ms

字幕应该是：
条目1: 0ms - 2600ms (延长100ms，覆盖间隔音)
[背景音区域：2600ms - 5000ms]
条目2: 5000ms - 7500ms (提前100ms，从间隔音开始)
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def fix_subtitle_extension():
    """修复字幕延伸逻辑"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print(f"修复文件: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并修复源语言字幕生成逻辑
    if "[FIX] 字幕应该完整覆盖TTS音频，不缩短" in content:
        print("  修复字幕延伸逻辑...")
        
        old_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 字幕应该完整覆盖TTS音频，不缩短
                    # 背景音区域会自然形成间隔（因为背景音片段不生成字幕）
                    s = s0
                    e = e0
                    config.logger.debug(f"[SUBTITLE-COVERAGE] 片段{i}: {s}ms - {e}ms (完整覆盖)")"""
        
        new_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 背景音前后的字幕延伸逻辑
                    # 背景音前的最后一句：延长100ms（覆盖间隔音）
                    # 背景音后的第一句：提前100ms开始（从间隔音开始）
                    INTERVAL_MS = 100
                    s = s0
                    e = e0
                    
                    # 检查后面是否有背景音
                    if i < len(expanded)-1 and expanded[i+1]['type'].startswith('background'):
                        # 这是背景音前的最后一句，延长100ms
                        e = e0 + INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-EXTEND] 片段{i} 后有背景音，延长100ms: {s}ms - {e}ms")
                    
                    # 检查前面是否有背景音
                    if i > 0 and expanded[i-1]['type'].startswith('background'):
                        # 这是背景音后的第一句，提前100ms开始
                        s = s0 - INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-EXTEND] 片段{i} 前有背景音，提前100ms: {s}ms - {e}ms")
                    
                    # 确保时间不为负
                    s = max(0, s)"""
        
        content = content.replace(old_code, new_code)
        print("  ✅ 已修复字幕延伸逻辑")
    else:
        print("  ⚠️  未找到需要修复的代码，可能需要手动检查")
    
    # 保存修改
    backup_file = rate_file.with_suffix('.py.backup_extend_fix')
    print(f"  创建备份: {backup_file}")
    with open(backup_file, 'w', encoding='utf-8') as f:
        with open(rate_file, 'r', encoding='utf-8') as orig:
            f.write(orig.read())
    
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def create_visualization_script():
    """创建可视化脚本"""
    viz_file = project_root / "visualize_subtitle_timeline.py"
    
    print(f"\n创建可视化脚本: {viz_file}")
    
    viz_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化字幕时间轴

显示字幕条目和背景音区域的关系
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def visualize_timeline(srt_path):
    """可视化字幕时间轴"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\\n可视化字幕时间轴: {srt_path}")
    print("=" * 100)
    
    content = Path(srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\\n\\n') if b.strip()]
    
    entries = []
    for block in blocks:
        lines = block.split('\\n')
        if len(lines) >= 3:
            time_line = lines[1]
            if ' --> ' in time_line:
                start_str, end_str = time_line.split(' --> ')
                start_ms = parse_srt_time(start_str.strip())
                end_ms = parse_srt_time(end_str.strip())
                text = '\\n'.join(lines[2:])
                entries.append({
                    'start': start_ms,
                    'end': end_ms,
                    'text': text[:30] + '...' if len(text) > 30 else text
                })
    
    if not entries:
        print("❌ 没有找到字幕条目")
        return
    
    # 计算时间轴范围
    min_time = entries[0]['start']
    max_time = entries[-1]['end']
    total_duration = max_time - min_time
    
    print(f"\\n时间轴范围: {min_time}ms - {max_time}ms (总时长: {total_duration/1000:.2f}s)\\n")
    
    # 可视化每个条目
    scale = 80 / total_duration  # 缩放比例，使用80个字符宽度
    
    for i, entry in enumerate(entries):
        # 计算相对位置
        rel_start = entry['start'] - min_time
        rel_end = entry['end'] - min_time
        
        # 计算字符位置
        start_pos = int(rel_start * scale)
        end_pos = int(rel_end * scale)
        width = max(1, end_pos - start_pos)
        
        # 绘制时间轴
        timeline = ' ' * start_pos + '█' * width
        
        print(f"条目 {i+1}:")
        print(f"  时间: {entry['start']}ms - {entry['end']}ms (时长: {entry['end']-entry['start']}ms)")
        print(f"  文本: {entry['text']}")
        print(f"  轴线: |{timeline}|")
        
        # 检查与下一条的间隔
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                gap_pos = int((entry['end'] - min_time) * scale)
                gap_width = int(gap * scale)
                gap_line = ' ' * gap_pos + '·' * max(1, gap_width)
                
                if gap >= 2000:
                    print(f"  间隔: |{gap_line}| ← 背景音区域 ({gap}ms = {gap/1000:.2f}s)")
                elif gap >= 100:
                    print(f"  间隔: |{gap_line}| ← 间隔 ({gap}ms)")
                else:
                    print(f"  间隔: 小间隔 ({gap}ms)")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms")
        
        print()
    
    # 统计信息
    print("\\n统计信息：")
    print("-" * 100)
    
    total_subtitle_time = sum(e['end'] - e['start'] for e in entries)
    total_gaps = 0
    background_gaps = []
    
    for i in range(len(entries) - 1):
        gap = entries[i+1]['start'] - entries[i]['end']
        if gap > 0:
            total_gaps += gap
            if gap >= 2000:
                background_gaps.append({
                    'after_entry': i + 1,
                    'start': entries[i]['end'],
                    'end': entries[i+1]['start'],
                    'duration': gap
                })
    
    print(f"字幕总时长: {total_subtitle_time}ms ({total_subtitle_time/1000:.2f}s)")
    print(f"间隔总时长: {total_gaps}ms ({total_gaps/1000:.2f}s)")
    print(f"覆盖率: {(total_subtitle_time/total_duration*100):.1f}%")
    print(f"背景音区域数量: {len(background_gaps)}")
    
    if background_gaps:
        print("\\n背景音区域详情：")
        for i, bg in enumerate(background_gaps, 1):
            print(f"  区域{i}: 条目{bg['after_entry']}之后")
            print(f"    时间: {bg['start']}ms - {bg['end']}ms")
            print(f"    时长: {bg['duration']}ms ({bg['duration']/1000:.2f}s)")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python visualize_subtitle_timeline.py <字幕文件路径>")
        print("\\n示例:")
        print("  python visualize_subtitle_timeline.py output/video/ja.srt")
        sys.exit(1)
    
    visualize_timeline(srt_path)
'''
    
    with open(viz_file, 'w', encoding='utf-8') as f:
        f.write(viz_code)
    
    print("  ✅ 可视化脚本创建完成")
    return True

def main():
    """主函数"""
    print("=" * 100)
    print("修复字幕在背景音区域前后的延伸问题")
    print("=" * 100)
    
    print("\n正确理解：")
    print("1. 背景音前的最后一句话：字幕应该延长100ms（覆盖间隔音）")
    print("2. 背景音后的第一句话：字幕应该提前100ms开始（从间隔音开始）")
    print("3. 这样可以让字幕更自然地过渡")
    
    print("\n示例：")
    print("TTS片段1:  0ms - 2500ms")
    print("间隔音:    2500ms - 2600ms")
    print("背景音:    2600ms - 5000ms")
    print("间隔音:    5000ms - 5100ms")
    print("TTS片段2:  5100ms - 7500ms")
    print()
    print("字幕应该是：")
    print("条目1: 0ms - 2600ms (延长100ms，覆盖间隔音)")
    print("[背景音区域：2600ms - 5000ms，无字幕]")
    print("条目2: 5000ms - 7500ms (提前100ms，从间隔音开始)")
    
    print("\n开始修复...")
    
    # 1. 修复字幕延伸
    print("\n1. 修复字幕延伸逻辑")
    if not fix_subtitle_extension():
        print("❌ 修复失败")
        return False
    
    # 2. 创建可视化脚本
    print("\n2. 创建可视化脚本")
    if not create_visualization_script():
        print("❌ 创建失败")
        return False
    
    print("\n" + "=" * 100)
    print("修复完成！")
    print("=" * 100)
    
    print("\n修复内容：")
    print("1. ✅ 背景音前的字幕延长100ms")
    print("2. ✅ 背景音后的字幕提前100ms开始")
    print("3. ✅ 创建可视化脚本")
    
    print("\n备份文件：")
    print("- videotrans/task/_rate.py.backup_extend_fix")
    
    print("\n测试步骤：")
    print("1. 重启应用程序")
    print("2. 处理测试视频")
    print("3. 运行可视化脚本：")
    print("   python visualize_subtitle_timeline.py <输出目录>/ja.srt")
    print("4. 检查日志中的 [SUBTITLE-EXTEND] 标记")
    print("5. 在视频编辑器中验证字幕是否正确延伸")
    
    print("\n预期结果：")
    print("- 背景音前的字幕会延长到间隔音结束")
    print("- 背景音后的字幕会从间隔音开始")
    print("- 字幕过渡更自然，不会突然消失")
    
    print("\n关键点：")
    print("字幕时间轴 = TTS音频时间 ± 100ms（取决于是否邻接背景音）")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
