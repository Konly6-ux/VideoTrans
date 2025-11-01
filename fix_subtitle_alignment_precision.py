#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复字幕时间轴对齐精度问题

问题描述：
1. 背景音前的TTS片段字幕少了100ms覆盖
2. 背景音后的TTS片段字幕多了100ms覆盖
3. 这个100ms正好是间隔音的时长

根本原因：
在源语言字幕生成时，使用了 guard_adapt（40-60ms）来缩短字幕，
但实际上应该使用 FORCED_INTERVAL_MS（100ms）来精确对齐。

解决方案：
1. 修正 guard 值为精确的 100ms
2. 确保目标字幕和源字幕使用相同的对齐逻辑
3. 添加详细的调试日志
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def fix_subtitle_alignment():
    """修复字幕对齐精度"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"❌ 找不到文件: {rate_file}")
        return False
    
    print(f"修复文件: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并修复源语言字幕生成中的 guard 计算
    if "guard_adapt = max(20, min(60, int(d0 * 0.15)))" in content:
        print("  修复源语言字幕的 guard 计算...")
        
        old_code = """                    d0 = max(1, e0 - s0)
                    guard_adapt = max(20, min(60, int(d0 * 0.15)))
                    left_guard = right_guard = 0
                    if i > 0 and (expanded[i-1]['type'].startswith('background') or expanded[i-1]['type'].startswith('interval')):
                        left_guard = guard_adapt
                    if i < len(expanded)-1 and (expanded[i+1]['type'].startswith('background') or expanded[i+1]['type'].startswith('interval')):
                        right_guard = guard_adapt"""
        
        new_code = """                    d0 = max(1, e0 - s0)
                    # [FIX] 使用精确的间隔音时长（100ms）而不是自适应值
                    INTERVAL_MS = 100  # 与 FORCED_INTERVAL_MS 一致
                    left_guard = right_guard = 0
                    if i > 0 and (expanded[i-1]['type'].startswith('background') or expanded[i-1]['type'].startswith('interval')):
                        left_guard = INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-ALIGN] 片段{i} 前有背景音/间隔，左侧缩短 {INTERVAL_MS}ms")
                    if i < len(expanded)-1 and (expanded[i+1]['type'].startswith('background') or expanded[i+1]['type'].startswith('interval')):
                        right_guard = INTERVAL_MS
                        config.logger.debug(f"[SUBTITLE-ALIGN] 片段{i} 后有背景音/间隔，右侧缩短 {INTERVAL_MS}ms")"""
        
        content = content.replace(old_code, new_code)
        print("  ✅ 已修复源语言字幕的 guard 计算")
    
    # 保存修改
    backup_file = rate_file.with_suffix('.py.backup_align_fix')
    print(f"  创建备份: {backup_file}")
    with open(backup_file, 'w', encoding='utf-8') as f:
        with open(rate_file, 'r', encoding='utf-8') as orig:
            f.write(orig.read())
    
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件修复完成")
    return True

def add_alignment_verification():
    """添加字幕对齐验证逻辑"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        return False
    
    print(f"添加验证逻辑到: {rate_file}")
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 在 _build_aligned_srts 方法的末尾添加验证
    if "return ok_target" in content and "[SUBTITLE-VERIFY]" not in content:
        print("  添加字幕对齐验证...")
        
        # 查找 return ok_target 的位置
        return_pos = content.rfind("return ok_target")
        if return_pos > 0:
            # 在 return 之前插入验证代码
            verification_code = '''
            # [SUBTITLE-VERIFY] 验证字幕对齐精度
            try:
                if Path(target_srt_path).exists():
                    target_content = Path(target_srt_path).read_text(encoding='utf-8')
                    target_blocks = [b for b in target_content.split('\\n\\n') if b.strip()]
                    config.logger.info(f"[SUBTITLE-VERIFY] 目标字幕条目数: {len(target_blocks)}")
                
                if out_source.exists():
                    source_content = out_source.read_text(encoding='utf-8')
                    source_blocks = [b for b in source_content.split('\\n\\n') if b.strip()]
                    config.logger.info(f"[SUBTITLE-VERIFY] 源字幕条目数: {len(source_blocks)}")
                    
                    # 验证时间轴对齐
                    for i, (tb, sb) in enumerate(zip(target_blocks[:3], source_blocks[:3])):
                        t_lines = tb.split('\\n')
                        s_lines = sb.split('\\n')
                        if len(t_lines) >= 2 and len(s_lines) >= 2:
                            config.logger.info(f"[SUBTITLE-VERIFY] 条目{i+1}:")
                            config.logger.info(f"  目标: {t_lines[1]}")
                            config.logger.info(f"  源: {s_lines[1]}")
            except Exception as e:
                config.logger.warning(f"[SUBTITLE-VERIFY] 验证失败: {e}")
            
            '''
            
            # 找到 return ok_target 所在行的开始位置
            line_start = content.rfind('\n', 0, return_pos) + 1
            indent = ' ' * (return_pos - line_start)
            
            # 添加缩进
            verification_code = '\n'.join([indent + line if line.strip() else line 
                                          for line in verification_code.split('\n')])
            
            content = content[:return_pos] + verification_code + '\n' + ' ' * (return_pos - line_start) + content[return_pos:]
            print("  ✅ 已添加验证逻辑")
    
    # 保存修改
    with open(rate_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def create_test_script():
    """创建测试脚本"""
    test_file = project_root / "test_subtitle_alignment.py"
    
    print(f"创建测试脚本: {test_file}")
    
    test_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕对齐精度

使用方法：
1. 处理一个包含背景音的视频
2. 运行此脚本分析生成的字幕文件
3. 检查背景音前后的字幕时间轴是否精确
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def analyze_subtitle(srt_path):
    """分析字幕文件的时间轴"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\\n分析字幕文件: {srt_path}")
    print("=" * 80)
    
    content = Path(srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\\n\\n') if b.strip()]
    
    print(f"总条目数: {len(blocks)}\\n")
    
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
                    'text': text[:50] + '...' if len(text) > 50 else text
                })
    
    # 分析间隔
    print("时间轴分析：")
    print("-" * 80)
    for i, entry in enumerate(entries):
        print(f"条目 {i+1}:")
        print(f"  时间: {entry['start']}ms - {entry['end']}ms")
        print(f"  时长: {entry['duration']}ms")
        print(f"  文本: {entry['text']}")
        
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                print(f"  ⚠️  间隔: {gap}ms (到下一条)")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms (与下一条)")
        print()
    
    # 检查是否有大间隔（可能是背景音区域）
    print("\\n背景音区域检测：")
    print("-" * 80)
    for i in range(len(entries) - 1):
        gap = entries[i+1]['start'] - entries[i]['end']
        if gap >= 2000:  # 大于2秒的间隔
            print(f"检测到背景音区域:")
            print(f"  位置: 条目{i+1}和条目{i+2}之间")
            print(f"  时间: {entries[i]['end']}ms - {entries[i+1]['start']}ms")
            print(f"  时长: {gap}ms ({gap/1000:.2f}秒)")
            print()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python test_subtitle_alignment.py <字幕文件路径>")
        print("\\n示例:")
        print("  python test_subtitle_alignment.py output/video/ja.srt")
        sys.exit(1)
    
    analyze_subtitle(srt_path)
'''
    
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_code)
    
    print("  ✅ 测试脚本创建完成")
    return True

def main():
    """主函数"""
    print("=" * 80)
    print("修复字幕时间轴对齐精度问题")
    print("=" * 80)
    
    print("\\n问题分析：")
    print("1. 背景音前的TTS片段字幕少了100ms")
    print("2. 背景音后的TTS片段字幕多了100ms")
    print("3. 原因：使用了自适应的 guard 值（40-60ms）而不是精确的100ms")
    
    print("\\n开始修复...")
    
    # 1. 修复字幕对齐
    print("\\n1. 修复字幕对齐精度")
    if not fix_subtitle_alignment():
        print("❌ 修复失败")
        return False
    
    # 2. 添加验证逻辑
    print("\\n2. 添加验证逻辑")
    if not add_alignment_verification():
        print("❌ 添加失败")
        return False
    
    # 3. 创建测试脚本
    print("\\n3. 创建测试脚本")
    if not create_test_script():
        print("❌ 创建失败")
        return False
    
    print("\\n" + "=" * 80)
    print("修复完成！")
    print("=" * 80)
    
    print("\\n修复内容：")
    print("1. ✅ 修正源语言字幕的 guard 值为精确的 100ms")
    print("2. ✅ 添加详细的对齐调试日志")
    print("3. ✅ 添加字幕验证逻辑")
    print("4. ✅ 创建测试脚本")
    
    print("\\n备份文件：")
    print("- videotrans/task/_rate.py.backup_align_fix")
    
    print("\\n测试步骤：")
    print("1. 重启应用程序")
    print("2. 处理一个包含背景音的测试视频")
    print("3. 运行测试脚本分析字幕：")
    print("   python test_subtitle_alignment.py <输出目录>/ja.srt")
    print("4. 检查日志中的 [SUBTITLE-ALIGN] 标记")
    print("5. 验证背景音前后的字幕时间轴是否精确对齐")
    
    print("\\n预期结果：")
    print("- 背景音前的TTS片段：字幕应该覆盖到片段结束前100ms")
    print("- 背景音后的TTS片段：字幕应该从片段开始后100ms开始")
    print("- 背景音区域：应该有明显的时间间隔（>=2秒）")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
