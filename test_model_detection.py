#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试模型检测逻辑，找出为什么程序无法识别已存在的模型文件
"""

import os
import sys
from pathlib import Path

def test_model_detection():
    """测试各种模型检测方法"""
    print("🔍 测试模型检测逻辑")
    print("="*50)
    
    models_dir = Path("models")
    test_models = ["large-v3-turbo", "base", "small"]
    
    for model_name in test_models:
        print(f"\n📝 测试模型: {model_name}")
        
        # 1. 测试简单的文件存在检查
        pt_file = models_dir / f"{model_name}.pt"
        print(f"   文件路径: {pt_file}")
        print(f"   文件存在: {pt_file.exists()}")
        
        if pt_file.exists():
            print(f"   文件大小: {pt_file.stat().st_size:,} bytes")
            print(f"   文件大小: {pt_file.stat().st_size / (1024*1024):.1f} MB")
        
        # 2. 测试当前的enhanced_local_model_check
        try:
            # 导入当前的检查函数
            sys.path.append('.')
            if os.path.exists('sp.py'):
                # 导入sp.py中的函数
                import importlib.util
                spec = importlib.util.spec_from_file_location("sp_module", "sp.py")
                sp_module = importlib.util.module_from_spec(spec)
                
                # 只导入必要的部分，避免整个GUI启动
                print("   尝试导入enhanced_local_model_check...")
                
                # 直接测试路径检查逻辑
                result = test_enhanced_check(model_name, models_dir)
                print(f"   增强检查结果: {result}")
                
        except Exception as e:
            print(f"   检查函数导入失败: {e}")
            
        # 3. 测试videotrans模块的检查
        try:
            # 测试 videotrans.process._overall 中的检查
            if os.path.exists('videotrans/process/_overall.py'):
                result = test_overall_check(model_name, str(models_dir))
                print(f"   overall检查结果: {result}")
        except Exception as e:
            print(f"   overall检查失败: {e}")

def test_enhanced_check(model_name: str, models_dir: Path) -> dict:
    """模拟enhanced_local_model_check的逻辑"""
    result = {
        'exists': False,
        'path': None,
        'type': None,
        'size_mb': 0,
        'local_files_only': False
    }
    
    try:
        # 1. 检查 OpenAI Whisper .pt 文件
        pt_file = models_dir / f"{model_name}.pt"
        if pt_file.exists() and pt_file.stat().st_size > 1024:  # 至少1KB
            size_mb = pt_file.stat().st_size / (1024 * 1024)
            result.update({
                'exists': True,
                'path': str(pt_file),
                'type': 'openai_whisper',
                'size_mb': size_mb,
                'local_files_only': True
            })
            return result
            
        # 如果没找到.pt文件，尝试Faster-Whisper格式
        faster_whisper_patterns = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",  
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        ]
        
        for pattern in faster_whisper_patterns:
            model_dir = models_dir / pattern
            if model_dir.exists():
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                    total_size = sum(f.stat().st_size for f in model_dir.rglob('*') if f.is_file())
                    size_mb = total_size / (1024 * 1024)
                    result.update({
                        'exists': True,
                        'path': str(model_dir),
                        'type': 'faster_whisper',
                        'size_mb': size_mb,
                        'local_files_only': True
                    })
                    return result
                    
    except Exception as e:
        print(f"     enhanced_check异常: {e}")
        
    return result

def test_overall_check(model_name: str, models_dir: str) -> bool:
    """模拟videotrans.process._overall中的检查逻辑"""
    try:
        models_path = Path(models_dir)
        if not models_path.exists():
            return False
            
        # 检查 OpenAI Whisper .pt 文件
        pt_file = models_path / f"{model_name}.pt"
        if pt_file.exists():
            print(f"     overall找到pt文件: {pt_file}")
            return True
            
        # 检查 Faster-Whisper 模型目录
        possible_paths = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        ]
        
        for path in possible_paths:
            model_dir = models_path / path
            if model_dir.exists():
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                    print(f"     overall找到faster-whisper目录: {model_dir}")
                    return True
                    
        return False
        
    except Exception as e:
        print(f"     overall_check异常: {e}")
        return False

if __name__ == "__main__":
    test_model_detection() 