#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA环境检测修复工具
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
            cuda_paths = [p for p in value.split(os.pathsep) if 'cuda' in p.lower()]
            if cuda_paths:
                log(f"✅ {desc}: 包含CUDA路径")
                for path in cuda_paths:
                    log(f"   - {path}")
            else:
                log(f"❌ {desc}: 未找到CUDA路径", "WARNING")
                issues.append(f"PATH中缺少CUDA路径")
        else:
            if value:
                log(f"✅ {desc}: {value}")
            else:
                log(f"❌ {desc}: 未设置", "WARNING")
                issues.append(f"{var}环境变量未设置")
    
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
        'aiohttp': '异步HTTP库'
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
    
    return all(results.values()), results

def fix_numpy_compatibility():
    """修复NumPy兼容性问题"""
    log("\n" + "=" * 60)
    log("修复NumPy兼容性问题")
    log("=" * 60)
    
    try:
        import numpy as np
        version = np.__version__
        log(f"当前NumPy版本: {version}")
        
        if version.startswith('2.'):
            log("检测到NumPy 2.x版本，正在降级...")
            
            # 卸载当前NumPy
            success, output = run_command(f"{sys.executable} -m pip uninstall numpy -y")
            if success:
                log("✅ NumPy卸载成功")
            
            # 安装NumPy 1.x
            success, output = run_command(f"{sys.executable} -m pip install 'numpy<2'")
            if success:
                log("✅ NumPy 1.x安装成功")
                
                # 验证
                import numpy as np
                new_version = np.__version__
                log(f"新NumPy版本: {new_version}")
                
                if not new_version.startswith('2.'):
                    log("✅ NumPy兼容性修复成功")
                    return True
                else:
                    log("❌ NumPy版本仍然是2.x", "ERROR")
                    return False
            else:
                log("❌ NumPy安装失败", "ERROR")
                return False
        else:
            log("✅ NumPy版本兼容，无需修复")
            return True
            
    except ImportError:
        log("NumPy未安装，正在安装1.x版本...")
        success, output = run_command(f"{sys.executable} -m pip install 'numpy<2'")
        if success:
            log("✅ NumPy 1.x安装成功")
            return True
        else:
            log("❌ NumPy安装失败", "ERROR")
            return False
    except Exception as e:
        log(f"❌ NumPy修复失败: {e}", "ERROR")
        return False

def install_missing_libraries():
    """安装缺失的库"""
    log("\n" + "=" * 60)
    log("安装缺失的库")
    log("=" * 60)
    
    libraries = [
        'pydub',
        'edge-tts',
        'aiohttp',
        'requests',
        'certifi'
    ]
    
    for lib in libraries:
        try:
            __import__(lib)
            log(f"✅ {lib}: 已安装")
        except ImportError:
            log(f"正在安装 {lib}...")
            success, output = run_command(f"{sys.executable} -m pip install {lib}")
            if success:
                log(f"✅ {lib}: 安装成功")
            else:
                log(f"❌ {lib}: 安装失败", "ERROR")

def test_tts_functionality():
    """测试TTS功能"""
    log("\n" + "=" * 60)
    log("测试TTS功能")
    log("=" * 60)
    
    try:
        import asyncio
        from edge_tts import Communicate
        
        async def test_tts():
            try:
                communicate = Communicate(
                    "Hello, this is a test.",
                    voice="en-US-AriaNeural",
                    rate="+0%",
                    volume="+0%"
                )
                
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
                temp_file.close()
                
                await communicate.save(temp_file.name)
                
                # 检查文件是否生成
                if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                    log("✅ TTS功能测试成功")
                    os.unlink(temp_file.name)  # 删除临时文件
                    return True
                else:
                    log("❌ TTS文件生成失败", "ERROR")
                    return False
                    
            except Exception as e:
                log(f"❌ TTS测试失败: {e}", "ERROR")
                return False
        
        # 运行测试
        result = asyncio.run(test_tts())
        return result
        
    except ImportError:
        log("❌ Edge TTS库未安装", "ERROR")
        return False
    except Exception as e:
        log(f"❌ TTS测试异常: {e}", "ERROR")
        return False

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
    """生成完整报告"""
    log("\n" + "=" * 60)
    log("生成完整报告")
    log("=" * 60)
    
    report = {
        'timestamp': datetime.datetime.now().isoformat(),
        'system_info': generate_system_info(),
        'checks': {}
    }
    
    # 执行所有检查
    checks = [
        ('nvidia_driver', check_nvidia_driver),
        ('cuda_toolkit', check_cuda_toolkit),
        ('cuda_env_vars', check_cuda_environment_variables),
        ('pytorch_cuda', check_pytorch_cuda),
        ('numpy_compatibility', check_numpy_compatibility),
        ('ffmpeg', check_ffmpeg),
        ('audio_libraries', check_audio_libraries),
        ('tts_functionality', test_tts_functionality)
    ]
    
    for check_name, check_func in checks:
        try:
            success, details = check_func()
            report['checks'][check_name] = {
                'success': success,
                'details': details
            }
        except Exception as e:
            report['checks'][check_name] = {
                'success': False,
                'details': f"检查异常: {e}"
            }
    
    # 保存报告
    report_file = f"cuda_environment_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    log(f"✅ 报告已保存到: {report_file}")
    
    # 显示摘要
    log("\n" + "=" * 60)
    log("检查结果摘要")
    log("=" * 60)
    
    passed = 0
    total = len(report['checks'])
    
    for check_name, result in report['checks'].items():
        status = "✅ 通过" if result['success'] else "❌ 失败"
        log(f"{check_name}: {status}")
        if result['success']:
            passed += 1
    
    log(f"\n总体结果: {passed}/{total} 项检查通过")
    
    if passed == total:
        log("🎉 所有检查都通过了！CUDA环境配置完整。")
    else:
        log("⚠️ 部分检查失败，请查看详细报告并修复问题。")
    
    return report

def main():
    """主函数"""
    log("CUDA环境检测修复工具")
    log("=" * 60)
    
    # 检查管理员权限
    if platform.system() == 'Windows':
        try:
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                log("⚠️ 建议以管理员权限运行此工具", "WARNING")
        except:
            pass
    
    # 生成完整报告
    report = generate_comprehensive_report()
    
    # 自动修复
    log("\n" + "=" * 60)
    log("开始自动修复")
    log("=" * 60)
    
    # 修复NumPy兼容性
    if not report['checks']['numpy_compatibility']['success']:
        fix_numpy_compatibility()
    
    # 安装缺失的库
    if not report['checks']['audio_libraries']['success']:
        install_missing_libraries()
    
    log("\n" + "=" * 60)
    log("修复完成")
    log("=" * 60)
    
    log("请重新运行此工具以验证修复结果。")
    log("如果问题仍然存在，请参考CUDA完整安装配置指南。")

if __name__ == "__main__":
    main() 