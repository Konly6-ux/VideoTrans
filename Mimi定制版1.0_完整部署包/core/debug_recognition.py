#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细调试语音识别过程
"""

import os
import sys
import time
import logging
import traceback
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug_recognition.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def debug_recognition_process():
    """详细调试语音识别过程"""
    print("[SEARCH] 开始详细调试语音识别...")
    
    try:
        # 导入必要的模块
        from videotrans.configure import config
        from videotrans.process._overall import run
        from videotrans.util.tools import cleartext
        import multiprocessing
        
        # 创建测试音频文件路径
        test_audio = Path("test_files/test_speech.wav")
        if not test_audio.exists():
            print(f"[WARN] 测试音频文件不存在: {test_audio}")
            return False
        
        print(f"📁 使用测试音频: {test_audio}")
        
        # 设置测试参数
        raws = []
        err = {}
        detect = {'langcode': 'zh-cn'}
        model_name = "tiny"
        is_cuda = False
        detect_language = "zh"
        audio_file = str(test_audio)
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
        
        print("[AIM] 开始语音识别...")
        start_time = time.time()
        
        # 直接调用识别函数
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
        print(f"⏱️ 识别耗时: {elapsed:.2f}秒")
        
        # 检查结果
        if err:
            print(f"[ERROR] 识别错误: {err}")
            return False
        
        print(f"[OK] 识别完成，结果数量: {len(raws)}")
        
        # 详细分析结果
        for i, raw in enumerate(raws):
            print(f"\n[NOTE] 片段 {i+1}:")
            print(f"   文本: '{raw.get('text', '')}'")
            print(f"   单词数: {len(raw.get('words', []))}")
            
            # 测试cleartext函数
            original_text = raw.get('text', '')
            cleaned_text = cleartext(original_text, remove_start_end=False)
            print(f"   原始文本: '{original_text}'")
            print(f"   清理后文本: '{cleaned_text}'")
            print(f"   清理后长度: {len(cleaned_text)}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 语音识别调试失败: {e}")
        traceback.print_exc()
        return False

def test_cleartext_function():
    """测试cleartext函数"""
    print("\n[SEARCH] 测试cleartext函数...")
    
    try:
        from videotrans.util.tools import cleartext
        
        # 测试用例
        test_cases = [
            "This is a test video with speech content for verifying the video processing workflow.",
            "这就是一条视频测试语音内容用于验证视频处理工作流程。",
            "   Hello, world!   ",
            "Test with special chars: &#39; &quot; \u200b",
            "",
            "   ",
        ]
        
        for i, test_text in enumerate(test_cases):
            result = cleartext(test_text, remove_start_end=False)
            print(f"测试 {i+1}:")
            print(f"   输入: '{test_text}'")
            print(f"   输出: '{result}'")
            print(f"   长度: {len(result)}")
            print()
        
    except Exception as e:
        print(f"[ERROR] cleartext函数测试失败: {e}")
        traceback.print_exc()

def test_direct_whisper():
    """直接测试Whisper"""
    print("\n[SEARCH] 直接测试Whisper...")
    
    try:
        import whisper
        
        # 加载模型
        print("[PACKAGE] 加载Whisper模型...")
        model = whisper.load_model("tiny")
        
        # 测试音频
        test_audio = Path("test_files/test_speech.wav")
        if test_audio.exists():
            print(f"📁 使用测试音频: {test_audio}")
            
            # 直接转录
            print("[AIM] 开始直接转录...")
            result = model.transcribe(str(test_audio), word_timestamps=True)
            
            print(f"[OK] 转录完成")
            print(f"语言: {result.get('language', 'unknown')}")
            print(f"片段数: {len(result['segments'])}")
            
            for i, segment in enumerate(result['segments']):
                print(f"\n片段 {i+1}:")
                print(f"   开始时间: {segment.get('start', 0)}")
                print(f"   结束时间: {segment.get('end', 0)}")
                print(f"   文本: '{segment.get('text', '')}'")
                print(f"   单词数: {len(segment.get('words', []))}")
                
                # 测试cleartext
                from videotrans.util.tools import cleartext
                original_text = segment.get('text', '')
                cleaned_text = cleartext(original_text, remove_start_end=False)
                print(f"   清理后文本: '{cleaned_text}'")
                print(f"   清理后长度: {len(cleaned_text)}")
        else:
            print(f"[WARN] 测试音频文件不存在: {test_audio}")
        
    except Exception as e:
        print(f"[ERROR] 直接Whisper测试失败: {e}")
        traceback.print_exc()

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始详细调试语音识别")
    print("=" * 80)
    
    # 测试cleartext函数
    test_cleartext_function()
    
    # 直接测试Whisper
    test_direct_whisper()
    
    # 详细调试识别过程
    if not debug_recognition_process():
        print("[ERROR] 详细调试失败")
        return
    
    print("=" * 80)
    print("[OK] 调试完成")
    print("=" * 80)

if __name__ == "__main__":
    main() 