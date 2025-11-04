#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复静音替代返回值，使用actual_duration_ms而不是duration_ms
"""

from pathlib import Path
import re

def fix_silence_replacement():
    """修复所有静音替代的返回值"""
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 模式1：TTS静音替代（有start_time_ms和end_time_ms）
    pattern1 = r"(if self\._create_forced_interval_audio\(target_duration_ms, silence_file\):\s+return \{\s+'audio_file': silence_file,\s+)'duration_ms': target_duration_ms,(\s+'segment_type': 'tts_audio',\s+'original_type': segment_type,\s+)'start_time_ms': segment\['start_time_ms'\],\s+'end_time_ms': segment\['end_time_ms'\],(\s+'speed_ratio': 1\.0,\s+'text': segment\.get\('text', ''\),\s+'is_silence_replacement': True\s+\})"
    
    replacement1 = r"\1'actual_duration_ms': self._get_audio_duration_ms(silence_file),\2\3"
    
    # 替换所有匹配
    new_content = re.sub(pattern1, replacement1, content, flags=re.DOTALL)
    
    if new_content != content:
        rate_file.write_text(new_content, encoding='utf-8')
        print("✅ 已修复静音替代返回值（使用actual_duration_ms）")
        return True
    else:
        print("⚠️  未找到需要修复的代码")
        
        # 手动查找并修复
        lines = content.split('\n')
        modified = False
        
        for i in range(len(lines)):
            # 查找 'duration_ms': target_duration_ms, 并且上下文包含 is_silence_replacement
            if "'duration_ms': target_duration_ms," in lines[i]:
                # 检查前后10行是否有 is_silence_replacement
                context_start = max(0, i - 10)
                context_end = min(len(lines), i + 10)
                context = '\n'.join(lines[context_start:context_end])
                
                if 'is_silence_replacement' in context and 'silence_file' in context:
                    print(f"找到需要修复的行: {i+1}")
                    # 替换这一行
                    lines[i] = lines[i].replace(
                        "'duration_ms': target_duration_ms,",
                        "'actual_duration_ms': self._get_audio_duration_ms(silence_file),"
                    )
                    # 删除 start_time_ms 和 end_time_ms 行
                    if i + 3 < len(lines) and "'start_time_ms'" in lines[i + 3]:
                        lines[i + 3] = ""  # 删除 start_time_ms
                    if i + 4 < len(lines) and "'end_time_ms'" in lines[i + 4]:
                        lines[i + 4] = ""  # 删除 end_time_ms
                    modified = True
        
        if modified:
            new_content = '\n'.join(lines)
            rate_file.write_text(new_content, encoding='utf-8')
            print("✅ 已手动修复静音替代返回值")
            return True
        else:
            print("❌ 无法修复")
            return False

if __name__ == "__main__":
    try:
        if fix_silence_replacement():
            print("\n修复完成！")
            print("\n修复内容：")
            print("1. 静音替代使用actual_duration_ms而不是duration_ms")
            print("2. 删除start_time_ms和end_time_ms（将在时间轴计算中设置）")
            print("3. 确保数据结构一致性")
        else:
            print("\n修复失败")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
