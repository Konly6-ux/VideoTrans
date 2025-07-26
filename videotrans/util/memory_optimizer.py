#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
内存优化工具
解决大文件处理时内存消耗过大的问题
"""

import os
import gc
import psutil
import threading
import time
from pathlib import Path
from typing import Iterator, List, Dict, Any, Optional
import tempfile
import shutil
from contextlib import contextmanager

class MemoryOptimizer:
    """内存优化管理器"""
    
    def __init__(self, memory_limit_gb: float = 4.0):
        """
        初始化内存优化器
        
        Args:
            memory_limit_gb: 内存使用限制（GB）
        """
        self.memory_limit_bytes = int(memory_limit_gb * 1024 * 1024 * 1024)
        self.temp_files = []
        self.monitor_thread = None
        self.monitoring = False
        
        # 获取系统信息
        self.total_memory = psutil.virtual_memory().total
        self.available_memory = psutil.virtual_memory().available
        
        print(f"🧠 内存优化器初始化:")
        print(f"   总内存: {self.total_memory / (1024**3):.1f}GB")
        print(f"   可用内存: {self.available_memory / (1024**3):.1f}GB")
        print(f"   限制: {memory_limit_gb:.1f}GB")

    def get_memory_usage(self) -> Dict[str, float]:
        """获取当前内存使用情况"""
        process = psutil.Process()
        memory_info = process.memory_info()
        virtual_memory = psutil.virtual_memory()
        
        return {
            'process_mb': memory_info.rss / (1024 * 1024),
            'system_used_gb': (virtual_memory.total - virtual_memory.available) / (1024**3),
            'system_available_gb': virtual_memory.available / (1024**3),
            'system_percent': virtual_memory.percent
        }

    def check_memory_pressure(self) -> bool:
        """检查是否存在内存压力"""
        usage = self.get_memory_usage()
        
        # 如果系统内存使用率超过85%或可用内存少于1GB，认为有内存压力
        return usage['system_percent'] > 85 or usage['system_available_gb'] < 1.0

    def force_gc(self):
        """强制垃圾回收"""
        collected = 0
        for i in range(3):  # 执行3次垃圾回收
            collected += gc.collect()
        
        if collected > 0:
            print(f"🧹 垃圾回收: 清理了 {collected} 个对象")

    @contextmanager
    def memory_monitor(self, interval: float = 10.0):
        """内存监控上下文管理器"""
        self.start_memory_monitoring(interval)
        try:
            yield self
        finally:
            self.stop_memory_monitoring()

    def start_memory_monitoring(self, interval: float = 10.0):
        """启动内存监控"""
        if self.monitoring:
            return
        
        self.monitoring = True
        
        def monitor():
            while self.monitoring:
                try:
                    usage = self.get_memory_usage()
                    
                    if usage['system_percent'] > 90:
                        print(f"⚠️ 内存告警: 系统内存使用率 {usage['system_percent']:.1f}%")
                        self.force_gc()
                    
                    time.sleep(interval)
                except Exception as e:
                    print(f"❌ 内存监控错误: {str(e)}")
                    break
        
        self.monitor_thread = threading.Thread(target=monitor, daemon=True)
        self.monitor_thread.start()
        print(f"🔄 内存监控已启动 (间隔: {interval}s)")

    def stop_memory_monitoring(self):
        """停止内存监控"""
        self.monitoring = False
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join(timeout=2.0)
        print("⏹️ 内存监控已停止")

    def create_temp_file(self, suffix: str = ".tmp", prefix: str = "memopt_") -> Path:
        """创建临时文件"""
        temp_file = Path(tempfile.mktemp(suffix=suffix, prefix=prefix))
        self.temp_files.append(temp_file)
        return temp_file

    def cleanup_temp_files(self):
        """清理临时文件"""
        cleaned_count = 0
        cleaned_size = 0
        
        for temp_file in self.temp_files:
            try:
                if temp_file.exists():
                    size = temp_file.stat().st_size
                    temp_file.unlink()
                    cleaned_count += 1
                    cleaned_size += size
            except Exception as e:
                print(f"⚠️ 清理临时文件失败: {temp_file} - {str(e)}")
        
        self.temp_files.clear()
        
        if cleaned_count > 0:
            print(f"🧹 清理临时文件: {cleaned_count}个文件, {cleaned_size/(1024*1024):.1f}MB")

    def stream_read_large_file(self, file_path: str, chunk_size: int = 8192) -> Iterator[str]:
        """流式读取大文件"""
        try:
            with open(file_path, 'r', encoding='utf-8', buffering=chunk_size) as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    yield chunk
        except Exception as e:
            print(f"❌ 流式读取文件失败: {str(e)}")

    def process_large_list_in_chunks(self, large_list: List[Any], chunk_size: int = 100) -> Iterator[List[Any]]:
        """分块处理大列表"""
        for i in range(0, len(large_list), chunk_size):
            chunk = large_list[i:i + chunk_size]
            yield chunk
            
            # 每处理一个块后检查内存
            if self.check_memory_pressure():
                print("🧠 内存压力检测到，执行垃圾回收")
                self.force_gc()

    def optimize_for_large_processing(self):
        """为大文件处理优化内存设置"""
        # 设置垃圾回收阈值更积极
        gc.set_threshold(700, 10, 10)  # 默认是(700, 10, 10)
        
        # 强制垃圾回收
        self.force_gc()
        
        print("🚀 内存优化设置已应用")

    def __del__(self):
        """析构函数：清理资源"""
        try:
            self.stop_memory_monitoring()
            self.cleanup_temp_files()
        except:
            pass


class StreamProcessor:
    """流式处理器 - 用于大文件的流式处理"""
    
    def __init__(self, memory_optimizer: MemoryOptimizer):
        self.memory_optimizer = memory_optimizer
    
    def process_audio_segments_stream(self, segments: List[Dict[str, Any]], 
                                    process_func, chunk_size: int = 10) -> Iterator[Dict[str, Any]]:
        """流式处理音频片段"""
        for chunk in self.memory_optimizer.process_large_list_in_chunks(segments, chunk_size):
            processed_chunk = []
            
            for segment in chunk:
                try:
                    result = process_func(segment)
                    if result:
                        processed_chunk.append(result)
                    
                    # 处理每个片段后检查内存
                    if self.memory_optimizer.check_memory_pressure():
                        self.memory_optimizer.force_gc()
                        
                except Exception as e:
                    print(f"❌ 处理片段失败: {str(e)}")
                    continue
            
            yield from processed_chunk
            
            # 处理完一个块后清理
            self.memory_optimizer.force_gc()

    def merge_audio_files_stream(self, audio_files: List[str], output_file: str,
                               temp_merge_size: int = 5) -> bool:
        """流式合并音频文件 - 避免一次性加载所有文件"""
        try:
            if not audio_files:
                return False
            
            # 如果文件数量少，直接合并
            if len(audio_files) <= temp_merge_size:
                return self._direct_merge_audio(audio_files, output_file)
            
            # 分块合并策略
            temp_files = []
            
            for i in range(0, len(audio_files), temp_merge_size):
                chunk = audio_files[i:i + temp_merge_size]
                temp_output = self.memory_optimizer.create_temp_file(suffix=".mp3")
                
                if self._direct_merge_audio(chunk, str(temp_output)):
                    temp_files.append(str(temp_output))
                else:
                    print(f"⚠️ 临时合并失败: chunk {i//temp_merge_size + 1}")
                
                # 每合并一个块后检查内存
                if self.memory_optimizer.check_memory_pressure():
                    self.memory_optimizer.force_gc()
            
            # 最终合并所有临时文件
            if temp_files:
                return self._direct_merge_audio(temp_files, output_file)
            else:
                return False
                
        except Exception as e:
            print(f"❌ 流式合并音频失败: {str(e)}")
            return False

    def _direct_merge_audio(self, audio_files: List[str], output_file: str) -> bool:
        """直接合并音频文件"""
        try:
            from videotrans.configure import config
            import subprocess
            
            # 创建concat文件
            concat_file = self.memory_optimizer.create_temp_file(suffix=".txt")
            
            with open(concat_file, 'w', encoding='utf-8') as f:
                for audio_file in audio_files:
                    if Path(audio_file).exists():
                        f.write(f"file '{Path(audio_file).as_posix()}'\n")
            
            # FFmpeg合并命令
            ffmpeg_cmd = getattr(config, 'FFMPEG_BIN', 'ffmpeg')
            cmd = [
                ffmpeg_cmd, '-y',
                '-f', 'concat', '-safe', '0',
                '-i', str(concat_file),
                '-c', 'copy',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
            
        except Exception as e:
            print(f"❌ 直接合并音频失败: {str(e)}")
            return False


# 全局内存优化器实例
_global_optimizer = None

def get_memory_optimizer(memory_limit_gb: float = 4.0) -> MemoryOptimizer:
    """获取全局内存优化器实例"""
    global _global_optimizer
    if _global_optimizer is None:
        _global_optimizer = MemoryOptimizer(memory_limit_gb)
    return _global_optimizer

def cleanup_global_optimizer():
    """清理全局内存优化器"""
    global _global_optimizer
    if _global_optimizer:
        _global_optimizer.stop_memory_monitoring()
        _global_optimizer.cleanup_temp_files()
        _global_optimizer = None 