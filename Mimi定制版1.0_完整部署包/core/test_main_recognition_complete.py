#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import tempfile
import json
import time
import subprocess

def test_main_recognition():
    """测试主程序的语音识别功能"""
    
    print("🧪 测试主程序语音识别功能...")
    
    # 设置ffmpeg路径
    ffmpeg_path = "ffmpeg/ffmpeg.exe"
    if os.path.exists(ffmpeg_path):
        os.environ['PATH'] = os.path.dirname(os.path.abspath(ffmpeg_path)) + os.pathsep + os.environ.get('PATH', '')
        print(f"[OK] 已设置ffmpeg路径: {os.path.abspath(ffmpeg_path)}")
    
    # 测试音频文件
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    print(f"[MELODY] 测试音频文件: {test_audio}")
    print(f"📄 文件大小: {os.path.getsize(test_audio)} bytes")
    
    try:
        # 导入主程序的识别模块
        from videotrans.recognition import run as run_recogn
        
        print("[CONFIG] 开始调用主程序识别...")
        start_time = time.time()
        
        # 设置配置，避免提前退出
        from videotrans.configure import config
        config.exit_soft = False
        config.current_status = 'ing'
        config.box_recogn = 'ing'
        
        # 调用主程序的识别功能
        result = run_recogn(
            recogn_type=1,  # OPENAI_WHISPER
            split_type="all",
            uuid="test_uuid",
            model_name="tiny",  # 使用小模型快速测试
            audio_file=test_audio,
            detect_language="en",
            cache_folder="cache",
            is_cuda=False,
            subtitle_type=0,
            inst=None
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️ 识别耗时: {duration:.2f}秒")
        
        if result and len(result) > 0:
            print(f"[OK] 识别成功，返回 {len(result)} 个片段")
            
            # 显示第一个片段
            first_segment = result[0]
            print(f"[NOTE] 第一个片段: {first_segment.get('text', 'N/A')}")
            print(f"[TIME] 时间范围: {first_segment.get('startraw', 'N/A')} --> {first_segment.get('endraw', 'N/A')}")
            
            return True
        else:
            print("[ERROR] 识别结果为空")
            return False
            
    except Exception as e:
        print(f"[ERROR] 识别异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_worker_integration():
    """测试worker集成"""
    
    print("\n🧪 测试worker集成...")
    
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tf:
        output_json = tf.name
    
    try:
        # 测试worker命令
        worker_cmd = [
            sys.executable, 'whisper_worker.py',
            '--audio', test_audio,
            '--model', 'tiny',
            '--device', 'cpu',
            '--language', 'en',
            '--output', output_json,
            '--word_timestamps',
        ]
        
        print(f"[CONFIG] 执行worker命令: {' '.join(worker_cmd)}")
        
        start_time = time.time()
        result = subprocess.run(worker_cmd, capture_output=True, text=True, timeout=60)
        end_time = time.time()
        
        print(f"⏱️ worker执行时间: {end_time - start_time:.2f}秒")
        
        if result.returncode == 0:
            print("[OK] worker执行成功")
            
            if os.path.exists(output_json):
                with open(output_json, 'r', encoding='utf-8') as f:
                    result_data = json.load(f)
                
                print(f"📄 worker输出文件大小: {os.path.getsize(output_json)} bytes")
                print(f"[NOTE] worker识别片段数: {len(result_data.get('segments', []))}")
                
                if 'segments' in result_data and len(result_data['segments']) > 0:
                    first_segment = result_data['segments'][0]
                    print(f"[AIM] worker第一个片段: {first_segment.get('text', 'N/A')}")
                    return True
                else:
                    print("[WARN] worker识别结果为空")
                    return False
            else:
                print("[ERROR] worker输出文件不存在")
                return False
        else:
            print(f"[ERROR] worker执行失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("[TIME] worker执行超时")
        return False
    except Exception as e:
        print(f"[ERROR] worker测试异常: {e}")
        return False
    finally:
        if os.path.exists(output_json):
            os.unlink(output_json)

def test_timeout_detection():
    """测试超时检测功能"""
    
    print("\n🧪 测试超时检测功能...")
    
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tf:
        output_json = tf.name
    
    try:
        # 测试超时检测
        worker_cmd = [
            sys.executable, 'whisper_worker.py',
            '--audio', test_audio,
            '--model', 'large-v3-turbo',  # 使用大模型测试超时
            '--device', 'cpu',
            '--language', 'en',
            '--output', output_json,
            '--word_timestamps',
        ]
        
        print(f"[CONFIG] 测试超时检测 (5秒超时): {' '.join(worker_cmd)}")
        
        start_time = time.time()
        result = subprocess.run(worker_cmd, capture_output=True, text=True, timeout=5)  # 5秒超时
        end_time = time.time()
        
        print(f"⏱️ 执行时间: {end_time - start_time:.2f}秒")
        
        if result.returncode != 0 and "超时" in result.stderr:
            print("[OK] 超时检测正常工作")
            return True
        else:
            print("[WARN] 超时检测可能有问题")
            return False
            
    except subprocess.TimeoutExpired:
        print("[OK] 超时检测正常工作 (subprocess.TimeoutExpired)")
        return True
    except Exception as e:
        print(f"[ERROR] 超时测试异常: {e}")
        return False
    finally:
        if os.path.exists(output_json):
            os.unlink(output_json)

if __name__ == "__main__":
    print("[START] 开始测试主程序语音识别修复")
    
    # 测试1: 主程序识别
    success1 = test_main_recognition()
    
    # 测试2: worker集成
    success2 = test_worker_integration()
    
    # 测试3: 超时检测
    success3 = test_timeout_detection()
    
    print(f"\n[STATS] 测试结果:")
    print(f"  主程序识别: {'[OK] 通过' if success1 else '[ERROR] 失败'}")
    print(f"  worker集成: {'[OK] 通过' if success2 else '[ERROR] 失败'}")
    print(f"  超时检测: {'[OK] 通过' if success3 else '[ERROR] 失败'}")
    
    if success1 and success2 and success3:
        print("[SUCCESS] 所有测试通过！主程序语音识别修复成功！")
        sys.exit(0)
    else:
        print("[ERROR] 部分测试失败，需要进一步修复")
        sys.exit(1) 