#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复本地模型加载问题 - 强制使用本地模型，避免下载
"""

import os
import sys
from pathlib import Path

def fix_local_model_loading():
    """修复本地模型加载逻辑"""
    print("[CONFIG] 修复本地模型加载问题")
    print("=" * 50)
    
    # 检查本地模型
    models_dir = Path("models")
    if not models_dir.exists():
        print("[ERROR] models目录不存在")
        return False
    
    # 检查large-v3-turbo模型
    model_file = models_dir / "large-v3-turbo.pt"
    if model_file.exists():
        size_mb = model_file.stat().st_size / (1024 * 1024)
        print(f"[OK] 找到本地模型: {model_file} ({size_mb:.1f} MB)")
        
        # 设置环境变量强制使用本地文件
        os.environ['HF_HUB_OFFLINE'] = '1'
        os.environ['HF_DATASETS_OFFLINE'] = '1'
        os.environ['TRANSFORMERS_OFFLINE'] = '1'
        
        print("[CONFIG] 已设置离线模式环境变量")
        return True
    else:
        print("[ERROR] 未找到large-v3-turbo.pt模型文件")
        return False

def test_model_loading():
    """测试模型加载"""
    print("\n🧪 测试模型加载...")
    
    try:
        from faster_whisper import WhisperModel
        
        # 强制使用本地模型路径
        model_path = "models/large-v3-turbo.pt"
        
        print(f"📁 尝试加载本地模型: {model_path}")
        
        # 使用绝对路径和强制本地模式
        model = WhisperModel(
            model_path,
            device="cpu",
            compute_type="int8",
            local_files_only=True,
            download_root="models"
        )
        
        print("[OK] 模型加载成功！")
        return True
        
    except Exception as e:
        print(f"[ERROR] 模型加载失败: {e}")
        
        # 尝试使用相对路径
        try:
            print("[REFRESH] 尝试使用相对路径...")
            model = WhisperModel(
                "large-v3-turbo.pt",
                device="cpu", 
                compute_type="int8",
                local_files_only=True,
                download_root="models"
            )
            print("[OK] 使用相对路径加载成功！")
            return True
        except Exception as e2:
            print(f"[ERROR] 相对路径也失败: {e2}")
            return False

def create_model_config():
    """创建模型配置文件"""
    print("\n[NOTE] 创建模型配置文件...")
    
    config_content = '''# 模型配置文件
# 强制使用本地模型，避免下载

import os
from pathlib import Path

def setup_local_model_config():
    """设置本地模型配置"""
    # 设置离线模式
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_DATASETS_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    
    # 设置模型路径
    models_dir = Path("models")
    if models_dir.exists():
        os.environ['WHISPER_MODEL_PATH'] = str(models_dir)
        print(f"[OK] 模型路径已设置: {models_dir}")
    
    return True

# 自动执行配置
setup_local_model_config()
'''
    
    with open("model_config.py", "w", encoding="utf-8") as f:
        f.write(config_content)
    
    print("[OK] 模型配置文件已创建: model_config.py")

def main():
    """主函数"""
    print("[START] 开始修复本地模型加载问题...")
    
    # 修复本地模型加载
    if fix_local_model_loading():
        # 创建配置文件
        create_model_config()
        
        # 测试模型加载
        if test_model_loading():
            print("\n[SUCCESS] 修复完成！现在程序应该能正常使用本地模型了。")
            print("\n[TIP] 使用建议:")
            print("1. 在程序启动时导入: import model_config")
            print("2. 或者在sp.py开头添加: from model_config import setup_local_model_config")
            print("3. 确保models目录下有large-v3-turbo.pt文件")
        else:
            print("\n[WARN] 模型加载测试失败，请检查模型文件完整性")
    else:
        print("\n[ERROR] 修复失败，请确保模型文件存在")

if __name__ == "__main__":
    main() 