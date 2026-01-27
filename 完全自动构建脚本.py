#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 完全自动构建脚本3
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
        current_version = np.__version__
        print(f"📊 当前NumPy版本: {current_version}")
        
        # 检查NumPy版本，如果是2.x版本，降级到1.x
        version_parts = current_version.split('.')
        major = int(version_parts[0])
        
        if major >= 2:
            print("⚠️ 检测到NumPy 2.x版本，这可能导致兼容性问题")
            print("💡 正在尝试降级到NumPy 1.x版本...")
            
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "numpy<2.0"], 
                              check=True, capture_output=True, text=True,
                              creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                print("✅ NumPy降级成功")
                
                # 重新导入并检查版本
                import importlib
                importlib.reload(np)
                new_version = np.__version__
                print(f"📊 降级后NumPy版本: {new_version}")
                
            except subprocess.CalledProcessError as e:
                print(f"❌ NumPy降级失败: {e}")
                print("💡 建议手动运行: pip install numpy<2.0")
        else:
            print("✅ NumPy版本符合要求")
            
    except ImportError:
        print("❌ NumPy未安装")
    except Exception as e:
        print(f"⚠️ NumPy兼容性检查失败: {e}")
        print("💡 继续构建，但可能遇到兼容性问题")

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

# 已移除：CUDA 环境检查（彻底删除）

# 已移除：CUDA 传统检查（彻底删除）

