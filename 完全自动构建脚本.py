#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 完全自动构建脚本
自动构建主程序和管理工具的exe文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import json

def clean_build_directories():
    """清理构建目录"""
    print("🧹 清理构建目录...")
    
    # 强制结束可能占用exe文件的进程
    try:
        import psutil
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if 'VideoTrans' in proc.info['name']:
                    print(f"🔄 结束进程: {proc.info['name']} (PID: {proc.info['pid']})")
                    proc.terminate()
                    proc.wait(timeout=3)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                pass
    except ImportError:
        print("⚠️ psutil未安装，跳过进程检查")
    
    # 等待一下确保进程完全结束
    import time
    time.sleep(2)
    
    # 清理目录
    dirs_to_clean = ['build', 'dist']
    for dir_name in dirs_to_clean:
        dir_path = Path(dir_name)
        if dir_path.exists():
            try:
                if dir_name == 'dist':
                    # 特别处理dist目录，只删除exe文件
                    for exe_file in dir_path.glob("*.exe"):
                        try:
                            exe_file.unlink()
                            print(f"✅ 已删除: {exe_file}")
                        except PermissionError as e:
                            print(f"⚠️ 无法删除 {exe_file}，文件可能被占用: {e}")
                            print("💡 请手动关闭相关程序后重试")
                else:
                    shutil.rmtree(dir_path)
                    print(f"✅ 已清理: {dir_name}")
            except PermissionError as e:
                print(f"⚠️ 无法清理 {dir_name}，文件可能被占用: {e}")
                print("💡 跳过清理 {dir_name}，继续构建...")
            except Exception as e:
                print(f"❌ 清理 {dir_name} 时发生错误: {e}")

