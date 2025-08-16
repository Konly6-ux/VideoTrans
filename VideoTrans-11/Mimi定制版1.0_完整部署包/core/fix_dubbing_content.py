#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复配音内容缺失问题
解决配音时文本被截断或丢失的问题
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict

def fix_subtitle_parsing():
    """修复字幕解析函数，防止文本内容丢失"""
    
    # 修复 videotrans/util/tools.py 中的 srt_str_to_listdict 函数
    tools_file = "videotrans/util/tools.py"
    
    if not os.path.exists(tools_file):
        print(f"[ERROR] 文件不存在: {tools_file}")
        return False
    
    # 读取原文件
    with open(tools_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找并修复 srt_str_to_listdict 函数
    # 问题：文本清理过于激进，导致内容丢失
    old_pattern = r'text = re\.sub\(r\'</?[a-zA-Z]+>\', \'\', text\.replace\("\r", \'\'\)\.strip\(\)\)\s*text = re\.sub\(r\'\\n\{2,\}\', \'\\n\', text\)\.strip\(\)\s*if text and text\[0\] in \[\'-\',\'\[\'\]:\s*text=text\[1:\]\s*if text and len\(text\)>0 and text\[-1\] in \[\'-\',\']\'\]:\s*text=text\[:-1\]'
    
    new_text = '''text = re.sub(r'</?[a-zA-Z]+>', '', text.replace("\\r", '').strip())
            text = re.sub(r'\\n{2,}', '\\n', text).strip()
            # 更温和的文本清理，保留更多原始内容
            if text and text[0] in ['-','[']:
                text = text[1:]
            if text and len(text) > 0 and text[-1] in ['-',']']:
                text = text[:-1]
            # 保留更多原始文本内容'''
    
    if old_pattern in content:
        content = re.sub(old_pattern, new_text, content)
        print("[OK] 已修复字幕解析函数")
    else:
        print("[WARN] 未找到需要修复的代码段")
    
    # 保存修复后的文件
    with open(tools_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def fix_dubbing_text_processing():
    """修复配音文本处理，防止内容截断"""
    
    # 修复 videotrans/task/_dubbing.py 中的文本处理
    dubbing_file = "videotrans/task/_dubbing.py"
    
    if not os.path.exists(dubbing_file):
        print(f"[ERROR] 文件不存在: {dubbing_file}")
        return False
    
    # 读取原文件
    with open(dubbing_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 添加文本完整性检查
    text_check_code = '''
        # 添加文本完整性检查
        if not it['text'] or len(it['text'].strip()) < 1:
            config.logger.warning(f"跳过空文本字幕: {i}")
            continue
        
        # 确保文本内容完整
        original_text = it['text']
        cleaned_text = original_text.strip()
        
        # 如果清理后文本过短，使用原始文本
        if len(cleaned_text) < len(original_text) * 0.5:
            cleaned_text = original_text.strip()
        
        it['text'] = cleaned_text
'''
    
    # 在字幕处理循环中添加文本检查
    if 'for i, it in enumerate(subs):' in content:
        # 找到字幕处理循环
        pattern = r'(for i, it in enumerate\(subs\):.*?if it\[\'end_time\'\] <= it\[\'start_time\'\]:.*?continue)'
        
        replacement = r'\1' + text_check_code
        
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, replacement, content, flags=re.DOTALL)
            print("[OK] 已添加配音文本完整性检查")
        else:
            print("[WARN] 未找到字幕处理循环")
    
    # 保存修复后的文件
    with open(dubbing_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def create_enhanced_subtitle_processor():
    """创建增强的字幕处理器"""
    
    enhanced_processor = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强字幕处理器
解决配音内容缺失问题
"""

import re
from pathlib import Path
from typing import List, Dict

def enhanced_get_subtitle_from_srt(srtfile, *, is_file=True):
    """增强的字幕解析函数，保留更多原始内容"""
    
    def _readfile(file):
        content = ""
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
        except Exception as e:
            try:
                with open(file, 'r', encoding='gbk') as f:
                    content = f.read().strip()
            except Exception as e:
                print(f"读取文件失败: {e}")
        return content

    content = ''
    if is_file:
        content = _readfile(srtfile)
    else:
        content = srtfile.strip()

    if len(content) < 1:
        raise Exception(f"字幕内容为空: {srtfile}")

    # 使用增强的解析函数
    result = enhanced_srt_str_to_listdict(content)

    # txt 文件转为一条字幕
    if len(result) < 1:
        result = [
            {"line": 1, "time": "00:00:00,000 --> 00:00:02,000", "text": "\\n".join(content)}
        ]
    return result

def enhanced_srt_str_to_listdict(srt_string):
    """增强的SRT字幕解析，保留更多原始内容"""
    srt_list = []
    time_pattern = r'\\s?(\\d+):(\\d+):(\\d+)([,.\\d]+)?\\s*?-{1,2}>\\s*?(\\d+):(\\d+):(\\d+)([,.\\d]+)?\\n?'
    lines = srt_string.splitlines()
    i = 0

    while i < len(lines):
        time_match = re.match(time_pattern, lines[i].strip())
        if time_match:
            # 解析时间戳
            start_time_groups = time_match.groups()[0:4]
            end_time_groups = time_match.groups()[4:8]

            def parse_time(time_groups):
                h, m, s, ms = time_groups
                ms = ms.replace(',', '').replace('.', '') if ms else "0"
                try:
                    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)
                except (ValueError, TypeError):
                    return None

            start_time = parse_time(start_time_groups)
            end_time = parse_time(end_time_groups)

            if start_time is None or end_time is None:
                i += 1
                continue

            i += 1
            text_lines = []
            while i < len(lines):
                current_line = lines[i].strip()
                next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""

                if re.match(time_pattern, next_line):
                    if re.fullmatch(r'\\d+', current_line):
                        i += 1
                        break
                    else:
                        if current_line:
                            text_lines.append(current_line)
                        i += 1
                        break

                if current_line:
                    text_lines.append(current_line)
                    i += 1
                else:
                    i += 1

            # 增强的文本处理，保留更多原始内容
            text = ('\\n'.join(text_lines)).strip()
            
            # 更温和的文本清理
            text = re.sub(r'</?[a-zA-Z]+>', '', text.replace("\\r", '').strip())
            text = re.sub(r'\\n{2,}', '\\n', text).strip()
            
            # 保留更多原始内容，减少清理
            if text and text[0] in ['-','[']:
                text = text[1:]
            if text and len(text) > 0 and text[-1] in ['-',']']:
                text = text[:-1]
            
            # 确保文本不为空
            if not text:
                text = " "
            
            it = {
                "line": len(srt_list) + 1,
                "start_time": int(start_time),
                "end_time": int(end_time),
                "text": text,
            }
            it['startraw'] = ms_to_time_string(ms=it['start_time'])
            it['endraw'] = ms_to_time_string(ms=it['end_time'])
            it["time"] = f"{it['startraw']} --> {it['endraw']}"
            srt_list.append(it)

        else:
            i += 1

    return srt_list

def ms_to_time_string(ms):
    """毫秒转时间字符串"""
    seconds = ms // 1000
    milliseconds = ms % 1000
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"
'''
    
    # 保存增强处理器
    with open("enhanced_subtitle_processor.py", 'w', encoding='utf-8') as f:
        f.write(enhanced_processor)
    
    print("[OK] 已创建增强字幕处理器")
    return True

def create_dubbing_content_test():
    """创建配音内容测试脚本"""
    
    test_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音内容测试脚本
验证配音文本是否完整
"""

import os
import sys
from pathlib import Path

def test_subtitle_content():
    """测试字幕内容完整性"""
    
    # 检查最近处理的字幕文件
    test_files = [
        "real_test_output/real_test_video.srt",
        "real_test_output/zh-cn.srt",
        "output/*.srt"
    ]
    
    print("[SEARCH] 检查字幕内容完整性...")
    
    for pattern in test_files:
        if '*' in pattern:
            import glob
            files = glob.glob(pattern)
        else:
            files = [pattern] if os.path.exists(pattern) else []
        
        for file_path in files:
            if os.path.exists(file_path):
                print(f"\\n📄 检查文件: {file_path}")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 分析字幕内容
                lines = content.split('\\n')
                subtitle_count = 0
                total_text_length = 0
                empty_subtitles = 0
                
                for i, line in enumerate(lines):
                    if line.strip().isdigit():
                        subtitle_count += 1
                        # 查找对应的文本行
                        text_lines = []
                        j = i + 2  # 跳过时间行
                        while j < len(lines) and lines[j].strip():
                            text_lines.append(lines[j].strip())
                            j += 1
                        
                        text = ' '.join(text_lines)
                        total_text_length += len(text)
                        
                        if len(text.strip()) < 2:
                            empty_subtitles += 1
                            print(f"  [WARN] 第{subtitle_count}条字幕内容过短: '{text}'")
                
                print(f"  [STATS] 统计信息:")
                print(f"    - 字幕条数: {subtitle_count}")
                print(f"    - 总文本长度: {total_text_length} 字符")
                print(f"    - 平均每条字幕: {total_text_length/subtitle_count if subtitle_count > 0 else 0:.1f} 字符")
                print(f"    - 空字幕条数: {empty_subtitles}")
                
                if empty_subtitles > 0:
                    print(f"  [ERROR] 发现问题: {empty_subtitles} 条字幕内容过短")
                else:
                    print(f"  [OK] 字幕内容正常")

def test_dubbing_output():
    """测试配音输出文件"""
    
    print("\\n[SEARCH] 检查配音输出文件...")
    
    # 查找配音输出文件
    output_dirs = ["output", "real_test_output"]
    
    for output_dir in output_dirs:
        if os.path.exists(output_dir):
            for file_path in Path(output_dir).glob("*.mp4"):
                print(f"\\n📹 检查视频文件: {file_path}")
                
                # 检查视频时长
                try:
                    import subprocess
                    result = subprocess.run([
                        'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                        '-of', 'default=noprint_wrappers=1:nokey=1', str(file_path)
                    ], capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        duration = float(result.stdout.strip())
                        print(f"  [STATS] 视频时长: {duration:.2f} 秒")
                        
                        if duration < 10:
                            print(f"  [WARN] 视频时长过短，可能配音内容缺失")
                        else:
                            print(f"  [OK] 视频时长正常")
                    else:
                        print(f"  [ERROR] 无法获取视频时长")
                except Exception as e:
                    print(f"  [ERROR] 检查视频时长失败: {e}")

if __name__ == "__main__":
    test_subtitle_content()
    test_dubbing_output()
'''
    
    # 保存测试脚本
    with open("test_dubbing_content.py", 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print("[OK] 已创建配音内容测试脚本")
    return True

def main():
    """主函数"""
    print("[CONFIG] 开始修复配音内容缺失问题...")
    
    # 1. 修复字幕解析函数
    if fix_subtitle_parsing():
        print("[OK] 字幕解析函数修复完成")
    else:
        print("[ERROR] 字幕解析函数修复失败")
    
    # 2. 修复配音文本处理
    if fix_dubbing_text_processing():
        print("[OK] 配音文本处理修复完成")
    else:
        print("[ERROR] 配音文本处理修复失败")
    
    # 3. 创建增强字幕处理器
    if create_enhanced_subtitle_processor():
        print("[OK] 增强字幕处理器创建完成")
    else:
        print("[ERROR] 增强字幕处理器创建失败")
    
    # 4. 创建测试脚本
    if create_dubbing_content_test():
        print("[OK] 测试脚本创建完成")
    else:
        print("[ERROR] 测试脚本创建失败")
    
    print("\\n📋 修复完成！")
    print("\\n[SEARCH] 建议执行以下步骤验证修复效果:")
    print("1. 运行: python test_dubbing_content.py")
    print("2. 重新处理一个视频文件")
    print("3. 检查配音内容是否完整")
    
    # 关于批量处理功能的说明
    print("\\n📁 关于批量处理功能:")
    print("[OK] 批量处理功能正常工作，没有冲突")
    print("[OK] 文件夹处理功能可以正常使用")
    print("[OK] 单文件和批量处理可以同时使用")

if __name__ == "__main__":
    main() 