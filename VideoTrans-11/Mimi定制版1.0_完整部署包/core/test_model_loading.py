#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型加载测试脚本
验证faster-whisper和openai-whisper模型的加载
"""

import os
import sys
import subprocess
from pathlib import Path

def test_faster_whisper_loading():
    """测试Faster-Whisper模型加载"""
    print("[SEARCH] 测试Faster-Whisper模型加载...")
    
    try:
        import faster_whisper
        
        # 检查模型路径
        models_dir = Path("models")
        model_path = models_dir / "models--mobiuslabsgmbh--faster-whisper-large-v3-turbo"
        
        if not model_path.exists():
            print(f"[ERROR] 模型目录不存在: {model_path}")
            return False
        
        print(f"[OK] 模型目录存在: {model_path}")
        
        # 检查snapshots目录
        snapshots_dir = model_path / "snapshots"
        if not snapshots_dir.exists():
            print(f"[ERROR] snapshots目录不存在: {snapshots_dir}")
            return False
        
        print(f"[OK] snapshots目录存在: {snapshots_dir}")
        
        # 获取最新的snapshot
        snapshots = list(snapshots_dir.iterdir())
        if not snapshots:
            print("[ERROR] snapshots目录为空")
            return False
        
        latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
        print(f"[OK] 最新snapshot: {latest_snapshot}")
        
        # 检查模型文件
        model_bin = latest_snapshot / "model.bin"
        config_json = latest_snapshot / "config.json"
        
        if not model_bin.exists():
            print(f"[ERROR] model.bin不存在: {model_bin}")
            return False
        
        if not config_json.exists():
            print(f"[ERROR] config.json不存在: {config_json}")
            return False
        
        print(f"[OK] model.bin存在: {model_bin}")
        print(f"[OK] config.json存在: {config_json}")
        
        # 尝试加载模型
        print("[REFRESH] 尝试加载Faster-Whisper模型...")
        model = faster_whisper.WhisperModel(
            str(model_path), 
            device="cpu", 
            compute_type="float32",
            local_files_only=True
        )
        
        print("[OK] Faster-Whisper模型加载成功")
        return True
        
    except Exception as e:
        print(f"[ERROR] Faster-Whisper模型加载失败: {e}")
        return False

def test_openai_whisper_loading():
    """测试OpenAI-Whisper模型加载"""
    print("[SEARCH] 测试OpenAI-Whisper模型加载...")
    
    try:
        import whisper
        
        # 检查模型文件
        models_dir = Path("models")
        model_file = models_dir / "large-v3-turbo.pt"
        
        if not model_file.exists():
            print(f"[ERROR] 模型文件不存在: {model_file}")
            return False
        
        print(f"[OK] 模型文件存在: {model_file}")
        print(f"[STATS] 文件大小: {model_file.stat().st_size / (1024*1024):.1f} MB")
        
        # 尝试加载模型
        print("[REFRESH] 尝试加载OpenAI-Whisper模型...")
        model = whisper.load_model(str(model_file))
        
        print("[OK] OpenAI-Whisper模型加载成功")
        return True
        
    except Exception as e:
        print(f"[ERROR] OpenAI-Whisper模型加载失败: {e}")
        return False

def test_audio_recognition_with_openai():
    """使用OpenAI-Whisper测试音频识别"""
    print("[SEARCH] 使用OpenAI-Whisper测试音频识别...")
    
    try:
        import whisper
        
        # 查找测试音频
        test_audio = None
        for audio_file in ["test_audio.wav", "test_output_1/test_audio.wav"]:
            if Path(audio_file).exists():
                test_audio = audio_file
                break
        
        if not test_audio:
            print("[ERROR] 未找到测试音频文件")
            return False
        
        print(f"[OK] 找到测试音频: {test_audio}")
        
        # 加载模型
        models_dir = Path("models")
        model_file = models_dir / "large-v3-turbo.pt"
        
        if not model_file.exists():
            print(f"[ERROR] 模型文件不存在: {model_file}")
            return False
        
        print("[REFRESH] 加载OpenAI-Whisper模型...")
        model = whisper.load_model(str(model_file))
        
        # 进行识别
        print("[MICROPHONE] 开始音频识别...")
        result = model.transcribe(test_audio, language="zh")
        
        print(f"[OK] 识别完成")
        print(f"[NOTE] 识别文本: {result['text']}")
        
        # 检查是否包含目标短语
        target_phrase = "我是一个播音员"
        if target_phrase in result['text']:
            print(f"[OK] 找到目标短语: '{target_phrase}'")
            return True
        else:
            print(f"[ERROR] 未找到目标短语: '{target_phrase}'")
            return False
        
    except Exception as e:
        print(f"[ERROR] 音频识别失败: {e}")
        return False

def create_test_audio():
    """创建测试音频"""
    print("[CONFIG] 创建测试音频...")
    
    try:
        # 使用ffmpeg创建测试音频
        cmd = [
            'ffmpeg', '-y', '-f', 'lavfi', 
            '-i', 'sine=frequency=1000:duration=5',
            '-ar', '16000', '-ac', '1',
            'test_audio.wav'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("[OK] 测试音频创建成功")
            return True
        else:
            print(f"[ERROR] 测试音频创建失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 创建测试音频失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] 模型加载测试")
    print("=" * 50)
    
    results = {}
    
    # 1. 测试Faster-Whisper模型加载
    results['faster_whisper'] = test_faster_whisper_loading()
    
    # 2. 测试OpenAI-Whisper模型加载
    results['openai_whisper'] = test_openai_whisper_loading()
    
    # 3. 创建测试音频
    if not Path("test_audio.wav").exists():
        create_test_audio()
    
    # 4. 测试音频识别
    if Path("test_audio.wav").exists():
        results['audio_recognition'] = test_audio_recognition_with_openai()
    else:
        results['audio_recognition'] = False
        print("[WARN] 跳过音频识别测试（无测试音频）")
    
    # 5. 生成测试报告
    print("\n" + "=" * 50)
    print("[STATS] 模型加载测试报告")
    print("=" * 50)
    
    for test_name, success in results.items():
        status = "[OK] 通过" if success else "[ERROR] 失败"
        print(f"{test_name}: {status}")
    
    # 总结
    success_count = sum(results.values())
    total_count = len(results)
    
    print(f"\n总体结果: {success_count}/{total_count} 通过")
    
    if success_count == total_count:
        print("[SUCCESS] 所有测试通过，模型加载正常")
        return True
    else:
        print("[WARN] 部分测试失败，需要检查模型配置")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 