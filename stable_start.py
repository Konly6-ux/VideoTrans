#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
稳定启动脚本
避免调试器相关问题，直接启动主程序
"""

import os
import sys
import platform
import signal

def setup_environment():
    """设置基础环境"""
    print("🔧 设置基础环境...")
    
    # 设置环境变量
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # Windows特定设置
    if platform.system() == "Windows":
        os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
        os.environ["TORCH_USE_CUDA_DSA"] = "1"
        # 禁用调试器相关设置
        os.environ["PYTHONUNBUFFERED"] = "1"
    
    print("✅ 环境设置完成")

def signal_handler(signum, frame):
    """信号处理器"""
    print(f"\n⚠️ 收到信号 {signum}，正在安全退出...")
    sys.exit(0)

def main():
    """主函数"""
    print("🚀 Mimi定制版1.0 稳定启动器")
    print("=" * 50)
    
    # 设置信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 设置环境
    setup_environment()
    
    # 检测CUDA
    print("🔍 检测CUDA环境...")
    try:
        import torch
        if torch.cuda.is_available():
            print("✅ 检测到PyTorch CUDA支持")
            os.environ['CUDA_VISIBLE_DEVICES'] = '0'
        else:
            print("⚠️ 未检测到CUDA环境，将使用CPU模式")
    except ImportError:
        print("❌ PyTorch未安装")
    
    # 启动主程序
    print("🚀 启动主程序...")
    
    try:
        # 导入必要的模块
        from PySide6.QtWidgets import QApplication
        from videotrans.mainwin import StartWindow
        
        # 创建应用程序
        app = QApplication(sys.argv)
        
        # 设置应用程序属性
        app.setQuitOnLastWindowClosed(True)
        
        # 创建启动窗口
        start_window = StartWindow()
        start_window.show()
        
        print("✅ 主程序启动成功")
        
        # 进入事件循环
        return app.exec()
        
    except Exception as e:
        print(f"❌ 主程序启动失败: {e}")
        print("💡 尝试备用启动方式...")
        
        try:
            # 备用启动方式：直接执行sp.py
            with open('sp.py', 'r', encoding='utf-8') as f:
                code = f.read()
            exec(code)
        except Exception as e2:
            print(f"❌ 备用启动也失败: {e2}")
            return False
    
    return True

if __name__ == "__main__":
    try:
        exit_code = main()
        if exit_code != 0:
            print(f"❌ 程序异常退出，退出码: {exit_code}")
            sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断程序")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 程序异常: {e}")
        sys.exit(1) 