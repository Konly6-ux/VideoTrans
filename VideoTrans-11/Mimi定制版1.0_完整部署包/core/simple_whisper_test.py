#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单Whisper测试
"""

import os
import sys
import time
from pathlib import Path

def test_simple_whisper():
    """简单Whisper测试"""
    print("[SEARCH] 开始简单Whisper测试...")
    
    try:
        import whisper
        
        # 设置ffmpeg路径
        ffmpeg_path = Path("ffmpeg")
        if ffmpeg_path.exists():
            os.environ['PATH'] = f"{ffmpeg_path.absolute()};{os.environ.get('PATH', '')}"
            print(f"[OK] 设置ffmpeg路径: {ffmpeg_path.absolute()}")
        
        # 加载模型
        print("[PACKAGE] 加载Whisper模型...")
        start_time = time.time()
        model = whisper.load_model("tiny")
        load_time = time.time() - start_time
        print(f"[OK] 模型加载完成，耗时: {load_time:.2f}秒")
        
        # 测试音频
        test_audio = Path("test_files/test_speech.wav")
        if test_audio.exists():
            print(f"📁 使用测试音频: {test_audio}")
            
            # 直接转录
            print("[AIM] 开始转录...")
            start_time = time.time()
            result = model.transcribe(str(test_audio), word_timestamps=True)
            transcribe_time = time.time() - start_time
            
            print(f"[OK] 转录完成，耗时: {transcribe_time:.2f}秒")
            print(f"语言: {result.get('language', 'unknown')}")
            print(f"片段数: {len(result['segments'])}")
            
            for i, segment in enumerate(result['segments']):
                print(f"\n片段 {i+1}:")
                print(f"   开始时间: {segment.get('start', 0)}")
                print(f"   结束时间: {segment.get('end', 0)}")
                print(f"   文本: '{segment.get('text', '')}'")
                print(f"   单词数: {len(segment.get('words', []))}")
                
                # 测试文本清理
                from videotrans.util.tools import cleartext
                original_text = segment.get('text', '')
                cleaned_text = cleartext(original_text, remove_start_end=False)
                print(f"   清理后文本: '{cleaned_text}'")
                print(f"   清理后长度: {len(cleaned_text)}")
                
                # 检查是否为空
                if not cleaned_text.strip():
                    print("   [WARN] 清理后文本为空！")
                else:
                    print("   [OK] 文本正常")
        else:
            print(f"[WARN] 测试音频文件不存在: {test_audio}")
        
    except Exception as e:
        print(f"[ERROR] Whisper测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_main_program_recognition():
    """测试主程序识别"""
    print("\n[SEARCH] 测试主程序识别...")
    
    try:
        # 导入主程序模块
        from videotrans.process._overall import run
        from videotrans.configure import config
        import multiprocessing
        
        # 设置参数
        raws = []
        err = {}
        detect = {'langcode': 'zh-cn'}
        model_name = "tiny"
        is_cuda = False
        detect_language = "zh"
        audio_file = "test_files/test_speech.wav"
        q = multiprocessing.Queue()
        ROOT_DIR = os.getcwd()
        TEMP_DIR = "temp"
        settings = {
            'whisper_threads': 1,
            'initial_prompt_zh': '',
            'cuda_com_type': 'int8'
        }
        defaulelang = "zh"
        
        # 创建临时目录
        Path(TEMP_DIR).mkdir(exist_ok=True)
        
        # 设置配置
        config.current_status = "recognizing"
        config.exit_soft = False
        
        print("[AIM] 开始主程序识别...")
        start_time = time.time()
        
        # 调用识别函数
        run(raws, err, detect, 
            model_name=model_name,
            is_cuda=is_cuda,
            detect_language=detect_language,
            audio_file=audio_file,
            q=q,
            ROOT_DIR=ROOT_DIR,
            TEMP_DIR=TEMP_DIR,
            settings=settings,
            defaulelang=defaulelang)
        
        elapsed = time.time() - start_time
        print(f"⏱️ 主程序识别耗时: {elapsed:.2f}秒")
        
        # 检查结果
        if err:
            print(f"[ERROR] 识别错误: {err}")
            return False
        
        print(f"[OK] 主程序识别完成，结果数量: {len(raws)}")
        
        # 分析结果
        for i, raw in enumerate(raws):
            print(f"\n[NOTE] 主程序片段 {i+1}:")
            print(f"   文本: '{raw.get('text', '')}'")
            print(f"   单词数: {len(raw.get('words', []))}")
            
            # 测试cleartext
            from videotrans.util.tools import cleartext
            original_text = raw.get('text', '')
            cleaned_text = cleartext(original_text, remove_start_end=False)
            print(f"   清理后文本: '{cleaned_text}'")
            print(f"   清理后长度: {len(cleaned_text)}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 主程序识别测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始简单Whisper测试")
    print("=" * 80)
    
    # 简单Whisper测试
    test_simple_whisper()
    
    # 主程序识别测试
    test_main_program_recognition()
    
    print("=" * 80)
    print("[OK] 测试完成")
    print("=" * 80)

if __name__ == "__main__":
    main() 