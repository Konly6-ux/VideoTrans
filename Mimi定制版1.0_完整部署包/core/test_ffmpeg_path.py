#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试ffmpeg路径设置
"""

import os
import subprocess
from pathlib import Path

def test_ffmpeg_path():
    """测试ffmpeg路径设置"""
    print("🧪 测试ffmpeg路径设置...")
    
    # 检查当前目录下的ffmpeg
    current_dir = Path(__file__).parent
    ffmpeg_path = current_dir / "ffmpeg" / "ffmpeg.exe"
    ffprobe_path = current_dir / "ffmpeg" / "ffprobe.exe"
    
    print(f"📁 当前目录: {current_dir}")
    print(f"[SEARCH] ffmpeg路径: {ffmpeg_path}")
    print(f"[SEARCH] ffprobe路径: {ffprobe_path}")
    print(f"[OK] ffmpeg存在: {ffmpeg_path.exists()}")
    print(f"[OK] ffprobe存在: {ffprobe_path.exists()}")
    
    if ffmpeg_path.exists() and ffprobe_path.exists():
        # 将ffmpeg目录添加到PATH
        ffmpeg_dir = str(current_dir / "ffmpeg")
        print(f"📁 ffmpeg目录: {ffmpeg_dir}")
        
        # 检查当前PATH
        current_path = os.environ.get('PATH', '')
        print(f"📋 当前PATH: {current_path}")
        
        if ffmpeg_dir not in current_path:
            os.environ['PATH'] = ffmpeg_dir + os.pathsep + current_path
            print(f"[OK] 已添加ffmpeg到PATH")
        else:
            print(f"[OK] ffmpeg已在PATH中")
        
        # 测试ffmpeg命令
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("[OK] ffmpeg命令测试成功")
                print(f"[NOTE] 版本信息: {result.stdout[:200]}...")
                return True
            else:
                print(f"[ERROR] ffmpeg命令失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"[ERROR] ffmpeg命令异常: {e}")
            return False
    else:
        print("[ERROR] ffmpeg文件不存在")
        return False

def test_whisper_audio():
    """测试Whisper音频处理"""
    print("\n🧪 测试Whisper音频处理...")
    
    try:
        import whisper
        
        # 创建测试音频
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频文件不存在: {test_audio}")
            return False
        
        print("[REFRESH] 加载OpenAI Whisper模型...")
        model = whisper.load_model("base")
        
        print("[REFRESH] 开始转录...")
        result = model.transcribe(
            test_audio,
            language='zh',
            word_timestamps=True,
            temperature=0.0
        )
        
        print(f"[OK] 转录完成，获得 {len(result['segments'])} 个片段")
        return True
        
    except Exception as e:
        print(f"[ERROR] Whisper音频处理失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("[CONFIG] ffmpeg路径测试")
    print("=" * 30)
    
    # 测试ffmpeg路径
    if test_ffmpeg_path():
        print("[OK] ffmpeg路径设置成功")
        
        # 测试Whisper音频处理
        if test_whisper_audio():
            print("[OK] Whisper音频处理成功")
            print("[SUCCESS] 所有测试通过！")
        else:
            print("[ERROR] Whisper音频处理失败")
    else:
        print("[ERROR] ffmpeg路径设置失败")

if __name__ == "__main__":
    main() 