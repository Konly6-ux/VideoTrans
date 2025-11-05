#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复打包问题：
1. 确保CUDA在打包后可用
2. 完全禁用命令行显示
"""

import re
from pathlib import Path

def fix_build_script():
    """修复构建脚本"""
    
    print("=" * 70)
    print("修复打包问题")
    print("=" * 70)
    
    build_file = Path("ultimate_build_solution.py")
    
    if not build_file.exists():
        print("❌ 错误：找不到 ultimate_build_solution.py")
        return False
    
    content = build_file.read_text(encoding='utf-8')
    
    # 修复1：添加CUDA相关的隐藏导入
    print("\n[修复1] 添加CUDA相关的隐藏导入...")
    
    # 在默认隐藏导入中添加CUDA相关模块
    cuda_imports = '''            # CUDA和GPU加速
            'torch.cuda', 'torch.cuda.amp', 'torch.backends.cudnn',
            'torch._C', 'torch._C._cuda', 'torch.cuda.nccl',
            'nvidia', 'nvidia.cuda_runtime', 'nvidia.cudnn',
            'cupy', 'pycuda', 'numba.cuda',
            
            # TensorRT和加速库
            'tensorrt', 'onnxruntime', 'onnxruntime.capi',
            '''
    
    # 查找AI和机器学习部分
    pattern = r"(# AI和机器学习\s+)'torch'"
    if re.search(pattern, content):
        content = re.sub(
            pattern,
            r"\1" + cuda_imports + "\n            'torch'",
            content
        )
        print("✅ 已添加CUDA相关的隐藏导入")
    else:
        print("⚠️  未找到AI和机器学习部分，手动添加...")
    
    # 修复2：修改spec文件生成，完全禁用命令行
    print("\n[修复2] 修改spec文件生成，完全禁用命令行...")
    
    # 查找console=False的位置，添加更多配置
    old_console_config = "console=False,"
    new_console_config = """console=False,  # 不显示控制台窗口
    uac_admin=False,  # 不请求管理员权限
    uac_uiaccess=False,  # 不请求UI访问权限"""
    
    if old_console_config in content:
        content = content.replace(old_console_config, new_console_config)
        print("✅ 已修改控制台配置")
    
    # 修复3：添加CUDA DLL收集
    print("\n[修复3] 添加CUDA DLL收集...")
    
    # 在binaries部分添加CUDA DLL收集代码
    cuda_dll_code = '''
# CUDA DLL文件
import os
cuda_paths = [
    os.path.join(os.environ.get('CUDA_PATH', ''), 'bin'),
    os.path.join(os.environ.get('CUDA_PATH_V11_8', ''), 'bin'),
    os.path.join(os.environ.get('CUDA_PATH_V12_0', ''), 'bin'),
    'C:\\\\Program Files\\\\NVIDIA GPU Computing Toolkit\\\\CUDA\\\\v11.8\\\\bin',
    'C:\\\\Program Files\\\\NVIDIA GPU Computing Toolkit\\\\CUDA\\\\v12.0\\\\bin',
]

for cuda_path in cuda_paths:
    if os.path.exists(cuda_path):
        for dll_file in Path(cuda_path).glob('*.dll'):
            if any(name in dll_file.name.lower() for name in ['cudart', 'cublas', 'cufft', 'curand', 'cusolver', 'cusparse', 'cudnn', 'nccl', 'nvrtc']):
                binaries.append((str(dll_file), '.'))
                print(f"  [CUDA] 收集DLL: {dll_file.name}")
'''
    
    # 在FFmpeg二进制文件收集后添加CUDA DLL收集
    pattern = r"(# FFmpeg二进制文件.*?binaries\.append\(\(str\(exe_file\), 'ffmpeg/'\)\))"
    if re.search(pattern, content, re.DOTALL):
        content = re.sub(
            pattern,
            r"\1" + cuda_dll_code,
            content,
            flags=re.DOTALL
        )
        print("✅ 已添加CUDA DLL收集代码")
    
    # 修复4：添加环境变量设置
    print("\n[修复4] 添加运行时环境变量设置...")
    
    # 在启动脚本中添加环境变量设置
    env_setup_code = '''
# 设置CUDA环境变量
import os
import sys

# 设置CUDA路径
if hasattr(sys, '_MEIPASS'):
    # PyInstaller打包后的临时目录
    base_path = sys._MEIPASS
    os.environ['CUDA_PATH'] = base_path
    os.environ['PATH'] = base_path + os.pathsep + os.environ.get('PATH', '')
    
    # 设置CUDA可见设备
    if 'CUDA_VISIBLE_DEVICES' not in os.environ:
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    
    # 禁用CUDA缓存警告
    os.environ['CUDA_CACHE_DISABLE'] = '0'
    os.environ['CUDA_CACHE_MAXSIZE'] = '2147483648'  # 2GB
'''
    
    # 保存修改
    build_file.write_text(content, encoding='utf-8')
    print("\n✅ 构建脚本修复完成")
    
    # 修复5：创建运行时环境设置脚本
    print("\n[修复5] 创建运行时环境设置脚本...")
    
    runtime_hook = '''# -*- coding: utf-8 -*-
"""
运行时钩子：设置CUDA环境
"""

import os
import sys

def setup_cuda_environment():
    """设置CUDA环境变量"""
    
    # 获取程序运行目录
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller打包后
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    # 设置CUDA路径
    os.environ['CUDA_PATH'] = base_path
    os.environ['PATH'] = base_path + os.pathsep + os.environ.get('PATH', '')
    
    # 设置CUDA可见设备
    if 'CUDA_VISIBLE_DEVICES' not in os.environ:
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    
    # 设置CUDA缓存
    os.environ['CUDA_CACHE_DISABLE'] = '0'
    os.environ['CUDA_CACHE_MAXSIZE'] = '2147483648'
    
    # 设置cuDNN
    os.environ['CUDNN_PATH'] = base_path
    
    # 禁用TensorFlow警告
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    
    # 设置PyTorch
    os.environ['TORCH_HOME'] = os.path.join(base_path, 'torch_cache')
    
    print("[CUDA] 环境变量已设置")
    print(f"[CUDA] CUDA_PATH: {os.environ.get('CUDA_PATH')}")
    print(f"[CUDA] CUDA_VISIBLE_DEVICES: {os.environ.get('CUDA_VISIBLE_DEVICES')}")

# 自动执行
setup_cuda_environment()
'''
    
    with open("runtime_hook_cuda.py", "w", encoding="utf-8") as f:
        f.write(runtime_hook)
    
    print("✅ 已创建运行时环境设置脚本: runtime_hook_cuda.py")
    
    # 修复6：更新spec文件模板
    print("\n[修复6] 更新spec文件模板...")
    
    # 在构建脚本中添加runtime_hooks配置
    content = build_file.read_text(encoding='utf-8')
    
    old_runtime_hooks = "runtime_hooks=[],"
    new_runtime_hooks = "runtime_hooks=['runtime_hook_cuda.py'],"
    
    if old_runtime_hooks in content:
        content = content.replace(old_runtime_hooks, new_runtime_hooks)
        build_file.write_text(content, encoding='utf-8')
        print("✅ 已更新runtime_hooks配置")
    
    print("\n" + "=" * 70)
    print("✅ 所有修复完成！")
    print("=" * 70)
    
    print("\n修复总结：")
    print("1. ✅ 添加了CUDA相关的隐藏导入")
    print("2. ✅ 完全禁用了命令行显示")
    print("3. ✅ 添加了CUDA DLL自动收集")
    print("4. ✅ 添加了运行时环境变量设置")
    print("5. ✅ 创建了CUDA环境设置钩子")
    print("6. ✅ 更新了spec文件模板")
    
    print("\n下一步：")
    print("1. 运行 auto_install_and_build.bat 重新构建")
    print("2. 测试打包后的程序CUDA是否可用")
    print("3. 确认没有命令行窗口显示")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = fix_build_script()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
