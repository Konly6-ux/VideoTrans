#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
VideoTrans 处理功能测试脚本
用于验证核心处理模块是否正常工作
"""

import sys
import os
import traceback
from pathlib import Path

# 添加VideoTrans路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_module_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from videotrans.configure import config
        print("✅ config模块导入成功")
    except ImportError as e:
        print(f"❌ config模块导入失败: {e}")
        return False
    
    try:
        from videotrans.task.trans_create import TransCreate
        print("✅ TransCreate模块导入成功")
    except ImportError as e:
        print(f"❌ TransCreate模块导入失败: {e}")
        return False
    
    try:
        from videotrans.task.job import start_thread
        print("✅ job模块导入成功")
    except ImportError as e:
        print(f"❌ job模块导入失败: {e}")
        return False
    
    try:
        from videotrans.util import tools
        print("✅ tools模块导入成功")
    except ImportError as e:
        print(f"❌ tools模块导入失败: {e}")
        return False
    
    try:
        from videotrans import recognition, translator, tts
        print("✅ 模型模块导入成功")
    except ImportError as e:
        print(f"❌ 模型模块导入失败: {e}")
        return False
    
    return True

def test_cuda_environment():
    """测试CUDA环境"""
    print("\n⚡ 测试CUDA环境...")
    
    try:
        import torch
        print(f"✅ PyTorch版本: {torch.__version__}")
        
        if torch.cuda.is_available():
            print(f"✅ CUDA可用，版本: {torch.version.cuda}")
            print(f"✅ GPU数量: {torch.cuda.device_count()}")
            
            # 简单的CUDA测试
            device = torch.device('cuda:0')
            test_tensor = torch.randn(5, 5, device=device)
            result = torch.matmul(test_tensor, test_tensor)
            print("✅ CUDA计算测试成功")
            
            # 清理
            del test_tensor, result
            torch.cuda.empty_cache()
            
            return True
        else:
            print("⚠️ CUDA不可用")
            return False
            
    except Exception as e:
        print(f"❌ CUDA测试失败: {e}")
        return False

def test_ffmpeg():
    """测试FFmpeg"""
    print("\n🎬 测试FFmpeg...")
    
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg可用: {version_line}")
            return True
        else:
            print(f"❌ FFmpeg测试失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ FFmpeg测试超时")
        return False
    except FileNotFoundError:
        print("❌ FFmpeg未找到")
        return False
    except Exception as e:
        print(f"❌ FFmpeg测试异常: {e}")
        return False

def test_basic_config():
    """测试基础配置"""
    print("\n⚙️ 测试基础配置...")
    
    try:
        from videotrans.configure import config
        
        # 测试配置初始化
        print(f"✅ 配置ROOT_DIR: {getattr(config, 'ROOT_DIR', 'None')}")
        print(f"✅ 配置TEMP_DIR: {getattr(config, 'TEMP_DIR', 'None')}")
        print(f"✅ 配置FFMPEG_BIN: {getattr(config, 'FFMPEG_BIN', 'None')}")
        
        # 测试队列初始化
        if hasattr(config, 'prepare_queue'):
            print(f"✅ 准备队列存在，长度: {len(config.prepare_queue)}")
        else:
            print("⚠️ 准备队列不存在")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def create_test_task_config():
    """创建测试任务配置"""
    print("\n📋 创建测试任务配置...")
    
    try:
        # 模拟配置
        test_config = {
            'source_language': '中文简',
            'target_language': '英语',
            'source_language_code': 'zh-cn',
            'target_language_code': 'en',
            'model_name': 'large-v3-turbo',
            'translate_type': 0,  # Google翻译
            'tts_type': 0,        # Edge-TTS
            'voice_role': 'en-US-AriaNeural',
            'voice_rate': '+20%',
            'pitch': '+0Hz',
            'volume': '+0%',
            'voice_autorate': True,
            'video_autorate': True,
            'auto_align': True,
            'audio_rate_param': 1.2,
            'video_rate_param': 1.8,
            'preserve_breath': True,
            'voice_silence': 200,
            'min_silence_duration_ms': 200,
            'speech_pad_ms': 200,
            'remove_silence': False,
            'target_dir': str(Path.cwd() / 'test_output'),
            'clear_cache': True,
            'only_video': False,
            'remove_noise': False,
            'cuda': False,  # 先用CPU测试
            'device': 'cpu',
            'compute_type': 'float32',
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'app_mode': 'biaozhun',
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_quality': 'original',
            'audio_quality': 'high',
            'bitrate_mode': 'auto',
            'uvr5_fallback': True,
            'force_split': False,
            'cuda_decode': False,
            'video_codec': 264,
            'ffmpeg_cmd': '',
            'video_quality': 23,
            'video_bitrate': '2000k',
        }
        
        print("✅ 测试配置创建成功")
        print(f"   源语言: {test_config['source_language']}")
        print(f"   目标语言: {test_config['target_language']}")
        print(f"   气口模式: {'有气口' if test_config['preserve_breath'] else '无气口'}")
        print(f"   设备: {test_config['device']}")
        
        return test_config
        
    except Exception as e:
        print(f"❌ 配置创建失败: {e}")
        return None

def run_all_tests():
    """运行所有测试"""
    print("🧪 VideoTrans 处理功能测试开始")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 5
    
    # 1. 模块导入测试
    if test_module_imports():
        tests_passed += 1
    
    # 2. CUDA环境测试
    if test_cuda_environment():
        tests_passed += 1
    
    # 3. FFmpeg测试
    if test_ffmpeg():
        tests_passed += 1
    
    # 4. 基础配置测试
    if test_basic_config():
        tests_passed += 1
    
    # 5. 任务配置测试
    if create_test_task_config():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"🎯 测试完成: {tests_passed}/{total_tests} 通过")
    
    if tests_passed == total_tests:
        print("✅ 所有核心功能测试通过！")
        return True
    else:
        print(f"❌ {total_tests - tests_passed} 个测试失败")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        
        if success:
            print("\n🚀 核心功能正常，可以进行视频处理测试")
        else:
            print("\n⚠️ 部分功能异常，需要修复后再进行视频处理")
            
        input("\n按回车键继续...")
        
    except Exception as e:
        print(f"\n💥 测试脚本异常: {e}")
        print(f"详细错误:\n{traceback.format_exc()}")
        input("\n按回车键继续...") 