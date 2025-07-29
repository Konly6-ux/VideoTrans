#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows系统VideoTrans性能监控脚本
监控处理过程中的性能指标
"""

import os
import time
import psutil
import threading
from pathlib import Path

class PerformanceMonitor:
    def __init__(self):
        self.monitoring = False
        self.start_time = None
        self.process = psutil.Process()
        
    def start_monitoring(self):
        """开始监控"""
        self.monitoring = True
        self.start_time = time.time()
        print("[SEARCH] 性能监控已启动")
        
        # 启动监控线程
        monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        monitor_thread.start()
        
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        if self.start_time:
            elapsed = time.time() - self.start_time
            print(f"⏱️ 总耗时: {elapsed:.2f}秒")
            
    def _monitor_loop(self):
        """监控循环"""
        while self.monitoring:
            try:
                # CPU使用率
                cpu_percent = self.process.cpu_percent()
                
                # 内存使用
                memory_info = self.process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                
                # 磁盘IO
                io_counters = self.process.io_counters()
                
                print(f"[STATS] 性能指标 - CPU: {cpu_percent:.1f}%, 内存: {memory_mb:.1f}MB")
                
                time.sleep(5)  # 每5秒输出一次
                
            except Exception as e:
                print(f"[WARN] 监控出错: {e}")
                break

def main():
    """主函数"""
    monitor = PerformanceMonitor()
    
    print("[SEARCH] Windows系统VideoTrans性能监控")
    print("=" * 50)
    
    # 开始监控
    monitor.start_monitoring()
    
    try:
        # 等待用户输入
        input("按回车键停止监控...")
    except KeyboardInterrupt:
        pass
    finally:
        monitor.stop_monitoring()

if __name__ == "__main__":
    main()
