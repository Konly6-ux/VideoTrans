
# Windows兼容性修复
import os
import sys
import platform
import multiprocessing

def apply_windows_compatibility_fix():
    """应用Windows系统兼容性修复"""
    if platform.system() == "Windows":
        print("[CONFIG] 应用Windows兼容性修复...")
        
        # 1. 多进程启动方法设置
        try:
            multiprocessing.set_start_method('spawn', force=True)
            print("[OK] 多进程启动方法设置为spawn")
        except RuntimeError as e:
            print(f"[WARN] 多进程设置: {e}")
        
        # 2. 环境变量优化
        os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
        os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        
        # Windows特定的CUDA优化
        os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
        os.environ["TORCH_USE_CUDA_DSA"] = "1"
        
        # CPU线程优化
        cpu_count = os.cpu_count() or 4
        os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))
        os.environ['MKL_NUM_THREADS'] = '1'
        
        # 3. 路径处理优化
        import pathlib
        for dir_name in ['tmp', 'models', 'output', 'logs']:
            pathlib.Path(dir_name).mkdir(exist_ok=True)
        
        print("[OK] Windows兼容性修复完成")

# 自动应用修复
if __name__ == "__main__":
    apply_windows_compatibility_fix()
