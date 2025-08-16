#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的程序启动脚本
避免复杂的依赖问题，专注于核心功能
"""

import os
import sys
import platform
import subprocess
import time
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_environment():
    """设置基础环境"""
    print("[CONFIG] 设置基础环境...")
    
    # 设置环境变量
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # Windows特定设置
    if platform.system() == "Windows":
        os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
        os.environ["TORCH_USE_CUDA_DSA"] = "1"
    
    print("[OK] 环境设置完成")

def check_core_dependencies():
    """检查核心依赖"""
    print("[SEARCH] 检查核心依赖...")
    
    core_packages = [
        ('requests', 'requests'),
        ('numpy', 'numpy'),
        ('PySide6', 'PySide6.QtWidgets'),
        ('pydub', 'pydub'),
        ('soundfile', 'soundfile'),
        ('opencv-python', 'cv2')
    ]
    
    missing_packages = []
    
    for package_name, import_name in core_packages:
        try:
            __import__(import_name)
            print(f"[OK] {package_name} 已安装")
        except ImportError:
            missing_packages.append(package_name)
            print(f"[ERROR] {package_name} 缺失")
    
    if missing_packages:
        print(f"[WARN] 缺少核心包: {', '.join(missing_packages)}")
        return False
    else:
        print("[OK] 所有核心依赖已满足")
        return True

def detect_cuda_environment():
    """检测CUDA环境"""
    print("[SEARCH] 检测CUDA环境...")
    
    try:
        # 检测GPU
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0 and result.stdout.strip():
            gpu_lines = result.stdout.strip().split('\n')
            gpu_info = []
            
            for line in gpu_lines:
                if line.strip():
                    parts = line.split(',')
                    if len(parts) >= 3:
                        gpu_info.append({
                            'name': parts[0].strip(),
                            'memory': parts[1].strip(),
                            'driver': parts[2].strip()
                        })
            
            if gpu_info:
                print(f"[OK] 检测到 {len(gpu_info)} 个NVIDIA GPU:")
                for i, gpu in enumerate(gpu_info):
                    print(f"   GPU {i+1}: {gpu['name']} ({gpu['memory']}MB, 驱动: {gpu['driver']})")
                
                # 检测CUDA
                cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
                if cuda_home:
                    print(f"[OK] 检测到CUDA环境变量: {cuda_home}")
                    return True
                
                # 检查PyTorch CUDA
                try:
                    import torch
                    if torch.cuda.is_available():
                        print("[OK] 检测到PyTorch CUDA支持")
                        return True
                except ImportError:
                    pass
                
                print("[ERROR] 未检测到CUDA环境")
                return False
            else:
                print("[ERROR] 未检测到NVIDIA GPU")
                return False
        else:
            print("[ERROR] nvidia-smi命令执行失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] CUDA检测失败: {e}")
        return False

def start_main_application():
    """启动主应用程序"""
    print("[START] 启动主应用程序...")
    
    try:
        # 导入主程序模块
        from videotrans.mainwin import StartWindow
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import QTimer
        
        # 创建Qt应用程序
        app = QApplication(sys.argv)
        
        # 创建启动窗口
        start_window = StartWindow()
        start_window.show()
        
        print("[OK] 主应用程序启动成功")
        
        # 进入事件循环
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"[ERROR] 主应用程序启动失败: {e}")
        logger.error(f"启动失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] Mimi定制版1.0 简化启动器")
    print("=" * 50)
    
    # 1. 设置环境
    setup_environment()
    
    # 2. 检查依赖
    if not check_core_dependencies():
        print("[ERROR] 核心依赖检查失败，程序无法启动")
        return False
    
    # 3. 检测CUDA
    cuda_available = detect_cuda_environment()
    if cuda_available:
        print("[OK] CUDA环境已就绪，将使用GPU加速")
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    else:
        print("[WARN] 未检测到CUDA环境，将使用CPU模式")
    
    # 4. 启动主程序
    return start_main_application()

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("[ERROR] 程序启动失败")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n[WARN] 用户中断程序")
        sys.exit(0)
    except Exception as e:
        print(f"[ERROR] 程序异常: {e}")
        logger.error(f"程序异常: {e}")
        sys.exit(1) 