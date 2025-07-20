#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
程序启动测试脚本
"""

import sys
import os
import traceback
from pathlib import Path

def test_program_startup():
    """测试程序启动"""
    print("🚀 测试程序启动...")
    
    try:
        # 导入主程序模块
        import sp
        
        print("✅ sp.py 模块导入成功")
        
        # 检查是否有主窗口类
        if hasattr(sp, 'EnhancedMainWindow'):
            print("✅ EnhancedMainWindow 类存在")
        else:
            print("⚠️ EnhancedMainWindow 类不存在")
        
        # 检查是否有处理线程类
        if hasattr(sp, 'MultiTaskProcessingThread'):
            print("✅ MultiTaskProcessingThread 类存在")
        else:
            print("⚠️ MultiTaskProcessingThread 类不存在")
        
        return True
        
    except Exception as e:
        print(f"❌ 程序启动测试失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def test_processing_thread():
    """测试处理线程"""
    print("\n🔍 测试处理线程...")
    
    try:
        from sp import MultiTaskProcessingThread
        
        # 创建测试任务
        test_tasks = [{
            'name': 'test_task',
            'video_path': 'C:/test/video.mp4',
            'subtitle_path': 'C:/test/subtitle.srt'
        }]
        
        # 创建测试设置
        test_settings = {
            'source_language': '中文简',
            'target_language': '英语',
            'voice_role': 'en-US-AriaNeural',
            'tts_model': 'Edge-TTS',
            'voice_interval_text': '200毫秒',
            'voice_speed_text': '1.2倍速(推荐默认)',
            'cuda_settings': {
                'use_cuda': False,
                'device': 'cpu',
                'compute_type': 'float32'
            }
        }
        
        # 创建处理线程（不启动）
        thread = MultiTaskProcessingThread(test_tasks, 'C:/test/output', test_settings)
        
        print("✅ MultiTaskProcessingThread 实例化成功")
        print(f"📊 任务数量: {len(thread.tasks)}")
        print(f"📊 输出目录: {thread.output_dir}")
        
        return True
        
    except Exception as e:
        print(f"❌ 处理线程测试失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def test_task_config_creation():
    """测试任务配置创建"""
    print("\n🔍 测试任务配置创建...")
    
    try:
        from sp import MultiTaskProcessingThread
        
        # 创建处理线程实例
        test_tasks = [{
            'name': 'test_task',
            'video_path': 'C:/test/video.mp4',
            'subtitle_path': 'C:/test/subtitle.srt'
        }]
        
        test_settings = {
            'source_language': '中文简',
            'target_language': '英语',
            'voice_role': 'en-US-AriaNeural',
            'tts_model': 'Edge-TTS',
            'voice_interval_text': '200毫秒',
            'voice_speed_text': '1.2倍速(推荐默认)',
            'cuda_settings': {
                'use_cuda': False,
                'device': 'cpu',
                'compute_type': 'float32'
            }
        }
        
        thread = MultiTaskProcessingThread(test_tasks, 'C:/test/output', test_settings)
        
        # 测试配置创建方法
        test_video_path = "C:/test/video.mp4"
        test_subtitle_path = "C:/test/subtitle.srt"
        test_output_path = Path("C:/test/output")
        
        config = thread._create_task_config(test_video_path, test_subtitle_path, test_output_path, test_settings)
        
        print("✅ 任务配置创建成功")
        print(f"📊 配置包含 {len(config)} 个参数")
        
        # 检查关键参数
        key_params = ['voice_autorate', 'video_autorate', 'auto_align', 'voice_rate', 'voice_silence']
        for param in key_params:
            if param in config:
                print(f"✅ {param}: {config[param]}")
            else:
                print(f"⚠️ {param} 缺失")
        
        return True
        
    except Exception as e:
        print(f"❌ 任务配置创建测试失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始程序启动测试...")
    print("=" * 50)
    
    # 测试程序启动
    if not test_program_startup():
        print("❌ 程序启动测试失败")
        return False
    
    # 测试处理线程
    if not test_processing_thread():
        print("❌ 处理线程测试失败")
        return False
    
    # 测试任务配置创建
    if not test_task_config_creation():
        print("❌ 任务配置创建测试失败")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 所有程序启动测试通过！")
    print("💡 程序基础功能正常，可以尝试启动GUI界面")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 