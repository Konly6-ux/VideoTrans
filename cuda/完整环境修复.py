#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整环境修复脚本
解决NumPy兼容性、TTS配音、CUDA检测等所有问题
"""

import os
import sys
import subprocess
import json
import datetime
import tempfile
import shutil

def log(message):
    """输出日志"""
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {message}")

def run_command(cmd, timeout=300, check=True):
    """运行命令"""
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            timeout=timeout,
            shell=True
        )
        if check and result.returncode != 0:
            log(f"❌ 命令失败: {cmd}")
            log(f"错误: {result.stderr}")
            return False, result.stderr
        return True, result.stdout
    except subprocess.TimeoutExpired:
        log(f"❌ 命令超时: {cmd}")
        return False, "命令执行超时"
    except Exception as e:
        log(f"❌ 命令异常: {cmd} - {e}")
        return False, str(e)

def fix_numpy_compatibility():
    """修复NumPy兼容性问题"""
    log("=" * 60)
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
                    log("❌ NumPy版本仍然是2.x")
                    return False
            else:
                log("❌ NumPy安装失败")
                return False
        else:
            log("✅ NumPy版本兼容")
            return True
            
    except ImportError:
        log("NumPy未安装，正在安装1.x版本...")
        success, output = run_command(f"{sys.executable} -m pip install 'numpy<2'")
        if success:
            log("✅ NumPy 1.x安装成功")
            return True
        else:
            log("❌ NumPy安装失败")
            return False
    except Exception as e:
        log(f"❌ NumPy检查失败: {e}")
        return False

def check_cuda_environment():
    """检查CUDA环境"""
    log("\n" + "=" * 60)
    log("检查CUDA环境")
    log("=" * 60)
    
    try:
        import torch
        log(f"PyTorch版本: {torch.__version__}")
        
        if '+cu' in torch.__version__:
            log("✅ PyTorch包含CUDA支持")
            
            if torch.cuda.is_available():
                log("✅ CUDA可用")
                device_count = torch.cuda.device_count()
                log(f"GPU设备数量: {device_count}")
                
                for i in range(device_count):
                    gpu_name = torch.cuda.get_device_name(i)
                    log(f"GPU {i}: {gpu_name}")
                
                return True
            else:
                log("❌ CUDA不可用")
                return False
        else:
            log("❌ PyTorch不包含CUDA支持")
            return False
    except Exception as e:
        log(f"❌ CUDA检查失败: {e}")
        return False

def fix_ffmpeg_path():
    """修复ffmpeg路径"""
    log("\n" + "=" * 60)
    log("修复ffmpeg路径")
    log("=" * 60)
    
    try:
        # 检查ffmpeg是否在PATH中
        success, output = run_command("ffmpeg -version", check=False)
        if success:
            log("✅ ffmpeg已在PATH中")
            return True
        
        # 查找本地ffmpeg
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        ffmpeg_paths = [
            os.path.join(parent_dir, "ffmpeg", "ffmpeg.exe"),
            os.path.join(parent_dir, "ffmpeg", "bin", "ffmpeg.exe"),
            os.path.join(parent_dir, "ffmpeg-master-latest-win64-gpl", "bin", "ffmpeg.exe")
        ]
        
        for path in ffmpeg_paths:
            if os.path.exists(path):
                log(f"✅ 找到ffmpeg: {path}")
                
                # 添加到PATH
                bin_dir = os.path.dirname(path)
                if bin_dir not in os.environ.get('PATH', ''):
                    os.environ['PATH'] = bin_dir + os.pathsep + os.environ.get('PATH', '')
                    log(f"已添加ffmpeg到PATH: {bin_dir}")
                
                # 验证
                success, output = run_command("ffmpeg -version", check=False)
                if success:
                    log("✅ ffmpeg路径修复成功")
                    return True
                else:
                    log("❌ ffmpeg验证失败")
        
        log("❌ 未找到ffmpeg")
        return False
        
    except Exception as e:
        log(f"❌ ffmpeg修复失败: {e}")
        return False

def fix_tts_dependencies():
    """修复TTS相关依赖"""
    log("\n" + "=" * 60)
    log("修复TTS相关依赖")
    log("=" * 60)
    
    packages = [
        "edge-tts",
        "pydub",
        "requests",
        "aiohttp",
        "websockets"
    ]
    
    for package in packages:
        try:
            log(f"检查 {package}...")
            __import__(package.replace('-', '_'))
            log(f"✅ {package} 已安装")
        except ImportError:
            log(f"安装 {package}...")
            success, output = run_command(f"{sys.executable} -m pip install {package}")
            if success:
                log(f"✅ {package} 安装成功")
            else:
                log(f"❌ {package} 安装失败: {output}")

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
                communicate = Communicate("测试文本", "zh-CN-XiaoxiaoNeural")
                
                with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
                    await communicate.save(tmp_file.name)
                    
                    if os.path.exists(tmp_file.name) and os.path.getsize(tmp_file.name) > 0:
                        file_size = os.path.getsize(tmp_file.name)
                        log(f"✅ TTS测试成功: {file_size} bytes")
                        
                        # 清理
                        try:
                            os.unlink(tmp_file.name)
                        except:
                            pass
                        
                        return True
                    else:
                        log("❌ TTS测试失败: 文件为空")
                        return False
                        
            except Exception as e:
                log(f"❌ TTS测试失败: {e}")
                return False
        
        result = asyncio.run(test_tts())
        return result
        
    except Exception as e:
        log(f"❌ TTS测试异常: {e}")
        return False

def test_audio_processing():
    """测试音频处理功能"""
    log("\n" + "=" * 60)
    log("测试音频处理功能")
    log("=" * 60)
    
    try:
        from pydub import AudioSegment
        
        # 创建测试音频
        test_audio = AudioSegment.silent(duration=1000)
        log("✅ 音频创建成功")
        
        # 测试音频操作
        adjusted_audio = test_audio + 10
        log("✅ 音频处理成功")
        
        return True
    except Exception as e:
        log(f"❌ 音频处理测试失败: {e}")
        return False

def generate_comprehensive_report():
    """生成综合修复报告"""
    log("\n" + "=" * 60)
    log("生成综合修复报告")
    log("=" * 60)
    
    report = {
        "timestamp": datetime.datetime.now().isoformat(),
        "numpy_fixed": False,
        "cuda_ok": False,
        "ffmpeg_ok": False,
        "tts_ok": False,
        "audio_processing_ok": False
    }
    
    # 检查各项
    report["numpy_fixed"] = fix_numpy_compatibility()
    report["cuda_ok"] = check_cuda_environment()
    report["ffmpeg_ok"] = fix_ffmpeg_path()
    report["tts_ok"] = test_tts_functionality()
    report["audio_processing_ok"] = test_audio_processing()
    
    # 保存报告
    with open("comprehensive_fix_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    log("✅ 综合修复报告已保存到: comprehensive_fix_report.json")
    
    # 输出总结
    log("\n" + "=" * 60)
    log("修复总结")
    log("=" * 60)
    
    success_count = sum(1 for v in report.values() if isinstance(v, bool) and v)
    total_count = len(report) - 1  # 排除timestamp
    
    if success_count == total_count:
        log("🎉 所有问题修复成功！")
        log("   程序应该可以正常运行")
    else:
        log(f"⚠️ 部分问题修复成功 ({success_count}/{total_count})")
        
        if not report["numpy_fixed"]:
            log("   - NumPy兼容性问题未解决")
        if not report["cuda_ok"]:
            log("   - CUDA环境问题")
        if not report["ffmpeg_ok"]:
            log("   - ffmpeg路径问题")
        if not report["tts_ok"]:
            log("   - TTS功能问题")
        if not report["audio_processing_ok"]:
            log("   - 音频处理问题")

def main():
    """主函数"""
    log("🚀 开始完整环境修复...")
    
    # 修复NumPy兼容性
    numpy_ok = fix_numpy_compatibility()
    
    # 检查CUDA环境
    cuda_ok = check_cuda_environment()
    
    # 修复ffmpeg
    ffmpeg_ok = fix_ffmpeg_path()
    
    # 修复TTS依赖
    fix_tts_dependencies()
    
    # 测试功能
    tts_ok = test_tts_functionality()
    audio_ok = test_audio_processing()
    
    # 生成报告
    generate_comprehensive_report()
    
    log("\n🎯 完整修复完成！")
    
    # 最终总结
    if numpy_ok and ffmpeg_ok and tts_ok and audio_ok:
        log("🎉 所有核心功能修复成功！")
        log("   现在可以正常运行程序了")
    else:
        log("⚠️ 部分功能仍有问题，请查看详细报告")

if __name__ == "__main__":
    main() 