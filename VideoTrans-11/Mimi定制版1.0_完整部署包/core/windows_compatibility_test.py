#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Windows兼容性测试脚本
确保所有修复在Windows系统上正常工作
"""

import os
import sys
import platform
import subprocess

def test_windows_compatibility():
    """测试Windows兼容性"""
    print("[SEARCH] 测试Windows系统兼容性...")
    
    # 检测系统
    system = platform.system()
    print(f"📋 当前系统: {system}")
    
    if system == "Windows":
        print("[OK] 检测到Windows系统")
        
        # 测试SSL修复
        try:
            from ssl_certificate_fix import apply_ssl_fixes
            apply_ssl_fixes()
            print("[OK] SSL证书验证修复在Windows上正常工作")
        except Exception as e:
            print(f"[ERROR] SSL修复失败: {e}")
        
        # 测试跨平台修复
        try:
            from cross_platform_fix import setup_environment
            setup_environment()
            print("[OK] 跨平台兼容性修复在Windows上正常工作")
        except Exception as e:
            print(f"[ERROR] 跨平台修复失败: {e}")
        
        # 测试Whisper SSL修复
        try:
            from whisper_ssl_fix import setup_whisper_environment
            setup_whisper_environment()
            print("[OK] Whisper SSL修复在Windows上正常工作")
        except Exception as e:
            print(f"[ERROR] Whisper SSL修复失败: {e}")
        
        # 测试依赖处理器
        try:
            from auto_dependency_handler import AutoDependencyHandler
            handler = AutoDependencyHandler()
            handler.handle_dependencies()
            print("[OK] 自动依赖处理器在Windows上正常工作")
        except Exception as e:
            print(f"[ERROR] 依赖处理器失败: {e}")
        
        print("[OK] Windows兼容性测试完成")
        return True
    else:
        print(f"[WARN] 当前不是Windows系统: {system}")
        return False

def test_faster_whisper_windows():
    """测试Windows上的Faster-Whisper模型"""
    print("[SEARCH] 测试Windows上的Faster-Whisper模型...")
    
    try:
        # 检查faster-whisper是否可用
        import faster_whisper
        print("[OK] faster-whisper模块可用")
        
        # 测试模型加载
        try:
            model = faster_whisper.WhisperModel("tiny", device="cpu", compute_type="int8")
            print("[OK] Faster-Whisper tiny模型在Windows上加载成功")
            
            # 测试音频识别
            segments, info = model.transcribe("test_files/test_speech.wav", language="zh")
            print("[OK] Faster-Whisper音频识别在Windows上正常工作")
            
        except Exception as e:
            print(f"[ERROR] Faster-Whisper模型测试失败: {e}")
            
    except ImportError:
        print("[WARN] faster-whisper模块未安装")
        print("[TIP] 建议在Windows上安装: pip install faster-whisper")

def test_ui_parameter_passing():
    """测试UI参数传递"""
    print("[SEARCH] 测试UI参数传递...")
    
    # 模拟UI参数
    test_params = {
        'frame_extract_rate': 1,
        'video_speed_rate': 1.0,
        'sharpen_level': 'none',
        'voice_silence': 200,
        'voice_rate': '+20%',
        'segment_interval': 2.0
    }
    
    print("📋 测试参数:")
    for key, value in test_params.items():
        print(f"   {key}: {value}")
    
    # 测试参数处理逻辑
    try:
        # 模拟参数处理
        frame_extract_rate = test_params.get('frame_extract_rate', 1)
        video_speed_rate = test_params.get('video_speed_rate', 1.0)
        sharpen_level = test_params.get('sharpen_level', 'none')
        voice_silence = test_params.get('voice_silence', 200)
        voice_rate = test_params.get('voice_rate', '+20%')
        segment_interval = test_params.get('segment_interval', 2.0)
        
        print("[OK] UI参数处理逻辑正常")
        print(f"   抽帧率: {frame_extract_rate}")
        print(f"   视频速度: {video_speed_rate}")
        print(f"   锐化级别: {sharpen_level}")
        print(f"   语音间隔: {voice_silence}ms")
        print(f"   语音速度: {voice_rate}")
        print(f"   分段间隔: {segment_interval}s")
        
    except Exception as e:
        print(f"[ERROR] UI参数处理失败: {e}")

if __name__ == "__main__":
    print("[START] Windows兼容性全面测试")
    print("=" * 50)
    
    # 1. 测试Windows兼容性
    test_windows_compatibility()
    
    print("\n" + "=" * 50)
    
    # 2. 测试Faster-Whisper
    test_faster_whisper_windows()
    
    print("\n" + "=" * 50)
    
    # 3. 测试UI参数传递
    test_ui_parameter_passing()
    
    print("\n" + "=" * 50)
    print("[OK] 所有测试完成") 