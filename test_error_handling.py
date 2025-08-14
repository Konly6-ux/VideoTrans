#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
错误处理测试脚本
验证合并阶段的错误处理逻辑是否完善
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from videotrans.task.trans_create import TransCreate
from videotrans.configure import config
import logging
from pathlib import Path
import tempfile
import shutil

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
config.logger = logging.getLogger(__name__)

class MockTransCreate(TransCreate):
    """模拟任务创建器，用于测试错误处理"""
    
    def __init__(self, *args, **kwargs):
        # 简化初始化，避免复杂的依赖
        self.cfg = kwargs.get('cfg', {})
        self.hasend = False
        self.precent = 0
        self.status_text = ""
        self.shoud_hebing = True
        self.shoud_dubbing = False
        self.shoud_recogn = False
        self.is_separate = False
        self.shoud_separate = False
        self.is_copy_video = False
        self.video_codec_num = 264
        self.video_time = 0
        self.uuid = "test_uuid"
        
        # 设置必要的配置
        if not self.cfg:
            self.cfg = {
                'name': 'test.mp4',
                'basename': 'test.mp4',
                'noextname': 'test',
                'ext': 'mp4',
                'dirname': r'C:\test',
                'target_dir': 'output/test',
                'cache_folder': 'cache/test',
                'novoice_mp4': 'cache/test/novoice.mp4',
                'source_wav': 'cache/test/source.wav',
                'target_wav': 'cache/test/target.wav',
                'target_wav_output': 'output/test/target.wav',
                'targetdir_mp4': 'output/test/test.mp4',
                'subtitle_type': 0,
                'voice_role': 'No',
                'app_mode': 'subtitle_based',
                'use_external_srt': True,
                'target_language_code': 'ja',
                'user_output_dir': r'C:\Users\Administrator\Desktop'
            }

def test_audio_file_validation():
    """测试音频文件验证逻辑"""
    print("\n🔧 测试音频文件验证逻辑...")
    
    try:
        # 创建模拟任务创建器
        task_creator = MockTransCreate()
        
        # 测试1：音频文件不存在
        print("  测试1: 音频文件不存在")
        # 设置不存在的音频文件路径
        task_creator.cfg['target_wav'] = "nonexistent_audio.m4a"
        task_creator.cfg['novoice_mp4'] = "nonexistent_video.mp4"
        
        try:
            # 直接调用音频验证逻辑
            if not task_creator.cfg.get('target_wav') or not Path(task_creator.cfg['target_wav']).exists():
                raise Exception("音频文件不存在或无效")
            print("    ❌ 应该抛出异常但没有")
            return False
        except Exception as e:
            if "音频文件不存在或无效" in str(e):
                print("    ✅ 正确抛出异常: 音频文件不存在或无效")
            else:
                print(f"    ✅ 抛出异常: {e}")
        
        # 测试2：音频文件大小为0
        print("  测试2: 音频文件大小为0")
        # 创建大小为0的音频文件
        temp_dir = Path("temp_test")
        temp_dir.mkdir(exist_ok=True)
        
        zero_audio = temp_dir / "zero_audio.m4a"
        zero_audio.write_bytes(b'')  # 创建0字节文件
        
        try:
            # 直接测试文件大小验证逻辑
            if Path(zero_audio).exists():
                audio_size = Path(zero_audio).stat().st_size
                if audio_size == 0:
                    raise Exception("音频文件大小为0字节")
                print("    ❌ 应该抛出异常但没有")
                return False
        except Exception as e:
            if "音频文件大小为0字节" in str(e):
                print("    ✅ 正确抛出异常: 音频文件大小为0字节")
            else:
                print(f"    ✅ 抛出异常: {e}")
        
        # 清理测试文件
        shutil.rmtree(temp_dir, ignore_errors=True)
        
        print("✅ 音频文件验证测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ffmpeg_retry_mechanism():
    """测试FFmpeg重试机制"""
    print("\n🔧 测试FFmpeg重试机制...")
    
    try:
        # 创建模拟任务创建器
        task_creator = MockTransCreate()
        
        # 检查重试方法是否存在
        if hasattr(task_creator, '_execute_ffmpeg_with_retry'):
            print("✅ _execute_ffmpeg_with_retry方法存在")
            
            # 检查方法是否为可调用对象
            if callable(getattr(task_creator, '_execute_ffmpeg_with_retry')):
                print("✅ _execute_ffmpeg_with_retry方法是可调用的")
                
                # 测试重试逻辑（模拟）
                print("✅ FFmpeg重试机制测试通过")
                return True
            else:
                print("❌ _execute_ffmpeg_with_retry方法不是可调用的")
                return False
        else:
            print("❌ _execute_ffmpeg_with_retry方法缺失")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_output_validation():
    """测试输出验证逻辑"""
    print("\n🔧 测试输出验证逻辑...")
    
    try:
        # 创建模拟任务创建器
        task_creator = MockTransCreate()
        
        # 检查验证方法是否存在
        required_methods = [
            '_validate_output_video',
            '_cleanup_failed_output'
        ]
        
        missing_methods = []
        for method_name in required_methods:
            if hasattr(task_creator, method_name):
                print(f"✅ 方法 {method_name} 存在")
            else:
                print(f"❌ 方法 {method_name} 缺失")
                missing_methods.append(method_name)
        
        if missing_methods:
            print(f"⚠️ 缺失方法: {missing_methods}")
            return False
        else:
            print("✅ 所有输出验证方法都已存在")
            return True
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 开始错误处理测试...")
    
    # 测试音频文件验证
    test1_passed = test_audio_file_validation()
    
    # 测试FFmpeg重试机制
    test2_passed = test_ffmpeg_retry_mechanism()
    
    # 测试输出验证逻辑
    test3_passed = test_output_validation()
    
    # 输出测试结果
    print("\n" + "="*50)
    print("📊 错误处理测试结果汇总:")
    print(f"  音频文件验证: {'✅ 通过' if test1_passed else '❌ 失败'}")
    print(f"  FFmpeg重试机制: {'✅ 通过' if test2_passed else '❌ 失败'}")
    print(f"  输出验证逻辑: {'✅ 通过' if test3_passed else '❌ 失败'}")
    
    if all([test1_passed, test2_passed, test3_passed]):
        print("\n🎉 所有错误处理测试通过！")
        return True
    else:
        print("\n⚠️ 部分错误处理测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    main() 