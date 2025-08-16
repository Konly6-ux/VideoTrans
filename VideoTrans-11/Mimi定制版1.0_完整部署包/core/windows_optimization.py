# Windows系统优化配置
import os
import platform
import multiprocessing

def apply_windows_optimizations():
    """应用Windows系统优化"""
    if platform.system() != "Windows":
        return
    
    print("🪟 应用Windows系统优化...")
    
    # 1. 环境变量优化
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
    os.environ["TORCH_USE_CUDA_DSA"] = "1"
    
    # 2. 多进程设置
    try:
        multiprocessing.set_start_method('spawn', force=True)
        print("[OK] 多进程启动方法设置为spawn")
    except RuntimeError as e:
        print(f"[WARN] 多进程设置: {e}")
    
    # 3. CPU线程优化
    cpu_count = os.cpu_count() or 4
    os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))
    os.environ['MKL_NUM_THREADS'] = '1'
    
    # 4. 路径处理优化
    import pathlib
    for dir_name in ['tmp', 'models', 'output', 'logs', 'cache']:
        pathlib.Path(dir_name).mkdir(exist_ok=True)
    
    print("[OK] Windows系统优化完成")

def setup_windows_ssl():
    """设置Windows SSL配置"""
    if platform.system() != "Windows":
        return
    
    print("[LOCK] 设置Windows SSL配置...")
    
    # SSL证书验证修复
    import ssl
    import urllib3
    
    # 禁用SSL警告
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # 设置SSL上下文
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    print("[OK] Windows SSL配置完成")

# 自动应用优化
if __name__ == "__main__":
    apply_windows_optimizations()
    setup_windows_ssl()
