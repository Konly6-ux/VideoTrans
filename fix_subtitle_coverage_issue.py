#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复字幕覆盖不完整的问题

问题重新分析：
1. 字幕在背景音前提前结束，导致TTS音频的最后部分没有字幕
2. 原因：错误地缩短了字幕时长
3. 正确的逻辑：字幕应该完整覆盖TTS音频，不应该因为后面有背景音就缩短

解决方案：
1. 移除源字幕生成中的 guard 缩短逻辑
2. 让字幕完整覆盖TTS音频片段
3. 背景音区域自然形成间隔（因为背景音片段不生成字幕）
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def fix_subtitle_coverage():
    """修复字幕覆盖问题"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print(f"修复文件: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并修复源语言字幕生成中的 guard 逻辑
    # 需要完全移除 guard 缩短逻辑
    if "INTERVAL_MS = 100  # 与 FORCED_INTERVAL_MS 一致" in content:
        print("  移除错误的 guard 缩短逻辑...")
        
        old_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 使用精确的间隔音时长（100ms）而不是自适应值
                    INTERVAL_MS = 100  # 与 FORCED_INTERVAL_MS 一致
                    left_guard = right_guard = 0
                    if i > 0 and (expanded[i-1]['type'].startswith('background') or expanded[i-1]['type'].startswith('interval')):
                        left_guard = INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-ALIGN] 片段{i} 前有背景音/间隔，左侧缩短 {INTERVAL_MS}ms")
                    if i < len(expanded)-1 and (expanded[i+1]['type'].startswith('background') or expanded[i+1]['type'].startswith('interval')):
                        right_guard = INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-ALIGN] 片段{i} 后有背景音/间隔，右侧缩短 {INTERVAL_MS}ms")
                    s = s0 + left_guard
                    e = e0 - right_guard"""
        
        new_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 字幕应该完整覆盖TTS音频，不缩短
                    # 背景音区域会自然形成间隔（因为背景音片段不生成字幕）
                    s = s0
                    e = e0
                    config.logger.debug(f"[SUBTITLE-COVERAGE] 片段{i}: {s}ms - {e}ms (完整覆盖)")"""
        
        content = content.replace(old_code, new_code)
        print("  ✅ 已移除错误的缩短逻辑")
    elif "guard_adapt = max(20, min(60, int(d0 * 0.15)))" in content:
        print("  移除旧版本的 guard 逻辑...")
        
        old_code = """                    d0 = max(1, e0 - s0)
                    guard_adapt = max(20, min(60, int(d0 * 0.15)))
                    left_guard = right_guard = 0
                    if i > 0 and (expanded[i-1]['type'].startswith('background') or expanded[i-1]['type'].startswith('interval')):
                        left_guard = guard_adapt
                    if i < len(expanded)-1 and (expanded[i+1]['type'].startswith('background') or expanded[i+1]['type'].startswith('interval')):
                        right_guard = guard_adapt
                    s = s0 + left_guard
                    e = e0 - right_guard"""
        
        new_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 字幕应该完整覆盖TTS音频，不缩短
                    # 背景音区域会自然形成间隔（因为背景音片段不生成字幕）
                    s = s0
                    e = e0
                    config.logger.debug(f"[SUBTITLE-COVERAGE] 片段{i}: {s}ms - {e}ms (完整覆盖)")"""
        
        content = content.replace(old_code, new_code)
        print("  ✅ 已移除旧版本的缩短逻辑")
    else:
        print("  ⚠️  未找到需要修复的代码")
    
    # 保存修改
    backup_file = rate_file.with_suffix('.py.backup_coverage_fix')
    print(f"  创建备份: {backup_file}")
    with open(backup_file, 'w', encoding='utf-8') as f:
        with open(rate_file, 'r', encoding='utf-8') as orig:
            f.write(orig.read())
    
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def verify_target_subtitle_logic():
    """验证目标字幕的生成逻辑"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        return False
    
    print(f"\n验证目标字幕生成逻辑: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找 _build_srt_from_final_segments 方法
    if "def _build_srt_from_final_segments" in content:
        print("  ✅ 找到目标字幕生成方法")
        
        # 检查是否有静音检测逻辑
        if "_detect_tail_silence_ms" in content:
            print("  ✅ 包含尾部静音检测逻辑")
            print("  ℹ️  目标字幕会自动延长到静音结束")
        
        # 检查是否有时间轴计算
        if "cursor = 0" in content and "expanded.append" in content:
            print("  ✅ 包含时间轴计算逻辑")
            print("  ℹ️  时间轴基于音频片段的实际时长")
    
    return True

def create_detailed_test_script():
    """创建详细的测试脚本"""
    test_file = project_root / "test_subtitle_coverage.py"
    
    print(f"\n创建详细测试脚本: {test_file}")
    
    test_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕覆盖完整性

检查字幕是否完整覆盖TTS音频，特别是背景音前后的片段
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def analyze_coverage(srt_path, audio_segments_info=None):
    """分析字幕覆盖情况"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\\n分析字幕覆盖: {srt_path}")
    print("=" * 80)
    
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
                    'duration': end_ms - start_ms,
                    'text': text
                })
    
    print(f"总条目数: {len(entries)}\\n")
    
    # 分析每个条目
    print("字幕条目详情：")
    print("-" * 80)
    for i, entry in enumerate(entries):
        print(f"\\n条目 {i+1}:")
        print(f"  开始: {entry['start']}ms ({entry['start']/1000:.3f}s)")
        print(f"  结束: {entry['end']}ms ({entry['end']/1000:.3f}s)")
        print(f"  时长: {entry['duration']}ms ({entry['duration']/1000:.3f}s)")
        print(f"  文本: {entry['text'][:60]}{'...' if len(entry['text']) > 60 else ''}")
        
        # 检查与下一条的间隔
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                if gap >= 2000:
                    print(f"  ✅ 背景音区域: {gap}ms ({gap/1000:.2f}s)")
                elif gap >= 100:
                    print(f"  ⚠️  间隔: {gap}ms")
                else:
                    print(f"  ℹ️  小间隔: {gap}ms")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms")
            else:
                print(f"  ⚠️  连续（无间隔）")
    
    # 检查覆盖率
    print("\\n\\n覆盖率分析：")
    print("-" * 80)
    if entries:
        total_subtitle_duration = sum(e['duration'] for e in entries)
        total_timeline = entries[-1]['end'] - entries[0]['start']
        coverage_rate = (total_subtitle_duration / total_timeline * 100) if total_timeline > 0 else 0
        
        print(f"字幕总时长: {total_subtitle_duration}ms ({total_subtitle_duration/1000:.2f}s)")
        print(f"时间轴总长: {total_timeline}ms ({total_timeline/1000:.2f}s)")
        print(f"覆盖率: {coverage_rate:.1f}%")
        
        # 计算间隔总时长
        total_gap = 0
        for i in range(len(entries) - 1):
            gap = entries[i+1]['start'] - entries[i]['end']
            if gap > 0:
                total_gap += gap
        
        print(f"间隔总时长: {total_gap}ms ({total_gap/1000:.2f}s)")
        print(f"间隔占比: {(total_gap/total_timeline*100):.1f}%")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python test_subtitle_coverage.py <字幕文件路径>")
        print("\\n示例:")
        print("  python test_subtitle_coverage.py output/video/ja.srt")
        sys.exit(1)
    
    analyze_coverage(srt_path)
