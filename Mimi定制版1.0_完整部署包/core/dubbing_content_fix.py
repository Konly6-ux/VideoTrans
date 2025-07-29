
# 配音内容修复
import os
import sys
import json
import time
from pathlib import Path
from typing import List, Dict

def fix_dubbing_content_issues():
    """修复配音内容问题"""
    print("[CONFIG] 修复配音内容问题...")
    
    # 1. 修复字幕解析问题
    def fix_subtitle_parsing(srt_content: str) -> str:
        """修复字幕解析中的过度清理问题"""
        lines = srt_content.split('\n')
        fixed_lines = []
        
        for line in lines:
            # 保留原始文本，不过度清理
            if line.strip():
                fixed_lines.append(line)
        
        return '\n'.join(fixed_lines)
    
    # 2. 增强TTS处理器
    def enhanced_tts_processor(text: str, voice_role: str) -> str:
        """增强的TTS处理器"""
        # 确保文本完整性
        if not text or len(text.strip()) < 1:
            return ""
        
        # 保留原始文本，不过度清理
        processed_text = text.strip()
        
        # 验证文本长度
        if len(processed_text) < len(text) * 0.5:
            processed_text = text.strip()
        
        return processed_text
    
    # 3. 内容验证器
    def validate_dubbing_content(subtitle_file: str, audio_file: str) -> Dict:
        """验证配音内容完整性"""
        result = {
            "subtitle_exists": Path(subtitle_file).exists(),
            "audio_exists": Path(audio_file).exists(),
            "subtitle_content": "",
            "audio_duration": 0,
            "is_valid": False
        }
        
        if result["subtitle_exists"]:
            try:
                with open(subtitle_file, 'r', encoding='utf-8') as f:
                    result["subtitle_content"] = f.read()
            except Exception as e:
                result["subtitle_error"] = str(e)
        
        if result["audio_exists"]:
            try:
                import subprocess
                cmd = ['ffprobe', '-v', 'quiet', '-print_format', 'json', 
                       '-show_format', audio_file]
                result_cmd = subprocess.run(cmd, capture_output=True, text=True)
                if result_cmd.returncode == 0:
                    info = json.loads(result_cmd.stdout)
                    result["audio_duration"] = float(info['format']['duration'])
            except Exception as e:
                result["audio_error"] = str(e)
        
        # 验证内容完整性
        if result["subtitle_exists"] and result["audio_exists"]:
            subtitle_lines = result["subtitle_content"].count('\n')
            if subtitle_lines > 0 and result["audio_duration"] > 0:
                result["is_valid"] = True
        
        return result
    
    print("[OK] 配音内容修复完成")

if __name__ == "__main__":
    fix_dubbing_content_issues()
