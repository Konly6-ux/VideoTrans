#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接测试主程序 - 模拟真实语音识别过程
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
        logging.FileHandler('direct_test.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def setup_environment():
    """设置环境"""
    print("🔧 设置测试环境...")
    
    # 设置环境变量
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # 设置ffmpeg路径
    ffmpeg_path = Path("ffmpeg")
    if ffmpeg_path.exists():
        os.environ['PATH'] = f"{ffmpeg_path.absolute()};{os.environ.get('PATH', '')}"
        print(f"✅ 设置ffmpeg路径: {ffmpeg_path.absolute()}")
    else:
        print("⚠️ ffmpeg路径不存在")
    
    print("✅ 环境设置完成")

def test_imports():
    """测试关键模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from videotrans import recognition, translator, tts
        print("✅ videotrans模块导入成功")
    except Exception as e:
        print(f"❌ videotrans模块导入失败: {e}")
        return False
    
    try:
        from videotrans.configure import config
        print("✅ config模块导入成功")
    except Exception as e:
        print(f"❌ config模块导入失败: {e}")
        return False
    
    try:
        from videotrans.process import _overall
        print("✅ process._overall模块导入成功")
    except Exception as e:
        print(f"❌ process._overall模块导入失败: {e}")
        return False
    
    try:
        from videotrans.recognition import _overall as recognition_overall
        print("✅ recognition._overall模块导入成功")
    except Exception as e:
        print(f"❌ recognition._overall模块导入失败: {e}")
        return False
    
    return True

def test_whisper_wrapper():
    """测试Whisper包装器"""
    print("🔍 测试Whisper包装器...")
    
    try:
        from videotrans.process._overall import SimpleWhisperWrapper
        import whisper
        model = whisper.load_model("tiny")
        wrapper = SimpleWhisperWrapper(model)
        print("✅ Whisper包装器创建成功")
        return wrapper
    except Exception as e:
        print(f"❌ Whisper包装器创建失败: {e}")
        return None

def test_recognition_process():
    """测试语音识别过程"""
    print("🔍 测试语音识别过程...")
    
    try:
        from videotrans.process._overall import OpenAIWhisperWrapper
        from videotrans.configure import config
        
        # 创建测试音频文件路径
        test_audio = Path("test_files/test_speech.wav")
        if not test_audio.exists():
            print(f"⚠️ 测试音频文件不存在: {test_audio}")
            return False
        
        print(f"📁 使用测试音频: {test_audio}")
        
        # 创建包装器
        from videotrans.process._overall import SimpleWhisperWrapper
        import whisper
        model = whisper.load_model("tiny")
        wrapper = SimpleWhisperWrapper(model)
        
        # 设置配置
        config.current_status = "recognizing"
        config.exit_soft = False
        
        # 开始识别测试
        print("🎯 开始语音识别测试...")
        start_time = time.time()
        
        # 设置超时
        timeout = 60  # 60秒超时
        
        def recognition_task():
            try:
                # 调用识别方法
                result = wrapper.recognize(str(test_audio))
                print(f"✅ 识别完成，结果: {type(result)}")
                if result:
                    print(f"📝 识别文本: {result}")
                return result
            except Exception as e:
                print(f"❌ 识别过程异常: {e}")
                return None
        
        # 在单独线程中运行识别
        result_thread = threading.Thread(target=recognition_task)
        result_thread.daemon = True
        result_thread.start()
        
        # 等待结果或超时
        result_thread.join(timeout)
        
        if result_thread.is_alive():
            print(f"⏰ 识别超时 ({timeout}秒)")
            return False
        
        elapsed = time.time() - start_time
        print(f"⏱️ 识别耗时: {elapsed:.2f}秒")
        
        return True
        
    except Exception as e:
        print(f"❌ 语音识别测试失败: {e}")
        traceback.print_exc()
        return False

def test_main_program_startup():
    """测试主程序启动"""
    print("🔍 测试主程序启动...")
    
    try:
        # 模拟主程序启动过程
        from PySide6.QtWidgets import QApplication
        import sys
        
        # 创建Qt应用
        app = QApplication(sys.argv)
        print("✅ Qt应用创建成功")
        
        # 测试配置加载
        from videotrans.configure import config
        print("✅ 配置加载成功")
        
        # 测试模型检测
        from sp import detect_local_models
        local_models, model_info = detect_local_models()
        print(f"📦 检测到本地模型: {len(local_models)} 个")
        
        return True
        
    except Exception as e:
        print(f"❌ 主程序启动测试失败: {e}")
        traceback.print_exc()
        return False

def test_whisper_model_loading():
    """测试Whisper模型加载"""
    print("🔍 测试Whisper模型加载...")
    
    try:
        import whisper
        
        # 测试加载小模型
        print("📦 尝试加载whisper模型...")
        start_time = time.time()
        
        model = whisper.load_model("tiny")
        
        elapsed = time.time() - start_time
        print(f"✅ 模型加载成功，耗时: {elapsed:.2f}秒")
        
        return True
        
    except Exception as e:
        print(f"❌ Whisper模型加载失败: {e}")
        return False

def test_ffmpeg_availability():
    """测试ffmpeg可用性"""
    print("🔍 测试ffmpeg可用性...")
    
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
            print("✅ ffmpeg可用")
            return True
        else:
            print(f"❌ ffmpeg不可用: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ ffmpeg测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("🚀 开始直接主程序测试")
    print("=" * 80)
    
    # 设置环境
    setup_environment()
    
    # 测试ffmpeg
    if not test_ffmpeg_availability():
        print("❌ ffmpeg测试失败，停止测试")
        return
    
    # 测试模块导入
    if not test_imports():
        print("❌ 模块导入测试失败，停止测试")
        return
    
    # 测试Whisper模型加载
    if not test_whisper_model_loading():
        print("❌ Whisper模型加载失败，停止测试")
        return
    
    # 测试主程序启动
    if not test_main_program_startup():
        print("❌ 主程序启动测试失败")
        return
    
    # 测试Whisper包装器
    wrapper = test_whisper_wrapper()
    if not wrapper:
        print("❌ Whisper包装器测试失败")
        return
    
    # 测试语音识别过程
    if not test_recognition_process():
        print("❌ 语音识别过程测试失败")
        return
    
    print("=" * 80)
    print("✅ 所有测试通过！")
    print("=" * 80)

if __name__ == "__main__":
    main() 