def check_dependencies():
    """检查依赖"""
    print("🔍 检查依赖...")
    
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
    except ImportError:
        print("❌ PyInstaller未安装，正在安装...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True,
                      creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        print("✅ PyInstaller安装完成")

def fix_numpy_compatibility():
    """修复NumPy兼容性问题"""
    print("🔧 检查NumPy兼容性...")
    
    try:
        import numpy as np
        numpy_version = np.__version__
        print(f"📊 当前NumPy版本: {numpy_version}")
        
        # 检查是否是NumPy 2.x版本
        if numpy_version.startswith('2.'):
            print("⚠️ 检测到NumPy 2.x版本，与PyTorch 2.1.0+cu121不兼容")
            print("🔄 正在降级NumPy到1.x版本...")
            
            # 卸载当前NumPy
            import subprocess
            result = subprocess.run([sys.executable, "-m", "pip", "uninstall", "numpy", "-y"], 
                                  capture_output=True, text=True,
                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
            print("✅ NumPy 2.x已卸载")
            
            # 安装NumPy 1.x版本 - 使用与CUDA配置脚本一致的版本
            result = subprocess.run([sys.executable, "-m", "pip", "install", "numpy==1.26.4"], 
                                  capture_output=True, text=True,
                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
            
            if result.returncode == 0:
                print("✅ NumPy 1.26.4安装成功")
                # 重新导入验证
                import importlib
                import numpy as np
                print(f"✅ 验证NumPy版本: {np.__version__}")
            else:
                print(f"❌ NumPy降级失败: {result.stderr}")
        else:
            print("✅ NumPy版本兼容")
            
    except ImportError:
        print("📊 NumPy未安装，跳过兼容性检查")
    except Exception as e:
        print(f"⚠️ NumPy兼容性检查失败: {e}")

def fix_emoji_encoding():
    """修复表情符号编码问题"""
    print("🎨 检查表情符号编码...")
    
    # 检查系统编码支持
    import locale
    system_encoding = locale.getpreferredencoding()
    print(f"📝 系统编码: {system_encoding}")
    
    # 检查Python默认编码
    import sys
    print(f"🐍 Python默认编码: {sys.getdefaultencoding()}")
    
    # 检查文件编码
    try:
        with open("sp.py", "r", encoding="utf-8") as f:
            content = f.read()
            emoji_count = sum(1 for char in content if ord(char) > 127)
            print(f"🎭 检测到 {emoji_count} 个可能的Unicode字符")
            
            # 检查常见表情符号
            common_emojis = ["🎯", "📝", "💡", "🌐", "🎙️", "🎵", "🎬", "📋"]
            found_emojis = [emoji for emoji in common_emojis if emoji in content]
            print(f"✅ 找到表情符号: {found_emojis}")
            
    except Exception as e:
        print(f"⚠️ 编码检查失败: {e}")
        print("💡 建议: 确保所有Python文件使用UTF-8编码保存")

def test_tts_functionality():
    """测试TTS配音功能"""
    print("\n🎙️ 测试TTS配音功能...")
    
    try:
        import asyncio
        import tempfile
        import os
        from pathlib import Path
        
        # 设置FFmpeg环境变量
        current_dir = Path(__file__).parent
        ffmpeg_dir = current_dir / "ffmpeg"
        if ffmpeg_dir.exists():
            ffmpeg_path = str(ffmpeg_dir)
            if ffmpeg_path not in os.environ.get('PATH', ''):
                os.environ['PATH'] = ffmpeg_path + os.pathsep + os.environ.get('PATH', '')
                print(f"🔧 已设置FFmpeg PATH: {ffmpeg_path}")
        
        # 测试Edge TTS
        try:
            from edge_tts import Communicate
            print("✅ Edge TTS库可用")
            
            async def test_edge_tts():
                try:
                    # 创建临时目录
                    temp_dir = Path("tmp") / "dubbing_cache"
                    temp_dir.mkdir(parents=True, exist_ok=True)
                    
                    # 测试音频文件路径
                    test_file = temp_dir / "test_audio.mp3"
                    print(f"📁 测试音频文件路径: {test_file}")
                    
                    # 测试TTS生成
                    communicate = Communicate(
                        "Hello, this is a test.",
                        voice="en-US-AriaNeural",
                        rate="+0%",
                        volume="+0%"
                    )
                    
                    await communicate.save(str(test_file))
                    
                    # 检查文件是否生成
                    if test_file.exists() and test_file.stat().st_size > 0:
                        print(f"✅ TTS测试成功: {test_file}")
                        print(f"📏 文件大小: {test_file.stat().st_size} bytes")
                        return True
                    else:
                        print(f"❌ TTS文件生成失败: {test_file}")
                        return False
                        
                except Exception as e:
                    print(f"❌ TTS测试异常: {e}")
                    return False
            
            # 运行测试
            result = asyncio.run(test_edge_tts())
            if result:
                print("✅ Edge TTS功能正常")
            else:
                print("❌ Edge TTS功能异常")
                
        except ImportError:
            print("❌ Edge TTS库未安装")
            return False
        except Exception as e:
            print(f"❌ Edge TTS测试失败: {e}")
            return False
        
        # 测试音频处理库
        try:
            from pydub import AudioSegment
            print("✅ pydub库可用")
            
            # 设置pydub的FFmpeg路径
            ffmpeg_paths = [
                current_dir / "ffmpeg" / "ffmpeg.exe",
                current_dir / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffmpeg.exe",
                Path("ffmpeg.exe"),
                Path("ffmpeg/ffmpeg.exe"),
            ]
            
            ffmpeg_found = False
            for ffmpeg_path in ffmpeg_paths:
                if ffmpeg_path.exists():
                    # 设置pydub的FFmpeg路径
                    AudioSegment.converter = str(ffmpeg_path)
                    print(f"🔧 设置pydub FFmpeg路径: {ffmpeg_path}")
                    ffmpeg_found = True
                    break
            
            if not ffmpeg_found:
                print("⚠️ 未找到FFmpeg，pydub可能无法正常工作")
            
            # 测试音频处理
            test_audio = AudioSegment.silent(duration=1000)
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            temp_file.close()
            
            test_audio.export(temp_file.name, format="mp3")
            
            if os.path.exists(temp_file.name) and os.path.getsize(temp_file.name) > 0:
                print("✅ 音频处理测试成功")
                os.unlink(temp_file.name)
            else:
                print("❌ 音频处理测试失败")
                
        except ImportError:
            print("❌ pydub库未安装")
        except Exception as e:
            print(f"❌ 音频处理测试失败: {e}")
        
                    # 测试FFmpeg - 使用FFmpeg管理器避免弹窗
            try:
                # 尝试导入FFmpeg管理器
                try:
                    from videotrans.util.ffmpeg_manager import check_ffmpeg_available
                    if check_ffmpeg_available():
                        print("✅ FFmpeg可用（通过管理器检查）")
                        ffmpeg_found = True
                    else:
                        print("❌ FFmpeg不可用（通过管理器检查）")
                        ffmpeg_found = False
                except ImportError:
                    # 如果FFmpeg管理器不可用，使用传统方法但禁用弹窗
                    current_dir = Path(__file__).parent
                    ffmpeg_paths = [
                        current_dir / "ffmpeg" / "ffmpeg.exe",
                        current_dir / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffmpeg.exe",
                        Path("ffmpeg.exe"),  # 当前目录
                        Path("ffmpeg/ffmpeg.exe"),  # 相对路径
                    ]
                    
                    ffmpeg_found = False
                    for ffmpeg_path in ffmpeg_paths:
                        if ffmpeg_path.exists():
                            print(f"✅ 找到FFmpeg: {ffmpeg_path}")
                            # 测试FFmpeg是否可用 - 强制禁用弹窗
                            result = subprocess.run([str(ffmpeg_path), "-version"], 
                                                  capture_output=True, text=True, timeout=10,
                                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                            if result.returncode == 0:
                                print("✅ FFmpeg可用")
                                ffmpeg_found = True
                                break
                            else:
                                print(f"⚠️ FFmpeg文件存在但不可用: {ffmpeg_path}")
                        else:
                            print(f"❌ FFmpeg不存在: {ffmpeg_path}")
                    
                    if not ffmpeg_found:
                        # 尝试系统PATH中的FFmpeg - 强制禁用弹窗
                        try:
                            result = subprocess.run(["ffmpeg", "-version"], 
                                                  capture_output=True, text=True, timeout=10,
                                                  creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                            if result.returncode == 0:
                                print("✅ 系统PATH中的FFmpeg可用")
                                ffmpeg_found = True
                        except Exception:
                            pass
                    
                    if not ffmpeg_found:
                        print("❌ 未找到可用的FFmpeg")
                        print("💡 建议: 请确保ffmpeg.exe在正确的位置")
                    
            except Exception as e:
                print(f"❌ FFmpeg测试失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ TTS功能测试失败: {e}")
        return False

def check_cuda_environment():
    """检查CUDA环境 - 使用新的CUDA配置修复器"""
    print("\n🔧 检查CUDA环境...")
    
    try:
        # 尝试导入CUDA配置修复器
        try:
            from cuda_configuration_fixer import CudaConfigurationFixer
            print("✅ 使用CUDA配置修复器...")
            
            fixer = CudaConfigurationFixer()
            fix_results = fixer.fix_cuda_configuration()
            
            # 检查修复结果
            summary = fix_results.get('summary', {})
            if summary.get('cuda_working', False):
                print("✅ CUDA配置修复成功，GPU加速可用")
            else:
                print("❌ CUDA配置修复失败，GPU加速不可用")
                print("💡 建议手动检查NVIDIA驱动和CUDA安装")
            
        except ImportError:
            print("⚠️ CUDA配置修复器不可用，使用传统检查方法...")
            _traditional_cuda_check()
            
    except Exception as e:
        print(f"❌ CUDA环境检查失败: {e}")
        print("💡 建议手动检查CUDA环境")

def _traditional_cuda_check():
    """传统的CUDA检查方法"""
    try:
        import torch
        print(f"📊 PyTorch版本: {torch.__version__}")
        
        # 改进的GPU版本检测逻辑
        is_gpu_version = False
        
        # 检查版本字符串中的CUDA标识
        if '+cu' in torch.__version__:
            is_gpu_version = True
            print("✅ 检测到GPU版本标识")
        
        # 检查torch.version.cuda属性
        if hasattr(torch.version, 'cuda') and torch.version.cuda:
            is_gpu_version = True
            print(f"✅ 检测到CUDA版本: {torch.version.cuda}")
        
        # 检查CUDA是否可用
        if torch.cuda.is_available():
            is_gpu_version = True
            print(f"✅ CUDA可用，设备数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                print(f"   🎮 GPU {i}: {torch.cuda.get_device_name(i)}")
        
        # 检查编译版本
        if hasattr(torch.version, 'cuda') and torch.version.cuda:
            print(f"🎮 编译版本: {torch.version.cuda}")
        else:
            print("🎮 编译版本: 未知")
        
        if is_gpu_version:
            print("✅ PyTorch已经是GPU版本，无需重新安装")
        else:
            print("⚠️ 检测到可能是CPU版本，尝试安装GPU版本...")
            
            # 卸载现有版本
            print("🔄 卸载现有版本的PyTorch...")
            subprocess.run([sys.executable, "-m", "pip", "uninstall", "torch", "torchvision", "torchaudio", "-y"], 
                          capture_output=True, text=True)
            
            # 强制安装CUDA版本 - 统一使用GPU版本
            print("🔄 安装PyTorch GPU版本...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", 
                "torch==2.1.0+cu121", "torchvision==0.16.0+cu121", "torchaudio==2.1.0+cu121", 
                "--index-url", "https://download.pytorch.org/whl/cu121", "--no-cache-dir"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ PyTorch GPU版本安装成功")
                print("🔄 等待安装完成并重新导入...")
                
                # 等待一下确保安装完成
                import time
                time.sleep(3)
                
                # 强制重新导入验证
                try:
                    import importlib
                    importlib.invalidate_caches()
                    
                    # 重新导入torch
                    import torch
                    print(f"📊 新PyTorch版本: {torch.__version__}")
                    
                    # 检查CUDA信息
                    if hasattr(torch.version, 'cuda') and torch.version.cuda:
                        print(f"🎮 编译版本: {torch.version.cuda}")
                    else:
                        print("🎮 编译版本: 未知")
                    
                    # 检查是否是GPU版本
                    if '+cu' in torch.__version__ or torch.cuda.is_available():
                        print("✅ 确认安装的是GPU版本")
                    else:
                        print("⚠️ 警告：安装的可能不是GPU版本")
                    
                    print("💡 已统一安装GPU版本，支持CUDA加速")
                    
                except Exception as e:
                    print(f"⚠️ 版本验证失败: {e}")
                    print("💡 继续执行，但建议手动验证PyTorch版本")
            else:
                print(f"❌ GPU版本PyTorch安装失败: {result.stderr}")
                print("🔄 尝试安装最新稳定GPU版本...")
                
                # 备用方案：安装最新稳定GPU版本
                result2 = subprocess.run([
                    sys.executable, "-m", "pip", "install", 
                    "torch", "torchvision", "torchaudio", 
                    "--index-url", "https://download.pytorch.org/whl/cu121", "--no-cache-dir"
                ], capture_output=True, text=True)
                
                if result2.returncode == 0:
                    print("✅ 最新稳定GPU版本安装成功")
                    print("🔄 等待安装完成...")
                    import time
                    time.sleep(3)
                else:
                    print(f"❌ 备用安装方案也失败: {result2.stderr}")
                    print("💡 建议手动安装: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        
        # 检查CUDA文件夹是否存在
        cuda_folder = Path("cuda")
        if cuda_folder.exists():
            print("✅ CUDA配置文件夹存在")
            cuda_files = list(cuda_folder.glob("*.bat")) + list(cuda_folder.glob("*.py"))
            print(f"📁 CUDA工具文件数量: {len(cuda_files)}")
            for file in cuda_files:
                print(f"   📄 {file.name}")
        else:
            print("⚠️ CUDA配置文件夹不存在")
            
    except ImportError:
        print("❌ PyTorch未安装")
        print("🔄 安装PyTorch GPU版本...")
        try:
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", 
                "torch==2.1.0+cu121", "torchvision==0.16.0+cu121", "torchaudio==2.1.0+cu121", 
                "--index-url", "https://download.pytorch.org/whl/cu121", "--no-cache-dir"
            ], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ PyTorch GPU版本安装成功")
            else:
                print(f"❌ PyTorch安装失败: {result.stderr}")
                print("🔄 尝试安装最新稳定GPU版本...")
                
                # 备用方案：安装最新稳定GPU版本
                result2 = subprocess.run([
                    sys.executable, "-m", "pip", "install", 
                    "torch", "torchvision", "torchaudio", 
                    "--index-url", "https://download.pytorch.org/whl/cu121", "--no-cache-dir"
                ], capture_output=True, text=True)
                
                if result2.returncode == 0:
                    print("✅ 最新稳定GPU版本安装成功")
                else:
                    print(f"❌ 备用安装方案也失败: {result2.stderr}")
        except Exception as e:
            print(f"❌ PyTorch安装异常: {e}")
    except Exception as e:
        print(f"❌ CUDA环境检查失败: {e}")

def check_system_compatibility():
    """检查系统兼容性"""
    print("\n🔍 检查系统兼容性...")
    
    try:
        # 尝试导入系统兼容性检查器
        try:
            from system_compatibility_checker import SystemCompatibilityChecker
            print("✅ 使用系统兼容性检查器...")
            
            checker = SystemCompatibilityChecker()
            compatibility_report = checker.check_all_compatibility()
            
            # 检查兼容性分数
            score = compatibility_report.get('compatibility_score', 0)
            level = compatibility_report.get('compatibility_level', '未知')
            
            print(f"📊 系统兼容性分数: {score}/100 ({level})")
            
            if score >= 80:
                print("✅ 系统兼容性良好，可以正常构建")
            elif score >= 60:
                print("⚠️ 系统兼容性一般，可能影响构建")
            else:
                print("❌ 系统兼容性较差，建议检查环境")
            
            # 保存兼容性报告
            checker.save_report(compatibility_report, "build_compatibility_report.json")
            
        except ImportError:
            print("⚠️ 系统兼容性检查器不可用，跳过检查...")
            
    except Exception as e:
        print(f"❌ 系统兼容性检查失败: {e}")
        print("💡 继续构建，但可能遇到兼容性问题")

def build_main_program():
    """构建主程序"""
    print("\n🚀 开始构建主程序...")
    
    # 设置环境变量确保UTF-8编码支持
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 设置FFmpeg弹窗禁用环境变量
    os.environ['FFMPEG_NO_WINDOW'] = '1'
    os.environ['PYTHONUNBUFFERED'] = '1'
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # 应用PE文件修改方案 - 构建级FFmpeg弹窗解决方案
    print("[BUILD] 开始应用PE文件修改方案...")
    try:
        from videotrans.util.pe_file_modifier import apply_pe_modifications
        if apply_pe_modifications():
            print("[BUILD] PE文件修改方案应用成功")
        else:
            print("[BUILD] PE文件修改方案应用失败，但继续构建")
    except Exception as e:
        print(f"[BUILD] PE文件修改方案应用失败: {e}，但继续构建")
    
    current_dir = Path(__file__).parent
    
    # 检查主程序入口文件是否存在
    main_entry = current_dir / "sp.py"
    if not main_entry.exists():
        print(f"❌ 主程序入口文件不存在: {main_entry}")
        return False
    
    print(f"✅ 找到主程序入口文件: {main_entry}")
    
    # 检查并处理torchaudio FFmpeg依赖问题
    print("🔧 检查torchaudio FFmpeg依赖...")
    try:
        import torchaudio
        print(f"✅ torchaudio版本: {torchaudio.__version__}")
        
        # 设置环境变量，让torchaudio使用内置的FFmpeg
        os.environ['TORCHAUDIO_USE_SYSTEM_FFMPEG'] = '0'
        print("✅ 已设置torchaudio使用内置FFmpeg")
        
    except (ImportError, OSError) as e:
        print(f"⚠️ torchaudio导入失败: {e}")
        print("⚠️ 跳过torchaudio检查，继续构建...")
    
    # 构建PyInstaller命令 - 修复路径分隔符问题
    pyinstaller_cmd = [
        "python", "-m", "PyInstaller",
        "--onefile",  # 打包成单个exe文件
        # "--windowed",  # 移除禁用命令行窗口参数，允许FFmpeg日志显示
        "--name=VideoTrans主程序",  # exe文件名
        # "--icon=videotrans_icon.ico",  # 图标（已注释）
        f"--add-data={current_dir}/videotrans{os.pathsep}videotrans",  # 添加videotrans目录
        f"--add-data={current_dir}/ffmpeg{os.pathsep}ffmpeg",  # 添加ffmpeg目录
        f"--add-data={current_dir}/models{os.pathsep}models",  # 添加models目录
        f"--add-data={current_dir}/docs{os.pathsep}docs",  # 添加docs目录
        f"--add-data={current_dir}/cuda{os.pathsep}cuda",  # 添加cuda目录
        f"--add-data={current_dir}/videotrans/styles{os.pathsep}videotrans/styles",  # 添加styles目录
        f"--add-data={current_dir}/videotrans/language{os.pathsep}videotrans/language",  # 添加language目录
        f"--add-data={current_dir}/videotrans/prompts{os.pathsep}videotrans/prompts",  # 添加prompts目录
        f"--add-data={current_dir}/videotrans/separate{os.pathsep}videotrans/separate",  # 添加separate目录
        f"--add-data={current_dir}/videotrans/license{os.pathsep}videotrans/license",  # 添加license目录
        f"--add-data={current_dir}/videotrans/util{os.pathsep}videotrans/util",  # 添加util目录
        f"--add-data={current_dir}/videotrans/task{os.pathsep}videotrans/task",  # 添加task目录
        f"--add-data={current_dir}/videotrans/component{os.pathsep}videotrans/component",  # 添加component目录
        f"--add-data={current_dir}/videotrans/configure{os.pathsep}videotrans/configure",  # 添加configure目录
        f"--add-data={current_dir}/videotrans/recognition{os.pathsep}videotrans/recognition",  # 添加recognition目录
        f"--add-data={current_dir}/videotrans/translator{os.pathsep}videotrans/translator",  # 添加translator目录
        f"--add-data={current_dir}/videotrans/tts{os.pathsep}videotrans/tts",  # 添加tts目录
        f"--add-data={current_dir}/videotrans/ui{os.pathsep}videotrans/ui",  # 添加ui目录
        f"--add-data={current_dir}/videotrans/winform{os.pathsep}videotrans/winform",  # 添加winform目录
        f"--add-data={current_dir}/videotrans/gui{os.pathsep}videotrans/gui",  # 添加gui目录
        f"--add-data={current_dir}/videotrans/mainwin{os.pathsep}videotrans/mainwin",  # 添加mainwin目录
        f"--add-data={current_dir}/videotrans/process{os.pathsep}videotrans/process",  # 添加process目录
        f"--add-data={current_dir}/videotrans/separate/lib_v5{os.pathsep}videotrans/separate/lib_v5",  # 添加separate/lib_v5目录
        f"--add-data={current_dir}/videotrans/ui/dark{os.pathsep}videotrans/ui/dark",  # 添加dark主题目录
        f"--add-data={current_dir}/videotrans/styles/themes{os.pathsep}videotrans/styles/themes",  # 添加themes目录
        "--hidden-import=PySide6",  # 隐藏导入
        "--hidden-import=PyQt5",
        "--hidden-import=pymysql",
        "--hidden-import=sqlite3",
        "--hidden-import=json",
        "--hidden-import=datetime",
        "--hidden-import=pathlib",
        "--hidden-import=shutil",
        "--hidden-import=subprocess",
        "--hidden-import=threading",
        "--hidden-import=queue",
        "--hidden-import=uuid",
        "--hidden-import=hashlib",
        "--hidden-import=platform",
        "--hidden-import=zipfile",
        "--hidden-import=tempfile",
        "--hidden-import=webbrowser",
        "--hidden-import=requests",
        "--hidden-import=urllib",
        "--hidden-import=ssl",
        "--hidden-import=certifi",
        "--hidden-import=charset_normalizer",
        "--hidden-import=idna",
        "--hidden-import=urllib3",
        # 移除GPU版本PyTorch，用户需要单独安装CUDA环境
        # "--hidden-import=torch",  # PyTorch支持
        # "--hidden-import=torch.cuda",  # CUDA支持
        # "--hidden-import=torch.nn",  # 神经网络模块
        # "--hidden-import=torch.optim",  # 优化器模块
        # "--hidden-import=torchvision",  # 计算机视觉模块
        # "--hidden-import=torchaudio",  # 音频处理模块
        "--hidden-import=edge_tts",  # Edge TTS支持
        "--hidden-import=pydub",  # 音频处理
        "--hidden-import=whisper",  # Whisper语音识别
        "--hidden-import=faster_whisper",  # Faster Whisper
        "--hidden-import=openai",  # OpenAI API
        "--hidden-import=transformers",  # Transformers库
        "--hidden-import=tokenizers",  # Tokenizers库
        "--hidden-import=numpy",  # NumPy
        "--hidden-import=scipy",  # SciPy
        "--hidden-import=librosa",  # 音频分析
        "--hidden-import=soundfile",  # 音频文件处理
        "--hidden-import=videotrans",  # 主模块
        "--hidden-import=videotrans.license",  # 许可证模块
        "--hidden-import=videotrans.configure",  # 配置模块
        "--hidden-import=videotrans.recognition",  # 语音识别模块
        "--hidden-import=videotrans.util.ffmpeg_manager",  # FFmpeg管理器模块
        "--hidden-import=videotrans.util.pe_file_modifier",  # PE文件修改器模块
        "--hidden-import=videotrans.util.torch_monkey_patch",  # PyTorch猴子补丁模块
        "--hidden-import=videotrans.util.torch_fix",  # PyTorch导入修复补丁模块
        "--hidden-import=videotrans.util.import_fix",  # 通用导入修复补丁模块
        "--hidden-import=videotrans.translator",  # 翻译模块
        "--hidden-import=videotrans.tts",  # TTS模块
        "--hidden-import=videotrans.task",  # 任务模块
        "--hidden-import=videotrans.util",  # 工具模块
        "--hidden-import=videotrans.ui",  # UI模块
        "--hidden-import=videotrans.winform",  # WinForm模块
        "--hidden-import=videotrans.gui",  # GUI模块
        "--hidden-import=videotrans.mainwin",  # 主窗口模块
        "--hidden-import=videotrans.process",  # 处理模块
        "--hidden-import=videotrans.component",  # 组件模块
        "--hidden-import=videotrans.separate",  # 分离模块
        "--collect-all=videotrans",  # 收集所有videotrans相关文件
        # 移除GPU版本PyTorch，用户需要单独安装CUDA环境
        # "--collect-all=torchaudio",  # 收集所有torchaudio相关文件
        # "--collect-all=torch",  # 收集所有torch相关文件
        # "--collect-all=torchvision",  # 收集所有torchvision相关文件
        "--exclude-module=tensorboard",  # 排除tensorboard模块
        "--exclude-module=matplotlib.tests",  # 排除matplotlib测试模块
        "--exclude-module=numpy.tests",  # 排除numpy测试模块
        "--exclude-module=scipy.tests",  # 排除scipy测试模块
        "--distpath=dist",  # 输出到dist目录
        "--workpath=build",  # 工作目录
        "--specpath=build",  # spec文件目录
        str(main_entry)  # 主程序入口文件路径
    ]
    
    print("🔨 执行主程序打包...")
    print(f"📁 工作目录: {current_dir}")
    print(f"📄 入口文件: {main_entry}")
    
    # 打印完整的PyInstaller命令用于调试
    print("🔧 PyInstaller命令:")
    for i, cmd in enumerate(pyinstaller_cmd):
        print(f"   {i+1:2d}: {cmd}")
    
    try:
        # 执行PyInstaller - 修复编码问题
        print("🚀 开始执行PyInstaller...")
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=current_dir)
        
        print(f"📊 PyInstaller执行完成，返回码: {result.returncode}")
        
        if result.returncode == 0:
            print("✅ 主程序打包成功！")
            
            # 检查生成的exe文件
            exe_file = current_dir / "dist" / "VideoTrans主程序.exe"
            if exe_file.exists():
                file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
                print(f"📦 主程序EXE文件: {exe_file}")
                print(f"📏 文件大小: {file_size:.2f} MB")
                return True
            else:
                print("❌ 主程序EXE文件未生成")
                # 检查dist目录内容
                dist_dir = current_dir / "dist"
                if dist_dir.exists():
                    print("📁 dist目录内容:")
                    for item in dist_dir.iterdir():
                        print(f"   📄 {item.name}")
                return False
        else:
            print("❌ 主程序打包失败")
            print(f"错误输出: {result.stderr}")
            print(f"标准输出: {result.stdout}")
            
            # 检查build目录中的日志文件
            build_dir = current_dir / "build"
            if build_dir.exists():
                print("📁 build目录内容:")
                for item in build_dir.iterdir():
                    print(f"   📄 {item.name}")
                    if item.is_file() and item.suffix == '.log':
                        try:
                            with open(item, 'r', encoding='utf-8', errors='replace') as f:
                                log_content = f.read()
                                if len(log_content) > 500:
                                    print(f"   📝 日志文件 {item.name} 最后500字符:")
                                    print(f"      {log_content[-500:]}")
                                else:
                                    print(f"   📝 日志文件 {item.name} 内容:")
                                    print(f"      {log_content}")
                        except Exception as e:
                            print(f"   ❌ 无法读取日志文件 {item.name}: {e}")
            
            return False
            
    except FileNotFoundError as e:
        print(f"❌ 找不到文件或命令: {e}")
        print("💡 请确保PyInstaller已正确安装")
        return False
    except PermissionError as e:
        print(f"❌ 权限不足: {e}")
        print("💡 请以管理员身份运行脚本")
        return False
    except Exception as e:
        print(f"❌ 主程序打包过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def build_admin_tools():
    """构建管理工具"""
    print("\n🔧 开始构建管理工具...")
    
    current_dir = Path(__file__).parent
    
    # 检查管理工具文件是否存在
    admin_tools_file = current_dir / "admin_tools_gui.py"
    if not admin_tools_file.exists():
        print("❌ admin_tools_gui.py 文件不存在")
        return False
    
    print(f"✅ 找到管理工具文件: {admin_tools_file}")
    
    # 构建PyInstaller命令 - 管理工具只需要基本功能，不需要AI模型
    pyinstaller_cmd = [
        "python", "-m", "PyInstaller",
        "--onefile",  # 打包成单个exe文件
        "--windowed",  # 不显示控制台窗口
        "--name=VideoTrans管理工具",  # exe文件名
        # "--icon=admin_tools_icon.ico",  # 图标（已注释）
        f"--add-data={current_dir}/videotrans/license{os.pathsep}videotrans/license",  # 只需要许可证模块
        f"--add-data={current_dir}/videotrans/configure{os.pathsep}videotrans/configure",  # 配置模块
        f"--add-data={current_dir}/videotrans/util{os.pathsep}videotrans/util",  # 工具模块
        f"--add-data={current_dir}/videotrans/ui{os.pathsep}videotrans/ui",  # UI模块
        f"--add-data={current_dir}/videotrans/styles{os.pathsep}videotrans/styles",  # 样式模块
        f"--add-data={current_dir}/videotrans/language{os.pathsep}videotrans/language",  # 语言模块
        "--hidden-import=PySide6",  # 隐藏导入
        "--hidden-import=PyQt5",
        "--hidden-import=pymysql",
        "--hidden-import=sqlite3",
        "--hidden-import=json",
        "--hidden-import=datetime",
        "--hidden-import=pathlib",
        "--hidden-import=shutil",
        "--hidden-import=subprocess",
        "--hidden-import=threading",
        "--hidden-import=queue",
        "--hidden-import=uuid",
        "--hidden-import=hashlib",
        "--hidden-import=platform",
        "--hidden-import=zipfile",
        "--hidden-import=tempfile",
        "--hidden-import=webbrowser",
        "--hidden-import=requests",
        "--hidden-import=urllib",
        "--hidden-import=ssl",
        "--hidden-import=certifi",
        "--hidden-import=charset_normalizer",
        "--hidden-import=idna",
        "--hidden-import=urllib3",
        "--hidden-import=videotrans.license",  # 许可证模块
        "--hidden-import=videotrans.configure",  # 配置模块
        "--hidden-import=videotrans.util",  # 工具模块
        "--hidden-import=videotrans.ui",  # UI模块
        "--hidden-import=videotrans.util.ffmpeg_manager",  # FFmpeg管理器模块
        "--hidden-import=videotrans.util.torch_monkey_patch",  # PyTorch猴子补丁模块
        "--hidden-import=videotrans.util.torch_fix",  # PyTorch导入修复补丁模块
        "--hidden-import=videotrans.util.import_fix",  # 通用导入修复补丁模块
        # 排除不需要的模块
        "--exclude-module=torch",  # 排除PyTorch
        "--exclude-module=torchvision",  # 排除torchvision
        "--exclude-module=torchaudio",  # 排除torchaudio
        "--exclude-module=whisper",  # 排除Whisper
        "--exclude-module=faster_whisper",  # 排除Faster Whisper
        "--exclude-module=edge_tts",  # 排除Edge TTS
        "--exclude-module=pydub",  # 排除pydub
        "--exclude-module=librosa",  # 排除librosa
        "--exclude-module=soundfile",  # 排除soundfile
        "--exclude-module=transformers",  # 排除transformers
        "--exclude-module=tokenizers",  # 排除tokenizers
        "--exclude-module=openai",  # 排除openai
        "--exclude-module=videotrans.recognition",  # 排除语音识别模块
        "--exclude-module=videotrans.translator",  # 排除翻译模块
        "--exclude-module=videotrans.tts",  # 排除TTS模块
        "--exclude-module=videotrans.task",  # 排除任务模块
        "--exclude-module=videotrans.separate",  # 排除分离模块
        "--exclude-module=videotrans.winform",  # 排除WinForm模块
        "--exclude-module=videotrans.gui",  # 排除GUI模块
        "--exclude-module=videotrans.mainwin",  # 排除主窗口模块
        "--exclude-module=videotrans.process",  # 排除处理模块
        "--exclude-module=videotrans.component",  # 排除组件模块
        "--exclude-module=tensorboard",  # 排除tensorboard模块
        "--exclude-module=matplotlib.tests",  # 排除matplotlib测试模块
        "--exclude-module=numpy.tests",  # 排除numpy测试模块
        "--exclude-module=scipy.tests",  # 排除scipy测试模块
        "--distpath=dist",  # 输出到dist目录
        "--workpath=build",  # 工作目录
        "--specpath=build",  # spec文件目录
        str(admin_tools_file)  # 管理工具入口文件路径
    ]
    
    print("🔨 执行管理工具打包...")
    print(f"📁 工作目录: {current_dir}")
    print(f"📄 入口文件: {admin_tools_file}")
    
    # 打印完整的PyInstaller命令用于调试
    print("🔧 PyInstaller命令:")
    for i, cmd in enumerate(pyinstaller_cmd):
        print(f"   {i+1:2d}: {cmd}")
    
    try:
        # 执行PyInstaller - 修复编码问题
        print("🚀 开始执行PyInstaller...")
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=current_dir)
        
        print(f"📊 PyInstaller执行完成，返回码: {result.returncode}")
        
        if result.returncode == 0:
            print("✅ 管理工具打包成功！")
            
            # 检查生成的exe文件
            exe_file = current_dir / "dist" / "VideoTrans管理工具.exe"
            if exe_file.exists():
                file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
                print(f"📦 管理工具EXE文件: {exe_file}")
                print(f"📏 文件大小: {file_size:.2f} MB")
                return True
            else:
                print("❌ 管理工具EXE文件未生成")
                # 检查dist目录内容
                dist_dir = current_dir / "dist"
                if dist_dir.exists():
                    print("📁 dist目录内容:")
                    for item in dist_dir.iterdir():
                        print(f"   📄 {item.name}")
                return False
        else:
            print("❌ 管理工具打包失败")
            print(f"错误输出: {result.stderr}")
            print(f"标准输出: {result.stdout}")
            
            # 检查build目录中的日志文件
            build_dir = current_dir / "build"
            if build_dir.exists():
                print("📁 build目录内容:")
                for item in build_dir.iterdir():
                    print(f"   📄 {item.name}")
                    if item.is_file() and item.suffix == '.log':
                        try:
                            with open(item, 'r', encoding='utf-8', errors='replace') as f:
                                log_content = f.read()
                                if len(log_content) > 500:
                                    print(f"   📝 日志文件 {item.name} 最后500字符:")
                                    print(f"      {log_content[-500:]}")
                                else:
                                    print(f"   📝 日志文件 {item.name} 内容:")
                                    print(f"      {log_content}")
                        except Exception as e:
                            print(f"   ❌ 无法读取日志文件 {item.name}: {e}")
            
            return False
            
    except FileNotFoundError as e:
        print(f"❌ 找不到文件或命令: {e}")
        print("💡 请确保PyInstaller已正确安装")
        return False
    except PermissionError as e:
        print(f"❌ 权限不足: {e}")
        print("💡 请以管理员身份运行脚本")
        return False
    except Exception as e:
        print(f"❌ 管理工具打包过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def copy_essential_folders():
    """复制重要文件夹到构建目录"""
    print("\n📁 复制重要文件夹到构建目录...")
    
    current_dir = Path(__file__).parent
    dist_dir = Path("dist")
    
    # 需要复制的文件夹列表
    folders_to_copy = [
        ("ffmpeg", "ffmpeg"), 
        ("models", "models"),
        ("videotrans", "videotrans")
    ]
    
    copied_count = 0
    for source_name, dest_name in folders_to_copy:
        source_path = current_dir / source_name
        dest_path = dist_dir / dest_name
        
        try:
            if source_path.exists():
                # 如果目标目录已存在，先删除
                if dest_path.exists():
                    shutil.rmtree(dest_path)
                
                # 复制文件夹
                shutil.copytree(source_path, dest_path)
                print(f"✅ 已复制: {source_name} -> {dest_name}")
                copied_count += 1
            else:
                print(f"⚠️ 源文件夹不存在: {source_name}")
        except Exception as e:
            print(f"❌ 复制失败 {source_name}: {e}")
    
    print(f"📊 成功复制 {copied_count}/{len(folders_to_copy)} 个文件夹")
    return copied_count

def copy_cuda_installer():
    """复制CUDA安装脚本到构建目录"""
    print("\n🔧 复制CUDA安装脚本...")
    
    current_dir = Path(__file__).parent
    dist_dir = Path("dist")
    
    copied_files = 0
    
    # 复制CUDA安装脚本（保持原名）
    cuda_installer = current_dir / "cuda_complete_installer.py"
    if cuda_installer.exists():
        try:
            # 直接复制，不重命名
            dest_file = dist_dir / "cuda_complete_installer.py"
            shutil.copy2(cuda_installer, dest_file)
            print("✅ 已复制CUDA安装脚本: cuda_complete_installer.py")
            copied_files += 1
        except Exception as e:
            print(f"❌ 复制CUDA安装脚本失败: {e}")
    
    # 复制批处理文件
    bat_file = current_dir / "启动前请先管理员运行此程序.bat"
    if bat_file.exists():
        try:
            dest_bat = dist_dir / "启动前请先管理员运行此程序.bat"
            shutil.copy2(bat_file, dest_bat)
            print("✅ 已复制批处理文件: 启动前请先管理员运行此程序.bat")
            copied_files += 1
        except Exception as e:
            print(f"❌ 复制批处理文件失败: {e}")
    
    if copied_files > 0:
        return True
    else:
        print("❌ 没有找到CUDA安装相关文件")
        return False

def create_readme():
    """创建使用说明"""
    print("\n📝 创建使用说明...")
    
    readme_content = """# VideoTrans 程序包

## 包含文件

### VideoTrans主程序.exe
- 主程序，提供视频字幕提取、翻译、语音合成等功能
- 双击即可运行，无需安装Python或其他依赖
- **重要更新**：默认情况下不会在输出视频中嵌入字幕，保持原视频纯净

### VideoTrans管理工具.exe
- 管理工具，用于许可证管理、用户管理、系统统计等
- 双击即可运行，无需安装Python或其他依赖
- 支持MySQL云数据库连接，可管理云端许可证

### 重要文件夹
- **cuda/** - CUDA相关文件和安装工具
- **ffmpeg/** - FFmpeg视频处理工具（已优化，无弹窗）
- **models/** - AI模型文件
- **videotrans/** - 核心程序模块

## 使用说明

### 主程序使用
1. 双击 `VideoTrans主程序.exe` 启动程序
2. 首次运行会弹出许可证验证界面
3. 输入有效的许可证密钥进行验证
4. 验证成功后即可使用主程序功能
5. **字幕处理**：程序会生成字幕文件，但默认不会嵌入到输出视频中

### 管理工具使用
1. 双击 `VideoTrans管理工具.exe` 启动管理工具
2. 输入数据库连接信息（如需要）
3. 使用管理工具进行许可证管理
4. 支持生成、查看、管理许可证密钥

### CUDA加速配置
1. 如需GPU加速，请参考 `cuda/` 文件夹中的安装指南
2. 运行 `cuda/一键完整配置.bat` 进行一键环境配置
3. 该脚本会自动检测、安装和配置所有必要的CUDA组件
4. 配置完成后，程序会自动使用GPU加速功能

## 系统要求
- Windows 10/11 (64位)
- 至少 4GB 内存
- 至少 2GB 可用磁盘空间
- 网络连接（用于在线功能）
- NVIDIA GPU（可选，用于CUDA加速）

## 重要更新

### FFmpeg弹窗问题已解决
- 所有FFmpeg命令现在都使用无窗口模式运行
- 不会再出现命令行弹窗干扰用户体验
- 视频处理过程更加流畅

### 字幕处理优化
- 默认情况下不会在输出视频中嵌入字幕
- 字幕文件会单独生成，用户可选择是否嵌入
- 保持输出视频的纯净性

### 许可证系统升级
- 支持MySQL云数据库
- 一机一码绑定机制
- 智能缓存和离线验证
- 延迟激活机制

## 注意事项
- 首次运行可能需要较长时间加载
- 请确保网络连接正常以使用在线功能
- 如遇到问题，请查看程序日志文件
- 所有文件夹必须与exe文件在同一目录下
- 字幕文件会单独生成，不会自动嵌入视频

## 技术支持
如有问题请联系技术支持。
"""
    
    readme_file = Path("dist") / "使用说明.txt"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("✅ 使用说明创建完成")

def main():
    """主函数"""
    print("🎯 VideoTrans 完全自动构建脚本")
    print("=" * 50)
    
    # 1. 清理构建目录
    clean_build_directories()
    
    # 2. 检查依赖
    check_dependencies()
    
    # 3. 修复NumPy兼容性
    fix_numpy_compatibility()
    
    # 4. 检查表情符号编码
    fix_emoji_encoding()
    
    # 5. 测试TTS配音功能
    test_tts_functionality()
    
    # 6. 检查CUDA环境
    check_cuda_environment()
    
    # 7. 检查系统兼容性
    check_system_compatibility()
    
    # 8. 构建主程序
    main_success = build_main_program()
    
    # 9. 构建管理工具
    admin_success = build_admin_tools()
    
    # 10. 复制重要文件夹
    if main_success or admin_success:
        copied_folders = copy_essential_folders()
    
    # 11. 复制CUDA安装脚本
    if main_success or admin_success:
        copy_cuda_installer()
    
    # 12. 创建使用说明
    if main_success or admin_success:
        create_readme()
    
    # 13. 输出结果
    print("\n" + "=" * 50)
    print("🎉 构建完成！")
    
    if main_success and admin_success:
        print("✅ 主程序和管理工具构建成功")
        print("\n🎊 构建成功！")
        print("📦 输出目录: dist/")
        print("📁 已复制重要文件夹到构建目录")
        print("🚀 用户可以直接双击exe文件运行程序")
        print("\n📋 构建包含的文件:")
        print("   • VideoTrans主程序.exe")
        print("   • VideoTrans管理工具.exe")
        print("   • cuda_complete_installer.py (CUDA安装脚本)")
        print("   • 启动前请先管理员运行此程序.bat (CUDA安装批处理)")
        print("   • ffmpeg/ (视频处理工具)")
        print("   • models/ (AI模型文件)")
        print("   • videotrans/ (核心模块)")
        print("   • 使用说明.txt")
    elif main_success:
        print("✅ 主程序构建成功")
        print("❌ 管理工具构建失败")
        print("\n🎊 主程序构建成功！")
        print("📦 输出目录: dist/")
        print("📁 已复制重要文件夹到构建目录")
        print("🚀 用户可以直接双击exe文件运行程序")
        print("\n📋 构建包含的文件:")
        print("   • VideoTrans主程序.exe")
        print("   • cuda_complete_installer.py (CUDA安装脚本)")
        print("   • 启动前请先管理员运行此程序.bat (CUDA安装批处理)")
        print("   • ffmpeg/ (视频处理工具)")
        print("   • models/ (AI模型文件)")
        print("   • videotrans/ (核心模块)")
        print("   • 使用说明.txt")
    elif admin_success:
        print("❌ 主程序构建失败")
        print("✅ 管理工具构建成功")
        print("\n🎊 管理工具构建成功！")
        print("📦 输出目录: dist/")
        print("📁 已复制重要文件夹到构建目录")
        print("🚀 用户可以直接双击exe文件运行程序")
        print("\n📋 构建包含的文件:")
        print("   • VideoTrans管理工具.exe")
        print("   • cuda_complete_installer.py (CUDA安装脚本)")
        print("   • 启动前请先管理员运行此程序.bat (CUDA安装批处理)")
        print("   • ffmpeg/ (视频处理工具)")
        print("   • models/ (AI模型文件)")
        print("   • videotrans/ (核心模块)")
        print("   • 使用说明.txt")
    else:
        print("❌ 主程序和管理工具构建失败")
        print("\n⚠️ 构建失败，请检查错误信息")

if __name__ == "__main__":
    main() 