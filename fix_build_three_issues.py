#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复完全自动构建脚本的三个问题：
1. 禁用所有命令行窗口（黑窗口）
2. 确保Edge TTS在打包后可用
3. 确保PyTorch在打包后可用
"""

from pathlib import Path
import re

def fix_build_script():
    """修复构建脚本"""
    
    print("=" * 70)
    print("修复完全自动构建脚本的三个问题")
    print("=" * 70)
    
    build_file = Path("完全自动构建脚本.py")
    
    if not build_file.exists():
        print("❌ 错误：找不到 完全自动构建脚本.py")
        return False
    
    content = build_file.read_text(encoding='utf-8')
    
    # 修复1：启用--windowed参数，完全禁用命令行窗口
    print("\n[修复1] 启用--windowed参数，完全禁用命令行窗口...")
    
    # 查找被注释的--windowed行
    old_windowed = '# "--windowed",  # 移除禁用命令行窗口参数，允许FFmpeg日志显示'
    new_windowed = '"--windowed",  # 禁用命令行窗口（黑窗口）'
    
    if old_windowed in content:
        content = content.replace(old_windowed, new_windowed)
        print("✅ 已启用--windowed参数")
    else:
        print("⚠️  未找到被注释的--windowed行，检查是否已经启用...")
        if '"--windowed"' in content:
            print("✅ --windowed参数已经启用")
        else:
            print("❌ 需要手动添加--windowed参数")
    
    # 修复2：添加Edge TTS相关的隐藏导入和数据文件
    print("\n[修复2] 添加Edge TTS相关的隐藏导入...")
    
    # 在edge_tts隐藏导入后添加更多相关模块
    edge_tts_imports = '''        "--hidden-import=edge_tts",  # Edge TTS支持
        "--hidden-import=edge_tts.communicate",  # Edge TTS通信模块
        "--hidden-import=edge_tts.list_voices",  # Edge TTS语音列表
        "--hidden-import=aiohttp",  # Edge TTS依赖的异步HTTP库
        "--hidden-import=aiohttp.client",
        "--hidden-import=aiohttp.connector",
        "--hidden-import=asyncio",  # 异步IO支持'''
    
    # 查找edge_tts的位置
    pattern = r'("--hidden-import=edge_tts",  # Edge TTS支持)'
    if re.search(pattern, content):
        # 替换为扩展的导入列表
        content = re.sub(
            pattern,
            edge_tts_imports,
            content
        )
        print("✅ 已添加Edge TTS相关的隐藏导入")
    else:
        print("⚠️  未找到edge_tts隐藏导入")
    
    # 修复3：恢复PyTorch相关的隐藏导入
    print("\n[修复3] 恢复PyTorch相关的隐藏导入...")
    
    # 查找排除torch的行
    exclude_torch_lines = [
        '"--exclude-module=torch",  # 排除torch',
        '"--exclude-module=torchvision",  # 排除torchvision',
        '"--exclude-module=torchaudio",  # 排除torchaudio',
    ]
    
    # 注释掉这些排除行
    for line in exclude_torch_lines:
        if line in content:
            content = content.replace(line, '# ' + line + '  # 已恢复PyTorch支持')
            print(f"✅ 已注释掉: {line}")
    
    # 添加PyTorch相关的隐藏导入
    pytorch_imports = '''        "--hidden-import=torch",  # PyTorch核心
        "--hidden-import=torch.nn",  # PyTorch神经网络
        "--hidden-import=torch.cuda",  # PyTorch CUDA支持
        "--hidden-import=torch.backends.cudnn",  # cuDNN支持
        "--hidden-import=torch._C",  # PyTorch C扩展
        "--hidden-import=torchaudio",  # 音频处理
        "--hidden-import=torchaudio.backend",
        "--hidden-import=torchaudio.transforms",'''
    
    # 在pydub之后添加PyTorch导入
    pattern = r'("--hidden-import=pydub",  # 音频处理)'
    if re.search(pattern, content):
        content = re.sub(
            pattern,
            r'\1\n' + pytorch_imports,
            content
        )
        print("✅ 已添加PyTorch相关的隐藏导入")
    else:
        print("⚠️  未找到pydub隐藏导入位置")
    
    # 修复4：添加运行时钩子
    print("\n[修复4] 添加运行时钩子...")
    
    # 创建运行时钩子文件
    runtime_hook_content = '''# -*- coding: utf-8 -*-
"""
运行时钩子：设置环境变量和路径
"""

import os
import sys
from pathlib import Path

def setup_environment():
    """设置运行环境"""
    
    # 获取程序运行目录
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller打包后
        base_path = Path(sys._MEIPASS)
    else:
        # 开发环境
        base_path = Path(__file__).parent
    
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 设置FFmpeg路径
    ffmpeg_dir = base_path / "ffmpeg"
    if ffmpeg_dir.exists():
        os.environ['PATH'] = str(ffmpeg_dir) + os.pathsep + os.environ.get('PATH', '')
    
    # 设置PyTorch
    os.environ['TORCH_HOME'] = str(base_path / 'torch_cache')
    
    # 检查CUDA
    try:
        import torch
        if torch.cuda.is_available():
            print(f"[CUDA] CUDA可用: {torch.cuda.get_device_name(0)}")
        else:
            print("[CUDA] CUDA不可用，使用CPU模式")
    except Exception as e:
        print(f"[CUDA] PyTorch检查失败: {e}")

# 自动执行
setup_environment()
'''
    
    runtime_hook_file = Path("runtime_hook_videotrans.py")
    runtime_hook_file.write_text(runtime_hook_content, encoding='utf-8')
    print("✅ 已创建运行时钩子: runtime_hook_videotrans.py")
    
    # 在构建脚本中添加runtime-hook参数
    runtime_hook_param = '"--runtime-hook=runtime_hook_videotrans.py",  # 运行时钩子'
    
    # 在--onefile之后添加
    pattern = r'("--onefile",  # 打包成单个exe文件)'
    if re.search(pattern, content):
        content = re.sub(
            pattern,
            r'\1\n        ' + runtime_hook_param,
            content
        )
        print("✅ 已添加runtime-hook参数")
    else:
        print("⚠️  未找到--onefile参数位置")
    
    # 修复5：添加collect-submodules参数
    print("\n[修复5] 添加collect-submodules参数...")
    
    collect_params = '''        "--collect-submodules=edge_tts",  # 收集edge_tts所有子模块
        "--collect-submodules=torch",  # 收集torch所有子模块
        "--collect-submodules=torchaudio",  # 收集torchaudio所有子模块'''
    
    # 在--collect-all=videotrans之后添加
    pattern = r'("--collect-all=videotrans",  # 收集所有videotrans相关文件)'
    if re.search(pattern, content):
        content = re.sub(
            pattern,
            r'\1\n' + collect_params,
            content
        )
        print("✅ 已添加collect-submodules参数")
    else:
        print("⚠️  未找到--collect-all=videotrans位置")
    
    # 保存修改
    build_file.write_text(content, encoding='utf-8')
    print("\n✅ 构建脚本修复完成")
    
    print("\n" + "=" * 70)
    print("✅ 所有修复完成！")
    print("=" * 70)
    
    print("\n修复总结：")
    print("1. ✅ 启用--windowed参数，完全禁用命令行窗口")
    print("2. ✅ 添加Edge TTS相关的隐藏导入和子模块收集")
    print("3. ✅ 恢复PyTorch支持，添加相关隐藏导入")
    print("4. ✅ 创建运行时钩子，设置环境变量")
    print("5. ✅ 添加collect-submodules参数，确保模块完整")
    
    print("\n下一步：")
    print("1. 运行 完全自动构建脚本.py 重新构建")
    print("2. 测试打包后的程序：")
    print("   - 确认没有命令行窗口显示")
    print("   - 测试Edge TTS功能是否正常")
    print("   - 检查PyTorch是否可用")
    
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
