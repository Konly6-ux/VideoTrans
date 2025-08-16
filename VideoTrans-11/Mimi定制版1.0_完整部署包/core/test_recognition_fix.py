#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试语音识别修复
"""

import os
import sys
import time

def test_recognition_fix():
    """测试语音识别修复"""
    print("[SEARCH] 测试语音识别修复...")
    
    try:
        # 导入必要的模块
        from videotrans.process._overall import run
        from videotrans.configure import config
        import multiprocessing
        from pathlib import Path
        
        # 设置环境变量
        os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
        os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        
        if os.name == 'nt':  # Windows
            os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
            os.environ["TORCH_USE_CUDA_DSA"] = "1"
        
        # 创建测试音频文件路径
        test_audio = "test_files/test_speech.wav"
        
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频文件不存在: {test_audio}")
            return False
        
        print(f"[OK] 找到测试音频文件: {test_audio}")
        
        # 设置多进程上下文
        ctx = multiprocessing.get_context('spawn')
        
        # 创建队列和共享对象
        result_queue = ctx.Queue()
        
        with ctx.Manager() as manager:
            raws = manager.list([])
            err = manager.dict({"msg": ""})
            detect = manager.dict({"langcode": "zh"})
            
            # 测试参数
            test_params = {
                "model_name": "tiny",
                "is_cuda": False,
                "detect_language": "zh",
                "audio_file": test_audio,
                "q": result_queue,
                "settings": {
                    'beam_size': 5,
                    'best_of': 5,
                    'threshold': 0.6,
                    'min_speech_duration_ms': 250,
                    'max_speech_duration_s': 0,
                    'min_silence_duration_ms': 1000,
                    'speech_pad_ms': 400,
                    'vad': True,
                    'whisper_worker': 1,
                    'whisper_threads': 4
                },
                "defaulelang": "zh",
                "ROOT_DIR": os.getcwd(),
                "TEMP_DIR": os.path.join(os.getcwd(), "tmp"),
                "proxy": None
            }
            
            print("[START] 开始测试语音识别...")
            start_time = time.time()
            
            # 创建并启动进程
            process = ctx.Process(target=run, args=(raws, err, detect), kwargs=test_params)
            process.start()
            
            # 等待进程完成
            process.join(timeout=60)  # 60秒超时
            
            if process.is_alive():
                print("[ERROR] 测试超时，强制终止进程")
                process.terminate()
                process.join()
                return False
            
            # 检查结果
            if err['msg']:
                print(f"[ERROR] 识别失败: {err['msg']}")
                return False
            
            if len(list(raws)) < 1:
                print("[ERROR] 没有识别到任何内容")
                return False
            
            elapsed_time = time.time() - start_time
            print(f"[OK] 识别成功！耗时: {elapsed_time:.2f}秒")
            print(f"[STATS] 识别到 {len(list(raws))} 个片段")
            
            # 显示前几个结果
            for i, result in enumerate(list(raws)[:3]):
                print(f"   片段 {i+1}: {result.get('text', '')[:50]}...")
            
            return True
            
    except Exception as e:
        print(f"[ERROR] 测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("[START] 语音识别修复测试")
    print("=" * 50)
    
    success = test_recognition_fix()
    
    if success:
        print("\n[OK] 语音识别修复测试通过")
        print("[SUCCESS] 修复成功，程序可以正常使用")
    else:
        print("\n[ERROR] 语音识别修复测试失败")
        print("[WARN] 需要进一步调试")
    
    return success

if __name__ == "__main__":
    main() 