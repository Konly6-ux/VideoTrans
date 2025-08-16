
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
优化的模型加载器
解决模型加载慢和内存占用大的问题
"""

import os
import torch
import whisper
from pathlib import Path

class OptimizedModelLoader:
    """优化的模型加载器"""
    
    def __init__(self, model_dir="models"):
        self.model_dir = Path(model_dir)
        self.model_cache = {}
        self.device = self._get_optimal_device()
        
    def _get_optimal_device(self):
        """获取最优设备"""
        if torch.cuda.is_available():
            # 检查显存
            memory_free = torch.cuda.mem_get_info()[0]
            if memory_free > 2 * 1024 * 1024 * 1024:  # 2GB
                return "cuda"
        return "cpu"
    
    def load_model(self, model_name):
        """加载模型"""
        if model_name in self.model_cache:
            print(f"[OK] 使用缓存的模型: {model_name}")
            return self.model_cache[model_name]
        
        print(f"[PACKAGE] 加载模型: {model_name}")
        start_time = time.time()
        
        try:
            # 检查本地模型文件
            model_path = self.model_dir / f"{model_name}.pt"
            if model_path.exists():
                print(f"[OK] 使用本地模型: {model_path}")
                model = whisper.load_model(str(model_path), device=self.device)
            else:
                print(f"[WEB] 下载模型: {model_name}")
                model = whisper.load_model(model_name, device=self.device, download_root=str(self.model_dir))
            
            # 缓存模型
            self.model_cache[model_name] = model
            
            load_time = time.time() - start_time
            print(f"[OK] 模型加载完成，耗时: {load_time:.2f}秒")
            
            return model
            
        except Exception as e:
            print(f"[ERROR] 模型加载失败: {e}")
            # 尝试使用tiny模型作为fallback
            if model_name != "tiny":
                print("[REFRESH] 尝试使用tiny模型作为fallback")
                return self.load_model("tiny")
            else:
                raise e
    
    def clear_cache(self):
        """清理模型缓存"""
        for model in self.model_cache.values():
            del model
        self.model_cache.clear()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

# 全局模型加载器实例
_global_loader = None

def get_model_loader():
    """获取全局模型加载器"""
    global _global_loader
    if _global_loader is None:
        _global_loader = OptimizedModelLoader()
    return _global_loader

def load_whisper_model(model_name):
    """加载Whisper模型"""
    loader = get_model_loader()
    return loader.load_model(model_name)

def clear_model_cache():
    """清理模型缓存"""
    global _global_loader
    if _global_loader:
        _global_loader.clear_cache()
