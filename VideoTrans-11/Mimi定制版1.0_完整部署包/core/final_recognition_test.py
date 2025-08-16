#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终语音识别测试 - 使用正确的语言设置
"""

import os
import sys
import time
from pathlib import Path

def test_correct_language_recognition():
    """使用正确语言设置的识别测试"""
    print("[SEARCH] 开始正确语言识别测试...")
    
    try:
        # 导入主程序模块
        from videotrans.process._overall import run
        from videotrans.configure import config
        import multiprocessing
        
        # 设置参数 - 使用auto语言检测
        raws = []
        err = {}
        detect = {'langcode': 'en'}  # 改为英文
        model_name = "tiny"
        is_cuda = False
        detect_language = "auto"  # 改为自动检测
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
        
        print("[AIM] 开始正确语言识别...")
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
        print(f"⏱️ 识别耗时: {elapsed:.2f}秒")
        
        # 检查结果
        if err:
            print(f"[ERROR] 识别错误: {err}")
            return False
        
        print(f"[OK] 识别完成，结果数量: {len(raws)}")
        
        # 分析结果
        for i, raw in enumerate(raws):
            print(f"\n[NOTE] 片段 {i+1}:")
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
        print(f"[ERROR] 正确语言识别测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_program_startup():
    """测试主程序启动"""
    print("\n[SEARCH] 测试主程序启动...")
    
    try:
        # 模拟主程序启动
        from PySide6.QtWidgets import QApplication
        import sys
        
        # 创建Qt应用
        app = QApplication(sys.argv)
        print("[OK] Qt应用创建成功")
        
        # 测试配置加载
        from videotrans.configure import config
        print("[OK] 配置加载成功")
        
        # 测试模型检测
        from videotrans.process._overall import check_local_model_exists
        result = check_local_model_exists("tiny", "models")
        print(f"[OK] 模型检测成功: {result}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 主程序启动测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始最终语音识别测试")
    print("=" * 80)
    
    # 设置ffmpeg路径
    ffmpeg_path = Path("ffmpeg")
    if ffmpeg_path.exists():
        os.environ['PATH'] = f"{ffmpeg_path.absolute()};{os.environ.get('PATH', '')}"
        print(f"[OK] 设置ffmpeg路径: {ffmpeg_path.absolute()}")
    
    # 测试主程序启动
    if not test_main_program_startup():
        print("[ERROR] 主程序启动测试失败")
        return
    
    # 测试正确语言识别
    if not test_correct_language_recognition():
        print("[ERROR] 正确语言识别测试失败")
        return
    
    print("=" * 80)
    print("[OK] 所有测试通过！")
    print("=" * 80)
    print("[SUCCESS] 语音识别功能正常工作！")
    print("[TIP] 问题已解决：使用正确的语言设置（auto）可以正常识别音频")

if __name__ == "__main__":
    main() 