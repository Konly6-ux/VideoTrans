#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化语音识别测试 - 直接测试主程序功能
"""

import os
import sys
import time
import logging
import traceback
import threading
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('simple_test.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def setup_environment():
    """设置环境"""
    print("[CONFIG] 设置测试环境...")
    
    # 设置环境变量
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # 设置ffmpeg路径
    ffmpeg_path = Path("ffmpeg")
    if ffmpeg_path.exists():
        os.environ['PATH'] = f"{ffmpeg_path.absolute()};{os.environ.get('PATH', '')}"
        print(f"[OK] 设置ffmpeg路径: {ffmpeg_path.absolute()}")
    else:
        print("[WARN] ffmpeg路径不存在")
    
    print("[OK] 环境设置完成")

def test_direct_recognition():
    """直接测试语音识别"""
    print("[SEARCH] 开始直接语音识别测试...")
    
    try:
        # 导入必要的模块
        from videotrans.configure import config
        from videotrans.process._overall import run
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
        
        # 设置超时
        timeout = 120  # 2分钟超时
        
        def recognition_task():
            try:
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
                
                print(f"[OK] 识别完成，结果数量: {len(raws)}")
                return True
            except Exception as e:
                print(f"[ERROR] 识别过程异常: {e}")
                traceback.print_exc()
                return False
        
        # 在单独线程中运行识别
        result_thread = threading.Thread(target=recognition_task)
        result_thread.daemon = True
        result_thread.start()
        
        # 等待结果或超时
        result_thread.join(timeout)
        
        if result_thread.is_alive():
            print(f"[TIME] 识别超时 ({timeout}秒)")
            return False
        
        elapsed = time.time() - start_time
        print(f"⏱️ 识别耗时: {elapsed:.2f}秒")
        
        # 检查结果
        if err:
            print(f"[ERROR] 识别错误: {err}")
            return False
        
        if raws:
            print(f"[OK] 识别成功，获得 {len(raws)} 个片段")
            for i, raw in enumerate(raws[:3]):  # 只显示前3个
                print(f"  片段 {i+1}: {raw.get('text', '')[:50]}...")
        else:
            print("[WARN] 识别完成但无结果")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 语音识别测试失败: {e}")
        traceback.print_exc()
        return False

def test_whisper_model():
    """测试Whisper模型加载"""
    print("[SEARCH] 测试Whisper模型加载...")
    
    try:
        import whisper
        
        # 测试加载小模型
        print("[PACKAGE] 尝试加载whisper模型...")
        start_time = time.time()
        
        model = whisper.load_model("tiny")
        
        elapsed = time.time() - start_time
        print(f"[OK] 模型加载成功，耗时: {elapsed:.2f}秒")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Whisper模型加载失败: {e}")
        return False

def test_ffmpeg():
    """测试ffmpeg可用性"""
    print("[SEARCH] 测试ffmpeg可用性...")
    
    try:
        import subprocess
        
        # 测试ffmpeg命令
        result = subprocess.run(
            ["ffmpeg", "-version"], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        
        if result.returncode == 0:
            print("[OK] ffmpeg可用")
            return True
        else:
            print(f"[ERROR] ffmpeg不可用: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[ERROR] ffmpeg测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始简化语音识别测试")
    print("=" * 80)
    
    # 设置环境
    setup_environment()
    
    # 测试ffmpeg
    if not test_ffmpeg():
        print("[ERROR] ffmpeg测试失败，停止测试")
        return
    
    # 测试Whisper模型加载
    if not test_whisper_model():
        print("[ERROR] Whisper模型加载失败，停止测试")
        return
    
    # 测试直接语音识别
    if not test_direct_recognition():
        print("[ERROR] 直接语音识别测试失败")
        return
    
    print("=" * 80)
    print("[OK] 所有测试通过！")
    print("=" * 80)

if __name__ == "__main__":
    main() 