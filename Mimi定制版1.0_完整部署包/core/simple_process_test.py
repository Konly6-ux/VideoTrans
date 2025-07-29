#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化处理测试脚本
直接调用程序处理桌面的"1"视频
"""

import os
import sys
import subprocess
from pathlib import Path

def find_video_file():
    """查找桌面上的"1"视频文件"""
    desktop = Path.home() / "Desktop"
    
    # 查找可能的视频文件
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm']
    
    for ext in video_extensions:
        video_file = desktop / f"1{ext}"
        if video_file.exists():
            return str(video_file)
    
    return None

def run_simple_test():
    """运行简化测试"""
    print("[START] 简化处理测试")
    
    # 1. 查找视频文件
    video_path = find_video_file()
    if not video_path:
        print("[ERROR] 未找到桌面上的'1'视频文件")
        return False
    
    print(f"[OK] 找到视频文件: {video_path}")
    
    # 2. 创建输出目录
    output_dir = Path("simple_test_output")
    output_dir.mkdir(exist_ok=True)
    
    # 3. 直接启动程序进行GUI处理
    print("[REFRESH] 启动程序GUI界面...")
    print("请在GUI中:")
    print("1. 选择视频文件")
    print("2. 设置识别模型为 'OpenAI-Whisper(本地)'")
    print("3. 设置识别子模型为 'large-v3-turbo'")
    print("4. 设置翻译模型为 'Microsoft翻译(免费)'")
    print("5. 设置TTS模型为 'Edge-TTS(免费)'")
    print("6. 设置音色为 'en-US-AriaNeural'")
    print("7. 点击开始处理")
    print("8. 处理完成后检查输出文件")
    
    # 启动程序
    cmd = [sys.executable, "sp.py"]
    
    try:
        print(f"[REFRESH] 启动命令: {' '.join(cmd)}")
        result = subprocess.run(cmd)
        
        if result.returncode == 0:
            print("[OK] 程序正常退出")
            return True
        else:
            print(f"[ERROR] 程序异常退出: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 启动程序失败: {e}")
        return False

def check_output_files():
    """检查输出文件"""
    print("[SEARCH] 检查输出文件...")
    
    # 查找可能的输出目录
    possible_outputs = [
        Path("simple_test_output"),
        Path("output"),
        Path.home() / "Desktop" / "1_output"
    ]
    
    for output_dir in possible_outputs:
        if output_dir.exists():
            print(f"📁 找到输出目录: {output_dir}")
            
            # 查找字幕文件
            srt_files = list(output_dir.rglob("*.srt"))
            if srt_files:
                print(f"[NOTE] 找到字幕文件: {len(srt_files)}个")
                for srt_file in srt_files:
                    check_subtitle_content(srt_file)
            
            # 查找音频文件
            audio_files = list(output_dir.rglob("*.m4a")) + list(output_dir.rglob("*.mp3"))
            if audio_files:
                print(f"[MELODY] 找到音频文件: {len(audio_files)}个")
                for audio_file in audio_files:
                    check_audio_content(audio_file)
            
            # 查找视频文件
            video_files = list(output_dir.rglob("*.mp4")) + list(output_dir.rglob("*.mov"))
            if video_files:
                print(f"[CINEMA] 找到视频文件: {len(video_files)}个")
                for video_file in video_files:
                    check_video_content(video_file)
    
    return True

def check_subtitle_content(srt_file: Path):
    """检查字幕内容"""
    print(f"[NOTE] 检查字幕文件: {srt_file}")
    
    try:
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否包含目标短语
        target_phrase = "我是一个播音员"
        if target_phrase in content:
            print(f"   [OK] 找到目标短语: '{target_phrase}'")
            
            # 显示最后几行
            lines = content.strip().split('\n')
            print("   📄 最后几行字幕:")
            for line in lines[-10:]:
                if line.strip() and not line.strip().isdigit() and '-->' not in line:
                    print(f"      {line.strip()}")
        else:
            print(f"   [ERROR] 未找到目标短语: '{target_phrase}'")
            print("   📄 字幕内容预览:")
            lines = content.strip().split('\n')
            for line in lines[-10:]:
                if line.strip() and not line.strip().isdigit() and '-->' not in line:
                    print(f"      {line.strip()}")
    
    except Exception as e:
        print(f"   [ERROR] 读取字幕文件失败: {e}")

def check_audio_content(audio_file: Path):
    """检查音频内容"""
    print(f"[MELODY] 检查音频文件: {audio_file}")
    
    try:
        # 使用ffprobe获取音频信息
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', str(audio_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            info = json.loads(result.stdout)
            
            duration = float(info['format']['duration'])
            size = int(info['format']['size'])
            
            print(f"   时长: {duration:.2f}秒")
            print(f"   大小: {size / (1024*1024):.1f} MB")
            
            if duration > 10:
                print("   [OK] 音频时长充足")
            else:
                print("   [WARN] 音频时长较短")
        else:
            print("   [ERROR] 无法获取音频信息")
    
    except Exception as e:
        print(f"   [ERROR] 检查音频文件失败: {e}")

def check_video_content(video_file: Path):
    """检查视频内容"""
    print(f"[CINEMA] 检查视频文件: {video_file}")
    
    try:
        # 使用ffprobe获取视频信息
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', str(video_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            info = json.loads(result.stdout)
            
            duration = float(info['format']['duration'])
            size = int(info['format']['size'])
            
            print(f"   时长: {duration:.2f}秒")
            print(f"   大小: {size / (1024*1024):.1f} MB")
            
            # 检查音频流
            streams = info.get('streams', [])
            audio_streams = [s for s in streams if s.get('codec_type') == 'audio']
            
            if audio_streams:
                print(f"   [OK] 包含音频流: {len(audio_streams)}个")
            else:
                print("   [ERROR] 不包含音频流")
        else:
            print("   [ERROR] 无法获取视频信息")
    
    except Exception as e:
        print(f"   [ERROR] 检查视频文件失败: {e}")

def main():
    """主函数"""
    print("[CINEMA] 简化处理测试")
    print("目标: 验证'我是一个播音员'这句话的完整处理流程")
    
    # 1. 运行简化测试
    success = run_simple_test()
    
    if success:
        print("\n[SEARCH] 程序处理完成，检查输出文件...")
        check_output_files()
        print("\n[SUCCESS] 测试完成")
        print("请检查输出文件，验证最后一句是否为'我是一个播音员'")
    else:
        print("\n[ERROR] 测试失败")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 