#!/usr/bin/env python3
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
            {"line": 1, "time": "00:00:00,000 --> 00:00:02,000", "text": "\n".join(content)}
        ]
    return result

def enhanced_srt_str_to_listdict(srt_string):
    """增强的SRT字幕解析，保留更多原始内容"""
    srt_list = []
    time_pattern = r'\s?(\d+):(\d+):(\d+)([,.\d]+)?\s*?-{1,2}>\s*?(\d+):(\d+):(\d+)([,.\d]+)?\n?'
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
                    if re.fullmatch(r'\d+', current_line):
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
            text = ('\n'.join(text_lines)).strip()
            
            # 更温和的文本清理
            text = re.sub(r'</?[a-zA-Z]+>', '', text.replace("\r", '').strip())
            text = re.sub(r'\n{2,}', '\n', text).strip()
            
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
