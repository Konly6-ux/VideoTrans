#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模型下载修复工具 - 解决faster-whisper模型下载问题
"""

import os
import sys
import subprocess
from pathlib import Path

def download_whisper_model():
    """下载Whisper模型"""
    print("[SEARCH] 检查Whisper模型...")
    
    try:
        from faster_whisper import WhisperModel
        
        # 尝试加载模型，如果失败则下载
        print("[DOWNLOAD] 正在下载Whisper模型...")
        model = WhisperModel("base", device="cpu", compute_type="int8")
        print("[OK] Whisper模型下载成功！")
        return True
        
    except Exception as e:
        print(f"[ERROR] 模型下载失败: {e}")
        return False

def check_model_cache():
    """检查模型缓存目录"""
    cache_dir = Path.home() / ".cache" / "huggingface"
    print(f"📁 模型缓存目录: {cache_dir}")
    
    if cache_dir.exists():
        print("[OK] 模型缓存目录存在")
        return True
    else:
        print("[ERROR] 模型缓存目录不存在")
        return False

def fix_model_download():
    """修复模型下载问题"""
    print("[START] 模型下载修复工具")
    print("=" * 50)
    
    # 检查缓存目录
    if not check_model_cache():
        print("📁 创建模型缓存目录...")
        cache_dir = Path.home() / ".cache" / "huggingface"
        cache_dir.mkdir(parents=True, exist_ok=True)
    
    # 设置环境变量
    os.environ['HF_HUB_OFFLINE'] = '0'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    
    # 尝试下载模型
    if download_whisper_model():
        print("[SUCCESS] 模型下载修复完成！")
        return True
    else:
        print("[WARN] 模型下载失败，请检查网络连接")
        return False

def test_model_loading():
    """测试模型加载"""
    print("🧪 测试模型加载...")
    
    try:
        from faster_whisper import WhisperModel
        
        # 使用本地模型文件（如果存在）
        model_path = Path("models")
        if model_path.exists():
            print(f"📁 检查本地模型目录: {model_path}")
            model_files = list(model_path.glob("*.pt"))
            if model_files:
                print(f"[OK] 找到本地模型文件: {model_files[0]}")
                return True
        
        # 尝试加载在线模型
        print("[WEB] 尝试加载在线模型...")
        model = WhisperModel("base", device="cpu", compute_type="int8")
        print("[OK] 模型加载成功！")
        return True
        
    except Exception as e:
        print(f"[ERROR] 模型加载失败: {e}")
        return False

if __name__ == "__main__":
    print("[CONFIG] 开始修复模型下载问题...")
    
    # 修复模型下载
    if fix_model_download():
        # 测试模型加载
        if test_model_loading():
            print("[SUCCESS] 所有问题已修复！现在可以正常使用语音识别功能。")
        else:
            print("[WARN] 模型加载仍有问题，请检查网络连接或手动下载模型文件。")
    else:
        print("[ERROR] 模型下载修复失败，请检查网络连接。") 