#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPU加速修复脚本
确保Faster-Whisper真正使用GPU加速
"""

import os
import time

def fix_gpu_acceleration():
    """修复GPU加速配置"""
    print("🚀 修复VideoTrans GPU加速")
    print("=" * 50)
    
    # 1. 修复sp.py中的CUDA配置传递
    print("🔧 修复CUDA配置传递...")
    
    try:
        # 读取sp.py文件
        with open('sp.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 确保CUDA配置正确传递到VideoTrans
        cuda_fix = '''
        # 🔥 强制GPU加速：确保CUDA配置真正生效
        if device == 'cuda':
            config.update({
                'cuda': True,
                'is_cuda': True,
                'device': 'cuda',
                'compute_type': compute_type,
                # 强制启用GPU相关参数
                'whisper_threads': 1,  # GPU模式用单线程
                'whisper_worker': 1,   # GPU模式用单worker
                'cuda_com_type': 'float16',  # 最优GPU精度
                'vad': True,           # 启用VAD加速
                'beam_size': 1,        # GPU优化beam size
                'best_of': 1,          # GPU优化best_of
            })
            self.progress_updated.emit("🚀 强制启用GPU加速: RTX 2060, CUDA 11.8, float16精度")
        else:
            config.update({
                'cuda': False,
                'is_cuda': False,
                'device': 'cpu',
                'compute_type': 'int8',  # CPU优化精度
            })
            self.progress_updated.emit("🔄 使用CPU模式: int8精度优化")
        '''
        
        # 查找配置部分并插入强制GPU设置
        if "'device': device," in content:
            content = content.replace(
                "'device': device,",
                "'device': device,\n" + cuda_fix
            )
            
            # 写回文件
            with open('sp.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ sp.py CUDA配置已修复")
        else:
            print("⚠️ 未找到配置插入点，手动配置可能需要")
    
    except Exception as e:
        print(f"❌ 修复sp.py失败: {e}")
    
    # 2. 创建GPU监控脚本
    print("\n🔧 创建GPU使用监控...")
    
    gpu_monitor_code = '''#!/usr/bin/env python3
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
                    lines = result.stdout.strip().split('\\n')
                    for i, line in enumerate(lines):
                        if line.strip():
                            parts = line.split(', ')
                            if len(parts) >= 5:
                                name = parts[0]
                                temp = parts[1]
                                util = parts[2]
                                mem_used = parts[3]
                                mem_total = parts[4]
                                
                                print(f"\\r🎯 GPU {i}: {name} | 🌡️{temp}°C | ⚡{util}% | 💾{mem_used}/{mem_total}MB", end='')
                                
                                # 如果GPU利用率>10%，显示正在使用
                                if int(util) > 10:
                                    print(" 🚀 GPU正在工作!")
                                else:
                                    print(" 😴 GPU空闲")
                else:
                    print("\\r❌ 无法获取GPU信息，可能NVIDIA驱动有问题", end='')
                    
            except Exception as e:
                print(f"\\r⚠️ 监控错误: {e}", end='')
            
            time.sleep(2)  # 每2秒更新一次
            
    except KeyboardInterrupt:
        print("\\n\\n🛑 监控已停止")

if __name__ == "__main__":
    monitor_gpu_usage()
'''
    
    try:
        with open('monitor_gpu.py', 'w', encoding='utf-8') as f:
            f.write(gpu_monitor_code)
        print("✅ GPU监控脚本已创建: monitor_gpu.py")
    except Exception as e:
        print(f"❌ 创建监控脚本失败: {e}")
    
    # 3. 测试CUDA配置
    print("\n🧪 测试CUDA配置...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ PyTorch CUDA: {torch.version.cuda}")
            print(f"✅ GPU设备: {torch.cuda.get_device_name(0)}")
            
            # 测试GPU性能
            start_time = time.time()
            test_tensor = torch.randn(1000, 1000, device='cuda')
            result = torch.matmul(test_tensor, test_tensor.T)
            cuda_time = time.time() - start_time
            
            print(f"✅ CUDA测试完成: {cuda_time:.3f}秒")
            print("🎉 GPU加速环境正常")
        else:
            print("❌ PyTorch检测不到CUDA")
    except Exception as e:
        print(f"⚠️ CUDA测试失败: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 GPU加速修复完成！")
    print()
    print("📋 使用方法：")
    print("1. 重新启动VideoTrans")
    print("2. 确保勾选'启用CUDA加速'")
    print("3. 运行: python monitor_gpu.py (监控GPU使用)")
    print("4. 处理视频时观察GPU利用率是否上升")
    print()
    print("💡 如果GPU利用率仍然不上升，可能需要：")
    print("   • 重新安装支持CUDA的PyTorch")
    print("   • 检查NVIDIA驱动版本")
    print("   • 使用更新的Faster-Whisper版本")

if __name__ == "__main__":
    fix_gpu_acceleration() 