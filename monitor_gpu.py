#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPU使用监控脚本
实时显示VideoTrans的GPU使用情况
"""

import time
import subprocess
import threading

def monitor_gpu_usage():
    """监控GPU使用情况"""
    print("🔥 VideoTrans GPU使用监控")
    print("=" * 50)
    print("💡 处理视频时，观察GPU利用率是否上升")
    print("🔄 按Ctrl+C停止监控")
    print()
    
    try:
        while True:
            try:
                # 使用nvidia-smi查看GPU使用
                result = subprocess.run(
                    ['nvidia-smi', '--query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total'],
                    ['--format=csv,noheader,nounits'],
                    capture_output=True, text=True, shell=True
                )
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    for i, line in enumerate(lines):
                        if line.strip():
                            parts = line.split(', ')
                            if len(parts) >= 5:
                                name = parts[0]
                                temp = parts[1]
                                util = parts[2]
                                mem_used = parts[3]
                                mem_total = parts[4]
                                
                                print(f"\r🎯 GPU {i}: {name} | 🌡️{temp}°C | ⚡{util}% | 💾{mem_used}/{mem_total}MB", end='')
                                
                                # 如果GPU利用率>10%，显示正在使用
                                if int(util) > 10:
                                    print(" 🚀 GPU正在工作!")
                                else:
                                    print(" 😴 GPU空闲")
                else:
                    print("\r❌ 无法获取GPU信息，可能NVIDIA驱动有问题", end='')
                    
            except Exception as e:
                print(f"\r⚠️ 监控错误: {e}", end='')
            
            time.sleep(2)  # 每2秒更新一次
            
    except KeyboardInterrupt:
        print("\n\n🛑 监控已停止")

if __name__ == "__main__":
    monitor_gpu_usage()
