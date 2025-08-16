#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans CUDA环境检测修复工具
完整检测和修复CUDA环境问题
"""

import os
import sys
import subprocess
import json
import datetime
import tempfile
import shutil
import platform
import ctypes
from pathlib import Path

def log(message, level="INFO"):
    """输出日志"""
    timestamp = datetime.datetime.now().strftime('%H:%M:%S')
    print(f"[{timestamp}] [{level}] {message}")

def run_command(cmd, timeout=300, check=True, shell=True):
    """运行命令"""
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            timeout=timeout,
            shell=shell
        )
        if check and result.returncode != 0:
            log(f"命令失败: {cmd}", "ERROR")
            log(f"错误: {result.stderr}", "ERROR")
            return False, result.stderr
        return True, result.stdout
    except subprocess.TimeoutExpired:
        log(f"命令超时: {cmd}", "ERROR")
        return False, "命令执行超时"
    except Exception as e:
        log(f"命令异常: {cmd} - {e}", "ERROR")
        return False, str(e)

def check_nvidia_driver():
    """检查NVIDIA驱动"""
    log("=" * 60)
    log("检查NVIDIA驱动")
    log("=" * 60)
    
    try:
        # 检查nvidia-smi命令
        success, output = run_command("nvidia-smi", check=False)
        if success:
            log("✅ NVIDIA驱动已安装")
            log(f"驱动信息:\n{output}")
            return True, output
        else:
            log("❌ NVIDIA驱动未安装或不可用")
            return False, output
    except Exception as e:
        log(f"❌ 检查NVIDIA驱动失败: {e}", "ERROR")
        return False, str(e)

def check_cuda_toolkit():
    """检查CUDA Toolkit"""
    log("\n" + "=" * 60)
    log("检查CUDA Toolkit")
    log("=" * 60)
    
    try:
        # 检查nvcc命令
        success, output = run_command("nvcc --version", check=False)
        if success:
            log("✅ CUDA Toolkit已安装")
            log(f"CUDA版本信息:\n{output}")
            return True, output
        else:
            log("❌ CUDA Toolkit未安装或不在PATH中")
            return False, output
    except Exception as e:
        log(f"❌ 检查CUDA Toolkit失败: {e}", "ERROR")
        return False, str(e)

def check_cuda_environment_variables():
    """检查CUDA环境变量"""
    log("\n" + "=" * 60)
    log("检查CUDA环境变量")
    log("=" * 60)
    
    cuda_vars = {
        'CUDA_PATH': 'CUDA安装路径',
        'CUDA_HOME': 'CUDA主目录',
        'PATH': '系统PATH'
    }
    
    issues = []
    for var, desc in cuda_vars.items():
        value = os.environ.get(var, '')
        if var == 'PATH':
            # 检查PATH中是否包含CUDA路径
            path_entries = value.split(os.pathsep)
            cuda_in_path = any('cuda' in entry.lower() for entry in path_entries)
            if cuda_in_path:
                log(f"✅ {desc}: 包含CUDA路径")
            else:
                log(f"❌ {desc}: 未包含CUDA路径", "WARNING")
                issues.append(f"{desc}未包含CUDA路径")
        else:
            if value:
                log(f"✅ {desc}: {value}")
            else:
                log(f"❌ {desc}: 未设置", "WARNING")
                issues.append(f"{desc}未设置")
    
    return len(issues) == 0, issues

def check_pytorch_cuda():
    """检查PyTorch CUDA支持"""
    log("\n" + "=" * 60)
    log("检查PyTorch CUDA支持")
    log("=" * 60)
    
    try:
        import torch
        
        log(f"PyTorch版本: {torch.__version__}")
        log(f"CUDA可用: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            log(f"CUDA版本: {torch.version.cuda}")
            log(f"GPU数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                log(f"GPU {i}: {torch.cuda.get_device_name(i)}")
                log(f"GPU {i} 显存: {torch.cuda.get_device_properties(i).total_memory / 1024**3:.1f}GB")
            
            # 测试GPU计算
            try:
                device = torch.device('cuda')
                x = torch.randn(100, 100).to(device)
                y = torch.randn(100, 100).to(device)
                z = torch.mm(x, y)
                log("✅ GPU计算测试成功")
                return True, "PyTorch CUDA支持正常"
            except Exception as e:
                log(f"❌ GPU计算测试失败: {e}", "ERROR")
                return False, f"GPU计算测试失败: {e}"
        else:
            log("❌ PyTorch无法使用CUDA", "ERROR")
            return False, "PyTorch CUDA不可用"
            
    except ImportError:
        log("❌ PyTorch未安装", "ERROR")
        return False, "PyTorch未安装"
    except Exception as e:
        log(f"❌ 检查PyTorch CUDA失败: {e}", "ERROR")
        return False, str(e)

def check_numpy_compatibility():
    """检查NumPy兼容性"""
    log("\n" + "=" * 60)
    log("检查NumPy兼容性")
    log("=" * 60)
    
    try:
        import numpy as np
        version = np.__version__
        log(f"NumPy版本: {version}")
        
        if version.startswith('2.'):
            log("❌ 检测到NumPy 2.x版本，需要降级到1.x", "WARNING")
            return False, f"NumPy版本不兼容: {version}"
        else:
            log("✅ NumPy版本兼容")
            return True, f"NumPy版本兼容: {version}"
            
    except ImportError:
        log("❌ NumPy未安装", "ERROR")
        return False, "NumPy未安装"
    except Exception as e:
        log(f"❌ 检查NumPy失败: {e}", "ERROR")
        return False, str(e)

def check_ffmpeg():
    """检查FFmpeg"""
    log("\n" + "=" * 60)
    log("检查FFmpeg")
    log("=" * 60)
    
    try:
        success, output = run_command("ffmpeg -version", check=False)
        if success:
            log("✅ FFmpeg已安装")
            # 提取版本信息
            lines = output.split('\n')
            for line in lines:
                if 'ffmpeg version' in line:
                    log(f"FFmpeg版本: {line}")
                    break
            return True, output
        else:
            log("❌ FFmpeg未安装或不在PATH中", "WARNING")
            return False, "FFmpeg未找到"
    except Exception as e:
        log(f"❌ 检查FFmpeg失败: {e}", "ERROR")
        return False, str(e)

def check_audio_libraries():
    """检查音频处理库"""
    log("\n" + "=" * 60)
    log("检查音频处理库")
    log("=" * 60)
    
    libraries = {
        'pydub': '音频处理库',
        'edge_tts': 'Edge TTS库',
        'aiohttp': '异步HTTP库',
        'soundfile': '音频文件处理库',
        'librosa': '音频分析库'
    }
    
    results = {}
    for lib, desc in libraries.items():
        try:
            module = __import__(lib)
            version = getattr(module, '__version__', '未知版本')
            log(f"✅ {desc}: {version}")
            results[lib] = True
        except ImportError:
            log(f"❌ {desc}: 未安装", "WARNING")
            results[lib] = False
        except Exception as e:
            log(f"❌ {desc}: 检查失败 - {e}", "ERROR")
            results[lib] = False
    
    return results

def fix_numpy_compatibility():
    """修复NumPy兼容性问题"""
    log("\n" + "=" * 60)
    log("修复NumPy兼容性")
    log("=" * 60)
    
    try:
        import numpy as np
        version = np.__version__
        
        if version.startswith('2.'):
            log("检测到NumPy 2.x版本，正在降级到1.x...")
            
            # 卸载当前版本
            success, output = run_command("pip uninstall numpy -y", check=False)
            if success:
                log("✅ 卸载NumPy 2.x成功")
            else:
                log("❌ 卸载NumPy失败", "ERROR")
                return False
            
            # 安装兼容版本
            success, output = run_command("pip install numpy==1.24.3", check=False)
            if success:
                log("✅ 安装NumPy 1.24.3成功")
                return True
            else:
                log("❌ 安装NumPy失败", "ERROR")
                return False
        else:
            log("NumPy版本已兼容，无需修复")
            return True
            
    except Exception as e:
        log(f"❌ 修复NumPy失败: {e}", "ERROR")
        return False

def install_missing_libraries():
    """安装缺失的库"""
    log("\n" + "=" * 60)
    log("安装缺失的库")
    log("=" * 60)
    
    required_libraries = [
        'pydub',
        'edge_tts',
        'aiohttp',
        'soundfile',
        'librosa'
    ]
    
    for lib in required_libraries:
        try:
            __import__(lib)
            log(f"✅ {lib} 已安装")
        except ImportError:
            log(f"正在安装 {lib}...")
            success, output = run_command(f"pip install {lib}", check=False)
            if success:
                log(f"✅ {lib} 安装成功")
            else:
                log(f"❌ {lib} 安装失败", "ERROR")

def test_tts_functionality():
    """测试TTS功能"""
    log("\n" + "=" * 60)
    log("测试TTS功能")
    log("=" * 60)
    
    try:
        import asyncio
        import edge_tts
        
        async def test_tts():
            try:
                communicate = edge_tts.Communicate("Hello World", "en-US-AriaNeural")
                await communicate.save("test_tts.wav")
                return True, "TTS测试成功"
            except Exception as e:
                return False, f"TTS测试失败: {e}"
        
        # 运行异步测试
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            success, message = loop.run_until_complete(test_tts())
            if success:
                log("✅ TTS功能测试成功")
                # 清理测试文件
                if os.path.exists("test_tts.wav"):
                    os.remove("test_tts.wav")
            else:
                log(f"❌ TTS功能测试失败: {message}", "ERROR")
            return success, message
        finally:
            loop.close()
            
    except ImportError:
        log("❌ Edge TTS未安装", "ERROR")
        return False, "Edge TTS未安装"
    except Exception as e:
        log(f"❌ TTS测试失败: {e}", "ERROR")
        return False, str(e)

def generate_system_info():
    """生成系统信息"""
    log("\n" + "=" * 60)
    log("系统信息")
    log("=" * 60)
    
    info = {
        'platform': platform.platform(),
        'python_version': sys.version,
        'architecture': platform.architecture(),
        'processor': platform.processor(),
        'machine': platform.machine()
    }
    
    for key, value in info.items():
        log(f"{key}: {value}")
    
    return info

def generate_comprehensive_report():
    """生成综合报告"""
    log("\n" + "=" * 60)
    log("生成综合报告")
    log("=" * 60)
    
    report = {
        'timestamp': datetime.datetime.now().isoformat(),
        'system_info': generate_system_info(),
        'nvidia_driver': check_nvidia_driver(),
        'cuda_toolkit': check_cuda_toolkit(),
        'cuda_env_vars': check_cuda_environment_variables(),
        'pytorch_cuda': check_pytorch_cuda(),
        'numpy_compatibility': check_numpy_compatibility(),
        'ffmpeg': check_ffmpeg(),
        'audio_libraries': check_audio_libraries(),
        'tts_functionality': test_tts_functionality()
    }
    
    # 保存报告
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"cuda_environment_report_{timestamp}.json"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    log(f"✅ 报告已保存到: {report_file}")
    
    # 生成修复建议
    log("\n" + "=" * 60)
    log("修复建议")
    log("=" * 60)
    
    issues = []
    if not report['nvidia_driver'][0]:
        issues.append("安装NVIDIA驱动")
    if not report['cuda_toolkit'][0]:
        issues.append("安装CUDA Toolkit")
    if not report['pytorch_cuda'][0]:
        issues.append("安装支持CUDA的PyTorch")
    if not report['numpy_compatibility'][0]:
        issues.append("修复NumPy兼容性")
    if not report['ffmpeg'][0]:
        issues.append("安装FFmpeg")
    if not report['tts_functionality'][0]:
        issues.append("修复TTS功能")
    
    if issues:
        log("需要修复的问题:")
        for i, issue in enumerate(issues, 1):
            log(f"  {i}. {issue}")
    else:
        log("✅ 所有检查都通过，环境配置正常")
    
    return report

def main():
    """主函数"""
    log("VideoTrans CUDA环境检测修复工具")
    log("=" * 60)
    
    # 生成综合报告
    report = generate_comprehensive_report()
    
    # 询问是否自动修复
    log("\n" + "=" * 60)
    log("自动修复选项")
    log("=" * 60)
    
    try:
        choice = input("是否自动修复发现的问题? (y/n): ").lower().strip()
        if choice == 'y':
            log("开始自动修复...")
            
            # 修复NumPy兼容性
            if not report['numpy_compatibility'][0]:
                fix_numpy_compatibility()
            
            # 安装缺失的库
            install_missing_libraries()
            
            log("✅ 自动修复完成")
        else:
            log("跳过自动修复")
    except KeyboardInterrupt:
        log("用户取消操作")
    
    log("检测完成")

if __name__ == "__main__":
    main() 