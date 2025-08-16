#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试模型检测逻辑
"""

import os
import sys
from pathlib import Path

def test_model_detection():
    """测试模型检测"""
    print("[SEARCH] 测试模型检测逻辑...")
    
    # 导入检测函数
    from videotrans.process._overall import check_local_model_exists
    
    # 测试不同的模型名称
    test_models = ["tiny", "base", "small", "medium", "large-v3"]
    down_root = "models"
    
    for model_name in test_models:
        print(f"\n[SEARCH] 检测模型: {model_name}")
        result = check_local_model_exists(model_name, down_root)
        print(f"   结果: {result}")
        
        if result['exists']:
            print(f"   [OK] 模型存在: {result['path']}")
            print(f"   类型: {result['type']}")
            print(f"   验证: {result['verified']}")
        else:
            print(f"   [ERROR] 模型不存在")

def test_path_issues():
    """测试路径问题"""
    print("\n[SEARCH] 测试路径问题...")
    
    # 检查当前工作目录
    cwd = os.getcwd()
    print(f"当前工作目录: {cwd}")
    
    # 检查models目录
    models_dir = Path("models")
    print(f"models目录: {models_dir.absolute()}")
    print(f"models目录存在: {models_dir.exists()}")
    
    # 检查tiny相关文件
    tiny_items = list(models_dir.glob("tiny*"))
    print(f"tiny相关文件: {[str(item) for item in tiny_items]}")
    
    for item in tiny_items:
        if item.is_file():
            print(f"  文件: {item.name} ({item.stat().st_size} bytes)")
        elif item.is_dir():
            print(f"  目录: {item.name}")
    
    # 检查路径编码问题
    try:
        test_path = models_dir / "tiny"
        print(f"测试路径: {test_path}")
        print(f"路径存在: {test_path.exists()}")
        if test_path.exists():
            print(f"是文件: {test_path.is_file()}")
            print(f"是目录: {test_path.is_dir()}")
    except Exception as e:
        print(f"路径测试异常: {e}")

def test_whisper_model_loading():
    """测试Whisper模型加载"""
    print("\n[SEARCH] 测试Whisper模型加载...")
    
    try:
        import whisper
        
        # 测试加载模型
        print("[PACKAGE] 尝试加载whisper tiny模型...")
        model = whisper.load_model("tiny")
        print("[OK] 模型加载成功")
        
        # 测试音频文件
        test_audio = Path("test_files/test_speech.wav")
        if test_audio.exists():
            print(f"📁 测试音频文件存在: {test_audio}")
            
            # 测试直接转录
            print("[AIM] 开始直接转录测试...")
            result = model.transcribe(str(test_audio))
            print(f"[OK] 转录完成，片段数: {len(result['segments'])}")
            
            if result['segments']:
                first_segment = result['segments'][0]
                if isinstance(first_segment, dict):
                    text = first_segment.get('text', '')
                else:
                    text = getattr(first_segment, 'text', '')
                print(f"[NOTE] 第一个片段: {text[:100]}...")
        else:
            print(f"[WARN] 测试音频文件不存在: {test_audio}")
        
    except Exception as e:
        print(f"[ERROR] Whisper模型加载失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始模型检测测试")
    print("=" * 80)
    
    # 测试模型检测
    test_model_detection()
    
    # 测试路径问题
    test_path_issues()
    
    # 测试Whisper模型加载
    test_whisper_model_loading()
    
    print("=" * 80)
    print("[OK] 测试完成")
    print("=" * 80)

if __name__ == "__main__":
    main() 