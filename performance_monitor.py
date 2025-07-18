
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
性能监控脚本
监控识别过程的性能指标
"""

import time
import threading
import psutil
import os

class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.start_time = None
        self.monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self, task_name="识别任务"):
        """开始监控"""
        self.start_time = time.time()
        self.monitoring = True
        self.task_name = task_name
        
        # 启动监控线程
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        print(f"🔍 开始监控: {task_name}")
    
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        if self.start_time:
            duration = time.time() - self.start_time
            print(f"⏱️ {self.task_name} 完成，总耗时: {duration:.2f}秒")
    
    def _monitor_loop(self):
        """监控循环"""
        while self.monitoring:
            try:
                # 获取系统资源使用情况
                cpu_percent = psutil.cpu_percent()
                memory = psutil.virtual_memory()
                
                # 获取GPU使用情况（如果可用）
                gpu_info = self._get_gpu_info()
                
                # 输出监控信息
                print(f"📊 性能监控 - CPU: {cpu_percent}%, 内存: {memory.percent}% {gpu_info}")
                
                time.sleep(5)  # 每5秒监控一次
                
            except Exception as e:
                print(f"⚠️ 监控异常: {e}")
                time.sleep(5)
    
    def _get_gpu_info(self):
        """获取GPU信息"""
        try:
            import torch
            if torch.cuda.is_available():
                memory_allocated = torch.cuda.memory_allocated() / (1024**3)
                memory_reserved = torch.cuda.memory_reserved() / (1024**3)
                return f"GPU: {memory_allocated:.1f}GB/{memory_reserved:.1f}GB"
        except:
            pass
        return ""

# 全局监控器实例
_global_monitor = PerformanceMonitor()

def start_performance_monitoring(task_name="识别任务"):
    """开始性能监控"""
    _global_monitor.start_monitoring(task_name)

def stop_performance_monitoring():
    """停止性能监控"""
    _global_monitor.stop_monitoring()
