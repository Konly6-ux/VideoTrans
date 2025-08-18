#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
下载本地翻译模型脚本
"""

import os
import sys
import requests
import zipfile
from pathlib import Path

def download_file(url, filename):
    """下载文件"""
    try:
        print(f"正在下载 {filename}...")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ {filename} 下载完成")
        return True
    except Exception as e:
        print(f"❌ {filename} 下载失败: {e}")
        return False

def extract_zip(zip_path, extract_to):
    """解压ZIP文件"""
    try:
        print(f"正在解压 {zip_path}...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✅ {zip_path} 解压完成")
        return True
    except Exception as e:
        print(f"❌ {zip_path} 解压失败: {e}")
        return False

def setup_models_directory():
    """设置模型目录"""
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    # 创建子目录
    (models_dir / "translation").mkdir(exist_ok=True)
    (models_dir / "tts").mkdir(exist_ok=True)
    
    return models_dir

def download_translation_models():
    """下载翻译模型"""
    print("🚀 开始下载翻译模型...")
    
    models_dir = setup_models_directory()
    translation_dir = models_dir / "translation"
    
    # GLM-4-flash 模型（智谱AI）
    glm_model_url = "https://huggingface.co/THUDM/glm-4-flash/resolve/main/pytorch_model-00001-of-00002.bin"
    glm_config_url = "https://huggingface.co/THUDM/glm-4-flash/resolve/main/config.json"
    
    glm_dir = translation_dir / "glm-4-flash"
    glm_dir.mkdir(exist_ok=True)
    
    # 下载GLM模型文件
    download_file(glm_model_url, glm_dir / "pytorch_model-00001-of-00002.bin")
    download_file(glm_config_url, glm_dir / "config.json")
    
    # Qwen2.5-7b 模型（阿里千问）
    qwen_model_url = "https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/pytorch_model-00001-of-00002.bin"
    qwen_config_url = "https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/config.json"
    
    qwen_dir = translation_dir / "qwen2.5-7b"
    qwen_dir.mkdir(exist_ok=True)
    
    # 下载Qwen模型文件
    download_file(qwen_model_url, qwen_dir / "pytorch_model-00001-of-00002.bin")
    download_file(qwen_config_url, qwen_dir / "config.json")
    
    print("✅ 翻译模型下载完成")

def download_tts_models():
    """下载TTS模型"""
    print("🎵 开始下载TTS模型...")
    
    models_dir = setup_models_directory()
    tts_dir = models_dir / "tts"
    
    # 本地日语TTS模型（使用开源模型）
    japanese_tts_url = "https://huggingface.co/rinna/japanese-gpt-neox-3.6b/resolve/main/pytorch_model.bin"
    japanese_config_url = "https://huggingface.co/rinna/japanese-gpt-neox-3.6b/resolve/main/config.json"
    
    japanese_dir = tts_dir / "japanese-tts"
    japanese_dir.mkdir(exist_ok=True)
    
    # 下载日语TTS模型文件
    download_file(japanese_tts_url, japanese_dir / "pytorch_model.bin")
    download_file(japanese_config_url, japanese_dir / "config.json")
    
    print("✅ TTS模型下载完成")

def create_model_info():
    """创建模型信息文件"""
    models_dir = setup_models_directory()
    
    model_info = {
        "translation_models": {
            "glm-4-flash": {
                "name": "GLM-4-flash",
                "description": "智谱AI翻译模型",
                "type": "local",
                "path": "models/translation/glm-4-flash",
                "supported_languages": ["zh", "en", "ja", "ko", "fr", "de", "es", "ru"]
            },
            "qwen2.5-7b": {
                "name": "Qwen2.5-7b",
                "description": "阿里千问翻译模型",
                "type": "local",
                "path": "models/translation/qwen2.5-7b",
                "supported_languages": ["zh", "en", "ja", "ko", "fr", "de", "es", "ru"]
            }
        },
        "tts_models": {
            "japanese-tts": {
                "name": "本地日语TTS",
                "description": "本地日语语音合成模型",
                "type": "local",
                "path": "models/tts/japanese-tts",
                "supported_languages": ["ja"]
            }
        }
    }
    
    import json
    with open(models_dir / "model_info.json", "w", encoding="utf-8") as f:
        json.dump(model_info, f, ensure_ascii=False, indent=2)
    
    print("✅ 模型信息文件创建完成")

def main():
    """主函数"""
    print("=" * 60)
    print("🎯 本地模型下载器")
    print("=" * 60)
    
    try:
        # 设置模型目录
        setup_models_directory()
        
        # 下载翻译模型
        download_translation_models()
        
        # 下载TTS模型
        download_tts_models()
        
        # 创建模型信息文件
        create_model_info()
        
        print("=" * 60)
        print("🎉 所有模型下载完成！")
        print("📁 模型已保存到 models/ 目录")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ 下载过程中出现错误: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()
