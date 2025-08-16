#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import tempfile
import json
import time

def test_worker_timeout():
    """测试whisper_worker.py的超时检测功能"""
    
    print("🧪 测试whisper_worker.py超时检测功能...")
    
    # 创建测试音频文件
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    # 创建临时输出文件
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tf:
        output_json = tf.name
    
    try:
        # 测试worker命令
        worker_cmd = [
            sys.executable, 'whisper_worker.py',
            '--audio', test_audio,
            '--model', 'large-v3-turbo',  # 使用大模型测试
            '--device', 'cpu',
            '--language', 'en',
            '--output', output_json,
            '--word_timestamps',
        ]
        
        print(f"[CONFIG] 执行worker命令: {' '.join(worker_cmd)}")
        
        start_time = time.time()
        
        # 执行worker，设置90秒超时
        result = subprocess.run(worker_cmd, capture_output=True, text=True, timeout=90)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️ 执行时间: {duration:.2f}秒")
        
        if result.returncode == 0:
            print("[OK] worker执行成功")
            
            # 检查输出文件
            if os.path.exists(output_json):
                with open(output_json, 'r', encoding='utf-8') as f:
                    result_data = json.load(f)
                
                print(f"📄 输出文件大小: {os.path.getsize(output_json)} bytes")
                print(f"[NOTE] 识别结果: {len(result_data.get('segments', []))} 个片段")
                
                # 检查结果格式
                if 'segments' in result_data and len(result_data['segments']) > 0:
                    first_segment = result_data['segments'][0]
                    print(f"[AIM] 第一个片段: {first_segment.get('text', 'N/A')}")
                    
                    if 'words' in first_segment:
                        print(f"[NOTE] 词级时间戳: {len(first_segment['words'])} 个词")
                    
                    return True
                else:
                    print("[WARN] 识别结果为空")
                    return False
            else:
                print("[ERROR] 输出文件不存在")
                return False
        else:
            print(f"[ERROR] worker执行失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("[TIME] worker执行超时 (90秒)")
        return False
    except Exception as e:
        print(f"[ERROR] 测试异常: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists(output_json):
            os.unlink(output_json)

def test_worker_with_small_model():
    """使用小模型测试worker"""
    
    print("\n🧪 使用小模型测试worker...")
    
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tf:
        output_json = tf.name
    
    try:
        worker_cmd = [
            sys.executable, 'whisper_worker.py',
            '--audio', test_audio,
            '--model', 'tiny',  # 使用小模型
            '--device', 'cpu',
            '--language', 'en',
            '--output', output_json,
            '--word_timestamps',
        ]
        
        print(f"[CONFIG] 执行worker命令 (tiny模型): {' '.join(worker_cmd)}")
        
        start_time = time.time()
        result = subprocess.run(worker_cmd, capture_output=True, text=True, timeout=60)
        end_time = time.time()
        
        print(f"⏱️ 执行时间: {end_time - start_time:.2f}秒")
        
        if result.returncode == 0:
            print("[OK] tiny模型测试成功")
            return True
        else:
            print(f"[ERROR] tiny模型测试失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("[TIME] tiny模型测试超时")
        return False
    except Exception as e:
        print(f"[ERROR] tiny模型测试异常: {e}")
        return False
    finally:
        if os.path.exists(output_json):
            os.unlink(output_json)

if __name__ == "__main__":
    print("[START] 开始测试whisper_worker.py超时检测功能")
    
    # 测试1: 大模型超时检测
    success1 = test_worker_timeout()
    
    # 测试2: 小模型测试
    success2 = test_worker_with_small_model()
    
    print(f"\n[STATS] 测试结果:")
    print(f"  大模型超时检测: {'[OK] 通过' if success1 else '[ERROR] 失败'}")
    print(f"  小模型测试: {'[OK] 通过' if success2 else '[ERROR] 失败'}")
    
    if success1 and success2:
        print("[SUCCESS] 所有测试通过！")
        sys.exit(0)
    else:
        print("[ERROR] 部分测试失败")
        sys.exit(1) 