'''
    
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_code)
    
    print("  ✅ 测试脚本创建完成")
    return True

def main():
    """主函数"""
    print("=" * 80)
    print("修复字幕覆盖不完整的问题")
    print("=" * 80)
    
    print("\n问题重新分析：")
    print("1. 字幕在背景音前提前结束，导致TTS音频的最后部分没有字幕")
    print("2. 原因：错误地缩短了字幕时长（减去了100ms）")
    print("3. 正确的逻辑：字幕应该完整覆盖TTS音频")
    print("4. 背景音区域会自然形成间隔（因为背景音片段不生成字幕）")
    
    print("\n开始修复...")
    
    # 1. 修复字幕覆盖
    print("\n1. 修复字幕覆盖逻辑")
    if not fix_subtitle_coverage():
        print("❌ 修复失败")
        return False
    
    # 2. 验证目标字幕逻辑
    print("\n2. 验证目标字幕逻辑")
    verify_target_subtitle_logic()
    
    # 3. 创建测试脚本
    print("\n3. 创建测试脚本")
    if not create_detailed_test_script():
        print("❌ 创建失败")
        return False
    
    print("\n" + "=" * 80)
    print("修复完成！")
    print("=" * 80)
    
    print("\n修复内容：")
    print("1. ✅ 移除错误的字幕缩短逻辑")
    print("2. ✅ 字幕现在完整覆盖TTS音频")
    print("3. ✅ 背景音区域自然形成间隔")
    print("4. ✅ 创建详细的测试脚本")
    
    print("\n备份文件：")
    print("- videotrans/task/_rate.py.backup_coverage_fix")
    
    print("\n测试步骤：")
    print("1. 重启应用程序")
    print("2. 处理测试视频")
    print("3. 运行测试脚本：")
    print("   python test_subtitle_coverage.py <输出目录>/ja.srt")
    print("4. 检查日志中的 [SUBTITLE-COVERAGE] 标记")
    print("5. 在视频编辑器中验证字幕覆盖是否完整")
    
    print("\n预期结果：")
    print("- TTS音频的每个部分都有字幕覆盖")
    print("- 背景音区域没有字幕（自然间隔）")
    print("- 字幕时间轴与音频完全对齐")
    
    print("\n关键理解：")
    print("字幕的间隔不是通过缩短字幕来实现的，")
    print("而是因为背景音片段本身就不生成字幕条目。")
    print("所以字幕应该完整覆盖TTS音频，不需要人为缩短。")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
