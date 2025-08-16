#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg CUDA加速检测和修复工具
解决FFmpeg不使用GPU加速的问题
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
import json

def check_ffmpeg_cuda_support():
    """检查FFmpeg是否支持CUDA"""
    print("🔍 检查FFmpeg CUDA支持...")
    
    try:
        # 检查FFmpeg版本和CUDA支持
        result = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            output = result.stdout.lower()
            
            # 检查NVIDIA编码器
            nvenc_support = 'h264_nvenc' in output or 'hevc_nvenc' in output
            cuda_support = 'cuda' in output
            
            print(f"✅ FFmpeg可用")
            print(f"🎮 NVIDIA编码器支持: {nvenc_support}")
            print(f"🔧 CUDA支持: {cuda_support}")
            
            if nvenc_support:
                print("✅ 检测到NVIDIA GPU编码器支持")
                return True
            else:
                print("❌ 未检测到NVIDIA GPU编码器")
                return False
        else:
            print("❌ FFmpeg不可用")
            return False
            
    except Exception as e:
        print(f"❌ 检查FFmpeg失败: {e}")
        return False

def check_nvidia_driver():
    """检查NVIDIA驱动"""
    print("\n🔧 检查NVIDIA驱动...")
    
    try:
        if platform.system() == 'Windows':
            result = subprocess.run(['nvidia-smi'], 
                                  capture_output=True, text=True, shell=True)
        else:
            result = subprocess.run(['nvidia-smi'], 
                                  capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ NVIDIA驱动可用")
            return True
        else:
            print("❌ NVIDIA驱动不可用")
            return False
            
    except Exception as e:
        print(f"❌ 检查NVIDIA驱动失败: {e}")
        return False

def test_ffmpeg_cuda_encoding():
    """测试FFmpeg CUDA编码"""
    print("\n🧪 测试FFmpeg CUDA编码...")
    
    # 创建测试视频
    test_input = "test_input.mp4"
    test_output = "test_output_cuda.mp4"
    
    try:
        # 生成测试视频
        subprocess.run([
            'ffmpeg', '-y', '-f', 'lavfi', '-i', 'testsrc=duration=5:size=320x240:rate=1',
            '-c:v', 'libx264', test_input
        ], capture_output=True, check=True)
        
        # 测试CUDA编码
        result = subprocess.run([
            'ffmpeg', '-y', '-i', test_input,
            '-c:v', 'h264_nvenc', '-preset', 'fast',
            test_output
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ CUDA编码测试成功")
            
            # 检查输出文件
            if os.path.exists(test_output):
                file_size = os.path.getsize(test_output)
                print(f"📁 输出文件大小: {file_size} bytes")
                
                # 清理测试文件
                os.remove(test_input)
                os.remove(test_output)
                
                return True
            else:
                print("❌ 输出文件未生成")
                return False
        else:
            print(f"❌ CUDA编码测试失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ CUDA编码测试异常: {e}")
        return False

def fix_ffmpeg_cuda_config():
    """修复FFmpeg CUDA配置"""
    print("\n🔧 修复FFmpeg CUDA配置...")
    
    # 检查配置文件
    config_files = [
        "videotrans/configure/config.py",
        "mimi_custom/cfg.json",
        "temp_build/videotrans/configure/config.py"
    ]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            print(f"📝 修复配置文件: {config_file}")
            
            if config_file.endswith('.py'):
                # Python配置文件
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 替换cuda_decode设置
                    content = content.replace('"cuda_decode":False', '"cuda_decode":True')
                    content = content.replace('"cuda_decode": False', '"cuda_decode": True')
                    
                    with open(config_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    print(f"✅ 已修复: {config_file}")
                    
                except Exception as e:
                    print(f"❌ 修复失败: {config_file} - {e}")
            
            elif config_file.endswith('.json'):
                # JSON配置文件
                try:
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                    
                    config['cuda_decode'] = True
                    
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(config, f, indent=2, ensure_ascii=False)
                    
                    print(f"✅ 已修复: {config_file}")
                    
                except Exception as e:
                    print(f"❌ 修复失败: {config_file} - {e}")

def create_ffmpeg_cuda_wrapper():
    """创建FFmpeg CUDA包装器"""
    print("\n📦 创建FFmpeg CUDA包装器...")
    
    wrapper_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg CUDA包装器
自动启用CUDA加速的FFmpeg调用
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_ffmpeg_with_cuda(args):
    """使用CUDA加速运行FFmpeg"""
    
    # 检查CUDA可用性
    cuda_available = False
    try:
        import torch
        cuda_available = torch.cuda.is_available()
    except:
        pass
    
    # 构建FFmpeg命令
    cmd = ['ffmpeg', '-hide_banner', '-ignore_unknown', '-y']
    
    # 如果CUDA可用，添加硬件加速
    if cuda_available:
        # 查找输入文件位置
        input_index = -1
        for i, arg in enumerate(args):
            if arg == '-i' and i + 1 < len(args):
                input_index = i
                break
        
        if input_index >= 0:
            # 在输入文件前添加CUDA硬件加速
            args.insert(input_index, 'cuda')
            args.insert(input_index, '-hwaccel')
            print("[CUDA] 启用FFmpeg CUDA硬件加速")
    
    cmd.extend(args)
    
    # 执行命令
    creationflags = 0
    if platform.system() == 'Windows':
        creationflags = subprocess.CREATE_NO_WINDOW
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, 
                              creationflags=creationflags, timeout=300)
        return result
    except Exception as e:
        print(f"FFmpeg执行失败: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python ffmpeg_cuda_wrapper.py [ffmpeg参数...]")
        sys.exit(1)
    
    args = sys.argv[1:]
    result = run_ffmpeg_with_cuda(args)
    
    if result:
        sys.exit(result.returncode)
    else:
        sys.exit(1)
'''
    
    with open('ffmpeg_cuda_wrapper.py', 'w', encoding='utf-8') as f:
        f.write(wrapper_content)
    
    print("✅ 已创建FFmpeg CUDA包装器: ffmpeg_cuda_wrapper.py")

def main():
    """主函数"""
    print("🎯 FFmpeg CUDA加速检测和修复工具")
    print("=" * 50)
    
    # 1. 检查NVIDIA驱动
    nvidia_ok = check_nvidia_driver()
    
    # 2. 检查FFmpeg CUDA支持
    ffmpeg_ok = check_ffmpeg_cuda_support()
    
    # 3. 测试CUDA编码
    if nvidia_ok and ffmpeg_ok:
        cuda_test_ok = test_ffmpeg_cuda_encoding()
    else:
        cuda_test_ok = False
    
    # 4. 修复配置
    fix_ffmpeg_cuda_config()
    
    # 5. 创建包装器
    create_ffmpeg_cuda_wrapper()
    
    # 6. 输出结果
    print("\n" + "=" * 50)
    print("📊 检测结果:")
    print(f"   NVIDIA驱动: {'✅ 正常' if nvidia_ok else '❌ 异常'}")
    print(f"   FFmpeg CUDA: {'✅ 正常' if ffmpeg_ok else '❌ 异常'}")
    print(f"   CUDA编码测试: {'✅ 正常' if cuda_test_ok else '❌ 异常'}")
    
    if nvidia_ok and ffmpeg_ok and cuda_test_ok:
        print("\n🎉 FFmpeg CUDA加速配置完成！")
        print("💡 现在FFmpeg将自动使用GPU加速")
    else:
        print("\n⚠️ FFmpeg CUDA加速配置存在问题")
        print("💡 建议:")
        print("   1. 更新NVIDIA驱动")
        print("   2. 安装支持CUDA的FFmpeg版本")
        print("   3. 检查GPU是否支持NVENC")

if __name__ == "__main__":
    main() 