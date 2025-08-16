#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别超时测试脚本
检测识别时长，超过1分30秒认为卡住
"""

import sys
import os
import time
import threading
import signal
import subprocess
import tempfile
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TimeoutError(Exception):
    """超时异常"""
    pass

def timeout_handler(signum, frame):
    """超时处理函数"""
    raise TimeoutError("操作超时")

def create_test_video():
    """创建测试视频文件"""
    print("[CINEMA] 创建测试视频...")
    
    # 检查是否已有测试视频
    test_video = "test_files/test_recognition_video.mp4"
    if os.path.exists(test_video):
        print(f"[OK] 测试视频已存在: {test_video}")
        return test_video
    
    # 创建测试音频
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频不存在: {test_audio}")
        return None
    
    # 使用ffmpeg创建测试视频
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "testsrc=duration=30:size=640x480:rate=30",
            "-i", test_audio,
            "-c:v", "libx264", "-c:a", "aac",
            "-shortest",
            test_video
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print(f"[OK] 测试视频创建成功: {test_video}")
            return test_video
        else:
            print(f"[ERROR] 测试视频创建失败: {result.stderr}")
            return None
    except Exception as e:
        print(f"[ERROR] 创建测试视频异常: {e}")
        return None

def test_recognition_with_timeout(model_name="base", timeout_seconds=90):
    """带超时的语音识别测试"""
    print(f"🧪 测试语音识别 (模型: {model_name}, 超时: {timeout_seconds}秒)")
    
    # 创建测试视频
    test_video = create_test_video()
    if not test_video:
        print("[ERROR] 无法创建测试视频")
        return False
    
    # 提取音频
    temp_audio = tempfile.mktemp(suffix=".wav")
    try:
        cmd = [
            "ffmpeg", "-y",
            "-i", test_video,
            "-vn", "-ac", "1", "-ar", "16000",
            temp_audio
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"[ERROR] 音频提取失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"[ERROR] 音频提取异常: {e}")
        return False
    
    # 测试识别
    def recognition_task():
        """识别任务"""
        try:
            from videotrans.process._overall import run
            import multiprocessing
            
            # 设置测试参数
            raws = []
            err = {'msg': ''}
            detect = {'langcode': 'en'}
            q = multiprocessing.Queue()
            
            test_params = {
                'model_name': model_name,
                'is_cuda': False,
                'detect_language': 'en',
                'audio_file': temp_audio,
                'ROOT_DIR': os.getcwd(),
                'TEMP_DIR': tempfile.gettempdir(),
                'settings': {
                    'whisper_threads': 1,
                    'whisper_worker': 1,
                    'beam_size': 5,
                    'best_of': 5,
                    'vad': True,
                    'threshold': 0.6,
                    'min_speech_duration_ms': 250,
                    'max_speech_duration_s': 0,
                    'min_silence_duration_ms': 100,
                    'speech_pad_ms': 400,
                    'cuda_com_type': 'int8'
                },
                'defaulelang': 'en'
            }
            
            print(f"[START] 开始识别测试 (模型: {model_name})...")
            start_time = time.time()
            
            # 运行语音识别
            run(raws, err, detect, q=q, **test_params)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"⏱️ 识别完成，耗时: {processing_time:.2f}秒")
            print(f"[NOTE] 错误信息: {err['msg']}")
            print(f"[NOTE] 识别结果数量: {len(raws)}")
            
            if raws:
                print(f"[OK] 成功识别 {len(raws)} 个片段")
                for i, raw in enumerate(raws[:3]):
                    print(f"[NOTE] 片段 {i+1}: {raw['text'][:50]}...")
                return True
            else:
                print("[ERROR] 没有识别结果")
                return False
                
        except Exception as e:
            print(f"[ERROR] 识别任务异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # 设置超时
    result = [False]
    exception = [None]
    
    def run_with_timeout():
        try:
            result[0] = recognition_task()
        except Exception as e:
            exception[0] = e
    
    # 启动线程
    thread = threading.Thread(target=run_with_timeout)
    thread.daemon = True
    thread.start()
    
    # 等待完成或超时
    thread.join(timeout_seconds)
    
    if thread.is_alive():
        print(f"[TIME] 识别超时 ({timeout_seconds}秒)，认为程序卡住")
        return False
    
    if exception[0]:
        print(f"[ERROR] 识别异常: {exception[0]}")
        return False
    
    return result[0]

def test_direct_whisper_timeout(model_name="base", timeout_seconds=90):
    """直接测试OpenAI Whisper超时"""
    print(f"🧪 直接测试OpenAI Whisper (模型: {model_name}, 超时: {timeout_seconds}秒)")
    
    # 创建测试音频
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频不存在: {test_audio}")
        return False
    
    def whisper_task():
        try:
            import whisper
            
            print(f"[REFRESH] 加载OpenAI Whisper模型: {model_name}")
            model = whisper.load_model(model_name)
            
            print("[REFRESH] 开始转录...")
            start_time = time.time()
            
            result = model.transcribe(
                test_audio,
                language='en',
                word_timestamps=True,
                temperature=0.0
            )
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"[OK] 转录完成，耗时: {processing_time:.2f}秒")
            print(f"[NOTE] 获得 {len(result['segments'])} 个片段")
            
            if result['segments']:
                first_segment = result['segments'][0]
                print(f"[NOTE] 第一个片段: {first_segment['text'][:50]}...")
                return True
            else:
                print("[ERROR] 没有识别结果")
                return False
                
        except Exception as e:
            print(f"[ERROR] Whisper任务异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # 设置超时
    result = [False]
    exception = [None]
    
    def run_with_timeout():
        try:
            result[0] = whisper_task()
        except Exception as e:
            exception[0] = e
    
    # 启动线程
    thread = threading.Thread(target=run_with_timeout)
    thread.daemon = True
    thread.start()
    
    # 等待完成或超时
    thread.join(timeout_seconds)
    
    if thread.is_alive():
        print(f"[TIME] Whisper超时 ({timeout_seconds}秒)，认为程序卡住")
        return False
    
    if exception[0]:
        print(f"[ERROR] Whisper异常: {exception[0]}")
        return False
    
    return result[0]

def optimize_wrapper():
    """优化包装器"""
    print("[CONFIG] 优化语音识别包装器...")
    
    try:
        # 读取当前包装器代码
        wrapper_file = "videotrans/process/_overall.py"
        with open(wrapper_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找并优化包装器
        if "class SimpleWhisperWrapper" in content:
            print("[OK] 找到包装器，开始优化...")
            
            # 创建优化版本
            optimized_wrapper = '''                        class SimpleWhisperWrapper:
                            def __init__(self, model):
                                self.model = model
                                print(f"[CONFIG] 优化版包装器初始化完成")
                            
                            def transcribe(self, audio_file, **kwargs):
                                print(f"[CONFIG] 优化版包装器开始处理...")
                                
                                # 只传递OpenAI Whisper支持的参数
                                whisper_kwargs = {}
                                supported_params = ['language', 'initial_prompt', 'word_timestamps', 'temperature']
                                
                                for param in supported_params:
                                    if param in kwargs:
                                        whisper_kwargs[param] = kwargs[param]
                                
                                # 设置默认值
                                if 'word_timestamps' not in whisper_kwargs:
                                    whisper_kwargs['word_timestamps'] = True
                                if 'temperature' not in whisper_kwargs:
                                    whisper_kwargs['temperature'] = 0.0
                                
                                print(f"[CONFIG] 传递给Whisper的参数: {whisper_kwargs}")
                                
                                # 添加超时保护
                                import signal
                                def timeout_handler(signum, frame):
                                    raise TimeoutError("Whisper处理超时")
                                
                                # 设置60秒超时
                                signal.signal(signal.SIGALRM, timeout_handler)
                                signal.alarm(60)
                                
                                try:
                                    result = self.model.transcribe(audio_file, **whisper_kwargs)
                                    signal.alarm(0)  # 取消超时
                                    
                                    print(f"[CONFIG] Whisper返回 {len(result['segments'])} 个片段")
                                    
                                    # 简化结果处理
                                    segments = []
                                    for segment in result['segments']:
                                        words = []
                                        if 'words' in segment and segment['words']:
                                            for word_info in segment['words']:
                                                words.append({
                                                    'start': word_info.get('start', 0),
                                                    'end': word_info.get('end', 0),
                                                    'word': word_info.get('word', '')
                                                })
                                        
                                        segments.append({
                                            'start': segment['start'],
                                            'end': segment['end'],
                                            'text': segment['text'],
                                            'words': words
                                        })
                                    
                                    info = {
                                        'language': result.get('language', 'unknown')
                                    }
                                    
                                    print(f"[CONFIG] 优化版包装器处理完成")
                                    return segments, info
                                    
                                except TimeoutError:
                                    signal.alarm(0)
                                    print("[TIME] Whisper处理超时")
                                    raise
                                except Exception as e:
                                    signal.alarm(0)
                                    print(f"[ERROR] Whisper处理异常: {e}")
                                    raise'''
            
            # 替换包装器
            import re
            pattern = r'class SimpleWhisperWrapper:.*?return segments, info'
            replacement = optimized_wrapper
            
            # 使用更精确的替换
            new_content = re.sub(
                r'class SimpleWhisperWrapper:.*?return segments, info',
                optimized_wrapper,
                content,
                flags=re.DOTALL
            )
            
            # 写回文件
            with open(wrapper_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print("[OK] 包装器优化完成")
            return True
            
        else:
            print("[ERROR] 未找到包装器")
            return False
            
    except Exception as e:
        print(f"[ERROR] 优化包装器失败: {e}")
        return False

def main():
    """主测试函数"""
    print("[CONFIG] 语音识别超时测试")
    print("=" * 50)
    
    # 测试模型列表
    models = ["tiny", "base", "medium"]
    
    for model in models:
        print(f"\n🧪 测试模型: {model}")
        print("-" * 30)
        
        # 测试直接Whisper
        print("[NOTE] 测试直接OpenAI Whisper...")
        if test_direct_whisper_timeout(model, 90):
            print("[OK] 直接Whisper测试通过")
        else:
            print("[ERROR] 直接Whisper测试失败")
        
        # 测试包装器
        print("[NOTE] 测试包装器...")
        if test_recognition_with_timeout(model, 90):
            print("[OK] 包装器测试通过")
        else:
            print("[ERROR] 包装器测试失败，需要优化")
            
            # 优化包装器
            if optimize_wrapper():
                print("[REFRESH] 重新测试优化后的包装器...")
                if test_recognition_with_timeout(model, 90):
                    print("[OK] 优化后包装器测试通过")
                else:
                    print("[ERROR] 优化后包装器仍然失败")
    
    print("\n[STATS] 测试总结:")
    print("[OK] 如果所有测试通过，说明语音识别已优化")
    print("[ERROR] 如果仍有超时，需要进一步优化包装器")

if __name__ == "__main__":
    main() 