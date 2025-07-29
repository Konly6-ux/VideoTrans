#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试桌面上的"1"视频
检查"我是一个播音员"这句话的识别和配音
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
    
    # 查找包含"1"的文件夹
    for item in desktop.iterdir():
        if item.is_dir() and "1" in item.name:
            for ext in video_extensions:
                video_file = item / f"1{ext}"
                if video_file.exists():
                    return str(video_file)
    
    return None

def test_video_recognition(video_path: str):
    """测试视频识别功能"""
    print(f"[SEARCH] 测试视频识别: {video_path}")
    
    # 创建临时输出目录
    output_dir = Path("test_output_1")
    output_dir.mkdir(exist_ok=True)
    
    # 使用faster-whisper进行识别
    try:
        import faster_whisper
        
        # 加载模型
        print("[PACKAGE] 加载识别模型...")
        model = faster_whisper.WhisperModel("large-v3-turbo", device="cpu", compute_type="float32")
        
        # 提取音频
        audio_file = output_dir / "test_audio.wav"
        cmd = [
            'ffmpeg', '-y', '-i', video_path,
            '-vn', '-ac', '1', '-ar', '16000',
            str(audio_file)
        ]
        
        print("[MELODY] 提取音频...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[ERROR] 音频提取失败: {result.stderr}")
            return None
        
        # 进行识别
        print("[MICROPHONE] 开始语音识别...")
        segments, info = model.transcribe(str(audio_file), language="zh")
        
        # 收集识别结果
        recognized_text = []
        for segment in segments:
            text = segment.text.strip()
            if text:
                recognized_text.append({
                    "text": text,
                    "start": segment.start,
                    "end": segment.end
                })
                print(f"[AIM] 识别: {text} ({segment.start:.2f}s - {segment.end:.2f}s)")
        
        return recognized_text
    
    except Exception as e:
        print(f"[ERROR] 识别失败: {e}")
        return None

def check_target_phrase(recognized_text: list, target_phrase: str = "我是一个播音员"):
    """检查目标短语是否被正确识别"""
    print(f"[SEARCH] 检查目标短语: '{target_phrase}'")
    
    if not recognized_text:
        print("[ERROR] 没有识别到任何文本")
        return False
    
    # 检查完整短语
    full_text = " ".join([item["text"] for item in recognized_text])
    print(f"[NOTE] 完整识别文本: {full_text}")
    
    if target_phrase in full_text:
        print(f"[OK] 找到目标短语: '{target_phrase}'")
        return True
    
    # 检查部分匹配
    target_words = target_phrase.split()
    found_words = []
    
    for item in recognized_text:
        text = item["text"]
        for word in target_words:
            if word in text and word not in found_words:
                found_words.append(word)
                print(f"[OK] 找到关键词: '{word}' 在 '{text}'")
    
    if len(found_words) >= len(target_words) * 0.7:  # 70%匹配
        print(f"[OK] 部分匹配成功: 找到 {len(found_words)}/{len(target_words)} 个关键词")
        return True
    
    print(f"[ERROR] 未找到目标短语或匹配度不足")
    return False

def test_tts_generation():
    """测试TTS生成功能"""
    print("[SOUND] 测试TTS生成功能...")
    
    test_text = "我是一个播音员"
    
    try:
        import asyncio
        import edge_tts
        
        async def generate_tts():
            communicate = edge_tts.Communicate(test_text, "zh-CN-XiaoxiaoNeural")
            audio_file = "test_tts_output.mp3"
            await communicate.save(audio_file)
            return audio_file
        
        # 运行TTS
        audio_file = asyncio.run(generate_tts())
        
        if Path(audio_file).exists():
            print(f"[OK] TTS生成成功: {audio_file}")
            
            # 检查音频文件
            cmd = ['ffprobe', '-v', 'quiet', '-print_format', 'json', 
                   '-show_format', audio_file]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                import json
                info = json.loads(result.stdout)
                duration = float(info['format']['duration'])
                print(f"[STATS] 音频时长: {duration:.2f}秒")
                return True
            else:
                print("[ERROR] 音频文件检查失败")
                return False
        else:
            print("[ERROR] TTS生成失败")
            return False
    
    except Exception as e:
        print(f"[ERROR] TTS测试失败: {e}")
        return False

def run_comprehensive_test():
    """运行综合测试"""
    print("[START] 开始综合测试...")
    
    # 1. 查找视频文件
    video_path = find_video_file()
    if not video_path:
        print("[ERROR] 未找到桌面上的'1'视频文件")
        print("请确保桌面上有名为'1'的视频文件（如1.mp4, 1.mov等）")
        return False
    
    print(f"[OK] 找到视频文件: {video_path}")
    
    # 2. 测试视频识别
    recognized_text = test_video_recognition(video_path)
    if not recognized_text:
        print("[ERROR] 视频识别失败")
        return False
    
    # 3. 检查目标短语
    phrase_found = check_target_phrase(recognized_text)
    
    # 4. 测试TTS功能
    tts_success = test_tts_generation()
    
    # 5. 生成测试报告
    print("\n" + "="*60)
    print("[STATS] 综合测试报告")
    print("="*60)
    print(f"📹 视频文件: {video_path}")
    print(f"[MICROPHONE] 识别文本数: {len(recognized_text)}")
    print(f"[AIM] 目标短语匹配: {'[OK]' if phrase_found else '[ERROR]'}")
    print(f"[SOUND] TTS功能: {'[OK]' if tts_success else '[ERROR]'}")
    
    if phrase_found and tts_success:
        print("\n[OK] 所有测试通过，系统功能正常")
        return True
    else:
        print("\n[WARN] 部分测试失败，需要进一步检查")
        return False

def main():
    """主函数"""
    print("[CINEMA] 视频'1'测试脚本")
    print("目标: 验证'我是一个播音员'这句话的识别和配音")
    
    success = run_comprehensive_test()
    
    if success:
        print("\n[SUCCESS] 测试完成，系统功能正常")
    else:
        print("\n[ERROR] 测试失败，请检查系统配置")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 