def check_system_compatibility():
    """检查系统兼容性"""
    print("\n🔍 检查系统兼容性...")
    
    try:
        # 跳过CUDA环境检查（已移除CUDA逻辑）
        print("⏭️ 跳过CUDA环境检查（已移除CUDA逻辑）")
        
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
    
    # 设置构建环境变量，减少警告
    os.environ['PYTHONWARNINGS'] = 'ignore::UserWarning'
    os.environ['PYTHONHASHSEED'] = '0'
    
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
    
    # 跳过PyTorch/torchaudio相关检查（已移除CUDA/PyTorch逻辑）
    print("⏭️ 跳过PyTorch/torchaudio相关检查（已移除CUDA/PyTorch逻辑）")
    
    # 检查图标文件是否存在
    icon_file = current_dir / "mimi_icon.ico"
    if not icon_file.exists():
        print("⚠️ 图标文件 mimi_icon.ico 不存在，尝试创建...")
        try:
            # 尝试运行图标创建脚本
            icon_script = current_dir / "create_mimi_icon.py"
            if icon_script.exists():
                subprocess.run([sys.executable, str(icon_script)], check=True,
                              creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
                if icon_file.exists():
                    print("✅ 图标文件创建成功")
                else:
                    print("⚠️ 图标文件创建失败，将使用默认图标")
            else:
                print("⚠️ 图标创建脚本不存在，将使用默认图标")
        except Exception as e:
            print(f"⚠️ 创建图标失败: {e}，将使用默认图标")
    else:
        print(f"✅ 找到图标文件: {icon_file}")
    
    # 构建PyInstaller命令 - 修复路径分隔符问题
    pyinstaller_cmd = [
        "python", "-m", "PyInstaller",
        "--onefile",  # 打包成单个exe文件
        "--runtime-hook=runtime_hook_videotrans.py",  # 运行时钩子
        "--windowed",  # 禁用命令行窗口（黑窗口）
        "--name=VideoTrans主程序",  # exe文件名
        f"--icon={icon_file}",  # 使用自定义图标（mimi_icon.ico）
        f"--add-data={current_dir}/videotrans{os.pathsep}videotrans",  # 添加videotrans目录
        
        # 注意：models文件夹（1.6GB）不打包到exe中
        # 需要在程序运行时从外部加载
        # 请确保models文件夹与exe在同一目录
        f"--add-data={current_dir}/ffmpeg{os.pathsep}ffmpeg",  # 添加ffmpeg目录
        # f"--add-data={current_dir}/models{os.pathsep}models",  # 注释：models太大，不打包  # 添加models目录
        f"--add-data={current_dir}/docs{os.pathsep}docs",  # 添加docs目录
        # 已移除CUDA目录注入，减小体积并加快构建速度
        f"--add-data={current_dir}/videotrans/styles{os.pathsep}videotrans/styles",  # 添加styles目录
        f"--add-data={current_dir}/videotrans/language{os.pathsep}videotrans/language",  # 添加language目录
        f"--add-data={current_dir}/videotrans/prompts{os.pathsep}videotrans/prompts",  # 添加prompts目录
        f"--add-data={current_dir}/videotrans/separate{os.pathsep}videotrans/separate",  # 添加separate目录
        f"--add-data={current_dir}/videotrans/license{os.pathsep}videotrans/license",  # 添加license目录
        f"--add-data={current_dir}/videotrans/util{os.pathsep}videotrans/util",  # 添加util目录（包含auto_dependency_updater.py）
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
        # "--hidden-import=PyQt5",  # 注释掉PyQt5，避免与PySide6冲突
        "--hidden-import=pyexpat",  # XML解析器（pkg_resources需要）
        "--hidden-import=xml.etree.ElementTree",  # XML支持
        "--hidden-import=xml.parsers.expat",  # XML解析器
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
        # [EDGE_TTS] 不内嵌 edge-tts，使用外部版本（方案三）
        # "--hidden-import=edge_tts",  # 已注释：不内嵌 Edge TTS
        # "--hidden-import=edge_tts.communicate",  # 已注释
        # "--hidden-import=edge_tts.list_voices",  # 已注释
        "--hidden-import=aiohttp",  # 异步HTTP库（其他模块也需要）
        "--hidden-import=aiohttp.client",
        "--hidden-import=aiohttp.connector",
        "--hidden-import=certifi",  # SSL证书
        "--hidden-import=ssl",  # SSL支持
        "--hidden-import=certifi.core",  # certifi核心
        "--hidden-import=websockets",  # WebSocket支持（其他模块也需要）
        "--hidden-import=websockets.client",
        "--hidden-import=websockets.protocol",
        "--hidden-import=asyncio",  # 异步IO支持
        "--hidden-import=pydub",  # 音频处理
        "--hidden-import=torch",  # PyTorch核心
        "--hidden-import=torch.nn",  # PyTorch神经网络
        "--hidden-import=torch.cuda",  # PyTorch CUDA支持
        "--hidden-import=torch.backends.cudnn",  # cuDNN支持
        "--hidden-import=torch._C",  # PyTorch C扩展
        "--hidden-import=torchaudio",  # 音频处理
        "--hidden-import=torchaudio.backend",
        "--hidden-import=torchaudio.transforms",
        "--hidden-import=whisper",  # Whisper语音识别
        "--hidden-import=faster_whisper",  # Faster Whisper
        "--hidden-import=openai",  # OpenAI API
        "--hidden-import=numpy",  # NumPy
        "--hidden-import=scipy",  # SciPy
        "--hidden-import=librosa",  # 音频分析
        "--hidden-import=soundfile",  # 音频文件处理
        "--hidden-import=videotrans",  # 主模块
        "--hidden-import=videotrans.license",  # 许可证模块
        "--hidden-import=videotrans.configure",  # 配置模块
        "--hidden-import=videotrans.recognition",  # 语音识别模块
        "--hidden-import=videotrans.util.auto_dependency_updater",  # 自动依赖更新器
        "--hidden-import=videotrans.util.update_progress_dialog",  # 更新进度对话框
        "--hidden-import=videotrans.util.ffmpeg_manager",  # FFmpeg管理器模块
        "--hidden-import=videotrans.util.pe_file_modifier",  # PE文件修改器模块
        "--hidden-import=videotrans.util.import_fix",  # 通用导入修复补丁模块
        "--hidden-import=videotrans.util.optional_imports",  # 可选导入包装器
        "--hidden-import=videotrans.util.global_import_safety",  # 全局导入安全机制
        "--hidden-import=videotrans.util.enhanced_global_import_safety",  # 增强全局导入安全机制
        "--hidden-import=videotrans.util.faster_whisper_wrapper",  # faster_whisper包装器",  # 全局导入安全机制",  # 可选导入包装器
        "--hidden-import=sp",  # 主程序模块（包含主题管理器）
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
        # [EDGE_TTS] 不内嵌 edge-tts，使用外部版本（方案三）
        # "--collect-submodules=edge_tts",  # 已注释：不收集edge_tts子模块
        "--collect-submodules=torch",  # 收集torch所有子模块
        "--collect-submodules=torchaudio",  # 收集torchaudio所有子模块
        # GPU版本PyTorch在打包后不可用，已删除
                 "--exclude-module=tensorboard",  # 排除tensorboard模块
        "--exclude-module=matplotlib.tests",  # 排除matplotlib测试模块
        "--exclude-module=numpy.tests",  # 排除numpy测试模块
        "--exclude-module=scipy.tests",  # 排除scipy测试模块
        # "--exclude-module=torch",  # 排除torch  # 已恢复PyTorch支持
        # "--exclude-module=torchvision",  # 排除torchvision  # 已恢复PyTorch支持
        # "--exclude-module=torchaudio",  # 排除torchaudio  # 已恢复PyTorch支持
        "--exclude-module=pysqlite2",  # 排除pysqlite2
        "--exclude-module=MySQLdb",  # 排除MySQLdb
        "--exclude-module=psycopg2",  # 排除psycopg2
        "--exclude-module=transformers",  # 排除transformers
        "--exclude-module=tokenizers",  # 排除tokenizers
        "--exclude-module=numba",  # 排除numba
        "--exclude-module=llvmlite",  # 排除llvmlite
        "--exclude-module=PyQt5",  # 排除PyQt5，避免与PySide6冲突
        "--exclude-module=edge_tts",  # [EDGE_TTS] 排除edge_tts，使用外部版本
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
        print("💡 注意：构建过程中可能会出现一些警告，这是正常的")
        print("💡 如果看到CUDA相关警告，这是预期的（程序将在CPU模式下运行）")
        
        # 实时输出 PyInstaller 日志，便于观察进度
        with subprocess.Popen(pyinstaller_cmd, cwd=current_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') as proc:
            for line in proc.stdout:
                # 过滤掉一些常见的无关警告
                if any(warning in line for warning in [
                    "Hidden import", "not found",
                    "Library nvcuda.dll required via ctypes not found",
                    "Library cudart64.dll required via ctypes not found",
                    "UserWarning: A NumPy version",
                    "PydanticExperimentalWarning",
                    "Failed to collect submodules",
                    "ImportError: Numba needs NumPy",
                    "A module that was compiled using NumPy 1.x",
                    "Traceback (most recent call last)",
                    "File \"C:\\Users\\Administrator\\AppData\\Local\\Programs\\Python\\Python311\\Lib\\site-packages\\PyInstaller\\isolated\\_child.py\"",
                    "warnings.warn(",
                    "MONKEY] PyTorch版本",
                    "TORCH] PyTorch版本",
                    "TORCH] _C模块正常",
                    "TORCH] CUDA不可用"
                ]):
                    # 只显示重要的警告，忽略PyTorch和NumPy相关的警告
                    if "ERROR" in line and not any(ignore in line for ignore in [
                        "NumPy", "torch", "PyTorch", "CUDA", "nvcuda", "cudart64"
                    ]):
                        print(f"⚠️ {line.rstrip()}")
                else:
                    print(line.rstrip())
            returncode = proc.wait()
        
        print(f"📊 PyInstaller执行完成，返回码: {returncode}")
        
        if returncode == 0:
            print("✅ 主程序打包成功！")
            
            # 检查生成的exe文件
            exe_file = current_dir / "dist" / "VideoTrans主程序.exe"
            if exe_file.exists():
                file_size = exe_file.stat().st_size / (1024 * 1024)  # MB
                print(f"📦 主程序EXE文件: {exe_file}")
                print(f"📏 文件大小: {file_size:.2f} MB")
                
                # [EDGE_TTS] 复制默认 edge-tts 到 dist 目录
                print("\n🔧 复制默认 edge-tts...")
                try:
                    import site
                    edge_tts_path = None
                    
                    # 查找 edge-tts 安装路径
                    for site_dir in site.getsitepackages():
                        test_path = Path(site_dir) / 'edge_tts'
                        if test_path.exists():
                            edge_tts_path = test_path
                            break
                    
                    if edge_tts_path:
                        default_dir = current_dir / "dist" / "edge_tts_default"
                        
                        # 删除旧的
                        if default_dir.exists():
                            shutil.rmtree(default_dir)
                        
                        # 复制新的
                        shutil.copytree(edge_tts_path, default_dir)
                        
                        # 获取版本
                        try:
                            version_file = default_dir / '__version__.py'
                            if version_file.exists():
                                with open(version_file, 'r', encoding='utf-8') as f:
                                    for line in f:
                                        if '__version__' in line:
                                            version = line.split('=')[1].strip().strip('"\'')
                                            print(f"✅ 已复制默认 edge-tts: {version}")
                                            break
                            else:
                                print(f"✅ 已复制默认 edge-tts")
                        except:
                            print(f"✅ 已复制默认 edge-tts")
                        
                        print(f"📁 位置: {default_dir}")
                    else:
                        print("⚠️ 未找到 edge-tts，跳过复制")
                        print("💡 打包后的程序将在首次运行时自动安装")
                
                except Exception as e:
                    print(f"⚠️ 复制 edge-tts 失败: {e}")
                    print("💡 打包后的程序将在首次运行时自动安装")
                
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
    """构建管理工具 - 已删除"""
    print("\n🔧 管理工具构建功能已删除")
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
    ]  # 已移除CUDA目录复制
    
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

# 在构建脚本中添加CUDA相关文件的复制
def copy_cuda_files():
    """复制CUDA相关文件到构建目录"""
    print("\n🔧 复制CUDA相关文件...")
    
    current_dir = Path.cwd()
    dist_dir = current_dir / "dist"
    
    # 复制CUDA配置文件
    cuda_config = current_dir / "cuda_config.json"
    if cuda_config.exists():
        dest_file = dist_dir / "cuda_config.json"
        shutil.copy2(cuda_config, dest_file)
        print("✅ 已复制CUDA配置文件: cuda_config.json")
    else:
        print("⚠️ 未找到CUDA配置文件")
    
    # 复制CUDA安装脚本
    cuda_installer = current_dir / "cuda_auto_install.py"
    if cuda_installer.exists():
        dest_file = dist_dir / "cuda_auto_install.py"
        shutil.copy2(cuda_installer, dest_file)
        print("✅ 已复制CUDA安装脚本: cuda_auto_install.py")
    else:
        print("⚠️ 未找到CUDA安装脚本")
    
    # 复制CUDA修复脚本
    cuda_fix = current_dir / "comprehensive_cuda_fix.py"
    if cuda_fix.exists():
        dest_file = dist_dir / "comprehensive_cuda_fix.py"
        shutil.copy2(cuda_fix, dest_file)
        print("✅ 已复制CUDA修复脚本: comprehensive_cuda_fix.py")
    else:
        print("⚠️ 未找到CUDA修复脚本")
    
    print("✅ CUDA相关文件复制完成")

# 已移除：CUDA安装脚本复制（减少体积）
# def copy_cuda_installer():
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
- （已移除CUDA相关文件和安装工具）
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

### GPU加速说明
- 已移除打包内置CUDA/显卡相关依赖，减少体积与构建时间
- 如需GPU加速，请手动在目标环境安装合适的GPU依赖（不随本程序分发）

## 系统要求
- Windows 10/11 (64位)
- 至少 4GB 内存
- 至少 2GB 可用磁盘空间
- 网络连接（用于在线功能）
- NVIDIA GPU（可选）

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
    
    # 6. 跳过CUDA环境检查（已移除CUDA逻辑）
    print("⏭️ 跳过CUDA环境检查（已移除CUDA逻辑）")
    
    # 7. 检查系统兼容性
    check_system_compatibility()
    
    # 8. 构建主程序
    main_success = build_main_program()
    
    # 9. 管理工具构建 - 已删除
    admin_success = False
    
    # 10. 复制重要文件夹
    if main_success or admin_success:
        copied_folders = copy_essential_folders()
    
    # 11. 复制CUDA相关文件
    if main_success or admin_success:
        copy_cuda_files()
        
        # 复制CUDA自动安装脚本
        cuda_installer_bat = Path(__file__).parent / "CUDA自动安装.bat"
        if cuda_installer_bat.exists():
            dest_file = Path("dist") / "CUDA自动安装.bat"
            shutil.copy2(cuda_installer_bat, dest_file)
            print("✅ 已复制CUDA自动安装脚本: CUDA自动安装.bat")
        else:
            print("⚠️ 未找到CUDA自动安装脚本")
    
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
        print("   • ffmpeg/ (视频处理工具)")
        print("   • models/ (AI模型文件)")
        print("   • videotrans/ (核心模块)")
        print("   • 使用说明.txt")
    else:
        print("❌ 主程序和管理工具构建失败")
        print("\n⚠️ 构建失败，请检查错误信息")

if __name__ == "__main__":
    main() 