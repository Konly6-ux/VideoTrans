#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速启动脚本
直接启动主程序，避免复杂的依赖检查
"""

import os
import sys
import platform

def setup_basic_environment():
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

def detect_cuda_simple():
    """简单检测CUDA"""
    print("[SEARCH] 检测CUDA环境...")
    
    try:
        import torch
        if torch.cuda.is_available():
            print("[OK] 检测到PyTorch CUDA支持")
            return True
        else:
            print("[ERROR] PyTorch CUDA不可用")
            return False
    except ImportError:
        print("[ERROR] PyTorch未安装")
        return False

def main():
    """主函数"""
    print("[START] Mimi定制版1.0 快速启动器")
    print("=" * 50)
    
    # 设置环境
    setup_basic_environment()
    
    # 检测CUDA
    cuda_available = detect_cuda_simple()
    if cuda_available:
        print("[OK] CUDA环境已就绪，将使用GPU加速")
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    else:
        print("[WARN] 未检测到CUDA环境，将使用CPU模式")
    
    # 直接启动主程序
    print("[START] 启动主程序...")
    
    try:
        # 导入并运行主程序
        from PySide6.QtWidgets import QApplication
        from videotrans.mainwin import StartWindow
        
        app = QApplication(sys.argv)
        start_window = StartWindow()
        start_window.show()
        
        print("[OK] 主程序启动成功")
        sys.exit(app.exec())
        
    except Exception as e:
        print(f"[ERROR] 主程序启动失败: {e}")
        print("[TIP] 尝试使用备用启动方式...")
        
        try:
            # 备用启动方式
            exec(open('sp.py').read())
        except Exception as e2:
            print(f"[ERROR] 备用启动也失败: {e2}")
            return False
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[WARN] 用户中断程序")
    except Exception as e:
        print(f"[ERROR] 程序异常: {e}")
        input("按回车键退出...") 