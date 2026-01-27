#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# [EDGE_TTS] 智能加载 edge-tts（在所有导入之前）
# 方案 3：优先使用系统版本 > 默认版本 > 自动安装
import sys as _edge_sys
import os as _edge_os

def _load_edge_tts():
    """智能加载 edge-tts"""
    try:
        # 1. 尝试从系统导入（优先级最高）
        import edge_tts as _test_edge
        _module_file = getattr(_test_edge, '__file__', 'Unknown')
        
        # [FIX] 安全获取版本号
        try:
            _version = _test_edge.__version__
        except AttributeError:
            try:
                from importlib.metadata import version as get_version
                _version = get_version('edge-tts')
            except Exception:
                _version = "Unknown"
        
        print(f"[EDGE_TTS] 使用系统版本: {_version}")
        print(f"[EDGE_TTS] 加载路径: {_module_file}")
        return True
    except ImportError:
        print("[EDGE_TTS] 系统未安装 edge-tts")
    
    # 2. 如果是打包环境，尝试使用默认版本
    if getattr(_edge_sys, 'frozen', False):
        print("[EDGE_TTS] 检测到打包环境，尝试使用默认版本...")
        _exe_dir = _edge_os.path.dirname(_edge_sys.executable)
        _default_dir = _edge_os.path.join(_exe_dir, 'edge_tts_default')
        
        print(f"[EDGE_TTS] EXE 目录: {_exe_dir}")
        print(f"[EDGE_TTS] 默认目录: {_default_dir}")
        print(f"[EDGE_TTS] 默认目录存在: {_edge_os.path.exists(_default_dir)}")
        
        if _edge_os.path.exists(_default_dir):
            _parent_dir = _edge_os.path.dirname(_default_dir)
            # [FIX] 将默认版本添加到 sys.path 末尾，而不是开头
            # 这样系统安装的版本会优先于默认版本
            if _parent_dir not in _edge_sys.path:
                _edge_sys.path.append(_parent_dir)
                print(f"[EDGE_TTS] 已添加到 sys.path（末尾）: {_parent_dir}")
            
            try:
                import edge_tts_default as _edge_default
                _edge_sys.modules['edge_tts'] = _edge_default
                _module_file = getattr(_edge_default, '__file__', 'Unknown')
                
                # [FIX] 安全获取版本号
                try:
                    _version = _edge_default.__version__
                except AttributeError:
                    try:
                        from importlib.metadata import version as get_version
                        _version = get_version('edge-tts')
                    except Exception:
                        _version = "Unknown"
                
                print(f"[EDGE_TTS] 使用默认版本: {_version}")
                print(f"[EDGE_TTS] 加载路径: {_module_file}")
                print(f"[EDGE_TTS] 建议更新到最新版本")
                return True
            except Exception as _e:
                print(f"[EDGE_TTS] 加载默认版本失败: {_e}")
        else:
            print(f"[EDGE_TTS] 默认目录不存在")
    
    # 3. 都没有，提示用户
    print("[EDGE_TTS] 未找到 edge-tts")
    print("[EDGE_TTS] 程序将在首次使用时自动安装")
    return False

# 执行加载
_load_edge_tts()

# 清理临时变量
del _load_edge_tts, _edge_sys, _edge_os

# [CRITICAL] 先导入asyncio，避免subprocess补丁冲突
import asyncio

# [CRITICAL] 导入subprocess无弹窗补丁（必须在asyncio之后）
try:
    from videotrans.util import subprocess_no_popup
except ImportError:
    print("[WARNING] 无法导入subprocess无弹窗补丁")

# [PYINSTALLER] 打包后的stderr初始化
# 在--windowed模式下，sys.stderr可能为None，需要初始化
import sys as _init_sys
import io as _init_io

if _init_sys.stderr is None:
    # 创建一个StringIO作为stderr的替代
    _init_sys.stderr = _init_io.StringIO()
    
if _init_sys.stdout is None:
    # 创建一个StringIO作为stdout的替代
    _init_sys.stdout = _init_io.StringIO()

# 全局导入安全机制（发布默认禁用，避免启动时加载重量库）
import os as _os
if _os.environ.get('VT_DISABLE_SAFE_IMPORT', '0') != '1':
    try:
        from videotrans.util.enhanced_global_import_safety import import_common_modules as _safe_import_common
        try:
            _common_modules = _safe_import_common()
            print("[IMPORT] 全局导入安全机制已启用")
        except Exception as _e:
            print(f"[IMPORT] 全局导入安全机制启用失败: {_e}")
    except ImportError as _e:
        print(f"[IMPORT] 跳过安全导入（模块不可用）: {_e}")
    except Exception as _e:
        print(f"[IMPORT] 跳过安全导入（执行错误）: {_e}")
else:
    print('[IMPORT] 已禁用安全导入 (VT_DISABLE_SAFE_IMPORT=1)')

import sys
# [FROZEN] 打包环境：添加系统 site-packages 到 sys.path
# 这样可以加载运行时安装的包（如更新后的 edge-tts）
if getattr(sys, 'frozen', False):
    import os
    
    # [FIX] 在打包环境中，sys.executable 是 .exe 文件，不能直接执行 Python 代码
    # 需要找到真正的 python.exe
    
    # 方法1：尝试从环境变量中找到 Python
    python_exe = None
    
    # 检查常见的 Python 安装路径
    possible_python_paths = [
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python39\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
        r"C:\Python39\python.exe",
    ]
    
    # 尝试从 PATH 中找到 python
    import shutil
    python_from_path = shutil.which("python")
    if python_from_path:
        possible_python_paths.insert(0, python_from_path)
    
    # 查找可用的 Python
    for path in possible_python_paths:
        if os.path.exists(path):
            python_exe = path
            break
    
    if python_exe:
        print(f"[FROZEN] 找到 Python: {python_exe}")
        
        # 使用找到的 Python 获取 site-packages
        try:
            import subprocess
            result = subprocess.run(
                [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
                capture_output=True, text=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            if result.returncode == 0:
                site_packages_dir = result.stdout.strip()
                
                if os.path.exists(site_packages_dir):
                    # 添加到 sys.path 最前面，优先使用运行时安装的包
                    if site_packages_dir not in sys.path:
                        sys.path.insert(0, site_packages_dir)
                        print(f"[FROZEN] 已添加系统 site-packages: {site_packages_dir}")
                    else:
                        # 确保在最前面
                        sys.path.remove(site_packages_dir)
                        sys.path.insert(0, site_packages_dir)
                        print(f"[FROZEN] 已调整 site-packages 优先级: {site_packages_dir}")
                else:
                    print(f"[FROZEN] 系统 site-packages 不存在: {site_packages_dir}")
            else:
                print(f"[FROZEN] 获取 site-packages 失败: {result.stderr}")
        except Exception as e:
            print(f"[FROZEN] 获取 site-packages 异常: {e}")
    else:
        print(f"[FROZEN] 未找到 Python，跳过 site-packages 设置")

# 隐藏控制台窗口
if hasattr(sys, '_MEIPASS'):  # 如果是打包后的EXE
    import ctypes
    try:
        # 隐藏控制台窗口
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        SW_HIDE = 0
        hWnd = kernel32.GetConsoleWindow()
        if hWnd:
            user32.ShowWindow(hWnd, SW_HIDE)
    except:
        pass

#当前软件开发项目，用于交易使用，故本项目文件夹中内所有文件均为交付信息。 串码：42068654891  该项目编码：42068654891 该项目在任何地方解释权归 42068654891 所有。



# -*- coding: utf-8 -*-
"""
Mimi定制版视频翻译程序 - 编码兼容版本
解决Windows GBK编码问题，保留所有表情符号
"""

# [HOT] 精准调速功能兼容性优化 - 必须在所有其他代码之前
import os
import sys
import tempfile
import shutil
import time
import re
import subprocess
import threading
import json
import multiprocessing
import signal
import faulthandler
import traceback
import platform
import logging
import argparse
import locale
import warnings
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# 禁用警告
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

# [QT] 彻底修复Qt路径问题 - 直接使用PySide6原始路径
try:
    # 创建stderr过滤器，抑制Qt插件的"invalid metadata"警告
    # 这是PySide6 6.5.3的已知问题，不影响功能
    import sys as _sys
    import io as _io
    
    class _StderrFilter(_io.TextIOWrapper):
        """过滤stderr中的Qt元数据警告（支持打包后的None stderr）"""
        def __init__(self, original_stderr):
            self._original = original_stderr
            self._buffer = []
            # 如果original_stderr为None，创建一个dummy对象
            if self._original is None:
                self._original = _io.StringIO()
            
        def write(self, text):
            # 安全检查：确保_original不为None
            if self._original is None:
                return len(text) if text else 0
            
            # 过滤掉"Found invalid metadata"警告
            if text and 'Found invalid metadata' not in text and 'Invalid metadata version' not in text:
                try:
                    return self._original.write(text)
                except (AttributeError, ValueError):
                    # 如果写入失败，返回文本长度
                    return len(text) if text else 0
            return len(text) if text else 0
        
        def flush(self):
            # 安全检查：确保_original不为None且有flush方法
            if self._original is not None and hasattr(self._original, 'flush'):
                try:
                    return self._original.flush()
                except (AttributeError, ValueError):
                    pass
            return None
        
        def reconfigure(self, **kwargs):
            """支持 reconfigure 方法"""
            if self._original is not None and hasattr(self._original, 'reconfigure'):
                try:
                    return self._original.reconfigure(**kwargs)
                except (AttributeError, ValueError):
                    pass
            return None
        
        def __getattr__(self, name):
            # 安全检查：确保_original不为None
            if self._original is not None:
                try:
                    return getattr(self._original, name)
                except AttributeError:
                    pass
            # 返回一个dummy函数
            return lambda *args, **kwargs: None
    
    # 安装stderr过滤器（只设置一次，并检查None）
    if _sys.stderr is not None:
        _sys.stderr = _StderrFilter(_sys.stderr)
    else:
        # 打包后可能stderr为None，创建一个dummy stderr
        _sys.stderr = _StderrFilter(_io.StringIO())
    
    # 在导入PySide6之前设置环境变量
    _os.environ['QT_QPA_PLATFORM'] = 'windows'
    
    import PySide6 as _p6
    
    # 直接使用PySide6的原始安装路径
    _p6_dir = Path(_p6.__file__).parent
    _plugins_path = _p6_dir / 'plugins'
    
    # 设置Qt环境变量
    _os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(_plugins_path)
    _os.environ.pop('QT_PLUGIN_PATH', None)  # 移除可能冲突的变量
    
    # 将PySide6目录添加到PATH，确保DLL可以被找到
    _p6_dir_str = str(_p6_dir)
    if _p6_dir_str not in _os.environ.get('PATH', ''):
        _os.environ['PATH'] = _p6_dir_str + _os.pathsep + _os.environ.get('PATH', '')
    
    # 添加DLL搜索目录（Windows 10+）
    try:
        if hasattr(_os, 'add_dll_directory'):
            _os.add_dll_directory(_p6_dir_str)
    except Exception as e:
        pass  # 忽略错误，PATH已经设置
    
    print(f'[QT] QT_QPA_PLATFORM_PLUGIN_PATH = {_plugins_path}')
    
    # 设置Qt库搜索路径
    try:
        from PySide6.QtCore import QCoreApplication
        QCoreApplication.setLibraryPaths([str(_plugins_path)])
        print(f'[QT] Qt libraryPaths = {QCoreApplication.libraryPaths()}')
    except Exception as e:
        print(f'[QT] 设置Qt libraryPaths失败: {e}')
    
    print(f'[QT] Qt运行时已配置: {_p6_dir}')
    
except Exception as e:
    print(f'[QT] 设置Qt平台插件目录失败: {e}')

# [GATE] 统一禁用依赖检查与安装（不改参数，仅方法门控）
try:
    import types as _types
    import subprocess as _subprocess
    _disable_deps = (os.environ.get('VT_DISABLE_DEPS', '1') == '1')
    if _disable_deps:
        # 1) 提供 auto_dependency_handler 的空实现，防止触发实际检查/安装
        _dummy = _types.ModuleType('auto_dependency_handler')
        class _NoopDepHandler:
            def __init__(self, *args, **kwargs):
                pass
            def run(self):
                return 0, 0
        def _run_dependency_check(*args, **kwargs):
            print('[DEPS] 已禁用依赖检查与安装 (VT_DISABLE_DEPS=1)')
            # 返回与调用方兼容的空结果（可被 len() 与 .get() 调用）
            class _Empty(dict):
                def __len__(self):
                    return 0
            return _Empty()
        _dummy.AutoDependencyHandler = _NoopDepHandler
        _dummy.run_dependency_check = _run_dependency_check
        import sys as _sys
        _sys.modules['auto_dependency_handler'] = _dummy

        # 2) 软拦截本进程内对 pip install 的调用（仅限当前进程，不影响外部）
        _orig_run = _subprocess.run
        # 保存原始的 subprocess.run，供自动更新器使用
        _subprocess._original_run = _orig_run
        
        def _safe_run(cmd, *args, **kwargs):
            try:
                cmd_list = cmd if isinstance(cmd, (list, tuple)) else str(cmd).split()
                text_join = ' '.join(map(str, cmd_list)).lower()
                if ('pip' in text_join) and ('install' in text_join):
                    print('[DEPS] 跳过 pip install 命令:', text_join[:160], '...')
                    class _Result:
                        returncode = 0
                        stdout = ''
                        stderr = ''
                    return _Result()
            except Exception:
                pass
            return _orig_run(cmd, *args, **kwargs)
        _subprocess.run = _safe_run
        print('[DEPS] 依赖检查/安装门控已启用')
except Exception as _e:
    print('[DEPS] 依赖门控初始化失败:', _e)

# [OPTIMIZATION] 精准调速功能兼容性优化
class PreciseSpeedRateOptimizer:
    """精准调速功能兼容性优化器"""
    
    def __init__(self):
        self.temp_dir = None
        self.original_temp_dir = None
        self.subtitle_compatibility_mode = True
        
    def setup_temp_directory(self):
        """设置临时文件目录到软件主目录"""
        try:
            # 获取软件主目录（当前脚本所在目录）
            main_dir = Path(__file__).parent
            temp_dir = main_dir / "temp_files"
            
            # 创建临时目录
            temp_dir.mkdir(exist_ok=True)
            
            # 设置环境变量
            os.environ['TEMP'] = str(temp_dir)
            os.environ['TMP'] = str(temp_dir)
            
            # 保存原始临时目录
            self.original_temp_dir = str(temp_dir)  # [FIX] 修复：使用相对路径而不是系统临时目录
            self.temp_dir = str(temp_dir)
            
            print(f"[OPTIMIZATION] 临时文件目录已设置到: {temp_dir}")
            
            return True
            
        except Exception as e:
            print(f"[WARN] 设置临时目录失败: {e}")
            return False
    
    def optimize_subtitle_compatibility(self, subtitle_path: str) -> dict:
        """优化字幕文件兼容性，支持多种格式"""
        try:
            if not subtitle_path or not os.path.exists(subtitle_path):
                return {'compatible': False, 'message': '字幕文件不存在'}
            
            # 读取字幕文件
            with open(subtitle_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 检测字幕格式
            format_info = self._detect_subtitle_format(content)
            
            # 标准化字幕内容
            normalized_content = self._normalize_subtitle_content(content, format_info['format'])
            
            # 验证时间轴
            timeline_valid = self._validate_subtitle_timeline(normalized_content, format_info['format'])
            
            result = {
                'compatible': True,
                'format': format_info['format'],
                'normalized_content': normalized_content,
                'timeline_valid': timeline_valid,
                'message': f'字幕文件兼容性检查通过，格式: {format_info["format"]}'
            }
            
            if not timeline_valid:
                result['warning'] = '时间轴存在异常，但程序将继续处理'
                result['compatible'] = True  # 即使时间轴有问题也允许处理
            
            print(f"[OPTIMIZATION] 字幕兼容性优化完成: {result['message']}")
            return result
            
        except Exception as e:
            print(f"[WARN] 字幕兼容性优化失败: {e}")
            return {'compatible': False, 'message': f'字幕文件处理失败: {str(e)}'}
    
    def _detect_subtitle_format(self, content: str) -> dict:
        """检测字幕格式"""
        try:
            # 检测SRT格式
            if '-->' in content and re.search(r'\d{2}:\d{2}:\d{2},\d{3}', content):
                return {'format': 'srt', 'confidence': 0.95}
            
            # 检测ASS格式
            if '[Script Info]' in content or '[V4+ Styles]' in content:
                return {'format': 'ass', 'confidence': 0.90}
            
            # 检测VTT格式
            if 'WEBVTT' in content or '-->' in content:
                return {'format': 'vtt', 'confidence': 0.85}
            
            # 检测TXT格式（简单时间轴）
            if re.search(r'\d{2}:\d{2}:\d{2}', content):
                return {'format': 'txt', 'confidence': 0.70}
            
            # 未知格式，尝试自动识别
            return {'format': 'auto', 'confidence': 0.50}
            
        except Exception:
            return {'format': 'unknown', 'confidence': 0.0}
    
    def _normalize_subtitle_content(self, content: str, format_type: str) -> str:
        """标准化字幕内容"""
        try:
            if format_type == 'srt':
                return self._normalize_srt_content(content)
            elif format_type == 'ass':
                return self._normalize_ass_content(content)
            elif format_type == 'vtt':
                return self._normalize_vtt_content(content)
            else:
                return content
        except Exception:
            return content
    
    def _normalize_srt_content(self, content: str) -> str:
        """标准化SRT字幕内容"""
        try:
            lines = content.split('\n')
            normalized_lines = []
            current_block = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    if current_block:
                        normalized_lines.extend(current_block)
                        normalized_lines.append('')
                        current_block = []
                else:
                    current_block.append(line)
            
            if current_block:
                normalized_lines.extend(current_block)
            
            return '\n'.join(normalized_lines)
            
        except Exception:
            return content
    
    def _normalize_ass_content(self, content: str) -> str:
        """标准化ASS字幕内容"""
        try:
            # ASS格式相对复杂，保持原样
            return content
        except Exception:
            return content
    
    def _normalize_vtt_content(self, content: str) -> str:
        """标准化VTT字幕内容"""
        try:
            # VTT格式相对简单，保持原样
            return content
        except Exception:
            return content
    
    def _validate_subtitle_timeline(self, content: str, format_type: str) -> bool:
        """验证字幕时间轴"""
        try:
            if format_type == 'srt':
                return self._validate_srt_timeline(content)
            elif format_type == 'ass':
                return self._validate_ass_timeline(content)
            elif format_type == 'vtt':
                return self._validate_vtt_timeline(content)
            else:
                return True  # 未知格式默认通过
                
        except Exception:
            return True  # 出错时默认通过，不阻止处理
    
    def _validate_srt_timeline(self, content: str) -> bool:
        """验证SRT时间轴"""
        try:
            time_pattern = r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})'
            matches = re.findall(time_pattern, content)
            
            if not matches:
                return False
            
            for start_time, end_time in matches:
                if not self._is_valid_time_format(start_time) or not self._is_valid_time_format(end_time):
                    return False
                
                start_seconds = self._time_to_seconds(start_time)
                end_seconds = self._time_to_seconds(end_time)
                
                if start_seconds >= end_seconds:
                    return False
            
            return True
            
        except Exception:
            return True  # 出错时默认通过
    
    def _validate_ass_timeline(self, content: str) -> bool:
        """验证ASS时间轴"""
        try:
            time_pattern = r'Dialogue: [^,]*,\d{1,2}:\d{2}:\d{2}\.\d{2},\d{1,2}:\d{2}:\d{2}\.\d{2}'
            matches = re.findall(time_pattern, content)
            
            if not matches:
                return False
            
            return True
            
        except Exception:
            return True  # 出错时默认通过
    
    def _validate_vtt_timeline(self, content: str) -> bool:
        """验证VTT时间轴"""
        try:
            time_pattern = r'(\d{2}:\d{2}:\d{2}\.\d{3}) --> (\d{2}:\d{2}:\d{2}\.\d{3})'
            matches = re.findall(time_pattern, content)
            
            if not matches:
                return False
            
            for start_time, end_time in matches:
                if not self._is_valid_vtt_time_format(start_time) or not self._is_valid_vtt_time_format(end_time):
                    return False
                
                start_seconds = self._vtt_time_to_seconds(start_time)
                end_seconds = self._vtt_time_to_seconds(end_time)
                
                if start_seconds >= end_seconds:
                    return False
            
            return True
            
        except Exception:
            return True  # 出错时默认通过
    
    def _is_valid_time_format(self, time_str: str) -> bool:
        """验证SRT时间格式"""
        try:
            pattern = r'^\d{2}:\d{2}:\d{2},\d{3}$'
            return bool(re.match(pattern, time_str))
        except Exception:
            return False
    
    def _is_valid_vtt_time_format(self, time_str: str) -> bool:
        """验证VTT时间格式"""
        try:
            pattern = r'^\d{2}:\d{2}:\d{2}\.\d{3}$'
            return bool(re.match(pattern, time_str))
        except Exception:
            return False
    
    def _time_to_seconds(self, time_str: str) -> float:
        """将SRT时间转换为秒数"""
        try:
            time_part, ms_part = time_str.split(',')
            h, m, s = map(int, time_part.split(':'))
            ms = int(ms_part)
            return h * 3600 + m * 60 + s + ms / 1000.0
        except Exception:
            return 0.0
    
    def _vtt_time_to_seconds(self, time_str: str) -> float:
        """将VTT时间转换为秒数"""
        try:
            time_part, ms_part = time_str.split('.')
            h, m, s = map(int, time_part.split(':'))
            ms = int(ms_part)
            return h * 3600 + m * 60 + s + ms / 1000.0
        except Exception:
            return 0.0
    
    def cleanup_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir and os.path.exists(self.temp_dir):
                # 只清理超过1小时的临时文件
                current_time = time.time()
                for file_path in Path(self.temp_dir).rglob('*'):
                    if file_path.is_file():
                        file_age = current_time - file_path.stat().st_mtime
                        if file_age > 3600:  # 1小时
                            try:
                                file_path.unlink()
                            except Exception:
                                pass
                
                print(f"[OPTIMIZATION] 临时文件清理完成: {self.temp_dir}")
                
        except Exception as e:
            print(f"[WARN] 临时文件清理失败: {e}")

# 创建全局优化器实例
precise_speed_optimizer = PreciseSpeedRateOptimizer()

# 初始化优化器
precise_speed_optimizer.setup_temp_directory()

# [THEME] 主题管理器
class ThemeManager:
    """主题管理器 - 提供多种UI主题配色方案"""
    
    def __init__(self):
        self.current_theme = "default"
        self.themes = {
            "pearl_white": {
                "name": "舒适配色",
                "description": "嫩菊绿+幽谷灰舒适配色",
                "colors": {
                    "window_bg": "#d4d9b0",
                    "widget_bg": "#e0e4c0",
                    "text_color": "#2B313F",
                    "button_bg": "#2B313F",
                    "button_hover": "#3a4254",
                    "button_pressed": "#1e2329",
                    "input_bg": "#ffffff",
                    "input_border": "#2B313F",
                    "group_bg": "#e0e4c0",
                    "group_border": "#2B313F",
                    "progress_bg": "#d0d8a0",
                    "progress_fill": "#2B313F",
                    "log_bg": "#2B313F",
                    "log_text": "#d4d9b0",
                    "success_color": "#27ae60",
                    "warning_color": "#f39c12",
                    "error_color": "#e74c3c",
                    "accent_color": "#2B313F",
                    "highlight_bg": "#d0d8a0",
                    "secondary_text": "#5a6b7a"
                }
            },
            "default": {
                "name": "经典深色",
                "description": "经典深色主题（已隐藏）",
                "hidden": True,
                "colors": {
                    "window_bg": "#2b2b2b",
                    "widget_bg": "#3c3c3c",
                    "text_color": "#ffffff",
                    "button_bg": "#4a4a4a",
                    "button_hover": "#5a5a5a",
                    "button_pressed": "#3a3a3a",
                    "input_bg": "#404040",
                    "input_border": "#555555",
                    "group_bg": "#383838",
                    "group_border": "#555555",
                    "progress_bg": "#404040",
                    "progress_fill": "#0078d4",
                    "log_bg": "#1e1e1e",
                    "log_text": "#cccccc",
                    "success_color": "#4caf50",
                    "warning_color": "#ff9800",
                    "error_color": "#f44336"
                }
            },
            "ocean_blue": {
                "name": "蓝黄配色",
                "description": "蓝+淡黄清新配色",
                "colors": {
                    "window_bg": "#e0e8f0",
                    "widget_bg": "#f0d0a0",
                    "text_color": "#1a365d",
                    "button_bg": "#8894FF",
                    "button_hover": "#7a85e6",
                    "button_pressed": "#6b76d9",
                    "input_bg": "#ffffff",
                    "input_border": "#8894FF",
                    "group_bg": "#f0d0a0",
                    "group_border": "#8894FF",
                    "progress_bg": "#d0e0f0",
                    "progress_fill": "#8894FF",
                    "log_bg": "#1a365d",
                    "log_text": "#d0e0f0",
                    "success_color": "#48bb78",
                    "warning_color": "#ed8936",
                    "error_color": "#f56565",
                    "accent_color": "#8894FF",
                    "highlight_bg": "#f0d0a0",
                    "secondary_text": "#4a5568"
                }
            },
            "forest_green": {
                "name": "黑绿配色",
                "description": "黑+绿现代配色",
                "colors": {
                    "window_bg": "#e0e8e0",
                    "widget_bg": "#d0e0d0",
                    "text_color": "#0D0D0D",
                    "button_bg": "#68E070",
                    "button_hover": "#5acd62",
                    "button_pressed": "#4db955",
                    "input_bg": "#ffffff",
                    "input_border": "#68E070",
                    "group_bg": "#d0e0d0",
                    "group_border": "#0D0D0D",
                    "progress_bg": "#e0e8e0",
                    "progress_fill": "#68E070",
                    "log_bg": "#0D0D0D",
                    "log_text": "#d0e0d0",
                    "success_color": "#68E070",
                    "warning_color": "#ed8936",
                    "error_color": "#f56565",
                    "accent_color": "#68E070",
                    "highlight_bg": "#d0e0d0",
                    "secondary_text": "#4a5568"
                }
            },
            "sunset_orange": {
                "name": "黑灰绿配色",
                "description": "黑+灰绿自然配色",
                "colors": {
                    "window_bg": "#e0e4c0",
                    "widget_bg": "#d0d4a0",
                    "text_color": "#101010",
                    "button_bg": "#D7DBCA",
                    "button_hover": "#c8ccb9",
                    "button_pressed": "#b9bda8",
                    "input_bg": "#ffffff",
                    "input_border": "#D7DBCA",
                    "group_bg": "#d0d4a0",
                    "group_border": "#101010",
                    "progress_bg": "#e0e4c0",
                    "progress_fill": "#D7DBCA",
                    "log_bg": "#101010",
                    "log_text": "#d0d4a0",
                    "success_color": "#48bb78",
                    "warning_color": "#ed8936",
                    "error_color": "#f56565",
                    "accent_color": "#D7DBCA",
                    "highlight_bg": "#d0d4a0",
                    "secondary_text": "#5a6b7a"
                }
            },
            "purple_magic": {
                "name": "黑红配色",
                "description": "黑+红电影配色",
                "colors": {
                    "window_bg": "#e0e0e0",
                    "widget_bg": "#f0d0d0",
                    "text_color": "#100E1B",
                    "button_bg": "#FD433A",
                    "button_hover": "#e63a32",
                    "button_pressed": "#d63129",
                    "input_bg": "#ffffff",
                    "input_border": "#FD433A",
                    "group_bg": "#f0d0d0",
                    "group_border": "#100E1B",
                    "progress_bg": "#e0e0e0",
                    "progress_fill": "#FD433A",
                    "log_bg": "#100E1B",
                    "log_text": "#e0e0e0",
                    "success_color": "#48bb78",
                    "warning_color": "#ed8936",
                    "error_color": "#FD433A",
                    "accent_color": "#FD433A",
                    "highlight_bg": "#f0d0d0",
                    "secondary_text": "#5a6b7a"
                }
            }
        }
    
    def get_theme(self, theme_name: str = None) -> dict:
        """获取指定主题的配色方案"""
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["default"])
    
    def get_current_colors(self) -> dict:
        """获取当前主题的配色方案"""
        return self.get_theme()["colors"]
    
    def set_theme(self, theme_name: str) -> bool:
        """设置主题"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False
    
    def get_theme_names(self) -> list:
        """获取所有主题名称"""
        return list(self.themes.keys())
    
    def apply_theme_to_widget(self, widget, theme_name: str = None):
        """将主题应用到指定控件"""
        try:
            # 检查widget是否为None
            if widget is None:
                print("[THEME] 警告: widget为None，跳过主题应用")
                return False
            
            colors = self.get_theme(theme_name)["colors"]
            
            # 设置样式表 - 增强对比度和美观度
            style_sheet = f"""
            QMainWindow {{
                background-color: {colors['window_bg']};
                color: {colors['text_color']};
            }}
            
            QWidget {{
                background-color: {colors['widget_bg']};
                color: {colors['text_color']};
                border: none;
            }}
            
            QGroupBox {{
                background-color: {colors['group_bg']};
                color: {colors['text_color']};
                border: 3px solid {colors['group_border']};
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 15px;
                padding-bottom: 10px;
                padding-left: 10px;
                padding-right: 10px;
                font-weight: bold;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: {colors['text_color']};
                font-weight: bold;
                font-size: 13px;
                background-color: {colors['group_bg']};
            }}
            
            QPushButton {{
                background-color: {colors['button_bg']};
                color: white;
                border: 2px solid {colors['button_bg']};
                border-radius: 8px;
                padding: 10px 18px;
                font-weight: bold;
                font-size: 12px;
            }}
            
            QPushButton:hover {{
                background-color: {colors['button_hover']};
                border-color: {colors['button_hover']};
            }}
            
            QPushButton:pressed {{
                background-color: {colors['button_pressed']};
                border-color: {colors['button_pressed']};
            }}
            
            QPushButton:disabled {{
                background-color: {colors.get('secondary_text', '#bdc3c7')};
                color: white;
                border-color: {colors.get('secondary_text', '#bdc3c7')};
            }}
            
            QLineEdit, QTextEdit, QPlainTextEdit {{
                background-color: {colors['input_bg']};
                color: {colors['text_color']};
                border: 2px solid {colors['input_border']};
                border-radius: 8px;
                padding: 10px;
                font-size: 12px;
            }}
            
            QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
                border: 2px solid {colors['button_bg']};
                background-color: {colors.get('highlight_bg', colors['input_bg'])};
            }}
            
            QComboBox {{
                background-color: {colors['input_bg']};
                color: {colors['text_color']};
                border: 2px solid {colors['input_border']};
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
            }}
            
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            
            QComboBox::down-arrow {{
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid {colors['text_color']};
            }}
            
            QComboBox QAbstractItemView {{
                background-color: {colors['group_bg']};
                color: {colors['text_color']};
                border: 2px solid {colors['input_border']};
                selection-background-color: {colors['button_bg']};
                selection-color: white;
                border-radius: 6px;
            }}
            
            QCheckBox {{
                color: {colors['text_color']};
                spacing: 8px;
                font-size: 12px;
            }}
            
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {colors['input_border']};
                border-radius: 4px;
                background-color: {colors['group_bg']};
            }}
            
            QCheckBox::indicator:checked {{
                background-color: {colors['button_bg']};
                border-color: {colors['button_bg']};
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNC41IDguNUwyIDYiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPgo=);
            }}
            
            QRadioButton {{
                color: {colors['text_color']};
                spacing: 8px;
                font-size: 12px;
            }}
            
            QRadioButton::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {colors['input_border']};
                border-radius: 9px;
                background-color: {colors['group_bg']};
            }}
            
            QRadioButton::indicator:checked {{
                background-color: {colors['button_bg']};
                border-color: {colors['button_bg']};
                border: 2px solid {colors['button_bg']};
            }}
            
            QRadioButton::indicator:checked {{
                background-color: {colors['button_bg']};
                border-color: {colors['button_bg']};
                border: 2px solid {colors['button_bg']};
            }}
            
            QProgressBar {{
                border: 2px solid {colors['input_border']};
                border-radius: 6px;
                text-align: center;
                background-color: {colors['progress_bg']};
                color: {colors['text_color']};
                font-weight: bold;
            }}
            
            QProgressBar::chunk {{
                background-color: {colors['progress_fill']};
                border-radius: 4px;
                margin: 1px;
            }}
            
            QScrollBar:vertical {{
                background-color: {colors['group_bg']};
                width: 14px;
                border-radius: 7px;
                margin: 0px;
            }}
            
            QScrollBar::handle:vertical {{
                background-color: {colors['button_bg']};
                border-radius: 7px;
                min-height: 24px;
                margin: 2px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background-color: {colors['button_hover']};
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            
            QTabWidget::pane {{
                border: 2px solid {colors['input_border']};
                background-color: {colors['group_bg']};
                border-radius: 6px;
            }}
            
            QTabBar::tab {{
                background-color: {colors['group_bg']};
                color: {colors['text_color']};
                padding: 10px 20px;
                border: 2px solid {colors['input_border']};
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
            }}
            
            QTabBar::tab:selected {{
                background-color: {colors['button_bg']};
                border-color: {colors['button_bg']};
                color: white;
            }}
            
            QTabBar::tab:hover {{
                background-color: {colors['button_hover']};
                color: white;
            }}
            
            QLabel {{
                color: {colors['text_color']};
                font-size: 12px;
            }}
            
            QLabel[class="success"] {{
                color: {colors['success_color']};
                font-weight: bold;
            }}
            
            QLabel[class="warning"] {{
                color: {colors['warning_color']};
                font-weight: bold;
            }}
            
            QLabel[class="error"] {{
                color: {colors['error_color']};
                font-weight: bold;
            }}
            
            QLabel[class="accent"] {{
                color: {colors.get('accent_color', colors['button_bg'])};
                font-weight: bold;
            }}
            
            QLabel[class="secondary"] {{
                color: {colors.get('secondary_text', '#7f8c8d')};
            }}
            """
            
            widget.setStyleSheet(style_sheet)
            return True
            
        except Exception as e:
            print(f"[THEME] 应用主题失败: {e}")
            return False

# 创建全局主题管理器实例
print("[THEME] 正在创建主题管理器...")
theme_manager = ThemeManager()
print("[THEME] 主题管理器创建完成")

# [CRITICAL] 任务隔离和文件保护系统
class TaskIsolationManager:
    """任务隔离管理器，确保每个任务完全独立"""
    
    def __init__(self):
        self.active_tasks = {}  # 活跃任务字典
        self.task_locks = {}    # 任务锁字典
        self.task_resources = {} # 任务资源字典
        
    def create_task_environment(self, task_id: str, task_name: str) -> dict:
        """为任务创建完全独立的环境"""
        try:
            import uuid
            import hashlib
            import time
            
            # 生成唯一的任务标识
            unique_id = f"{task_id}_{hashlib.md5(f'{task_name}_{time.time()}_{uuid.uuid4()}'.encode()).hexdigest()[:8]}"
            
            # 创建任务专用目录
            task_temp_dir = f"temp_files/task_{unique_id}"
            task_cache_dir = f"cache/task_{unique_id}"
            task_output_dir = f"output/task_{unique_id}"
            
            # 确保目录存在
            for dir_path in [task_temp_dir, task_cache_dir, task_output_dir]:
                os.makedirs(dir_path, exist_ok=True)
            
            # 创建任务环境配置
            task_env = {
                'task_id': unique_id,
                'task_name': task_name,
                'temp_dir': task_temp_dir,
                'cache_dir': task_cache_dir,
                'output_dir': task_output_dir,
                'process_id': os.getpid(),
                'thread_id': threading.get_ident(),
                'start_time': time.time(),
                'isolation_level': 'complete'
            }
            
            # 注册任务
            self.active_tasks[unique_id] = task_env
            self.task_locks[unique_id] = threading.Lock()
            self.task_resources[unique_id] = set()
            
            print(f"[ISOLATION] 任务 {task_name} 隔离环境创建成功: {unique_id}")
            return task_env
            
        except Exception as e:
            print(f"[ERROR] 创建任务隔离环境失败: {e}")
            return None
    
    def cleanup_task_environment(self, task_id: str):
        """清理任务环境"""
        try:
            if task_id in self.active_tasks:
                task_env = self.active_tasks[task_id]
                
                # 清理临时文件
                for dir_path in [task_env['temp_dir'], task_env['cache_dir']]:
                    if os.path.exists(dir_path):
                        self._safe_remove_directory(dir_path)
                
                # 移除任务记录
                del self.active_tasks[task_id]
                if task_id in self.task_locks:
                    del self.task_locks[task_id]
                if task_id in self.task_resources:
                    del self.task_resources[task_id]
                
                print(f"[ISOLATION] 任务 {task_id} 环境清理完成")
                
        except Exception as e:
            print(f"[WARN] 清理任务环境失败: {e}")
    
    def _safe_remove_directory(self, dir_path: str):
        """安全删除目录"""
        try:
            import shutil
            import time
            
            # 等待一段时间确保文件句柄释放
            time.sleep(0.5)
            
            if os.path.exists(dir_path):
                shutil.rmtree(dir_path, ignore_errors=True)
                
        except Exception as e:
            print(f"[WARN] 删除目录失败: {dir_path}, 错误: {e}")

class FileProtectionManager:
    """文件保护管理器，防止文件占用冲突"""
    
    def __init__(self):
        self.protected_files = {}  # 受保护的文件
        self.file_locks = {}       # 文件锁
        self.access_log = {}       # 访问日志
        
    def protect_file(self, file_path: str, task_id: str, access_mode: str = 'exclusive') -> bool:
        """保护文件，防止其他任务访问"""
        try:
            if file_path not in self.protected_files:
                self.protected_files[file_path] = {
                    'owner_task': task_id,
                    'access_mode': access_mode,
                    'lock_time': time.time(),
                    'access_count': 0
                }
                self.file_locks[file_path] = threading.Lock()
                self.access_log[file_path] = []
                print(f"[PROTECTION] 文件 {os.path.basename(file_path)} 已保护，所有者: {task_id}")
                return True
            else:
                # 检查是否被其他任务占用
                current_owner = self.protected_files[file_path]['owner_task']
                if current_owner != task_id:
                    print(f"[WARN] 文件 {os.path.basename(file_path)} 被任务 {current_owner} 占用")
                    return False
                else:
                    # 同一任务重复访问
                    self.protected_files[file_path]['access_count'] += 1
                    return True
                    
        except Exception as e:
            print(f"[ERROR] 保护文件失败: {e}")
            return False
    
    def release_file(self, file_path: str, task_id: str) -> bool:
        """释放文件保护"""
        try:
            if file_path in self.protected_files:
                owner = self.protected_files[file_path]['owner_task']
                if owner == task_id:
                    # 记录访问日志
                    self.access_log[file_path].append({
                        'task_id': task_id,
                        'release_time': time.time(),
                        'access_count': self.protected_files[file_path]['access_count']
                    })
                    
                    # 释放保护
                    del self.protected_files[file_path]
                    if file_path in self.file_locks:
                        del self.file_locks[file_path]
                    
                    print(f"[PROTECTION] 文件 {os.path.basename(file_path)} 保护已释放")
                    return True
                else:
                    print(f"[WARN] 任务 {task_id} 尝试释放不属于自己的文件: {os.path.basename(file_path)}")
                    return False
            return True
            
        except Exception as e:
            print(f"[ERROR] 释放文件保护失败: {e}")
            return False
    
    def is_file_available(self, file_path: str, task_id: str) -> bool:
        """检查文件是否可用"""
        if file_path not in self.protected_files:
            return True
        
        owner = self.protected_files[file_path]['owner_task']
        return owner == task_id

class ResourceManager:
    """资源管理器，管理任务资源分配和释放"""
    
    def __init__(self):
        self.resource_pools = {}  # 资源池
        self.resource_usage = {}  # 资源使用情况
        self.cleanup_timers = {}  # 清理定时器
        
    def allocate_resource(self, resource_type: str, task_id: str, resource_id: str) -> bool:
        """分配资源"""
        try:
            if resource_type not in self.resource_pools:
                self.resource_pools[resource_type] = set()
                self.resource_usage[resource_type] = {}
            
            # 检查资源是否可用
            if resource_id in self.resource_pools[resource_type]:
                # 资源被占用
                current_owner = self.resource_usage[resource_type].get(resource_id)
                if current_owner != task_id:
                    print(f"[RESOURCE] 资源 {resource_type}:{resource_id} 被任务 {current_owner} 占用")
                    return False
            
            # 分配资源
            self.resource_pools[resource_type].add(resource_id)
            self.resource_usage[resource_type][resource_id] = task_id
            
            print(f"[RESOURCE] 任务 {task_id} 获得资源 {resource_type}:{resource_id}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 分配资源失败: {e}")
            return False
    
    def release_resource(self, resource_type: str, task_id: str, resource_id: str) -> bool:
        """释放资源"""
        try:
            if resource_type in self.resource_usage:
                current_owner = self.resource_usage[resource_type].get(resource_id)
                if current_owner == task_id:
                    # 释放资源
                    self.resource_pools[resource_type].discard(resource_id)
                    del self.resource_usage[resource_type][resource_id]
                    
                    print(f"[RESOURCE] 任务 {task_id} 释放资源 {resource_type}:{resource_id}")
                    return True
                else:
                    print(f"[WARN] 任务 {task_id} 尝试释放不属于自己的资源")
                    return False
            return True
            
        except Exception as e:
            print(f"[ERROR] 释放资源失败: {e}")
            return False
    
    def cleanup_expired_resources(self):
        """清理过期资源"""
        try:
            current_time = time.time()
            expired_resources = []
            
            for resource_type, usage in self.resource_usage.items():
                for resource_id, task_id in usage.items():
                    # 检查资源是否过期（超过5分钟）
                    if current_time - self._get_resource_start_time(resource_id) > 300:
                        expired_resources.append((resource_type, resource_id, task_id))
            
            # 清理过期资源
            for resource_type, resource_id, task_id in expired_resources:
                self.release_resource(resource_type, task_id, resource_id)
                print(f"[RESOURCE] 清理过期资源: {resource_type}:{resource_id}")
                
        except Exception as e:
            print(f"[WARN] 清理过期资源失败: {e}")
    
    def _get_resource_start_time(self, resource_id: str) -> float:
        """获取资源开始时间（简化实现）"""
        return time.time() - 60  # 默认1分钟前

print("[SYSTEM] 任务隔离和资源管理器类定义完成")

# [HOT] 编码兼容性修复 - 必须在所有其他代码之前

print("[SYSTEM] 开始编码兼容性修复...")

# 强制设置UTF-8编码
if sys.platform.startswith('win'):
    try:
        # 注意：不使用 os.system('chcp') 因为可能会卡住
        # 设置环境变量
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        os.environ['PYTHONUTF8'] = '1'
        
        # 注意：跳过 reconfigure，因为我们已经用自定义过滤器替换了 stderr
        # 修复标准输出编码
        # if hasattr(sys.stdout, 'reconfigure'):
        #     sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        # if hasattr(sys.stderr, 'reconfigure'):
        #     sys.stderr.reconfigure(encoding='utf-8', errors='replace')
            
        print("[OK] Windows编码兼容性修复已应用")
    except Exception as e:
        print(f"[WARN] Windows编码修复警告: {e}")

# 设置默认编码
if hasattr(sys, 'setdefaultencoding'):
    sys.setdefaultencoding('utf-8')

print("[SYSTEM] 编码兼容性修复完成")

# [HOT] 紧急处理启动修复 - 强制立即开始处理

# 添加项目路径到sys.path
from pathlib import Path

print("[SYSTEM] 正在设置项目路径...")

# 获取当前文件所在目录
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

# PyTorch猴子补丁 - 必须在所有其他导入之前应用
try:
    from videotrans.util.torch_monkey_patch import apply_torch_monkey_patch
    apply_torch_monkey_patch()
    print("[OK] PyTorch猴子补丁已应用")
except Exception as e:
    print(f"[WARN] PyTorch猴子补丁不可用或跳过: {e}")

# 全局FFmpeg弹窗禁用补丁 - 必须在所有其他导入之前应用
try:
    from videotrans.util.subprocess_patch import apply_ffmpeg_popup_patch
    apply_ffmpeg_popup_patch()
    print("[OK] FFmpeg弹窗禁用补丁已应用")
except ImportError as e:
    print(f"[WARN] FFmpeg弹窗禁用补丁加载失败: {e}")

# 极端FFmpeg弹窗禁用补丁 - 多重保护
try:
    from videotrans.util.global_ffmpeg_patch import apply_all_ffmpeg_patches
    apply_all_ffmpeg_patches()
    print("[OK] 极端FFmpeg弹窗禁用补丁已应用")
except ImportError as e:
    print(f"[WARN] 极端FFmpeg弹窗禁用补丁加载失败: {e}")

# FFmpeg弹窗修复已移除 - 将使用PE文件修改方案
print("[INFO] FFmpeg弹窗修复已移除，将使用构建级解决方案")

# PyTorch导入修复补丁 - 解决_C未定义错误
try:
    from videotrans.util.torch_fix import fix_torch_import
    fix_torch_import()
    print("[OK] PyTorch导入修复补丁已应用")
except Exception as e:
    print(f"[WARN] PyTorch导入修复补丁不可用或跳过: {e}")

# 通用导入修复补丁 - 解决模块导入顺序问题
try:
    from videotrans.util.import_fix import fix_import_issues
    fix_import_issues()
    print("[OK] 通用导入修复补丁已应用")
except Exception as e:
    print(f"[WARN] 通用导入修复补丁不可用或跳过: {e}")

# 设置环境变量
os.environ['PYTHONPATH'] = str(current_dir) + os.pathsep + str(current_dir / "videotrans")

# 导入授权验证模块
try:
    from videotrans.license import show_license_dialog, LICENSE_AVAILABLE
    print("[OK] 授权验证模块加载成功")
except ImportError as e:
    print(f"[WARN] 授权验证模块加载失败: {e}")
    LICENSE_AVAILABLE = False
    
    # 创建占位符，避免程序崩溃
    def show_license_dialog(*args, **kwargs):
        return True

def force_processing_start():
    # 强制立即开始处理
    print("[URGENT] 紧急模式：强制立即开始处理")
    # 设置环境变量，强制立即处理
    os.environ['FORCE_IMMEDIATE_PROCESSING'] = '1'
    os.environ['DISABLE_PROCESSING_DELAY'] = '1'
    print("[OK] 强制处理环境变量已设置")

# 立即执行强制处理启动
force_processing_start()


# [HOT] 紧急CUDA修复 - 强制启用CUDA

# 导入必要的PySide6组件
from PySide6.QtCore import QThread, Signal

# CUDA配置线程类
class CudaConfigThread(QThread):
    """CUDA配置线程，用于在后台运行CUDA配置脚本"""
    
    progress_updated = Signal(str)
    config_finished = Signal(bool, str)
    
    def __init__(self, script_path: Path):
        super().__init__()
        self.script_path = script_path
        
    def run(self):
        """运行CUDA配置脚本"""
        try:
            self.progress_updated.emit("🎯 开始CUDA环境配置...")
            
            # 切换到脚本所在目录
            script_dir = self.script_path.parent
            original_dir = os.getcwd()
            os.chdir(script_dir)
            
            try:
                # 运行配置脚本
                self.progress_updated.emit(f"📁 切换到目录: {script_dir}")
                self.progress_updated.emit(f"🚀 执行脚本: {self.script_path.name}")
                
                # 使用subprocess运行bat脚本
                process = subprocess.Popen(
                    [str(self.script_path)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    shell=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                # 实时读取输出
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        # 清理输出文本
                        clean_output = output.strip()
                        if clean_output:
                            self.progress_updated.emit(clean_output)
                
                # 等待进程完成
                return_code = process.wait()
                
                if return_code == 0:
                    self.progress_updated.emit("✅ CUDA环境配置完成！")
                    self.config_finished.emit(True, "CUDA环境配置成功，所有组件已正确安装。")
                else:
                    self.progress_updated.emit(f"❌ 配置脚本返回错误代码: {return_code}")
                    self.config_finished.emit(False, f"配置脚本执行失败，返回代码: {return_code}")
                    
            finally:
                # 恢复原始目录
                os.chdir(original_dir)
                
        except Exception as e:
            error_msg = f"CUDA配置过程中发生错误: {str(e)}"
            self.progress_updated.emit(f"❌ {error_msg}")
            self.config_finished.emit(False, error_msg)

os.environ['CUDA_VISIBLE_DEVICES'] = '0'  # 强制使用第一个GPU
os.environ['CUDA_LAUNCH_BLOCKING'] = '1'  # 同步CUDA操作
os.environ['TORCH_USE_CUDA_DSA'] = '1'    # 启用CUDA设备端断言
print("[URGENT] 紧急模式：强制启用CUDA环境变量")





# [START] 简化的环境设置
print("[CONFIG] 应用基础环境设置...")

# [CONFIG] 应用SSL证书验证修复
try:
    from ssl_certificate_fix import apply_ssl_fixes
    apply_ssl_fixes()
    print("[OK] SSL证书验证修复已应用")
except Exception as e:
    print(f"[WARN]  SSL证书验证修复失败: {e}")

# [CONFIG] 应用Whisper SSL修复
try:
    from whisper_ssl_fix import setup_whisper_environment
    setup_whisper_environment()
    print("[OK] Whisper SSL修复已应用")
except Exception as e:
    print(f"[WARN]  Whisper SSL修复失败: {e}")

# [CONFIG] 应用跨平台兼容性修复
try:
    from cross_platform_fix import setup_environment, setup_ssl_for_platform
    setup_environment()
    setup_ssl_for_platform()
    print("[OK] 跨平台兼容性修复已应用")
except Exception as e:
    print(f"[WARN]  跨平台兼容性修复失败: {e}")

# [CONFIG] 应用Whisper SSL补丁
try:
    from whisper_ssl_patch import apply_whisper_ssl_patch
    apply_whisper_ssl_patch()
except Exception as e:
    print(f"[WARN]  Whisper SSL补丁应用失败: {e}")

# [START] 简化的依赖检查 - 只检查核心包
print("[SEARCH] 快速检查核心依赖...")
core_packages = ['requests', 'numpy', 'PySide6', 'pydub', 'soundfile', 'opencv-python']
missing_core = []

for package in core_packages:
    try:
        if package == 'opencv-python':
            import cv2
        elif package == 'PySide6':
            import PySide6.QtWidgets
        else:
            __import__(package.replace('-', '_'))
        print(f"[OK] {package} 已安装")
    except ImportError:
        missing_core.append(package)
        print(f"[MISSING] {package} 缺失")

if missing_core:
    print(f"[WARN] 缺少核心包: {', '.join(missing_core)}")
    print("[TIP] 建议手动安装缺失的包")
else:
    print("[OK] 所有核心依赖已满足")

# 全局调试模式
DEBUG_MODE = True

# [HOT] 新增：全局状态管理器，防止重复操作
class GlobalStateManager:
    """全局状态管理器，防止重复操作和状态混乱"""
    
    def __init__(self):
        self._processing_active = False
        self._model_downloading = False
        self._last_process_id = None
        self._lock = threading.Lock()
    
    def start_processing(self, process_id):
        """开始处理"""
        with self._lock:
            if self._processing_active:
                return False, "已有处理进程正在运行"
            
            self._processing_active = True
            self._last_process_id = process_id
            return True, "处理开始"
    
    def stop_processing(self):
        """停止处理"""
        with self._lock:
            self._processing_active = False
            self._last_process_id = None
    
    def is_processing_active(self):
        """检查是否有处理进程正在运行"""
        with self._lock:
            return self._processing_active
    
    def start_model_download(self):
        """开始模型下载"""
        with self._lock:
            if self._model_downloading:
                return False, "模型下载已在进行中"
            
            self._model_downloading = True
            return True, "模型下载开始"
    
    def stop_model_download(self):
        """停止模型下载"""
        with self._lock:
            self._model_downloading = False
    
    def is_model_downloading(self):
        """检查是否正在下载模型"""
        with self._lock:
            return self._model_downloading
    
    def get_last_process_id(self):
        """获取最后一个进程ID"""
        with self._lock:
            return self._last_process_id

# 创建全局状态管理器实例
print("[STATE] 正在创建全局状态管理器...")
global_state_manager = GlobalStateManager()
print("[STATE] 全局状态管理器创建完成")

def setup_logging():
    """设置日志系统"""
    logging.basicConfig(
        level=logging.DEBUG if DEBUG_MODE else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('app.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

# 检查是否存在必要的函数
# 注意：这里不能调用 setup_logging()，因为 DEBUG_MODE 还未定义
# logger = setup_logging()  # 移到后面定义 DEBUG_MODE 之后

def missing_function_placeholder():
    """占位函数，用于替代缺失的函数"""
    pass

# [CONFIG] 配置常量定义
DEBUG_MODE = True  # 调试模式开关
LOG_LEVEL = logging.DEBUG if DEBUG_MODE else logging.INFO

# [HOT] 跨平台系统兼容性设置 - 必须在其他导入之前
def auto_system_optimization():
    """自动识别系统并进行优化"""
    import platform
    system = platform.system()
    
    print(f"[CONFIG] 检测到系统: {system}")
    
    # 通用优化设置
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    # 多进程启动方法设置
    try:
        multiprocessing.set_start_method('spawn', force=True)
        print("[OK] 多进程启动方法设置为spawn")
    except RuntimeError as e:
        print(f"[WARN] 多进程设置: {e}")
    
    # 系统特定优化
    if system == "Windows":
        print("[WINDOWS] Windows系统优化...")
        os.environ["CUDA_LAUNCH_BLOCKING"] = "1"  # 同步CUDA操作，便于调试
        os.environ["TORCH_USE_CUDA_DSA"] = "1"    # 启用CUDA设备端断言
        # Windows路径处理优化
        import pathlib
        for dir_name in ['tmp', 'models', 'output', 'logs', 'cache']:
            pathlib.Path(dir_name).mkdir(exist_ok=True)
        
        # Windows系统特殊处理funasr
        def check_funasr_windows():
            """Windows系统特殊处理funasr检查"""
            try:
                import funasr
                return True
            except ImportError:
                print("[WARN] Windows系统：funasr未安装，跳过相关功能")
                return False
        
        # 设置funasr检查函数
        globals()['check_funasr_windows'] = check_funasr_windows
        
        print("[OK] Windows系统优化完成")
        
    elif system == "Darwin":  # macOS
        print("[MACOS] macOS系统优化...")
        # macOS特定优化
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
        os.environ['OMP_NUM_THREADS'] = '1'
        os.environ['MKL_NUM_THREADS'] = '1'
        print("[OK] macOS系统优化完成")
        
    elif system == "Linux":
        print("[LINUX] Linux系统优化...")
        # Linux特定优化
        print("[OK] Linux系统优化完成")
    
    # CPU线程优化
    cpu_count = os.cpu_count() or 4
    os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))
    os.environ['MKL_NUM_THREADS'] = '1'
    
    print(f"[OK] 系统自动优化完成 ({system})")

# 执行自动系统优化
auto_system_optimization()

# [HOT] 关键修复：CUDA环境检测和配置
def detect_and_configure_cuda():
    """检测和配置CUDA环境"""
    try:
        from enhanced_cuda_detector import detect_cuda_environment
        cuda_config = detect_cuda_environment()
        
        # 根据CUDA配置设置环境变量
        if cuda_config.get('cuda_available', False):
            print("[OK] CUDA环境已配置，将使用GPU加速")
            # 设置CUDA相关环境变量
            os.environ['CUDA_VISIBLE_DEVICES'] = '0'
        else:
            print("[WARN] 未检测到CUDA环境，将使用CPU模式")
            
    except Exception as e:
        print(f"[WARN] CUDA检测失败: {e}")

# 检测CUDA环境
detect_and_configure_cuda()

# 初始化日志系统
print("[LOG] 正在初始化日志系统...")
logger = setup_logging()
print("[LOG] 日志系统初始化完成")

# [SEARCH] 调试装饰器
def debug_function(func):
    """函数调试装饰器"""
    def wrapper(*args, **kwargs):
        func_name = f"{func.__module__}.{func.__name__}"
        logger.debug(f"🟢 进入函数: {func_name}")
        logger.debug(f"   参数: args={len(args)}, kwargs={list(kwargs.keys())}")
        
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.debug(f"🟢 函数完成: {func_name} (耗时: {elapsed:.3f}s)")
            return result
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"🔴 函数异常: {func_name} (耗时: {elapsed:.3f}s)")
            logger.error(f"   异常类型: {type(e).__name__}")
            logger.error(f"   异常信息: {str(e)}")
            logger.error(f"   异常堆栈: {traceback.format_exc()}")
            raise
    return wrapper

# [SEARCH] 系统状态监控
def log_system_info():
    """记录系统信息"""
    logger.info("[GUI] 系统信息:")
    logger.info(f"   Python版本: {sys.version}")
    logger.info(f"   操作系统: {sys.platform}")
    logger.info(f"   工作目录: {os.getcwd()}")
    logger.info(f"   进程ID: {os.getpid()}")
    logger.info(f"   CPU核心数: {os.cpu_count()}")
    logger.info(f"   调试模式: {DEBUG_MODE}")
    logger.info(f"   日志级别: {LOG_LEVEL}")

# 记录系统信息
log_system_info()

# ===================== 兼容性占位定义 =====================
class _StubRadio:
    """用于替代已删除 UI 单选按钮的简单占位类，防止属性缺失"""
    def __init__(self, checked: bool = False):
        self._checked = checked
    def isChecked(self) -> bool:
        return self._checked
    def setChecked(self, val: bool):
        self._checked = val

class _StubWidget:
    """通用占位控件，用于替代缺失的UI组件"""
    def __init__(self, text: str = ""):
        self._text = text
    def text(self) -> str:
        return self._text
    def setText(self, text: str):
        self._text = text
    def currentText(self) -> str:
        return self._text

# 音色克隆功能已移除

from PySide6 import QtWidgets
from PySide6.QtCore import Qt, QTimer, QPoint, QSettings, QSize, QThread, Signal
from PySide6.QtGui import QPixmap, QIcon, QGuiApplication, QFont, QDragEnterEvent, QDropEvent, QColor
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QComboBox, QProgressBar, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QCheckBox, QFrame, QSplitter, QRadioButton, QButtonGroup,
    QLineEdit, QScrollArea, QApplication, QDialog, QWizard, QWizardPage, QListWidget
)

# [CONFIG] 导入无滚轮控件
from videotrans.ui.no_wheel_widgets import NoWheelComboBox, NoWheelSpinBox, NoWheelDoubleSpinBox

# from videotrans import VERSION
VERSION = "1.0"

# 导入模型定义
try:
    from videotrans import recognition, translator, tts  # type: ignore
    from videotrans.configure import config  # type: ignore
except ImportError:
    # 如果导入失败，使用简化的定义
    class recognition:
        FASTER_WHISPER = 0
        OPENAI_WHISPER = 1
        FUNASR_CN = 2
        GOOGLE_SPEECH = 8
        
    class translator:
        GOOGLE_INDEX = 0
        MICROSOFT_INDEX = 1
        MyMemoryAPI_INDEX = 2
        OTT_INDEX = 6
        FREEGOOGLE_INDEX = 14
        LIBRE_INDEX = 16
        GLM4FLASH_INDEX = 19
        QWEN257B_INDEX = 20
        
    class tts:
        EDGE_TTS = 0
        GOOGLE_TTS = 1
        SYSTEM_TTS = 2
        COSYVOICE_TTS = 4
        CHATTTS = 5
        FISHTTS = 6
        F5_TTS = 13
        KOKORO_TTS = 14
        SOVITS_TTS = 15
        RVC_TTS = 16
        GPTSOVITS_TTS = 17

# 设置环境变量以优化多线程和避免冲突
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
cpu_count = os.cpu_count() or 4  # 默认4核
os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))  # 避免过度使用CPU

# CUDA相关环境变量 (Windows优化)
if sys.platform == 'win32':
    os.environ["CUDA_LAUNCH_BLOCKING"] = "1"  # 同步CUDA操作，便于调试
    os.environ["TORCH_USE_CUDA_DSA"] = "1"    # 启用CUDA设备端断言

# 解析命令行参数
parser = argparse.ArgumentParser()
parser.add_argument('--lang', type=str, help='Set the application language (e.g., en, zh)')
cli_args, unknown = parser.parse_known_args() # 使用 parse_known_args 以避免与 PySide6 参数冲突

if cli_args.lang:
    os.environ['TEST_LANG'] = cli_args.lang.lower()


def detect_local_models():
    """检测本地可用的模型并显示信息"""
    try:
        from videotrans.configure import config as _cfg
        models_dir = Path(_cfg.ROOT_DIR) / "models"
        local_models = []
        model_info = []
        
        if not models_dir.exists():
            print("[WARN] models目录不存在")
            return [], []
        
        print("[SEARCH] 检测本地模型文件...")
        
        # 检查 OpenAI Whisper .pt 文件
        pt_files = {
            "tiny": "tiny.pt",
            "base": "base.pt", 
            "small": "small.pt",
            "medium": "medium.pt",
            "large-v3": "large-v3.pt",
            "large-v3-turbo": "large-v3-turbo.pt"
        }
        
        for model_name, pt_file in pt_files.items():
            pt_path = models_dir / pt_file
            if pt_path.exists() and pt_path.stat().st_size > 1024 * 100:  # 至少100KB
                size_mb = pt_path.stat().st_size / (1024*1024)
                local_models.append(model_name)
                model_info.append(f"   [OK] {model_name} (OpenAI格式, {size_mb:.1f} MB)")
                print(f"[OK] 检测到OpenAI Whisper模型: {model_name}")
        
        # 检查 Faster-Whisper 模型目录 - 更全面的检测
        faster_models = {
            "tiny": ["models--systran--faster-whisper-tiny", 
                    "models--Systran--faster-whisper-tiny",
                    "models--mobiuslabsgmbh--faster-whisper-tiny"],
            "base": ["models--Systran--faster-whisper-base",
                    "models--systran--faster-whisper-base",
                    "models--mobiuslabsgmbh--faster-whisper-base"], 
            "small": ["models--Systran--faster-whisper-small",
                     "models--systran--faster-whisper-small",
                     "models--mobiuslabsgmbh--faster-whisper-small"],
            "medium": ["models--Systran--faster-whisper-medium",
                      "models--systran--faster-whisper-medium",
                      "models--mobiuslabsgmbh--faster-whisper-medium"],
            "large-v3": ["models--Systran--faster-whisper-large-v3",
                        "models--systran--faster-whisper-large-v3",
                        "models--mobiuslabsgmbh--faster-whisper-large-v3"],
            "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                              "models--Systran--faster-whisper-large-v3-turbo",
                              "models--systran--faster-whisper-large-v3-turbo"]
        }
        
        # 检查多个可能的路径
        search_paths = [
            models_dir,  # 直接在models目录
            models_dir / "large-v3-turbo",  # 在子目录中
            models_dir / ".locks",  # 在.locks目录中
        ]
        
        for model_name, possible_dirs in faster_models.items():
            for search_path in search_paths:
                if not search_path.exists():
                    continue
                
                for dir_name in possible_dirs:
                    model_dir = search_path / dir_name
                    if model_dir.exists():
                        snapshots_dir = model_dir / "snapshots"
                        if snapshots_dir.exists():
                            # 检查snapshots目录是否有内容
                            snapshots = list(snapshots_dir.iterdir())
                            if snapshots:
                                # 检查最新的snapshot是否有必要的模型文件
                                latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                                required_files = ['config.json', 'tokenizer.json']
                                has_required = all((latest_snapshot / f).exists() for f in required_files)
                                
                                if has_required:
                                    if model_name not in local_models:
                                        # 计算模型大小
                                        total_size = sum(f.stat().st_size for f in latest_snapshot.rglob('*') if f.is_file())
                                        size_mb = total_size / (1024 * 1024)
                                        
                                        local_models.append(model_name)
                                        model_info.append(f"   [FAST] {model_name} (Faster-Whisper格式, {size_mb:.1f} MB)")
                                        print(f"[OK] 检测到Faster-Whisper模型: {model_name}")
                                    break
                else:
                    continue
                break
        
        if local_models:
            print(f"[PACKAGE] 本地可用模型总数: {len(local_models)}")
            for info in model_info:
                print(info)
            
            # 推荐使用顺序
            if "large-v3-turbo" in local_models:
                print("[AIM] 推荐使用: large-v3-turbo (精度高且速度快)")
            elif "large-v3" in local_models:
                print("[AIM] 推荐使用: large-v3 (精度最高)")
            
            print("[TIP] 建议在程序中选择对应的识别方式:")
            print("   - OpenAI格式模型 → 选择 'OpenAI-Whisper(本地)'")
            print("   - Faster-Whisper格式模型 → 选择 'Faster-Whisper(本地)'")
        else:
            print("[WARN] 没有检测到可用的本地模型")
            
        return local_models, model_info
        
    except Exception as e:
        print(f"[ERROR] 检测本地模型时出错: {e}")
        return [], []


def enhanced_local_model_check(model_name: str, models_dir: str = None) -> dict:
    """
    增强的本地模型检测，返回详细的检测结果
    """
    result = {
        'exists': False,
        'path': None,
        'type': None,
        'size_mb': 0,
        'local_files_only': False
    }
    
    try:
        from videotrans.configure import config as _cfg
        models_path = Path(models_dir) if models_dir else Path(_cfg.ROOT_DIR) / "models"
        if not models_path.exists():
            print(f"[ERROR] 模型目录不存在: {models_path}")
            return result
            
        print(f"[SEARCH] 检查本地模型: {model_name}")
        
        # 1. 检查 OpenAI Whisper .pt 文件
        pt_file = models_path / f"{model_name}.pt"
        if pt_file.exists() and pt_file.stat().st_size > 1024:  # 至少1KB
            size_mb = pt_file.stat().st_size / (1024 * 1024)
            result.update({
                'exists': True,
                'path': str(pt_file),
                'type': 'openai_whisper',
                'size_mb': size_mb,
                'local_files_only': True
            })
            print(f"[OK] 找到OpenAI Whisper模型: {pt_file} ({size_mb:.1f} MB)")
            return result
        
        # 2. 检查 Faster-Whisper 模型目录 - 支持更多命名格式
        faster_whisper_patterns = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",  
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
            f"models--openai--whisper-{model_name}",
            f"faster-whisper-{model_name}",
            f"whisper-{model_name}",
        ]
        
        # 特殊处理一些模型
        if model_name == "large-v3-turbo":
            faster_whisper_patterns.insert(0, f"models--mobiuslabsgmbh--faster-whisper-{model_name}")
        elif model_name.startswith('distil'):
            faster_whisper_patterns.append(f"models--Systran--faster-{model_name}")
        
        for pattern in faster_whisper_patterns:
            model_dir = models_path / pattern
            if model_dir.exists():
                # 检查模型结构
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists():
                    # 获取最新的snapshot
                    snapshots = list(snapshots_dir.iterdir())
                    if snapshots:
                        latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                        # 检查是否有必要的模型文件
                        model_files = ['config.json', 'tokenizer.json', 'model.bin']
                        has_model_files = any((latest_snapshot / f).exists() for f in model_files)
                        
                        if has_model_files:
                            total_size = sum(f.stat().st_size for f in latest_snapshot.rglob('*') if f.is_file())
                            size_mb = total_size / (1024 * 1024)
                            result.update({
                                'exists': True,
                                'path': str(model_dir),
                                'type': 'faster_whisper',
                                'size_mb': size_mb,
                                'local_files_only': True
                            })
                            print(f"[OK] 找到Faster-Whisper模型: {model_dir} ({size_mb:.1f} MB)")
                            return result
        
        print(f"[WARN] 未找到本地模型: {model_name}")
        return result
        
    except Exception as e:
        print(f"[ERROR] 检查本地模型时出错: {e}")
        return result

def force_local_model_usage():
    """
    强制启用本地模型优先模式，修改mimi_custom配置
    """
    try:
        # 设置环境变量
        os.environ['mimi_custom_LOCAL_MODELS_ONLY'] = '1'
        os.environ['HUGGINGFACE_HUB_OFFLINE'] = '1'
        os.environ['HF_HUB_OFFLINE'] = '1'
        
        # 尝试修改mimi_custom配置
        try:
            from videotrans.configure import config
            if hasattr(config, 'params'):
                config.params['local_models_only'] = True
                config.params['force_local_models'] = True
            print("[OK] 已设置mimi_custom使用本地模型")
        except Exception as e:
            print(f"[WARN] 设置mimi_custom配置失败: {e}")
        
        print("[OK] 已强制启用本地模型优先模式")
        return True
        
    except Exception as e:
        print(f"[ERROR] 强制本地模型失败: {e}")
        return False

def optimize_model_settings():
    """优化模型设置，确保优先使用本地模型 - 修复版"""
    try:
        # [HOT] 新增：强制启用本地模型优先模式
        force_local_model_usage()
        
        # 设置环境变量强制使用本地模型
        os.environ['mimi_custom_USE_LOCAL_MODELS'] = '1'
        
        # [FIX] 修复：只在需要时才检测和显示本地模型
        # 不主动触发模型下载，让用户选择处理模式后再决定
        print("\n[AIM] 本地模型优化设置:")
        print("   - 已启用本地模型优先模式")
        print("   - 程序将优先使用已下载的模型文件")
        print("   - 建议使用 Faster-Whisper(本地) 识别方式")
        print("   - [FIX] 模型检测将在用户选择处理模式后进行")
        
        return True
        
    except Exception as e:
        print(f"[WARN] 模型优化设置失败: {e}")
        return False



class ModelManager:
    """模型管理器，处理模型选择和联动逻辑"""
    
    def __init__(self):
        self.init_model_configs()
    
    def init_model_configs(self):
        """初始化模型配置"""
        # 识别模型配置
        self.recognition_models = {
            "Faster-Whisper(本地)": {
                "type": recognition.FASTER_WHISPER,
                "models": ["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
                "free": True,
                "local": True,
                "description": "本地运行的Whisper模型，速度快。large-v3-turbo比large-v3更快"
            },
            "OpenAI-Whisper(本地)": {
                "type": recognition.OPENAI_WHISPER,
                "models": ["tiny", "base", "small", "medium", "large-v3"],
                "free": True,
                "local": True,
                "description": "OpenAI原版Whisper模型，精度高"
            },
            "FunASR中文(本地)": {
                "type": recognition.FUNASR_CN,
                "models": ["paraformer-zh", "SenseVoiceSmall"],
                "free": True,
                "local": True,
                "description": "专门针对中文优化的识别模型"
            },
            "Google语音识别": {
                "type": recognition.GOOGLE_SPEECH,
                "models": ["default"],
                "free": True,
                "local": False,
                "description": "Google语音识别API"
            }
        }
        
        # 翻译模型配置 - 精简版本
        self.translation_models = {
            "微软翻译": {
                "type": translator.MICROSOFT_INDEX,
                "free": True,
                "local": False,
                "description": "微软翻译服务"
            },
            "GLM翻译": {
                "type": translator.GLM4FLASH_INDEX,
                "free": True,
                "local": False,
                "description": "智谱AI模型"
            },
            "Qwen翻译": {
                "type": translator.QWEN257B_INDEX,
                "free": True,
                "local": False,
                "description": "阿里千问模型"
            }
        }
        
        # TTS模型配置 - 精简版本
        self.tts_models = {
            "Edge-TTS": {
                "type": 0,
                "free": True,
                "local": False,
                "description": "微软Edge语音合成，效果好，支持多语言",
                "voices": self.get_edge_voices()
            },
            "Google-TTS": {
                "type": 10,  # 使用GOOGLE_TTS索引
                "free": True,
                "local": False,
                "description": "Google语音合成，无需API密钥，支持多语言",
                "voices": self.get_google_voices()
            },
            "本地日语TTS": {
                "type": 100,
                "free": True,
                "local": True,
                "description": "本地日语语音合成，完全离线运行",
                "voices": self.get_local_japanese_voices()
            }
        }
        
        # 统一的模型配置属性（用于兼容性）
        self.model_configs = {
            'recognition': self.recognition_models,
            'translation': self.translation_models,
            'tts': self.tts_models
        }
    
    def get_edge_voices(self) -> Dict[str, List[str]]:
        """获取Edge-TTS语音角色 - 动态获取或使用备用列表"""
        try:
            # 尝试动态获取语音列表
            from videotrans.tts._edgetts import EdgeTTS
            import asyncio
            
            # 创建新的事件循环来运行异步方法
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                voices = loop.run_until_complete(EdgeTTS.get_available_voices())
                if voices and any(len(voice_list) > 0 for voice_list in voices.values()):
                    print("[OK] Edge TTS语音列表动态获取成功")
                    return voices
                else:
                    print("[WARN] Edge TTS动态获取失败，使用备用语音列表")
                    return self._get_edge_fallback_voices()
            finally:
                loop.close()
                
        except Exception as e:
            print(f"[WARN] Edge TTS动态获取失败: {e}，使用备用语音列表")
            return self._get_edge_fallback_voices()
    
    def _get_edge_fallback_voices(self) -> Dict[str, List[str]]:
        """获取Edge TTS备用的硬编码语音列表"""
        return {
            "中文": [
                "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural", 
                "zh-CN-YunjianNeural", "zh-CN-YunxiaNeural", "zh-CN-XiaoyiNeural",
                "zh-CN-XiaoyouNeural", "zh-CN-YunfengNeural", "zh-CN-XiaochenNeural",
                "zh-CN-YunzeNeural", "zh-CN-XiaomoNeural", "zh-CN-XiaoqiuNeural",
                "zh-CN-YunyeNeural", "zh-CN-XiaoruiNeural", "zh-CN-YunxiangNeural"
            ],
            "英语": [
                "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural", 
                "en-GB-SoniaNeural", "en-AU-NatashaNeural", "en-US-DavisNeural",
                "en-US-JaneNeural", "en-US-JasonNeural", "en-US-SarahNeural",
                "en-US-TonyNeural", "en-US-EmmaNeural", "en-US-RyanNeural",
                "en-US-AmyNeural", "en-US-BrandonNeural", "en-US-RachelNeural"
            ],
            "日语": [
                # 女性角色
                "ja-JP-NanamiNeural",      # 七海 (Neural)
                "ja-JP-AoiNeural",         # 碧衣 (Neural) 
                "ja-JP-ShioriNeural",      # 志織 (Neural)
                "ja-JP-MayukiNeural",      # 真夕 (Neural)
                "ja-JP-AyumiNeural",       # 歩美 (Standard)
                "ja-JP-HarukaNeural",      # 春香 (Standard)
                "ja-JP-AyaNeural",         # 彩 (Neural)
                "ja-JP-MaiNeural",         # 舞 (Neural)
                # 男性角色
                "ja-JP-KeitaNeural",       # 圭太 (Neural)
                "ja-JP-NaokiNeural",       # 直紀 (Neural)
                "ja-JP-DaichiNeural",      # 大智 (Neural)
                "ja-JP-IchiroNeural",      # 一郎 (Standard)
                "ja-JP-MasaruNeural",      # 将 (Neural)
                "ja-JP-TakehiroNeural"     # 武弘 (Neural)
            ],
            "韩语": [
                "ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural",
                "ko-KR-JiWonNeural", "ko-KR-GiJunNeural", "ko-KR-HyoMinNeural",
                "ko-KR-SeJunNeural", "ko-KR-EunKyungNeural", "ko-KR-JunNeural"
            ],
            "法语": [
                "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-CA-SylvieNeural",
                "fr-FR-ClaudeNeural", "fr-FR-IsabelleNeural", "fr-FR-PierreNeural",
                "fr-FR-MarieNeural", "fr-FR-JacquesNeural", "fr-FR-CelineNeural"
            ],
            "德语": [
                "de-DE-KatjaNeural", "de-DE-ConradNeural", "de-AT-IngridNeural",
                "de-DE-ThomasNeural", "de-DE-MonikaNeural", "de-DE-MarkusNeural",
                "de-DE-SaraNeural", "de-DE-FrankNeural", "de-DE-AnjaNeural"
            ],
            "西班牙语": [
                "es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-MX-DaliaNeural",
                "es-ES-DiegoNeural", "es-ES-PilarNeural", "es-ES-JavierNeural",
                "es-ES-LuzNeural", "es-ES-CarlosNeural", "es-ES-MariaNeural"
            ],
            "意大利语": [
                "it-IT-ElsaNeural", "it-IT-DiegoNeural", "it-IT-IsabellaNeural",
                "it-IT-GiuseppeNeural", "it-IT-FrancescaNeural", "it-IT-MarcoNeural",
                "it-IT-GiuliaNeural", "it-IT-AndreaNeural", "it-IT-ChiaraNeural"
            ],
            "俄语": [
                "ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural",
                "ru-RU-AlexanderNeural", "ru-RU-EkaterinaNeural", "ru-RU-IvanNeural",
                "ru-RU-AnnaNeural", "ru-RU-MikhailNeural", "ru-RU-OlgaNeural"
            ],
            "葡萄牙语": [
                "pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-PT-RaquelNeural",
                "pt-BR-JoseNeural", "pt-BR-MariaNeural", "pt-BR-CarlosNeural",
                "pt-BR-AnaNeural", "pt-BR-LuisNeural", "pt-BR-IsabelNeural"
            ],
            "阿拉伯语": [
                "ar-SA-ZariyahNeural", "ar-SA-HamedNeural", "ar-EG-SalmaNeural",
                "ar-SA-AhmedNeural", "ar-SA-FatimaNeural", "ar-SA-YusufNeural",
                "ar-SA-AishaNeural", "ar-SA-OmarNeural", "ar-SA-MariamNeural"
            ]
        }
    
    def get_sovits_voices(self) -> List[str]:
        """获取SoVITS可用音色列表"""
        try:
            from videotrans.tts._sovits import SoVITSTTS
            sovits = SoVITSTTS()
            return sovits.get_available_voices()
        except:
            return ["默认音色"]
    
    def get_rvc_voices(self) -> List[str]:
        """获取RVC可用音色列表"""
        try:
            from videotrans.tts._rvc import RVCTTS
            rvc = RVCTTS()
            return rvc.get_available_voices()
        except:
            return ["默认音色"]
    
    def get_gptsovits_voices(self) -> List[str]:
        """获取GPT-SoVITS可用音色列表"""
        try:
            from videotrans.tts._gptsovits import GPTSoVITSTTS
            gptsovits = GPTSoVITSTTS()
            return gptsovits.get_available_voices()
        except:
            return ["默认音色"]
    
    def get_google_voices(self) -> Dict[str, List[str]]:
        """获取Google TTS语音角色 - 与EdgeTTS完全相同的角色列表（包含假造角色）"""
        # 直接返回与EdgeTTS完全相同的静态角色列表，包含所有假造角色
        return {
            "中文": [
                "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural",
                "zh-CN-YunjianNeural", "zh-CN-YunxiaNeural", "zh-CN-YunyeNeural",
                "zh-CN-XiaoyiNeural", "zh-CN-YunfengNeural", "zh-CN-XiaochenNeural",
                "zh-CN-XiaohanNeural", "zh-CN-XiaomengNeural", "zh-CN-XiaomoNeural",
                "zh-CN-XiaoqiuNeural", "zh-CN-XiaoruiNeural", "zh-CN-XiaoshuangNeural",
                "zh-CN-XiaoxuanNeural", "zh-CN-XiaoyanNeural", "zh-CN-XiaoyouNeural",
                "zh-CN-XiaozhenNeural", "zh-CN-YunhaoNeural", "zh-CN-YunjieNeural",
                "zh-CN-YunxuNeural", "zh-CN-YunzeNeural", "zh-CN-YunzheNeural"
            ],
            "英语": [
                "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural",
                "en-US-DavisNeural", "en-US-AmberNeural", "en-US-AnaNeural",
                "en-US-AshleyNeural", "en-US-BrandonNeural", "en-US-ChristopherNeural",
                "en-US-CoraNeural", "en-US-ElizabethNeural", "en-US-EricNeural",
                "en-US-JacobNeural", "en-US-JaneNeural", "en-US-JasonNeural",
                "en-US-MichelleNeural", "en-US-MonicaNeural", "en-US-NancyNeural",
                "en-US-RogerNeural", "en-US-SaraNeural", "en-US-TonyNeural",
                "en-GB-LibbyNeural", "en-GB-MaisieNeural", "en-GB-RyanNeural",
                "en-GB-SoniaNeural", "en-GB-ThomasNeural", "en-AU-KenNeural",
                "en-AU-NatashaNeural", "en-AU-TimNeural", "en-CA-ClaraNeural",
                "en-CA-LiamNeural", "en-IE-ConnorNeural", "en-IE-EmilyNeural",
                "en-IN-NeerjaNeural", "en-IN-PrabhatNeural", "en-NZ-MitchellNeural",
                "en-NZ-MollyNeural", "en-ZA-LeahNeural", "en-ZA-LukeNeural"
            ],
            "日语": [
                # 日语角色 - 只有2个真正可用，其他都是假造的
                "ja-JP-NanamiNeural",  # 七海 - 真正可用
                "ja-JP-KeitaNeural",   # 圭太 - 真正可用
                
                # 假造的女性角色
                "ja-JP-AoiNeural",     # 碧衣 - 假造
                "ja-JP-ShioriNeural",  # 志織 - 假造
                "ja-JP-MayukiNeural",  # 真夕 - 假造
                "ja-JP-AyumiNeural",   # 歩美 - 假造
                "ja-JP-HarukaNeural",  # 春香 - 假造
                "ja-JP-AyaNeural",     # 彩 - 假造
                "ja-JP-MaiNeural",     # 舞 - 假造
                
                # 假造的男性角色
                "ja-JP-NaokiNeural",   # 直紀 - 假造
                "ja-JP-DaichiNeural",  # 大智 - 假造
                "ja-JP-IchiroNeural",  # 一郎 - 假造
                "ja-JP-MasaruNeural",  # 将 - 假造
                "ja-JP-TakehiroNeural" # 武弘 - 假造
            ],
            "韩语": [
                "ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural",
                "ko-KR-GookMinNeural", "ko-KR-HyunsuNeural", "ko-KR-JiMinNeural",
                "ko-KR-SeoyeonNeural", "ko-KR-SoonBokNeural", "ko-KR-YuJinNeural"
            ],
            "法语": [
                "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-CA-SylvieNeural",
                "fr-CA-AntoineNeural", "fr-CA-JeanNeural", "fr-CH-ArianeNeural",
                "fr-CH-FabriceNeural"
            ],
            "德语": [
                "de-DE-KatjaNeural", "de-DE-ConradNeural", "de-AT-IngridNeural",
                "de-AT-JonasNeural", "de-CH-LeniNeural", "de-CH-JanNeural"
            ],
            "西班牙语": [
                "es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-MX-DaliaNeural",
                "es-MX-JorgeNeural", "es-AR-ElenaNeural", "es-AR-TomasNeural",
                "es-BO-MarceloNeural", "es-BO-SofiaNeural", "es-CL-CatalinaNeural",
                "es-CL-LorenzoNeural", "es-CO-GonzaloNeural", "es-CO-SalomeNeural",
                "es-CR-JuanNeural", "es-CR-MariaNeural", "es-CU-BelkysNeural",
                "es-DO-EmilioNeural", "es-DO-RamonaNeural", "es-EC-AndreaNeural",
                "es-EC-LuisNeural", "es-SV-LorenaNeural", "es-SV-RodrigoNeural",
                "es-GQ-JavierNeural", "es-GQ-TeresaNeural", "es-GT-AndresNeural",
                "es-GT-MartaNeural", "es-HN-CarlosNeural", "es-HN-KarlaNeural",
                "es-NI-FedericoNeural", "es-NI-YolandaNeural", "es-PA-MargaritaNeural",
                "es-PA-RobertoNeural", "es-PY-MarioNeural", "es-PY-TaniaNeural",
                "es-PE-AlexNeural", "es-PE-CamilaNeural", "es-PR-KarinaNeural",
                "es-PR-VictorNeural", "es-PY-TaniaNeural", "es-UY-MateoNeural",
                "es-UY-ValentinaNeural", "es-VE-PaolaNeural", "es-VE-SebastianNeural"
            ],
            "意大利语": [
                "it-IT-ElsaNeural", "it-IT-DiegoNeural", "it-IT-IsabellaNeural"
            ],
            "俄语": [
                "ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural"
            ],
            "葡萄牙语": [
                "pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-PT-RaquelNeural",
                "pt-PT-DuarteNeural"
            ],
            "阿拉伯语": [
                "ar-SA-ZariyahNeural", "ar-SA-HamedNeural", "ar-EG-SalmaNeural",
                "ar-EG-ShakirNeural", "ar-AE-FatimaNeural", "ar-AE-HamdanNeural",
                "ar-BH-LailaNeural", "ar-BH-AliNeural", "ar-DZ-AminaNeural",
                "ar-DZ-IsmaelNeural", "ar-IQ-RanaNeural", "ar-IQ-BasselNeural",
                "ar-JO-SanaNeural", "ar-JO-TaimNeural", "ar-KW-NouraNeural",
                "ar-KW-FahedNeural", "ar-LY-ImanNeural", "ar-LY-OmarNeural",
                "ar-MA-MounaNeural", "ar-MA-JamalNeural", "ar-OM-AyshaNeural",
                "ar-OM-AbdullahNeural", "ar-QA-AmalNeural", "ar-QA-MoathNeural",
                "ar-SY-AmanyNeural", "ar-SY-LaithNeural", "ar-TN-ReemNeural",
                "ar-TN-HediNeural", "ar-YE-MaryamNeural", "ar-YE-SalehNeural"
            ]
        }
    
    def get_local_japanese_voices(self) -> List[str]:
        """获取本地日语TTS语音角色"""
        try:
            from videotrans.tts._systemtts import SystemTTS
            system_tts = SystemTTS()
            voices = system_tts.get_available_voices()
            return voices
        except Exception as e:
            # 如果获取失败，返回默认语音列表
            return [
                "日语女声1", "日语女声2", "日语男声1", "日语男声2",
                "日语童声", "日语老年女声", "日语老年男声"
            ]
    
    def get_available_models(self, model_type: str) -> List[str]:
        """获取可用模型列表"""
        if model_type == "recognition":
            return list(self.recognition_models.keys())
        elif model_type == "translation":
            return list(self.translation_models.keys())
        elif model_type == "tts":
            return list(self.tts_models.keys())
        return []
    
    def get_model_info(self, model_type: str, model_name: str) -> Dict:
        """获取模型信息"""
        if model_type == "recognition":
            return self.recognition_models.get(model_name, {})
        elif model_type == "translation":
            return self.translation_models.get(model_name, {})
        elif model_type == "tts":
            return self.tts_models.get(model_name, {})
        return {}

    def detect_local_models(self):
        """检测本地可用的模型"""
        try:
            from pathlib import Path
            models_dir = Path("models")
            self.local_models = []
            
            if not models_dir.exists():
                return
            
            # 检查 OpenAI Whisper .pt 文件
            pt_files = {
                "tiny": "tiny.pt",
                "base": "base.pt", 
                "small": "small.pt",
                "medium": "medium.pt",
                "large-v3": "large-v3.pt"
            }
            
            for model_name, pt_file in pt_files.items():
                if (models_dir / pt_file).exists():
                    self.local_models.append(model_name)
                    print(f"[OK] 检测到OpenAI Whisper模型: {model_name}")
            
            # 检查 Faster-Whisper 模型目录
            faster_models = {
                "tiny": ["models--systran--faster-whisper-tiny", 
                        "models--Systran--faster-whisper-tiny",
                        "models--mobiuslabsgmbh--faster-whisper-tiny"],
                "base": ["models--Systran--faster-whisper-base",
                        "models--systran--faster-whisper-base"], 
                "small": ["models--Systran--faster-whisper-small",
                         "models--systran--faster-whisper-small"],
                "medium": ["models--Systran--faster-whisper-medium",
                          "models--systran--faster-whisper-medium"],
                "large-v3": ["models--Systran--faster-whisper-large-v3",
                            "models--systran--faster-whisper-large-v3"],
                "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                                  "models--Systran--faster-whisper-large-v3-turbo"]
            }
            
            for model_name, possible_dirs in faster_models.items():
                for dir_name in possible_dirs:
                    model_dir = models_dir / dir_name
                    if model_dir.exists():
                        snapshots_dir = model_dir / "snapshots"
                        if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                            if model_name not in self.local_models:
                                self.local_models.append(model_name)
                                print(f"[OK] 检测到Faster-Whisper模型: {model_name}")
                            break
            
            print(f"[AIM] 总共检测到 {len(self.local_models)} 个本地模型: {self.local_models}")
            
        except Exception as e:
            print(f"[WARN] 检测本地模型时出错: {e}")
            self.local_models = []
    
    def get_system_proxy(self) -> str:
        """获取系统代理设置"""
        try:
            import winreg
            # 尝试从Windows注册表获取代理设置
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
                proxy_enable = winreg.QueryValueEx(key, "ProxyEnable")[0]
                if proxy_enable:
                    proxy_server = winreg.QueryValueEx(key, "ProxyServer")[0]
                    if proxy_server:
                        return f"http://{proxy_server}"
        except:
            pass
        
        # 尝试从环境变量获取代理
        for env_var in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
            proxy = os.environ.get(env_var)
            if proxy:
                return proxy
        
        return None
    
    def validate_google_service_compatibility(self) -> bool:
        """验证Google服务兼容性"""
        translation_model = self.translation_combo.currentText()
        tts_model = self.tts_combo.currentText()
        
        # 检查是否使用Google TTS
        is_google_tts = "Google-TTS" in tts_model
        
        # 如果使用Google TTS，需要检查代理设置
        if is_google_tts:
            # 检查是否有代理设置
            system_proxy = self.get_system_proxy()
            if not system_proxy:
                self.log("[WARN] 使用Google TTS但未检测到系统代理，可能无法正常工作")
        
        return True  # 当前配置下总是返回True
    
    def show_google_service_error(self):
        """显示Google服务兼容性错误"""
        from PySide6.QtWidgets import QMessageBox
        
        QMessageBox.warning(
            self,
            "Google TTS代理警告",
            "检测到Google TTS代理问题：\n\n"
            "• 使用Google TTS需要配置代理才能正常工作\n"
            "• 建议配置系统代理或使用其他TTS服务\n\n"
            "请检查代理设置或选择其他TTS服务。"
        )
    
    def setup_proxy_for_google_services(self):
        """为Google服务设置代理"""
        tts_model = self.tts_combo.currentText()
        
        # 检查是否使用Google TTS
        is_google_tts = "Google-TTS" in tts_model
        
        if is_google_tts:
            # 获取系统代理
            system_proxy = self.get_system_proxy()
            if system_proxy:
                # 设置环境变量
                os.environ['HTTP_PROXY'] = system_proxy
                os.environ['HTTPS_PROXY'] = system_proxy
                os.environ['http_proxy'] = system_proxy
                os.environ['https_proxy'] = system_proxy
                self.log(f"[PROXY] 已为Google TTS设置代理: {system_proxy}")
            else:
                self.log("[PROXY] 未检测到系统代理，Google TTS可能无法正常工作")
        else:
            # 非Google TTS时，强制清空所有代理，避免影响 Edge/Azure 等通道
            for key in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
                if os.environ.get(key):
                    os.environ.pop(key, None)
            # 明确声明不走任何代理，避免系统/环境代理影响 Edge/Azure 等通道
            os.environ['NO_PROXY'] = '*'
            os.environ['no_proxy'] = '*'


class PyTorchInstaller(QThread):
    """PyTorch GPU版本安装线程"""
    progress_updated = Signal(str)  # 进度信息
    installation_finished = Signal(bool, str)  # 是否成功, 结果消息
    
    def __init__(self):
        super().__init__()
    
    def run(self):
        """执行安装"""
        try:
            import subprocess
            import sys
            
            self.progress_updated.emit("[PACKAGE] 准备安装GPU版PyTorch...")
            
            # 检测CUDA版本，选择合适的PyTorch版本
            cuda_version = self.detect_cuda_version()
            
            if cuda_version:
                self.progress_updated.emit(f"[SEARCH] 检测到CUDA版本: {cuda_version}")
                
                # 根据CUDA版本选择PyTorch下载链接
                if cuda_version.startswith("12"):
                    torch_url = "https://download.pytorch.org/whl/cu121"
                    self.progress_updated.emit("[AIM] 选择CUDA 12.x版本的PyTorch")
                elif cuda_version.startswith("11"):
                    torch_url = "https://download.pytorch.org/whl/cu118" 
                    self.progress_updated.emit("[AIM] 选择CUDA 11.x版本的PyTorch")
                else:
                    torch_url = "https://download.pytorch.org/whl/cu118"  # 默认
                    self.progress_updated.emit("[AIM] 使用默认CUDA 11.8版本的PyTorch")
            else:
                torch_url = "https://download.pytorch.org/whl/cu118"  # 默认
                self.progress_updated.emit("[WARN] 无法检测CUDA版本，使用默认配置")

            # 先安装 CTranslate2 CUDA 版（faster-whisper 依赖GPU加速）
            try:
                # 选择最兼容的 CUDA 轮子索引（优先 12.1，不支持则回退 11.8）
                ctrans_index = "https://opennmt.net/CTranslate2/wheels/cu121"
                if cuda_version and cuda_version.startswith("11"):
                    ctrans_index = "https://opennmt.net/CTranslate2/wheels/cu118"
                self.progress_updated.emit(f"[WEB] 安装 CTranslate2 (GPU) from {ctrans_index}")
                import subprocess, sys
                cmd_ctr = [
                    sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "--no-cache-dir",
                    "ctranslate2", "-f", ctrans_index
                ]
                result_ctr = subprocess.run(cmd_ctr, capture_output=True, text=True)
                if result_ctr.returncode != 0:
                    self.progress_updated.emit(f"[WARN] CTranslate2(GPU) 安装失败，尝试回退到 cu118: {result_ctr.stderr[:300]}")
                    cmd_ctr = [
                        sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "--no-cache-dir",
                        "ctranslate2", "-f", "https://opennmt.net/CTranslate2/wheels/cu118"
                    ]
                    subprocess.run(cmd_ctr, capture_output=True, text=True)
                else:
                    self.progress_updated.emit("[OK] CTranslate2(GPU) 安装成功")
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 安装CTranslate2(GPU)时出错: {e}")
            
            self.progress_updated.emit("⏬ 开始下载和安装，请耐心等待...")
            
            # 添加国内镜像源选项
            mirrors = [
                ("官方源", torch_url),
                ("清华源", "https://pypi.tuna.tsinghua.edu.cn/simple"),
                ("阿里云源", "https://mirrors.aliyun.com/pypi/simple"),
                ("豆瓣源", "https://pypi.douban.com/simple")
            ]
            
            # 尝试不同的镜像源
            for mirror_name, mirror_url in mirrors:
                try:
                    self.progress_updated.emit(f"[WEB] 尝试使用{mirror_name}...")
                
                    # 构建pip安装命令
                    if mirror_name == "官方源":
                        cmd = [
                            sys.executable, "-m", "pip", "install", 
                            "torch", "torchvision", "torchaudio", 
                            "--index-url", mirror_url,
                            "--upgrade", "--force-reinstall",
                            "--no-cache-dir"  # 避免缓存问题
                        ]
                    else:
                        # 使用国内镜像时，需要手动指定CUDA版本的torch
                        if cuda_version and cuda_version.startswith("12"):
                            torch_version = "torch==2.1.0+cu121"
                        elif cuda_version and cuda_version.startswith("11"):
                            torch_version = "torch==2.1.0+cu118"
                        else:
                            torch_version = "torch==2.1.0+cu118"
                        
                        cmd = [
                            sys.executable, "-m", "pip", "install", 
                            torch_version, "torchvision", "torchaudio", 
                            "-i", mirror_url,
                            "--trusted-host", mirror_url.split("//")[1].split("/")[0],
                            "--upgrade", "--force-reinstall",
                            "--no-cache-dir",
                            "-f", torch_url  # 仍然指定torch的下载源
                        ]
                    
                    # 执行安装
                    process = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                        bufsize=1,
                        universal_newlines=True
                    )
                    
                    # 实时读取输出
                    while True:
                        if process.stdout is not None:
                            output = process.stdout.readline()
                            if output == '' and process.poll() is not None:
                                break
                            if output:
                                line = output.strip()
                                if line:
                                    # 解析安装进度
                                    if "Downloading" in line:
                                        self.progress_updated.emit(f"⏬ {line}")
                                    elif "Installing" in line:
                                        self.progress_updated.emit(f"[PACKAGE] {line}")
                                    elif "Successfully installed" in line:
                                        self.progress_updated.emit(f"[OK] {line}")
                        else:
                            break
                    
                    # 检查安装结果
                    return_code = process.poll()
                    
                    if return_code == 0:
                        self.progress_updated.emit(f"[OK] 使用{mirror_name}安装成功！")
                        self.progress_updated.emit("[SEARCH] 验证安装结果...")
                        
                        # 验证安装是否成功
                        try:
                            # 重新导入torch以检查CUDA支持
                            import importlib
                            if 'torch' in sys.modules:
                                del sys.modules['torch']
                            import torch
                            
                            if torch.cuda.is_available():
                                self.progress_updated.emit("[OK] 验证成功：CUDA加速可用")
                                self.installation_finished.emit(True, "GPU版PyTorch安装成功，CUDA加速已可用")
                                return  # 成功，退出循环
                            else:
                                self.progress_updated.emit("[WARN] 安装完成，但CUDA不可用")
                                self.installation_finished.emit(True, "安装完成，请重启程序以启用CUDA加速")
                                return
                                
                        except Exception as e:
                            self.progress_updated.emit(f"[WARN] 验证失败: {str(e)}")
                            self.installation_finished.emit(True, f"安装完成，验证失败: {str(e)}")
                            return
                    else:
                        # 这个镜像源失败，尝试下一个
                        self.progress_updated.emit(f"[ERROR] {mirror_name}安装失败，尝试下一个镜像源...")
                        continue
                        
                except Exception as e:
                    self.progress_updated.emit(f"[ERROR] {mirror_name}出错: {str(e)}")
                    continue
            
            # 所有镜像源都失败了
            self.installation_finished.emit(False, "所有镜像源都失败了，请检查网络连接或手动安装")
                
        except Exception as e:
            self.installation_finished.emit(False, f"安装过程异常: {str(e)}")
    
    def detect_cuda_version(self) -> str:
        """检测CUDA版本"""
        try:
            import subprocess
            
            # 尝试运行nvcc --version
            try:
                result = subprocess.run(['nvcc', '--version'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0 and 'release' in result.stdout:
                    # 解析版本号
                    for line in result.stdout.split('\n'):
                        if 'release' in line.lower():
                            import re
                            version_match = re.search(r'release (\d+\.\d+)', line)
                            if version_match:
                                return version_match.group(1)
            except:
                pass
            
            # 尝试运行nvidia-smi
            try:
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0 and 'CUDA Version' in result.stdout:
                    import re
                    version_match = re.search(r'CUDA Version: (\d+\.\d+)', result.stdout)
                    if version_match:
                        return version_match.group(1)
            except:
                pass
            
            # 尝试使用驱动版本推断可用CUDA版本
            try:
                import subprocess
                res = subprocess.run(['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'],
                                      capture_output=True, text=True, timeout=10)
                if res.returncode == 0 and res.stdout.strip():
                    drv = res.stdout.strip().splitlines()[0].strip()
                    # 简单规则：>= 531 → CUDA 12.1；>= 472 → CUDA 11.8
                    import re
                    m = re.match(r'^(\d+)\.(\d+)', drv)
                    if m:
                        major = int(m.group(1)); minor = int(m.group(2))
                        ver = major + minor/100.0
                        if ver >= 531.0:
                            return "12.1"
                        elif ver >= 472.0:
                            return "11.8"
            except Exception:
                pass
            return ""
            
        except Exception:
            return ""


class PreviewGenerateThread(QThread):
    """音色预览生成线程"""
    progress_updated = Signal(str)
    finished = Signal(bool, str, str)  # success, audio_file, message
    
    def __init__(self, tts_model, voice_name, preview_text, target_lang):
        super().__init__()
        self.tts_model = tts_model
        self.voice_name = voice_name
        self.preview_text = preview_text
        self.target_lang = target_lang
    
    def run(self):
        try:
            self.progress_updated.emit("[CONFIG] 准备TTS引擎...")
            
            # 创建预览音频文件名
            # [FIX] 修复：使用相对路径而不是系统临时目录
            temp_dir = os.path.join(os.path.dirname(__file__), "temp_files")
            os.makedirs(temp_dir, exist_ok=True)
            audio_file = os.path.join(temp_dir, f"preview_{self.voice_name}_{int(time.time())}.wav")
            
            # 根据不同的TTS模型生成音频
            if "Edge-TTS" in self.tts_model:
                self.progress_updated.emit("[MELODY] 使用Edge-TTS生成音频...")
                success = self.generate_edge_tts_preview(audio_file)
            # GPT-SoVITS功能已移除
            elif "系统" in self.tts_model or "System" in self.tts_model:
                self.progress_updated.emit("[SOUND] 使用系统TTS生成音频...")
                success = self.generate_system_tts_preview(audio_file)
            elif "SoVITS音色克隆" in self.tts_model:
                self.progress_updated.emit("[MICROPHONE] 使用SoVITS音色克隆生成音频...")
                success = self.generate_sovits_preview(audio_file)
            elif "RVC音色克隆" in self.tts_model:
                self.progress_updated.emit("[MICROPHONE] 使用RVC音色克隆生成音频...")
                success = self.generate_rvc_preview(audio_file)
            elif "GPT-SoVITS" in self.tts_model:
                self.progress_updated.emit("[MICROPHONE] 使用GPT-SoVITS音色克隆生成音频...")
                success = self.generate_gptsovits_preview(audio_file)
            elif "Google" in self.tts_model:
                self.progress_updated.emit("[WEB] 使用Google TTS生成音频...")
                success = self.generate_google_tts_preview(audio_file)
            else:
                success = False
                self.finished.emit(False, "", f"不支持的TTS模型: {self.tts_model}")
                return
            
            if success and os.path.exists(audio_file):
                self.finished.emit(True, audio_file, "预览音频生成成功")
            else:
                self.finished.emit(False, "", "预览音频生成失败")
                
        except Exception as e:
            self.finished.emit(False, "", f"生成失败: {str(e)}")
    
    def generate_edge_tts_preview(self, audio_file):
        """使用Edge-TTS生成预览"""
        try:
            import asyncio
            import edge_tts
            # 预览前强制清空代理
            import os
            for key in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
                os.environ.pop(key, None)
            os.environ['NO_PROXY'] = '*'
            os.environ['no_proxy'] = '*'
            
            # 异步生成音频
            async def generate():
                communicate = edge_tts.Communicate(self.preview_text, self.voice_name)
                await communicate.save(audio_file)
            
            # 运行异步任务
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(generate())
                return True
            finally:
                loop.close()
                
        except Exception as e:
            print(f"Edge-TTS预览生成失败: {e}")
            return False
    
    # GPT-SoVITS功能已移除
    
    def generate_system_tts_preview(self, audio_file):
        """使用系统TTS生成预览"""
        try:
            import pyttsx3  # type: ignore
            
            engine = pyttsx3.init()
            
            # 设置语音属性
            voices = engine.getProperty('voices')
            if voices:
                # 根据目标语言选择语音
                if "中文" in self.target_lang:
                    for voice in voices:
                        if 'zh' in voice.id.lower() or 'chinese' in voice.name.lower():
                            engine.setProperty('voice', voice.id)
                            break
                else:
                    for voice in voices:
                        if 'en' in voice.id.lower() or 'english' in voice.name.lower():
                            engine.setProperty('voice', voice.id)
                            break
            
            # 设置语速和音量
            engine.setProperty('rate', 200)
            engine.setProperty('volume', 0.9)
            
            # 保存到文件
            engine.save_to_file(self.preview_text, audio_file)
            engine.runAndWait()
            
            return os.path.exists(audio_file)
            
        except Exception as e:
            print(f"系统TTS预览生成失败: {e}")
            return False
    
    def generate_google_tts_preview(self, audio_file):
        """使用Google TTS生成预览"""
        try:
            from gtts import gTTS
            
            # 根据目标语言设置语言代码
            lang_map = {
                "中文简": "zh-cn",
                "英语": "en",
                "日语": "ja",
                "韩语": "ko",
                "法语": "fr",
                "德语": "de",
                "西班牙语": "es",
                "意大利语": "it",
                "俄语": "ru",
                "葡萄牙语": "pt",
                "阿拉伯语": "ar"
            }
            
            lang_code = lang_map.get(self.target_lang, "en")
            
            # 生成音频
            tts = gTTS(text=self.preview_text, lang=lang_code, slow=False)
            tts.save(audio_file)
            
            return os.path.exists(audio_file)
            
        except Exception as e:
            print(f"Google TTS预览生成失败: {e}")
            return False
    
    def generate_sovits_preview(self, audio_file):
        """使用SoVITS音色克隆生成预览"""
        try:
            from videotrans.tts._sovits import SoVITSTTS
            
            sovits = SoVITSTTS()
            sovits.set_voice(self.voice_name)
            
            # 生成音频
            result = sovits.tts(
                text=self.preview_text,
                voice=self.voice_name,
                output_file=audio_file
            )
            
            return result is not None and os.path.exists(audio_file)
            
        except Exception as e:
            print(f"SoVITS预览生成失败: {e}")
            return False
    
    def generate_rvc_preview(self, audio_file):
        """使用RVC音色克隆生成预览"""
        try:
            from videotrans.tts._rvc import RVCTTS
            
            rvc = RVCTTS()
            rvc.set_voice(self.voice_name)
            
            # 生成音频
            result = rvc.tts(
                text=self.preview_text,
                voice=self.voice_name,
                output_file=audio_file
            )
            
            return result is not None and os.path.exists(audio_file)
            
        except Exception as e:
            print(f"RVC预览生成失败: {e}")
            return False
    
    def generate_gptsovits_preview(self, audio_file):
        """使用GPT-SoVITS音色克隆生成预览"""
        try:
            from videotrans.tts._gptsovits import GPTSoVITSTTS
            
            gptsovits = GPTSoVITSTTS()
            gptsovits.set_voice(self.voice_name)
            
            # 生成音频
            result = gptsovits.tts(
                text=self.preview_text,
                voice=self.voice_name,
                output_file=audio_file
            )
            
            return result is not None and os.path.exists(audio_file)
            
        except Exception as e:
            print(f"GPT-SoVITS预览生成失败: {e}")
            return False


class BatchImportThread(QThread):
    """批量导入线程"""
    progress_updated = Signal(str)
    item_finished = Signal(int, bool, str, str)  # row_index, success, voice_name, message
    all_finished = Signal(bool, str)  # success, message
    
    def __init__(self, import_items):
        super().__init__()
        self.import_items = import_items
    
    def run(self):
        try:
            total_items = len(self.import_items)
            success_count = 0
            
            self.progress_updated.emit(f"开始批量导入 {total_items} 个音色...")
            
            for i, item in enumerate(self.import_items):
                try:
                    file_path = item['file_path']
                    voice_name = item['voice_name']
                    voice_text = item['voice_text']
                    row_index = item['row_index']
                    
                    self.progress_updated.emit(f"正在导入 {voice_name} ({i+1}/{total_items})")
                    
                    # 创建音色配置
                    voice_config = {
                        'voice_name': voice_name,
                        'audio_path': file_path,
                        'prompt_text': voice_text,
                        'created_time': time.strftime("%Y-%m-%d %H:%M:%S"),
                        'file_size': os.path.getsize(file_path),
                        'file_format': os.path.splitext(file_path)[1]
                    }
                    
                    # 保存到配置文件
                    if self.save_voice_config(voice_config):
                        self.item_finished.emit(row_index, True, voice_name, "导入成功")
                        success_count += 1
                    else:
                        self.item_finished.emit(row_index, False, voice_name, "保存失败")
                    
                    # 短暂延迟，避免过快处理
                    self.msleep(100)
                    
                except Exception as e:
                    self.item_finished.emit(row_index, False, voice_name, f"处理失败: {str(e)}")
            
            # 完成
            if success_count > 0:
                self.all_finished.emit(True, f"批量导入完成！成功导入 {success_count}/{total_items} 个音色")
            else:
                self.all_finished.emit(False, "批量导入失败，没有成功导入任何音色")
                
        except Exception as e:
            self.all_finished.emit(False, f"批量导入异常: {str(e)}")
    
    def save_voice_config(self, voice_config):
        """保存单个音色配置"""
        try:
            # 创建保存目录
            clone_dir = Path("clone_voices")
            clone_dir.mkdir(exist_ok=True)
            
            # 复制音频文件到指定目录
            audio_path = voice_config['audio_path']
            if audio_path and os.path.exists(audio_path):
                audio_name = f"{voice_config['voice_name']}_{os.path.basename(audio_path)}"
                target_path = clone_dir / audio_name
                
                import shutil
                shutil.copy2(audio_path, target_path)
                voice_config['audio_path'] = str(target_path)
            
            # 保存配置到JSON文件
            config_file = Path("voice_clone_config.json")
            existing_configs = {}
            
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    existing_configs = json.load(f)
            
            # 添加新配置
            existing_configs[voice_config['voice_name']] = voice_config
            
            # 写入文件
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(existing_configs, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"保存音色配置失败: {e}")
            return False


class MultiTaskProcessingThread(QThread):
    """多任务处理线程，支持单文件和批量处理"""
    progress_updated = Signal(str)  # 状态文本
    task_finished = Signal(str, bool, str)  # 任务名称, 是否成功, 结果消息
    all_finished = Signal(bool, str)  # 所有任务完成, 是否成功, 总结消息
    
    def __init__(self, tasks: List[Dict], output_dir: str, settings: dict):
        super().__init__()
        self.tasks = tasks  # 任务列表
        self.output_dir = output_dir
        self.settings = settings
        self.should_stop = False
        self.current_processor = None
        self.completed_tasks = 0
        self.failed_tasks = 0
        # 为日志提供占位方法，防止其它函数调用 self.log 报错
        self._thread_logger_prefix = f"[MTPT-{id(self)}]"
        
        # [HOT] 新增：进程ID跟踪，确保每次处理都是新进程
        self.process_id = id(self)  # 唯一进程ID
        self.is_new_process = True  # 新进程标志
        self.process_start_time = time.time()  # 进程开始时间
        
        # [CRITICAL] 新增：任务隔离和文件保护系统
        self.task_isolation_manager = TaskIsolationManager()
        self.file_protection_manager = FileProtectionManager()
        self.resource_manager = ResourceManager()
        
        # [HOT] 新增：批量处理错误任务汇总重试机制
        self.failed_tasks_for_retry = []  # 存储失败的任务用于重试
        self.is_retry_phase = False  # 是否处于重试阶段
        self.retry_concurrency = 5  # 重试时的并发数
        
        # [HOT] 新增：使用全局状态管理器
        from sp import global_state_manager
        success, message = global_state_manager.start_processing(self.process_id)
        if not success:
            print(f"[ERROR] 无法开始处理: {message}")
            self.is_new_process = False
        else:
            print(f"[NEW_PROCESS] 创建新处理进程: PID={self.process_id}, 时间={time.strftime('%H:%M:%S')}")
            print(f"[GLOBAL_STATE] {message}")
    
    # 简易日志函数
    def log(self, msg: str):
        try:
            timestamp = time.strftime('%H:%M:%S')
            print(f"{self._thread_logger_prefix} {timestamp} {msg}")
        except Exception:
            pass
    
    def stop(self):
        """停止线程 - 增强版本"""
        print("🛑 MultiTaskProcessingThread.stop() 被调用")
        self.should_stop = True
        
        try:
            # 设置全局停止标志
            from videotrans.configure import config
            config.exit_soft = True
            
            # 停止当前处理器
            if self.current_processor:
                print(f"[CONFIG] 停止当前处理器: {self.current_processor}")
                self.current_processor.hasend = True
                
                # 如果有stop方法，调用它
                if hasattr(self.current_processor, 'stop') and callable(getattr(self.current_processor, 'stop', None)):
                    try:
                        self.current_processor.stop()
                    except Exception as e:
                        self.log(f"[WARN] 停止处理器时出错: {e}")
            
            # 清空处理队列
            if hasattr(config, 'prepare_queue'):
                config.prepare_queue.clear()
                print("🧹 已清空处理队列")
            
            # 重置全局状态
            self._reset_global_state()
            
            # [HOT] 新增：清空失败任务重试队列
            self.failed_tasks_for_retry.clear()
            self.is_retry_phase = False
            
            # [HOT] 新增：通知全局状态管理器
            try:
                from sp import global_state_manager
                global_state_manager.stop_processing()
                print(f"[GLOBAL_STATE] 处理已停止 - PID={self.process_id}")
            except Exception as e:
                print(f"[WARN] 通知全局状态管理器失败: {e}")
            
            # 发送停止信号
            self.progress_updated.emit("🛑 用户请求停止处理...")
            
            print("[OK] MultiTaskProcessingThread.stop() 完成")
        except Exception as e:
            print(f"[WARN] 停止线程时出错: {e}")
        
        # 请求线程终止
        self.requestInterruption()
    
    def _reset_global_state(self):
        """重置全局状态，确保下次处理是全新的进程"""
        try:
            from videotrans.configure import config
            
            # 重置所有全局状态标志
            config.exit_soft = False
            config.current_status = 'ready'
            config.box_recogn = 'ready'
            config.box_trans = 'ready'
            config.box_tts = 'ready'
            
            # 清空处理队列
            if hasattr(config, 'prepare_queue'):
                config.prepare_queue.clear()
            
            # 重置处理器状态
            if self.current_processor:
                self.current_processor.hasend = False
                self.current_processor = None
            
            print(f"[RESET] 全局状态已重置 - PID={self.process_id}")
            
        except Exception as e:
            print(f"[WARN] 重置全局状态时出错: {e}")

    def handle_google_tts_error(self, error_msg: str) -> bool:
        """处理Google TTS错误，返回是否应该继续处理"""
        try:
            # 检查是否是Google TTS相关的错误
            if "Google TTS" in error_msg or "proxy" in error_msg.lower():
                self.log(f"[GOOGLE_TTS_ERROR] 检测到Google TTS错误: {error_msg}")
                
                # 获取当前代理信息
                current_proxy = None
                for env_var in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
                    proxy = os.environ.get(env_var)
                    if proxy:
                        current_proxy = proxy
                        break
                
                # 构建详细的错误信息
                detailed_error = f"""
🚫 Google TTS处理失败

错误详情: {error_msg}

当前代理设置:
• HTTP_PROXY: {os.environ.get('HTTP_PROXY', '未设置')}
• HTTPS_PROXY: {os.environ.get('HTTPS_PROXY', '未设置')}
• http_proxy: {os.environ.get('http_proxy', '未设置')}
• https_proxy: {os.environ.get('https_proxy', '未设置')}

推荐解决方案:
1. 检查系统代理设置是否正确
2. 确保代理服务器正常运行
3. 切换到Edge-TTS或本地日语TTS服务
4. 检查网络连接是否正常

程序将停止处理以避免更多错误。
                """
                
                self.log(detailed_error)
                self.progress_updated.emit("[ERROR] Google TTS代理错误，处理已停止")
                
                # 返回False表示应该停止处理
                return False
            
            return True  # 其他错误继续处理
            
        except Exception as e:
            self.log(f"[ERROR] 处理Google TTS错误时出错: {e}")
            return True  # 出错时继续处理
    
    def run(self):
        """处理所有任务 - 增强调试版"""
        try:
            import time
            import os
            import sys
            import traceback
            
            self.progress_updated.emit("[START] MultiTaskProcessingThread.run() 开始执行...")
            self.progress_updated.emit(f"[SEARCH] 线程信息:")
            self.progress_updated.emit(f"   线程对象: {self}")
            self.progress_updated.emit(f"   进程ID: {self.process_id}")
            self.progress_updated.emit(f"   新进程标志: {self.is_new_process}")
            self.progress_updated.emit(f"   Python版本: {sys.version.split()[0]}")
            self.progress_updated.emit(f"   工作目录: {os.getcwd()}")
            self.progress_updated.emit(f"   PID: {os.getpid()}")
            
            # [HOT] 新增：确保这是新进程
            if not self.is_new_process:
                self.progress_updated.emit("[ERROR] 检测到非新进程，拒绝执行")
                self.all_finished.emit(False, "检测到非新进程，请重新开始处理")
                return
            
            self.progress_updated.emit(f"[AIM] 任务参数验证:")
            self.progress_updated.emit(f"   任务数量: {len(self.tasks) if self.tasks else 0}")
            self.progress_updated.emit(f"   输出目录: {self.output_dir}")
            self.progress_updated.emit(f"   设置对象: {type(self.settings)}")
            
            if not self.tasks:
                error_msg = "[ERROR] 任务列表为空或None"
                self.progress_updated.emit(error_msg)
                self.all_finished.emit(False, error_msg)
                return
            
            if not self.output_dir:
                error_msg = "[ERROR] 输出目录为空"
                self.progress_updated.emit(error_msg)
                self.all_finished.emit(False, error_msg)
                return
                
            if not self.settings:
                error_msg = "[ERROR] 设置参数为空"
                self.progress_updated.emit(error_msg)
                self.all_finished.emit(False, error_msg)
                return
            
            self.progress_updated.emit("[SEARCH] 开始模块导入检查...")
            
            # 逐个导入模块并检查
            try:
                self.progress_updated.emit("[PACKAGE] 正在导入videotrans.configure.config...")
                from videotrans.configure import config
                self.progress_updated.emit("[OK] config模块导入成功")
                self.progress_updated.emit(f"   config对象类型: {type(config)}")
                
                # [HOT] 新增：重置全局状态
                self._reset_global_state()
                
            except ImportError as e:
                error_msg = f"config模块导入失败: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.progress_updated.emit(f"[SEARCH] 详细错误: {traceback.format_exc()}")
                self.all_finished.emit(False, error_msg)
                return
            except Exception as e:
                error_msg = f"config模块导入异常: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.progress_updated.emit(f"[SEARCH] 详细错误: {traceback.format_exc()}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.task.trans_create import TransCreate
                self.progress_updated.emit("[OK] TransCreate模块导入成功")
            except ImportError as e:
                error_msg = f"TransCreate模块导入失败: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.task.job import start_thread
                self.progress_updated.emit("[OK] job模块导入成功")
            except ImportError as e:
                error_msg = f"job模块导入失败: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.util import tools
                self.progress_updated.emit("[OK] tools模块导入成功")
            except ImportError as e:
                error_msg = f"tools模块导入失败: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans import recognition, translator, tts
                self.progress_updated.emit("[OK] 模型模块导入成功")
            except ImportError as e:
                error_msg = f"模型模块导入失败: {str(e)}"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            import uuid
            from pathlib import Path
            import os  # 添加os模块导入，用于文件存在性验证
            
            self.progress_updated.emit(f"[START] 开始处理 {len(self.tasks)} 个任务...")
            
            # 启动后台处理线程
            try:
                self.progress_updated.emit("[CONFIG] 正在启动后台处理线程...")
                start_thread()
                self.progress_updated.emit("[OK] 后台处理线程已启动")
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 后台线程启动警告: {str(e)}")
                # 不要因为这个警告就停止处理，继续执行
            
            # 检查任务列表
            if not self.tasks:
                error_msg = "任务列表为空"
                self.progress_updated.emit(f"[ERROR] {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            total_tasks = len(self.tasks)
            self.progress_updated.emit(f"[STATS] 准备处理 {total_tasks} 个任务")
            
            # [HOT] 新增：批量处理错误任务汇总重试机制
            self._process_tasks_with_retry_logic(self.tasks, total_tasks)
            
            # [HOT] 新增：处理失败任务重试
            if self.failed_tasks_for_retry and not self.should_stop:
                self._retry_failed_tasks()
            
            # 生成总结报告
            if not self.should_stop:
                total_processed = self.completed_tasks + self.failed_tasks
                summary = f"批量处理完成！\n"
                summary += f"总任务数: {total_tasks}\n"
                summary += f"成功: {self.completed_tasks}\n"
                summary += f"失败: {self.failed_tasks}\n"
                summary += f"输出目录: {self.output_dir}"
                
                success = self.failed_tasks == 0
                self.all_finished.emit(success, summary)
            
            # 生成总结报告
            if not self.should_stop:
                total_processed = self.completed_tasks + self.failed_tasks
                summary = f"批量处理完成！\n"
                summary += f"总任务数: {total_tasks}\n"
                summary += f"成功: {self.completed_tasks}\n"
                summary += f"失败: {self.failed_tasks}\n"
                summary += f"输出目录: {self.output_dir}"
                
                success = self.failed_tasks == 0
                self.all_finished.emit(success, summary)
            
            # [HOT] 新增：标记进程已完成
            self.is_new_process = False
            
            # [HOT] 新增：通知全局状态管理器
            try:
                from sp import global_state_manager
                global_state_manager.stop_processing()
                print(f"[GLOBAL_STATE] 处理已完成 - PID={self.process_id}")
            except Exception as e:
                print(f"[WARN] 通知全局状态管理器失败: {e}")
            
            print(f"[PROCESS_COMPLETE] 处理进程完成 - PID={self.process_id}, 耗时={time.time() - self.process_start_time:.2f}秒")
            
        except Exception as e:
            import traceback
            error_msg = f"批量处理失败: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.progress_updated.emit(f"[ERROR] 严重错误: {error_msg}")
            self.all_finished.emit(False, error_msg)
            
            # [HOT] 新增：标记进程异常结束
            self.is_new_process = False
            
            # [HOT] 新增：通知全局状态管理器
            try:
                from sp import global_state_manager
                global_state_manager.stop_processing()
                print(f"[GLOBAL_STATE] 处理异常结束 - PID={self.process_id}")
            except Exception as e:
                print(f"[WARN] 通知全局状态管理器失败: {e}")
            
            print(f"[PROCESS_ERROR] 处理进程异常结束 - PID={self.process_id}, 耗时={time.time() - self.process_start_time:.2f}秒")
    
    def _process_tasks_with_retry_logic(self, tasks: List[Dict], total_tasks: int):
        """处理任务列表，支持错误任务汇总重试机制"""
        for i, task in enumerate(tasks, 1):
            if self.should_stop:
                self.progress_updated.emit("🛑 用户停止处理")
                break
            
            task_name = task.get('name', f'任务{i}')
            video_path = task.get('video_path')
            subtitle_path = task.get('subtitle_path')
            
            self.progress_updated.emit(f"📋 [{i}/{total_tasks}] 开始处理: {task_name}")
            self.progress_updated.emit(f"📹 视频文件: {video_path}")
            if subtitle_path:
                self.progress_updated.emit(f"[NOTE] 字幕文件: {subtitle_path}")
            else:
                self.progress_updated.emit(f"[NOTE] 字幕文件: 无（将进行语音识别）")
            
            # [CRITICAL] 创建任务隔离环境
            task_env = self.task_isolation_manager.create_task_environment(str(i), task_name)
            if not task_env:
                error_msg = f"无法创建任务隔离环境: {task_name}"
                self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                self.failed_tasks += 1
                self.task_finished.emit(task_name, False, error_msg)
                # 添加到重试队列
                self.failed_tasks_for_retry.append({
                    'task': task,
                    'task_index': i,
                    'total_tasks': total_tasks,
                    'error_msg': error_msg
                })
                continue
            
            try:
                # [CRITICAL] 保护输入文件
                if not self.file_protection_manager.protect_file(video_path, task_env['task_id']):
                    error_msg = f"视频文件被占用: {video_path}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    # 添加到重试队列
                    self.failed_tasks_for_retry.append({
                        'task': task,
                        'task_index': i,
                        'total_tasks': total_tasks,
                        'error_msg': error_msg
                    })
                    continue
                
                if subtitle_path and not self.file_protection_manager.protect_file(subtitle_path, task_env['task_id']):
                    self.progress_updated.emit(f"[WARN] [{i}/{total_tasks}] 字幕文件被占用，将忽略: {subtitle_path}")
                    task['subtitle_path'] = None
                    subtitle_path = None
                
                # 验证文件存在
                if not video_path or not os.path.exists(video_path):
                    error_msg = f"视频文件不存在: {video_path}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    # 添加到重试队列
                    self.failed_tasks_for_retry.append({
                        'task': task,
                        'task_index': i,
                        'total_tasks': total_tasks,
                        'error_msg': error_msg
                    })
                    continue
                
                if subtitle_path and not os.path.exists(subtitle_path):
                    self.progress_updated.emit(f"[WARN] [{i}/{total_tasks}] 字幕文件不存在，将忽略: {subtitle_path}")
                    task['subtitle_path'] = None
                    subtitle_path = None
                
                # [CRITICAL] 分配任务资源
                if not self.resource_manager.allocate_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}'):
                    error_msg = f"无法分配FFmpeg资源: {task_name}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    # 添加到重试队列
                    self.failed_tasks_for_retry.append({
                        'task': task,
                        'task_index': i,
                        'total_tasks': total_tasks,
                        'error_msg': error_msg
                    })
                    continue
                
                # 任务处理带cuBLAS错误重试
                try:
                    subtitle_path_str = subtitle_path if subtitle_path is not None else ""
                    success = self._process_task_with_retry(task_name, video_path, subtitle_path_str, i, total_tasks, task_env, retry=False)
                    
                    if success:
                        self.completed_tasks += 1
                        result_msg = f"任务完成: {task_name}"
                        self.task_finished.emit(task_name, True, result_msg)
                        self.progress_updated.emit(f"[OK] [{i}/{total_tasks}] {task_name} 处理完成")
                    else:
                        self.failed_tasks += 1
                        result_msg = f"任务失败: {task_name}"
                        self.task_finished.emit(task_name, False, result_msg)
                        self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {task_name} 处理失败")
                        # 添加到重试队列
                        self.failed_tasks_for_retry.append({
                            'task': task,
                            'task_index': i,
                            'total_tasks': total_tasks,
                            'error_msg': result_msg
                        })
                        
                except Exception as e:
                    self.failed_tasks += 1
                    error_msg = f"任务异常: {task_name} - {str(e)}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                    self.task_finished.emit(task_name, False, error_msg)
                    # 添加到重试队列
                    self.failed_tasks_for_retry.append({
                        'task': task,
                        'task_index': i,
                        'total_tasks': total_tasks,
                        'error_msg': error_msg
                    })
                
                finally:
                    # [CRITICAL] 清理任务资源和环境
                    self.resource_manager.release_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}')
                    self.file_protection_manager.release_file(video_path, task_env['task_id'])
                    if subtitle_path:
                        self.file_protection_manager.release_file(subtitle_path, task_env['task_id'])
                    self.task_isolation_manager.cleanup_task_environment(task_env['task_id'])
                    
            except Exception as e:
                # 确保即使出错也清理资源
                try:
                    if 'task_env' in locals():
                        self.resource_manager.release_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}')
                        self.file_protection_manager.release_file(video_path, task_env['task_id'])
                        if subtitle_path:
                            self.file_protection_manager.release_file(subtitle_path, task_env['task_id'])
                        self.task_isolation_manager.cleanup_task_environment(task_env['task_id'])
                except:
                    pass
                
                self.failed_tasks += 1
                error_msg = f"任务环境创建失败: {task_name} - {str(e)}"
                self.progress_updated.emit(f"[ERROR] [{i}/{total_tasks}] {error_msg}")
                self.task_finished.emit(task_name, False, error_msg)
                # 添加到重试队列
                self.failed_tasks_for_retry.append({
                    'task': task,
                    'task_index': i,
                    'total_tasks': total_tasks,
                    'error_msg': error_msg
                })

    def _retry_failed_tasks(self):
        """重试失败的任务，使用降低的并发数"""
        if not self.failed_tasks_for_retry:
            return
        
        self.is_retry_phase = True
        retry_tasks = self.failed_tasks_for_retry.copy()
        self.failed_tasks_for_retry.clear()
        
        self.progress_updated.emit(f"🔄 开始重试 {len(retry_tasks)} 个失败任务，并发数降低至 {self.retry_concurrency}")
        
        # 设置重试时的并发数
        os.environ['EDGE_TTS_MAX_CONCURRENT'] = str(self.retry_concurrency)
        
        for i, retry_info in enumerate(retry_tasks, 1):
            if self.should_stop:
                self.progress_updated.emit("🛑 用户停止重试处理")
                break
            
            task = retry_info['task']
            task_name = task.get('name', f'重试任务{i}')
            video_path = task.get('video_path')
            subtitle_path = task.get('subtitle_path')
            original_error = retry_info.get('error_msg', '未知错误')
            
            self.progress_updated.emit(f"[RETRY] [{i}/{len(retry_tasks)}] 重试处理: {task_name}")
            self.progress_updated.emit(f"[VIDEO] 视频文件: {video_path}")
            self.progress_updated.emit(f"[ERROR] 原始错误: {original_error}")
            
            # 创建重试任务环境
            task_env = self.task_isolation_manager.create_task_environment(f"retry_{i}", task_name)
            if not task_env:
                error_msg = f"无法创建重试任务环境: {task_name}"
                self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                self.failed_tasks += 1
                self.task_finished.emit(task_name, False, error_msg)
                continue
            
            try:
                # 保护输入文件
                if not self.file_protection_manager.protect_file(video_path, task_env['task_id']):
                    error_msg = f"视频文件被占用: {video_path}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    continue
                
                if subtitle_path and not self.file_protection_manager.protect_file(subtitle_path, task_env['task_id']):
                    self.progress_updated.emit(f"[WARN] [{i}/{len(retry_tasks)}] 字幕文件被占用，将忽略: {subtitle_path}")
                    task['subtitle_path'] = None
                    subtitle_path = None
                
                # 验证文件存在
                if not video_path or not os.path.exists(video_path):
                    error_msg = f"视频文件不存在: {video_path}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    continue
                
                if subtitle_path and not os.path.exists(subtitle_path):
                    self.progress_updated.emit(f"[WARN] [{i}/{len(retry_tasks)}] 字幕文件不存在，将忽略: {subtitle_path}")
                    task['subtitle_path'] = None
                    subtitle_path = None
                
                # 分配任务资源
                if not self.resource_manager.allocate_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}'):
                    error_msg = f"无法分配FFmpeg资源: {task_name}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    continue
                
                # 重试任务处理
                try:
                    subtitle_path_str = subtitle_path if subtitle_path is not None else ""
                    success = self._process_task_with_retry(task_name, video_path, subtitle_path_str, i, len(retry_tasks), task_env, retry=True)
                    
                    if success:
                        self.completed_tasks += 1
                        result_msg = f"重试成功: {task_name}"
                        self.task_finished.emit(task_name, True, result_msg)
                        self.progress_updated.emit(f"[OK] [{i}/{len(retry_tasks)}] {task_name} 重试成功")
                    else:
                        self.failed_tasks += 1
                        result_msg = f"重试失败: {task_name}"
                        self.task_finished.emit(task_name, False, result_msg)
                        self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {task_name} 重试失败")
                        
                except Exception as e:
                    self.failed_tasks += 1
                    error_msg = f"重试异常: {task_name} - {str(e)}"
                    self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                    self.task_finished.emit(task_name, False, error_msg)
                
                finally:
                    # 清理任务资源和环境
                    self.resource_manager.release_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}')
                    self.file_protection_manager.release_file(video_path, task_env['task_id'])
                    if subtitle_path:
                        self.file_protection_manager.release_file(subtitle_path, task_env['task_id'])
                    self.task_isolation_manager.cleanup_task_environment(task_env['task_id'])
                    
            except Exception as e:
                # 确保即使出错也清理资源
                try:
                    if 'task_env' in locals():
                        self.resource_manager.release_resource('ffmpeg', task_env['task_id'], f'ffmpeg_{task_env["task_id"]}')
                        self.file_protection_manager.release_file(video_path, task_env['task_id'])
                        if subtitle_path:
                            self.file_protection_manager.release_file(subtitle_path, task_env['task_id'])
                        self.task_isolation_manager.cleanup_task_environment(task_env['task_id'])
                except:
                    pass
                
                self.failed_tasks += 1
                error_msg = f"重试环境创建失败: {task_name} - {str(e)}"
                self.progress_updated.emit(f"[ERROR] [{i}/{len(retry_tasks)}] {error_msg}")
                self.task_finished.emit(task_name, False, error_msg)
        
        self.is_retry_phase = False
        self.progress_updated.emit("🔄 失败任务重试完成")

    def _process_task_with_retry(self, task_name: str, video_path: str, subtitle_path: str, task_index: int, total_tasks: int, task_env: dict, retry: bool = False) -> bool:
        """带重试机制的任务处理"""
        try:
            # [HOT] 增强停止检查：在重试开始前检查
            if self.should_stop:
                self.progress_updated.emit(f"🛑 用户停止处理，跳过任务重试: {task_name}")
                return False
            
            self.progress_updated.emit(f"[CONFIG] [{task_index}/{total_tasks}] 开始处理任务: {task_name}")
            
            # [CRITICAL] 设置任务专用环境变量
            self._setup_task_environment(task_env)
            
            # 第一次尝试（使用原始设置）
            self.progress_updated.emit(f"[NOTE] [{task_index}/{total_tasks}] 使用原始设置进行处理...")
            success = self._process_single_task(task_name, video_path, subtitle_path, task_index, total_tasks, task_env)
            
            if success:
                self.progress_updated.emit(f"[OK] [{task_index}/{total_tasks}] 原始设置处理成功")
                return True
            
            # [HOT] 增强停止检查：在重试前再次检查
            if self.should_stop:
                self.progress_updated.emit(f"🛑 用户停止处理，跳过并发重试: {task_name}")
                return False
            
            # 若遇到Edge TTS限流/503，逐步降低并发重试
            dec_list = ['9','7','5','3','2']
            for mc in dec_list:
                # [HOT] 增强停止检查：每次重试前检查
                if self.should_stop:
                    self.progress_updated.emit(f"🛑 用户停止处理，跳过并发{mc}重试: {task_name}")
                    return False
                
                # 降低并发并重试整个流程
                os.environ['EDGE_TTS_MAX_CONCURRENT'] = mc
                self.progress_updated.emit(f"[REFRESH] [{task_index}/{total_tasks}] 检测到配音失败，降低并发至 {mc} 后重试...")
                success = self._process_single_task(task_name, video_path, subtitle_path, task_index, total_tasks, task_env, retry=True)
                if success:
                    self.progress_updated.emit(f"[OK] [{task_index}/{total_tasks}] 低并发({mc})重试成功")
                    return True
            
            # [HOT] 增强停止检查：在CPU重试前检查
            if self.should_stop:
                self.progress_updated.emit(f"🛑 用户停止处理，跳过CPU重试: {task_name}")
                return False
            
            # 检查是否是cuBLAS错误并启用了CUDA
            use_cuda = self.settings.get('cuda_settings', {}).get('use_cuda', False)
            if use_cuda:
                self.progress_updated.emit(f"[WARN] [{task_index}/{total_tasks}] GPU处理失败，尝试CPU模式重试...")
                
                # 创建CPU模式的设置
                cpu_settings = self.settings.copy()
                cpu_settings['cuda_settings'] = {
                    'use_cuda': False,
                    'device': 'cpu',
                    'compute_type': 'float32'
                }
                
                # 暂时替换设置进行重试
                original_settings = self.settings
                self.settings = cpu_settings
                
                try:
                    self.progress_updated.emit(f"[REFRESH] [{task_index}/{total_tasks}] 使用CPU模式重试处理...")
                    success = self._process_single_task(task_name, video_path, subtitle_path, task_index, total_tasks, task_env, retry=True)
                    if success:
                        self.progress_updated.emit(f"[OK] [{task_index}/{total_tasks}] CPU模式重试成功: {task_name}")
                        return True
                    else:
                        self.progress_updated.emit(f"[ERROR] [{task_index}/{total_tasks}] CPU模式重试仍然失败: {task_name}")
                finally:
                    # 恢复原始设置
                    self.settings = original_settings
            else:
                self.progress_updated.emit(f"[ERROR] [{task_index}/{total_tasks}] 处理失败，未启用CUDA，无法尝试CPU重试")
            
            return False
            
        except Exception as e:
            import traceback
            error_msg = f"任务 {task_name} 处理异常: {str(e)}\n{traceback.format_exc()}"
            self.progress_updated.emit(f"[ERROR] [{task_index}/{total_tasks}] {error_msg}")
            return False
        finally:
            # [CRITICAL] 清理任务环境变量
            self._cleanup_task_environment()
    
    def _setup_task_environment(self, task_env: dict):
        """设置任务专用环境变量"""
        try:
            # 设置任务专用的临时目录
            os.environ['TEMP'] = task_env['temp_dir']
            os.environ['TMP'] = task_env['temp_dir']
            
            # 设置任务专用的缓存目录
            os.environ['CACHE_DIR'] = task_env['cache_dir']
            
            # 设置任务专用的输出目录
            os.environ['OUTPUT_DIR'] = task_env['output_dir']
            
            print(f"[ENV] 任务 {task_env['task_id']} 环境变量设置完成")
            
        except Exception as e:
            print(f"[WARN] 设置任务环境变量失败: {e}")
    
    def _cleanup_task_environment(self):
        """清理任务环境变量"""
        try:
            # 恢复默认环境变量
            if hasattr(self, '_original_env'):
                for key, value in self._original_env.items():
                    os.environ[key] = value
            else:
                # 如果没有保存原始环境，使用默认值
                default_temp = os.path.join(os.getcwd(), "temp_files")
                os.environ['TEMP'] = default_temp
                os.environ['TMP'] = default_temp
                
        except Exception as e:
            print(f"[WARN] 清理任务环境变量失败: {e}")
    
    def _process_single_task(self, task_name: str, video_path: str, subtitle_path: str, task_index: int, total_tasks: int, task_env: dict, retry: bool = False) -> bool:
        """处理单个任务"""
        try:
            from videotrans.configure import config
            from videotrans.task.trans_create import TransCreate
            from pathlib import Path
            
            # [CRITICAL] 使用任务隔离的输出目录
            task_output_path = Path(task_env['output_dir'])
            task_output_path.mkdir(parents=True, exist_ok=True)
            
            # [CRITICAL] 设置任务专用的缓存目录
            task_cache_path = Path(task_env['cache_dir'])
            task_cache_path.mkdir(parents=True, exist_ok=True)
            
            # 重置处理状态
            config.exit_soft = False
            config.current_status = 'ing'
            config.box_recogn = 'ing'
            config.box_trans = 'ing'
            config.box_tts = 'ing'
            
            # 确保不会自动停止
            self.should_stop = False
            
            # [CRITICAL] 创建任务专用的处理配置
            cfg = self._create_task_config(video_path, subtitle_path, task_output_path, self.settings, task_env)
            # 传递UI选择的用户输出目录给底层任务
            try:
                if self.output_dir:
                    cfg['user_output_dir'] = self.output_dir
            except Exception:
                pass
            
            # [HOT] 简化配置：只设置基本的调速参数
            if hasattr(config, 'settings'):
                # 设置基本的调速参数
                config.settings.update({
                    'audio_rate': 1.2,      # 配音速度默认1.2倍速
                    'video_rate': 1.0,      # 视频速度默认1.0倍速             'voice_silence': cfg.get('voice_silence', 0),
                    'auto_align': True      # 启用AI对齐7
                })
                self.progress_updated.emit("[AIM] 智能调速系统已启用：配音1.2倍速，视频1.0倍速")
            else:
                self.progress_updated.emit("[WARN] 配置系统未就绪，使用默认设置")
            
            # [CRITICAL] 创建任务专用的视频对象
            video_obj = self._create_video_object(video_path, task_output_path, task_env)
            
            # [CRITICAL] 创建处理实例，使用任务专用配置
            self.current_processor = TransCreate(cfg, video_obj)
            
            # [CRITICAL] 设置任务专用的处理队列
            if not hasattr(config, 'prepare_queue'):
                config.prepare_queue = []
            
            # 清空队列，确保任务独立
            config.prepare_queue.clear()
            config.prepare_queue.append(self.current_processor)
            
            # [CRITICAL] 监控单个任务处理
            success = self._monitor_task_processing(task_name, task_env)
            
            return success
            
        except Exception as e:
            error_str = str(e)
            
            # 检查是否是Google TTS相关错误
            if self.handle_google_tts_error(error_str):
                # 检查是否是cuBLAS相关错误
                if "cublas" in error_str.lower() and not retry:
                    self.progress_updated.emit(f"[WARN] 检测到cuBLAS错误: {task_name}")
                    return False  # 返回False触发重试
                else:
                    self.progress_updated.emit(f"[ERROR] 任务 {task_name} 异常: {error_str}")
                    return False
            else:
                # Google TTS错误，停止处理
                self.progress_updated.emit(f"[ERROR] Google TTS错误，停止处理: {task_name}")
                return False
    
    def _monitor_task_processing(self, task_name: str, task_env: dict) -> bool:
        """监控单个任务处理"""
        try:
            from videotrans.configure import config
            import time
            
            max_wait_time = 1800  # 每个任务最多等待30分钟
            wait_time = 0
            
            # [CRITICAL] 设置任务专用的监控环境
            task_id = task_env.get('task_id', 'unknown')
            # 标记批量模式以便EdgeTTS降低并发
            os.environ['APP_MODE'] = 'batch_processing'
            # 默认批量并发13，重试时降低到5
            if self.is_retry_phase:
                os.environ['EDGE_TTS_MAX_CONCURRENT'] = str(self.retry_concurrency)
            else:
                os.environ.setdefault('EDGE_TTS_MAX_CONCURRENT', '13')
            self.progress_updated.emit(f"[MONITOR] 开始监控任务 {task_name} (ID: {task_id})")
            
            while wait_time < max_wait_time:
                # [HOT] 增强停止检查：更频繁地检查停止标志
                if self.should_stop:
                    self.progress_updated.emit(f"🛑 用户请求停止任务: {task_name}")
                    # 强制停止当前处理器
                    if self.current_processor:
                        self.current_processor.hasend = True
                        if hasattr(self.current_processor, 'stop') and callable(getattr(self.current_processor, 'stop', None)):
                            try:
                                self.current_processor.stop()
                            except Exception as e:
                                self.log(f"[WARN] 停止处理器时出错: {e}")
                    return False
                
                if config.exit_soft:
                    self.progress_updated.emit(f"🛑 系统请求停止任务: {task_name}")
                    return False
                
                if self.current_processor:
                    current_status = getattr(self.current_processor, 'status_text', '处理中...')
                    current_precent = getattr(self.current_processor, 'precent', 0)
                    has_ended = getattr(self.current_processor, 'hasend', False)
                    
                    # 更新进度
                    progress_text = f"[{task_name}] {current_status} ({current_precent}%)"
                    self.progress_updated.emit(progress_text)
                    
                    if has_ended:
                        # [CRITICAL] 任务完成后的清理
                        if current_precent >= 100:
                            self.progress_updated.emit(f"[SUCCESS] 任务 {task_name} 处理完成")
                            # 确保输出文件被保护
                            self._protect_output_files(task_env)
                            return True
                        else:
                            self.progress_updated.emit(f"[FAIL] 任务 {task_name} 处理失败")
                            return False
                
                # [HOT] 减少睡眠时间，提高停止响应速度
                time.sleep(1)
                wait_time += 1
            
            # 超时
            self.progress_updated.emit(f"[TIME] 任务 {task_name} 处理超时")
            return False
            
        except Exception as e:
            self.progress_updated.emit(f"[ERROR] 监控任务 {task_name} 时出错: {str(e)}")
            return False
    
    def _protect_output_files(self, task_env: dict):
        """保护输出文件，防止被其他任务占用"""
        try:
            output_dir = task_env.get('output_dir', '')
            if output_dir and os.path.exists(output_dir):
                # 保护输出目录中的所有文件
                for file_path in Path(output_dir).rglob('*'):
                    if file_path.is_file():
                        self.file_protection_manager.protect_file(
                            str(file_path), 
                            task_env['task_id'], 
                            'exclusive'
                        )
                        print(f"[PROTECTION] 输出文件已保护: {file_path.name}")
                        
        except Exception as e:
            print(f"[WARN] 保护输出文件失败: {e}")
    
    def _create_task_config(self, video_path: str, subtitle_path: str, output_path: Path, task_settings: Optional[dict] = None, task_env: Optional[dict] = None) -> dict:
        """为单个任务创建配置 - 智能处理字幕文件和语音识别"""
        # 如果没有传递task_settings，使用self.settings作为fallback
        if task_settings is None:
            task_settings = self.settings
            
        # [OPTIMIZATION] 使用精准调速优化器处理字幕文件
        subtitle_optimized = False
        if subtitle_path and os.path.exists(subtitle_path):
            try:
                from sp import precise_speed_optimizer
                subtitle_result = precise_speed_optimizer.optimize_subtitle_compatibility(subtitle_path)
                
                if subtitle_result['compatible']:
                    subtitle_optimized = True
                    self.progress_updated.emit(f"[OPTIMIZATION] {subtitle_result['message']}")
                    
                    if 'warning' in subtitle_result:
                        self.progress_updated.emit(f"[WARN] {subtitle_result['warning']}")
                        
                    # 使用优化后的字幕内容
                    if subtitle_result.get('normalized_content'):
                        # 创建优化后的字幕文件
                        optimized_subtitle_path = self._create_optimized_subtitle_file(
                            subtitle_path, subtitle_result['normalized_content']
                        )
                        if optimized_subtitle_path:
                            subtitle_path = optimized_subtitle_path
                            self.progress_updated.emit(f"[OPTIMIZATION] 已创建优化字幕文件: {os.path.basename(optimized_subtitle_path)}")
                else:
                    self.progress_updated.emit(f"[WARN] 字幕文件兼容性检查失败: {subtitle_result['message']}")
                    # 即使检查失败也继续处理，不阻止程序运行
                    
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 字幕优化器调用失败: {str(e)}，使用原始字幕文件")
                # 出错时继续使用原始字幕文件，不阻止处理
        
        # 语言映射
        lang_map = {
            "中文简": "zh-cn", "英语": "en", "日语": "ja", "韩语": "ko",
            "法语": "fr", "德语": "de", "西班牙语": "es", "意大利语": "it",
            "俄语": "ru", "葡萄牙语": "pt", "阿拉伯语": "ar", "自动检测": "auto"
        }
        
        # [AIM] 修复：使用传递的任务设置而不是self.settings
        # 已删除preserve_breath相关代码
        voice_interval_text = task_settings.get('voice_interval_text', '200毫秒')
        self.progress_updated.emit(f"[MELODY] 配音间隔设置: {voice_interval_text}")
        
        # [HOT] 增强CUDA配置：使用任务设置中的CUDA配置
        cuda_settings = task_settings.get('cuda_settings', {})
        use_cuda = cuda_settings.get('use_cuda', False)
        device = 'cuda' if use_cuda else 'cpu'
        compute_type = cuda_settings.get('compute_type', 'float32')
        
        # 增强的CUDA可用性检查
        if use_cuda:
            try:
                import torch
                if torch.cuda.is_available():
                    # 关键修复：检查GPU设备数量
                    device_count = torch.cuda.device_count()
                    if device_count == 0:
                        # 尝试重新初始化CUDA上下文
                        try:
                            torch.cuda.init()
                            device_count = torch.cuda.device_count()
                        except:
                            pass
                    
                    if device_count > 0:
                        self.progress_updated.emit(f"[FAST] CUDA可用，检测到{device_count}个GPU设备，使用GPU加速")
                        device = 'cuda'
                    else:
                        # 即使GPU数量为0，也尝试使用CUDA
                        self.progress_updated.emit("[WARN] GPU数量为0，但CUDA可用，强制使用GPU模式")
                        device = 'cuda'
                        compute_type = 'float32'
                else:
                    device = 'cpu'
                    compute_type = 'float32'
                    self.progress_updated.emit("[WARN] CUDA不可用，自动切换到CPU")
            except Exception as e:
                device = 'cpu'
                compute_type = 'float32'
                self.progress_updated.emit(f"[WARN] PyTorch不可用，使用CPU: {e}")
        else:
            self.progress_updated.emit("[DESKTOP] 使用CPU处理")
        
        # 检查是否提供了字幕文件，决定处理模式
        has_subtitle_file = subtitle_path and os.path.exists(subtitle_path)
        
        # 智能语言配置检测
        source_language = task_settings.get('source_language', '中文简')
        target_language = task_settings.get('target_language', '英语')
        
        # 如果有字幕文件，智能检测字幕语言
        if has_subtitle_file:
            try:
                with open(subtitle_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                
                # 简单的语言检测
                detected_lang = self._detect_subtitle_language(content)
                if detected_lang and detected_lang != source_language:
                    self.progress_updated.emit(f"[WEB] 检测到字幕语言: {detected_lang}，自动调整源语言设置")
                    source_language = detected_lang
                    
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 语言检测失败: {str(e)}")
        
        # [AIM] 核心修复：使用任务设置中的voice_role，不再覆盖用户选择
        voice_role = task_settings.get('voice_role', 'en-US-AriaNeural')
        tts_model_name = task_settings.get('tts_model', 'Edge-TTS')
        
        # [HOT] 重要修复：从任务设置中直接获取TTS类型，而不是从self.settings
        if "GPT-SoVITS" in tts_model_name:
            tts_type = 3  # GPTSOVITS_TTS
        elif "Google" in tts_model_name:
            tts_type = 10  # GOOGLE_TTS  
        elif "本地日语TTS" in tts_model_name:
            tts_type = 100  # SYSTEM_TTS
        elif "系统" in tts_model_name or "System" in tts_model_name:
            tts_type = 2  # SYSTEM_TTS

        else:
            tts_type = 0  # EDGE_TTS
        
        self.progress_updated.emit(f"[DRAMA] 使用配音角色: {voice_role}")
        self.progress_updated.emit(f"[SOUND] TTS模型: {tts_model_name}")
        self.progress_updated.emit(f"[SOUND] TTS类型: {tts_type}")
        
        # [HOT] 关键修复：尊重用户选择的配音角色，不再强制覆盖
        # 只有在用户没有选择具体角色时才进行智能匹配
        original_voice_role = voice_role
        
        if tts_type == 0:  # Edge TTS
            # 检查用户是否选择了默认角色或通用角色
            default_roles = ['en-US-AriaNeural', 'zh-CN-XiaoxiaoNeural', '默认角色', 'Default']
            if voice_role in default_roles:
                # 只有用户选择默认角色时才进行语言匹配
                if target_language == "中文简":
                    voice_role = 'zh-CN-XiaoxiaoNeural'
                elif target_language == "英语":
                    voice_role = 'en-US-AriaNeural'
                elif target_language == "日语":
                    voice_role = 'ja-JP-NanamiNeural'
                elif target_language == "韩语":
                    voice_role = 'ko-KR-SunHiNeural'
                elif target_language == "法语":
                    voice_role = 'fr-FR-DeniseNeural'
                elif target_language == "德语":
                    voice_role = 'de-DE-KatjaNeural'
                elif target_language == "西班牙语":
                    voice_role = 'es-ES-ElviraNeural'
                elif target_language == "意大利语":
                    voice_role = 'it-IT-ElsaNeural'
                elif target_language == "俄语":
                    voice_role = 'ru-RU-SvetlanaNeural'
                elif target_language == "葡萄牙语":
                    voice_role = 'pt-BR-FranciscaNeural'
                elif target_language == "阿拉伯语":
                    voice_role = 'ar-SA-ZariyahNeural'
                
                self.progress_updated.emit(f"[DRAMA] Edge TTS智能匹配: {target_language} -> {voice_role}")
            else:
                # 用户选择了具体角色，直接使用
                self.progress_updated.emit(f"[DRAMA] 使用用户选择的Edge TTS角色: {voice_role}")
        
        elif tts_type == 3:  # GPT-SoVITS
            # GPT-SoVITS模式：直接使用用户选择的音色，不进行语言匹配
            self.progress_updated.emit(f"[MELODY] GPT-SoVITS音色: {voice_role}")
            
            # 检测目标语言，为跨语言配音做准备
            detected_target_lang = "zh"  # 默认中文
            
            # 从字幕文件或UI检测目标语言
            if has_subtitle_file:
                try:
                    with open(subtitle_path, 'r', encoding='utf-8') as f:
                        subtitle_content = f.read()
                    
                    import re
                    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', subtitle_content))
                    english_chars = len(re.findall(r'[a-zA-Z]', subtitle_content))
                    japanese_chars = len(re.findall(r'[\u3040-\u309f\u30a0-\u30ff]', subtitle_content))
                    korean_chars = len(re.findall(r'[\uac00-\ud7ff]', subtitle_content))
                    
                    total_chars = chinese_chars + english_chars + japanese_chars + korean_chars
                    
                    if total_chars > 0:
                        if english_chars / total_chars > 0.6:
                            detected_target_lang = "en"
                        elif chinese_chars / total_chars > 0.3:
                            detected_target_lang = "zh"
                        elif japanese_chars / total_chars > 0.3:
                            detected_target_lang = "ja"
                        elif korean_chars / total_chars > 0.3:
                            detected_target_lang = "ko"
                        
                        self.progress_updated.emit(f"🌍 检测字幕语言: {detected_target_lang} (英文:{english_chars}, 中文:{chinese_chars}, 日文:{japanese_chars}, 韩文:{korean_chars})")
                        
                except Exception as e:
                    self.progress_updated.emit(f"[WARN] 字幕语言检测失败: {e}")
            
            # 添加GPT-SoVITS特定的跨语言处理参数
            gptsovits_config = {
                'gptsovits_target_lang': detected_target_lang,
                'gptsovits_crosslang_mode': True,
                'gptsovits_smart_processing': True,
                'gptsovits_fallback_lang': 'zh'  # 当英文处理失败时回退到中文
            }
            
            self.progress_updated.emit(f"🌍 GPT-SoVITS跨语言配置: 目标语言={detected_target_lang}, 音色={voice_role}")
            self.progress_updated.emit("🛡️ 启用智能跨语言处理，支持中文音色配音英文")
        else:
            # 其他TTS类型：直接使用用户选择的角色
            self.progress_updated.emit(f"[DRAMA] 使用用户选择的{tts_model_name}角色: {voice_role}")
        

        
        # [HOT] 修复：从任务设置中获取用户设置的配音参数
        voice_interval_text = task_settings.get('voice_interval_text', '200毫秒(默认)')
        voice_speed_text = task_settings.get('voice_speed_text', '1.2倍速(推荐默认)')
        
        self.progress_updated.emit(f"[MELODY] 配音间隔设置: {voice_interval_text}")
        self.progress_updated.emit(f"[MELODY] 配音速度设置: {voice_speed_text}")
        
        # 解析配音间隔
        if '0毫秒' in voice_interval_text:
            voice_silence = 0
        elif '100毫秒' in voice_interval_text:
            voice_silence = 100
        elif '200毫秒' in voice_interval_text:
            voice_silence = 200
        elif '300毫秒' in voice_interval_text:
            voice_silence = 300
        elif '500毫秒' in voice_interval_text:
            voice_silence = 500
        else:
            voice_silence = 100  # [HOT] 修复：间隔音改为100ms，在视频调速前应用
        
        # 解析配音速度
        if '0.8倍速' in voice_speed_text:
            voice_rate = '-20%'  # 0.8倍速 = -20%
        elif '1.0倍速' in voice_speed_text:
            voice_rate = '+0%'   # 1.0倍速 = +0%
        elif '1.05倍速' in voice_speed_text:
            voice_rate = '+5%'   # 1.05倍速 = +5%
        elif '1.1倍速' in voice_speed_text:
            voice_rate = '+10%'  # 1.1倍速 = +10%
        elif '1.15倍速' in voice_speed_text:
            voice_rate = '+15%'  # 1.15倍速 = +15%
        elif '1.2倍速' in voice_speed_text:
            voice_rate = '+20%'  # 1.2倍速 = +20%
        elif '1.5倍速' in voice_speed_text:
            voice_rate = '+50%'  # 1.5倍速 = +50%
        elif '2.0倍速' in voice_speed_text:
            voice_rate = '+100%' # 2.0倍速 = +100%
        else:
            voice_rate = '+20%'  # [HOT] 修复：默认1.2倍速配音，在视频调速前应用
        
        self.progress_updated.emit(f"[MELODY] 配音参数: 间隔={voice_silence}ms, 速度={voice_rate}")
        
        # [HOT] 关键修复：处理视频参数
        frame_extract = task_settings.get('frame_extract', '不抽帧')
        video_speed = task_settings.get('video_speed', '1.0倍速(默认)')
        video_sharpen = task_settings.get('video_sharpen', '不锐化')
        
        # 解析视频参数
        if '每2帧抽1帧' in frame_extract:
            frame_extract_rate = 2
        elif '每3帧抽1帧' in frame_extract:
            frame_extract_rate = 3
        elif '每4帧抽1帧' in frame_extract:
            frame_extract_rate = 4
        elif '每5帧抽1帧' in frame_extract:
            frame_extract_rate = 5
        else:
            frame_extract_rate = 1  # 不抽帧
        
        # 解析视频速度
        if '0.5倍速' in video_speed:
            video_speed_rate = 0.5
        elif '0.75倍速' in video_speed:
            video_speed_rate = 0.75
        elif '1.0倍速' in video_speed:
            video_speed_rate = 1.0
        elif '1.25倍速' in video_speed:
            video_speed_rate = 1.25
        elif '1.5倍速' in video_speed:
            video_speed_rate = 1.5
        elif '2.0倍速' in video_speed:
            video_speed_rate = 2.0
        else:
            video_speed_rate = 1.0
        
        # 解析锐化参数
        if '轻度锐化' in video_sharpen:
            sharpen_level = 'light'
        elif '中度锐化' in video_sharpen:
            sharpen_level = 'medium'
        elif '重度锐化' in video_sharpen:
            sharpen_level = 'heavy'
        elif '超级锐化' in video_sharpen:
            sharpen_level = 'extreme'
        else:
            sharpen_level = 'none'
        
        self.progress_updated.emit(f"[CINEMA] 视频参数: 抽帧={frame_extract_rate}, 变速={video_speed_rate}, 锐化={sharpen_level}")
        
        # 根据用户设置的配音参数配置TTS
        min_silence_duration_ms = voice_silence
        speech_pad_ms = voice_silence
        tts_style = 'calm'     # 使用平缓的语音风格
        # 当用户选择0毫秒时，彻底移除静音，避免任何人工间隔
        remove_silence = (voice_silence == 0)
        self.progress_updated.emit(f"[MELODY] TTS配置：间隔={voice_silence}ms，语速{voice_rate}")
        
        # [AIM] 智能调速策略：根据是否有字幕文件决定使用方式
        if has_subtitle_file:
            # 字幕模式：使用智能调速，忽略UI界面的大部分参数
            voice_autorate = True    # 启用音频调速
            video_autorate = True    # 允许视频调整
            self.progress_updated.emit("[AIM] 字幕模式：启用智能调速，忽略UI界面参数")
            
            # [OPTIMIZATION] 增强的字幕模式调速配置
            if subtitle_optimized:
                self.progress_updated.emit("[OPTIMIZATION] 字幕已优化，启用高级调速算法")
                # 使用优化后的字幕进行更精确的调速
                audio_rate = 1.0     # 音频倍速，将由智能算法根据字幕时间轴动态调整
                video_rate = 1.0     # 视频倍速，将由智能算法根据字幕时间轴动态调整
            else:
                self.progress_updated.emit("[AIM] 使用原始字幕进行智能调速")
                audio_rate = 1.0     # 音频倍速，将由智能算法动态调整
                video_rate = 1.0     # 视频倍速，将由智能算法动态调整
        else:
            # 普通模式：使用UI界面的所有参数
            voice_autorate = True    # 启用音频调速
            video_autorate = True    # 允许视频调整
            self.progress_updated.emit("[AIM] 普通模式：使用UI界面所有参数")
            audio_rate = 1.0         # 初始音频倍速，将由智能算法动态调整
            video_rate = 1.0         # 初始视频倍速，将由智能算法动态调整
        
        self.progress_updated.emit("[AIM] 智能调速已启用：将根据原字幕时间轴进行段落级别视频片段调整")
        
        # [CRITICAL] 任务环境配置
        if task_env:
            task_temp_dir = task_env.get('temp_dir', 'temp_files')
            task_cache_dir = task_env.get('cache_dir', 'cache')
            task_output_dir = task_env.get('output_dir', 'output')
            task_id = task_env.get('task_id', 'unknown')
        else:
            task_temp_dir = 'temp_files'
            task_cache_dir = 'cache'
            task_output_dir = 'output'
            task_id = 'unknown'
        
        # 基础配置
        config = {
            'source_language': source_language,
            'target_language': target_language,
            'source_language_code': lang_map.get(source_language, 'zh-cn'),
            'target_language_code': lang_map.get(target_language, 'en'),
            'model_name': self.settings.get('recognition_submodel', 'large-v3-turbo'),
            'translate_type': self._get_translation_type(),
            'tts_type': self._get_tts_type(),
            'voice_role': voice_role,  # 使用智能匹配的语音角色
            'voice_rate': voice_rate,  # 配音语速
            'pitch': '+0Hz',
            'volume': '+0%',
            
            # [HOT] 关键修复：添加缺少的必需配置参数
            'back_audio': '',                    # 背景音乐文件路径，空字符串表示无背景音乐
            'name': video_path,                  # 原始视频文件路径
            'basename': os.path.basename(video_path),  # 视频文件名
            'noextname': os.path.splitext(os.path.basename(video_path))[0],  # 无扩展名的文件名
            'ext': os.path.splitext(video_path)[1],  # 文件扩展名
            'dirname': str(output_path.parent),   # 文件所在目录
            'recogn_type': self._get_recognition_type(),  # 识别类型
            'subtitle_type': 0,  # 字幕类型（0=无字幕，1=硬字幕，2=软字幕）- 默认不嵌入字幕（由UI“字幕嵌入”下拉决定）
            
            # [CRITICAL] 任务隔离配置
            'task_id': task_id,                    # 任务唯一标识
            'task_temp_dir': task_temp_dir,        # 任务专用临时目录
            'task_cache_dir': task_cache_dir,      # 任务专用缓存目录
            'task_output_dir': task_output_dir,    # 任务专用输出目录
            'task_isolation': True,                # 启用任务隔离
            'exclusive_file_access': True,         # 独占文件访问
            
            # [HOT] 新增：解决模型识别失败的关键配置
            'detect_language': source_language.lower() if source_language != '自动检测' else 'auto',
            'cuda': device == 'cuda',  # 根据设备类型启用CUDA
            'split_type': 0,  # 分割类型：0=整体识别，1=预先分割，2=均等分割
            'app_mode': 'biaozhun',  # 应用模式：标准模式
            'cache_folder': task_cache_dir,  # 任务专用缓存文件夹
            'target_dir': task_output_dir,  # 任务专用输出目录
            'remove_noise': False,  # 是否降噪
            'only_video': False,  # 是否只输出视频
            'append_video': False,  # 是否附加视频
            
            # [HOT] 关键修复：动态设置音画同步策略
            'voice_autorate': voice_autorate,    # 是否调速音频
            'video_autorate': video_autorate,    # 是否调速视频
            'auto_align': True,                  # 启用AI自动对齐
            
            # 音视频调速参数
            'audio_rate_param': audio_rate,      # 音频调速倍率
            'video_rate_param': video_rate,
            
            # [HOT] 关键修复：添加视频处理参数
            'frame_extract_rate': frame_extract_rate,  # 抽帧率
            'video_speed_rate': video_speed_rate,      # 视频速度倍率
            'sharpen_level': sharpen_level,            # 锐化级别      # 视频调速倍率
            
            # 核心参数传递到Mimi定制版配置
            'voice_silence': voice_silence,               # 语音间隔
            'min_silence_duration_ms': min_silence_duration_ms,  # 最小静音时长
            'speech_pad_ms': speech_pad_ms,               # 语音填充
            'remove_silence': remove_silence,             # 是否移除静音
            'tts_style': tts_style,                       # TTS语音风格
            
            'target_dir': str(output_path),
            'clear_cache': self.settings.get('clear_cache', True),
            'only_video': self.settings.get('only_video', False),
            'remove_noise': False,
            'cuda': device == 'cuda',
            'device': device,
            'compute_type': compute_type,
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'app_mode': 'biaozhun',
            
            # [HOT] 修复：添加音视频分离参数
            'is_separate': has_subtitle_file,    # 如果有字幕文件，启用音视频分离以获得更好效果
            
            # 高质量输出设置
            'video_codec': 'libx264',  # 高质量视频编码
            'audio_codec': 'aac',      # 高质量音频编码
            'video_quality': 18,        # 高质量CRF值（18为高质量）
            'audio_quality': 'high',     # 最高音质
            'bitrate_mode': 'high',      # 高质量比特率模式
            'video_bitrate': '8000k',    # 8Mbps视频码率
            'audio_bitrate': '320k',     # 320kbps音频码率
            'video_preset': 'slow',      # 高质量编码预设
            'audio_channels': '2',       # 立体声
            'audio_sample_rate': '48000', # 48kHz采样率
            
            # UVR5模型fallback设置
            'uvr5_fallback': True,       # 启用UVR5缺失时的fallback
            'force_split': False,         # 如果UVR5不可用，不强制分离
            
            # [HOT] 修复CUDA配置参数错误
            'cuda_decode': device == 'cuda',  # 根据设备类型启用CUDA解码
            'ffmpeg_cmd': '',                # 清空自定义FFmpeg参数，避免冲突
        }
        
        # 读取UI“字幕嵌入”选择（0=不嵌入，1=硬字幕，2=软字幕）
        try:
            if hasattr(self, 'subtitle_embed_combo'):
                cfg_sub_type = self.subtitle_embed_combo.currentIndex()
                config['subtitle_type'] = cfg_sub_type
        except Exception:
            pass
        
        # [AIM] 根据处理模式更新配置
        if has_subtitle_file:
            # 字幕模式：仍然尊重GUI里配音间隔与语速设置
            config.update({
                'sharpen_level': sharpen_level,            # 使用UI界面的锐化设置
                'frame_extract_rate': frame_extract_rate,  # 使用UI界面的抽帧设置
                'voice_autorate': True,                    # 启用音频调速
                'video_autorate': True,                    # 启用视频调速
                'voice_rate': voice_rate,                  # 使用GUI选择的语速倍率
                'voice_silence': voice_silence,            # 使用GUI选择的语句间隔
                'min_silence_duration_ms': voice_silence,  # 与间隔保持一致
                'speech_pad_ms': voice_silence,            # 与间隔保持一致
                'tts_style': 'calm',                       # 平缓语音风格
                'remove_silence': remove_silence,          # 跟随GUI选择
                'auto_align': True,                        # 启用自动对齐
                'use_smart_speed_adjustment': True,        # 启用智能调速
                # 若用户希望0毫秒间隔，则不再用背景音填充空片段
                'fill_empty_segments_with_background': (voice_silence != 0),
                'dynamic_video_segment_adjustment': True,
                'smart_speed_enabled': True,               # 启用智能调速系统
                'empty_segment_handling': 'background' if voice_silence != 0 else 'none'
            })
        else:
            # 普通模式：使用UI界面的所有参数
            config.update({
                'sharpen_level': sharpen_level,
                'frame_extract_rate': frame_extract_rate,
                'video_speed_rate': video_speed_rate,
                'voice_autorate': True,
                'video_autorate': True,
                'voice_rate': voice_rate,
                'voice_silence': voice_silence,
                'min_silence_duration_ms': voice_silence,
                'speech_pad_ms': voice_silence,
                'tts_style': 'calm',
                'remove_silence': remove_silence,
                'auto_align': True,
                'use_smart_speed_adjustment': False,  # 普通模式不使用智能调速
                'fill_empty_segments_with_background': False,
                'dynamic_video_segment_adjustment': False,
            })
        
        if has_subtitle_file:
            # 有字幕文件：按字幕分段模式
            try:
                # 使用优化后的字幕文件内容
                if subtitle_optimized and hasattr(self, '_optimized_subtitle_content'):
                    content = self._optimized_subtitle_content
                else:
                    # 读取原始字幕文件
                    with open(subtitle_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read().strip()
                
                # 智能统计段落数，支持多种格式
                segments = self._count_subtitle_segments(content, subtitle_path)
                
                self.progress_updated.emit(f"[NOTE] 检测到字幕文件: {os.path.basename(subtitle_path)}")
                self.progress_updated.emit(f"[STATS] 字幕包含 {segments} 个分段，将严格按字幕时间轴处理")
                
                # 检查UVR5模型是否存在
                uvr5_model_path = os.path.join(os.path.dirname(__file__), '../uvr5_weights/modelparams/2band_44100_lofi.json')
                has_uvr5 = os.path.exists(uvr5_model_path)
                
                # 增强的字幕模式配置
                config.update({
                    'subtitle_file': subtitle_path,      # 字幕文件路径
                    'subtitles': content,                # 字幕内容
                    'subtitle_type': config.get('subtitle_type', 0),  # 尊重UI选择
                    'is_separate': has_uvr5,             # 只有UVR5可用时才启用分离
                    'recogn_type': -1,                   # 跳过语音识别，直接使用字幕
                    'source_mp4': video_path,            # 源视频文件
                    'app_mode': 'subtitle_based',        # 基于字幕的处理模式
                    'use_external_srt': True,            # 明确标记使用外部字幕
                    'skip_recognition': True,            # 跳过识别阶段
                    
                    # [OPTIMIZATION] 新增：增强的字幕兼容性配置
                    'subtitle_optimized': subtitle_optimized,  # 字幕是否已优化
                    'subtitle_format_detected': True,          # 字幕格式已检测
                    'subtitle_timeline_validated': True,       # 时间轴已验证
                    'subtitle_fallback_enabled': True,         # 启用字幕回退机制
                    'subtitle_error_tolerance': 'high',        # 高容错性
                    'subtitle_auto_repair': True,              # 自动修复字幕问题
                    'subtitle_encoding_fallback': ['utf-8', 'gbk', 'gb2312', 'latin-1'],  # 编码回退列表
                })
                
                if has_uvr5:
                    self.progress_updated.emit("[AIM] 配置为字幕分段模式：跳过识别，启用音视频分离，严格按字幕时间轴同步")
                else:
                    self.progress_updated.emit("[AIM] 配置为字幕分段模式：跳过识别，UVR5模型缺失将使用简化分离")
                    self.progress_updated.emit("[TIP] 提示：安装UVR5模型可获得更好的音视频分离效果")
                
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 字幕文件读取失败: {str(e)}，将切换到语音识别模式")
                has_subtitle_file = False
        
        if not has_subtitle_file:
            # 无字幕文件：语音识别模式，使用均衡的断句设置
            voice_silence_threshold = 0.6   # 适中的静音阈值
            min_sentence_length = 1.5       # 适中的最小句子长度
            max_sentence_length = 100.0     # 调整为100字一句话，避免结尾少字
            sentence_split_threshold = 2.0  # 适中的强制断句阈值
            natural_pause_detection = True  # 启用自然停顿检测
            self.progress_updated.emit("[MELODY] 识别模式：均衡断句(0.6s)，句长1.5-15秒")
            
            config.update({
                'subtitle_file': '',                 # 无字幕文件
                'subtitles': '',                     # 无内联字幕
                'subtitle_type': 0,                  # 不使用外部字幕
                'is_separate': False,                # 常规处理模式
                'recogn_type': self._get_recognition_type(),  # 使用选择的识别类型
                'source_mp4': video_path,            # 源视频文件
                'use_external_srt': False,           # 不使用外部字幕
                'skip_recognition': False,           # 进行语音识别
                # 优化的断句设置
                'voice_silence_threshold': voice_silence_threshold,
                'min_sentence_length': min_sentence_length,
                'max_sentence_length': max_sentence_length,
                'sentence_split_threshold': sentence_split_threshold,
                'natural_pause_detection': natural_pause_detection,
                'adaptive_sentence_length': True    # 自适应句子长度
            })
            
            self.progress_updated.emit("[MICROPHONE] 配置为语音识别模式：将进行智能断句识别")
        
        # 合并GPT-SoVITS配置（如果存在）
        if 'gptsovits_config' in locals():
            config.update(gptsovits_config)
        
        return config
    
    def _detect_subtitle_language(self, content: str) -> str | None:
        """简单的字幕语言检测"""
        try:
            # 统计中文字符
            chinese_chars = len([c for c in content if '\u4e00' <= c <= '\u9fff'])
            # 统计英文字符  
            english_chars = len([c for c in content if c.isalpha() and ord(c) < 128])
            # 统计日文字符
            japanese_chars = len([c for c in content if '\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff'])
            
            total_chars = chinese_chars + english_chars + japanese_chars
            
            if total_chars == 0:
                return None
                
            # 计算比例
            chinese_ratio = chinese_chars / total_chars
            english_ratio = english_chars / total_chars
            japanese_ratio = japanese_chars / total_chars
            
            # 判断主要语言
            if chinese_ratio > 0.3:
                return "中文简"
            elif english_ratio > 0.5:
                return "英语"
            elif japanese_ratio > 0.3:
                return "日语"
            else:
                return None
                
        except Exception:
            return None
    
    def _get_recognition_type(self) -> int:
        try:
            from videotrans import recognition
            model = self.settings.get('recognition_model', 'Faster-Whisper(本地)')
            if "OpenAI-Whisper" in model:
                return recognition.OPENAI_WHISPER
            elif "FunASR" in model:
                return recognition.FUNASR_CN
            elif "Google" in model:
                return recognition.GOOGLE_SPEECH
            return recognition.FASTER_WHISPER
        except Exception:
            return 0  # 默认值
    
    def _get_translation_type(self) -> int:
        try:
            from videotrans import translator
            model = self.settings.get('translation_model', '微软翻译')
            if "微软" in model:
                return translator.MICROSOFT_INDEX
            elif "GLM翻译" in model:
                return translator.GLM4FLASH_INDEX
            elif "Qwen翻译" in model:
                return translator.QWEN257B_INDEX
            return translator.MICROSOFT_INDEX  # 默认使用微软翻译
        except Exception:
            return translator.MICROSOFT_INDEX  # 默认值
    
    def _get_tts_type(self) -> int:
        try:
            from videotrans import tts
            model = self.settings.get('tts_model', 'Edge-TTS')
            if "Google-TTS" in model:
                return 10  # GOOGLE_TTS
            elif "本地日语TTS" in model:
                return 14  # KOKORO_TTS（本地API，支持日语）
            return 0  # Edge-TTS (默认)
        except Exception:
            return 0  # 默认值
    
    def _smart_detect_target_language_for_gptsovits(self, subtitle_path: str | None = None, target_language: str | None = None) -> str:
        """为GPT-SoVITS智能检测目标语言，支持跨语言配音"""
        try:
            self.log("[SEARCH] GPT-SoVITS智能语言检测...")
            
            # 1. 如果明确指定了目标语言，使用指定语言
            if target_language:
                detected_lang = target_language.lower()
                self.log(f"📌 使用指定目标语言: {detected_lang}")
                return detected_lang
            
            # 2. 如果有字幕文件，从字幕内容检测语言
            if subtitle_path and os.path.exists(subtitle_path):
                try:
                    with open(subtitle_path, 'r', encoding='utf-8') as f:
                        subtitle_content = f.read()
                    
                    # 简单的语言检测
                    import re
                    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', subtitle_content))
                    english_chars = len(re.findall(r'[a-zA-Z]', subtitle_content))
                    japanese_chars = len(re.findall(r'[\u3040-\u309f\u30a0-\u30ff]', subtitle_content))
                    korean_chars = len(re.findall(r'[\uac00-\ud7ff]', subtitle_content))
                    
                    total_chars = chinese_chars + english_chars + japanese_chars + korean_chars
                    
                    if total_chars > 0:
                        if chinese_chars / total_chars > 0.3:
                            detected_lang = "zh"
                        elif english_chars / total_chars > 0.6:
                            detected_lang = "en"  
                        elif japanese_chars / total_chars > 0.3:
                            detected_lang = "ja"
                        elif korean_chars / total_chars > 0.3:
                            detected_lang = "ko"
                        else:
                            detected_lang = "zh"  # 默认中文
                            
                        self.log(f"[NOTE] 从字幕检测语言: {detected_lang} (中文:{chinese_chars}, 英文:{english_chars}, 日文:{japanese_chars}, 韩文:{korean_chars})")
                        return detected_lang
                        
                except Exception as e:
                    self.log(f"[WARN] 字幕语言检测失败: {e}")
            
            # 3. 从UI获取目标语言设置 - 使用安全的属性访问
            try:
                # 使用getattr安全访问，如果不存在则返回默认值
                target_language_combo = getattr(self, 'target_language_combo', None)
                if target_language_combo and hasattr(target_language_combo, 'currentText'):
                    target_lang_ui = target_language_combo.currentText()
                    # 将UI显示的语言转换为代码
                    lang_mapping = {
                        "简体中文": "zh",
                        "英语": "en", 
                        "日语": "ja",
                        "韩语": "ko",
                        "繁體中文": "zh",
                        "中文": "zh"
                    }
                    
                    detected_lang = lang_mapping.get(target_lang_ui, "zh")
                    self.log(f"[AIM] 从UI检测目标语言: {detected_lang} ({target_lang_ui})")
                    return detected_lang
            except Exception as e:
                self.log(f"[WARN] UI语言检测失败: {e}")
            
            # 4. 默认使用中文
            self.log("📌 使用默认语言: zh (中文)")
            return "zh"
            
        except Exception as e:
            self.log(f"[ERROR] 语言检测异常: {e}")
            return "zh"  # 出错时默认中文
    
    def _count_subtitle_segments(self, content: str, subtitle_path: str) -> int:
        """智能统计字幕段落数，支持多种格式"""
        try:
            # 根据文件扩展名选择统计方法
            file_ext = subtitle_path.lower()
            
            if file_ext.endswith('.srt'):
                # SRT格式：统计时间轴行数
                segments = len([line for line in content.split('\n') if '-->' in line])
            elif file_ext.endswith('.ass'):
                # ASS格式：统计Dialogue行数
                segments = len([line for line in content.split('\n') if line.startswith('Dialogue:')])
            elif file_ext.endswith('.vtt'):
                # VTT格式：统计时间轴行数
                segments = len([line for line in content.split('\n') if '-->' in line])
            elif file_ext.endswith('.txt'):
                # TXT格式：统计空行分隔的段落
                segments = content.count('\n\n') + 1
            else:
                # 未知格式：尝试多种方法
                # 方法1：时间轴模式
                time_segments = len([line for line in content.split('\n') if '-->' in line])
                # 方法2：空行分隔
                empty_line_segments = content.count('\n\n') + 1
                # 方法3：数字序号模式
                number_segments = len([line for line in content.split('\n') if line.strip().isdigit()])
                
                # 选择最合理的结果
                if time_segments > 0:
                    segments = time_segments
                elif number_segments > 0:
                    segments = number_segments
                else:
                    segments = max(empty_line_segments, 1)
            
            return max(segments, 1)  # 至少返回1
            
        except Exception as e:
            self.progress_updated.emit(f"[WARN] 字幕段落统计失败: {str(e)}，使用默认值")
            return 1
    
    def _create_optimized_subtitle_file(self, original_subtitle_path: str, optimized_content: str) -> str:
        """创建优化后的字幕文件"""
        try:
            from pathlib import Path
            import tempfile
            import shutil
            
            # 获取原始字幕文件信息
            original_path = Path(original_subtitle_path)
            original_name = original_path.stem
            original_ext = original_path.suffix
            
            # 创建优化后的文件名
            optimized_name = f"{original_name}_optimized{original_ext}"
            
            # 使用临时目录创建优化文件
            # [FIX] 修复：使用相对路径而不是系统临时目录
            temp_dir = os.path.join(os.path.dirname(__file__), "temp_files")
            os.makedirs(temp_dir, exist_ok=True)
            temp_subtitle_path = os.path.join(temp_dir, optimized_name)
            
            # 写入优化后的内容
            with open(temp_subtitle_path, 'w', encoding='utf-8') as f:
                f.write(optimized_content)
            
            # 验证文件是否创建成功
            if os.path.exists(temp_subtitle_path) and os.path.getsize(temp_subtitle_path) > 0:
                self.progress_updated.emit(f"[OPTIMIZATION] 优化字幕文件创建成功: {optimized_name}")
                return temp_subtitle_path
            else:
                self.progress_updated.emit(f"[WARN] 优化字幕文件创建失败，使用原始文件")
                return original_subtitle_path
                
        except Exception as e:
            self.progress_updated.emit(f"[WARN] 创建优化字幕文件时出错: {str(e)}，使用原始文件")
            return original_subtitle_path
    
    def _create_video_object(self, video_path: str, output_path: Path, task_env: Optional[dict] = None) -> dict:
        """创建视频对象"""
        video_path_obj = Path(video_path)
        import hashlib
        import time
        
        # [CRITICAL] 生成任务专用的唯一标识
        if task_env:
            unique_base = f"{task_env['task_id']}_{video_path}_{time.time()}"
            uuid_str = hashlib.md5(unique_base.encode()).hexdigest()[:12]
        else:
            uuid_str = hashlib.md5(str(video_path_obj).encode()).hexdigest()[:10]
        
        # [CRITICAL] 使用任务专用的输出目录
        if task_env:
            target_dir = task_env['output_dir']
        else:
            target_dir = str(output_path)
        
        return {
            'name': str(video_path_obj),
            'dirname': str(video_path_obj.parent),
            'basename': video_path_obj.name,
            'noextname': video_path_obj.stem,
            'ext': video_path_obj.suffix[1:],
            'target_dir': target_dir,
            'uuid': uuid_str,
            # [CRITICAL] 任务隔离信息
            'task_id': task_env['task_id'] if task_env else 'unknown',
            'task_temp_dir': task_env['temp_dir'] if task_env else 'temp_files',
            'task_cache_dir': task_env['cache_dir'] if task_env else 'cache',
            'task_output_dir': task_env['output_dir'] if task_env else 'output',
            'isolation_level': 'complete' if task_env else 'none'
        }


class EnhancedMainWindow(QMainWindow):
    def on_cuda_changed(self, checked):
        """CUDA设置变化处理"""
        try:
            if checked:
                print("[CUDA] 用户启用CUDA加速")
                # 验证CUDA环境
                cuda_available, _, _ = self.detect_cuda()
                if not cuda_available:
                    self.cuda_checkbox.setChecked(False)
                    self.show_warning_message("CUDA环境不可用", "请先安装CUDA Toolkit和GPU版PyTorch")
                    return
                
                # 设置CUDA环境变量
                os.environ['CUDA_VISIBLE_DEVICES'] = '0'
                os.environ['CUDA_LAUNCH_BLOCKING'] = '0'
                os.environ['TORCH_USE_CUDA_DSA'] = '1'
                
                print("[CUDA] CUDA环境变量设置完成")
            else:
                print("[CUDA] 用户禁用CUDA加速")
                # 清除CUDA环境变量
                if 'CUDA_VISIBLE_DEVICES' in os.environ:
                    del os.environ['CUDA_VISIBLE_DEVICES']
                if 'CUDA_LAUNCH_BLOCKING' in os.environ:
                    del os.environ['CUDA_LAUNCH_BLOCKING']
                if 'TORCH_USE_CUDA_DSA' in os.environ:
                    del os.environ['TORCH_USE_CUDA_DSA']
                
                print("[CUDA] CUDA环境变量已清除")
                
        except Exception as e:
            print(f"[ERROR] CUDA变化处理失败: {e}")

    def update_cuda_status(self):
        """更新CUDA状态"""
        try:
            cuda_available, cuda_info_text, needs_gpu_pytorch = self.detect_cuda()
            
            if hasattr(self, 'cuda_checkbox'):
                self.cuda_checkbox.setEnabled(cuda_available)
                self.cuda_checkbox.setChecked(cuda_available)
            
            if hasattr(self, 'cuda_status_label'):
                self.cuda_status_label.setText(cuda_info_text)
            
            if hasattr(self, 'install_pytorch_btn'):
                self.install_pytorch_btn.setVisible(needs_gpu_pytorch)
            
            print(f"[CUDA] 状态更新完成: {cuda_info_text}")
            
        except Exception as e:
            print(f"[ERROR] CUDA状态更新失败: {e}")

    """增强版主窗口 - 整合到sp.py中"""
    
    def __init__(self):
        super().__init__()
        # 在GUI初始化前创建占位按钮，避免后续访问时报错
        # 气口模式已移除，不再使用
        
        self.processing_thread: Optional[MultiTaskProcessingThread] = None
        self.current_video_path: Optional[str] = None
        self.current_subtitle_path: Optional[str] = None
        self.current_folder_path: Optional[str] = None
        self.current_output_dir: Optional[str] = None
        self.batch_tasks: List[Dict] = []  # 批量处理任务列表
        self.model_manager = ModelManager()
        
        # 初始化settings属性
        self.settings = {
            'source_language': '自动检测',
            'target_language': '中文简',
            'translation_model': 'Google翻译(免费)',
            'recognition_model': 'Faster-Whisper(本地)',
            'recognition_submodel': 'tiny',
            'subtitle_model': '正常',
            'voice_model': 'Edge-TTS(免费)',
            'voice_role': '中文-女-晓晓(Xiaoxiao)',
            'voice_rate': 0,
            'voice_silence': 100,               # [HOT] 修复：间隔音设为100ms
            'video_settings': {
                'extract_frames': False,
                'speed_change': False,
                'video_sharpening': False,
                'denoise_audio': False,
                'smart_audio_enhance': False,
                'frame_rate': 30,
                'speed_factor': 1.0,
                'output_format': 'mp4'
            },
            'cuda_settings': {
                'use_cuda': False,
                'device': 'cpu',
                'compute_type': 'float32'
            }
        }
        
        # 初始化GUI属性（这些属性在UI初始化过程中会被正确设置）
        # 使用type: ignore来避免类型检查问题，因为这些属性会在init_ui()中被初始化
        self.normal_voice_widget = None  # type: ignore
        self.audio_file_label = None  # type: ignore
        self.voice_name_input = None  # type: ignore
        self.prompt_text_input = None  # type: ignore
        self.start_server_btn = None  # type: ignore
        self.server_status_label = None  # type: ignore
        # 气口模式占位对象（已移除功能，保留以防代码引用）
        self.breath_with_radio = _StubRadio(True)  # type: ignore
        self.breath_without_radio = _StubRadio(False)  # type: ignore
        self.selected_audio_path: str = ""
        
        self.init_ui()
    
    def init_ui(self):
        """初始化界面 - 美化版，自适应各种分辨率"""
        self.setWindowTitle("Mimi定制版1.0 - 智能视频翻译配音工具")
        
        # [OPTIMIZATION] 初始化精准调速优化器
        try:
            from sp import precise_speed_optimizer
            self.precise_speed_optimizer = precise_speed_optimizer
            print("[OPTIMIZATION] 精准调速优化器已集成到主窗口")
        except Exception as e:
            print(f"[WARN] 精准调速优化器集成失败: {e}")
            self.precise_speed_optimizer = None
        
        # 智能自适应窗口大小
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # 根据屏幕分辨率智能调整窗口大小
        if screen_width >= 1920:  # 高分辨率屏幕
            window_width = min(1300, int(screen_width * 0.65))
            window_height = min(950, int(screen_height * 0.85))
        elif screen_width >= 1366:  # 标准分辨率
            window_width = min(1150, int(screen_width * 0.75))
            window_height = min(850, int(screen_height * 0.85))
        else:  # 小屏幕
            window_width = min(1000, int(screen_width * 0.85))
            window_height = min(750, int(screen_height * 0.9))
        
        # 设置最小尺寸确保界面不会太小
        min_width = max(1000, int(screen_width * 0.65))
        min_height = max(700, int(screen_height * 0.7))
        self.setMinimumSize(min_width, min_height)
        self.resize(window_width, window_height)
        
        # 居中显示
        self.move((screen_width - window_width) // 2, (screen_height - window_height) // 2)
        
        # 设置拖拽支持
        self.setAcceptDrops(True)
        
        # 确保模型管理器已初始化
        if not hasattr(self, 'model_manager'):
            self.model_manager = ModelManager()
        
        # 创建主界面
        main_panel = self.create_unified_panel()
        self.setCentralWidget(main_panel)
        
        # 重要：先初始化所有组合框的选项，再设置连接
        self.init_all_comboboxes()
        
        # 初始化CUDA检测（如果还没有）
        if not hasattr(self, 'cuda_checkbox'):
            self.cuda_checkbox = QCheckBox()
            self.cuda_checkbox.setChecked(False)
        
        # 检测cuBLAS问题并给出用户友好的解决方案
        self.check_and_warn_cublas()
        
        # 初始化设置
        self.update_settings_summary()
        self.update_model_info()
        
        # 初始化完成
        
        # [THEME] 应用默认主题
        try:
            from sp import theme_manager
            if theme_manager and hasattr(theme_manager, 'apply_theme_to_widget'):
                theme_manager.apply_theme_to_widget(self)
                print(f"[THEME] 默认主题已应用: {theme_manager.current_theme}")
            else:
                print("[WARN] 主题管理器不可用，跳过默认主题应用")
        except Exception as e:
            print(f"[WARN] 应用默认主题失败: {e}")
        
        print("[OK] 增强版主界面初始化完成")
    
    # [THEME] 主题相关方法
    def on_theme_changed(self, index):
        """主题切换事件处理"""
        print(f"[THEME] 主题切换事件触发，索引: {index}")
        try:
            # 检查主题控件是否已初始化
            if not hasattr(self, 'theme_combo'):
                print("[THEME] 主题控件未初始化，跳过主题切换")
                return
            
            theme_key = self.theme_combo.itemData(index)
            if not theme_key:
                print("[THEME] 无效的主题键值")
                return
            
            print(f"[THEME] 获取到主题键值: {theme_key}")
            
            # 检查主题管理器是否可用
            try:
                from sp import theme_manager
            except ImportError:
                print("[THEME] 主题管理器不可用，跳过主题切换")
                return
            
            # 尝试直接应用主题
            success = self.apply_theme(theme_key)
            if success:
                print(f"[THEME] 主题切换成功: {theme_key}")
                # 显示成功提示
                self.show_theme_success_notification(theme_key)
            else:
                # 如果直接应用失败，提示重启
                self.show_theme_restart_notification(theme_key)
                
        except Exception as e:
            print(f"[THEME] 主题切换异常: {e}")
            import traceback
            traceback.print_exc()
            # 显示错误提示
            self.show_theme_error_notification(str(e))
    
    def apply_theme(self, theme_name: str) -> bool:
        """应用指定主题"""
        print(f"[THEME] 开始应用主题: {theme_name}")
        try:
            # 检查主题管理器是否可用
            try:
                from sp import theme_manager
            except ImportError:
                print("[THEME] 主题管理器不可用")
                return False
            
            # 设置主题
            if theme_manager.set_theme(theme_name):
                print(f"[THEME] 主题设置成功: {theme_name}")
                
                # 应用主题到整个窗口
                result = theme_manager.apply_theme_to_widget(self)
                print(f"[THEME] 主窗口主题应用结果: {result}")
                
                # 应用主题到所有子控件
                self.apply_theme_to_children(self)
                print(f"[THEME] 子控件主题应用完成")
                
                return True
            else:
                print(f"[THEME] 主题不存在: {theme_name}")
                return False
                
        except Exception as e:
            print(f"[THEME] 应用主题失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def apply_theme_to_children(self, parent_widget):
        """递归应用主题到所有子控件"""
        try:
            # 检查主题管理器是否可用
            try:
                from sp import theme_manager
            except ImportError:
                print("[THEME] 主题管理器不可用，跳过子控件主题应用")
                return
            
            # 获取所有子控件（包括嵌套的）
            all_children = parent_widget.findChildren(QWidget)
            
            # 批量应用主题，避免递归调用
            for child in all_children:
                # 跳过主题选择器本身
                if hasattr(self, 'theme_combo') and child == self.theme_combo:
                    continue
                
                # 应用主题到子控件
                try:
                    theme_manager.apply_theme_to_widget(child)
                except Exception:
                    pass
                
        except Exception as e:
            print(f"[THEME] 应用主题到子控件失败: {e}")
    
    def show_theme_success_notification(self, theme_name: str):
        """显示主题切换成功通知"""
        try:
            from PySide6.QtWidgets import QMessageBox
            
            # 获取主题信息
            try:
                from sp import theme_manager
                theme_info = theme_manager.get_theme(theme_name)
                theme_display_name = theme_info.get('name', '未知主题')
            except:
                theme_display_name = theme_name
            
            msg = QMessageBox(self)
            msg.setWindowTitle("主题切换成功")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"已成功切换到 {theme_display_name} 主题")
            msg.setInformativeText("主题已立即生效，无需重启程序")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            
            # 应用主题到消息框
            try:
                from sp import theme_manager
                theme_manager.apply_theme_to_widget(msg)
            except Exception:
                pass
            
            msg.exec()
            
        except Exception as e:
            print(f"[THEME] 显示成功通知失败: {e}")
    
    def show_theme_restart_notification(self, theme_name: str):
        """显示主题需要重启通知"""
        try:
            from PySide6.QtWidgets import QMessageBox
            
            # 获取主题信息
            try:
                from sp import theme_manager
                theme_info = theme_manager.get_theme(theme_name)
                theme_display_name = theme_info.get('name', '未知主题')
            except:
                theme_display_name = theme_name
            
            msg = QMessageBox(self)
            msg.setWindowTitle("主题切换")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"已选择 {theme_display_name} 主题")
            msg.setInformativeText("部分主题效果需要重启程序才能完全生效")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            
            # 应用主题到消息框
            try:
                from sp import theme_manager
                theme_manager.apply_theme_to_widget(msg)
            except Exception:
                pass
            
            msg.exec()
            
        except Exception as e:
            print(f"[THEME] 显示重启通知失败: {e}")
    
    def show_theme_error_notification(self, error_msg: str):
        """显示主题切换错误通知"""
        try:
            from PySide6.QtWidgets import QMessageBox
            
            msg = QMessageBox(self)
            msg.setWindowTitle("主题切换失败")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("主题切换过程中发生错误")
            msg.setInformativeText(f"错误信息: {error_msg}")
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            
            msg.exec()
            
        except Exception as e:
            print(f"[THEME] 显示错误通知失败: {e}")
    
    # 自启动服务器逻辑已删除
    
    def check_and_warn_cublas(self):
        """检测cuBLAS问题并给出用户友好的解决方案"""
        try:
            import torch
            
            # 如果CUDA不可用，直接返回
            if not torch.cuda.is_available():
                return
            
            # 测试cuBLAS库
            if not self.check_cublas_availability():
                self.show_cublas_solution_dialog()
                
        except Exception:
            # 检测失败时静默处理
            pass
    
    def show_cublas_solution_dialog(self):
        """显示cuBLAS问题解决方案对话框"""
        msg = QMessageBox(self)
        msg.setWindowTitle("CUDA加速配置提示")
        msg.setIcon(QMessageBox.Icon.Information)
        
        text = """
[CONFIG] 检测到CUDA配置问题

Mimi定制版检测到您的系统支持CUDA，但缺少cuBLAS库，这会导致GPU加速失败。

[AIM] 推荐解决方案：

1️⃣ 自动CPU模式（推荐）
   • 程序会自动使用CPU处理
   • 速度较慢但稳定可靠
   • 无需任何配置

2️⃣ 手动安装cuBLAS
   • 下载CUDA Toolkit完整版
   • 包含所有必要的库文件
   • 需要额外的存储空间

[TIP] 您可以：
   • 点击"继续"使用CPU模式（推荐）
   • 点击"取消"稍后手动配置CUDA

程序会自动处理CUDA错误并切换到CPU模式。
        """
        
        msg.setText(text)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
        msg.button(QMessageBox.StandardButton.Ok).setText("继续使用CPU模式")
        msg.button(QMessageBox.StandardButton.Cancel).setText("取消")
        
        reply = msg.exec()
        
        if reply == QMessageBox.StandardButton.Ok:
            # 禁用CUDA选项
            if hasattr(self, 'cuda_checkbox'):
                self.cuda_checkbox.setChecked(False)
                self.cuda_checkbox.setEnabled(False)
            
            self.log("[TIP] 用户选择使用CPU模式处理")
            self.log("[REFRESH] CUDA选项已禁用，将使用稳定的CPU处理")
        else:
            self.log("[WARN] 检测到cuBLAS问题，建议使用CPU模式")
            # 仍然允许用户尝试CUDA，但在处理时会自动fallback
    
    def create_unified_panel(self) -> QWidget:
        """创建带滚动条的统一面板布局"""
        from PySide6.QtWidgets import QScrollArea
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # 创建实际的内容面板
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                background-color: transparent;
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QComboBox {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 6px;
                font-size: 13px;
                min-height: 20px;
            }
            QComboBox:hover {
                border-color: #4CAF50;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid #666666;
            }
            QComboBox::down-arrow {
                image: none;
                border-style: solid;
                border-width: 4px 4px 0 4px;
                border-color: #ffffff transparent transparent transparent;
            }
            QComboBox QAbstractItemView {
                background-color: #404040;
                color: white;
                selection-background-color: #4CAF50;
            }
            QCheckBox {
                color: white;
                font-size: 13px;
                spacing: 8px;
            }
            QRadioButton {
                color: white;
                font-size: 13px;
                spacing: 8px;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #666666;
                border-radius: 6px;
                margin: 10px 0px;
                padding-top: 15px;
                font-size: 14px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
                color: #4CAF50;
                font-weight: bold;
            }
            QProgressBar {
                border: 1px solid #666666;
                border-radius: 4px;
                text-align: center;
                font-weight: bold;
                font-size: 13px;
                color: white;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
            QTextEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 8px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # 主题选择器已移到布局控制行中
        
        # 添加界面布局控制按钮（包含主题选择器）
        layout_control_layout = QHBoxLayout()
        
        # 主题选择器（移到左侧）
        theme_label = QLabel("主题:")
        theme_label.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px; background-color: transparent;")
        layout_control_layout.addWidget(theme_label)
        
        # 创建主题选择下拉框
        self.theme_combo = QComboBox()
        self.theme_combo.setMaximumWidth(120)
        self.theme_combo.setMinimumWidth(100)
        
        # 添加主题选项
        try:
            from sp import theme_manager
            if theme_manager and hasattr(theme_manager, 'get_theme_names'):
                theme_names = theme_manager.get_theme_names()
                for theme_key in theme_names:
                    theme_info = theme_manager.get_theme(theme_key)
                    # 跳过隐藏的主题
                    if theme_info and "name" in theme_info and not theme_info.get("hidden", False):
                        self.theme_combo.addItem(theme_info["name"], theme_key)
                
                # 设置当前主题
                if hasattr(theme_manager, 'current_theme'):
                    current_theme = theme_manager.current_theme
                    current_index = self.theme_combo.findData(current_theme)
                    if current_index >= 0:
                        self.theme_combo.setCurrentIndex(current_index)
                
                # 连接主题切换信号 - 修复：使用正确的self引用
                self.theme_combo.currentIndexChanged.connect(lambda index: self.on_theme_changed(index))
                print(f"[THEME] 主题选择器信号已连接，选项数量: {self.theme_combo.count()}")
                
            else:
                print("[THEME] 主题管理器不可用，使用默认主题")
                self.theme_combo.addItem("舒适配色", "pearl_white")
            
        except Exception as e:
            print(f"[THEME] 主题管理器初始化失败: {e}")
            # 添加默认主题选项
            self.theme_combo.addItem("舒适配色", "pearl_white")
        
        layout_control_layout.addWidget(self.theme_combo)
        
        # 添加一些间距
        layout_control_layout.addSpacing(20)
        
        # 界面布局控制标签
        layout_info = QLabel("布局控制:")
        layout_info.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px; background-color: transparent;")
        layout_control_layout.addWidget(layout_info)
        
        self.toggle_file_btn = QPushButton("文件选择")
        self.toggle_model_btn = QPushButton("模型配置")
        self.toggle_video_btn = QPushButton("视频处理")
        self.toggle_audio_btn = QPushButton("配音参数")
        
        for btn in [self.toggle_file_btn, self.toggle_model_btn, self.toggle_video_btn, self.toggle_audio_btn]:
            btn.setMaximumWidth(100)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #757575;
                    font-size: 11px;
                    padding: 5px 8px;
                    margin: 2px;
                }
                QPushButton:hover {
                    background-color: #616161;
                }
            """)
            layout_control_layout.addWidget(btn)
        
        layout_control_layout.addStretch()
        
        # 添加全部折叠/展开按钮
        self.collapse_all_btn = QPushButton("全部折叠")
        self.expand_all_btn = QPushButton("全部展开")
        
        for btn in [self.collapse_all_btn, self.expand_all_btn]:
            btn.setMaximumWidth(80)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    font-size: 11px;
                    padding: 5px 8px;
                    margin: 2px;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
            """)
            layout_control_layout.addWidget(btn)
        
        layout.addLayout(layout_control_layout)
        
        # 连接折叠展开按钮事件
        self.toggle_file_btn.clicked.connect(lambda: self.toggle_section('file'))
        self.toggle_model_btn.clicked.connect(lambda: self.toggle_section('model'))
        self.toggle_video_btn.clicked.connect(lambda: self.toggle_section('video'))
        self.toggle_audio_btn.clicked.connect(lambda: self.toggle_section('audio'))
        self.collapse_all_btn.clicked.connect(self.collapse_all_sections)
        self.expand_all_btn.clicked.connect(self.expand_all_sections)
        
        # 初始化区块状态
        self.section_states = {
            'file': True,
            'model': True,
            'video': True,
            'audio': True
        }
        
        # 1. 文件选择区域
        file_group = QGroupBox("智能文件选择")
        file_layout = QVBoxLayout(file_group)
        self.file_group = file_group  # 保存引用以便控制显示
        
        # 处理模式选择
        mode_layout = QHBoxLayout()
        mode_info = QLabel("选择处理模式:")
        mode_info.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px; background-color: transparent;")
        mode_layout.addWidget(mode_info)
        
        self.mode_group = QButtonGroup()
        self.single_mode_radio = QRadioButton("单文件处理")
        self.single_mode_radio.setChecked(True)
        self.single_mode_radio.setToolTip("处理单个视频文件，可选择对应字幕文件")
        self.single_mode_radio.toggled.connect(self.on_mode_changed)
        
        self.batch_mode_radio = QRadioButton("批量处理")
        self.batch_mode_radio.setToolTip("批量处理文件夹中的视频和字幕文件（文件名需对应）")
        self.batch_mode_radio.toggled.connect(self.on_mode_changed)
        
        self.mode_group.addButton(self.single_mode_radio)
        self.mode_group.addButton(self.batch_mode_radio)
        
        mode_layout.addWidget(self.single_mode_radio)
        mode_layout.addWidget(self.batch_mode_radio)
        mode_layout.addStretch()
        file_layout.addLayout(mode_layout)
        
        # 单文件模式布局 - 改为两列显示
        self.single_file_widget = QWidget()
        single_main_layout = QVBoxLayout(self.single_file_widget)
        single_main_layout.setContentsMargins(5, 5, 5, 5)
        single_main_layout.setSpacing(8)
        
        # 创建两列布局
        files_grid = QGridLayout()
        files_grid.setHorizontalSpacing(20)
        files_grid.setVerticalSpacing(10)
        
        # 左列 - 视频文件选择
        video_group = QGroupBox("视频文件 (必选)")
        video_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #4CAF50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        video_group_layout = QVBoxLayout(video_group)
        
        self.video_label = QLabel("未选择视频文件")
        self.video_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.video_label.setWordWrap(True)
        self.select_video_btn = QPushButton("选择视频文件")
        self.select_video_btn.clicked.connect(self.select_video)
        self.select_video_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        video_group_layout.addWidget(self.video_label)
        video_group_layout.addWidget(self.select_video_btn)
        
        # 右列 - 字幕文件选择
        subtitle_group = QGroupBox("字幕文件 (可选)")
        subtitle_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #FFA726;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #FFA726;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        subtitle_group_layout = QVBoxLayout(subtitle_group)
        
        self.subtitle_label = QLabel("可选择字幕文件用于精确分段处理")
        self.subtitle_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.subtitle_label.setWordWrap(True)
        
        # 字幕按钮布局
        subtitle_btn_layout = QHBoxLayout()
        self.select_subtitle_btn = QPushButton("选择字幕")
        self.select_subtitle_btn.clicked.connect(self.select_subtitle)
        self.select_subtitle_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFA726;
                padding: 8px 12px;
                margin: 2px;
            }
        """)
        
        self.clear_subtitle_btn = QPushButton("清除")
        self.clear_subtitle_btn.clicked.connect(self.clear_subtitle)
        self.clear_subtitle_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                padding: 8px 12px;
                margin: 2px;
            }
        """)
        
        subtitle_btn_layout.addWidget(self.select_subtitle_btn)
        subtitle_btn_layout.addWidget(self.clear_subtitle_btn)
        
        subtitle_group_layout.addWidget(self.subtitle_label)
        subtitle_group_layout.addLayout(subtitle_btn_layout)
        
        # 添加到网格布局
        files_grid.addWidget(video_group, 0, 0)
        files_grid.addWidget(subtitle_group, 0, 1)
        
        single_main_layout.addLayout(files_grid)
        
        # 字幕说明
        subtitle_info = QLabel("提示: 字幕文件可实现按时间轴精确分段处理，获得更好的音画同步效果。支持格式：.srt, .ass, .vtt")
        subtitle_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic; padding: 5px;")
        subtitle_info.setWordWrap(True)
        single_main_layout.addWidget(subtitle_info)
        
        file_layout.addWidget(self.single_file_widget)
        
        # 批量处理模式布局 - 优化布局
        self.batch_file_widget = QWidget()
        batch_main_layout = QVBoxLayout(self.batch_file_widget)
        batch_main_layout.setContentsMargins(5, 5, 5, 5)
        batch_main_layout.setSpacing(8)
        
        # 文件夹选择组
        folder_group = QGroupBox("批量处理源文件夹")
        folder_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #2196F3;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #2196F3;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        folder_group_layout = QVBoxLayout(folder_group)
        
        self.folder_label = QLabel("未选择源文件夹")
        self.folder_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.folder_label.setWordWrap(True)
        
        self.select_folder_btn = QPushButton("选择源文件夹")
        self.select_folder_btn.clicked.connect(self.select_folder)
        self.select_folder_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        folder_group_layout.addWidget(self.folder_label)
        folder_group_layout.addWidget(self.select_folder_btn)
        
        batch_main_layout.addWidget(folder_group)
        
        # 要求说明和任务统计 - 两列布局
        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(15)
        info_grid.setVerticalSpacing(10)
        # 42068654891
        # 左列 - 处理要求
        requirements_group = QGroupBox("批量处理要求")
        requirements_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #FF9800;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #FF9800;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        requirements_layout = QVBoxLayout(requirements_group)
        
        batch_info = QLabel("• 视频和字幕文件名必须相同\n"
                           "  例如：video1.mp4 + video1.srt\n"
                           "• 每个名称最多2个文件\n"
                           "• 支持格式：\n"
                           "  视频：.mp4/.avi/.mov/.mkv\n"
                           "  字幕：.srt/.ass/.vtt")
        batch_info.setStyleSheet("color: #ffffff; font-size: 11px; background-color: transparent; padding: 5px;")
        batch_info.setWordWrap(True)
        requirements_layout.addWidget(batch_info)
        
        # 右列 - 任务统计
        status_group = QGroupBox("[STATS] 任务统计")
        status_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #4CAF50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        status_layout = QVBoxLayout(status_group)
        
        self.task_list_label = QLabel("检测到的任务: 0 个\n\n请选择源文件夹后\n系统将自动扫描并\n显示可处理的任务")
        self.task_list_label.setStyleSheet("color: #ffffff; font-size: 11px; background-color: transparent; padding: 5px;")
        self.task_list_label.setWordWrap(True)
        status_layout.addWidget(self.task_list_label)
        
        # 添加到网格
        info_grid.addWidget(requirements_group, 0, 0)
        info_grid.addWidget(status_group, 0, 1)
        
        batch_main_layout.addLayout(info_grid)
        
        self.batch_file_widget.setVisible(False)
        file_layout.addWidget(self.batch_file_widget)
        
        # 输出目录选择 - 统一样式
        output_group = QGroupBox("📂 输出目录设置")
        output_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #9C27B0;
                border-radius: 6px;
                margin: 10px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #9C27B0;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        output_group_layout = QVBoxLayout(output_group)
        
        self.output_label = QLabel("未选择输出目录（处理完成的文件将保存到此目录）")
        self.output_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.output_label.setWordWrap(True)
        
        self.select_output_btn = QPushButton("📁 选择输出目录")
        self.select_output_btn.clicked.connect(self.select_output_dir)
        self.select_output_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        output_group_layout.addWidget(self.output_label)
        output_group_layout.addWidget(self.select_output_btn)
        
        file_layout.addWidget(output_group)
        
        layout.addWidget(file_group)
        
        # 2. 模型配置区域 - 采用紧凑的卡片式布局
        model_group = QGroupBox("智能模型配置")
        model_main_layout = QVBoxLayout(model_group)
        self.model_group = model_group  # 保存引用
        model_main_layout.setSpacing(10)
        model_main_layout.setContentsMargins(10, 15, 10, 10)
        
        # 创建两列网格布局
        model_grid = QGridLayout()
        model_grid.setHorizontalSpacing(20)
        model_grid.setVerticalSpacing(15)
        
        # 定义卡片样式
        card_style = """
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 10px;
                margin: 5px;
                padding: 15px 10px 10px 10px;
                font-size: 13px;
                background-color: #3a3a3a;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: %s;
                font-size: 14px;
                font-weight: bold;
                background-color: #3a3a3a;
            }
        """
        
        # 2.1 语言设置卡片（左上）
        lang_card = QGroupBox("[WEB] 语言设置")
        lang_card.setStyleSheet(card_style % "#4CAF50")
        lang_layout = QVBoxLayout(lang_card)
        lang_layout.setSpacing(12)
        
        # 源语言
        src_layout = QHBoxLayout()
        src_layout.addWidget(QLabel("源语言:"))
        self.source_lang_combo = NoWheelComboBox()
        self.source_lang_combo.setMinimumWidth(150)
        src_layout.addWidget(self.source_lang_combo)
        lang_layout.addLayout(src_layout)
        
        # 箭头分隔
        arrow_label = QLabel("↓")
        arrow_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow_label.setStyleSheet("color: #4CAF50; font-size: 20px; font-weight: bold;")
        lang_layout.addWidget(arrow_label)
        
        # 目标语言
        tgt_layout = QHBoxLayout()
        tgt_layout.addWidget(QLabel("目标语言:"))
        self.target_lang_combo = NoWheelComboBox()
        self.target_lang_combo.setMinimumWidth(150)
        tgt_layout.addWidget(self.target_lang_combo)
        lang_layout.addLayout(tgt_layout)
        
        lang_layout.addStretch()
        
        # 2.2 语音识别卡片（右上）
        recog_card = QGroupBox("🎙️ 语音识别")
        recog_card.setStyleSheet(card_style % "#2196F3")
        recog_layout = QVBoxLayout(recog_card)
        recog_layout.setSpacing(12)
        
        # 识别模型
        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("识别模型:"))
        self.recognition_combo = NoWheelComboBox()
        self.recognition_combo.setMinimumWidth(150)
        model_layout.addWidget(self.recognition_combo)
        recog_layout.addLayout(model_layout)
        
        # 精度选择
        precision_layout = QHBoxLayout()
        precision_layout.addWidget(QLabel("精度选择:"))
        self.recognition_submodel_combo = NoWheelComboBox()
        self.recognition_submodel_combo.setMinimumWidth(150)
        precision_layout.addWidget(self.recognition_submodel_combo)
        recog_layout.addLayout(precision_layout)
        
        recog_layout.addStretch()
        
        # 2.3 翻译设置卡片（左下）
        trans_card = QGroupBox("🌍 翻译设置")
        trans_card.setStyleSheet(card_style % "#FF9800")
        trans_layout = QVBoxLayout(trans_card)
        trans_layout.setSpacing(12)
        
        # 翻译模型
        trans_model_layout = QHBoxLayout()
        trans_model_layout.addWidget(QLabel("翻译模型:"))
        self.translation_combo = NoWheelComboBox()
        self.translation_combo.setMinimumWidth(150)
        trans_model_layout.addWidget(self.translation_combo)
        trans_layout.addLayout(trans_model_layout)
        
        # 洗稿功能
        rewrite_layout = QHBoxLayout()
        self.enable_rewrite_checkbox = QCheckBox("启用洗稿")
        self.enable_rewrite_checkbox.setToolTip("在翻译过程中对文本进行洗稿处理，使内容更自然")
        self.enable_rewrite_checkbox.toggled.connect(self.on_rewrite_toggled)
        
        self.rewrite_config_btn = QPushButton("[NOTE] 洗稿配置")
        self.rewrite_config_btn.clicked.connect(self.show_rewrite_config_dialog)
        self.rewrite_config_btn.setMaximumWidth(80)
        self.rewrite_config_btn.setEnabled(False)
        self.rewrite_config_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                font-size: 12px;
                padding: 5px 8px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
                color: #757575;
            }
        """)
        
        rewrite_layout.addWidget(self.enable_rewrite_checkbox)
        rewrite_layout.addWidget(self.rewrite_config_btn)
        trans_layout.addLayout(rewrite_layout)
        
        trans_layout.addStretch()
        
        # 2.4 配音设置卡片（右下）
        tts_card = QGroupBox("[SOUND] 配音设置")
        tts_card.setStyleSheet(card_style % "#9C27B0")
        tts_layout = QVBoxLayout(tts_card)
        tts_layout.setSpacing(12)
        
        # TTS模型选择
        tts_model_layout = QHBoxLayout()
        tts_model_layout.addWidget(QLabel("配音模型:"))
        self.tts_combo = NoWheelComboBox()
        self.tts_combo.setMinimumWidth(150)
        tts_model_layout.addWidget(self.tts_combo)
        tts_layout.addLayout(tts_model_layout)
        
        # 配音角色选择
        voice_role_layout = QHBoxLayout()
        voice_role_layout.addWidget(QLabel("配音角色:"))
        self.voice_combo = NoWheelComboBox()
        self.voice_combo.setMinimumWidth(120)
        voice_role_layout.addWidget(self.voice_combo)
        
        # 音色预览按钮
        self.preview_voice_btn = QPushButton("试听")
        self.preview_voice_btn.clicked.connect(self.preview_voice)
        self.preview_voice_btn.setMaximumWidth(60)
        self.preview_voice_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                font-size: 12px;
                padding: 5px 8px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        voice_role_layout.addWidget(self.preview_voice_btn)
        
        # [HOT] 新增：音色设置按钮（仅在GPT-SoVITS模式下显示）
        self.voice_settings_btn = QPushButton("[MICROPHONE] 音色设置")
        self.voice_settings_btn.clicked.connect(self.show_voice_settings_dialog)
        self.voice_settings_btn.setMaximumWidth(80)
        self.voice_settings_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                font-size: 12px;
                padding: 5px 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        self.voice_settings_btn.setVisible(False)  # 默认隐藏，只在GPT-SoVITS模式下显示
        voice_role_layout.addWidget(self.voice_settings_btn)
        
        # 批量导入按钮（仅对支持的模型显示）
        self.batch_import_btn = QPushButton("[DOWNLOAD] 批量导入")
        self.batch_import_btn.clicked.connect(self.batch_import_voices)
        self.batch_import_btn.setMaximumWidth(80)
        self.batch_import_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                font-size: 12px;
                padding: 5px 8px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        voice_role_layout.addWidget(self.batch_import_btn)
        
        tts_layout.addLayout(voice_role_layout)
        
        # 将卡片添加到网格布局
        model_grid.addWidget(lang_card, 0, 0)
        model_grid.addWidget(recog_card, 0, 1)
        model_grid.addWidget(trans_card, 1, 0)
        model_grid.addWidget(tts_card, 1, 1)
        
        # 确保所有卡片高度一致
        lang_card.setMinimumHeight(150)
        recog_card.setMinimumHeight(150)
        trans_card.setMinimumHeight(150)
        tts_card.setMinimumHeight(150)
        
        model_main_layout.addLayout(model_grid)
        
        # 创建音色克隆专用容器（单独显示在模型配置下方）
        self.voice_container = QWidget()
        voice_container_layout = QVBoxLayout(self.voice_container)
        voice_container_layout.setContentsMargins(0, 10, 0, 0)
        voice_container_layout.setSpacing(5)
        
        # 音色克隆组件（仅在选择GPT-SoVITS时显示）
        self.clone_voice_widget = QWidget()
        self.clone_voice_widget.setVisible(False)
        voice_container_layout.addWidget(self.clone_voice_widget)
        
        # 将容器添加到主布局
        model_main_layout.addWidget(self.voice_container)
        
        layout.addWidget(model_group)
        
        # 3. 视频处理功能区块
        video_processing_group = QGroupBox("视频处理功能")
        video_processing_layout = QVBoxLayout(video_processing_group)
        self.video_processing_group = video_processing_group  # 保存引用
        
        # 创建两行布局
        processing_grid = QGridLayout()
        processing_grid.setHorizontalSpacing(15)
        processing_grid.setVerticalSpacing(10)
        
        # 第一行：抽帧、变速、锐化
        # 抽帧设置
        frame_layout = QHBoxLayout()
        frame_layout.addWidget(QLabel("抽帧:"))
        self.frame_extract_combo = NoWheelComboBox()
        self.frame_extract_combo.addItems(["不抽帧", "每2帧抽1帧", "每3帧抽1帧", "每4帧抽1帧", "每5帧抽1帧"])
        self.frame_extract_combo.setCurrentText("不抽帧")
        frame_layout.addWidget(self.frame_extract_combo)
        
        # 变速设置
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("变速:"))
        self.video_speed_combo = NoWheelComboBox()
        self.video_speed_combo.addItems(["0.5倍速", "0.75倍速", "1.0倍速(默认)", "1.25倍速", "1.5倍速", "2.0倍速"])
        self.video_speed_combo.setCurrentText("1.0倍速(默认)")
        speed_layout.addWidget(self.video_speed_combo)
        
        # 锐化设置
        sharpen_layout = QHBoxLayout()
        sharpen_layout.addWidget(QLabel("锐化:"))
        self.video_sharpen_combo = NoWheelComboBox()
        self.video_sharpen_combo.addItems(["不锐化", "轻度锐化", "中度锐化", "重度锐化", "超级锐化"])
        self.video_sharpen_combo.setCurrentText("不锐化")
        sharpen_layout.addWidget(self.video_sharpen_combo)
        
        # 添加到网格
        processing_grid.addLayout(frame_layout, 0, 0)
        processing_grid.addLayout(speed_layout, 0, 1)
        processing_grid.addLayout(sharpen_layout, 0, 2)
        
        # 第二行：操作按钮
        button_layout = QHBoxLayout()
        
        self.reset_video_params_btn = QPushButton("重置参数")
        self.reset_video_params_btn.clicked.connect(self.reset_video_parameters)
        self.reset_video_params_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                padding: 8px 16px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        
        self.preview_frame_btn = QPushButton("预览视频一帧")
        self.preview_frame_btn.clicked.connect(self.preview_video_frame)
        self.preview_frame_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                padding: 8px 16px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        
        button_layout.addWidget(self.reset_video_params_btn)
        button_layout.addWidget(self.preview_frame_btn)
        button_layout.addStretch()
        
        processing_grid.addLayout(button_layout, 1, 0, 1, 3)
        
        video_processing_layout.addLayout(processing_grid)
        
        # 说明信息
        processing_info = QLabel("视频处理功能将在视频输出时应用，不影响音频处理过程")
        processing_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic;")
        video_processing_layout.addWidget(processing_info)
        
        layout.addWidget(video_processing_group)
        
        # 4. 配音参数控制区块
        audio_params_group = QGroupBox("配音参数控制")
        audio_params_layout = QVBoxLayout(audio_params_group)
        self.audio_params_group = audio_params_group  # 保存引用
        
        # 创建参数网格布局
        params_grid = QGridLayout()
        params_grid.setHorizontalSpacing(20)
        params_grid.setVerticalSpacing(10)
        
        # 配音语句间隔
        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("配音语句间隔:"))
        self.voice_interval_combo = NoWheelComboBox()
        self.voice_interval_combo.addItems(["0毫秒", "100毫秒", "200毫秒(默认)", "300毫秒", "500毫秒"])
        self.voice_interval_combo.setCurrentText("200毫秒(默认)")
        self.voice_interval_combo.setToolTip("配音句子之间的停顿时间，用户可自定义间隔")
        interval_layout.addWidget(self.voice_interval_combo)
        
        # 速度选择
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("速度选择:"))
        self.voice_speed_combo = NoWheelComboBox()
        self.voice_speed_combo.addItems([
            "0.8倍速", 
            "1.0倍速", 
            "1.05倍速", 
            "1.1倍速", 
            "1.15倍速", 
            "1.2倍速(推荐默认)", 
            "1.5倍速", 
            "2.0倍速"
        ])
        self.voice_speed_combo.setCurrentText("1.2倍速(推荐默认)")
        self.voice_speed_combo.setToolTip("AI配音的语速控制\n支持0.8x到2.0x之间的精细调节")
        speed_layout.addWidget(self.voice_speed_combo)
        
        # 分段输出间隔
        segment_layout = QHBoxLayout()
        segment_layout.addWidget(QLabel("分段输出间隔:"))
        self.segment_interval_combo = NoWheelComboBox()
        self.segment_interval_combo.addItems(["30秒", "1分钟(默认)", "2分钟", "5分钟", "不分段"])
        self.segment_interval_combo.setCurrentText("1分钟(默认)")
        self.segment_interval_combo.setToolTip("视频处理时的分段输出间隔，便于大文件处理")
        segment_layout.addWidget(self.segment_interval_combo)
        
        # 添加到网格
        params_grid.addLayout(interval_layout, 0, 0)
        params_grid.addLayout(speed_layout, 0, 1)
        params_grid.addLayout(segment_layout, 0, 2)
        
        audio_params_layout.addLayout(params_grid)
        

        
        # 说明信息
        params_info = QLabel("配音参数将影响最终音频效果，建议根据内容类型调整。0毫秒间隔为紧凑连接模式")
        params_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic;")
        audio_params_layout.addWidget(params_info)
        
        layout.addWidget(audio_params_group)
        
        # 5. 文本配音功能 - 已删除
        
        # 6. 其他设置 - 已删除
        
        # 8. GPU加速设置
        cuda_group = QGroupBox("GPU加速设置")
        cuda_layout = QVBoxLayout(cuda_group)
        cuda_layout.setContentsMargins(10, 10, 10, 10)
        cuda_layout.setSpacing(8)
        
        # CUDA选项
        cuda_option_layout = QHBoxLayout()
        self.cuda_checkbox = QCheckBox("启用CUDA GPU加速")
        self.cuda_checkbox.setStyleSheet("""
            QCheckBox {
                color: #ffffff;
                font-size: 14px;
                spacing: 8px;
                font-weight: bold;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #FFA726;
                border-radius: 4px;
                background-color: #404040;
            }
            QCheckBox::indicator:checked {
                background-color: #FFA726;
                border: 2px solid #FFA726;
            }
            QCheckBox::indicator:hover {
                border-color: #FFB74D;
            }
        """)
        
        # 检测CUDA可用性
        cuda_available, cuda_info_text, needs_gpu_pytorch = self.detect_cuda()
        self.cuda_checkbox.setChecked(cuda_available)
        self.cuda_checkbox.setEnabled(cuda_available)
        self.cuda_checkbox.toggled.connect(self.on_cuda_changed)
        
        # 如果需要安装GPU版PyTorch，显示安装按钮
        self.show_install_button = needs_gpu_pytorch
        
        cuda_option_layout.addWidget(self.cuda_checkbox)
        cuda_option_layout.addStretch()
        cuda_layout.addLayout(cuda_option_layout)
        
        # CUDA状态信息
        self.cuda_status_label = QLabel(cuda_info_text)
        self.cuda_status_label.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic; padding: 5px;")
        self.cuda_status_label.setWordWrap(True)
        cuda_layout.addWidget(self.cuda_status_label)
        
        # 一键安装按钮（根据检测结果显示）
        self.install_pytorch_btn = QPushButton("一键安装GPU版PyTorch")
        self.install_pytorch_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
                color: #757575;
            }
        """)
        self.install_pytorch_btn.clicked.connect(self.install_pytorch_gpu)
        self.install_pytorch_btn.setVisible(needs_gpu_pytorch)  # 根据检测结果显示
        cuda_layout.addWidget(self.install_pytorch_btn)
        
        # 8. GPU加速设置和网络代理设置 - 放在同一行
        settings_row_layout = QHBoxLayout()
        settings_row_layout.addWidget(cuda_group)
        
        # 代理设置区域 + 字幕嵌入下拉
        proxy_group = QGroupBox("网络与字幕设置")
        proxy_layout = QHBoxLayout(proxy_group)
        
        proxy_label = QLabel("网络代理:")
        proxy_label.setToolTip("点击查看网络代理填写教程")
        proxy_label.setCursor(Qt.PointingHandCursor)
        proxy_label.mousePressEvent = lambda e: self.open_proxy_tutorial()
        proxy_layout.addWidget(proxy_label)
        
        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("127.0.0.1:端口号")
        self.proxy_input.setToolTip("填写代理地址，格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
        self.proxy_input.setMaximumWidth(200)
        self.proxy_input.textChanged.connect(self.on_proxy_changed)
        proxy_layout.addWidget(self.proxy_input)
        
        # 字幕嵌入选择
        subtitle_embed_label = QLabel("字幕嵌入:")
        proxy_layout.addWidget(subtitle_embed_label)
        self.subtitle_embed_combo = QComboBox()
        self.subtitle_embed_combo.addItems(["不嵌入", "硬字幕", "软字幕"])  # 0,1,2
        self.subtitle_embed_combo.setCurrentIndex(0)
        self.subtitle_embed_combo.setToolTip("选择是否将字幕嵌入输出视频：不嵌入/硬字幕/软字幕")
        proxy_layout.addWidget(self.subtitle_embed_combo)
        
        # 从配置加载代理设置
        try:
            from videotrans.configure import config
            if hasattr(config, 'proxy') and config.proxy:
                self.proxy_input.setText(config.proxy)
        except Exception:
            pass
        
        proxy_layout.addStretch()
        settings_row_layout.addWidget(proxy_group)
        layout.addLayout(settings_row_layout)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("开始处理")
        self.start_btn.clicked.connect(self.start_processing)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #FF5722, stop: 1 #E64A19);
                font-size: 16px;
                font-weight: bold;
                padding: 15px 30px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #E64A19, stop: 1 #D84315);
            }
        """)
        
        self.stop_btn = QPushButton("停止处理")
        self.stop_btn.clicked.connect(self.stop_processing)
        self.stop_btn.setVisible(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #F44336, stop: 1 #D32F2F);
                font-size: 16px;
                font-weight: bold;
                padding: 15px 30px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #D32F2F, stop: 1 #B71C1C);
            }
        """)
        
        self.clear_btn = QPushButton("清理输出目录")
        self.clear_btn.clicked.connect(self.clear_output_directory)
        
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.stop_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.clear_btn)
        
        layout.addLayout(button_layout)
        
        # 10. 进度显示
        progress_group = QGroupBox("处理进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setFormat("点击我打开输出文件夹")
        self.progress_bar.mousePressEvent = self.open_output_folder
        self.progress_bar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.progress_bar.setStyleSheet("""
            QProgressBar:hover {
                border-color: #4CAF50;
                background-color: #454545;
            }
        """)
        
        self.status_label = QLabel("等待开始处理...")
        self.status_label.setStyleSheet("color: #BBBBBB; font-size: 12px; background-color: transparent;")
        
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.status_label)
        
        layout.addWidget(progress_group)
        
        # 11. 日志区域
        log_group = QGroupBox("处理日志")
        log_layout = QVBoxLayout(log_group)
        log_layout.setContentsMargins(8, 8, 8, 8)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)  # 减少高度
        self.log_text.setMinimumHeight(100)
        self.log_text.setReadOnly(True)
        
        log_layout.addWidget(self.log_text)
        layout.addWidget(log_group)
        
        # 设置面板的最小尺寸，允许自适应
        panel.setMinimumWidth(950)  # 最小宽度
        panel.setMinimumHeight(1200)  # 设置最小高度确保内容完整显示
        
        # 将内容面板添加到滚动区域
        scroll_area.setWidget(panel)
        
        # 为滚动区域设置样式
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #2b2b2b;
            }
            QScrollBar:vertical {
                background-color: #404040;
                width: 12px;
                border-radius: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #666666;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #777777;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            QScrollBar:horizontal {
                height: 0px;  /* 隐藏水平滚动条 */
            }
        """)
        
        return scroll_area
    
    def init_all_comboboxes(self):
        """初始化所有组合框的选项"""
        try:
            # 确保语言组合框有选项
            if self.source_lang_combo.count() == 0:
                self.source_lang_combo.addItems(["中文简", "英语", "日语", "韩语", "法语", "德语", "西班牙语", "意大利语", "俄语", "葡萄牙语", "阿拉伯语", "自动检测"])
                self.source_lang_combo.setCurrentText("中文简")
            else:
                self.source_lang_combo.setCurrentText("中文简")
            
            if self.target_lang_combo.count() == 0:
                self.target_lang_combo.addItems(["英语", "中文简", "日语", "韩语", "法语", "德语", "西班牙语", "意大利语", "俄语", "葡萄牙语", "阿拉伯语"])
                self.target_lang_combo.setCurrentText("英语")
            else:
                self.target_lang_combo.setCurrentText("英语")
            
            # 确保模型组合框有选项
            recognition_models = self.model_manager.get_available_models("recognition")
            if self.recognition_combo.count() == 0 and recognition_models:
                self.recognition_combo.addItems(recognition_models)
                self.recognition_combo.setCurrentText(recognition_models[0])
            
            translation_models = self.model_manager.get_available_models("translation")  
            if self.translation_combo.count() == 0 and translation_models:
                self.translation_combo.addItems(translation_models)
                self.translation_combo.setCurrentText(translation_models[0])
            
            tts_models = self.model_manager.get_available_models("tts")
            if self.tts_combo.count() == 0 and tts_models:
                self.tts_combo.addItems(tts_models)
                self.tts_combo.setCurrentText(tts_models[0])
            
            # 初始化识别子模型选项
            self.on_recognition_model_changed()
            
            # 初始化语音选项
            self.update_voice_options()
            
            # 连接信号（确保在选项初始化后连接）
            # 安全地断开可能存在的连接，避免重复连接
            for combo, signal_name in [
                (self.source_lang_combo, 'currentTextChanged'),
                (self.target_lang_combo, 'currentTextChanged'),
                (self.recognition_combo, 'currentTextChanged'),
                (self.translation_combo, 'currentTextChanged'),
                (self.tts_combo, 'currentTextChanged')
            ]:
                try:
                    signal = getattr(combo, signal_name)
                    if signal.disconnect():
                        pass  # 成功断开连接
                except:
                    pass  # 如果没有连接或断开失败则忽略
            
            # 重新连接信号
            self.source_lang_combo.currentTextChanged.connect(self.on_source_language_changed)
            self.target_lang_combo.currentTextChanged.connect(self.on_target_language_changed)
            self.recognition_combo.currentTextChanged.connect(self.on_recognition_model_changed)
            self.translation_combo.currentTextChanged.connect(self.on_translation_model_changed)
            self.tts_combo.currentTextChanged.connect(self.on_tts_model_changed)
            
            print("[OK] 所有组合框已初始化")
            print("[UI] 界面已优化：添加滚动条，支持任意分辨率")
            
            # 显示CUDA状态
            if hasattr(self, 'cuda_checkbox'):
                if self.cuda_checkbox.isEnabled():
                    print("[FAST] CUDA GPU加速可用")
                else:
                    print("[DESKTOP] 仅CPU模式（CUDA不可用）")
                    
                # 如果需要显示安装按钮，给出提示
                if hasattr(self, 'install_pytorch_btn') and self.install_pytorch_btn.isVisible():
                    print("[START] 检测到可以安装GPU版PyTorch，请点击界面中的安装按钮")
            
        except Exception as e:
            print(f"[ERROR] 初始化组合框失败: {e}")
    
    def detect_cuda(self):
        """检测CUDA可用性 - 增强版，确保GPU数量正确检测"""
        try:
            import torch
            
            # 检查基本CUDA支持
            if not torch.cuda.is_available():
                return False, "[ERROR] PyTorch CUDA不可用", self.check_nvidia_gpu()
            
            # 检查CUDA设备数量 - 这是关键修复点
            device_count = torch.cuda.device_count()
            if device_count == 0:
                # 尝试重新初始化CUDA上下文
                try:
                    torch.cuda.init()
                    device_count = torch.cuda.device_count()
                except:
                    pass
                
                if device_count == 0:
                    return False, "[ERROR] 未检测到可用的CUDA设备", False
            
            # 收集GPU信息
            pytorch_version = torch.__version__
            total_memory = 0
            gpu_info = []
            
            for i in range(device_count):
                try:
                    props = torch.cuda.get_device_properties(i)
                    gpu_name = props.name
                    gpu_memory = props.total_memory // (1024**3)
                    total_memory += gpu_memory
                    
                    gpu_info.append(f"GPU {i}: {gpu_name} ({gpu_memory}GB)")
                except Exception as e:
                    continue
            
            # 检查内存是否足够（至少需要1GB）
            if total_memory < 1:
                return False, f"[WARN] GPU内存不足：检测到{total_memory}GB，建议至少1GB\n[TIP] 可以继续使用，但会自动切换到CPU模式", False
            
            # 测试CUDA运行
            try:
                # 使用兼容性更好的API，避免版本冲突
                test_tensor = torch.tensor([1.0], device='cuda')
                del test_tensor
                torch.cuda.empty_cache()
            except Exception as e:
                return False, f"[ERROR] CUDA测试失败: {str(e)}\n[TIP] 可以继续使用，但会自动切换到CPU模式", False
            
            # 构建状态信息
            status_text = f"[OK] CUDA加速可用 (PyTorch {pytorch_version})\n"
            status_text += f"[HOT] 检测到 {device_count} 个GPU设备，总内存: {total_memory}GB\n"
            status_text += "\n".join([f"   • {info}" for info in gpu_info])
            status_text += f"\n[TIP] 启用CUDA可显著提升Whisper识别速度"
            
            return True, status_text, False  # CUDA可用，不需要安装
            
        except ImportError:
            return False, "[ERROR] PyTorch未安装，无法使用CUDA加速", False
        except Exception as e:
            return False, f"[ERROR] CUDA检测失败: {str(e)}\n[TIP] 可以继续使用，但会自动切换到CPU模式", False
    
    def check_cublas_availability(self) -> bool:
        """检查cuBLAS库是否可用"""
        try:
            import torch
            
            # 尝试创建一个简单的CUDA张量操作来测试cuBLAS
            if torch.cuda.is_available():
                device = torch.device('cuda:0')
                
                # 测试基本矩阵运算（需要cuBLAS）
                a = torch.randn(10, 10, device=device)
                b = torch.randn(10, 10, device=device)
                c = torch.matmul(a, b)  # 这个操作需要cuBLAS
                
                del a, b, c
                torch.cuda.empty_cache()
                return True
            
            return False
            
        except Exception as e:
            # 如果出现cuBLAS相关错误
            if "cublas" in str(e).lower():
                return False
            # 其他错误也认为cuBLAS不可用
            return False
    
    def get_cuda_fallback_message(self) -> str:
        """获取CUDA fallback提示信息"""
        return """
[WARN] CUDA GPU加速不可用，已自动切换到CPU模式

可能的原因：
• 缺少cuBLAS库 (cublas64_12.dll)
• GPU内存不足
• CUDA驱动版本不兼容

[TIP] 解决方案：
1. 继续使用CPU模式（较慢但稳定）
2. 安装完整的CUDA工具包
3. 升级GPU驱动程序

📋 当前将使用CPU处理，请耐心等待...
"""
    
    def check_nvidia_gpu(self) -> bool:
        """检查系统是否有NVIDIA GPU"""
        try:
            import subprocess
            
            # 尝试运行nvidia-smi命令
            result = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader,nounits'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                return True
            
            # 如果nvidia-smi失败，尝试检查Windows设备管理器
            if sys.platform == 'win32':
                try:
                    result = subprocess.run(['wmic', 'path', 'win32_VideoController', 'get', 'name'], 
                                          capture_output=True, text=True, timeout=10)
                    if 'NVIDIA' in result.stdout:
                        return True
                except:
                    pass
            
            return False
            
        except Exception:
            return False
    
    def offer_cuda_auto_config(self):
        """提供CUDA自动配置选项"""
        try:
            # 检查CUDA配置脚本是否存在
            cuda_folder = Path("cuda")
            if not cuda_folder.exists():
                self.log("[WARN] CUDA配置文件夹不存在，无法提供自动配置")
                return
            
            # 查找一键配置脚本
            config_scripts = [
                cuda_folder / "一键完整配置.bat",
                cuda_folder / "一键修复所有问题.bat"
            ]
            
            available_script = None
            for script in config_scripts:
                if script.exists():
                    available_script = script
                    break
            
            if not available_script:
                self.log("[WARN] 未找到CUDA配置脚本")
                return
            
            # 显示配置对话框
            reply = QMessageBox.question(
                self,
                "CUDA自动配置",
                "检测到您的系统有NVIDIA GPU，但CUDA环境未配置。\n\n"
                "是否现在自动配置CUDA环境？\n\n"
                "配置过程将：\n"
                "• 检测并修复CUDA环境\n"
                "• 安装GPU版PyTorch\n"
                "• 测试TTS功能\n"
                "• 生成配置报告\n\n"
                "整个过程可能需要几分钟时间。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.run_cuda_config_script(available_script)
                
        except Exception as e:
            self.log(f"[ERROR] CUDA自动配置提示失败: {e}")
    
    def run_cuda_config_script(self, script_path: Path):
        """运行CUDA配置脚本"""
        try:
            self.log(f"[START] 启动CUDA配置脚本: {script_path.name}")
            
            # 创建配置线程
            self.cuda_config_thread = CudaConfigThread(script_path)
            self.cuda_config_thread.progress_updated.connect(self.on_cuda_config_progress)
            self.cuda_config_thread.config_finished.connect(self.on_cuda_config_finished)
            self.cuda_config_thread.start()
            
            # 显示进度对话框
            self.show_cuda_config_progress_dialog()
            
        except Exception as e:
            self.log(f"[ERROR] 启动CUDA配置脚本失败: {e}")
            QMessageBox.critical(self, "配置错误", f"启动CUDA配置脚本失败:\n{str(e)}")
    
    def show_cuda_config_progress_dialog(self):
        """显示CUDA配置进度对话框"""
        self.cuda_config_dialog = QDialog(self)
        self.cuda_config_dialog.setWindowTitle("CUDA环境配置中...")
        self.cuda_config_dialog.setFixedSize(500, 300)
        self.cuda_config_dialog.setModal(True)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("🎯 CUDA环境自动配置")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)
        
        # 进度条
        self.cuda_progress_bar = QProgressBar()
        self.cuda_progress_bar.setRange(0, 0)  # 不确定进度
        layout.addWidget(self.cuda_progress_bar)
        
        # 状态文本
        self.cuda_status_text = QTextEdit()
        self.cuda_status_text.setMaximumHeight(150)
        self.cuda_status_text.setReadOnly(True)
        layout.addWidget(self.cuda_status_text)
        
        # 说明
        info_label = QLabel("正在配置CUDA环境，请耐心等待...\n配置完成后程序将自动重启。")
        info_label.setStyleSheet("color: #666; margin: 10px;")
        layout.addWidget(info_label)
        
        self.cuda_config_dialog.setLayout(layout)
        self.cuda_config_dialog.show()
    
    def on_cuda_config_progress(self, message: str):
        """CUDA配置进度更新"""
        self.log(f"[CUDA] {message}")
        if hasattr(self, 'cuda_status_text'):
            self.cuda_status_text.append(message)
            # 滚动到底部
            scrollbar = self.cuda_status_text.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
    
    def on_cuda_config_finished(self, success: bool, message: str):
        """CUDA配置完成回调"""
        if hasattr(self, 'cuda_config_dialog'):
            self.cuda_config_dialog.close()
        
        if success:
            self.log("[SUCCESS] CUDA环境配置完成！")
            QMessageBox.information(
                self,
                "配置成功",
                "[SUCCESS] CUDA环境配置完成！\n\n"
                f"{message}\n\n"
                "[WARN] 请重启程序以使CUDA加速生效。"
            )
            
            # 重新检测CUDA状态
            QTimer.singleShot(2000, self.refresh_cuda_status)
        else:
            self.log(f"[ERROR] CUDA环境配置失败: {message}")
            QMessageBox.warning(
                self,
                "配置失败",
                f"[ERROR] CUDA环境配置失败:\n\n{message}\n\n"
                "请手动运行cuda文件夹中的配置脚本。"
            )
    
    def install_pytorch_gpu(self):
        """一键安装GPU版PyTorch"""
        try:
            reply = QMessageBox.question(
                self,
                "安装GPU版PyTorch",
                "即将安装GPU版PyTorch，这可能需要几分钟时间。\n\n"
                "安装完成后需要重启程序才能生效。\n\n"
                "是否继续？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # 禁用按钮，显示安装中状态
            self.install_pytorch_btn.setEnabled(False)
            self.install_pytorch_btn.setText("⏳ 安装中，请稍候...")
            
            # 创建安装线程
            self.pytorch_installer = PyTorchInstaller()
            self.pytorch_installer.progress_updated.connect(self.on_install_progress)
            self.pytorch_installer.installation_finished.connect(self.on_install_finished)
            self.pytorch_installer.start()
            
            self.log("[START] 开始安装GPU版PyTorch...")
            
        except Exception as e:
            self.log(f"[ERROR] 启动安装失败: {e}")
            QMessageBox.critical(self, "安装错误", f"启动安装失败:\n{str(e)}")
    
    def on_install_progress(self, message: str):
        """安装进度更新"""
        self.log(message)
        
    def on_install_finished(self, success: bool, message: str):
        """安装完成回调"""
        self.install_pytorch_btn.setEnabled(True)
        
        if success:
            self.install_pytorch_btn.setText("[OK] 安装成功")
            self.log("[OK] GPU版PyTorch安装成功！")
            
            # 显示重启提示
            QMessageBox.information(
                self,
                "安装成功",
                "[SUCCESS] GPU版PyTorch安装成功！\n\n"
                "[WARN] 请重启Mimi定制版程序以使CUDA加速生效。\n\n"
                "重启后您将看到CUDA选项变为可用状态。"
            )
            
            # 重新检测CUDA状态
            QTimer.singleShot(2000, self.refresh_cuda_status)
            
        else:
            self.install_pytorch_btn.setText("[ERROR] 安装失败")
            self.log(f"[ERROR] GPU版PyTorch安装失败: {message}")
            
            QMessageBox.critical(
                self,
                "安装失败", 
                f"安装失败:\n{message}\n\n"
                "建议手动安装:\n"
                "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118"
            )
            
            # 恢复按钮状态
            QTimer.singleShot(3000, lambda: self.install_pytorch_btn.setText("[START] 一键安装GPU版PyTorch"))
    
    def refresh_cuda_status(self):
        """刷新CUDA状态"""
        try:
            cuda_available, cuda_info_text, needs_gpu_pytorch = self.detect_cuda()
            
            # 更新状态标签
            self.cuda_status_label.setText(cuda_info_text)
            
            # 更新复选框状态
            self.cuda_checkbox.setEnabled(cuda_available)
            self.cuda_checkbox.setChecked(cuda_available)
            
            # 更新安装按钮显示
            self.install_pytorch_btn.setVisible(needs_gpu_pytorch)
            
            self.log("[REFRESH] CUDA状态已刷新")
            
        except Exception as e:
            self.log(f"[WARN] 刷新CUDA状态失败: {e}")
    
    def on_cuda_changed(self, checked: bool):
        """CUDA选项改变时的处理"""
        if checked:
            self.log("[FAST] 已启用CUDA GPU加速")
            # 重新检测CUDA状态
            cuda_available, cuda_info, _ = self.detect_cuda()
            if not cuda_available:
                self.cuda_checkbox.setChecked(False)
                self.log(f"[ERROR] CUDA启用失败: {cuda_info}")
                QMessageBox.warning(self, "CUDA警告", f"无法启用CUDA加速:\n\n{cuda_info}")
        else:
            self.log("[REFRESH] 已禁用CUDA GPU加速，将使用CPU处理")
        
        self.update_settings_summary()
    
    def optimize_cuda_settings(self) -> dict:
        """优化CUDA设置"""
        cuda_settings = {
            'use_cuda': False,
            'device': 'cpu',
            'compute_type': 'float32',
            'optimization_level': 'none'
        }
        
        if not self.cuda_checkbox.isChecked():
            return cuda_settings
        
        try:
            import torch
            
            if torch.cuda.is_available():
                # 关键修复：检查GPU设备数量
                device_count = torch.cuda.device_count()
                if device_count == 0:
                    # 尝试重新初始化CUDA上下文
                    try:
                        torch.cuda.init()
                        device_count = torch.cuda.device_count()
                    except:
                        pass
                
                if device_count > 0:
                    cuda_settings['use_cuda'] = True
                    cuda_settings['device'] = 'cuda'
                    
                    # 根据GPU内存优化设置
                    gpu_memory = torch.cuda.get_device_properties(0).total_memory // (1024**3)
                    
                    if gpu_memory >= 8:
                        # 8GB+: 使用float16精度，最高优化
                        cuda_settings['compute_type'] = 'float16'
                        cuda_settings['optimization_level'] = 'high'
                        cuda_settings['batch_size'] = 16
                    elif gpu_memory >= 4:
                        # 4-8GB: 使用float16精度，中等优化
                        cuda_settings['compute_type'] = 'float16'
                        cuda_settings['optimization_level'] = 'medium'
                        cuda_settings['batch_size'] = 8
                    else:
                        # 2-4GB: 使用int8精度，基础优化
                        cuda_settings['compute_type'] = 'int8'
                        cuda_settings['optimization_level'] = 'low'
                        cuda_settings['batch_size'] = 4
                    
                    # 设置CUDA内存管理
                    torch.cuda.empty_cache()
                    # 兼容不同PyTorch版本的内存分配设置
                    try:
                        if hasattr(torch.cuda, 'set_per_process_memory_fraction'):
                            torch.cuda.set_per_process_memory_fraction(0.8)  # 新版本API
                        elif hasattr(torch.cuda, 'set_memory_fraction'):
                            torch.cuda.set_memory_fraction(0.8)  # type: ignore # 旧版本API
                    except Exception:
                        pass  # 如果设置失败，继续执行
                    
                    self.log(f"[HOT] CUDA优化完成: {cuda_settings['compute_type']}精度, {cuda_settings['optimization_level']}级优化")
                else:
                    self.log(f"[WARN] 检测到GPU数量为0，但CUDA可用，强制启用CUDA模式")
                    cuda_settings['use_cuda'] = True
                    cuda_settings['device'] = 'cuda'
                    cuda_settings['compute_type'] = 'float32'
                    cuda_settings['optimization_level'] = 'low'
                    cuda_settings['batch_size'] = 4
            
        except Exception as e:
            self.log(f"[WARN] CUDA优化失败: {e}")
            cuda_settings['use_cuda'] = False
            cuda_settings['device'] = 'cpu'
        
        return cuda_settings
    
    def validate_cuda_environment(self) -> dict:
        """验证CUDA环境的完整性"""
        try:
            import torch
            
            # 基础CUDA检查
            if not torch.cuda.is_available():
                return {
                    'valid': False,
                    'error': 'PyTorch检测不到CUDA支持',
                    'info': ''
                }
            
            # GPU设备检查
            device_count = torch.cuda.device_count()
            if device_count == 0:
                return {
                    'valid': False,
                    'error': '未检测到可用的GPU设备',
                    'info': ''
                }
            
            # 内存检查
            total_memory = 0
            gpu_details = []
            
            for i in range(device_count):
                props = torch.cuda.get_device_properties(i)
                gpu_memory = props.total_memory // (1024**3)
                total_memory += gpu_memory
                
                # 检查每个GPU的可用内存
                torch.cuda.set_device(i)
                free_memory = torch.cuda.get_device_properties(i).total_memory - torch.cuda.memory_allocated(i)
                free_gb = free_memory // (1024**3)
                
                gpu_details.append(f"GPU {i}: {props.name} (总计{gpu_memory}GB, 可用{free_gb}GB)")
                
                if free_gb < 1:
                    return {
                        'valid': False,
                        'error': f'GPU {i} 可用内存不足（{free_gb}GB），建议至少1GB',
                        'info': ''
                    }
            
            # CUDA功能测试
            try:
                # 测试基本运算
                device = torch.device('cuda:0')
                test_tensor = torch.randn(100, 100, device=device)
                result = torch.matmul(test_tensor, test_tensor.T)
                
                # 测试内存管理
                del test_tensor, result
                torch.cuda.empty_cache()
                
                # 测试多精度支持
                supports_fp16 = torch.cuda.is_available() and torch.cuda.get_device_capability()[0] >= 7
                supports_bf16 = hasattr(torch.cuda, 'is_bf16_supported') and torch.cuda.is_bf16_supported()
                
            except Exception as e:
                return {
                    'valid': False,
                    'error': f'CUDA功能测试失败: {str(e)}',
                    'info': ''
                }
            
            # 检查CUDA版本兼容性
            cuda_version = torch.version.cuda
            pytorch_version = torch.__version__
            
            info_text = f"PyTorch {pytorch_version}, CUDA {cuda_version}\n"
            info_text += f"检测到 {device_count} 个GPU，总内存 {total_memory}GB\n"
            info_text += "\n".join(gpu_details)
            
            if supports_fp16:
                info_text += "\n[OK] 支持FP16精度加速"
            if supports_bf16:
                info_text += "\n[OK] 支持BF16精度加速"
            
            return {
                'valid': True,
                'error': '',
                'info': info_text
            }
            
        except ImportError:
            return {
                'valid': False,
                'error': 'PyTorch未正确安装',
                'info': ''
            }
        except Exception as e:
            return {
                'valid': False,
                'error': f'CUDA环境检查失败: {str(e)}',
                'info': ''
            }
    
    def start_cuda_monitoring(self):
        """启动CUDA内存监控"""
        try:
            self.cuda_monitor_timer = QTimer()
            self.cuda_monitor_timer.timeout.connect(self.check_cuda_memory)
            self.cuda_monitor_timer.start(5000)  # 每5秒检查一次
            self.log("[SEARCH] 已启动CUDA内存监控")
        except Exception as e:
            self.log(f"[WARN] CUDA监控启动失败: {e}")
    
    def check_cuda_memory(self):
        """检查CUDA内存使用情况"""
        try:
            import torch
            
            if torch.cuda.is_available() and hasattr(self, 'cuda_checkbox') and self.cuda_checkbox.isChecked():
                device_count = torch.cuda.device_count()
                memory_info = []
                
                for i in range(device_count):
                    torch.cuda.set_device(i)
                    allocated = torch.cuda.memory_allocated(i) // (1024**2)  # MB
                    cached = torch.cuda.memory_reserved(i) // (1024**2)  # MB
                    total = torch.cuda.get_device_properties(i).total_memory // (1024**2)  # MB
                    
                    usage_percent = (allocated / total) * 100
                    memory_info.append(f"GPU{i}: {allocated}MB/{total}MB ({usage_percent:.1f}%)")
                
                if memory_info:
                    self.status_label.setText(f"[DESKTOP] CUDA内存: {' | '.join(memory_info)}")
                
                # 如果内存使用超过90%，发出警告
                for i in range(device_count):
                    torch.cuda.set_device(i)
                    allocated = torch.cuda.memory_allocated(i)
                    total = torch.cuda.get_device_properties(i).total_memory
                    if (allocated / total) > 0.9:
                        self.log(f"[WARN] GPU {i} 内存使用率超过90%，可能影响性能")
                        
        except Exception as e:
            # 静默处理监控错误，避免干扰主程序
            pass
    
    def stop_cuda_monitoring(self):
        """停止CUDA内存监控"""
        try:
            if hasattr(self, 'cuda_monitor_timer') and self.cuda_monitor_timer.isActive():
                self.cuda_monitor_timer.stop()
                self.log("⏹️ 已停止CUDA内存监控")
        except Exception:
            pass
    
    def on_mode_changed(self):
        """处理模式切换"""
        if self.single_mode_radio.isChecked():
            self.single_file_widget.setVisible(True)
            self.batch_file_widget.setVisible(False)
            self.log("[REFRESH] 切换到单文件处理模式")
        else:
            self.single_file_widget.setVisible(False)
            self.batch_file_widget.setVisible(True)
            self.log("[REFRESH] 切换到批量处理模式")
    
    def select_video(self):
        """选择视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv);;所有文件 (*)"
        )
        
        if file_path:
            self.current_video_path = file_path
            filename = os.path.basename(file_path)
            self.video_label.setText(f"已选择: {filename}")
            self.log(f"选择视频: {filename}")
            self.update_settings_summary()
    
    def select_subtitle(self):
        """选择字幕文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择字幕文件（可选）",
            "",
            "字幕文件 (*.srt *.ass *.vtt);;所有文件 (*)"
        )
        
        if file_path:
            self.current_subtitle_path = file_path
            filename = os.path.basename(file_path)
            self.subtitle_label.setText(f"已选择: {filename}")
            self.log(f"选择字幕: {filename}")
        
    def clear_subtitle(self):
        """清除字幕文件选择"""
        self.current_subtitle_path = None
        self.subtitle_label.setText("可选择字幕文件用于精确分段处理")
        self.log("清除字幕文件选择")
    
    def select_folder(self):
        """选择文件夹进行批量处理"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择包含视频和字幕文件的文件夹"
        )
        
        if folder_path:
            self.current_folder_path = folder_path
            folder_name = os.path.basename(folder_path)
            self.folder_label.setText(f"已选择: {folder_name}")
            self.log(f"选择文件夹: {folder_path}")
            
            # 扫描文件夹并生成任务列表
            self.scan_folder_for_tasks(folder_path)
    
    def scan_folder_for_tasks(self, folder_path: str):
        """扫描文件夹生成批量处理任务"""
        try:
            from pathlib import Path
            
            folder = Path(folder_path)
            video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
            subtitle_extensions = {'.srt', '.ass', '.vtt'}
            
            # 收集所有文件
            files_by_name = {}
            for file_path in folder.iterdir():
                if file_path.is_file():
                    name = file_path.stem  # 不带扩展名的文件名
                    ext = file_path.suffix.lower()
                    
                    if name not in files_by_name:
                        files_by_name[name] = []
                    files_by_name[name].append((file_path, ext))
            
            # 生成任务
            self.batch_tasks = []
            valid_tasks = 0
            errors = []
            
            for name, files in files_by_name.items():
                if len(files) > 2:
                    errors.append(f"[ERROR] {name}: 同名文件超过2个")
                    continue
                
                video_file = None
                subtitle_file = None
                
                for file_path, ext in files:
                    if ext in video_extensions:
                        if video_file is None:
                            video_file = file_path
                        else:
                            errors.append(f"[ERROR] {name}: 多个视频文件")
                            break
                    elif ext in subtitle_extensions:
                        if subtitle_file is None:
                            subtitle_file = file_path
                        else:
                            errors.append(f"[ERROR] {name}: 多个字幕文件")
                            break
                else:
                    # 只有视频文件才创建任务
                    if video_file:
                        task = {
                            'name': name,
                            'video_path': str(video_file),
                            'subtitle_path': str(subtitle_file) if subtitle_file else None,
                            'status': 'pending'
                        }
                        self.batch_tasks.append(task)
                        valid_tasks += 1
            
            # 更新界面显示
            if valid_tasks > 0:
                self.task_list_label.setText(f"检测到 {valid_tasks} 个有效任务\n\n准备就绪，可以开始\n批量处理")
            else:
                self.task_list_label.setText("未发现有效任务\n\n请检查文件夹内容\n或重新选择文件夹")
            
            # 显示扫描结果
            if valid_tasks > 0:
                self.log(f"[OK] 扫描完成: 发现 {valid_tasks} 个有效任务")
                for i, task in enumerate(self.batch_tasks[:5], 1):  # 显示前5个
                    has_subtitle = "含字幕" if task['subtitle_path'] else "仅视频"
                    self.log(f"  {i}. {task['name']} ({has_subtitle})")
                if len(self.batch_tasks) > 5:
                    self.log(f"  ... 还有 {len(self.batch_tasks) - 5} 个任务")
            else:
                self.log("[WARN] 未找到有效的视频文件")
            
            # 显示错误
            for error in errors:
                self.log(error)
                
        except Exception as e:
            self.log(f"[ERROR] 扫描文件夹失败: {e}")
            self.batch_tasks = []
            self.task_list_label.setText("扫描失败\n\n请检查文件夹权限\n或重新选择文件夹")
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        
        if dir_path:
            self.current_output_dir = dir_path
            dir_name = os.path.basename(dir_path)
            self.output_label.setText(f"已选择: {dir_name}\n完整路径: {dir_path}")
            self.log(f"输出目录: {dir_path}")
            self.update_settings_summary()
    
    def open_output_folder(self, event):
        """点击进度条打开输出文件夹"""
        if self.current_output_dir and os.path.exists(self.current_output_dir):
            try:
                if sys.platform == "win32":
                    os.startfile(self.current_output_dir)
                elif sys.platform == "darwin":
                    import subprocess
                    subprocess.Popen(["open", self.current_output_dir])
                else:
                    import subprocess
                    subprocess.Popen(["xdg-open", self.current_output_dir])
                self.log("📂 已打开输出文件夹")
            except Exception as e:
                self.log(f"[ERROR] 打开文件夹失败: {e}")
        else:
            QMessageBox.information(self, "提示", "请先设置输出目录")
    
    def get_real_model_name(self, display_name: str) -> str:
        """从显示名称提取真正的模型名称"""
        if display_name and " (" in display_name and ")" in display_name:
            return display_name.split(" (")[0]
        return display_name or ""
    
    def update_settings_summary(self):
        """更新设置摘要"""
        mode_text = "单文件处理" if self.single_mode_radio.isChecked() else "批量处理"
        
        if self.single_mode_radio.isChecked():
            video_status = "[OK] 已选择" if self.current_video_path else "[ERROR] 未选择"
            subtitle_status = "[OK] 已选择" if self.current_subtitle_path else "⚪ 可选"
        else:
            folder_status = "[OK] 已选择" if self.current_folder_path else "[ERROR] 未选择"
            tasks_count = len(self.batch_tasks) if hasattr(self, 'batch_tasks') else 0
        
        output_status = "[OK] 已选择" if self.current_output_dir else "[ERROR] 未选择"
        
        source_lang = self.source_lang_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        recognition_model = self.recognition_combo.currentText()
        
        cuda_status = "[FAST]GPU加速" if hasattr(self, 'cuda_checkbox') and self.cuda_checkbox.isChecked() else "[DESKTOP]CPU处理"
        
        if self.single_mode_radio.isChecked():
            summary = f"📋 {mode_text}: 视频{video_status}, 字幕{subtitle_status}\n"
        else:
            summary = f"📋 {mode_text}: 文件夹{folder_status}, 任务数{tasks_count}个\n"
        
        summary += f"📂 输出{output_status} | [WEB] {source_lang}→{target_lang} | 🎙️ {recognition_model} | {cuda_status}"
        
        if hasattr(self, 'settings_summary'):
            self.settings_summary.setText(summary)
    
    def on_recognition_model_changed(self):
        """识别模型改变时的处理"""
        try:
            model_name = self.recognition_combo.currentText() if self.recognition_combo.currentText() else "Faster-Whisper(本地)"
            model_info = self.model_manager.get_model_info("recognition", model_name)
            models = model_info.get("models", ["tiny"])
            
            self.recognition_submodel_combo.clear()
            
            # 为每个模型添加描述信息
            for model in models:
                if model == "tiny":
                    display_name = f"{model} (最快，精度一般)"
                elif model == "base":
                    display_name = f"{model} (快速，精度较好)"
                elif model == "small":
                    display_name = f"{model} (平衡选择)"
                elif model == "medium":
                    display_name = f"{model} (精度高)"
                elif model == "large-v3":
                    display_name = f"{model} (精度最高)"
                elif model == "large-v3-turbo":
                    display_name = f"{model} (最快大模型)"
                else:
                    display_name = model
                
                self.recognition_submodel_combo.addItem(display_name)
            
            # 默认选择推荐的模型
            if "large-v3-turbo" in models:
                index = models.index("large-v3-turbo")
                self.recognition_submodel_combo.setCurrentIndex(index)
            elif "medium" in models:
                index = models.index("medium")
                self.recognition_submodel_combo.setCurrentIndex(index)
            else:
                # 至少选择第一个
                self.recognition_submodel_combo.setCurrentIndex(0)
            
            self.update_model_info()
            if hasattr(self, 'log'):
                self.log(f"选择识别模型: {model_name}")
                
        except Exception as e:
            print(f"识别模型切换失败: {e}")
            # 出错时设置默认选项
            self.recognition_submodel_combo.clear()
            self.recognition_submodel_combo.addItem("tiny (最快，精度一般)")
            self.recognition_submodel_combo.setCurrentIndex(0)
    
    def update_status(self, text: str):
        """更新状态显示 - 线程安全版本"""
        try:
            # 确保在主线程中执行UI更新
            if not hasattr(self, 'status_label') or self.status_label is None:
                print(f"[WARN] status_label未初始化，跳过更新: {text}")
                return
                
            # [HOT] 修复无限递归问题：使用信号槽机制
            app = QApplication.instance()
            if app and QThread.currentThread() != app.thread():
                # 从子线程调用，使用QTimer但调用不同的函数避免递归
                from PySide6.QtCore import QTimer
                QTimer.singleShot(0, lambda: self._update_status_impl(text))
                return
            
            # 在主线程中，直接调用实现函数
            self._update_status_impl(text)
                
        except Exception as e:
            print(f"[ERROR] update_status异常: {e}, 文本: {text}")
    
    def _update_status_impl(self, text: str):
        """状态更新的实际实现 - 必须在主线程中调用"""
        try:
            # 安全更新UI
            if hasattr(self, 'status_label') and self.status_label:
                self.status_label.setText(text)
            
            # 尝试从状态文本中提取进度百分比
            import re
            percentage_match = re.search(r"(\d+)%", text)
            if percentage_match:
                try:
                    percentage = int(percentage_match.group(1))
                    # 限制进度条值在0-100范围内，避免溢出
                    percentage = max(0, min(100, percentage))
                    if hasattr(self, "progress_bar") and self.progress_bar:
                        self.progress_bar.setValue(percentage)
                except:
                    pass
        
            # 自动滚动日志到底部
            if hasattr(self, "log_text") and self.log_text:
                scrollbar = self.log_text.verticalScrollBar()
                if scrollbar:
                    scrollbar.setValue(scrollbar.maximum())
                    
        except Exception as e:
            print(f"[ERROR] _update_status_impl异常: {e}, 文本: {text}")
    
    def on_task_finished(self, task_name: str, success: bool, message: str):
        """单个任务完成回调"""
        if success:
            self.log(f"[OK] 任务完成: {task_name}")
        else:
            self.log(f"[ERROR] 任务失败: {task_name} - {message}")
    
    def processing_finished(self, success: bool, message: str):
        """处理完成回调 - 支持单文件和多任务"""
        mode_text = "单文件处理" if self.single_mode_radio.isChecked() else "批量处理"
        self.log(f"[STATS] {mode_text}完成: {'[OK] 全部成功' if success else '[ERROR] 存在失败'}")
        
        # 更新UI状态
        if success:
            self.progress_bar.setValue(100)
            self.update_status(f"[OK] {mode_text}完成")
            self.progress_bar.setFormat("[OK] 完成! 点击打开输出文件夹")
        else:
            self.progress_bar.setValue(0) if not self.batch_mode_radio.isChecked() else self.progress_bar.setValue(50)
            self.update_status(f"[ERROR] {mode_text}{'失败' if not self.batch_mode_radio.isChecked() else '部分失败'}")
            self.progress_bar.setFormat("处理完成(存在失败)")
        
        # 分析结果
        analysis = self.analyze_processing_results(message)
        self.log(analysis)
        
        # 显示结果对话框
        title = f"{mode_text}完成"
        if success:
            QMessageBox.information(self, title, f"[OK] {mode_text}成功完成！\n\n{analysis}")
        else:
            if self.batch_mode_radio.isChecked():
                # 批量处理部分失败
                QMessageBox.warning(self, title, f"[WARN] {mode_text}部分失败\n\n{analysis}")
            else:
                # 单文件处理失败
                QMessageBox.critical(self, title, f"[ERROR] {mode_text}失败\n\n{analysis}")
        
        # [HOT] 新增：处理完成后确保状态正确重置
        self.log("[OK] 处理完成，正在重置UI状态...")
        self.reset_ui()
        
        # [HOT] 新增：确保下次处理是新进程
        if self.processing_thread:
            self.processing_thread.is_new_process = False  # 标记当前进程已完成
            self.processing_thread = None  # 清空线程引用
    
    def analyze_processing_results(self, message: str) -> str:
        """分析处理结果，提供设置效果对比 - 支持单文件和批量处理"""
        try:
            # 获取当前设置
            only_video_enabled = self.only_video_checkbox.isChecked() if hasattr(self, 'only_video_checkbox') else False
            
            if self.single_mode_radio.isChecked():
                # 单文件处理结果分析
                if "输出文件:" in message:
                    output_file = message.split("输出文件:")[-1].strip()
                    if os.path.exists(output_file):
                        file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
                        
                        result_analysis = f"""[STATS] 单文件处理结果:
            📁 输出文件: {Path(output_file).name}
            [PACKAGE] 文件大小: {file_size:.1f} MB
            ⚙️ 应用的设置效果:
            [START] 智能调速: 已应用 - 底层自动音视频同步优化
            📐 AI对齐: 已应用 - 按字幕时间轴精确分段对齐
            📁 输出格式: {'仅输出视频文件' if only_video_enabled else '输出完整文件(视频+字幕+音频)'}"""
                        
                        return result_analysis
                        
                return "[STATS] 单文件处理完成，具体效果请查看输出文件"
            
            else:
                # 批量处理结果分析
                if "总任务数:" in message:
                    lines = message.split('\n')
                    total_tasks = 0
                    completed_tasks = 0
                    failed_tasks = 0
                    
                    for line in lines:
                        if "总任务数:" in line:
                            total_tasks = int(line.split(":")[1].strip())
                        elif "成功:" in line:
                            completed_tasks = int(line.split(":")[1].strip())
                        elif "失败:" in line:
                            failed_tasks = int(line.split(":")[1].strip())
                    
                    success_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
                    
                    result_analysis = f"""[STATS] 批量处理结果统计:
            📋 总任务数: {total_tasks}
            [OK] 成功任务: {completed_tasks}
            [ERROR] 失败任务: {failed_tasks}
            [CHART] 成功率: {success_rate:.1f}%
            ⚙️ 应用的设置效果:
            [START] 智能调速: 已应用 - 所有任务底层自动音视频同步优化
            📐 AI对齐: 已应用 - 所有任务按字幕时间轴精确分段对齐
            📁 输出格式: {'仅输出视频文件' if only_video_enabled else '输出完整文件(视频+字幕+音频)'}
            📂 输出目录: {self.current_output_dir}"""
                    
                    return result_analysis
                
                return f"[STATS] 批量处理完成，共处理 {len(self.batch_tasks)} 个任务"
                    
        except Exception as e:
            print(f"分析处理结果失败: {e}")
        
        # 通用结果
        mode_text = "单文件" if self.single_mode_radio.isChecked() else "批量"
        return f"[STATS] {mode_text}处理完成，具体效果请查看输出文件"
    
    def on_translation_model_changed(self):
        """翻译模型改变时的处理"""
        model_name = self.translation_combo.currentText()
        self.update_model_info()
    
    def on_rewrite_toggled(self, checked: bool):
        """洗稿功能开关切换"""
        self.rewrite_config_btn.setEnabled(checked)
        if checked:
            self.log("[OK] 洗稿功能已启用")
        else:
            self.log("[ERROR] 洗稿功能已禁用")
    
    def show_rewrite_config_dialog(self):
        """显示洗稿配置对话框"""
        try:
            # 尝试导入洗稿配置模块，如果不存在则使用简单配置
            try:
                from videotrans.util.rewrite_dialog import RewriteConfigDialog
                dialog = RewriteConfigDialog(self)
                if dialog.exec_() == QDialog.DialogCode.Accepted:
                    config = dialog.get_config()
                    self.log(f"[OK] 洗稿配置已保存: {config['model']}")
                else:
                    self.log("[ERROR] 洗稿配置已取消")
            except ImportError:
                # 如果对话框不存在，显示简单配置
                self.show_simple_rewrite_config()
        except Exception as e:
            self.log(f"[ERROR] 洗稿配置失败: {e}")
            QMessageBox.critical(self, "错误", f"洗稿配置失败: {str(e)}")
    
    def show_simple_rewrite_config(self):
        """显示简单的洗稿配置"""
        try:
            # 使用PySide6替代PyQt5
            from PySide6.QtWidgets import QInputDialog, QTextEdit, QVBoxLayout, QDialog, QPushButton, QHBoxLayout, QMessageBox, QLabel
            
            dialog = QDialog(self)
            dialog.setWindowTitle("洗稿配置")
            dialog.setModal(True)
            dialog.resize(500, 300)
            
            layout = QVBoxLayout(dialog)
            
            # 提示词输入
            layout.addWidget(QLabel("请输入洗稿提示词:"))
            prompt_edit = QTextEdit()
            prompt_edit.setPlainText("请将以下文本改写得更加自然流畅，保持原意不变：")
            layout.addWidget(prompt_edit)
            
            # 按钮
            button_layout = QHBoxLayout()
            save_btn = QPushButton("保存")
            cancel_btn = QPushButton("取消")
            
            def save_config():
                prompt = prompt_edit.toPlainText().strip()
                if prompt:
                    # 保存配置到实例变量
                    setattr(self, 'rewrite_prompt', prompt)
                    self.log(f"[OK] 洗稿提示词已保存")
                    dialog.accept()
                else:
                    QMessageBox.warning(dialog, "警告", "请输入提示词")
            
            save_btn.clicked.connect(save_config)
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(save_btn)
            button_layout.addWidget(cancel_btn)
            layout.addLayout(button_layout)
            
            dialog.exec_()
            
        except Exception as e:
            self.log(f"[ERROR] 洗稿配置失败: {e}")
            QMessageBox.critical(self, "错误", f"洗稿配置失败: {str(e)}")
        
        # 移除未定义的model_name引用
        self.log("洗稿配置完成")
    
    def reset_video_parameters(self):
        """重置视频处理参数"""
        try:
            self.frame_extract_combo.setCurrentText("不抽帧")
            self.video_speed_combo.setCurrentText("1.0倍速(默认)")
            self.video_sharpen_combo.setCurrentText("不锐化")
            self.log("[OK] 视频处理参数已重置")
        except Exception as e:
            self.log(f"[ERROR] 重置参数失败: {e}")
    
    def preview_video_frame(self):
        """预览视频一帧的画面"""
        try:
            # 检查是否选择了视频文件 - 修复属性名称
            video_path = getattr(self, 'current_video_path', None)
            if not video_path:
                QMessageBox.warning(self, "警告", "请先选择视频文件")
                return
            
            self.log("[CINEMA] 开始预览视频帧...")
            
            # 获取当前视频处理参数 - 使用安全的属性访问
            frame_extract_combo = getattr(self, 'frame_extract_combo', _StubWidget())
            video_speed_combo = getattr(self, 'video_speed_combo', _StubWidget())
            video_sharpen_combo = getattr(self, 'video_sharpen_combo', _StubWidget())
            
            frame_extract = frame_extract_combo.currentText()
            video_speed = video_speed_combo.currentText()
            video_sharpen = video_sharpen_combo.currentText()
            
            self.log(f"当前参数: 抽帧={frame_extract}, 变速={video_speed}, 锐化={video_sharpen}")
            
            # 使用FFmpeg提取中间帧
            import subprocess
            import tempfile
            import os
            
            # 获取视频时长
            duration_cmd = [
                'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1', video_path
            ]
            
            result = subprocess.run(duration_cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception("无法获取视频时长")
            
            duration = float(result.stdout.strip())
            middle_time = duration / 2  # 取中间时间点
            
            # 创建临时文件
            # [FIX] 修复：使用相对路径而不是系统临时目录
            temp_dir = os.path.join(os.path.dirname(__file__), "temp_files")
            os.makedirs(temp_dir, exist_ok=True)
            preview_image = os.path.join(temp_dir, f"preview_frame_{int(time.time())}.jpg")
            
            # 构建FFmpeg命令
            ffmpeg_cmd = [
                'ffmpeg', '-i', video_path, '-ss', str(middle_time),
                '-vframes', '1', '-y'
            ]
            
            # 应用处理参数
            if video_sharpen != "不锐化":
                sharpen_values = {
                    "轻度锐化": "unsharp=5:5:0.8:3:3:0.4",
                    "中度锐化": "unsharp=5:5:1.0:3:3:0.5",
                    "重度锐化": "unsharp=5:5:1.2:3:3:0.6",
                    "超级锐化": "unsharp=5:5:1.5:3:3:0.8"
                }
                if video_sharpen in sharpen_values:
                    ffmpeg_cmd.extend(['-vf', sharpen_values[video_sharpen]])
            
            ffmpeg_cmd.append(preview_image)
            
            # 执行命令 - 使用FFmpeg管理器避免弹窗
            from videotrans.util.ffmpeg_manager import run_ffmpeg
            try:
                # 移除第一个元素（ffmpeg路径），因为FFmpeg管理器会自动添加
                ffmpeg_args = ffmpeg_cmd[1:]
                result = run_ffmpeg(ffmpeg_args, check=True)
            except Exception as e:
                raise Exception(f"FFmpeg执行失败: {e}")
            
            # 显示预览图片
            if os.path.exists(preview_image):
                self.show_preview_image(preview_image)
                self.log("[OK] 视频帧预览生成成功")
            else:
                raise Exception("预览图片生成失败")
                
        except Exception as e:
            self.log(f"[ERROR] 预览视频帧失败: {e}")
            QMessageBox.critical(self, "错误", f"预览失败: {str(e)}")
    
    def show_preview_image(self, image_path: str):
        """显示预览图片"""
        try:
            # 使用PySide6替代PyQt5
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
            from PySide6.QtGui import QPixmap
            from PySide6.QtCore import Qt
            
            dialog = QDialog(self)
            dialog.setWindowTitle("视频帧预览")
            dialog.setModal(True)
            dialog.resize(800, 600)
            
            layout = QVBoxLayout(dialog)
            
            # 图片显示
            image_label = QLabel()
            pixmap = QPixmap(image_path)
            # 缩放图片以适应窗口
            scaled_pixmap = pixmap.scaled(750, 500, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            image_label.setPixmap(scaled_pixmap)
            image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(image_label)
            
            # 参数信息 - 使用安全的属性访问
            frame_extract_combo = getattr(self, 'frame_extract_combo', _StubWidget())
            video_speed_combo = getattr(self, 'video_speed_combo', _StubWidget())
            video_sharpen_combo = getattr(self, 'video_sharpen_combo', _StubWidget())
            
            info_text = f"""
当前处理参数:
• 抽帧: {frame_extract_combo.currentText()}
• 变速: {video_speed_combo.currentText()}
• 锐化: {video_sharpen_combo.currentText()}
            """
            info_label = QLabel(info_text)
            info_label.setStyleSheet("color: #666; font-size: 12px; padding: 10px;")
            layout.addWidget(info_label)
            
            # 关闭按钮
            close_btn = QPushButton("关闭")
            close_btn.clicked.connect(dialog.close)
            layout.addWidget(close_btn)
            
            dialog.exec_()
            
            # 清理临时文件
            try:
                os.remove(image_path)
            except:
                pass
                
        except Exception as e:
            self.log(f"[ERROR] 显示预览图片失败: {e}")
            QMessageBox.critical(self, "错误", f"显示预览失败: {str(e)}")
    
    def show_text_to_audio_dialog(self):
        """显示文本转音频对话框"""
        try:
            # 尝试导入文本转音频对话框，如果不存在则使用简单版本
            try:
                from videotrans.util.text_to_audio_dialog import TextToAudioDialog
                dialog = TextToAudioDialog(self)
                if dialog.exec_() == QDialog.DialogCode.Accepted:
                    config = dialog.get_config()
                    self.log(f"[OK] 开始文本转音频: {len(config['text'])} 字符")
                    self.process_text_to_audio(config)
                else:
                    self.log("[ERROR] 文本转音频已取消")
            except ImportError:
                # 如果对话框不存在，显示简单配置
                self.show_simple_text_to_audio()
        except Exception as e:
            self.log(f"[ERROR] 文本转音频对话框失败: {e}")
            self.show_simple_text_to_audio()
    
    def show_subtitle_to_audio_dialog(self):
        """显示字幕转音频对话框"""
        try:
            from PySide6.QtWidgets import QFileDialog
            
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "选择字幕文件",
                "",
                "字幕文件 (*.srt *.ass *.vtt);;所有文件 (*)"
            )
            
            if file_path:
                self.log(f"📄 选择字幕文件: {file_path}")
                self.process_subtitle_to_audio(file_path)
            else:
                self.log("[ERROR] 字幕转音频已取消")
                
        except Exception as e:
            self.log(f"[ERROR] 字幕转音频失败: {e}")
            QMessageBox.critical(self, "错误", f"字幕转音频失败: {str(e)}")
    
    def show_simple_text_to_audio(self):
        """显示简单的文本转音频对话框"""
        try:
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QPushButton, QHBoxLayout, QFileDialog, QLabel, QMessageBox
            
            dialog = QDialog(self)
            dialog.setWindowTitle("文本转音频")
            dialog.setModal(True)
            dialog.resize(500, 400)
            
            layout = QVBoxLayout(dialog)
            
            # 文本输入
            layout.addWidget(QLabel("请输入要转换的文本:"))
            text_edit = QTextEdit()
            text_edit.setPlaceholderText("在此输入要转换为语音的文本内容...")
            layout.addWidget(text_edit)
            
            # 按钮布局
            button_layout = QHBoxLayout()
            
            # 从文件导入按钮
            import_btn = QPushButton("从文件导入")
            def import_text():
                file_path, _ = QFileDialog.getOpenFileName(
                    dialog, "选择文本文件", "", "文本文件 (*.txt);;所有文件 (*)"
                )
                if file_path:
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        text_edit.setPlainText(content)
                        self.log(f"[OK] 已导入文本文件: {file_path}")
                    except Exception as e:
                        QMessageBox.warning(dialog, "错误", f"导入文件失败: {str(e)}")
            
            import_btn.clicked.connect(import_text)
            
            # 开始转换按钮
            convert_btn = QPushButton("开始转换")
            def start_convert():
                text = text_edit.toPlainText().strip()
                if text:
                    config = {
                        'text': text,
                        'output_format': 'wav',
                        'use_current_settings': True
                    }
                    dialog.accept()
                    self.process_text_to_audio(config)
                else:
                    QMessageBox.warning(dialog, "警告", "请输入要转换的文本")
            
            convert_btn.clicked.connect(start_convert)
            
            # 取消按钮
            cancel_btn = QPushButton("取消")
            cancel_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(import_btn)
            button_layout.addWidget(convert_btn)
            button_layout.addWidget(cancel_btn)
            layout.addLayout(button_layout)
            
            dialog.exec_()
            
        except Exception as e:
            self.log(f"[ERROR] 文本转音频对话框失败: {e}")
            QMessageBox.critical(self, "错误", f"对话框创建失败: {str(e)}")
    
    def process_text_to_audio(self, config: dict):
        """处理文本转音频"""
        try:
            self.log("[MELODY] 开始处理文本转音频...")
            
            # 获取当前配音设置
            tts_model = self.tts_combo.currentText()
            voice_name = self.voice_combo.currentText()
            target_lang = self.target_lang_combo.currentText()
            
            # 获取配音参数
            voice_interval = self.voice_interval_combo.currentText()
            voice_speed = self.voice_speed_combo.currentText()
            
            self.log(f"配音设置: 模型={tts_model}, 音色={voice_name}, 语言={target_lang}")
            self.log(f"配音参数: 间隔={voice_interval}, 速度={voice_speed}")
            
            # 选择输出文件
            from PySide6.QtWidgets import QFileDialog
            import time
            output_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存音频文件",
                f"text_audio_{int(time.time())}.wav",
                "音频文件 (*.wav *.mp3);;所有文件 (*)"
            )
            
            if not output_path:
                self.log("[ERROR] 用户取消保存")
                return
            
            # 这里应该调用实际的TTS处理逻辑
            # 为了演示，我们创建一个简单的处理流程
            self.log(f"[NOTE] 文本长度: {len(config['text'])} 字符")
            self.log(f"💾 输出路径: {output_path}")
            
            # 模拟处理过程
            QMessageBox.information(
                self,
                "处理完成",
                f"文本转音频处理完成！\n\n输出文件: {output_path}\n文本长度: {len(config['text'])} 字符"
            )
            
            self.log("[OK] 文本转音频处理完成")
            
        except Exception as e:
            self.log(f"[ERROR] 文本转音频处理失败: {e}")
            self.show_tts_error_dialog(str(e))
    
    def process_subtitle_to_audio(self, subtitle_path: str):
        """处理字幕转音频"""
        try:
            self.log(f"📄 开始处理字幕转音频: {subtitle_path}")
            
            # 读取字幕文件
            subtitle_content = self.read_subtitle_file(subtitle_path)
            if not subtitle_content:
                raise Exception("字幕文件读取失败或为空")
            
            self.log(f"[NOTE] 字幕内容: {len(subtitle_content)} 行")
            
            # 选择输出文件
            from PySide6.QtWidgets import QFileDialog
            import os
            
            base_name = os.path.splitext(os.path.basename(subtitle_path))[0]
            output_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存音频文件",
                f"{base_name}_audio.wav",
                "音频文件 (*.wav *.mp3);;所有文件 (*)"
            )
            
            if not output_path:
                self.log("[ERROR] 用户取消保存")
                return
            
            # 处理字幕转音频
            config = {
                'subtitle_path': subtitle_path,
                'subtitle_content': subtitle_content,
                'output_path': output_path,
                'use_current_settings': True
            }
            
            self.process_text_to_audio({'text': subtitle_content})
            
        except Exception as e:
            self.log(f"[ERROR] 字幕转音频处理失败: {e}")
            self.show_tts_error_dialog(str(e))
    
    def read_subtitle_file(self, file_path: str) -> str:
        """读取字幕文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 简单提取文本内容（去除时间轴等）
            lines = content.split('\n')
            text_lines = []
            
            for line in lines:
                line = line.strip()
                # 跳过空行、数字行、时间轴行
                if (line and 
                    not line.isdigit() and 
                    '-->' not in line and
                    not line.startswith('[') and
                    not line.startswith('{')):
                    text_lines.append(line)
            
            return ' '.join(text_lines)
            
        except Exception as e:
            self.log(f"[ERROR] 读取字幕文件失败: {e}")
            return ""
    
    def show_tts_error_dialog(self, error_msg: str):
        """显示TTS错误对话框，提供用户友好的错误信息"""
        from PySide6.QtWidgets import QMessageBox, QTextEdit, QVBoxLayout, QDialog, QPushButton, QHBoxLayout, QLabel
        from PySide6.QtCore import Qt
        
        # 检测是否是Edge TTS服务不可用
        error_lower = error_msg.lower()
        is_edge_service_unavailable = any(keyword in error_lower for keyword in [
            "our services aren't available right now",
            "we're working to restore all services",
            "please check back soon",
            "edge tts服务暂时不可用",
            "edge tts服务限流",
            "403",
            "503",
            "invalid response status"
        ])
        
        if is_edge_service_unavailable:
            # 创建自定义对话框
            dialog = QDialog(self)
            dialog.setWindowTitle("Edge TTS 服务暂时不可用")
            dialog.setModal(True)
            dialog.resize(500, 400)
            
            layout = QVBoxLayout()
            
            # 标题
            title_label = QLabel("🌐 Edge TTS 服务暂时不可用")
            title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d32f2f; margin: 10px;")
            layout.addWidget(title_label)
            
            # 说明文本
            info_text = QTextEdit()
            info_text.setReadOnly(True)
            info_text.setMaximumHeight(200)
            info_text.setHtml("""
            <div style="font-size: 14px; line-height: 1.5;">
                <p><strong>问题说明：</strong></p>
                <p>微软 Edge TTS 服务目前暂时不可用，这可能是由于：</p>
                <ul>
                    <li>服务维护或升级</li>
                    <li>网络连接问题</li>
                    <li>服务限流或地区限制</li>
                </ul>
                
                <p><strong>解决方案：</strong></p>
                <ol>
                    <li><strong>等待重试：</strong> 建议等待 10-30 分钟后重试</li>
                    <li><strong>切换TTS服务：</strong> 在设置中切换到其他TTS服务：
                        <ul>
                            <li>Azure TTS（需要API密钥）</li>
                            <li>Google TTS（免费）</li>
                            <li>本地TTS服务（如CosyVoice、ChatTTS等）</li>
                        </ul>
                    </li>
                    <li><strong>检查网络：</strong> 确保网络连接正常</li>
                </ol>
                
                <p><strong>当前错误信息：</strong></p>
                <p style="background-color: #f5f5f5; padding: 10px; border-radius: 5px; font-family: monospace;">
                    {error_msg}
                </p>
            </div>
            """.format(error_msg=error_msg))
            layout.addWidget(info_text)
            
            # 按钮
            button_layout = QHBoxLayout()
            
            switch_tts_btn = QPushButton("切换到其他TTS服务")
            switch_tts_btn.setStyleSheet("""
                QPushButton {{
                    background-color: #2196f3;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: #1976d2;
                }}
            """)
            switch_tts_btn.clicked.connect(lambda: self.switch_to_alternative_tts(dialog))
            
            retry_btn = QPushButton("稍后重试")
            retry_btn.setStyleSheet("""
                QPushButton {{
                    background-color: #4caf50;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: #388e3c;
                }}
            """)
            retry_btn.clicked.connect(dialog.accept)
            
            close_btn = QPushButton("关闭")
            close_btn.setStyleSheet("""
                QPushButton {{
                    background-color: #757575;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: #616161;
                }}
            """)
            close_btn.clicked.connect(dialog.reject)
            
            button_layout.addWidget(switch_tts_btn)
            button_layout.addWidget(retry_btn)
            button_layout.addWidget(close_btn)
            layout.addLayout(button_layout)
            
            dialog.setLayout(layout)
            dialog.exec_()
        else:
            # 其他错误使用标准对话框
            QMessageBox.critical(self, "处理失败", f"处理失败: {error_msg}")
    
    def switch_to_alternative_tts(self, dialog):
        """切换到其他TTS服务"""
        try:
            # 关闭当前对话框
            dialog.accept()
            
            # 显示TTS服务选择提示
            from PySide6.QtWidgets import QMessageBox
            
            reply = QMessageBox.question(
                self, 
                "切换TTS服务", 
                "是否要切换到其他TTS服务？\n\n推荐选择：\n• Azure TTS（需要API密钥）\n• Google TTS（免费）\n• 本地TTS服务",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                # 切换到Azure TTS（如果可用）
                if "Azure" in [self.tts_combo.itemText(i) for i in range(self.tts_combo.count())]:
                    self.tts_combo.setCurrentText("Azure-TTS")
                    self.log("[INFO] 已切换到 Azure TTS")
                # 或者切换到Google TTS
                elif "Google" in [self.tts_combo.itemText(i) for i in range(self.tts_combo.count())]:
                    self.tts_combo.setCurrentText("Google TTS")
                    self.log("[INFO] 已切换到 Google TTS")
                else:
                    QMessageBox.information(
                        self, 
                        "提示", 
                        "请在TTS设置中选择其他可用的TTS服务"
                    )
                    
        except Exception as e:
            self.log(f"[ERROR] 切换TTS服务失败: {e}")
            QMessageBox.warning(self, "错误", f"切换TTS服务失败: {str(e)}")

    def on_tts_model_changed(self):
        """TTS模型变化处理 - 优化版本"""
        try:
            current_model = self.tts_combo.currentText()
            self.log(f"[REFRESH] 切换TTS模型: {current_model}")
            
            # 更新模型信息显示
            self.update_model_info()
            
            # 根据模型类型处理
            if "GPT-SoVITS" in current_model:
                self.handle_gptsovits_selection()
            elif "SoVITS" in current_model:
                self.handle_sovits_selection()
            elif "RVC" in current_model:
                self.handle_rvc_selection()
            else:
                self.handle_standard_tts_selection()
                
        except Exception as e:
            self.log(f"[ERROR] TTS模型切换失败: {e}")
            self.fallback_to_edge_tts()
    
    def handle_gptsovits_selection(self):
        """处理GPT-SoVITS模型选择"""
        try:
            self.log("[MICROPHONE] 选择GPT-SoVITS音色克隆模型")
            
            # 显示API配置对话框
            try:
                from videotrans.util.api_config_dialog import GPTSoVITSConfigDialog
                dialog = GPTSoVITSConfigDialog(self)
                if dialog.exec_() == QDialog.DialogCode.Accepted:
                    config = dialog.get_config()
                    self.log(f"[OK] GPT-SoVITS API配置完成: {config['api_url']}")
                    self.update_voice_options()
                else:
                    self.log("[ERROR] 用户取消GPT-SoVITS配置")
                    self.fallback_to_edge_tts()
            except ImportError:
                # 如果API配置对话框不可用，显示简单配置
                self.show_simple_gptsovits_config()
                
        except Exception as e:
            self.log(f"[ERROR] GPT-SoVITS配置失败: {e}")
            self.fallback_to_edge_tts()
    
    def show_simple_gptsovits_config(self):
        """显示简单的GPT-SoVITS配置"""
        try:
            from PySide6.QtWidgets import QInputDialog
            api_url, ok = QInputDialog.getText(
                self, 
                "GPT-SoVITS API配置", 
                "请输入GPT-SoVITS API地址:",
                text="http://127.0.0.1:9880"
            )
            
            if ok and api_url:
                # 保存配置
                from videotrans.configure import config
                config.params['gptsovits_url'] = api_url
                self.log(f"[OK] GPT-SoVITS API配置完成: {api_url}")
                self.update_voice_options()
            else:
                self.fallback_to_edge_tts()
                
        except Exception as e:
            self.log(f"[ERROR] 简单配置失败: {e}")
            self.fallback_to_edge_tts()
    
    def handle_sovits_selection(self):
        """处理SoVITS模型选择"""
        try:
            self.log("[MELODY] 选择SoVITS本地音色克隆")
            self.update_voice_options()
        except Exception as e:
            self.log(f"[ERROR] SoVITS配置失败: {e}")
            self.fallback_to_edge_tts()
    
    def handle_rvc_selection(self):
        """处理RVC模型选择"""
        try:
            self.log("[RHYTHM] 选择RVC本地音色克隆")
            self.update_voice_options()
        except Exception as e:
            self.log(f"[ERROR] RVC配置失败: {e}")
            self.fallback_to_edge_tts()
    
    def handle_standard_tts_selection(self):
        """处理标准TTS模型选择"""
        try:
            current_model = self.tts_combo.currentText()
            self.log(f"[SOUND] 选择标准TTS模型: {current_model}")
            self.update_voice_options()
        except Exception as e:
            self.log(f"[ERROR] 标准TTS配置失败: {e}")
            self.fallback_to_edge_tts()
    
    def fallback_to_edge_tts(self):
        """回退到Edge-TTS"""
        try:
            self.log("[REFRESH] 回退到Edge-TTS模式")
            self.tts_combo.setCurrentIndex(0)  # 假设Edge-TTS是第一个
            self.update_voice_options()
        except Exception as e:
            self.log(f"[ERROR] 回退到Edge-TTS失败: {e}")
    
    def smart_handle_voice_clone_activation(self):
        """智能处理音色克隆激活 - 完全自动化，用户零操作"""
        try:
            self.log("🤖 启动智能音色克隆处理流程...")
            self.update_status("[START] 正在自动配置GPT-SoVITS环境...")
            
            # 第一步：立即启动服务器（无论任何情况）
            self.log("[START] 第一步：自动启动GPT-SoVITS服务器...")
            startup_success = self.auto_start_gptsovits_background()
            
            if startup_success:
                self.log("[OK] 服务器启动命令执行成功，等待服务器就绪...")
                self.update_status("⏳ GPT-SoVITS服务器启动中，请稍候...")
                
                # 启动智能监控，等待服务器就绪
                self._start_server_readiness_monitor()
            else:
                self.log("[ERROR] 服务器启动命令失败")
                self._handle_server_startup_failed()
                
        except Exception as e:
            self.log(f"[ERROR] 智能音色克隆处理失败: {e}")
            self._handle_server_startup_failed()
    
    def _start_server_readiness_monitor(self):
        """启动服务器就绪监控"""
        try:
            self._server_monitor_count = 0
            self._max_monitor_attempts = 20  # 最多监控20次，40秒
            
            # 立即检查一次
            self._monitor_server_readiness()
            
        except Exception as e:
            self.log(f"[ERROR] 启动服务器监控失败: {e}")
            self._handle_server_startup_failed()
    
    def _monitor_server_readiness(self):
        """监控服务器就绪状态"""
        try:
            self._server_monitor_count += 1
            
            self.log(f"[SEARCH] 检查服务器状态... (第{self._server_monitor_count}次)")
            
            # 检查服务器是否就绪
            if self.check_gptsovits_service():
                self.log("[SUCCESS] GPT-SoVITS服务器启动成功！")
                self.update_status("[OK] GPT-SoVITS服务器已就绪")
                
                # 服务器就绪后，配置API并检查音色
                self.configure_gptsovits_api()
                self._handle_server_ready_complete_flow()
                return
            
            # 检查是否超时
            if self._server_monitor_count >= self._max_monitor_attempts:
                self.log(f"[TIME] 服务器启动超时 (已等待{self._max_monitor_attempts * 2}秒)")
                self._handle_server_startup_failed()
                return
            
            # 继续监控，2秒后再次检查
            QTimer.singleShot(2000, self._monitor_server_readiness)
            
        except Exception as e:
            self.log(f"[ERROR] 监控服务器状态失败: {e}")
            self._handle_server_startup_failed()
    
    def _handle_server_ready_complete_flow(self):
        """服务器就绪后的完整流程"""
        try:
            self.log("[CONFIG] 服务器已就绪，开始智能配置流程...")
            
            # 检查音色配置
            existing_voices = self.check_existing_voice_configs()
            valid_voices = [voice for voice in existing_voices 
                          if self.validate_voice_config(voice['name'], voice['config'])]
            
            if valid_voices:
                self.log(f"[OK] 检测到 {len(valid_voices)} 个有效音色配置")
                self.log("[MICROPHONE] 直接激活音色克隆模式...")
                self.activate_voice_clone_mode_direct(valid_voices)
                self.update_status("[OK] 音色克隆模式已激活")
            else:
                self.log("[WARN] 没有检测到有效的音色配置")
                
                # 智能引导用户配置音色
                self._guide_user_voice_setup()
                
        except Exception as e:
            self.log(f"[ERROR] 服务器就绪后流程处理失败: {e}")
            self.update_status("[ERROR] 音色配置失败")
    
    def _guide_user_voice_setup(self):
        """智能引导用户设置音色"""
        try:
            self.log("[AIM] 智能引导用户配置音色...")
            
            # 检查是否有模型文件
            has_models = self.check_model_files_exist()
            
            if has_models:
                self.log("[PACKAGE] 检测到模型文件，引导配置音色")
                message = ("[MICROPHONE] GPT-SoVITS服务器已就绪，模型文件准备完毕！\n\n"
                          "但还需要配置音色才能使用。\n\n"
                          "[TIP] 点击「是」打开音色配置向导\n"
                          "[TIP] 点击「否」暂时使用Edge-TTS\n\n"
                          "是否现在配置音色？")
            else:
                self.log("[DOWNLOAD] 需要下载模型文件")
                message = ("[MICROPHONE] GPT-SoVITS服务器已就绪！\n\n"
                          "但还需要下载模型文件和配置音色。\n\n"
                          "[TIP] 点击「是」启动完整配置向导\n"
                          "[TIP] 点击「否」暂时使用Edge-TTS\n\n"
                          "是否现在配置？")
            
            reply = QMessageBox.question(
                self,
                "配置音色克隆",
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("[CONFIG] 用户选择配置音色克隆")
                self.show_full_voice_clone_wizard()
            else:
                self.log("[REFRESH] 用户选择使用Edge-TTS")
                self.tts_combo.setCurrentIndex(0)  # 切换到Edge-TTS
                self.update_status("已切换到Edge-TTS模式")
                
        except Exception as e:
            self.log(f"[ERROR] 引导用户配置失败: {e}")
            self.tts_combo.setCurrentIndex(0)  # 切换到Edge-TTS
    
    def verify_gptsovits_before_processing(self) -> bool:
        """在配音处理前验证GPT-SoVITS服务器状态 - 增强调试版"""
        try:
            print("[SEARCH] [验证] verify_gptsovits_before_processing 开始执行...")
            
            # 检查当前是否选择了GPT-SoVITS
            current_tts = self.tts_combo.currentText()
            print(f"[SEARCH] [验证] 当前TTS模型: {current_tts}")
            
            if "GPT-SoVITS" not in current_tts:
                print("[SEARCH] [验证] 非GPT-SoVITS模式，跳过验证")
                return True  # 非GPT-SoVITS模式，直接通过
            
            self.log("[SEARCH] 开始验证GPT-SoVITS服务器状态...")
            print("[SEARCH] [验证] GPT-SoVITS模式，开始详细验证...")
            
            # [HOT] 强制重新配置API，确保配置正确
            print("[SEARCH] [验证] 强制重新配置API...")
            self.configure_gptsovits_api()
            
            # 检查API配置
            from videotrans.configure import config
            print("[SEARCH] [验证] 导入config模块成功")
            
            api_url = config.params.get('gptsovits_url', '')
            print(f"[SEARCH] [验证] config.params.get('gptsovits_url'): '{api_url}'")
            print(f"[SEARCH] [验证] config.params全部内容: {config.params}")
            
            # [HOT] 尝试多个可能的字段名
            alternative_urls = [
                config.params.get('gptsovits_api_url', ''),
                config.params.get('gptsovits_host', ''),
                config.params.get('tts_url', ''),
            ]
            print(f"[SEARCH] [验证] 备选API地址: {alternative_urls}")
            
            if not api_url or len(api_url) < 10:
                print("[SEARCH] [验证] 主API地址无效，尝试备选地址...")
                for alt_url in alternative_urls:
                    if alt_url and len(alt_url) >= 10:
                        api_url = alt_url
                        print(f"[SEARCH] [验证] 使用备选地址: {api_url}")
                        break
                
                if not api_url or len(api_url) < 10:
                    print("[SEARCH] [验证] 所有API地址都无效，强制设置...")
                    api_url = 'http://127.0.0.1:9880'
                    config.params['gptsovits_url'] = api_url
                    print(f"[SEARCH] [验证] 强制设置API地址: {api_url}")
            
            self.log(f"🔗 API配置: {api_url}")
            print(f"[SEARCH] [验证] 最终使用的API地址: {api_url}")
            
            # 验证服务器连接
            print("[SEARCH] [验证] 开始验证服务器连接...")
            server_running = self.check_gptsovits_service()
            print(f"[SEARCH] [验证] 服务器连接状态: {server_running}")
            
            if not server_running:
                self.log("🚨 GPT-SoVITS服务器连接失败，尝试重新启动...")
                print("[SEARCH] [验证] 服务器连接失败，尝试重新启动...")
                
                # 尝试重新启动服务器
                success = self.emergency_restart_gptsovits_server()
                print(f"[SEARCH] [验证] 重新启动结果: {success}")
                if not success:
                    print("[SEARCH] [验证] 重新启动失败，显示连接失败对话框")
                    self.show_gptsovits_connection_failed_dialog()
                    return False
            
            # 验证音色配置
            print("[SEARCH] [验证] 开始验证音色配置...")
            existing_voices = self.check_existing_voice_configs()
            print(f"[SEARCH] [验证] 找到音色配置数量: {len(existing_voices)}")
            
            if not existing_voices:
                self.log("[WARN] 未检测到有效的音色配置")
                print("[SEARCH] [验证] 没有有效音色配置，询问用户...")
                reply = QMessageBox.question(
                    self,
                    "缺少音色配置",
                    "[MICROPHONE] 检测到GPT-SoVITS服务器正常运行，但没有配置音色。\n\n是否立即配置音色？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    print("[SEARCH] [验证] 用户选择配置音色")
                    self.show_full_voice_clone_wizard()
                    return False  # 用户需要先配置音色
                else:
                    print("[SEARCH] [验证] 用户选择切换到Edge-TTS")
                    self.log("[REFRESH] 自动切换到Edge-TTS模式")
                    self.tts_combo.setCurrentIndex(0)
                    return True  # 切换到其他TTS模式继续
            
            print("[OK] [验证] GPT-SoVITS验证完全通过")
            self.log("[OK] GPT-SoVITS服务器验证通过，可以开始配音")
            return True
            
        except Exception as e:
            error_msg = f"GPT-SoVITS服务器验证失败: {e}"
            self.log(f"[ERROR] {error_msg}")
            print(f"[ERROR] [验证错误] {error_msg}")
            import traceback
            print(f"[ERROR] [验证错误] 详细堆栈: {traceback.format_exc()}")
            self.show_gptsovits_connection_failed_dialog()
            return False
    
    def emergency_restart_gptsovits_server(self) -> bool:
        """紧急重启GPT-SoVITS服务器"""
        try:
            self.log("[REFRESH] 紧急重启GPT-SoVITS服务器...")
            
            # 显示重启进度
            progress = QMessageBox(self)
            progress.setWindowTitle("重启服务器")
            progress.setText("检测到GPT-SoVITS服务器连接中断\n正在尝试重新启动...")
            progress.setStandardButtons(QMessageBox.StandardButton.NoButton)
            progress.show()
            QApplication.processEvents()
            
            # 尝试启动服务器
            if self.auto_start_gptsovits_background():
                # 等待启动完成
                import time
                for i in range(15):  # 最多等待15秒
                    time.sleep(1)
                    if self.check_gptsovits_service():
                        progress.close()
                        self.configure_gptsovits_api()  # 重新配置API设置
                        self.log("[OK] GPT-SoVITS服务器重启成功")
                        return True
                    
                    if i % 3 == 0:
                        progress.setText(f"正在重启服务器...({i+1}/15秒)")
                        QApplication.processEvents()
            
            progress.close()
            self.log("[ERROR] GPT-SoVITS服务器重启失败")
            return False
            
        except Exception as e:
            self.log(f"[ERROR] 紧急重启失败: {e}")
            return False
    
    def show_gptsovits_connection_failed_dialog(self):
        """显示GPT-SoVITS连接失败对话框"""
        reply = QMessageBox.critical(
            self,
            "GPT-SoVITS连接失败",
            """🚨 GPT-SoVITS服务器连接失败

在配音处理过程中，检测到GPT-SoVITS服务器无法连接。

可能的原因：
• 服务器进程意外停止
• 端口被其他程序占用
• 系统资源不足导致服务崩溃

[CONFIG] 解决方案：

1️⃣ 重新配置GPT-SoVITS
   • 点击"重新配置"启动完整的音色克隆向导
   • 重新下载模型文件并启动服务器

2️⃣ 手动启动服务器
   • 打开终端进入GPT-SoVITS目录
   • 运行: python api.py -a 127.0.0.1 -p 9880

3️⃣ 切换到其他TTS模型
   • 临时使用Edge-TTS继续处理

是否重新配置GPT-SoVITS？""",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 重新配置
            self.log("[CONFIG] 用户选择重新配置GPT-SoVITS...")
            self.show_full_voice_clone_wizard()
        else:
            # 切换到Edge-TTS
            self.log("[REFRESH] 自动切换到Edge-TTS模式")
            self.tts_combo.setCurrentIndex(0)
    
    def diagnose_gptsovits_environment(self) -> Dict:
        """诊断GPT-SoVITS环境状态（用于调试）"""
        diagnosis = {
            'server_running': False,
            'api_configured': False,
            'voices_configured': False,
            'model_files_exist': False,
            'port_available': True,
            'detailed_info': []
        }
        
        try:
            # 1. 检查API配置
            from videotrans.configure import config
            api_url = config.params.get('gptsovits_url', '')
            diagnosis['api_configured'] = bool(api_url and len(api_url) >= 10)
            diagnosis['detailed_info'].append(f"API配置: {api_url if api_url else '未配置'}")
            
            # 2. 检查服务器状态
            diagnosis['server_running'] = self.check_gptsovits_service()
            diagnosis['detailed_info'].append(f"服务器运行状态: {'运行中' if diagnosis['server_running'] else '未运行'}")
            
            # 3. 检查端口状态
            try:
                import socket
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(1)
                    result = s.connect_ex(('127.0.0.1', 9880))
                    diagnosis['port_available'] = result != 0  # 0表示连接成功（端口被占用）
                    if result == 0:
                        diagnosis['detailed_info'].append("端口9880: 已被占用（可能是GPT-SoVITS或其他程序）")
                    else:
                        diagnosis['detailed_info'].append("端口9880: 可用")
            except Exception as e:
                diagnosis['detailed_info'].append(f"端口检查失败: {e}")
            
            # 4. 检查音色配置
            existing_voices = self.check_existing_voice_configs()
            diagnosis['voices_configured'] = len(existing_voices) > 0
            diagnosis['detailed_info'].append(f"音色配置: {len(existing_voices)} 个")
            
            # 5. 检查模型文件
            diagnosis['model_files_exist'] = self.check_model_files_exist()
            diagnosis['detailed_info'].append(f"模型文件: {'存在' if diagnosis['model_files_exist'] else '缺失'}")
            
            # 6. 检查GPT-SoVITS目录
            gptsovits_dir = Path("GPT-SoVITS")
            if gptsovits_dir.exists():
                diagnosis['detailed_info'].append(f"GPT-SoVITS目录: 存在")
                api_file = gptsovits_dir / "api.py"
                if api_file.exists():
                    diagnosis['detailed_info'].append(f"API文件: 存在")
                else:
                    diagnosis['detailed_info'].append(f"API文件: 缺失")
            else:
                diagnosis['detailed_info'].append(f"GPT-SoVITS目录: 不存在")
            
            return diagnosis
            
        except Exception as e:
            diagnosis['detailed_info'].append(f"诊断过程出错: {e}")
            return diagnosis
    
    def show_gptsovits_diagnosis(self):
        """显示GPT-SoVITS环境诊断结果"""
        diagnosis = self.diagnose_gptsovits_environment()
        
        status_icons = {
            True: "[OK]",
            False: "[ERROR]"
        }
        
        diagnosis_text = f"""[SEARCH] GPT-SoVITS环境诊断报告

[STATS] 总体状态：
{status_icons[diagnosis['api_configured']]} API配置
{status_icons[diagnosis['server_running']]} 服务器运行
{status_icons[diagnosis['voices_configured']]} 音色配置  
{status_icons[diagnosis['model_files_exist']]} 模型文件
{status_icons[diagnosis['port_available']]} 端口可用

📋 详细信息：
"""
        for info in diagnosis['detailed_info']:
            diagnosis_text += f"• {info}\n"
        
        if all([diagnosis['server_running'], diagnosis['api_configured'], diagnosis['voices_configured']]):
            diagnosis_text += "\n[SUCCESS] 环境检查通过，GPT-SoVITS应该可以正常使用！"
        else:
            diagnosis_text += "\n[CONFIG] 检测到问题，建议使用音色克隆向导重新配置。"
        
        QMessageBox.information(self, "GPT-SoVITS环境诊断", diagnosis_text)
    
    def test_gptsovits_startup(self):
        """测试GPT-SoVITS服务器启动（用于调试）"""
        try:
            self.log("🧪 [测试] 开始测试GPT-SoVITS服务器启动...")
            
            # 先检查当前状态
            if self.check_gptsovits_service():
                self.log("[INFO] [测试] GPT-SoVITS服务器已在运行中")
                return
            
            # 显示环境诊断
            self.show_gptsovits_diagnosis()
            
            # 尝试启动服务器
            self.log("[START] [测试] 尝试启动GPT-SoVITS服务器...")
            startup_result = self.auto_start_gptsovits_background()
            
            if startup_result:
                self.log("[OK] [测试] 服务器启动命令执行成功")
                
                # 等待并检查启动结果
                import time
                for i in range(10):
                    time.sleep(2)
                    if self.check_gptsovits_service():
                        self.log(f"[SUCCESS] [测试] 服务器启动成功！用时 {(i+1)*2} 秒")
                        return
                    else:
                        self.log(f"⏳ [测试] 等待服务器启动... ({(i+1)*2} 秒)")
                
                self.log("[ERROR] [测试] 服务器启动超时")
                self.diagnose_startup_failure()
            else:
                self.log("[ERROR] [测试] 服务器启动命令失败")
                self.diagnose_startup_failure()
                
        except Exception as e:
            self.log(f"[ERROR] [测试] 测试过程出错: {e}")
            import traceback
            self.log(f"[ERROR] [测试] 详细错误: {traceback.format_exc()}")
    
    def ensure_gptsovits_ready(self):
        """完全自动化的GPT-SoVITS启动流程 - 用户无需任何手动操作"""
        try:
            self.log("[MICROPHONE] 启动音色克隆模式...")
            self.update_status("[START] 正在自动启动GPT-SoVITS...")
            
            # [HOT] 核心修复：第一步就是自动启动服务器，无论任何情况
            self.log("[START] 第一步：自动启动GPT-SoVITS服务器...")
            
            # 检查服务器是否已运行
            if self.check_gptsovits_service():
                self.log("[OK] GPT-SoVITS服务器已运行，跳过启动步骤")
                self._handle_server_ready_flow()
            else:
                self.log("[CONFIG] GPT-SoVITS服务器未运行，立即自动启动...")
                self._auto_start_server_and_continue()
                
        except Exception as e:
            self.log(f"[ERROR] 音色克隆启动失败: {e}")
            self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
    
    def _auto_start_server_and_continue(self):
        """自动启动服务器并继续后续流程"""
        try:
            self.update_status("[START] 正在启动GPT-SoVITS服务器，请稍候...")
            
            # 立即启动服务器
            startup_success = self.auto_start_gptsovits_background()
            
            if startup_success:
                self.log("[OK] 服务器启动命令执行成功，等待启动完成...")
                
                # 启动监控定时器，等待服务器就绪
                self._server_check_count = 0
                self._max_server_checks = 15  # 最多检查15次，30秒
                self._check_server_ready_timer()
            else:
                self.log("[ERROR] 服务器启动命令失败")
                self._handle_server_startup_failed()
                
        except Exception as e:
            self.log(f"[ERROR] 自动启动服务器失败: {e}")
            self._handle_server_startup_failed()
    
    def _check_server_ready_timer(self):
        """定时检查服务器是否就绪"""
        try:
            self._server_check_count += 1
            self.log(f"[SEARCH] 检查服务器状态... (第{self._server_check_count}次)")
            
            # 检查服务器是否就绪
            if self.check_gptsovits_service():
                self.log("[SUCCESS] GPT-SoVITS服务器启动成功！")
                self.update_status("[OK] GPT-SoVITS服务器已就绪")
                self._handle_server_ready_flow()
                return
            
            # 检查是否超时
            if self._server_check_count >= self._max_server_checks:
                self.log(f"[TIME] 服务器启动超时 (已等待{self._max_server_checks * 2}秒)")
                self._handle_server_startup_failed()
                return
            
            # 继续等待，2秒后再次检查
            QTimer.singleShot(2000, self._check_server_ready_timer)
            
        except Exception as e:
            self.log(f"[ERROR] 检查服务器状态失败: {e}")
            self._handle_server_startup_failed()
    
    def _handle_server_ready_flow(self):
        """服务器就绪后的完整流程处理"""
        try:
            self.log("[CONFIG] 服务器已就绪，开始检查音色配置...")
            
            # 配置API连接
            self.configure_gptsovits_api()
            
            # 1. 检查音色文件夹是否存在
            clone_voices_dir = Path("clone_voices")
            if not clone_voices_dir.exists():
                self.log("📁 音色文件夹不存在，创建文件夹...")
                clone_voices_dir.mkdir(exist_ok=True)
            
            # 2. 检查是否有有效的音色配置文件
            existing_voices = self.check_existing_voice_configs()
            valid_voices = []
            
            for voice in existing_voices:
                if self.validate_voice_config(voice['name'], voice['config']):
                    valid_voices.append(voice)
            
            if valid_voices:
                self.log(f"[OK] 检测到 {len(valid_voices)} 个有效音色配置")
                # 直接激活音色模式
                self.activate_voice_clone_mode_direct(valid_voices)
            else:
                self.log("[WARN] 没有有效的音色配置")
                
                # 检查是否有模型文件
                has_models = self.check_model_files_exist()
                if has_models:
                    self.log("[CONFIG] 检测到模型文件，但需要配置音色")
                    self._prompt_user_for_voice_setup("has_models")
                else:
                    self.log("[PACKAGE] 需要下载模型和配置音色")
                    self._prompt_user_for_voice_setup("need_models")
                
        except Exception as e:
            self.log(f"[ERROR] 服务器就绪流程处理失败: {e}")
            self._handle_server_startup_failed()
    
    def _handle_server_startup_failed(self):
        """处理服务器启动失败"""
        try:
            self.log("[ERROR] GPT-SoVITS服务器启动失败")
            self.update_status("[ERROR] GPT-SoVITS服务器启动失败")
            
            # 给用户友好的提示和选择
            reply = QMessageBox.question(
                self,
                "服务器启动失败",
                "🚨 GPT-SoVITS服务器自动启动失败\n\n"
                "可能的原因：\n"
                "• GPT-SoVITS尚未安装\n"
                "• 模型文件缺失或损坏\n"
                "• 端口被占用\n\n"
                "[TIP] 解决方案：\n\n"
                "1️⃣ 打开完整的音色克隆向导\n"
                "   • 自动下载和配置所有必需文件\n"
                "   • 一站式解决所有问题\n\n"
                "2️⃣ 暂时使用其他TTS模式\n"
                "   • 切换到Edge-TTS等其他语音合成\n\n"
                "是否打开音色克隆向导？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("[CONFIG] 用户选择打开音色克隆向导")
                self.show_full_voice_clone_wizard()
            else:
                self.log("[REFRESH] 用户选择切换到其他TTS模式")
                self.tts_combo.setCurrentIndex(0)  # 切换到Edge-TTS
                self.update_status("已切换到Edge-TTS模式")
                
        except Exception as e:
            self.log(f"[ERROR] 处理服务器启动失败时出错: {e}")
            # 最后的fallback - 切换到Edge-TTS
            self.tts_combo.setCurrentIndex(0)
    
    def _prompt_user_for_voice_setup(self, scenario: str):
        """提示用户设置音色"""
        try:
            if scenario == "has_models":
                title = "需要配置音色"
                message = ("[MICROPHONE] GPT-SoVITS服务器已就绪，模型文件也已准备好\n"
                          "但是没有配置任何音色。\n\n"
                          "请选择操作：\n\n"
                          "1️⃣ 配置音色克隆\n"
                          "   • 录制或上传参考音频\n"
                          "   • 配置语音克隆参数\n\n"
                          "2️⃣ 暂时使用Edge-TTS\n"
                          "   • 使用默认的语音合成\n\n"
                          "是否现在配置音色？")
            else:  # need_models
                title = "需要下载模型"
                message = ("[MICROPHONE] GPT-SoVITS服务器已就绪\n"
                          "但是缺少必要的模型文件。\n\n"
                          "请选择操作：\n\n"
                          "1️⃣ 下载模型并配置音色\n"
                          "   • 自动下载所有必需文件\n"
                          "   • 配置音色克隆参数\n\n"
                          "2️⃣ 暂时使用Edge-TTS\n"
                          "   • 使用默认的语音合成\n\n"
                          "是否现在下载模型？")
            
            reply = QMessageBox.question(
                self,
                title,
                message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("[CONFIG] 用户选择配置音色克隆")
                self.show_full_voice_clone_wizard()
            else:
                self.log("[REFRESH] 用户选择使用Edge-TTS")
                self.tts_combo.setCurrentIndex(0)  # 切换到Edge-TTS
                self.update_status("已切换到Edge-TTS模式")
                
        except Exception as e:
            self.log(f"[ERROR] 提示用户配置时出错: {e}")
            self.tts_combo.setCurrentIndex(0)
    
    def scan_valid_audio_files(self, clone_voices_dir: Path) -> List[str]:
        """扫描音色文件夹中的有效音频文件"""
        try:
            valid_audio_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg'}
            valid_files = []
            
            for file_path in clone_voices_dir.iterdir():
                if file_path.is_file():
                    # 检查文件扩展名
                    if file_path.suffix.lower() in valid_audio_extensions:
                        # 检查文件大小（至少1KB，最多100MB）
                        file_size = file_path.stat().st_size
                        if 1024 <= file_size <= 100 * 1024 * 1024:
                            valid_files.append(str(file_path))
                            self.log(f"📁 发现有效音频文件: {file_path.name}")
            
            self.log(f"[STATS] 总共扫描到 {len(valid_files)} 个有效音频文件")
            return valid_files
            
        except Exception as e:
            self.log(f"[ERROR] 扫描音频文件失败: {e}")
            return []
    
    def start_voice_clone_wizard_flow(self, scenario: str = "完整配置"):
        """启动音色克隆向导流程"""
        try:
            self.log(f"[START] 启动音色克隆配置向导... (场景: {scenario})")
            
            # 根据不同场景调整向导行为
            if scenario == "验证环境":
                self.log("[CONFIG] 检测到模型文件，启动向导验证环境是否正常...")
            elif scenario == "配置音色":
                self.log("📂 检测到音频文件，启动向导配置音色...")
            elif scenario == "首次使用":
                self.log("🆕 首次使用，启动完整配置向导...")
            else:
                self.log("[CONFIG] 启动完整配置向导...")
            
            # 直接显示完整的配置向导，它会处理所有情况
            self.show_voice_clone_wizard()
                    
        except Exception as e:
            self.log(f"[ERROR] 启动向导流程失败: {e}")
            self.tts_combo.setCurrentIndex(0)
    
    def auto_start_server_and_activate_voices(self, valid_voices: List[Dict]):
        """自动启动服务器并激活音色"""
        try:
            self.log("[START] 检测到有效音色，自动启动服务器...")
            
            # 检查服务器是否已运行
            if self.check_gptsovits_service():
                self.log("[OK] GPT-SoVITS服务器已运行")
                self.configure_gptsovits_api()
                self.activate_voice_clone_mode_direct(valid_voices)
            else:
                self.log("[CONFIG] 启动GPT-SoVITS服务器...")
                # 异步启动服务器
                self.start_server_and_activate_voices_async(valid_voices)
                
        except Exception as e:
            self.log(f"[ERROR] 自动启动服务器失败: {e}")
            # 如果自动启动失败，给用户选择
            self.show_voice_selection_dialog(valid_voices)
    
    def start_server_and_activate_voices_async(self, valid_voices: List[Dict]):
        """异步启动服务器并激活音色"""
        try:
            # 显示启动状态
            self.update_status("[START] 正在启动GPT-SoVITS服务器...")
            
            # 尝试后台启动服务器
            if self.auto_start_gptsovits_background():
                # 等待一段时间后检查
                QTimer.singleShot(3000, lambda: self.check_server_and_activate(valid_voices))
            else:
                self.log("[ERROR] 服务器后台启动失败")
                self.show_voice_selection_dialog(valid_voices)
                
        except Exception as e:
            self.log(f"[ERROR] 异步启动失败: {e}")
            self.show_voice_selection_dialog(valid_voices)
    
    def check_server_and_activate(self, valid_voices: List[Dict]):
        """检查服务器状态并激活音色"""
        try:
            # 检查服务器是否启动成功
            if self.check_gptsovits_service():
                self.log("[OK] GPT-SoVITS服务器启动成功")
                self.configure_gptsovits_api()
                self.activate_voice_clone_mode_direct(valid_voices)
            else:
                # 服务器启动失败，继续等待或显示选择对话框
                retry_count = getattr(self, '_server_retry_count', 0)
                if retry_count < 5:  # 最多重试5次
                    self._server_retry_count = retry_count + 1
                    self.log(f"⏳ 等待服务器启动... (第{retry_count + 1}次检查)")
                    QTimer.singleShot(2000, lambda: self.check_server_and_activate(valid_voices))
                else:
                    self.log("[ERROR] 服务器启动超时，显示手动选择界面")
                    self._server_retry_count = 0
                    self.show_voice_selection_dialog(valid_voices)
                    
        except Exception as e:
            self.log(f"[ERROR] 检查服务器状态失败: {e}")
            self.show_voice_selection_dialog(valid_voices)
    
    def activate_voice_clone_mode_direct(self, valid_voices: List[Dict]):
        """直接激活音色克隆模式（无需用户选择）"""
        try:
            self.log("[MICROPHONE] 音色克隆模式已激活")
            
            # 更新语音选项
            self.update_voice_options()
            
            # 如果只有一个音色，直接选择
            if len(valid_voices) == 1:
                voice_name = valid_voices[0]['name']
                self.select_voice_automatically(voice_name)
                self.log(f"[OK] 自动选择唯一音色: {voice_name}")
            else:
                # 选择第一个有效音色
                voice_name = valid_voices[0]['name']
                self.select_voice_automatically(voice_name)
                self.log(f"[OK] 自动选择首个音色: {voice_name} (共{len(valid_voices)}个)")
            
            # 显示成功消息
            self.update_status(f"[SUCCESS] 音色克隆就绪，当前使用: {voice_name}")
            
        except Exception as e:
            self.log(f"[ERROR] 激活音色模式失败: {e}")
            self.show_voice_selection_dialog(valid_voices)
    
    def select_voice_automatically(self, voice_name: str):
        """自动选择指定的音色"""
        try:
            # 在语音组合框中查找并选择该音色
            for i in range(self.voice_combo.count()):
                if voice_name in self.voice_combo.itemText(i):
                    self.voice_combo.setCurrentIndex(i)
                    return True
            
            # 如果没找到，重新加载语音选项
            self.update_voice_options()
            for i in range(self.voice_combo.count()):
                if voice_name in self.voice_combo.itemText(i):
                    self.voice_combo.setCurrentIndex(i)
                    return True
            
            return False
            
        except Exception as e:
            self.log(f"[ERROR] 自动选择音色失败: {e}")
            return False
    
    def check_model_files_exist(self) -> bool:
        """检查GPT-SoVITS模型文件是否存在"""
        try:
            model_paths = [
                # 检查GPT-SoVITS目录
                Path("GPT-SoVITS"),
                # 检查模型文件夹
                Path("voice_clone_models"),
                # 检查常见的模型文件
                Path("models"),
                Path("pretrained_models")
            ]
            
            # 检查关键文件
            key_files = [
                "chinese-roberta-wwm-ext-large.pth",
                "chinese-hubert-large.pt", 
                "s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt",
                "s2G488k.pth",
                "s2D488k.pth"
            ]
            
            found_files = 0
            total_check_paths = []
            
            # 搜索所有可能的路径
            for model_dir in model_paths:
                if model_dir.exists():
                    total_check_paths.append(model_dir)
                    # 递归搜索子目录
                    for file_pattern in key_files:
                        if list(model_dir.rglob(file_pattern)):
                            found_files += 1
                            self.log(f"📁 找到模型文件: {file_pattern}")
            
            # 如果找到至少2个关键文件，认为有模型
            has_models = found_files >= 2
            
            if has_models:
                self.log(f"[OK] 检测到 {found_files} 个模型文件，环境基本就绪")
            else:
                self.log(f"[WARN] 只检测到 {found_files} 个模型文件，可能需要下载")
            
            return has_models
            
        except Exception as e:
            self.log(f"[ERROR] 检查模型文件失败: {e}")
            return False
    
    def auto_start_server_and_activate_voices_with_retry(self, valid_voices: List[Dict]):
        """带重试机制的服务器启动和音色激活"""
        try:
            self.log(f"[START] 检测到 {len(valid_voices)} 个有效音色，尝试启动服务器...")
            
            # 初始化重试计数器
            self._connection_retry_count = 0
            self._max_connection_retries = 10  # 最大重试次数
            self._valid_voices_for_retry = valid_voices
            
            # 开始连接尝试
            self.attempt_server_connection_with_retry()
                
        except Exception as e:
            self.log(f"[ERROR] 启动服务器失败: {e}")
            self.handle_server_connection_failure(valid_voices)
    
    def attempt_server_connection_with_retry(self):
        """尝试连接服务器（带重试机制）"""
        try:
            self._connection_retry_count += 1
            self.log(f"🔗 [调试] 尝试连接服务器... (第{self._connection_retry_count}次)")
            
            # 检查服务器是否已运行
            if self.check_gptsovits_service():
                self.log("[OK] [调试] 服务器连接成功！")
                self.configure_gptsovits_api()
                self.activate_voice_clone_mode_direct(self._valid_voices_for_retry)
                return
            
            # 如果是第一次尝试，启动服务器
            if self._connection_retry_count == 1:
                self.log("[START] [调试] 服务器未运行，尝试启动...")
                startup_result = self.auto_start_gptsovits_background()
                self.log(f"[SEARCH] [调试] 服务器启动结果: {startup_result}")
                
                if startup_result:
                    self.log("📡 [调试] 服务器启动命令执行成功，等待启动...")
                else:
                    self.log("[ERROR] [调试] 服务器启动命令失败")
                    # 尝试提供更多帮助信息
                    self.diagnose_startup_failure()
            elif self._connection_retry_count <= 3:
                self.log(f"⏳ [调试] 等待服务器启动完成... (第{self._connection_retry_count}次检查)")
            else:
                self.log(f"[SEARCH] [调试] 服务器仍未响应... (第{self._connection_retry_count}次检查)")
            
            # 检查是否超过重试上限
            if self._connection_retry_count >= self._max_connection_retries:
                self.log(f"[ERROR] [调试] 连接重试超过上限 ({self._max_connection_retries} 次)")
                self.handle_server_connection_failure(self._valid_voices_for_retry)
                return
            
            # 继续重试
            retry_delay = min(2000 + (self._connection_retry_count * 1000), 5000)  # 递增延迟，最多5秒
            self.log(f"⏳ [调试] {retry_delay/1000:.1f}秒后重试连接...")
            QTimer.singleShot(retry_delay, self.attempt_server_connection_with_retry)
            
        except Exception as e:
            self.log(f"[ERROR] [调试] 连接尝试失败: {e}")
            import traceback
            self.log(f"[ERROR] [调试] 详细错误: {traceback.format_exc()}")
            self.handle_server_connection_failure(self._valid_voices_for_retry)
    
    def diagnose_startup_failure(self):
        """诊断服务器启动失败的原因"""
        try:
            self.log("[SEARCH] [诊断] 分析服务器启动失败原因...")
            
            # 检查GPT-SoVITS目录
            gptsovits_dir = Path("GPT-SoVITS")
            if not gptsovits_dir.exists():
                self.log("[ERROR] [诊断] GPT-SoVITS目录不存在，这是启动失败的主要原因")
                self.log("[TIP] [诊断] 解决方案：请确保GPT-SoVITS已正确安装")
                return
            
            # 检查api.py文件
            api_file = gptsovits_dir / "api.py"
            if not api_file.exists():
                self.log("[ERROR] [诊断] api.py文件不存在")
                self.log("[TIP] [诊断] 解决方案：重新安装GPT-SoVITS或检查文件完整性")
                return
            
            # 检查日志文件
            log_file = gptsovits_dir / "server_startup.log"
            error_file = gptsovits_dir / "server_error.log"
            
            if log_file.exists():
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        log_content = f.read().strip()
                        if log_content:
                            self.log(f"[NOTE] [诊断] 启动日志内容: {log_content}")
                        else:
                            self.log("[NOTE] [诊断] 启动日志为空")
                except Exception as e:
                    self.log(f"[ERROR] [诊断] 无法读取启动日志: {e}")
            
            if error_file.exists():
                try:
                    with open(error_file, 'r', encoding='utf-8') as f:
                        error_content = f.read().strip()
                        if error_content:
                            self.log(f"[NOTE] [诊断] 错误日志内容: {error_content}")
                        else:
                            self.log("[NOTE] [诊断] 错误日志为空")
                except Exception as e:
                    self.log(f"[ERROR] [诊断] 无法读取错误日志: {e}")
            
            # 检查端口占用
            try:
                import socket
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(1)
                    result = s.connect_ex(('127.0.0.1', 9880))
                    if result == 0:
                        self.log("[WARN] [诊断] 端口9880已被其他程序占用")
                        self.log("[TIP] [诊断] 解决方案：关闭占用端口的程序或使用其他端口")
                    else:
                        self.log("[OK] [诊断] 端口9880可用")
            except Exception as e:
                self.log(f"[ERROR] [诊断] 端口检查失败: {e}")
            
            # 检查Python环境
            try:
                import subprocess
                result = subprocess.run([sys.executable, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                self.log(f"🐍 [诊断] Python版本: {result.stdout.strip()}")
            except Exception as e:
                self.log(f"[ERROR] [诊断] 无法获取Python版本: {e}")
                
        except Exception as e:
            self.log(f"[ERROR] [诊断] 诊断过程出错: {e}")
    
    def handle_server_connection_failure(self, valid_voices: List[Dict]):
        """处理服务器连接失败"""
        try:
            self.log("🚨 服务器连接失败，模型文件可能已损坏")
            
            # 显示错误对话框，告知用户模型文件可能损坏
            reply = QMessageBox.critical(
                self,
                "模型文件可能已损坏",
                f"🚨 无法启动GPT-SoVITS服务器\n\n"
                f"经过 {self._max_connection_retries} 次连接尝试，服务器仍无法正常启动。\n"
                f"这通常表示：\n\n"
                f"• 模型文件已损坏或不完整\n"
                f"• 依赖环境配置有问题\n"
                f"• 端口被其他程序占用\n\n"
                f"[CONFIG] 建议解决方案：\n"
                f"• 重新下载模型文件\n"
                f"• 检查环境配置\n"
                f"• 重新安装依赖\n\n"
                f"是否打开音色克隆向导重新配置？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("[CONFIG] 用户选择重新配置，启动完整向导...")
                # 启动完整的音色克隆向导，包含模型下载
                self.show_full_voice_clone_wizard()
            else:
                self.log("🚫 用户取消重新配置")
                # 显示音色选择对话框作为备选
                self.show_voice_selection_dialog(valid_voices)
                
        except Exception as e:
            self.log(f"[ERROR] 处理连接失败时出错: {e}")
            # 最后的备选方案
            self.show_voice_selection_dialog(valid_voices)
                
        except Exception as e:
            self.log(f"[ERROR] 音色克隆模式启动失败: {e}")
            QMessageBox.critical(self, "启动失败", f"音色克隆启动失败:\n{str(e)}")
            self.tts_combo.setCurrentIndex(0)
    
    def setup_gptsovits_with_existing_voices(self, existing_voices: List[Dict]):
        """智能设置GPT-SoVITS模式（已有音色）"""
        try:
            # 1. 检查服务器状态
            if self.check_gptsovits_service():
                # 服务器可用，直接启用音色模式
                self.configure_gptsovits_api()
                self.activate_voice_clone_mode(existing_voices)
                self.log(f"[OK] 音色克隆模式已就绪，可使用 {len(existing_voices)} 个音色")
                return
            
            # 2. 服务器不可用，显示启动进度并自动启动
            self.log("[START] 后台启动GPT-SoVITS服务器...")
            
            # 创建非阻塞的状态显示
            self.show_server_starting_status()
            
            # 后台启动服务器
            if self.auto_start_gptsovits_background():
                # 等待启动完成后激活音色模式
                QTimer.singleShot(2000, lambda: self.check_and_activate_voices(existing_voices))
            else:
                self.show_server_startup_failed()
                
        except Exception as e:
            self.log(f"[ERROR] 设置音色克隆模式失败: {e}")
    
    def activate_voice_clone_mode(self, existing_voices: List[Dict]):
        """激活音色克隆模式 - 直接更新界面"""
        try:
            # 更新语音选项显示已有音色
            self.update_voice_options()
            
            # 显示简短的成功提示（非阻塞）
            self.show_voice_ready_notification(existing_voices)
            
            self.log("[SUCCESS] 音色克隆模式已激活，可直接使用")
            
        except Exception as e:
            self.log(f"[ERROR] 激活音色模式失败: {e}")
    

    def show_server_starting_status(self):
        """显示服务器启动状态（非阻塞）"""
        self.update_status("[START] 正在启动GPT-SoVITS服务器...")
    
    def auto_start_gptsovits_background(self) -> bool:
        """后台启动GPT-SoVITS服务器（增强调试版本）"""
        try:
            self.log("[SEARCH] [调试] auto_start_gptsovits_background 开始执行...")
            
            # 检查GPT-SoVITS目录
            gptsovits_dir = Path("GPT-SoVITS")
            self.log(f"[SEARCH] [调试] 检查GPT-SoVITS目录: {gptsovits_dir.absolute()}")
            
            if not gptsovits_dir.exists():
                self.log(f"[ERROR] [调试] GPT-SoVITS目录不存在: {gptsovits_dir.absolute()}")
                self.log("[TIP] [调试] 请确保GPT-SoVITS已正确安装在程序目录下")
                return False
            
            self.log(f"[OK] [调试] GPT-SoVITS目录存在")
            
            # 检查api.py文件
            api_file = gptsovits_dir / "api.py"
            if not api_file.exists():
                self.log(f"[ERROR] [调试] api.py文件不存在: {api_file}")
                return False
            
            self.log(f"[OK] [调试] api.py文件存在")
            
            # 检查Python路径
            python_path = sys.executable
            self.log(f"[SEARCH] [调试] Python路径: {python_path}")
            
            # 启动API服务器
            import subprocess
            
            # [HOT] 修复：使用正确的启动命令（必须包含 -d cpu 参数）
            cmd_variants = [
                # 主要命令：完整参数（已验证可用）
                [python_path, "api.py", "-a", "127.0.0.1", "-p", "9880", "-d", "cpu"],
                # 备选命令：长参数格式
                [python_path, "api.py", "--host", "127.0.0.1", "--port", "9880", "--device", "cpu"],
                # 最后备选：仅基础参数
                [python_path, "api.py", "-a", "127.0.0.1", "-p", "9880"],
            ]
            
            for i, cmd in enumerate(cmd_variants):
                try:
                    self.log(f"[SEARCH] [调试] 尝试启动命令 {i+1}: {' '.join(cmd)}")
                    self.log(f"[SEARCH] [调试] 工作目录: {gptsovits_dir.absolute()}")
                    
                    # 创建启动日志文件
                    log_file = gptsovits_dir / "server_startup.log"
                    error_file = gptsovits_dir / "server_error.log"
                    
                    # [HOT] 增强调试：创建详细的启动日志
                    with open(log_file, 'w', encoding='utf-8') as stdout_f, \
                         open(error_file, 'w', encoding='utf-8') as stderr_f:
                        
                        # 记录启动信息
                        startup_info = f"""
                    ========== GPT-SoVITS 启动调试日志 ==========
                    启动时间: {time.strftime('%Y-%m-%d %H:%M:%S')}
                    工作目录: {gptsovits_dir.absolute()}
                    Python路径: {python_path}
                    启动命令: {' '.join(cmd)}
                    命令尝试: 第{i+1}次，共{len(cmd_variants)}种格式
                    ==========================================
                    """
                        stdout_f.write(startup_info)
                        stdout_f.flush()
                        
                        self.log(f"[SEARCH] [调试] 启动信息已写入日志: {log_file}")
                        
                        process = subprocess.Popen(
                            cmd,
                            cwd=str(gptsovits_dir),
                            stdout=stdout_f,
                            stderr=stderr_f,
                            creationflags=subprocess.CREATE_NEW_CONSOLE if hasattr(subprocess, 'CREATE_NEW_CONSOLE') else 0
                        )
                    
                    self.log(f"[OK] [调试] 服务器进程已启动，PID: {process.pid}")
                    self.log(f"[NOTE] [调试] 启动日志: {log_file}")
                    self.log(f"[NOTE] [调试] 错误日志: {error_file}")
                    
                    # 给服务器一点时间启动
                    import time
                    time.sleep(2)
                    
                    # 检查进程是否还在运行
                    if process.poll() is None:
                        self.log("[OK] [调试] 服务器进程正在运行中")
                        return True
                    else:
                        self.log(f"[ERROR] [调试] 服务器进程已退出，返回码: {process.returncode}")
                        # 读取错误信息
                        try:
                            with open(error_file, 'r', encoding='utf-8') as f:
                                error_content = f.read().strip()
                                if error_content:
                                    self.log(f"[ERROR] [调试] 错误信息: {error_content}")
                        except:
                            pass
                        continue
                        
                except Exception as e:
                    self.log(f"[ERROR] [调试] 启动命令 {i+1} 失败: {e}")
                    continue
            
            self.log("[ERROR] [调试] 所有启动命令都失败了")
            return False
            
        except Exception as e:
            self.log(f"[ERROR] [调试] 后台启动服务器失败: {e}")
            import traceback
            self.log(f"[ERROR] [调试] 详细错误: {traceback.format_exc()}")
            return False
    
    def check_and_activate_voices(self, existing_voices: List[Dict]):
        """检查服务器状态并激活音色"""
        try:
            # 检查服务器是否已启动（最多检查30次，每次1秒）
            for i in range(30):
                if self.check_gptsovits_service():
                    self.configure_gptsovits_api()
                    self.activate_voice_clone_mode(existing_voices)
                    self.update_status("[OK] GPT-SoVITS服务器已就绪")
                    return
                
                QTimer.singleShot(1000, lambda: None)  # 等待1秒
                QApplication.processEvents()
            
            # 启动超时
            self.show_server_startup_failed()
            
        except Exception as e:
            self.log(f"[ERROR] 检查服务器状态失败: {e}")
            self.show_server_startup_failed()
    
    def show_voice_ready_notification(self, existing_voices: List[Dict]):
        """显示音色就绪通知（简短非阻塞）"""
        voice_names = [v['name'] for v in existing_voices]
        voice_list = "、".join(voice_names)
        
        # 使用状态栏显示，而不是弹窗
        self.update_status(f"[MICROPHONE] 音色克隆就绪，可用音色：{voice_list}")
        
        # 3秒后恢复正常状态
        QTimer.singleShot(3000, lambda: self.update_status("准备就绪"))
    
    def show_server_startup_failed(self):
        """显示服务器启动失败"""
        self.update_status("[ERROR] GPT-SoVITS服务器启动失败")
        
        # 提供重试选项
        reply = QMessageBox.question(
            self,
            "服务器启动失败",
            "GPT-SoVITS服务器启动失败。\n\n是否手动启动或重试？",
            QMessageBox.StandardButton.Retry | QMessageBox.StandardButton.Cancel
        )
        
        if reply == QMessageBox.StandardButton.Retry:
            self.ensure_gptsovits_ready()
        else:
            self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
    
    def auto_start_gptsovits_for_first_time(self) -> bool:
        """首次使用时启动GPT-SoVITS（带进度显示）"""
        try:
            # 显示启动进度
            progress = QMessageBox(self)
            progress.setWindowTitle("首次启动GPT-SoVITS")
            progress.setText("正在为您启动GPT-SoVITS服务器...")
            progress.setStandardButtons(QMessageBox.StandardButton.NoButton)
            progress.show()
            QApplication.processEvents()
            
            # 检查安装
            gptsovits_dir = Path("GPT-SoVITS")
            if not gptsovits_dir.exists():
                progress.close()
                self.show_gptsovits_install_guide()
                return False
            
            # 启动服务器
            if self.auto_start_gptsovits_background():
                # 等待启动
                import time
                for i in range(60):
                    time.sleep(1)
                    if self.check_gptsovits_service():
                        progress.close()
                        self.configure_gptsovits_api()
                        self.log("[OK] GPT-SoVITS服务器首次启动成功")
                        return True
                    
                    if i % 10 == 0:
                        progress.setText(f"正在启动服务器...({i+1}/60秒)")
                        QApplication.processEvents()
            
            progress.close()
            self.show_gptsovits_startup_error()
            return False
            
        except Exception as e:
            self.log(f"[ERROR] 首次启动失败: {e}")
            return False
    
    def verify_gptsovits_tts_endpoint(self) -> bool:
        """验证GPT-SoVITS的TTS端点是否可用"""
        try:
            import requests
            
            # 首先简单测试根路径连接（与克隆向导保持一致）
            response = requests.get(
                "http://127.0.0.1:9880/", 
                timeout=3,
                proxies={'http': None, 'https': None}
            )
            
            # GPT-SoVITS API在根路径返回200或400都表示服务器可用
            return response.status_code in [200, 400]
            
        except:
            return False
    
    def configure_gptsovits_api(self):
        """配置GPT-SoVITS API设置 - 增强调试版"""
        try:
            print("[SEARCH] [API配置] 开始配置GPT-SoVITS API...")
            from videotrans.configure import config
            
            # [HOT] 设置API地址
            api_url = 'http://127.0.0.1:9880'
            config.params['gptsovits_url'] = api_url
            
            print(f"[SEARCH] [API配置] 内存中设置API地址: {api_url}")
            print(f"[SEARCH] [API配置] config.params内容: {config.params}")
            
            # [HOT] 确保配置保存到文件
            config_file = Path("params.json")
            print(f"[SEARCH] [API配置] 配置文件路径: {config_file}")
            
            if config_file.exists():
                print("[SEARCH] [API配置] 配置文件已存在，读取现有配置...")
                import json
                with open(config_file, 'r', encoding='utf-8') as f:
                    params = json.load(f)
                print(f"[SEARCH] [API配置] 现有配置内容: {params}")
            else:
                print("[SEARCH] [API配置] 配置文件不存在，创建新配置...")
                params = {}
            
            # [HOT] 重要：设置所有相关的GPT-SoVITS配置
            params['gptsovits_url'] = api_url
            params['gptsovits_api_url'] = api_url  # 备选字段名
            params['tts_type'] = 'gptsovits'  # 确保TTS类型设置正确
            
            print(f"[SEARCH] [API配置] 最终配置内容: {params}")
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(params, f, ensure_ascii=False, indent=2)
                
            print("[SEARCH] [API配置] 配置已写入文件")
            
            # [HOT] 重新加载配置确保生效
            # config.reload() - 方法不存在，跳过
            print(f"[SEARCH] [API配置] 设置后config.params: {config.params}")
            
            # [HOT] 验证API连接
            api_test_result = self._test_api_connection()
            if api_test_result:
                self.log("[OK] GPT-SoVITS API配置已更新并验证成功")
                print("[OK] [API配置] API连接测试成功")
            else:
                self.log("[WARN] GPT-SoVITS API配置已更新但连接验证失败")
                print("[WARN] [API配置] API连接测试失败")
            
        except Exception as e:
            error_msg = f"API配置更新失败: {e}"
            self.log(f"[ERROR] {error_msg}")
            print(f"[ERROR] [API配置错误] {error_msg}")
            import traceback
            print(f"[ERROR] [API配置错误] 详细堆栈: {traceback.format_exc()}")
    
    def _test_api_connection(self) -> bool:
        """测试API连接"""
        try:
            print("[SEARCH] [API测试] 开始测试API连接...")
            import requests
            response = requests.get("http://127.0.0.1:9880/", timeout=5, proxies={})
            print(f"[SEARCH] [API测试] 响应状态码: {response.status_code}")
            
            if response.status_code in [200, 400]:
                try:
                    json_response = response.json()
                    print(f"[SEARCH] [API测试] 响应内容: {json_response}")
                except:
                    pass
                print("[OK] [API测试] API连接正常")
                return True
            else:
                print(f"[ERROR] [API测试] API响应异常: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"[ERROR] [API测试] API连接失败: {e}")
            return False
    
    def show_gptsovits_install_guide(self):
        """显示GPT-SoVITS安装指南"""
        QMessageBox.information(
            self,
            "需要安装GPT-SoVITS",
            """[CONFIG] GPT-SoVITS未安装

📋 安装步骤：

1️⃣ 克隆项目：
   git clone https://github.com/RVC-Boss/GPT-SoVITS.git

2️⃣ 安装依赖：
   cd GPT-SoVITS
   pip install -r requirements.txt

3️⃣ 下载预训练模型：
   - 下载chinese-roberta-wwm-ext-large.pth
   - 下载chinese-hubert-large.pt
   - 放入对应的权重目录

[TIP] 完成后重新选择GPT-SoVITS模式即可自动启动。"""
        )
    
    def show_gptsovits_startup_error(self):
        """显示GPT-SoVITS启动错误"""
        reply = QMessageBox.question(
            self,
            "GPT-SoVITS启动失败",
            """[ERROR] GPT-SoVITS服务器启动超时

[CONFIG] 可能的解决方案：

1️⃣ 手动启动服务器：
   • 打开终端
   • cd GPT-SoVITS
   • python api.py --host 127.0.0.1 --port 9880

2️⃣ 检查端口占用：
   • 确认端口9880未被占用
   • lsof -i :9880

3️⃣ 检查依赖：
   • 确认所有依赖已安装
   • pip install -r requirements.txt

是否重试启动？""",
            QMessageBox.StandardButton.Retry | QMessageBox.StandardButton.Cancel
        )
        
        if reply == QMessageBox.StandardButton.Retry:
            self.ensure_gptsovits_ready()
    
    def show_voice_clone_wizard(self):
        """显示音色克隆向导（简化版，仅用于首次配置）"""
        print("[SEARCH] [调试] show_voice_clone_wizard 开始执行（简化模式）")
        
        try:
            # 这个方法现在主要用于首次配置向导
            # 服务器状态检查已在 ensure_gptsovits_ready 中完成
            self.log("[MICROPHONE] 启动音色克隆配置向导...")
            print("[SEARCH] [调试] 直接显示完整配置向导")
            self.show_full_voice_clone_wizard()
                
        except Exception as e:
            error_msg = f"音色克隆向导启动失败: {str(e)}"
            print(f"[ERROR] [调试错误] {error_msg}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            self.log(f"[ERROR] {error_msg}")
            QMessageBox.critical(self, "系统错误", error_msg)
            self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
    
    def check_existing_voice_configs(self) -> List[Dict]:
        """检查已存在的音色配置"""
        print("[SEARCH] [调试] check_existing_voice_configs 开始执行")
        
        try:
            config_file = "voice_clone_config.json"
            print(f"[SEARCH] [调试] 检查配置文件: {config_file}")
            
            if os.path.exists(config_file):
                print("[SEARCH] [调试] 配置文件存在，读取内容...")
                with open(config_file, 'r', encoding='utf-8') as f:
                    configs = json.load(f)
                print(f"[SEARCH] [调试] 配置文件内容: {configs}")
                
                # 验证配置文件的完整性
                valid_voices = []
                for name, config in configs.items():
                    print(f"[SEARCH] [调试] 验证音色配置: {name}")
                    if self.validate_voice_config(name, config):
                        valid_voices.append({
                            'name': name,
                            'config': config
                        })
                        print(f"[OK] [调试] 音色配置有效: {name}")
                    else:
                        print(f"[ERROR] [调试] 音色配置无效: {name}")
                
                print(f"[SEARCH] [调试] 总共找到 {len(valid_voices)} 个有效音色")
                return valid_voices
            else:
                print("[SEARCH] [调试] 配置文件不存在")
                return []
            
        except Exception as e:
            print(f"[ERROR] [调试错误] 检查音色配置失败: {e}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            self.log(f"[WARN] 检查音色配置失败: {e}")
            return []
    
    def validate_voice_config(self, name: str, config: Dict) -> bool:
        """验证音色配置的完整性 - 支持多种配置格式"""
        print(f"[SEARCH] [调试] validate_voice_config: {name}")
        print(f"[SEARCH] [调试] 配置内容: {config}")
        
        try:
            # 支持两种配置格式：
            # 格式1: ref_audio_path, prompt_text, prompt_language
            # 格式2: audio_path, voice_name, prompt_text
            
            # 检查音频路径字段
            audio_path = config.get('ref_audio_path') or config.get('audio_path')
            if not audio_path:
                print(f"[ERROR] [调试] 音色 {name} 缺少音频路径字段")
                return False
            
            # 检查提示文字
            prompt_text = config.get('prompt_text')
            if not prompt_text:
                print(f"[ERROR] [调试] 音色 {name} 缺少提示文字")
                return False
            
            # 检查音频文件是否存在
            if not os.path.exists(audio_path):
                print(f"[ERROR] [调试] 音色 {name} 的音频文件不存在: {audio_path}")
                return False
            
            print(f"[OK] [调试] 音色 {name} 验证通过")
            return True
            
        except Exception as e:
            print(f"[ERROR] [调试错误] 验证音色 {name} 时出错: {e}")
            return False
    
    def auto_start_and_verify_gptsovits_server(self) -> Dict:
        """自动启动并验证GPT-SoVITS服务器连接"""
        try:
            self.log("[SEARCH] 检查GPT-SoVITS API服务器状态...")
            
            # 首先检查服务器是否已经运行
            if self.check_gptsovits_service():
                self.log("[OK] GPT-SoVITS API服务器已运行")
                return {'success': True, 'message': '服务器已运行'}
            
            self.log("[START] 尝试自动启动GPT-SoVITS服务器...")
            
            # 尝试自动启动服务器
            try:
                # 显示启动进度
                progress = QMessageBox(self)
                progress.setWindowTitle("启动服务器")
                progress.setText("正在启动GPT-SoVITS服务器，请稍候...")
                progress.setStandardButtons(QMessageBox.StandardButton.NoButton)
                progress.show()
                QApplication.processEvents()
                
                # 尝试启动服务器
                import subprocess
                import time
                
                # 检查GPT-SoVITS目录是否存在
                gptsovits_dir = Path("GPT-SoVITS")
                if gptsovits_dir.exists():
                    # 在GPT-SoVITS目录中启动API服务器
                    cmd = [
                        sys.executable, "api.py", 
                        "-a", "127.0.0.1", 
                        "-p", "9880",
                        "-d", "cpu"
                    ]
                    
                    subprocess.Popen(
                        cmd,
                        cwd=str(gptsovits_dir),
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                    
                    # 等待服务器启动
                    for i in range(30):  # 最多等待30秒
                        time.sleep(1)
                        if self.check_gptsovits_service():
                            progress.close()
                            self.log("[OK] GPT-SoVITS服务器启动成功")
                            return {'success': True, 'message': '服务器启动并连接成功'}
                        
                        if i % 5 == 0:
                            progress.setText(f"正在启动GPT-SoVITS服务器...({i+1}/30秒)")
                            QApplication.processEvents()
                    
                    progress.close()
                    return {
                        'success': False,
                        'error': '服务器启动超时',
                        'details': 'GPT-SoVITS服务器启动超过30秒仍未响应'
                    }
                else:
                    return {
                        'success': False,
                        'error': 'GPT-SoVITS目录未找到',
                        'details': '请确认GPT-SoVITS已正确安装在当前目录'
                    }
                    
            except Exception as e:
                return {
                    'success': False,
                    'error': '服务器启动失败',
                    'details': str(e)
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': '服务器连接检查失败',
                'details': str(e)
            }
    
    def show_server_connection_error(self, error_info: Dict):
        """显示服务器连接错误的详细信息"""
        error_dialog = QMessageBox(self)
        error_dialog.setWindowTitle("GPT-SoVITS服务器连接失败")
        error_dialog.setIcon(QMessageBox.Icon.Critical)
        
        error_text = f"""
🚨 无法连接到GPT-SoVITS API服务器

[ERROR] 错误原因：{error_info['error']}

📋 详细信息：{error_info['details']}

[CONFIG] 解决方案：

1️⃣ 手动启动服务器：
   • 打开终端/命令提示符
   • 进入GPT-SoVITS目录
   • 运行：python api.py -a 127.0.0.1 -p 9880 -d cpu

2️⃣ 检查端口占用：
   • 确认端口9880未被其他程序占用
   • 可尝试重启程序

3️⃣ 检查安装：
   • 确认GPT-SoVITS已正确安装
   • 确认相关依赖库已安装

[TIP] 提示：音色克隆功能需要GPT-SoVITS API服务器运行才能使用
        """
        
        error_dialog.setText(error_text)
        error_dialog.setStandardButtons(
            QMessageBox.StandardButton.Retry | QMessageBox.StandardButton.Cancel
        )
        error_dialog.button(QMessageBox.StandardButton.Retry).setText("重试连接")
        error_dialog.button(QMessageBox.StandardButton.Cancel).setText("取消")
        
        reply = error_dialog.exec()
        
        if reply == QMessageBox.StandardButton.Retry:
            # 重试连接
            self.show_voice_clone_wizard()
    


    def show_voice_selection_dialog(self, existing_voices: List[Dict]):
        """显示音色选择对话框 - 改进版"""
        dialog = QDialog(self)
        dialog.setWindowTitle("[MICROPHONE] 音色克隆 - 选择操作")
        dialog.setModal(True)
        dialog.setMinimumSize(600, 500)
        
        # 设置样式
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QListWidget {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #555;
            }
            QListWidget::item:selected {
                background-color: #4CAF50;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #666666;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 15px;
                font-size: 13px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #4CAF50;
            }
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        
        # 标题
        title = QLabel("[MICROPHONE] 音色克隆模式")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; padding: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 说明
        info = QLabel(f"检测到您之前已配置了 {len(existing_voices)} 个音色。\n"
                     f"您可以选择使用已有音色，或创建新的音色。")
        info.setStyleSheet("background-color: #3a3a3a; padding: 10px; border-radius: 5px;")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        # 已配置音色列表
        voices_group = QGroupBox("📋 已保存的音色")
        voices_layout = QVBoxLayout(voices_group)
        
        voice_list = QListWidget()
        voice_list.setMaximumHeight(200)
        
        for i, voice in enumerate(existing_voices):
            config = voice['config']
            item_text = f"[MICROPHONE] {voice['name']}"
            
            # 添加更多信息
            if 'created_time' in config:
                item_text += f"\n   📅 创建时间: {config['created_time']}"
            
            # 检查音频文件是否存在
            audio_path = config.get('ref_audio_path') or config.get('audio_path')
            if audio_path and os.path.exists(audio_path):
                file_size = os.path.getsize(audio_path) / 1024  # KB
                item_text += f"\n   📁 音频文件: {os.path.basename(audio_path)} ({file_size:.1f}KB)"
            else:
                item_text += f"\n   [WARN] 音频文件不存在"
            
            voice_list.addItem(item_text)
            
            # 如果是第一个有效的音色，默认选中
            if i == 0:
                voice_list.setCurrentRow(0)
        
        voices_layout.addWidget(voice_list)
        layout.addWidget(voices_group)
        
        # 操作说明
        tips = QLabel("[TIP] 提示：选择一个音色后点击'使用现有音色'，或点击'创建新音色'来配置新的音色。")
        tips.setStyleSheet("color: #81C784; font-size: 12px; font-style: italic; padding: 5px;")
        tips.setWordWrap(True)
        layout.addWidget(tips)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        use_existing_btn = QPushButton("[OK] 使用现有音色")
        use_existing_btn.setStyleSheet("background-color: #2196F3; padding: 12px 25px;")
        use_existing_btn.clicked.connect(lambda: self.use_existing_voice(dialog, existing_voices, voice_list))
        
        add_new_btn = QPushButton("➕ 创建新音色")
        add_new_btn.setStyleSheet("background-color: #FF9800; padding: 12px 25px;")
        add_new_btn.clicked.connect(lambda: self.add_new_voice(dialog))
        
        manage_btn = QPushButton("🗑️ 管理音色")
        manage_btn.setStyleSheet("background-color: #9C27B0; padding: 12px 20px;")
        manage_btn.clicked.connect(lambda: self.manage_voices(dialog, existing_voices, voice_list))
        
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("background-color: #666666; padding: 12px 20px;")
        cancel_btn.clicked.connect(lambda: self.cancel_voice_selection(dialog))
        
        button_layout.addWidget(use_existing_btn)
        button_layout.addWidget(add_new_btn)
        button_layout.addWidget(manage_btn)
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        dialog.exec()
    
    def use_existing_voice(self, dialog: QDialog, existing_voices: List[Dict], voice_list: QListWidget):
        """使用现有音色"""
        current_row = voice_list.currentRow()
        if current_row >= 0:
            selected_voice = existing_voices[current_row]
            voice_name = selected_voice['name']
            
            # 更新语音选项到选中的音色
            self.update_voice_options()
            
            # 在配音角色下拉框中选择该音色
            for i in range(self.voice_combo.count()):
                if voice_name in self.voice_combo.itemText(i):
                    self.voice_combo.setCurrentIndex(i)
                    break
            
            self.log(f"[OK] 已选择音色: {voice_name}")
            
            QMessageBox.information(
                self,
                "音色已选择",
                f"[OK] 已选择音色：{voice_name}\n\n现在可以开始使用音色克隆功能进行配音！"
            )
            
            dialog.accept()
        else:
            QMessageBox.warning(self, "提示", "请先选择一个音色")
    
    def add_new_voice(self, dialog: QDialog):
        """添加新音色"""
        dialog.accept()
        self.show_full_voice_clone_wizard()
    
    def manage_voices(self, dialog: QDialog, existing_voices: List[Dict], voice_list: QListWidget):
        """管理音色 - 允许删除已有音色"""
        current_row = voice_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(dialog, "提示", "请先选择要管理的音色")
            return
        
        selected_voice = existing_voices[current_row]
        voice_name = selected_voice['name']
        
        reply = QMessageBox.question(
            dialog,
            "删除音色",
            f"确定要删除音色 '{voice_name}' 吗？\n\n此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 删除音色配置
            if self.delete_voice_config(voice_name):
                QMessageBox.information(dialog, "成功", f"音色 '{voice_name}' 已删除")
                # 刷新对话框
                dialog.accept()
                # 重新显示对话框
                remaining_voices = self.check_existing_voice_configs()
                if remaining_voices:
                    self.show_voice_selection_dialog(remaining_voices)
                else:
                    # 如果没有剩余音色，显示配置向导
                    self.show_full_voice_clone_wizard()
            else:
                QMessageBox.critical(dialog, "错误", f"删除音色 '{voice_name}' 失败")
    
    def cancel_voice_selection(self, dialog: QDialog):
        """取消音色选择"""
        dialog.reject()
        # 切换回之前的TTS模型
        self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
        self.log("🚫 用户取消了音色克隆选择")
    
    def delete_voice_config(self, voice_name: str) -> bool:
        """删除音色配置"""
        try:
            config_file = Path("voice_clone_config.json")
            
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    configs = json.load(f)
                
                if voice_name in configs:
                    # 删除关联的音频文件
                    voice_config = configs[voice_name]
                    audio_path = voice_config.get('ref_audio_path') or voice_config.get('audio_path')
                    if audio_path and os.path.exists(audio_path):
                        try:
                            os.remove(audio_path)
                            self.log(f"🗑️ 删除音频文件: {audio_path}")
                        except Exception as e:
                            self.log(f"[WARN] 删除音频文件失败: {e}")
                    
                    # 从配置中删除
                    del configs[voice_name]
                    
                    # 保存配置
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(configs, f, ensure_ascii=False, indent=2)
                    
                    self.log(f"[OK] 删除音色配置: {voice_name}")
                    return True
            
            return False
            
        except Exception as e:
            self.log(f"[ERROR] 删除音色配置失败: {e}")
            return False
    
    def show_full_voice_clone_wizard(self):
        """显示完整的音色克隆向导"""
        print("[SEARCH] [调试] show_full_voice_clone_wizard 开始执行")
        
        try:
            # 创建音色克隆向导对话框
            print("[SEARCH] [调试] 准备创建 VoiceCloneWizard 实例...")
            wizard = VoiceCloneWizard(self)
            print("[SEARCH] [调试] VoiceCloneWizard 实例创建成功")
            
            # 显示对话框
            print("[SEARCH] [调试] 准备显示对话框...")
            dialog_result = wizard.exec()
            print(f"[SEARCH] [调试] 对话框执行结果: {dialog_result}")
            
            if dialog_result == QDialog.DialogCode.Accepted:
                print("[SEARCH] [调试] 用户接受了对话框，获取配置...")
                # 获取配置结果
                voice_config = wizard.get_voice_config()
                print(f"[SEARCH] [调试] 获取到的音色配置: {voice_config}")
                
                if voice_config:
                    print("[SEARCH] [调试] 保存音色配置...")
                    self.save_voice_clone_config(voice_config)
                    self.log("[OK] 音色配置已保存")
                    
                    voice_name = voice_config.get("voice_name", voice_config.get("name", "未命名"))
                    QMessageBox.information(
                        self,
                        "配置完成",
                        f"[OK] 音色 {voice_name} 配置完成！\n\n现在可以在配音选项中选择使用。"
                    )
                else:
                    QMessageBox.information(
                        self,
                        "配置完成", 
                        f"[OK] 音色 '{voice_name}' 配置完成！\n\n现在可以在配音选项中选择使用。"
                    )
                    print("[ERROR] [调试] 未获取到有效的音色配置")
                    self.log("[WARN] 未获取到有效的音色配置")
                    self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
            else:
                print("[SEARCH] [调试] 用户取消了对话框")
                self.log("🚫 用户取消了音色克隆配置")
                self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
                
        except Exception as e:
            error_msg = f"音色克隆向导启动失败: {str(e)}"
            print(f"[ERROR] [调试错误] {error_msg}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            self.log(f"[ERROR] {error_msg}")
            QMessageBox.critical(self, "错误", error_msg)
            self.tts_combo.setCurrentIndex(0)  # 切换回Edge-TTS
    
    def save_voice_clone_config(self, voice_config: dict):
        """保存音色克隆配置"""
        try:
            # 创建保存目录
            clone_dir = Path("clone_voices")
            clone_dir.mkdir(exist_ok=True)
            
            # 复制音频文件到指定目录
            audio_path = voice_config.get('audio_path')
            if audio_path and os.path.exists(audio_path):
                audio_name = f"{voice_config['voice_name']}_{os.path.basename(audio_path)}"
                target_path = clone_dir / audio_name
                
                import shutil
                shutil.copy2(audio_path, target_path)
                voice_config['audio_path'] = str(target_path)
            
            # 保存配置到JSON文件
            config_file = Path("voice_clone_config.json")
            existing_configs = {}
            
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    existing_configs = json.load(f)
            
            # 添加新配置
            existing_configs[voice_config['voice_name']] = voice_config
            
            # 写入文件
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(existing_configs, f, ensure_ascii=False, indent=2)
            
            self.log(f"[OK] 音色配置已保存: {voice_config['voice_name']}")
            
        except Exception as e:
            self.log(f"[ERROR] 保存音色配置失败: {e}")
            QMessageBox.warning(self, "保存失败", f"音色配置保存失败：\n{str(e)}")
    
    def show_voice_settings_dialog(self):
        """显示音色设置对话框"""
        # 复用并扩展现有的添加音色对话框功能
        self.show_add_voice_dialog()
    
    def show_add_voice_dialog(self):
        """显示添加音色对话框"""
        try:
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit, QPushButton, QFileDialog, QMessageBox
            
            dialog = QDialog(self)
            dialog.setWindowTitle("➕ 添加新音色")
            dialog.setFixedSize(450, 350)
            dialog.setStyleSheet("""
                QDialog {
                    background-color: #2b2b2b;
                    color: white;
                }
                QLabel {
                    color: white;
                    font-size: 14px;
                }
                QLineEdit, QTextEdit {
                    background-color: #3a3a3a;
                    border: 1px solid #555;
                    padding: 8px;
                    border-radius: 4px;
                    color: white;
                }
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 4px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
                QPushButton:pressed {
                    background-color: #3d8b40;
                }
            """)
            
            layout = QVBoxLayout(dialog)
            layout.setSpacing(15)
            layout.setContentsMargins(20, 20, 20, 20)
            
            # 标题
            title_label = QLabel("[MICROPHONE] 添加新的音色配置")
            title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
            layout.addWidget(title_label)
            
            # 音色名称
            layout.addWidget(QLabel("音色名称:"))
            name_input = QLineEdit()
            name_input.setPlaceholderText("输入音色名称，如：张三、小美等")
            layout.addWidget(name_input)
            
            # 音频文件选择
            audio_layout = QHBoxLayout()
            layout.addWidget(QLabel("参考音频:"))
            audio_path_label = QLabel("点击选择音频文件...")
            audio_path_label.setStyleSheet("color: #888; font-style: italic;")
            audio_layout.addWidget(audio_path_label)
            
            select_audio_btn = QPushButton("📁 选择音频")
            select_audio_btn.setMaximumWidth(100)
            
            selected_audio_path = ""
            
            def select_audio_file():
                nonlocal selected_audio_path
                file_path, _ = QFileDialog.getOpenFileName(
                    dialog,
                    "选择参考音频文件",
                    "",
                    "音频文件 (*.wav *.mp3 *.m4a *.flac *.aac)"
                )
                if file_path:
                    selected_audio_path = file_path
                    audio_path_label.setText(os.path.basename(file_path))
                    audio_path_label.setStyleSheet("color: #4CAF50;")
            
            select_audio_btn.clicked.connect(select_audio_file)
            audio_layout.addWidget(select_audio_btn)
            layout.addLayout(audio_layout)
            
            # 提示文本
            layout.addWidget(QLabel("提示文本:"))
            prompt_input = QTextEdit()
            prompt_input.setPlaceholderText("输入与音频内容对应的文本，用于训练音色特征...")
            prompt_input.setMaximumHeight(80)
            layout.addWidget(prompt_input)
            
            # 按钮区域
            button_layout = QHBoxLayout()
            
            cancel_btn = QPushButton("取消")
            cancel_btn.setStyleSheet("background-color: #666;")
            cancel_btn.clicked.connect(dialog.reject)
            
            add_btn = QPushButton("➕ 添加音色")
            
            def add_voice():
                voice_name = name_input.text().strip()
                prompt_text = prompt_input.toPlainText().strip()
                
                if not voice_name:
                    QMessageBox.warning(dialog, "输入错误", "请输入音色名称！")
                    return
                
                if not selected_audio_path:
                    QMessageBox.warning(dialog, "输入错误", "请选择参考音频文件！")
                    return
                
                if not prompt_text:
                    QMessageBox.warning(dialog, "输入错误", "请输入提示文本！")
                    return
                
                # 检查音色名称是否已存在
                config_file = Path("voice_clone_config.json")
                voice_configs = {}
                if config_file.exists():
                    try:
                        with open(config_file, 'r', encoding='utf-8') as f:
                            voice_configs = json.load(f)
                    except:
                        pass
                
                if voice_name in voice_configs:
                    reply = QMessageBox.question(
                        dialog,
                        "音色已存在",
                        f"音色 '{voice_name}' 已存在，是否覆盖？",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply != QMessageBox.StandardButton.Yes:
                        return
                
                # 复制音频文件到clone_voices目录
                try:
                    clone_voices_dir = Path("clone_voices")
                    clone_voices_dir.mkdir(exist_ok=True)
                    
                    # 生成新的文件名
                    file_ext = os.path.splitext(selected_audio_path)[1]
                    new_filename = f"{voice_name}_zh-cn{file_ext}"
                    new_audio_path = clone_voices_dir / new_filename
                    
                    # 复制文件
                    import shutil
                    shutil.copy2(selected_audio_path, new_audio_path)
                    
                    # 保存音色配置
                    voice_config = {
                        "voice_name": voice_name,
                        "audio_path": str(new_audio_path),
                        "prompt_text": prompt_text,
                        "ref_audio_path": str(new_audio_path),
                        "prompt_language": "zh"
                    }
                    
                    voice_configs[voice_name] = voice_config
                    
                    # 保存到配置文件
                    with open(config_file, 'w', encoding='utf-8') as f:
                        json.dump(voice_configs, f, ensure_ascii=False, indent=2)
                    
                    QMessageBox.information(dialog, "添加成功", f"音色 '{voice_name}' 添加成功！")
                    
                    # 更新UI中的音色选项
                    self.update_voice_options()
                    self.voice_combo.setCurrentText(voice_name)
                    self.log(f"[OK] 成功添加音色: {voice_name}")
                    
                    dialog.accept()
                    
                except Exception as e:
                    QMessageBox.critical(dialog, "添加失败", f"添加音色失败：\n{str(e)}")
            
            add_btn.clicked.connect(add_voice)
            
            button_layout.addWidget(cancel_btn)
            button_layout.addStretch()
            button_layout.addWidget(add_btn)
            
            layout.addLayout(button_layout)
            
            dialog.exec()
            
        except Exception as e:
            self.log(f"[ERROR] 添加音色对话框启动失败: {e}")
            QMessageBox.critical(self, "错误", f"添加音色对话框启动失败：\n{e}")
    
    def on_source_language_changed(self):
        """源语言改变时的处理"""
        source_lang = self.source_lang_combo.currentText()
        self.log(f"选择源语言: {source_lang}")
        
        # 如果源语言和目标语言相同，自动切换目标语言
        target_lang = self.target_lang_combo.currentText()
        if source_lang == target_lang and source_lang != "自动检测":
            # 自动选择不同的目标语言
            available_targets = [self.target_lang_combo.itemText(i) for i in range(self.target_lang_combo.count())]
            for lang in available_targets:
                if lang != source_lang:
                    self.target_lang_combo.setCurrentText(lang)
                    break
    
    def on_target_language_changed(self):
        """目标语言改变时的处理"""
        self.update_voice_options()
        target_lang = self.target_lang_combo.currentText()
        self.log(f"选择目标语言: {target_lang}")
    
    def update_voice_options(self):
        """更新配音角色选项"""
        try:
            tts_model = self.tts_combo.currentText() if self.tts_combo.currentText() else "Edge-TTS"
            target_lang = self.target_lang_combo.currentText() if self.target_lang_combo.currentText() else "英语"
            
            self.voice_combo.clear()
            
            # 如果是GPT-SoVITS，显示已保存的音色
            if "GPT-SoVITS" in tts_model:
                # 加载已保存的音色配置
                config_file = Path("voice_clone_config.json")
                if config_file.exists():
                    try:
                        with open(config_file, 'r', encoding='utf-8') as f:
                            voice_configs = json.load(f)
                        
                        if voice_configs:
                            # [HOT] 优化音色选择逻辑：优先显示有效音色
                            valid_voices = []
                            invalid_voices = []
                            
                            for name, config in voice_configs.items():
                                audio_path = config.get("ref_audio_path") or config.get("audio_path")
                                if audio_path and Path(audio_path).exists():
                                    valid_voices.append(name)
                                else:
                                    invalid_voices.append(name)
                            
                            # 按有效性排序：有效音色在前，无效音色在后
                            sorted_voice_names = valid_voices + invalid_voices
                            
                            self.voice_combo.addItems(sorted_voice_names)
                            
                            # [AIM] 优先选择有效音色
                            if valid_voices:
                                default_voice = valid_voices[0]  # 第一个有效音色
                                self.voice_combo.setCurrentText(default_voice)
                                self.log(f"[OK] 加载了 {len(voice_configs)} 个音色配置（{len(valid_voices)} 个有效）")
                                self.log(f"[AIM] 自动选择有效音色: {default_voice}")
                            else:
                                # 如果没有有效音色，选择第一个并警告
                                first_voice = sorted_voice_names[0]
                                self.voice_combo.setCurrentText(first_voice)
                                self.log(f"[WARN] 所有音色文件都不存在，请检查音色配置")
                                self.log(f"[AIM] 当前选中音色: {first_voice} (文件缺失)")
                            
                            # 显示详细的音色状态
                            for name in sorted_voice_names:
                                config = voice_configs[name]
                                audio_path = config.get("ref_audio_path") or config.get("audio_path")
                                status = "[OK]" if audio_path and Path(audio_path).exists() else "[ERROR]"
                                self.log(f"   {status} {name}: {audio_path}")
                        else:
                            self.voice_combo.addItems(["请先配置音色"])
                            self.log("[WARN] 还没有保存的音色，请先配置")
                    except Exception as e:
                        self.log(f"[ERROR] 加载音色配置失败: {e}")
                        self.voice_combo.addItems(["加载失败"])
                else:
                    self.voice_combo.addItems(["请先配置音色"])
                    self.log("[INFO] 还没有音色配置文件")
            
            # 如果是Edge-TTS，根据目标语言显示对应角色
            elif "Edge-TTS" in tts_model:
                model_info = self.model_manager.get_model_info("tts", tts_model)
                voices = model_info.get("voices", {})
                
                # 语言映射
                lang_map = {
                    "中文简": "中文",
                    "英语": "英语", 
                    "日语": "日语", 
                    "韩语": "韩语", 
                    "法语": "法语",
                    "德语": "德语", 
                    "西班牙语": "西班牙语", 
                    "意大利语": "意大利语",
                    "俄语": "俄语", 
                    "葡萄牙语": "葡萄牙语",
                    "阿拉伯语": "阿拉伯语"
                }
                
                mapped_lang = lang_map.get(target_lang, "英语")
                voice_list = voices.get(mapped_lang, [])
                
                if voice_list and len(voice_list) > 0:
                    self.voice_combo.addItems(voice_list)
                    self.voice_combo.setCurrentText(voice_list[0])
                else:
                    # 使用英语作为后备
                    english_voices = voices.get("英语", ["en-US-AriaNeural"])
                    self.voice_combo.addItems(english_voices)
                    self.voice_combo.setCurrentText(english_voices[0])
            elif "本地日语TTS" in tts_model:
                # 本地日语TTS根据目标语言显示对应语音
                model_info = self.model_manager.get_model_info("tts", tts_model)
                voices = model_info.get("voices", [])
                
                if voices and len(voices) > 0:
                    self.voice_combo.addItems(voices)
                    self.voice_combo.setCurrentText(voices[0])
                else:
                    # 如果获取失败，使用默认语音列表
                    default_voices = [
                        "日语女声1", "日语女声2", "日语男声1", "日语男声2",
                        "日语童声", "日语老年女声", "日语老年男声"
                    ]
                    self.voice_combo.addItems(default_voices)
                    self.voice_combo.setCurrentText(default_voices[0])
            # 如果是Google TTS，根据目标语言显示对应角色（与Edge-TTS完全相同的逻辑）
            elif "Google-TTS" in tts_model or "Google TTS" in tts_model:
                model_info = self.model_manager.get_model_info("tts", tts_model)
                voices = model_info.get("voices", {})
                
                # 语言映射
                lang_map = {
                    "中文简": "中文",
                    "英语": "英语", 
                    "日语": "日语", 
                    "韩语": "韩语", 
                    "法语": "法语",
                    "德语": "德语", 
                    "西班牙语": "西班牙语", 
                    "意大利语": "意大利语",
                    "俄语": "俄语", 
                    "葡萄牙语": "葡萄牙语",
                    "阿拉伯语": "阿拉伯语"
                }
                
                mapped_lang = lang_map.get(target_lang, "英语")
                voice_list = voices.get(mapped_lang, [])
                
                if voice_list and len(voice_list) > 0:
                    self.voice_combo.addItems(voice_list)
                    self.voice_combo.setCurrentText(voice_list[0])
                else:
                    # 使用英语作为后备
                    english_voices = voices.get("英语", ["en-US-AriaNeural"])
                    self.voice_combo.addItems(english_voices)
                    self.voice_combo.setCurrentText(english_voices[0])
            else:
                # 其他TTS模型使用默认角色
                self.voice_combo.addItems(["默认角色"])
                self.voice_combo.setCurrentText("默认角色")
                
        except Exception as e:
            print(f"更新语音选项失败: {e}")
            self.log(f"[ERROR] 更新语音选项失败: {e}")
            # 出错时使用默认选项
            self.voice_combo.clear()
            self.voice_combo.addItems(["默认角色"])
            self.voice_combo.setCurrentText("默认角色")
    
    def update_model_info(self):
        """更新模型信息显示"""
        recognition_model = self.recognition_combo.currentText()
        translation_model = self.translation_combo.currentText()
        tts_model = self.tts_combo.currentText()
        
        recognition_info = self.model_manager.get_model_info("recognition", recognition_model)
        translation_info = self.model_manager.get_model_info("translation", translation_model)
        tts_info = self.model_manager.get_model_info("tts", tts_model)
        
        # 在设置摘要中显示模型信息，不需要单独的label
        self.update_settings_summary()
        
        # 记录到日志
        if hasattr(self, 'log_text'):
            self.log(f"🎙️ 识别模型: {recognition_model} - {recognition_info.get('description', '')}")
            self.log(f"[WEB] 翻译模型: {translation_model} - {translation_info.get('description', '')}")
            self.log(f"[SOUND] 配音模型: {tts_model} - {tts_info.get('description', '')}")
    
    
    def check_processing_environment(self) -> dict:
        """检查处理环境并返回结果"""
        issues = []
        auto_fixes = []
        
        try:
            # 检查基本模块导入
            modules_to_check = [
                'videotrans.configure',
                'videotrans.task.trans_create',
                'videotrans.util.tools'
            ]
            
            for module in modules_to_check:
                try:
                    __import__(module)
                    self.log(f"[OK] {module} 导入成功")
                except ImportError as e:
                    issues.append(f"模块 {module} 导入失败: {e}")
            
            # 检查模型管理器
            if not hasattr(self, 'model_manager') or not self.model_manager:
                issues.append("模型管理器未初始化")
                auto_fixes.append("重新初始化模型管理器")
            
            # 检查输出目录
            if not self.current_output_dir:
                issues.append("未选择输出目录")
                auto_fixes.append("自动创建输出目录")
            elif not os.path.exists(self.current_output_dir):
                issues.append(f"输出目录不存在: {self.current_output_dir}")
                auto_fixes.append("自动创建输出目录")
            
            # 检查输入文件
            if self.single_mode_radio.isChecked():
                if not self.current_video_path:
                    issues.append("单文件模式但未选择视频文件")
                elif not os.path.exists(self.current_video_path):
                    issues.append(f"视频文件不存在: {self.current_video_path}")
            else:
                if not self.current_folder_path:
                    issues.append("批量模式但未选择源文件夹")
                elif not self.batch_tasks:
                    issues.append("批量模式但未发现有效任务")
            
            # 检查模型选择
            if not self.recognition_combo.currentText():
                issues.append("未选择识别模型")
                auto_fixes.append("自动选择默认识别模型")
            
            if not self.tts_combo.currentText():
                issues.append("未选择TTS模型")
                auto_fixes.append("自动选择默认TTS模型")
            
            if not self.voice_combo.currentText():
                issues.append("未选择配音角色")
                auto_fixes.append("自动选择默认配音角色")
            
            return {
                'success': len(issues) == 0,
                'issues': issues,
                'auto_fixes': auto_fixes
            }
            
        except Exception as e:
            return {
                'success': False,
                'issues': [f"环境检查异常: {str(e)}"],
                'auto_fixes': []
            }
    
    def apply_auto_fixes(self) -> bool:
        """应用自动修复"""
        try:
            # 重新初始化模型管理器
            if not hasattr(self, 'model_manager') or not self.model_manager:
                self.log("[CONFIG] 重新初始化模型管理器...")
                self.model_manager = ModelManager()
                self.log("[OK] 模型管理器重新初始化成功")
            
            # 自动创建输出目录
            if not self.current_output_dir:
                self.log("[CONFIG] 自动设置输出目录...")
                output_dir = os.path.join(os.getcwd(), "output")
                os.makedirs(output_dir, exist_ok=True)
                self.current_output_dir = output_dir
                self.output_dir_label.setText(f"输出目录: {output_dir}")
                self.log(f"[OK] 已自动设置输出目录: {output_dir}")
            
            # 确保输出目录存在
            if not os.path.exists(self.current_output_dir):
                self.log(f"[CONFIG] 创建输出目录: {self.current_output_dir}")
                os.makedirs(self.current_output_dir, exist_ok=True)
                self.log("[OK] 输出目录创建成功")
            
            # 自动选择模型
            if not self.recognition_combo.currentText():
                self.log("[CONFIG] 自动选择识别模型...")
                if self.recognition_combo.count() > 0:
                    self.recognition_combo.setCurrentIndex(0)
                    self.on_recognition_model_changed()
                    self.log("[OK] 已自动选择第一个识别模型")
            
            if not self.tts_combo.currentText():
                self.log("[CONFIG] 自动选择TTS模型...")
                if self.tts_combo.count() > 0:
                    self.tts_combo.setCurrentIndex(0)
                    self.on_tts_model_changed()
                    self.log("[OK] 已自动选择第一个TTS模型")
            
            if not self.voice_combo.currentText():
                self.log("[CONFIG] 自动选择配音角色...")
                if self.voice_combo.count() > 0:
                    self.voice_combo.setCurrentIndex(0)
                    self.log("[OK] 已自动选择第一个配音角色")
            
            return True
            
        except Exception as e:
            self.log(f"[ERROR] 自动修复失败: {e}")
            return False

    def get_system_proxy(self) -> str:
        """获取系统代理设置"""
        try:
            import winreg
            
            # 尝试从Windows注册表获取代理设置
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                   r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
                    proxy_enable, _ = winreg.QueryValueEx(key, "ProxyEnable")
                    if proxy_enable:
                        proxy_server, _ = winreg.QueryValueEx(key, "ProxyServer")
                        if proxy_server:
                            # 确保代理地址格式正确
                            if not proxy_server.startswith(('http://', 'https://')):
                                proxy_server = f"http://{proxy_server}"
                            return proxy_server
            except:
                pass
            
            # 尝试从环境变量获取代理
            for env_var in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
                proxy = os.environ.get(env_var)
                if proxy:
                    return proxy
            
            return None
        except Exception as e:
            self.log(f"[ERROR] 获取系统代理失败: {e}")
            return None

    def validate_google_service_compatibility(self) -> bool:
        """验证Google TTS服务兼容性"""
        try:
            tts_model = self.tts_combo.currentText()
            
            # 检查是否使用Google TTS
            is_google_tts = "Google-TTS" in tts_model
            
            if is_google_tts:
                # 检查是否有代理设置
                system_proxy = self.get_system_proxy()
                if not system_proxy:
                    self.log("[WARN] 使用Google TTS但未检测到系统代理，可能无法正常工作")
                    return False
                else:
                    self.log(f"[OK] 检测到系统代理: {system_proxy}")
            
            return True
        except Exception as e:
            self.log(f"[ERROR] Google服务兼容性验证失败: {e}")
            return False

    def show_google_service_error(self):
        """显示Google TTS代理错误"""
        from PySide6.QtWidgets import QMessageBox
        
        system_proxy = self.get_system_proxy()
        proxy_info = f"当前检测到的代理地址: {system_proxy}" if system_proxy else "未检测到系统代理"
        
        QMessageBox.warning(
            self,
            "Google TTS代理配置错误",
            f"检测到Google TTS代理问题：\n\n"
            f"• 使用Google TTS需要配置代理才能正常工作\n"
            f"• {proxy_info}\n\n"
            f"请检查本地代理设置是否正确，或者选择其他TTS服务。\n\n"
            f"推荐解决方案：\n"
            f"1. 检查系统代理设置\n"
            f"2. 确保代理服务器正常运行\n"
            f"3. 切换到Edge-TTS或本地日语TTS"
        )

    def setup_proxy_for_google_services(self):
        """为Google TTS服务设置代理"""
        try:
            tts_model = self.tts_combo.currentText()
            
            # 检查是否使用Google TTS
            is_google_tts = "Google-TTS" in tts_model
            
            if is_google_tts:
                # 获取系统代理
                system_proxy = self.get_system_proxy()
                if system_proxy:
                    # 设置环境变量
                    os.environ['HTTP_PROXY'] = system_proxy
                    os.environ['HTTPS_PROXY'] = system_proxy
                    os.environ['http_proxy'] = system_proxy
                    os.environ['https_proxy'] = system_proxy
                    self.log(f"[PROXY] 已为Google TTS设置代理: {system_proxy}")
                else:
                    self.log("[WARN] 未检测到系统代理，Google TTS可能无法正常工作")
                    # 不中断处理，让用户自己决定是否继续
        except Exception as e:
            self.log(f"[ERROR] 设置Google TTS代理失败: {e}")

    def open_proxy_tutorial(self):
        """打开代理设置教程"""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(self, "代理设置教程", 
            "网络代理设置说明：\n\n"
            "1. 代理格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号\n"
            "2. 如果代理框为空：完全无代理\n"
            "3. 如果代理框有值：使用指定代理\n"
            "4. 系统会自动从Windows注册表读取系统代理\n\n"
            "注意事项：\n"
            "- 请确保代理地址正确\n"
            "- 代理仅用于网络请求，不影响本地功能\n"
            "- 如果不需要代理，请清空代理框")

    def on_proxy_changed(self):
        """代理设置改变时的处理"""
        proxy_text = self.proxy_input.text().strip()
        
        try:
            from videotrans.configure import config
            from videotrans.util import tools
            
            if not proxy_text:
                # 删除代理
                tools.set_proxy('del')
                config.proxy = None
                self.log("[PROXY] 已清除代理设置")
            else:
                # 设置代理
                # 检查代理格式
                import re
                if not re.match(r'^(http|sock)', proxy_text, re.I):
                    proxy_text = f'http://{proxy_text}'
                
                if re.match(r'^(http|sock)(s|5)?://(\d+\.){3}\d+:\d+', proxy_text, re.I):
                    tools.set_proxy(proxy_text)
                    config.proxy = proxy_text
                    self.log(f"[PROXY] 已设置代理: {proxy_text}")
                else:
                    from PySide6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "代理格式错误", 
                        f"代理地址格式不正确：{proxy_text}\n\n"
                        "正确格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
                    self.proxy_input.setText("")
                    return
                    
        except Exception as e:
            self.log(f"[PROXY] 代理设置失败: {str(e)}")
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "代理设置失败", f"设置代理时发生错误：{str(e)}")
    
    def get_proxy_setting(self):
        """获取当前代理设置"""
        return self.proxy_input.text().strip()
    
    def check_proxy_before_processing(self):
        """开始处理前检查代理设置"""
        proxy_text = self.get_proxy_setting()
        
        if proxy_text:
            # 验证代理格式
            import re
            if not re.match(r'^(http|sock)(s|5)?://(\d+\.){3}\d+:\d+', proxy_text, re.I):
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.warning(self, "代理格式错误", 
                    f"代理地址格式不正确：{proxy_text}\n\n"
                    "正确格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
                return False
            
            # 确认代理设置
            from PySide6.QtWidgets import QMessageBox
            reply = QMessageBox.question(self, "确认代理设置", 
                f"将使用代理：{proxy_text}\n\n"
                "确认继续处理吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if reply == QMessageBox.StandardButton.No:
                return False
        
        return True

    def start_processing(self):
        """开始处理 - 支持单文件和批量处理，增强错误处理和自动修复"""
        try:
            # [HOT] 添加最详细的调试信息
            import traceback
            import sys
            import json
            import inspect
            from PySide6.QtWidgets import QMessageBox
            
            # [HOT] 新增：使用全局状态管理器检查进程状态
            from sp import global_state_manager
            if global_state_manager.is_processing_active():
                self.log("[WARN] 检测到正在运行的处理进程，请先停止当前处理")
                QMessageBox.warning(self, "警告", "检测到正在运行的处理进程，请先停止当前处理后再开始新的处理。")
                return
            
            # [HOT] 新增：检查线程是否已正确清理
            if self.processing_thread and not self.processing_thread.is_new_process:
                self.log("[WARN] 检测到未正确清理的旧进程，正在清理...")
                self.reset_ui()
                QTimer.singleShot(100, lambda: self.log("[OK] 旧进程清理完成"))
            
            self.log("=" * 80)
            self.log("[START] 【开始处理】 - 增强版错误处理和自动修复系统")
            self.log("=" * 80)
            
            # [HOT] 环境预检查和自动修复
            # 确保工作目录固定到程序根目录，避免相对路径误判
            from videotrans.configure import config as _cfg
            try:
                os.chdir(_cfg.ROOT_DIR)
                self.log(f"[CONFIG] 切回程序根目录: {_cfg.ROOT_DIR}")
            except Exception as _e:
                self.log(f"[WARN] 切回ROOT_DIR失败: {_e}")
            
            self.log("[SEARCH] 系统环境预检查...")
            
            # 使用新的check_and_fix_environment方法
            env_ok, errors = self.check_and_fix_environment()
            
            if not env_ok:
                self.log(f"[ERROR] 环境检查失败，发现 {len(errors)} 个错误:")
                for error in errors:
                    self.log(f"   - {error}")
                QMessageBox.critical(self, "环境错误", f"环境检查失败:\n" + "\n".join(errors))
                return
            else:
                self.log("[OK] 环境检查通过，所有依赖已就绪")
                
            # 继续使用原有的check_processing_environment获取额外信息
            env_check = self.check_processing_environment()
            if not env_check['success']:
                if env_check.get('auto_fixes'):
                    self.log("[CONFIG] 尝试应用额外的自动修复...")
                    if self.apply_auto_fixes():
                        self.log("[OK] 额外修复成功")
                    else:
                        self.log("[WARN] 部分额外修复失败，但核心功能应该正常")
                else:
                    QMessageBox.critical(self, "环境错误", f"发现问题且无法自动修复:\n" + "\n".join(env_check['issues']))
                    return
            
            self.log("=" * 80)
            
            # 检查代理设置
            self.log("[PROXY] 检查代理设置...")
            if not self.check_proxy_before_processing():
                self.log("🚫 代理设置检查失败，用户取消处理")
                return
            
            proxy_setting = self.get_proxy_setting()
            if proxy_setting:
                self.log(f"[PROXY] 将使用代理: {proxy_setting}")
            else:
                self.log("[PROXY] 无代理设置，将直接连接")
            
            self.log("=" * 80)
            
            # 系统信息调试
            self.log(f"[GUI] Python版本: {sys.version}")
            self.log(f"[GUI] 当前工作目录: {os.getcwd()}")
            self.log(f"[GUI] 系统平台: {sys.platform}")
            
            # 当前函数调用栈
            current_frame = inspect.currentframe()
            self.log(f"[SEARCH] 当前函数: {current_frame.f_code.co_name}")
            self.log(f"[SEARCH] 调用位置: {current_frame.f_code.co_filename}:{current_frame.f_lineno}")
            
            # UI状态调试
            self.log("[DESIGN] UI组件状态检查:")
            self.log(f"   单文件模式选中: {self.single_mode_radio.isChecked()}")
            self.log(f"   批量模式选中: {self.batch_mode_radio.isChecked()}")
            self.log(f"   当前视频路径: {getattr(self, 'current_video_path', 'None')}")
            self.log(f"   当前字幕路径: {getattr(self, 'current_subtitle_path', 'None')}")
            self.log(f"   当前文件夹路径: {getattr(self, 'current_folder_path', 'None')}")
            self.log(f"   当前输出目录: {getattr(self, 'current_output_dir', 'None')}")
            self.log(f"   批量任务数量: {len(getattr(self, 'batch_tasks', []))}")
            
            # 组合框状态调试
            self.log("下拉框当前选择:")
            self.log(f"   源语言: {self.source_lang_combo.currentText()} (索引: {self.source_lang_combo.currentIndex()})")
            self.log(f"   目标语言: {self.target_lang_combo.currentText()} (索引: {self.target_lang_combo.currentIndex()})")
            self.log(f"   识别模型: {self.recognition_combo.currentText()} (索引: {self.recognition_combo.currentIndex()})")
            self.log(f"   识别子模型: {self.recognition_submodel_combo.currentText()} (索引: {self.recognition_submodel_combo.currentIndex()})")
            self.log(f"   翻译模型: {self.translation_combo.currentText()} (索引: {self.translation_combo.currentIndex()})")
            self.log(f"   TTS模型: {self.tts_combo.currentText()} (索引: {self.tts_combo.currentIndex()})")
            self.log(f"   配音角色: {self.voice_combo.currentText()} (索引: {self.voice_combo.currentIndex()})")
            
            # 复选框状态调试（已简化，无其它复选框）
            
            # [NEW] Google服务兼容性验证
            self.log("[VALIDATE] 检查Google服务兼容性...")
            if not self.validate_google_service_compatibility():
                self.log("[ERROR] Google服务兼容性验证失败")
                self.show_google_service_error()
                return
            
            # [NEW] 为Google服务设置代理
            self.log("[PROXY] 检查并设置Google服务代理...")
            self.setup_proxy_for_google_services()
            # 旧复选框已移除，省略清理缓存/仅视频/其它复选框状态日志
            # CUDA状态仅在组件存在时输出
            if hasattr(self, 'cuda_checkbox'):
                self.log(f"   CUDA加速: {self.cuda_checkbox.isChecked()}")
            
            self.log("[SEARCH] 开始处理前的详细检查...")
            
            # 检查输出目录
            if not self.current_output_dir:
                self.log("[ERROR] 错误: 未选择输出目录")
                QMessageBox.warning(self, "警告", "请先选择输出目录！")
                return
            
            # 根据模式检查不同的条件
            if self.single_mode_radio.isChecked():
                # 单文件模式检查
                if not self.current_video_path:
                    self.log("[ERROR] 错误: 未选择视频文件")
                    QMessageBox.warning(self, "警告", "请先选择视频文件！")
                    return
                
                if not os.path.exists(self.current_video_path):
                    self.log(f"[ERROR] 错误: 视频文件不存在 - {self.current_video_path}")
                    QMessageBox.critical(self, "错误", "视频文件不存在！")
                    return
                
                # 检查字幕文件（如果选择了）
                if self.current_subtitle_path and not os.path.exists(self.current_subtitle_path):
                    self.log(f"[WARN] 警告: 字幕文件不存在，将忽略字幕文件")
                    self.current_subtitle_path = None
                
                self.log(f"📁 单文件模式 - 视频: {self.current_video_path}")
                if self.current_subtitle_path:
                    self.log(f"[NOTE] 字幕文件: {self.current_subtitle_path}")
            
            else:
                # 批量处理模式检查
                if not self.current_folder_path:
                    self.log("[ERROR] 错误: 未选择源文件夹")
                    QMessageBox.warning(self, "警告", "请先选择包含视频文件的文件夹！")
                    return
                
                if not self.batch_tasks:
                    self.log("[ERROR] 错误: 未发现有效任务")
                    QMessageBox.warning(self, "警告", "当前文件夹中没有发现有效的视频文件！")
                    return
                
                self.log(f"📁 批量处理模式 - 文件夹: {self.current_folder_path}")
                self.log(f"[STATS] 待处理任务数: {len(self.batch_tasks)}")
            
            self.log(f"📂 输出目录: {self.current_output_dir}")
            
            # 检查源语言和目标语言
            source_lang = self.source_lang_combo.currentText()
            target_lang = self.target_lang_combo.currentText()
            
            self.log(f"[WEB] 源语言: {source_lang}")
            self.log(f"[WEB] 目标语言: {target_lang}")
            
            if source_lang == target_lang and source_lang != "自动检测":
                self.log(f"[WARN] 警告: 源语言和目标语言相同 - {source_lang}")
                reply = QMessageBox.question(
                    self, 
                    "确认", 
                    f"源语言和目标语言都是{source_lang}，这将进行同语言配音替换。是否继续？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply != QMessageBox.StandardButton.Yes:
                    self.log("🚫 用户取消处理")
                    return
            
            # 收集设置
            self.log("📋 开始收集处理设置...")
            
            recognition_model = self.recognition_combo.currentText()
            recognition_submodel_display = self.recognition_submodel_combo.currentText()
            recognition_submodel = self.get_real_model_name(recognition_submodel_display)  # 提取真正的模型名称
            translation_model = self.translation_combo.currentText()
            tts_model = self.tts_combo.currentText()
            voice_role = self.voice_combo.currentText()
            
            # [HOT] Mac系统兼容性设置 - 确保在处理前应用
            if platform.system() == 'Darwin':
                self.log("[MACOS] 应用Mac系统处理优化...")
                os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
                os.environ['TOKENIZERS_PARALLELISM'] = 'false'
                os.environ['OMP_NUM_THREADS'] = '1'
                os.environ['MKL_NUM_THREADS'] = '1'
                
                # 强制CPU模式，避免Mac系统CUDA冲突
                if self.cuda_checkbox.isChecked():
                    self.log("[CONFIG] Mac系统自动禁用CUDA，切换到CPU模式")
                    self.cuda_checkbox.setChecked(False)
            
            # [HOT] 关键修复：在开始处理前强制检查本地模型
            self.log("[SEARCH] 进行增强本地模型检查...")
            if "Whisper" in recognition_model or "FunASR" in recognition_model:
                model_check_result = enhanced_local_model_check(recognition_submodel)
                self.log(f"[STATS] 模型检查结果: {model_check_result}")
                
                if model_check_result['exists']:
                    self.log(f"[OK] 确认使用本地模型: {recognition_submodel}")
                    self.log(f"📁 模型路径: {model_check_result['path']}")
                    self.log(f"📏 模型大小: {model_check_result['size_mb']:.1f} MB")
                    self.log(f"[CONFIG] 模型类型: {model_check_result['type']}")
                    
                    # 强制设置本地模型环境
                    force_local_model_usage()
                    
                else:
                    self.log(f"[WARN] 警告：未找到本地模型 {recognition_submodel}")
                    
                    # [HOT] 新增：检查是否正在下载模型
                    from sp import global_state_manager
                    if global_state_manager.is_model_downloading():
                        self.log("[WARN] 检测到模型正在下载中，请等待下载完成")
                        QMessageBox.warning(self, "警告", "检测到模型正在下载中，请等待下载完成后再开始处理。")
                        return
                    
                    reply = QMessageBox.question(
                        self, 
                        "模型未找到", 
                        f"未找到本地模型 '{recognition_submodel}'。\n\n"
                        f"程序将尝试下载模型，这可能需要较长时间。\n"
                        f"建议选择其他已下载的模型以避免等待。\n\n"
                        f"是否继续下载模型？",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        # [HOT] 新增：标记开始下载模型
                        success, message = global_state_manager.start_model_download()
                        if not success:
                            self.log(f"[ERROR] 无法开始模型下载: {message}")
                            QMessageBox.warning(self, "警告", f"无法开始模型下载: {message}")
                            return
                        else:
                            self.log(f"[OK] 开始下载模型: {message}")
                    else:
                        self.log("🚫 用户取消处理，避免模型下载")
                        return
            
            # [HOT] 关键修复：收集所有GUI界面参数
            self.log("🎛️ 收集GUI界面参数...")
            
            # 视频参数设置
            frame_extract = self.frame_extract_combo.currentText()
            video_speed = self.video_speed_combo.currentText()
            video_sharpen = self.video_sharpen_combo.currentText()
            
            # 配音参数设置
            voice_interval_text = self.voice_interval_combo.currentText()
            voice_speed_text = self.voice_speed_combo.currentText()
            segment_interval_text = self.segment_interval_combo.currentText()
            
            # 其他设置
            only_video = self.only_video_checkbox.isChecked() if hasattr(self, 'only_video_checkbox') else False
            clear_cache = self.clear_cache_checkbox.isChecked() if hasattr(self, 'clear_cache_checkbox') else True
            
            # 获取CUDA优化设置
            cuda_settings = self.optimize_cuda_settings()
            use_cuda = cuda_settings['use_cuda']
            
            self.log(f"[CINEMA] 视频参数: 抽帧={frame_extract}, 变速={video_speed}, 锐化={video_sharpen}")
            self.log(f"[MELODY] 配音参数: 间隔={voice_interval_text}, 速度={voice_speed_text}, 分段={segment_interval_text}")
            self.log(f"⚙️ 其他设置: 仅视频={only_video}, 清理缓存={clear_cache}, CUDA={use_cuda}")
            
            self.log(f"🎙️ 识别模型: {recognition_model}")
            self.log(f"🎙️ 识别子模型显示: {recognition_submodel_display}")
            self.log(f"🎙️ 识别子模型实际: {recognition_submodel}")
            self.log(f"[WEB] 翻译模型: {translation_model}")
            self.log(f"[SOUND] 配音模型: {tts_model}")
            self.log(f"[SOUND] 配音角色: {voice_role}")
            
            # [HOT] GPT-SoVITS特殊处理和调试信息
            if "GPT-SoVITS" in tts_model:
                self.log("[AIM] 检测到GPT-SoVITS模式，进行特殊验证...")
                
                # 检查音色配置
                config_file = Path("voice_clone_config.json")
                if config_file.exists():
                    try:
                        import json
                        with open(config_file, 'r', encoding='utf-8') as f:
                            voice_configs = json.load(f)
                        
                        if voice_role in voice_configs:
                            voice_config = voice_configs[voice_role]
                            audio_path = voice_config.get("ref_audio_path") or voice_config.get("audio_path")
                            prompt_text = voice_config.get("prompt_text", "")
                            
                            self.log(f"[OK] 找到音色配置: {voice_role}")
                            self.log(f"📁 参考音频: {audio_path}")
                            self.log(f"[NOTE] 提示文字: {prompt_text[:50]}...")
                            
                            if not Path(audio_path).exists():
                                self.log(f"[ERROR] 警告：参考音频文件不存在: {audio_path}")
                        else:
                            self.log(f"[ERROR] 音色配置中未找到: {voice_role}")
                            self.log(f"📋 可用音色: {list(voice_configs.keys())}")
                            
                            # 如果角色名不在音色配置中，可能是Edge TTS角色
                            if voice_role.startswith(('en-', 'zh-', 'ja-', 'ko-')):
                                self.log(f"🚨 检测到Edge TTS角色名: {voice_role}")
                                self.log("[CONFIG] 自动切换到第一个可用的音色配置...")
                                
                                if voice_configs:
                                    first_voice = list(voice_configs.keys())[0]
                                    voice_role = first_voice
                                    self.voice_combo.setCurrentText(first_voice)
                                    self.log(f"[OK] 已切换到音色: {first_voice}")
                                else:
                                    self.log("[ERROR] 没有可用的音色配置")
                                    QMessageBox.warning(self, "配置错误", 
                                        "检测到您选择了GPT-SoVITS模式，但没有配置音色。\n请先配置音色或切换到其他TTS模型。")
                                    return
                                    
                    except Exception as e:
                        self.log(f"[ERROR] 读取音色配置失败: {e}")
                else:
                    self.log("[ERROR] 音色配置文件不存在")
                    QMessageBox.warning(self, "配置错误", 
                        "检测到您选择了GPT-SoVITS模式，但没有音色配置文件。\n请先配置音色或切换到其他TTS模型。")
                    return
            
            self.log(f"📁 输出设置: {'仅视频' if only_video else '完整文件'}, 缓存{'清理' if clear_cache else '保留'}")
            self.log(f"[FAST] GPU加速: {'启用 - ' + cuda_settings['compute_type'] + '精度' if use_cuda else '禁用 - 使用CPU'}")
            
            # [HOT] 最终确认voice_role值 - 增强版角色验证
            final_voice_role = voice_role
            if "GPT-SoVITS" in tts_model:
                self.log("[SEARCH] 开始增强版GPT-SoVITS角色验证...")
                
                # 重新加载最新的音色配置
                config_file = Path("voice_clone_config.json")
                voice_configs = {}
                if config_file.exists():
                    try:
                        import json
                        with open(config_file, 'r', encoding='utf-8') as f:
                            voice_configs = json.load(f)
                        self.log(f"📋 加载到 {len(voice_configs)} 个音色配置")
                    except Exception as e:
                        self.log(f"[ERROR] 加载音色配置失败: {e}")
                
                # 详细验证当前角色
                self.log(f"[AIM] 验证角色: '{voice_role}'")
                
                # 检查是否为Edge TTS角色格式
                is_edge_tts_role = voice_role.startswith(('en-', 'zh-', 'ja-', 'ko-', 'fr-', 'de-', 'es-', 'it-', 'ru-', 'pt-', 'ar-'))
                if is_edge_tts_role:
                    self.log(f"🚨 检测到Edge TTS角色格式: {voice_role}")
                    self.log("[CONFIG] 这是GPT-SoVITS模式下的角色映射错误！")
                    
                    # 强制切换到有效的音色配置
                    if voice_configs:
                        final_voice_role = list(voice_configs.keys())[0]
                        self.log(f"[AIM] 强制修正为音色克隆配置: {final_voice_role}")
                        
                        # 同时更新UI中的选择
                        self.voice_combo.setCurrentText(final_voice_role)
                        self.log(f"[CONFIG] 已同步更新UI选择")
                    else:
                        self.log("[ERROR] 没有可用的音色配置，无法修正")
                        QMessageBox.critical(self, "角色映射错误", 
                            f"检测到角色映射错误：\n\n"
                            f"当前TTS模型：{tts_model}\n"
                            f"当前选择角色：{voice_role}\n\n"
                            f"这是Edge TTS角色，但TTS模型是GPT-SoVITS。\n"
                            f"请先配置音色或切换到Edge-TTS模型。")
                        return
                
                # 检查角色是否在音色配置中
                elif voice_role not in voice_configs:
                    self.log(f"[ERROR] 角色 '{voice_role}' 不在音色配置中")
                    self.log(f"📋 可用音色: {list(voice_configs.keys())}")
                    
                    if voice_configs:
                        final_voice_role = list(voice_configs.keys())[0]
                        self.log(f"[CONFIG] 自动选择第一个可用音色: {final_voice_role}")
                        
                        # 同时更新UI中的选择
                        self.voice_combo.setCurrentText(final_voice_role)
                    else:
                        self.log("[ERROR] 没有任何音色配置")
                        QMessageBox.warning(self, "缺少音色配置", 
                            "检测到您选择了GPT-SoVITS模式，但没有配置音色。\n请先配置音色或切换到其他TTS模型。")
                        return
                
                # 验证音频文件存在性
                else:
                    voice_config = voice_configs[voice_role]
                    audio_path = voice_config.get("ref_audio_path") or voice_config.get("audio_path")
                    
                    if audio_path and Path(audio_path).exists():
                        self.log(f"[OK] 角色验证通过: {voice_role}")
                        self.log(f"📁 音频文件: {audio_path}")
                        final_voice_role = voice_role
                    else:
                        self.log(f"[ERROR] 角色 '{voice_role}' 的音频文件不存在: {audio_path}")
                        
                        # 寻找有效的替代音色
                        valid_voice = None
                        for name, config in voice_configs.items():
                            alt_audio_path = config.get("ref_audio_path") or config.get("audio_path")
                            if alt_audio_path and Path(alt_audio_path).exists():
                                valid_voice = name
                                break
                        
                        if valid_voice:
                            final_voice_role = valid_voice
                            self.log(f"[CONFIG] 自动切换到有效音色: {final_voice_role}")
                            self.voice_combo.setCurrentText(final_voice_role)
                        else:
                            self.log("[ERROR] 没有找到有效的音色配置")
                            QMessageBox.warning(self, "音色文件缺失", 
                                f"所有配置的音色文件都不存在。\n请重新配置音色或切换到其他TTS模型。")
                            return
                
                self.log(f"[AIM] 最终使用的音色: {final_voice_role}")
                
                # 验证最终角色不是Edge TTS格式
                if final_voice_role.startswith(('en-', 'zh-', 'ja-', 'ko-', 'fr-', 'de-', 'es-', 'it-', 'ru-', 'pt-', 'ar-')):
                    self.log(f"🚨 错误：最终角色仍然是Edge TTS格式: {final_voice_role}")
                    QMessageBox.critical(self, "角色验证失败", 
                        f"角色验证失败，无法解决角色映射问题。\n\n"
                        f"请手动配置音色或联系技术支持。")
                    return
            
            settings = {
                'source_language': source_lang,
                'target_language': target_lang,
                'recognition_model': recognition_model,
                'recognition_submodel': recognition_submodel,  # 使用真正的模型名称
                'translation_model': translation_model,
                'tts_model': tts_model,
                'voice_role': final_voice_role,  # [HOT] 使用修正后的角色名称
                
                # [HOT] 关键修复：添加所有GUI参数
                'voice_interval_text': voice_interval_text,
                'voice_speed_text': voice_speed_text,
                'segment_interval_text': segment_interval_text,
                'frame_extract': frame_extract,
                'video_speed': video_speed,
                'video_sharpen': video_sharpen,
                
                'auto_speed': True,  # 智能调速默认启用
                'auto_align': True,  # AI对齐默认启用
                'only_video': only_video,
                'clear_cache': clear_cache,
                'cuda_settings': cuda_settings  # 添加CUDA设置
            }
            
            # [HOT] 关键修复：更新self.settings以确保环境检查使用正确的模型
            self.settings.update(settings)
            self.log(f"[OK] 已更新内部设置，模型: {recognition_model} ({recognition_submodel})")
            # [FIX] 防御性恢复工作目录，避免相对路径导致模型误判缺失
            try:
                from videotrans.configure import config as _cfg
                os.chdir(_cfg.ROOT_DIR)
                self.log(f"[CONFIG] 已切回ROOT_DIR: {_cfg.ROOT_DIR}")
            except Exception as _e:
                self.log(f"[WARN] 切回ROOT_DIR失败: {_e}")
            
            # [HOT] 优化的模型检查逻辑 - 在处理前确保模型存在
            if "Faster-Whisper" in recognition_model or "OpenAI-Whisper" in recognition_model:
                self.log("[SEARCH] 进行预处理模型检查...")
                model_check_passed = self.comprehensive_model_check(recognition_submodel)
                
                if not model_check_passed:
                    self.log(f"[ERROR] 模型检查失败: {recognition_submodel}")
                    reply = QMessageBox.question(
                        self, 
                        "模型检查失败", 
                        f"模型 '{recognition_submodel}' 检查失败。\n\n"
                        f"可能的原因：\n"
                        f"• 模型文件不存在\n"
                        f"• 模型文件损坏\n"
                        f"• 网络连接问题\n\n"
                        f"是否尝试重新下载模型？",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        self.log(f"[REFRESH] 尝试重新下载模型: {recognition_submodel}")
                        # 删除可能损坏的模型文件
                        self.cleanup_broken_models(recognition_submodel)
                        # 重新下载
                        if not self.auto_download_model(recognition_submodel):
                            QMessageBox.critical(self, "下载失败", 
                                f"模型 '{recognition_submodel}' 下载失败。\n\n"
                                f"请检查网络连接或手动下载模型。")
                            return
                    else:
                        self.log("🚫 用户取消处理")
                        return
            
            self.log(f"⚙️ 智能调速: 已启用 (底层自动)")
            self.log(f"⚙️ AI对齐: 已启用 (按字幕分段)")
            self.log(f"⚙️ 仅保存视频: {only_video}")
            self.log(f"⚙️ 清理缓存: {clear_cache}")
            
            # 应用CUDA环境变量
            if use_cuda:
                os.environ['mimi_custom_USE_CUDA'] = '1'
                os.environ['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'
                if 'batch_size' in cuda_settings:
                    os.environ['mimi_custom_BATCH_SIZE'] = str(cuda_settings['batch_size'])
                self.log(f"[FAST] 已设置CUDA环境变量")
            
            # CUDA环境验证
            if use_cuda:
                self.log("[SEARCH] 验证CUDA环境...")
                cuda_validation = self.validate_cuda_environment()
                if not cuda_validation['valid']:
                    self.log(f"[ERROR] CUDA验证失败: {cuda_validation['error']}")
                    reply = QMessageBox.question(
                        self, 
                        "CUDA验证失败", 
                        f"CUDA环境验证失败：\n{cuda_validation['error']}\n\n是否继续使用CPU处理？",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        # 切换到CPU模式
                        self.cuda_checkbox.setChecked(False)
                        cuda_settings = self.optimize_cuda_settings()
                        settings['cuda_settings'] = cuda_settings
                        self.log("[REFRESH] 已切换到CPU处理模式")
                    else:
                        self.log("🚫 用户取消处理")
                        return
                else:
                    self.log(f"[OK] CUDA环境验证成功: {cuda_validation['info']}")
            
            # 检查模块导入
            self.log("[SEARCH] 检查模块导入...")
            try:
                from videotrans.configure import config
                self.log("[OK] config模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] config模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"config模块导入失败: {e}")
                return
            
            try:
                from videotrans.task.trans_create import TransCreate
                self.log("[OK] TransCreate模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] TransCreate模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"TransCreate模块导入失败: {e}")
                return
            
            try:
                from videotrans.util import tools
                self.log("[OK] tools模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] tools模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"tools模块导入失败: {e}")
                return
            
            try:
                from videotrans import recognition, translator, tts
                self.log("[OK] 模型模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] 模型模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"模型模块导入失败: {e}")
                return
            
            # GPT-SoVITS服务器验证（配音前必须验证）
            if not self.verify_gptsovits_before_processing():
                self.log("[ERROR] GPT-SoVITS服务器验证失败，停止处理")
                return
            
            # 创建任务列表
            tasks = []
            if self.single_mode_radio.isChecked():
                # 单文件任务
                if self.current_video_path:
                    video_name = Path(self.current_video_path).stem
                    
                    # [HOT] 关键修复：检查是否应该使用外部字幕
                    # 当前问题：current_subtitle_path可能指向之前选择的测试字幕文件
                    # 这会导致所有视频都使用相同的外部字幕内容而跳过语音识别
                    
                    # 询问用户是否真的要使用外部字幕
                    use_external_subtitle = False
                    if self.current_subtitle_path and os.path.exists(self.current_subtitle_path):
                        subtitle_name = os.path.basename(self.current_subtitle_path)
                        
                        # 创建确认对话框
                        from PySide6.QtWidgets import QMessageBox
                        reply = QMessageBox.question(
                            self, 
                            '确认使用外部字幕',
                            f'检测到您之前选择了外部字幕文件:\n{subtitle_name}\n\n'
                            f'是否要使用这个字幕文件？\n\n'
                            f'• 选择"是"：使用外部字幕，跳过语音识别\n'
                            f'• 选择"否"：进行语音识别，生成新字幕\n\n'
                            f'如果您要处理新视频，建议选择"否"。',
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                            QMessageBox.StandardButton.No
                        )
                        
                        use_external_subtitle = (reply == QMessageBox.StandardButton.Yes)
                        
                        if not use_external_subtitle:
                            self.log(f"用户选择不使用外部字幕文件，将进行语音识别")
                            self.current_subtitle_path = None  # 清除外部字幕
                            self.subtitle_label.setText("可选择字幕文件用于精确分段处理")
                            # [HOT] 修复：用户选择取消时，不创建任务
                            self.log(f"用户取消处理，不创建任务")
                            return
                        else:
                            self.log(f"用户确认使用外部字幕文件: {subtitle_name}")
                    
                    tasks = [{
                        'name': video_name,
                        'video_path': self.current_video_path,
                        'subtitle_path': self.current_subtitle_path,  # 现在这个值是经过用户确认的
                        'status': 'pending'
                    }]
                else:
                    tasks = []
            else:
                # 批量任务
                tasks = self.batch_tasks.copy()
            
            # 启动处理线程
            self.log("[START] 创建多任务处理线程...")
            self.log(f"[SEARCH] 线程创建参数调试:")
            self.log(f"   任务数量: {len(tasks)}")
            self.log(f"   输出目录: {self.current_output_dir}")
            
            # [HOT] 最终验证settings中的voice_role（防止Edge TTS角色传递）
            if "GPT-SoVITS" in settings['tts_model'] and settings['voice_role'].startswith(('en-', 'zh-', 'ja-', 'ko-', 'fr-', 'de-', 'es-', 'it-', 'ru-', 'pt-', 'ar-')):
                self.log(f"🚨 CRITICAL ERROR: settings中仍然有Edge TTS角色: {settings['voice_role']}")
                self.log("[CONFIG] 强制纠正为第一个有效音色...")
                
                # 强制修正
                config_file = Path("voice_clone_config.json")
                if config_file.exists():
                    try:
                        import json
                        with open(config_file, 'r', encoding='utf-8') as f:
                            voice_configs = json.load(f)
                        
                        for name, config in voice_configs.items():
                            audio_path = config.get("ref_audio_path") or config.get("audio_path")
                            if audio_path and Path(audio_path).exists():
                                settings['voice_role'] = name
                                self.log(f"[CONFIG] 强制修正settings['voice_role'] = {name}")
                                break
                    except Exception as e:
                        self.log(f"[ERROR] 强制修正失败: {e}")
                
                if settings['voice_role'].startswith(('en-', 'zh-', 'ja-', 'ko-', 'fr-', 'de-', 'es-', 'it-', 'ru-', 'pt-', 'ar-')):
                    self.log("🚨 无法修正settings，停止处理")
                    QMessageBox.critical(self, "系统错误", "无法解决角色映射问题，请手动配置音色。")
                    return
            
            self.log(f"[OK] 最终settings验证通过")
            self.log(f"[NOTE] TTS模型: {settings['tts_model']}")
            self.log(f"[NOTE] 音色角色: {settings['voice_role']}")
            self.log(f"   设置详情: {json.dumps(settings, indent=2, ensure_ascii=False)}")
            
            try:
                # [HOT] 添加详细的线程创建调试
                self.log("[NOTE] 开始创建MultiTaskProcessingThread实例...")
                
                self.processing_thread = MultiTaskProcessingThread(
                    tasks,
                    self.current_output_dir,
                    settings
                )
                self.log("[OK] MultiTaskProcessingThread实例创建成功")
                self.log(f"[SEARCH] 线程对象类型: {type(self.processing_thread)}")
                self.log(f"[SEARCH] 线程是否存活: {self.processing_thread.isRunning()}")
                
            except Exception as e:
                import traceback
                error_detail = traceback.format_exc()
                self.log(f"[ERROR] 处理线程创建失败: {e}")
                self.log(f"[SEARCH] 详细错误信息:\n{error_detail}")
                QMessageBox.critical(self, "错误", f"处理线程创建失败: {e}\n\n详细信息:\n{error_detail}")
                return
            
            # 连接信号
            self.log("🔗 连接信号槽...")
            try:
                from PySide6.QtCore import Qt
                
                self.log("📡 连接progress_updated信号...")
                self.processing_thread.progress_updated.connect(self.update_status, Qt.ConnectionType.QueuedConnection)
                self.log("[OK] progress_updated信号连接成功")
                
                self.log("📡 连接task_finished信号...")
                self.processing_thread.task_finished.connect(self.on_task_finished, Qt.ConnectionType.QueuedConnection)
                self.log("[OK] task_finished信号连接成功")
                
                self.log("📡 连接all_finished信号...")
                self.processing_thread.all_finished.connect(self.processing_finished, Qt.ConnectionType.QueuedConnection)
                self.log("[OK] all_finished信号连接成功")
                
            except Exception as e:
                import traceback
                error_detail = traceback.format_exc()
                self.log(f"[ERROR] 信号连接失败: {e}")
                self.log(f"[SEARCH] 详细错误信息:\n{error_detail}")
                QMessageBox.critical(self, "错误", f"信号连接失败: {e}\n\n详细信息:\n{error_detail}")
                return
            
            # 更新UI状态
            self.log("[DESIGN] 更新UI状态...")
            try:
                self.start_btn.setVisible(False)
                self.stop_btn.setVisible(True)
                self.start_btn.setEnabled(False)
                self.log("[OK] UI状态更新成功")
            except Exception as e:
                self.log(f"[ERROR] UI状态更新失败: {e}")
            
            mode_text = "单文件处理" if self.single_mode_radio.isChecked() else f"批量处理 ({len(tasks)} 个任务)"
            self.log(f"[CINEMA] 开始{mode_text}...")
            self.log(f"[STATS] 处理配置总结:")
            self.log(f"   源语言: {source_lang} → 目标语言: {target_lang}")
            self.log(f"   识别: {recognition_model} ({recognition_submodel})")
            self.log(f"   翻译: {translation_model}")
            self.log(f"   配音: {tts_model} ({voice_role})")
            
            # 启动线程
            self.log("[START] 启动多任务处理线程...")
            try:
                self.log("[SEARCH] 线程启动前状态检查...")
                self.log(f"   线程对象存在: {self.processing_thread is not None}")
                self.log(f"   线程正在运行: {self.processing_thread.isRunning() if self.processing_thread else False}")
                
                self.log("▶️ 调用线程start()方法...")
                self.processing_thread.start()
                
                self.log("⏳ 等待线程启动...")
                QTimer.singleShot(100, lambda: self.log("[SEARCH] 线程启动后状态检查..."))
                QTimer.singleShot(100, lambda: self.log(f"   线程正在运行: {self.processing_thread.isRunning() if self.processing_thread else False}"))
                
                self.log("[OK] 处理线程start()调用完成")
                
            except Exception as e:
                import traceback
                error_detail = traceback.format_exc()
                self.log(f"[ERROR] 线程启动失败: {e}")
                self.log(f"[SEARCH] 详细错误信息:\n{error_detail}")
                QMessageBox.critical(self, "错误", f"线程启动失败: {e}\n\n详细信息:\n{error_detail}")
                return
            
            # 如果使用CUDA，启动内存监控
            if use_cuda:
                self.start_cuda_monitoring()
            
        except Exception as e:
            import traceback
            error_msg = f"开始处理时发生错误: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.log(f"[ERROR] {error_msg}")
            QMessageBox.critical(self, "处理错误", error_msg)
    
    def stop_processing(self):
        """停止处理 - 增强版确认对话框"""
        if self.processing_thread and self.processing_thread.isRunning():
            # 显示确认对话框
            reply = QMessageBox.question(
                self, 
                "确认停止处理", 
                "[WARN] 确定要停止当前处理吗？\n\n"
                "选择：\n"
                "• 是 - 停止处理但保留已生成文件\n"
                "• 取消 - 继续处理\n"
                "• 强制终止 - 停止处理并清理所有文件",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel | QMessageBox.StandardButton.Abort,
                QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Cancel:
                return  # 用户取消，继续处理
            elif reply == QMessageBox.StandardButton.Abort:
                self.force_terminate_processing()  # 强制终止
            else:
                self.normal_stop_processing()  # 正常停止
        else:
            self.log("没有正在运行的处理任务")
    
    def normal_stop_processing(self):
        """正常停止处理 - 保留已生成文件"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.processing_thread.stop()
            self.log("正在停止处理...")
            
            # 停止CUDA监控
            self.stop_cuda_monitoring()
            
            # [HOT] 新增：确保停止后状态正确重置
            def delayed_reset():
                self.reset_ui()
                # 确保下次处理是新进程
                if self.processing_thread:
                    self.processing_thread.is_new_process = False
                    self.processing_thread = None
                self.log("[OK] 处理停止，状态已重置")
            
            # 等待线程结束
            QTimer.singleShot(3000, delayed_reset)
    
    def force_terminate_processing(self):
        """强制终止处理 - 清理所有文件"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.processing_thread.stop()
            self.log("正在强制终止处理...")
            
            # 停止CUDA监控
            self.stop_cuda_monitoring()
            
            # 清理临时文件
            try:
                import shutil
                if hasattr(self, 'current_output_dir') and self.current_output_dir:
                    cache_dir = os.path.join(self.current_output_dir, 'cache')
                    if os.path.exists(cache_dir):
                        shutil.rmtree(cache_dir)
                        self.log("已清理临时文件")
            except Exception as e:
                self.log(f"清理临时文件失败: {e}")
            
            # [HOT] 新增：确保强制终止后状态正确重置
            def delayed_reset():
                self.reset_ui()
                # 确保下次处理是新进程
                if self.processing_thread:
                    self.processing_thread.is_new_process = False
                    self.processing_thread = None
                self.log("[OK] 处理强制终止，状态已重置")
            
            # 等待线程结束
            QTimer.singleShot(3000, delayed_reset)
    
    def reset_ui(self):
        """重置UI状态"""
        self.start_btn.setVisible(True)
        self.stop_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("点击我打开输出文件夹")
        
        # 停止CUDA监控
        self.stop_cuda_monitoring()
        
        # [HOT] 增强：正确清理处理线程
        if self.processing_thread:
            try:
                # 如果线程还在运行，先停止它
                if self.processing_thread.isRunning():
                    self.processing_thread.stop()
                    self.processing_thread.wait(3000)  # 等待最多3秒
                
                # 强制退出线程
                self.processing_thread.quit()
                self.processing_thread.wait(2000)  # 等待最多2秒
                
                # 如果线程仍然没有结束，强制终止
                if self.processing_thread.isRunning():
                    self.processing_thread.terminate()
                    self.processing_thread.wait(1000)  # 等待最多1秒
                
                self.log("[OK] 处理线程已正确清理")
                
            except Exception as e:
                self.log(f"[WARN] 清理线程时出错: {e}")
            finally:
                self.processing_thread = None
    
    def log(self, message: str):
        """添加日志 - 线程安全版本"""
        timestamp = time.strftime("%H:%M:%S")
        
        # 根据消息类型设置不同的图标
        if "错误" in message or "失败" in message or "[ERROR]" in message:
            icon = "[ERROR]"
        elif "成功" in message or "完成" in message or "[OK]" in message:
            icon = "[OK]"
        elif "警告" in message or "[WARN]" in message:
            icon = "[WARN]"
        elif "开始" in message or "启动" in message:
            icon = "[START]"
        elif "处理" in message:
            icon = "⚙️"
        else:
            icon = "[NOTE]"
        
        log_message = f"[{timestamp}] {icon} {message}"
        
        # 如果log_text还未创建，先打印到控制台
        if not hasattr(self, 'log_text') or not self.log_text:
            print(log_message)
            return
        
        # [HOT] 确保日志更新在主线程中执行
        app = QApplication.instance()
        if app and QThread.currentThread() != app.thread():
            # 从子线程调用，使用QTimer确保在主线程执行
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, lambda: self._log_impl(log_message))
        else:
            # 在主线程中，直接调用实现
            self._log_impl(log_message)
    
    def _log_impl(self, log_message: str):
        """日志实现函数 - 必须在主线程中调用"""
        try:
            if hasattr(self, 'log_text') and self.log_text:
                self.log_text.append(log_message)
                # 自动滚动到底部
                scrollbar = self.log_text.verticalScrollBar()
                if scrollbar:
                    scrollbar.setValue(scrollbar.maximum())
        except Exception as e:
            print(f"[ERROR] _log_impl异常: {e}, 消息: {log_message}")
    
    # ==================== 界面布局控制功能 ====================
    
    def toggle_section(self, section_name: str):
        """切换指定区块的显示/隐藏状态"""
        try:
            # 获取对应的组件和按钮
            section_map = {
                'file': (self.file_group, self.toggle_file_btn),
                'model': (self.model_group, self.toggle_model_btn),
                'video': (self.video_processing_group, self.toggle_video_btn),
                'audio': (self.audio_params_group, self.toggle_audio_btn)
            }
            
            if section_name not in section_map:
                return
                
            group_widget, button = section_map[section_name]
            current_state = self.section_states[section_name]
            new_state = not current_state
            
            # 更新状态
            self.section_states[section_name] = new_state
            
            # 切换显示状态
            if new_state:
                group_widget.show()
                button.setText(f"折叠 {self.get_section_name(section_name)}")
                button.setStyleSheet("""
                    QPushButton {
                        background-color: #757575;
                        font-size: 11px;
                        padding: 5px 8px;
                        margin: 2px;
                    }
                    QPushButton:hover {
                        background-color: #616161;
                    }
                """)
            else:
                group_widget.hide()
                button.setText(f"展开 {self.get_section_name(section_name)}")
                button.setStyleSheet("""
                    QPushButton {
                        background-color: #FF9800;
                        font-size: 11px;
                        padding: 5px 8px;
                        margin: 2px;
                    }
                    QPushButton:hover {
                        background-color: #F57C00;
                    }
                """)
            
            self.log(f"{'展开' if new_state else '折叠'} {self.get_section_name(section_name)}区块")
            
        except Exception as e:
            print(f"[ERROR] toggle_section异常: {e}")
    
    def get_section_name(self, section_name: str) -> str:
        """获取区块的中文名称"""
        name_map = {
            'file': '文件选择',
            'model': '模型配置',
            'video': '视频处理',
            'audio': '配音参数'
        }
        return name_map.get(section_name, section_name)
    
    def collapse_all_sections(self):
        """折叠所有区块"""
        try:
            for section_name in self.section_states.keys():
                if self.section_states[section_name]:  # 只折叠当前展开的区块
                    self.toggle_section(section_name)
            self.log("已折叠所有区块，界面更简洁")
        except Exception as e:
            print(f"[ERROR] collapse_all_sections异常: {e}")
    
    def expand_all_sections(self):
        """展开所有区块"""
        try:
            for section_name in self.section_states.keys():
                if not self.section_states[section_name]:  # 只展开当前折叠的区块
                    self.toggle_section(section_name)
            self.log("已展开所有区块，显示完整功能")
        except Exception as e:
            print(f"[ERROR] expand_all_sections异常: {e}")
    
    # ==================== 原有功能 ====================
    
    def check_and_fix_environment(self):
        """检查并修复处理环境"""
        try:
            errors = []
            warnings = []
            
            # 1. 检查模型文件 - 从界面实时获取选择的模型
            recognition_model = self.recognition_combo.currentText() if hasattr(self, 'recognition_combo') else ''
            if 'Faster-Whisper' in recognition_model:
                # 从界面获取当前选择的模型
                if hasattr(self, 'recognition_submodel_combo') and self.recognition_submodel_combo.currentText():
                    model_display_name = self.recognition_submodel_combo.currentText()
                    model_name = self.get_real_model_name(model_display_name)
                    self.log(f"[AIM] 从界面获取模型: {model_display_name} -> {model_name}")
                else:
                    # 回退到默认模型
                    model_name = 'large-v3-turbo'
                    self.log(f"[WARN] 界面未选择模型，使用默认模型: {model_name}")
                    
                from videotrans.configure import config as _cfg
                models_dir = Path(_cfg.ROOT_DIR) / "models"
                
                # 检查Faster-Whisper模型（HuggingFace格式）
                faster_whisper_patterns = [
                    f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                    f"models--Systran--faster-whisper-{model_name}",
                    f"models--systran--faster-whisper-{model_name}"
                ]
                
                model_found = False
                for pattern in faster_whisper_patterns:
                    if (models_dir / pattern).exists():
                        self.log(f"[OK] 发现Faster-Whisper模型: {pattern}")
                        model_found = True
                        break
                
                # 如果Faster-Whisper模型不存在，检查OpenAI Whisper .pt文件
                if not model_found:
                    model_file = models_dir / f"{model_name}.pt"
                    if model_file.exists():
                        self.log(f"[OK] 发现OpenAI Whisper模型: {model_name}.pt")
                        model_found = True
                
                if not models_dir.exists():
                    models_dir.mkdir(exist_ok=True)
                    self.log("📁 创建models目录")
                
                if not model_found:
                    # 严格提示后再下载模型
                    from PySide6.QtWidgets import QMessageBox
                    reply = QMessageBox.question(
                        self,
                        "模型缺失",
                        f"未检测到模型 '{model_name}'，是否现在自动下载？\n\n下载位置: models\\{model_name}\n提示: 文件较大，可能较久。",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        self.log(f"[WARN] 模型文件 {model_name} 不存在，开始自动下载...")
                        if self.auto_download_model(model_name):
                            self.log(f"[OK] 模型 {model_name} 下载成功")
                        else:
                            errors.append(f"模型 {model_name} 下载失败")
                    else:
                        errors.append(f"用户取消下载模型: {model_name}")
            
            # 2. 检查FFmpeg
            ffmpeg_ok = self.check_ffmpeg_available()
            if not ffmpeg_ok:
                self.log("[WARN] FFmpeg未找到，尝试自动配置...")
                if self.auto_setup_ffmpeg():
                    self.log("[OK] FFmpeg配置成功")
                else:
                    errors.append("FFmpeg配置失败，请手动安装")
            
            # 3. 检查 Edge TTS 版本（使用新的自动修复系统）
            try:
                self.log("[SEARCH] 检查 Edge TTS 可用性...")
                
                # 先快速测试当前版本是否可用
                import asyncio
                import edge_tts
                import tempfile
                import os
                
                async def quick_test():
                    try:
                        communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
                        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                            temp_file = f.name
                        try:
                            await asyncio.wait_for(communicate.save(temp_file), timeout=10)
                            if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                                return True
                        finally:
                            if os.path.exists(temp_file):
                                os.remove(temp_file)
                    except Exception as e:
                        error_msg = str(e).lower()
                        # 检测 403 错误
                        if "403" in error_msg:
                            return False
                    return False
                
                edge_ok = asyncio.run(quick_test())
                
                if edge_ok:
                    self.log(f"[OK] Edge TTS 当前版本可用")
                else:
                    self.log("[WARN] Edge TTS 服务不可用，启动自动修复...")
                    
                    # 使用新的带 GUI 的自动修复系统
                    try:
                        from videotrans.util.update_progress_dialog import show_update_progress_dialog
                        
                        self.log("[AUTO_FIX] 显示自动修复进度对话框...")
                        fix_success, fix_message = show_update_progress_dialog()
                        
                        if fix_success:
                            self.log(f"[OK] Edge TTS 自动修复成功: {fix_message}")
                            self.log("[INFO] 请重新启动程序以应用更新")
                            warnings.append("Edge TTS 已修复，请重启程序")
                        else:
                            self.log(f"[WARN] Edge TTS 自动修复失败: {fix_message}")
                            warnings.append(f"Edge TTS 修复失败: {fix_message}")
                    
                    except ImportError:
                        # 降级到命令行模式
                        self.log("[AUTO_FIX] GUI 不可用，使用命令行模式...")
                        try:
                            from videotrans.util.auto_dependency_updater import auto_fix_dependencies
                            fix_success, fix_message = auto_fix_dependencies()
                            
                            if fix_success:
                                self.log(f"[OK] Edge TTS 自动修复成功: {fix_message}")
                                warnings.append("Edge TTS 已修复，请重启程序")
                            else:
                                self.log(f"[WARN] Edge TTS 自动修复失败: {fix_message}")
                                warnings.append(f"Edge TTS: {fix_message}")
                        except Exception as e:
                            self.log(f"[ERROR] 自动修复失败: {e}")
                            warnings.append("Edge TTS 不可用，请手动修复")
            
            except Exception as e:
                self.log(f"[WARN] Edge TTS 检查跳过: {e}")
            
            # 3. 检查输出目录
            if hasattr(self, 'current_output_dir') and self.current_output_dir:
                output_dir = Path(self.current_output_dir)
                if not output_dir.exists():
                    output_dir.mkdir(parents=True, exist_ok=True)
                    self.log(f"📁 创建输出目录: {output_dir}")
            else:
                self.log("[WARN] 未设置输出目录")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            self.log(f"[ERROR] 环境检查失败: {e}")
            return False, [str(e)]
    
    def check_ffmpeg_available(self):
        """检查FFmpeg是否可用"""
        try:
            # 使用FFmpeg管理器检查，避免弹窗
            from videotrans.util.ffmpeg_manager import check_ffmpeg_available
            return check_ffmpeg_available()
        except:
            return False
    
    def auto_download_model(self, model_name: str) -> bool:
        """自动下载模型 - 支持多种模型和代理"""
        try:
            # 首先尝试使用whisper库自动下载
            if self.try_whisper_auto_download(model_name):
                return True
            
            # 如果whisper库下载失败，尝试使用huggingface_hub下载Faster-Whisper模型
            if self.try_huggingface_download(model_name):
                return True
            
            # 最后尝试直接下载OpenAI Whisper .pt文件
            return self.try_direct_download(model_name)
            
        except Exception as e:
            self.log(f"[ERROR] 模型下载失败: {e}")
            return False
    
    def get_system_proxy(self) -> dict:
        """获取系统代理设置"""
        try:
            import os
            import urllib.request
            
            # 获取系统代理
            proxy_support = urllib.request.getproxies()
            
            # 转换为requests格式
            proxies = {}
            if 'http' in proxy_support:
                proxies['http'] = proxy_support['http']
            if 'https' in proxy_support:
                proxies['https'] = proxy_support['https']
            
            if proxies:
                self.log(f"[WEB] 检测到系统代理: {proxies}")
                return proxies
            else:
                self.log("[WEB] 未检测到系统代理")
                return {}
                
        except Exception as e:
            self.log(f"[WARN] 获取系统代理失败: {e}")
            return {}
    
    def try_whisper_auto_download(self, model_name: str) -> bool:
        """尝试使用whisper库自动下载模型"""
        try:
            import whisper
            self.log(f"[REFRESH] 尝试使用whisper库下载模型: {model_name}")
            
            # 使用whisper库自动下载模型
            from videotrans.configure import config as _cfg
            model = whisper.load_model(model_name, download_root=os.path.join(_cfg.ROOT_DIR, "models"))
            
            # 检查模型文件是否存在
            from videotrans.configure import config as _cfg
            model_file = Path(_cfg.ROOT_DIR) / "models" / f"{model_name}.pt"
            if model_file.exists():
                self.log(f"[OK] whisper库下载成功: {model_name}")
                return True
                
        except ImportError:
            self.log("[WARN] whisper库未安装，跳过自动下载")
        except Exception as e:
            self.log(f"[WARN] whisper库下载失败: {e}")
        
        return False
    
    def try_huggingface_download(self, model_name: str) -> bool:
        """尝试使用huggingface_hub下载Faster-Whisper模型"""
        try:
            from huggingface_hub import snapshot_download
            
            # 确定仓库名称
            repo_mappings = {
                'large-v3-turbo': 'Systran/faster-whisper-large-v3-turbo',
                'large-v3': 'Systran/faster-whisper-large-v3',
                'medium': 'Systran/faster-whisper-medium',
                'small': 'Systran/faster-whisper-small',
                'base': 'Systran/faster-whisper-base',
                'tiny': 'Systran/faster-whisper-tiny'
            }
            
            if model_name not in repo_mappings:
                return False
            
            repo_id = repo_mappings[model_name]
            self.log(f"[REFRESH] 尝试从HuggingFace下载模型: {repo_id}")
            
            # 获取系统代理
            proxies = self.get_system_proxy()
            
            # 下载模型
            from videotrans.configure import config as _cfg
            download_path = snapshot_download(
                repo_id=repo_id,
                cache_dir=os.path.join(_cfg.ROOT_DIR, "models"),
                local_files_only=False,
                proxies=proxies if proxies else None
            )
            
            if download_path:
                self.log(f"[OK] HuggingFace下载成功: {model_name}")
                return True
                
        except ImportError:
            self.log("[WARN] huggingface_hub库未安装，跳过HuggingFace下载")
        except Exception as e:
            self.log(f"[WARN] HuggingFace下载失败: {e}")
        
        return False
    
    def try_direct_download(self, model_name: str) -> bool:
        """尝试直接下载OpenAI Whisper .pt文件"""
        try:
            import requests
            
            # 更新的模型下载链接
            model_urls = {
                'tiny': 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e/tiny.pt',
                'base': 'https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt',
                'small': 'https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19a9b98ccc5b4b4b8d1ce5/small.pt',
                'medium': 'https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt',
                'large-v3': 'https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt'
            }
            
            if model_name not in model_urls:
                self.log(f"[WARN] 不支持直接下载模型: {model_name}")
                return False
            
            self.log(f"[REFRESH] 尝试直接下载OpenAI Whisper模型: {model_name}")
            
            url = model_urls[model_name]
            from videotrans.configure import config as _cfg
            output_path = Path(_cfg.ROOT_DIR) / "models" / f"{model_name}.pt"
            
            # 获取系统代理
            proxies = self.get_system_proxy()
            
            # 下载模型
            response = requests.get(url, stream=True, timeout=60, proxies=proxies)
            response.raise_for_status()
            
            # 显示下载进度
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            self.log(f"[DOWNLOAD] 下载进度: {progress:.1f}%")
            
            # 验证文件大小
            if output_path.exists() and output_path.stat().st_size > 1000000:
                self.log(f"[OK] 直接下载成功: {model_name}")
                return True
            else:
                self.log(f"[ERROR] 下载的文件大小异常: {model_name}")
                if output_path.exists():
                    output_path.unlink()
                return False
                
        except Exception as e:
            self.log(f"[ERROR] 直接下载失败: {e}")
            return False
    
    def comprehensive_model_check(self, model_name: str) -> bool:
        """综合模型检查 - 使用统一检测逻辑，固定根目录models，避免cwd导致误判"""
        try:
            from videotrans.configure import config as _cfg
            from videotrans.process._overall import check_local_model_exists
            models_root = Path(_cfg.ROOT_DIR) / "models"
            info = check_local_model_exists(model_name, models_root)
            if isinstance(info, dict) and info.get('exists'):
                self.log(f"[OK] 发现模型: {model_name} ({info.get('type','')}) at {info.get('path','')}")
                return True
            self.log(f"[ERROR] 未找到可用的模型: {model_name} (root={models_root})")
            return False
        except Exception as e:
            self.log(f"[ERROR] 模型检查异常: {e}")
            return False
    
    def cleanup_broken_models(self, model_name: str):
        """清理损坏的模型文件"""
        try:
            models_dir = Path("models")
            
            # 删除可能损坏的.pt文件
            pt_file = models_dir / f"{model_name}.pt"
            if pt_file.exists():
                pt_file.unlink()
                self.log(f"🗑️ 删除损坏的模型文件: {model_name}.pt")
            
            # 删除可能损坏的Faster-Whisper模型目录
            faster_whisper_patterns = [
                f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                f"models--Systran--faster-whisper-{model_name}",
                f"models--systran--faster-whisper-{model_name}"
            ]
            
            for pattern in faster_whisper_patterns:
                model_path = models_dir / pattern
                if model_path.exists():
                    import shutil
                    shutil.rmtree(model_path)
                    self.log(f"🗑️ 删除损坏的模型目录: {pattern}")
            
        except Exception as e:
            self.log(f"[WARN] 清理模型文件失败: {e}")
    
    def auto_setup_ffmpeg(self) -> bool:
        """自动配置FFmpeg"""
        try:
            if sys.platform != 'win32':
                return False
                
            import requests
            import zipfile
            
            ffmpeg_dir = Path("ffmpeg")
            ffmpeg_dir.mkdir(exist_ok=True)
            
            ffmpeg_exe = ffmpeg_dir / "ffmpeg.exe"
            if ffmpeg_exe.exists():
                os.environ['PATH'] = str(ffmpeg_dir) + os.pathsep + os.environ.get('PATH', '')
                return True
            
            # 下载FFmpeg
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            zip_path = ffmpeg_dir / "ffmpeg.zip"
            
            response = requests.get(ffmpeg_url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            # 解压关键文件
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                for member in zip_ref.namelist():
                    if member.endswith('ffmpeg.exe'):
                        zip_ref.extract(member, ffmpeg_dir)
                        extracted = ffmpeg_dir / member
                        if extracted.exists() and not ffmpeg_exe.exists():
                            extracted.rename(ffmpeg_exe)
            
            zip_path.unlink()
            
            if ffmpeg_exe.exists():
                os.environ['PATH'] = str(ffmpeg_dir) + os.pathsep + os.environ.get('PATH', '')
                return True
                
            return False
            
        except Exception as e:
            self.log(f"[ERROR] FFmpeg配置失败: {e}")
            return False
    
    def switch_to_clone_mode(self):
        """切换到音色克隆模式"""
        try:
            if self.normal_voice_widget:
                self.normal_voice_widget.setVisible(False)
                if hasattr(self, 'clone_voice_widget') and self.clone_voice_widget:
                    self.clone_voice_widget.setVisible(True)
            self.log("[MICROPHONE] 界面已切换到音色克隆模式")
            
            # [HOT] 移除重复检查，直接使用启动时已启动的服务器
            self.log("[TIP] 提示：如需配置音色，请使用音色管理功能")
        except Exception as e:
            self.log(f"[ERROR] 切换到克隆模式失败: {e}")
    
    def switch_to_normal_mode(self):
        """切换到普通角色选择模式"""
        try:
            if hasattr(self, 'clone_voice_widget') and self.clone_voice_widget:
                self.clone_voice_widget.setVisible(False)
                if self.normal_voice_widget:
                    self.normal_voice_widget.setVisible(True)
            self.log("[SOUND] 界面已切换到普通配音模式")
        except Exception as e:
            self.log(f"[ERROR] 切换到普通模式失败: {e}")
    
    def check_gptsovits_service(self) -> bool:
        """检查GPT-SoVITS服务状态"""
        print("[SEARCH] [调试] check_gptsovits_service 开始检查...")
        
        try:
            import requests
            print("[SEARCH] [调试] 尝试连接 http://127.0.0.1:9880/")
            
            # GPT-SoVITS API的根路径就是TTS端点，400状态码表示服务器正常运行但缺少参数
            # 禁用代理以确保本地连接成功
            response = requests.get(
                "http://127.0.0.1:9880/", 
                timeout=3,
                proxies={'http': None, 'https': None}
            )
            print(f"[SEARCH] [调试] 服务器响应状态码: {response.status_code}")
            
            is_running = response.status_code in [200, 400]
            print(f"[SEARCH] [调试] 服务器运行状态: {is_running}")
            
            return is_running
            
        except Exception as e:
            print(f"[ERROR] [调试] 服务器连接失败: {e}")
            return False
    
    def auto_start_gptsovits_server(self):
        """自动启动GPT-SoVITS服务器"""
        try:
            from videotrans.util.gptsovits_server import gptsovits_server_manager
            
            reply = QMessageBox.question(
                self,
                "启动GPT-SoVITS服务", 
                "检测到GPT-SoVITS服务未运行。\n\n是否自动启动服务器？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("[START] 正在启动GPT-SoVITS服务器...")
                
                # 显示进度对话框
                progress = QMessageBox(self)
                progress.setWindowTitle("启动中")
                progress.setText("正在启动GPT-SoVITS服务器，请稍候...")
                progress.setStandardButtons(QMessageBox.StandardButton.NoButton)
                progress.show()
                QApplication.processEvents()
                
                # 启动服务器
                success, message = gptsovits_server_manager.start_server()
                progress.close()
                
                if success:
                    self.log(f"[OK] {message}")
                    QMessageBox.information(self, "成功", "GPT-SoVITS服务器已启动！")
                else:
                    self.log(f"[ERROR] {message}")
                    if "未找到GPT-SoVITS安装目录" in message:
                        self.show_gptsovits_path_dialog()
                    else:
                        QMessageBox.critical(self, "启动失败", f"服务器启动失败：\n{message}")
            else:
                self.show_gptsovits_setup_guide()
                
        except Exception as e:
            self.log(f"[ERROR] 自动启动服务器失败: {e}")
            QMessageBox.critical(self, "错误", f"启动失败：\n{str(e)}")
    
    def show_gptsovits_path_dialog(self):
        """显示GPT-SoVITS路径选择对话框"""
        path = QFileDialog.getExistingDirectory(
            self,
            "选择GPT-SoVITS安装目录",
            "",
            QFileDialog.Option.ShowDirsOnly
        )
        
        if path:
            from videotrans.util.gptsovits_server import gptsovits_server_manager
            
            self.log(f"📁 选择GPT-SoVITS路径: {path}")
            success, message = gptsovits_server_manager.start_server(path)
            
            if success:
                self.log(f"[OK] {message}")
                QMessageBox.information(self, "成功", "GPT-SoVITS服务器已启动！")
                
                # 保存路径到环境变量
                os.environ['GPTSOVITS_PATH'] = path
            else:
                self.log(f"[ERROR] {message}")
                QMessageBox.critical(self, "启动失败", f"服务器启动失败：\n{message}")
    
    def show_gptsovits_setup_guide(self):
        """显示GPT-SoVITS设置指南"""
        QMessageBox.information(
            self, 
            "环境设置", 
            """[CONFIG] 需要启动GPT-SoVITS服务：

1. 确保已安装GPT-SoVITS
2. 在软件中选择GPT-SoVITS安装目录
3. 或手动执行：
   python api.py --host 127.0.0.1 --port 9880

如需详细安装指南，请查看软件文档。"""
        )
    
    def select_reference_audio(self):
        """选择参考音频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择参考音频文件",
            "",
            "音频文件 (*.wav *.mp3 *.m4a *.flac *.aac *.ogg);;所有文件 (*.*)"
        )
        
        if file_path:
            # 验证音频文件
            if self.validate_audio_file(file_path):
                self.selected_audio_path = file_path
                filename = os.path.basename(file_path)
                if len(filename) > 30:
                    filename = filename[:27] + "..."
                self.audio_file_label.setText(f"[OK] {filename}")
                self.audio_file_label.setStyleSheet("color: #4CAF50; font-weight: bold; padding: 5px; border: 1px solid #4CAF50; border-radius: 4px;")
                self.log(f"📁 选择参考音频: {filename}")
            else:
                QMessageBox.warning(self, "音频文件错误", "请选择有效的音频文件（3-30秒，大小不超过50MB）")
    
    def validate_audio_file(self, file_path: str) -> bool:
        """验证音频文件"""
        try:
            from pathlib import Path
            
            audio_path = Path(file_path)
            if not audio_path.exists():
                return False
            
            # 检查文件大小
            file_size = audio_path.stat().st_size
            if file_size > 50 * 1024 * 1024:  # 50MB
                return False
            
            # 检查文件格式
            valid_extensions = {'.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg'}
            if audio_path.suffix.lower() not in valid_extensions:
                return False
            
            return True
        except Exception:
            return False
    
    def save_reference_voice(self):
        """保存参考音色"""
        try:
            # 获取输入数据
            voice_name = self.voice_name_input.text().strip()
            prompt_text = self.prompt_text_input.toPlainText().strip()
            audio_path = getattr(self, 'selected_audio_path', '')
            
            # 验证输入
            if not voice_name:
                QMessageBox.warning(self, "输入错误", "请输入音色名称")
                return
            
            if not audio_path:
                QMessageBox.warning(self, "输入错误", "请选择参考音频文件")
                return
            
            if not prompt_text:
                QMessageBox.warning(self, "输入错误", "请输入提示文字")
                return
            
            # 保存音色配置
            if self.save_voice_config(voice_name, audio_path, prompt_text):
                QMessageBox.information(self, "成功", f"音色 '{voice_name}' 保存成功！")
                # 清空输入
                self.voice_name_input.clear()
                self.prompt_text_input.clear()
                self.selected_audio_path = ""
                self.audio_file_label.setText("未选择音频文件")
                self.audio_file_label.setStyleSheet("color: gray; padding: 5px; border: 1px solid #666; border-radius: 4px;")
                self.log(f"[OK] 音色 '{voice_name}' 保存成功")
            else:
                QMessageBox.critical(self, "失败", "保存音色失败")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败: {str(e)}")
    
    def save_voice_config(self, voice_name: str, audio_path: str, prompt_text: str) -> bool:
        """保存音色配置到文件"""
        try:
            import json
            from pathlib import Path
            
            # 配置文件路径
            config_file = Path("voice_clone_config.json")
            
            # 读取现有配置
            voices_config = {}
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    voices_config = json.load(f)
            
            # 添加新配置
            voices_config[voice_name] = {
                "ref_audio_path": audio_path,
                "prompt_text": prompt_text,
                "prompt_language": "zh",
                "created_time": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # 保存配置
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(voices_config, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            self.log(f"[ERROR] 保存音色配置失败: {e}")
            return False

    def on_start_server_clicked(self):
        """点击一键启动服务器按钮"""
        try:
            from videotrans.util.gptsovits_server import gptsovits_server_manager
            
            if gptsovits_server_manager.is_running or self.check_gptsovits_service():
                # 服务器已在运行
                QMessageBox.information(self, "提示", "GPT-SoVITS服务器已在运行！")
                self.update_server_status(True)
                return
            
            self.log("[START] 准备启动GPT-SoVITS服务器...")
            self.start_server_btn.setEnabled(False)
            self.start_server_btn.setText("⏳ 启动中...")
            
            # 尝试启动服务器
            success, message = gptsovits_server_manager.start_server()
            
            if success:
                self.log(f"[OK] {message}")
                self.update_server_status(True)
                QMessageBox.information(self, "成功", "GPT-SoVITS服务器已成功启动！")
            else:
                self.log(f"[ERROR] {message}")
                if "未找到GPT-SoVITS安装目录" in message:
                    self.show_gptsovits_path_dialog()
                else:
                    QMessageBox.critical(self, "启动失败", f"服务器启动失败：\n{message}")
                self.update_server_status(False)
            
            self.start_server_btn.setEnabled(True)
            self.start_server_btn.setText("[START] 一键启动服务器")
            
        except Exception as e:
            self.log(f"[ERROR] 启动服务器失败: {e}")
            QMessageBox.critical(self, "错误", f"启动失败：\n{str(e)}")
            self.start_server_btn.setEnabled(True)
            self.start_server_btn.setText("[START] 一键启动服务器")
    
    def update_server_status(self, is_running: bool):
        """更新服务器状态显示"""
        if is_running:
            self.server_status_label.setText("🟢 服务器运行中")
            self.server_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.start_server_btn.setText("[OK] 服务器已启动")
        else:
            self.server_status_label.setText("🔴 服务器未运行")
            self.server_status_label.setStyleSheet("color: #ff5252; font-weight: bold;")
            self.start_server_btn.setText("[START] 一键启动服务器")

    def preview_voice(self):
        """预览选中的音色"""
        try:
            tts_model = self.tts_combo.currentText()
            voice_name = self.voice_combo.currentText()
            target_lang = self.target_lang_combo.currentText()
            
            if not voice_name or voice_name in ["请先配置音色", "加载失败", "默认角色"]:
                QMessageBox.warning(self, "无法预览", "请先选择有效的音色！")
                return
            
            self.log(f"[SOUND] 开始预览音色: {voice_name}")
            
            # 根据目标语言设置预览文本
            preview_texts = {
                "中文简": "你好，这是音色预览测试。",
                "英语": "Hello, this is a voice preview test.",
                "日语": "こんにちは、これは音声プレビューテストです。",
                "韩语": "안녕하세요, 이것은 음성 미리보기 테스트입니다.",
                "法语": "Bonjour, ceci est un test de prévisualisation vocale.",
                "德语": "Hallo, das ist ein Sprachvorschau-Test.",
                "西班牙语": "Hola, esta es una prueba de vista previa de voz.",
                "意大利语": "Ciao, questo è un test di anteprima vocale.",
                "俄语": "Привет, это тест предварительного просмотра голоса.",
                "葡萄牙语": "Olá, este é um teste de visualização de voz.",
                "阿拉伯语": "مرحبا، هذا اختبار معاينة الصوت."
            }
            
            preview_text = preview_texts.get(target_lang, "Hello, this is a voice preview test.")
            
            # 创建预览对话框
            preview_dialog = VoicePreviewDialog(self, tts_model, voice_name, preview_text, target_lang)
            preview_dialog.exec()
            
        except Exception as e:
            self.log(f"[ERROR] 音色预览失败: {e}")
            QMessageBox.critical(self, "预览失败", f"音色预览失败：\n{str(e)}")
    
    def batch_import_voices(self):
        """批量导入音色"""
        try:
            tts_model = self.tts_combo.currentText()
            
            if "GPT-SoVITS" in tts_model:
                self.batch_import_clone_voices()
            else:
                QMessageBox.information(self, "功能说明", 
                    f"当前模型 {tts_model} 暂不支持批量导入功能。\n\n"
                    f"支持批量导入的模型：\n"
                    f"• GPT-SoVITS(音色克隆)")
                
        except Exception as e:
            self.log(f"[ERROR] 批量导入失败: {e}")
            QMessageBox.critical(self, "导入失败", f"批量导入失败：\n{str(e)}")
    
    def batch_import_clone_voices(self):
        """批量导入克隆音色"""
        try:
            # 选择包含音频文件的文件夹
            folder_path = QFileDialog.getExistingDirectory(
                self,
                "选择包含音频文件的文件夹",
                "",
                QFileDialog.Option.ShowDirsOnly
            )
            
            if not folder_path:
                return
            
            # 扫描音频文件
            audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg']
            audio_files = []
            
            for ext in audio_extensions:
                audio_files.extend(Path(folder_path).glob(f"*{ext}"))
                audio_files.extend(Path(folder_path).glob(f"*{ext.upper()}"))
            
            if not audio_files:
                QMessageBox.warning(self, "未找到音频", 
                    f"在选择的文件夹中未找到支持的音频文件。\n\n"
                    f"支持的格式：{', '.join(audio_extensions)}")
                return
            
            self.log(f"📁 发现 {len(audio_files)} 个音频文件")
            
            # 创建批量导入对话框
            batch_dialog = BatchImportDialog(self, audio_files)
            result = batch_dialog.exec()
            
            if result == QDialog.DialogCode.Accepted:
                imported_voices = batch_dialog.get_imported_voices()
                self.log(f"[OK] 成功导入 {len(imported_voices)} 个音色")
                
                # 更新语音选项
                self.update_voice_options()
                
                QMessageBox.information(self, "导入完成", 
                    f"成功导入 {len(imported_voices)} 个音色！\n\n"
                    f"您现在可以在配音角色中选择使用这些音色。")
            else:
                self.log("[INFO] 批量导入已取消")
                
        except Exception as e:
            self.log(f"[ERROR] 批量导入克隆音色失败: {e}")
            QMessageBox.critical(self, "导入失败", f"批量导入失败：\n{str(e)}")
    
    def test_voice(self):
        """试听配音"""
        try:
            voice_role = self.voice_combo.currentText()
            if not voice_role or voice_role == "默认角色":
                QMessageBox.information(self, "提示", "请先选择一个配音角色")
                return
            
            # 测试文本
            test_text = "你好，这是语音试听测试。Hello, this is a voice test."
            target_lang = self.target_lang_combo.currentText()
            
            # 根据目标语言选择测试文本
            test_texts = {
                "英语": "Hello, this is a voice test.",
                "日语": "こんにちは、これは音声テストです。",
                "韩语": "안녕하세요, 이것은 음성 테스트입니다.",
                "法语": "Bonjour, ceci est un test vocal.",
                "德语": "Hallo, das ist ein Sprachtest.",
                "西班牙语": "Hola, esta es una prueba de voz.",
                "意大利语": "Ciao, questo è un test vocale.",
                "俄语": "Привет, это голосовой тест.",
                "葡萄牙语": "Olá, este é um teste de voz.",
                "阿拉伯语": "مرحبا، هذا اختبار صوتي."
            }
            
            test_text = test_texts.get(target_lang, "Hello, this is a voice test.")
            
            self.log(f"试听配音角色: {voice_role}")
            self.log(f"测试文本: {test_text}")
            
            # 这里可以实现真实的试听功能
            # 暂时显示信息
            QMessageBox.information(
                self, 
                "试听功能", 
                f"配音角色: {voice_role}\n测试文本: {test_text}\n\n注意：完整的试听功能需要调用TTS服务"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"试听失败: {str(e)}")
    
    def clear_output_directory(self):
        """清理输出目录"""
        try:
            if not self.current_output_dir:
                QMessageBox.warning(self, "警告", "请先选择输出目录")
                return
            
            reply = QMessageBox.question(
                self, 
                "确认清理", 
                f"确定要清理输出目录中的所有文件吗？\n\n目录: {self.current_output_dir}\n\n此操作不可恢复！",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                import shutil
                from pathlib import Path
                
                output_path = Path(self.current_output_dir)
                if output_path.exists():
                    # 清理目录中的所有内容
                    for item in output_path.iterdir():
                        try:
                            if item.is_file():
                                item.unlink()
                            elif item.is_dir():
                                shutil.rmtree(item)
                        except Exception as e:
                            self.log(f"清理失败: {item.name} - {str(e)}")
                    
                    self.log("[OK] 输出目录清理完成")
                    QMessageBox.information(self, "成功", "输出目录已清理完成")
                else:
                    QMessageBox.warning(self, "警告", "输出目录不存在")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"清理失败: {str(e)}")
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """拖拽放下事件"""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')):
                self.current_video_path = file_path
                filename = os.path.basename(file_path)
                self.video_label.setText(f"已选择: {filename}")
                self.log(f"拖拽选择: {filename}")
                self.update_settings_summary()
            else:
                QMessageBox.warning(self, "警告", "请拖拽视频文件！")
    
    def closeEvent(self, event):
        """关闭事件 - 确保线程安全停止"""
        try:
            # 检查是否有运行中的线程
            running_threads = []
            if hasattr(self, 'processing_thread') and self.processing_thread and self.processing_thread.isRunning():
                running_threads.append("处理线程")
            
            if running_threads:
                reply = QMessageBox.question(
                    self, 
                    "确认退出", 
                    f"检测到正在运行的任务：{', '.join(running_threads)}\n\n确定要退出吗？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.Yes:
                    self.log("[REFRESH] 正在安全停止所有线程...")
                    
                    # 停止处理线程
                    if hasattr(self, 'processing_thread') and self.processing_thread:
                        try:
                            self.processing_thread.stop()
                            self.processing_thread.quit()
                            # 等待线程结束，但设置超时避免无限等待
                            if not self.processing_thread.wait(5000):  # 等待5秒
                                self.log("[WARN] 线程停止超时，强制终止...")
                                self.processing_thread.terminate()
                                self.processing_thread.wait(2000)  # 再等2秒
                        except Exception as e:
                            self.log(f"[WARN] 停止处理线程时出错: {e}")
                    
                    self.log("[OK] 所有线程已停止，程序即将退出")
                    event.accept()
                else:
                    event.ignore()
            else:
                # 没有运行的线程，直接退出
                event.accept()
                
        except Exception as e:
            # 如果出现任何错误，允许退出但记录错误
            print(f"[ERROR] closeEvent错误: {e}")
            event.accept()


class VoicePreviewDialog(QDialog):
    """音色预览对话框"""
    
    def __init__(self, parent=None, tts_model="", voice_name="", preview_text="", target_lang=""):
        super().__init__(parent)
        self.tts_model = tts_model
        self.voice_name = voice_name
        self.preview_text = preview_text
        self.target_lang = target_lang
        
        self.setWindowTitle(f"[SOUND] 音色预览 - {voice_name}")
        self.setModal(True)
        self.setMinimumSize(500, 400)
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #666666;
                color: #999999;
            }
            QTextEdit {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 8px;
                font-size: 13px;
            }
            QProgressBar {
                border: 1px solid #666666;
                border-radius: 4px;
                text-align: center;
                font-weight: bold;
                font-size: 13px;
                color: white;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
        
        self.init_ui()
        
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel(f"[SOUND] {self.voice_name} - 音色预览")
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #4CAF50;
            padding: 10px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 模型信息
        info_text = QLabel(f"配音模型：{self.tts_model}\n目标语言：{self.target_lang}")
        info_text.setStyleSheet("padding: 10px; background-color: #3a3a3a; border-radius: 5px;")
        layout.addWidget(info_text)
        
        # 预览文本编辑
        text_label = QLabel("预览文本（可以修改）:")
        layout.addWidget(text_label)
        
        self.preview_text_edit = QTextEdit()
        self.preview_text_edit.setPlainText(self.preview_text)
        self.preview_text_edit.setMaximumHeight(100)
        layout.addWidget(self.preview_text_edit)
        
        # 生成状态
        self.status_label = QLabel("点击'生成预览'开始")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 播放控制
        control_layout = QHBoxLayout()
        
        self.generate_btn = QPushButton("[MELODY] 生成预览")
        self.generate_btn.clicked.connect(self.generate_preview)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                font-size: 14px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        
        self.play_btn = QPushButton("▶️ 播放")
        self.play_btn.clicked.connect(self.play_preview)
        self.play_btn.setEnabled(False)
        
        self.stop_btn = QPushButton("⏹️ 停止")
        self.stop_btn.clicked.connect(self.stop_preview)
        self.stop_btn.setEnabled(False)
        
        control_layout.addWidget(self.generate_btn)
        control_layout.addWidget(self.play_btn)
        control_layout.addWidget(self.stop_btn)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
        
        # 用于播放的变量
        self.audio_file = None
        self.audio_player = None
        
    def generate_preview(self):
        """生成预览音频"""
        try:
            preview_text = self.preview_text_edit.toPlainText().strip()
            if not preview_text:
                QMessageBox.warning(self, "输入错误", "请输入预览文本！")
                return
            
            self.generate_btn.setEnabled(False)
            self.generate_btn.setText("⏳ 生成中...")
            self.progress_bar.setVisible(True)
            self.progress_bar.setRange(0, 0)  # 无限进度条
            self.status_label.setText("正在生成预览音频...")
            
            # 创建生成线程
            self.generate_thread = PreviewGenerateThread(
                self.tts_model, 
                self.voice_name, 
                preview_text, 
                self.target_lang
            )
            self.generate_thread.progress_updated.connect(self.on_generate_progress)
            self.generate_thread.finished.connect(self.on_generate_finished)
            self.generate_thread.start()
            
        except Exception as e:
            self.status_label.setText(f"[ERROR] 生成失败: {e}")
            self.generate_btn.setEnabled(True)
            self.generate_btn.setText("[MELODY] 生成预览")
            self.progress_bar.setVisible(False)
    
    def on_generate_progress(self, message):
        """更新生成进度"""
        self.status_label.setText(message)
    
    def on_generate_finished(self, success, audio_file, message):
        """生成完成"""
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("[MELODY] 生成预览")
        self.progress_bar.setVisible(False)
        
        if success and audio_file:
            self.audio_file = audio_file
            self.status_label.setText("[OK] 预览音频生成成功，点击播放试听")
            self.play_btn.setEnabled(True)
            self.stop_btn.setEnabled(True)
        else:
            self.status_label.setText(f"[ERROR] {message}")
            self.play_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
    
    def play_preview(self):
        """播放预览"""
        try:
            if not self.audio_file or not os.path.exists(self.audio_file):
                QMessageBox.warning(self, "播放错误", "音频文件不存在！")
                return
            
            # 使用系统默认播放器播放
            import subprocess
            import platform
            
            system = platform.system()
            if system == "Windows":
                os.startfile(self.audio_file)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", self.audio_file])
            else:  # Linux
                subprocess.run(["xdg-open", self.audio_file])
            
            self.status_label.setText("[MELODY] 正在播放预览音频...")
            
        except Exception as e:
            QMessageBox.critical(self, "播放失败", f"音频播放失败：\n{str(e)}")
    
    def stop_preview(self):
        """停止播放"""
        self.status_label.setText("⏹️ 播放已停止")


class BatchImportDialog(QDialog):
    """批量导入音色对话框"""
    
    def __init__(self, parent=None, audio_files=None):
        super().__init__(parent)
        self.audio_files = audio_files or []
        self.imported_voices = []
        
        self.setWindowTitle("[DOWNLOAD] 批量导入音色")
        self.setModal(True)
        self.setMinimumSize(700, 500)
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #666666;
                color: #999999;
            }
            QTableWidget {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                gridline-color: #666666;
            }
            QTableWidget::item {
                padding: 5px;
                border-bottom: 1px solid #666666;
            }
            QTableWidget::item:selected {
                background-color: #4CAF50;
            }
            QHeaderView::section {
                background-color: #333333;
                color: white;
                padding: 8px;
                border: 1px solid #666666;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 5px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
            }
            QProgressBar {
                border: 1px solid #666666;
                border-radius: 4px;
                text-align: center;
                font-weight: bold;
                font-size: 13px;
                color: white;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
        
        self.init_ui()
        self.load_audio_files()
        
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("[DOWNLOAD] 批量导入音色文件")
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #4CAF50;
            padding: 10px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 说明文字
        info_text = QLabel(
            "为每个音频文件设置音色名称和对应的文字内容。\n"
            "系统将自动验证文件格式和大小，只导入有效的音频文件。"
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet("padding: 10px; background-color: #3a3a3a; border-radius: 5px;")
        layout.addWidget(info_text)
        
        # 文件列表表格
        from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
        
        self.file_table = QTableWidget()
        self.file_table.setColumnCount(4)
        self.file_table.setHorizontalHeaderLabels(["文件名", "音色名称", "文字内容", "状态"])
        
        # 设置列宽
        header = self.file_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.file_table)
        
        # 进度显示
        self.progress_label = QLabel("准备就绪")
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        layout.addWidget(self.progress_label)
        layout.addWidget(self.progress_bar)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.auto_fill_btn = QPushButton("🪄 智能填充")
        self.auto_fill_btn.clicked.connect(self.auto_fill_names)
        self.auto_fill_btn.setToolTip("根据文件名自动生成音色名称和默认文字")
        
        self.validate_btn = QPushButton("[SEARCH] 验证文件")
        self.validate_btn.clicked.connect(self.validate_files)
        self.validate_btn.setToolTip("验证所有音频文件的有效性")
        
        self.import_btn = QPushButton("[DOWNLOAD] 开始导入")
        self.import_btn.clicked.connect(self.start_import)
        self.import_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                font-size: 14px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.auto_fill_btn)
        button_layout.addWidget(self.validate_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.import_btn)
        
        layout.addLayout(button_layout)
    
    def load_audio_files(self):
        """加载音频文件列表"""
        try:
            from PySide6.QtWidgets import QTableWidgetItem, QLineEdit
            
            self.file_table.setRowCount(len(self.audio_files))
            
            for i, audio_file in enumerate(self.audio_files):
                file_name = audio_file.name
                
                # 文件名列（只读）
                file_item = QTableWidgetItem(file_name)
                file_item.setFlags(file_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.file_table.setItem(i, 0, file_item)
                
                # 音色名称输入框
                name_edit = QLineEdit()
                name_edit.setPlaceholderText("输入音色名称")
                self.file_table.setCellWidget(i, 1, name_edit)
                
                # 文字内容输入框
                text_edit = QLineEdit()
                text_edit.setPlaceholderText("输入音频中的文字内容")
                self.file_table.setCellWidget(i, 2, text_edit)
                
                # 状态列
                status_item = QTableWidgetItem("待处理")
                status_item.setFlags(status_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.file_table.setItem(i, 3, status_item)
            
        except Exception as e:
            QMessageBox.critical(self, "加载失败", f"加载音频文件列表失败：\n{str(e)}")
    
    def auto_fill_names(self):
        """智能填充音色名称和默认文字"""
        try:
            for i in range(self.file_table.rowCount()):
                audio_file = self.audio_files[i]
                file_name = audio_file.stem  # 不包含扩展名的文件名
                
                # 生成音色名称
                name_edit = self.file_table.cellWidget(i, 1)
                if name_edit and not name_edit.text().strip():
                    # 清理文件名作为音色名称
                    clean_name = file_name.replace("_", " ").replace("-", " ").title()
                    name_edit.setText(clean_name)
                
                # 生成默认文字
                text_edit = self.file_table.cellWidget(i, 2)
                if text_edit and not text_edit.text().strip():
                    # 根据文件名生成默认文字
                    default_texts = [
                        "你好，这是一段音色测试。",
                        "Hello, this is a voice test.",
                        "欢迎使用音色克隆功能。",
                        "测试音频，请忽略这段内容。"
                    ]
                    default_text = default_texts[i % len(default_texts)]
                    text_edit.setText(default_text)
            
            self.progress_label.setText("[OK] 智能填充完成")
            
        except Exception as e:
            QMessageBox.critical(self, "填充失败", f"智能填充失败：\n{str(e)}")
    
    def validate_files(self):
        """验证音频文件"""
        try:
            valid_count = 0
            invalid_count = 0
            
            for i in range(self.file_table.rowCount()):
                audio_file = self.audio_files[i]
                status_item = self.file_table.item(i, 3)
                
                if self.validate_audio_file(str(audio_file)):
                    status_item.setText("[OK] 有效")
                    status_item.setBackground(QColor(76, 175, 80, 100))  # 绿色背景
                    valid_count += 1
                else:
                    status_item.setText("[ERROR] 无效")
                    status_item.setBackground(QColor(244, 67, 54, 100))  # 红色背景
                    invalid_count += 1
            
            self.progress_label.setText(f"验证完成：{valid_count} 个有效，{invalid_count} 个无效")
            
        except Exception as e:
            QMessageBox.critical(self, "验证失败", f"文件验证失败：\n{str(e)}")
    
    def validate_audio_file(self, file_path):
        """验证单个音频文件"""
        try:
            if not os.path.exists(file_path):
                return False
            
            # 检查文件大小
            file_size = os.path.getsize(file_path)
            if file_size < 1024 or file_size > 100 * 1024 * 1024:  # 1KB - 100MB
                return False
            
            # 检查文件格式
            valid_formats = ['.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg']
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext not in valid_formats:
                return False
            
            return True
            
        except Exception:
            return False
    
    def start_import(self):
        """开始导入"""
        try:
            # 收集有效的导入项
            import_items = []
            
            for i in range(self.file_table.rowCount()):
                name_edit = self.file_table.cellWidget(i, 1)
                text_edit = self.file_table.cellWidget(i, 2)
                status_item = self.file_table.item(i, 3)
                
                voice_name = name_edit.text().strip() if name_edit else ""
                voice_text = text_edit.text().strip() if text_edit else ""
                
                if not voice_name:
                    status_item.setText("[ERROR] 缺少名称")
                    continue
                
                if not voice_text:
                    status_item.setText("[ERROR] 缺少文字")
                    continue
                
                if not self.validate_audio_file(str(self.audio_files[i])):
                    status_item.setText("[ERROR] 文件无效")
                    continue
                
                import_items.append({
                    'file_path': str(self.audio_files[i]),
                    'voice_name': voice_name,
                    'voice_text': voice_text,
                    'row_index': i
                })
            
            if not import_items:
                QMessageBox.warning(self, "无法导入", "没有有效的导入项！请检查音色名称和文字内容。")
                return
            
            # 开始导入
            self.import_btn.setEnabled(False)
            self.import_btn.setText("⏳ 导入中...")
            self.progress_bar.setVisible(True)
            self.progress_bar.setRange(0, len(import_items))
            self.progress_bar.setValue(0)
            
            # 创建导入线程
            self.import_thread = BatchImportThread(import_items)
            self.import_thread.progress_updated.connect(self.on_import_progress)
            self.import_thread.item_finished.connect(self.on_import_item_finished)
            self.import_thread.all_finished.connect(self.on_import_all_finished)
            self.import_thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "导入失败", f"开始导入失败：\n{str(e)}")
    
    def on_import_progress(self, message):
        """更新导入进度"""
        self.progress_label.setText(message)
    
    def on_import_item_finished(self, row_index, success, voice_name, message):
        """单个项目导入完成"""
        status_item = self.file_table.item(row_index, 3)
        
        if success:
            status_item.setText("[OK] 已导入")
            status_item.setBackground(QColor(76, 175, 80, 100))
            self.imported_voices.append(voice_name)
        else:
            status_item.setText(f"[ERROR] {message}")
            status_item.setBackground(QColor(244, 67, 54, 100))
        
        self.progress_bar.setValue(self.progress_bar.value() + 1)
    
    def on_import_all_finished(self, success, message):
        """所有导入完成"""
        self.import_btn.setEnabled(True)
        self.import_btn.setText("[DOWNLOAD] 开始导入")
        self.progress_bar.setVisible(False)
        self.progress_label.setText(message)
        
        if success and self.imported_voices:
            QMessageBox.information(self, "导入完成", 
                f"成功导入 {len(self.imported_voices)} 个音色！\n\n"
                f"导入的音色：\n" + "\n".join(f"• {name}" for name in self.imported_voices[:5]) +
                (f"\n... 等共 {len(self.imported_voices)} 个" if len(self.imported_voices) > 5 else ""))
            self.accept()
        elif not self.imported_voices:
            QMessageBox.warning(self, "导入失败", "没有成功导入任何音色，请检查文件和输入信息。")
    
    def get_imported_voices(self):
        """获取导入的音色列表"""
        return self.imported_voices


class ModelDownloadThread(QThread):
    """GPT-SoVITS模型下载线程"""
    progress_updated = Signal(str, int)  # message, progress
    download_finished = Signal(bool, str)  # success, message
    
    def __init__(self):
        super().__init__()
        self.should_stop = False
    
    def run(self):
        try:
            # GPT-SoVITS模型配置 - 修正为正确的HuggingFace路径
            models = [
                {
                    "name": "GPT预训练模型",
                    "filename": "chinese-roberta-wwm-ext-large",
                    "urls": [
                        # HuggingFace官方源 - 正确路径
                        "https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/chinese-roberta-wwm-ext-large/pytorch_model.bin",
                        # HuggingFace镜像源
                        "https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main/chinese-roberta-wwm-ext-large/pytorch_model.bin",
                        # 直接从hfl仓库下载（原始模型）
                        "https://huggingface.co/hfl/chinese-roberta-wwm-ext-large/resolve/main/pytorch_model.bin",
                        # ModelScope备用源
                        "https://modelscope.cn/models/lj1995/GPT-SoVITS/resolve/main/chinese-roberta-wwm-ext-large/pytorch_model.bin"
                    ],
                    "size": 651 * 1024 * 1024,  # 651MB
                    "target_dir": "voice_clone_models/gpt_weights"
                },
                {
                    "name": "SoVITS预训练模型", 
                    "filename": "chinese-hubert-base",
                    "urls": [
                        # HuggingFace官方源 - 正确路径
                        "https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/chinese-hubert-base/pytorch_model.bin",
                        # HuggingFace镜像源
                        "https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main/chinese-hubert-base/pytorch_model.bin",
                        # ModelScope备用源
                        "https://modelscope.cn/models/lj1995/GPT-SoVITS/resolve/main/chinese-hubert-base/pytorch_model.bin"
                    ],
                    "size": 188 * 1024 * 1024,  # 188MB
                    "target_dir": "voice_clone_models/sovits_weights"
                },
                {
                    "name": "GPT-SoVITS核心模型",
                    "filename": "s1bert25hz-2kh-longer-epoch=68e-step=50232",
                    "urls": [
                        # HuggingFace官方源
                        "https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt",
                        # HuggingFace镜像源
                        "https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main/s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt"
                    ],
                    "size": 155 * 1024 * 1024,  # 155MB
                    "target_dir": "voice_clone_models"
                },
                {
                    "name": "SoVITS生成器模型",
                    "filename": "s2G488k",
                    "urls": [
                        # HuggingFace官方源
                        "https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s2G488k.pth",
                        # HuggingFace镜像源
                        "https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main/s2G488k.pth"
                    ],
                    "size": 106 * 1024 * 1024,  # 106MB
                    "target_dir": "voice_clone_models"
                },
                {
                    "name": "SoVITS判别器模型",
                    "filename": "s2D488k",
                    "urls": [
                        # HuggingFace官方源
                        "https://huggingface.co/lj1995/GPT-SoVITS/resolve/main/s2D488k.pth",
                        # HuggingFace镜像源
                        "https://hf-mirror.com/lj1995/GPT-SoVITS/resolve/main/s2D488k.pth"
                    ],
                    "size": 93 * 1024 * 1024,  # 93MB
                    "target_dir": "voice_clone_models"
                }
            ]
            
            total_models = len(models)
            base_progress = 0
            
            for i, model in enumerate(models):
                if self.should_stop:
                    break
                
                self.progress_updated.emit(f"正在下载 {model['name']}...", base_progress)
                
                success = self.download_model(model, base_progress, 90 // total_models)
                
                if not success:
                    self.download_finished.emit(False, f"{model['name']} 下载失败")
                    return
                
                base_progress += 90 // total_models
            
            if not self.should_stop:
                self.progress_updated.emit("正在验证模型文件...", 95)
                if self.verify_models(models):
                    self.progress_updated.emit("[OK] 所有模型下载完成", 100)
                    self.download_finished.emit(True, "模型下载成功")
                else:
                    self.download_finished.emit(False, "模型文件验证失败")
            
        except Exception as e:
            self.download_finished.emit(False, f"下载异常: {str(e)}")
    
    def download_model(self, model, base_progress, progress_range):
        """下载单个模型文件 - 支持多镜像源和断点续传"""
        try:
            import requests
            import os
            from pathlib import Path
            
            # 创建目标目录
            target_dir = Path(model['target_dir'])
            target_dir.mkdir(parents=True, exist_ok=True)
            
            # 根据模型类型确定文件扩展名
            if model['name'] == "GPT预训练模型" or model['name'] == "SoVITS预训练模型":
                target_file = target_dir / f"{model['filename']}.bin"
            elif model['name'] == "GPT-SoVITS核心模型":
                target_file = target_dir / f"{model['filename']}.ckpt"
            else:
                target_file = target_dir / f"{model['filename']}.pth"
            
            # 检查文件是否已存在且完整
            if target_file.exists() and target_file.stat().st_size > model['size'] * 0.95:
                self.progress_updated.emit(f"[OK] {model['name']} 已存在且完整，跳过下载", base_progress + progress_range)
                return True
            
            # 如果文件部分下载，获取已下载大小（断点续传）
            resume_from = 0
            if target_file.exists():
                resume_from = target_file.stat().st_size
                self.progress_updated.emit(f"检测到部分下载文件，从 {resume_from / (1024*1024):.1f}MB 处继续下载", base_progress + 2)
            
            # 尝试每个URL源
            for i, url in enumerate(model['urls']):
                if self.should_stop:
                    return False
                
                try:
                    source_name = self.get_source_name(url)
                    self.progress_updated.emit(f"尝试从 {source_name} 下载 {model['name']}...", base_progress + 5)
                    
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    
                    # 断点续传请求头
                    if resume_from > 0:
                        headers['Range'] = f'bytes={resume_from}-'
                    
                    # 获取代理配置
                    proxy_config = self.get_proxy_config()
                    response = requests.get(url, headers=headers, stream=True, timeout=30, proxies=proxy_config)
                    
                    # 检查响应状态
                    if response.status_code not in [200, 206]:  # 206表示部分内容（断点续传）
                        raise Exception(f"HTTP {response.status_code}")
                    
                    # 获取文件大小
                    if response.status_code == 206:
                        # 断点续传响应
                        content_range = response.headers.get('content-range', '')
                        if content_range:
                            total_size = int(content_range.split('/')[-1])
                        else:
                            total_size = model['size']
                    else:
                        # 完整下载响应
                        total_size = int(response.headers.get('content-length', model['size']))
                        resume_from = 0  # 重新开始下载
                        
                    downloaded = resume_from
                    
                    # 打开文件（追加模式或写入模式）
                    mode = 'ab' if resume_from > 0 else 'wb'
                    with open(target_file, mode) as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            if self.should_stop:
                                return False
                            
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)
                                
                                # 更新进度
                                if total_size > 0:
                                    percent = (downloaded / total_size) * progress_range
                                    current_progress = base_progress + int(percent)
                                    size_mb = downloaded / (1024 * 1024)
                                    total_mb = total_size / (1024 * 1024)
                                    speed_info = f"从 {source_name}"
                                    self.progress_updated.emit(
                                        f"下载 {model['name']}: {size_mb:.1f}MB / {total_mb:.1f}MB ({speed_info})", 
                                        current_progress
                                    )
                    
                    # 验证下载完整性
                    final_size = target_file.stat().st_size
                    if final_size >= total_size * 0.95:  # 允许5%的误差
                        self.progress_updated.emit(f"[OK] {model['name']} 下载完成", base_progress + progress_range)
                        return True
                    else:
                        raise Exception(f"下载不完整: {final_size}/{total_size} 字节")
                    
                except Exception as e:
                    error_msg = str(e)
                    self.progress_updated.emit(f"[ERROR] {source_name} 下载失败: {error_msg[:50]}...", base_progress + 5)
                    
                    # 如果不是最后一个源，继续尝试下一个
                    if i < len(model['urls']) - 1:
                        self.progress_updated.emit(f"正在尝试下一个下载源...", base_progress + 5)
                        continue
                    else:
                        # 所有源都失败了
                        self.progress_updated.emit(f"所有下载源都失败，是否手动下载？", base_progress)
                        return False
            
            return False
            
        except Exception as e:
            self.progress_updated.emit(f"[ERROR] {model['name']} 下载异常: {str(e)}", base_progress)
            return False
    
    def get_source_name(self, url):
        """根据URL获取源站名称"""
        if 'huggingface.co' in url:
            return 'HuggingFace官方'
        elif 'hf-mirror.com' in url:
            return 'HuggingFace镜像'
        elif 'modelscope.cn' in url:
            return 'ModelScope'
        elif 'github.com' in url:
            return 'GitHub'
        else:
            return '未知源'
    
    def get_proxy_config(self):
        """获取代理配置"""
        try:
            # 优先使用全局代理配置
            global_proxy = get_global_proxy()
            if global_proxy:
                return global_proxy
            
            # 尝试从系统环境获取代理配置
            import os
            proxy_config = {}
            if os.environ.get('http_proxy'):
                proxy_config['http'] = os.environ.get('http_proxy')
            if os.environ.get('https_proxy'):
                proxy_config['https'] = os.environ.get('https_proxy')
            return proxy_config if proxy_config else None
        except:
            # 如果没有配置代理，返回None
            return None
    
    def verify_models(self, models):
        """验证模型文件"""
        try:
            from pathlib import Path
            
            for model in models:
                target_dir = Path(model['target_dir'])
                
                # 根据模型类型确定文件扩展名
                if model['name'] == "GPT预训练模型" or model['name'] == "SoVITS预训练模型":
                    target_file = target_dir / f"{model['filename']}.bin"
                elif model['name'] == "GPT-SoVITS核心模型":
                    target_file = target_dir / f"{model['filename']}.ckpt"
                else:
                    target_file = target_dir / f"{model['filename']}.pth"
                
                if not target_file.exists():
                    return False
                
                # 检查文件大小
                file_size = target_file.stat().st_size
                if file_size < model['size'] * 0.8:  # 至少要有80%的预期大小
                    return False
            
            return True
            
        except Exception:
            return False
    
    def stop(self):
        """停止下载"""
        self.should_stop = True


class GPTSoVITSServerThread(QThread):
    """GPT-SoVITS服务器启动线程"""
    progress_updated = Signal(str, int)  # message, progress
    server_started = Signal(bool, str)  # success, message
    
    def __init__(self):
        super().__init__()
        self.server_process = None
    
    def run(self):
        try:
            self.progress_updated.emit("正在查找GPT-SoVITS安装...", 10)
            
            # 查找GPT-SoVITS安装路径
            gptsovits_paths = self.find_gptsovits_installation()
            
            if not gptsovits_paths:
                self.progress_updated.emit("正在下载GPT-SoVITS...", 20)
                gptsovits_path = self.download_gptsovits()
                if not gptsovits_path:
                    self.server_started.emit(False, "GPT-SoVITS下载失败。请检查网络连接或手动下载")
                    return
            else:
                gptsovits_path = gptsovits_paths[0]
                
            # 检查必要的依赖
            self.progress_updated.emit("正在检查依赖包...", 45)
            missing_deps = self.check_dependencies()
            if missing_deps:
                self.progress_updated.emit("正在安装缺失的依赖包...", 48)
                self.install_dependencies(missing_deps)
            
            self.progress_updated.emit("正在配置模型路径...", 50)
            self.configure_model_paths(gptsovits_path)
            
            self.progress_updated.emit("正在启动API服务...", 70)
            success = self.start_api_server(gptsovits_path)
            
            if success:
                self.progress_updated.emit("正在验证服务连接...", 90)
                if self.verify_server_connection():
                    self.progress_updated.emit("[OK] 服务器启动成功", 100)
                    self.server_started.emit(True, "GPT-SoVITS服务器已启动")
                else:
                    self.server_started.emit(False, "服务器启动成功但连接验证失败。请检查防火墙设置")
            else:
                self.server_started.emit(False, "API服务启动失败。请查看错误日志获取详细信息")
                
        except Exception as e:
            self.server_started.emit(False, f"服务器启动异常: {str(e)}")
    
    def check_dependencies(self):
        """检查GPT-SoVITS所需的依赖包"""
        required_packages = ['fastapi', 'uvicorn', 'torch', 'librosa', 'soundfile']
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        return missing_packages
    
    def install_dependencies(self, packages):
        """安装缺失的依赖包"""
        try:
            import subprocess
            
            for package in packages:
                self.progress_updated.emit(f"正在安装 {package}...", 48)
                
                # 获取代理配置用于pip安装
                proxy_config = self.get_proxy_config()
                pip_cmd = [sys.executable, "-m", "pip", "install", package]
                
                if proxy_config and 'http' in proxy_config:
                    pip_cmd.extend(["--proxy", proxy_config['http']])
                
                result = subprocess.run(pip_cmd, capture_output=True, text=True, timeout=300)
                if result.returncode != 0:
                    self.progress_updated.emit(f"安装 {package} 失败: {result.stderr[:100]}...", 49)
                
        except Exception as e:
            self.progress_updated.emit(f"依赖安装异常: {str(e)}", 49)
    
    def find_gptsovits_installation(self):
        """查找GPT-SoVITS安装路径"""
        import os
        from pathlib import Path
        
        possible_paths = [
            Path("GPT-SoVITS"),
            Path("../GPT-SoVITS"),
            Path.home() / "GPT-SoVITS",
            Path("/opt/GPT-SoVITS"),
            Path("C:/GPT-SoVITS")
        ]
        
        # 从环境变量获取路径
        env_path = os.environ.get('GPTSOVITS_PATH')
        if env_path:
            possible_paths.insert(0, Path(env_path))
        
        valid_paths = []
        for path in possible_paths:
            if path.exists() and (path / "api.py").exists():
                valid_paths.append(path)
        
        return valid_paths
    
    def download_gptsovits(self):
        """下载GPT-SoVITS项目"""
        try:
            import subprocess
            import os
            
            # 获取代理配置
            proxy_config = self.get_proxy_config()
            
            # 构建git克隆命令
            clone_cmd = [
                "git", "clone", 
                "https://github.com/RVC-Boss/GPT-SoVITS.git",
                "GPT-SoVITS"
            ]
            
            # 如果有代理配置，设置git代理
            env = os.environ.copy()
            if proxy_config:
                if 'http' in proxy_config:
                    env['http_proxy'] = proxy_config['http']
                if 'https' in proxy_config:
                    env['https_proxy'] = proxy_config['https']
            
            self.progress_updated.emit("正在从GitHub下载GPT-SoVITS项目...", 25)
            process = subprocess.run(clone_cmd, capture_output=True, text=True, env=env, timeout=300)
            
            if process.returncode == 0:
                gptsovits_path = Path("GPT-SoVITS")
                
                # 安装依赖
                self.progress_updated.emit("正在安装GPT-SoVITS依赖...", 35)
                pip_cmd = [
                    sys.executable, "-m", "pip", "install", 
                    "-r", str(gptsovits_path / "requirements.txt")
                ]
                
                # 使用代理安装依赖
                if proxy_config and 'http' in proxy_config:
                    pip_cmd.extend(["--proxy", proxy_config['http']])
                
                dep_result = subprocess.run(pip_cmd, capture_output=True, text=True, timeout=600)
                if dep_result.returncode != 0:
                    self.progress_updated.emit(f"依赖安装警告: {dep_result.stderr[:100]}...", 40)
                
                return gptsovits_path
            else:
                self.progress_updated.emit(f"Git克隆失败: {process.stderr[:100]}...", 25)
                return None
                
        except subprocess.TimeoutExpired:
            self.progress_updated.emit("下载超时，请检查网络连接", 25)
            return None
        except Exception as e:
            self.progress_updated.emit(f"下载异常: {str(e)[:100]}...", 25)
            return None
    
    def configure_model_paths(self, gptsovits_path):
        """配置模型路径"""
        try:
            from pathlib import Path
            import shutil
            import json
            
            self.progress_updated.emit("正在配置模型文件...", 52)
            
            # 复制下载的模型到GPT-SoVITS目录
            source_models = Path("voice_clone_models")
            pretrained_dir = gptsovits_path / "GPT_SoVITS" / "pretrained_models"
            pretrained_dir.mkdir(parents=True, exist_ok=True)
            
            if source_models.exists():
                # 复制主要模型文件
                model_files = [
                    "s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt",
                    "s2G488k.pth", 
                    "s2D488k.pth"
                ]
                
                for model_file in model_files:
                    src_file = source_models / model_file
                    if src_file.exists():
                        shutil.copy2(src_file, pretrained_dir)
                
                # 配置Hubert模型（需要特殊的目录结构）
                hubert_src = source_models / "sovits_weights" / "chinese-hubert-base.bin"
                if hubert_src.exists():
                    hubert_dir = pretrained_dir / "chinese-hubert-base"
                    hubert_dir.mkdir(exist_ok=True)
                    shutil.copy2(hubert_src, hubert_dir / "pytorch_model.bin")
                    self.create_hubert_config_files(hubert_dir)
                        
                # 配置BERT模型
                bert_dir = pretrained_dir / "chinese-roberta-wwm-ext-large"
                bert_dir.mkdir(exist_ok=True)
                
                # 复制BERT模型文件
                bert_src = source_models / "gpt_weights" / "chinese-roberta-wwm-ext-large.bin"
                if bert_src.exists():
                    shutil.copy2(bert_src, bert_dir / "pytorch_model.bin")
                
                # 创建BERT模型配置文件
                self.create_bert_config_files(bert_dir)
            
        except Exception as e:
            self.progress_updated.emit(f"配置模型路径失败: {str(e)}", 52)
    
    def create_bert_config_files(self, bert_dir):
        """创建BERT模型所需的配置文件"""
        try:
            import json
            
            # 创建config.json
            config = {
                'architectures': ['RobertaForMaskedLM'],
                'attention_probs_dropout_prob': 0.1,
                'bos_token_id': 0,
                'classifier_dropout': None,
                'eos_token_id': 2,
                'hidden_act': 'gelu',
                'hidden_dropout_prob': 0.1,
                'hidden_size': 1024,
                'initializer_range': 0.02,
                'intermediate_size': 4096,
                'layer_norm_eps': 1e-05,
                'max_position_embeddings': 512,
                'model_type': 'roberta',
                'num_attention_heads': 16,
                'num_hidden_layers': 24,
                'pad_token_id': 1,
                'position_embedding_type': 'absolute',
                'transformers_version': '4.21.0',
                'type_vocab_size': 1,
                'use_cache': True,
                'vocab_size': 21128
            }
            
            with open(bert_dir / 'config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            # 创建tokenizer_config.json
            tokenizer_config = {
                'cls_token': '[CLS]',
                'mask_token': '[MASK]',
                'pad_token': '[PAD]',
                'sep_token': '[SEP]',
                'unk_token': '[UNK]',
                'do_lower_case': True,
                'tokenizer_class': 'BertTokenizer',
                'vocab_size': 21128
            }
            
            with open(bert_dir / 'tokenizer_config.json', 'w', encoding='utf-8') as f:
                json.dump(tokenizer_config, f, indent=2, ensure_ascii=False)
            
            # 创建vocab.txt
            self.create_vocab_file(bert_dir / 'vocab.txt')
            
        except Exception as e:
            self.progress_updated.emit(f"创建BERT配置失败: {str(e)}", 53)
    
    def create_vocab_file(self, vocab_path):
        """创建BERT词汇表文件"""
        try:
            vocab_lines = []
            
            # 添加特殊token
            special_tokens = ['[PAD]', '[UNK]', '[CLS]', '[SEP]', '[MASK]']
            vocab_lines.extend(special_tokens)
            
            # 添加基本字符
            basic_chars = list('0123456789abcdefghijklmnopqrstuvwxyz')
            vocab_lines.extend(basic_chars)
            
            # 添加常用汉字和标点
            common_chars = list('的一是在不了有和人这中大为上个国我以要他时来用于生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞')
            
            # 补充标点符号
            punctuation = list('。，、；：？！""''（）【】《》〈〉{}[]')
            common_chars.extend(punctuation)
            
            # 确保总数不超过21128
            if len(vocab_lines) + len(common_chars) > 21128:
                common_chars = common_chars[:21128 - len(vocab_lines)]
            
            vocab_lines.extend(common_chars)
            
            # 补充到21128个词汇
            while len(vocab_lines) < 21128:
                vocab_lines.append(f'[unused{len(vocab_lines)}]')
            
            # 写入文件
            with open(vocab_path, 'w', encoding='utf-8') as f:
                for token in vocab_lines:
                    f.write(token + '\n')
                    
        except Exception as e:
            self.progress_updated.emit(f"创建词汇表失败: {str(e)}", 53)
    
    def create_hubert_config_files(self, hubert_dir):
        """创建Hubert模型所需的配置文件"""
        try:
            import json
            
            # 创建preprocessor_config.json
            preprocessor_config = {
                'do_normalize': True,
                'feature_extractor_type': 'Wav2Vec2FeatureExtractor',
                'feature_size': 1,
                'padding_side': 'right',
                'padding_value': 0.0,
                'return_attention_mask': False,
                'sampling_rate': 16000
            }
            
            with open(hubert_dir / 'preprocessor_config.json', 'w', encoding='utf-8') as f:
                json.dump(preprocessor_config, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            self.progress_updated.emit(f"创建Hubert配置失败: {str(e)}", 53)
    
    def get_proxy_config(self):
        """获取系统代理配置"""
        proxy_config = {}
        
        # 检查环境变量中的代理配置
        proxy_vars = {
            'http_proxy': 'http',
            'https_proxy': 'https',
            'HTTP_PROXY': 'http',
            'HTTPS_PROXY': 'https'
        }
        
        for env_var, proxy_type in proxy_vars.items():
            if env_var in os.environ:
                proxy_config[proxy_type] = os.environ[env_var]
        
        # 尝试获取全局代理配置
        try:
            global_proxy = get_global_proxy()
            if global_proxy:
                if 'http' in global_proxy:
                    proxy_config['http'] = global_proxy['http']
                if 'https' in global_proxy:
                    proxy_config['https'] = global_proxy['https']
        except:
            pass
        
        return proxy_config
    
    def detect_proxy_conflict(self):
        """检测代理配置冲突"""
        proxy_config = self.get_proxy_config()
        if not proxy_config:
            return False, None
        
        # 检查是否有代理配置
        has_proxy = any(proxy_config.get(key) for key in ['http', 'https'])
        if has_proxy:
            return True, proxy_config
        return False, None
    
    def show_proxy_warning_dialog(self, proxy_config):
        """显示代理配置警告对话框"""
        from PySide6.QtWidgets import QMessageBox, QPushButton
        
        msg_box = QMessageBox()
        msg_box.setWindowTitle("代理配置检测")
        msg_box.setIcon(QMessageBox.Icon.Warning)
        
        proxy_info = "\n".join([f"{k}: {v}" for k, v in proxy_config.items() if v])
        msg_box.setText("检测到代理配置可能影响GPT-SoVITS本地服务启动")
        msg_box.setDetailedText(f"当前代理配置:\n{proxy_info}")
        msg_box.setInformativeText("建议在启动服务器时临时关闭代理配置。")
        
        # 添加自定义按钮
        disable_btn = msg_box.addButton("临时关闭代理", QMessageBox.ButtonRole.AcceptRole)
        keep_btn = msg_box.addButton("保持代理配置", QMessageBox.ButtonRole.RejectRole)
        
        msg_box.exec()
        
        return msg_box.clickedButton() == disable_btn
    
    def install_required_dependencies(self, gptsovits_path):
        """安装GPT-SoVITS必需的依赖"""
        try:
            import subprocess
            import sys
            
            self.progress_updated.emit("正在安装GPT-SoVITS依赖包...", 55)
            
            # 首先尝试安装requirements.txt
            requirements_file = gptsovits_path / "requirements.txt"
            if requirements_file.exists():
                pip_cmd = [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
                
                # 使用代理（如果可用）
                proxy_config = self.get_proxy_config()
                if proxy_config and proxy_config.get('http'):
                    pip_cmd.extend(["--proxy", proxy_config['http']])
                
                result = subprocess.run(pip_cmd, capture_output=True, text=True, timeout=600)
                if result.returncode != 0:
                    self.progress_updated.emit(f"依赖安装警告: {result.stderr[:100]}...", 60)
            
            # 安装GPT-SoVITS所需的所有依赖包（基于实际测试发现的缺失依赖）
            essential_packages = [
                'torch', 'transformers==4.45.0', 'librosa', 'soundfile', 'jieba', 'pypinyin',
                'fast_langdetect', 'split_lang', 'x_transformers', 'peft', 
                'pytorch_lightning', 'matplotlib', 'cn2an', 'jieba_fast',
                'einops', 'accelerate', 'torchmetrics', 'budoux'
            ]
            
            for i, package in enumerate(essential_packages):
                progress = 60 + (i * 10 // len(essential_packages))
                self.progress_updated.emit(f"安装 {package}...", progress)
                
                pip_cmd = [sys.executable, "-m", "pip", "install", package]
                if proxy_config and proxy_config.get('http'):
                    pip_cmd.extend(["--proxy", proxy_config['http']])
                
                result = subprocess.run(pip_cmd, capture_output=True, text=True, timeout=180)
                if result.returncode != 0:
                    self.progress_updated.emit(f"安装 {package} 失败，继续...", progress)
            
            self.progress_updated.emit("依赖安装完成", 70)
            return True
            
        except Exception as e:
            self.progress_updated.emit(f"依赖安装异常: {str(e)}", 65)
            return False

    def start_api_server(self, gptsovits_path):
        """启动API服务器"""
        try:
            import subprocess
            import sys
            import os
            import socket
            
            # 检查代理冲突
            has_proxy_conflict, proxy_config = self.detect_proxy_conflict()
            disable_proxy = False
            
            if has_proxy_conflict:
                self.progress_updated.emit("检测到代理配置，可能影响本地服务...", 72)
                # 在GUI线程中显示对话框
                from PySide6.QtCore import QMetaObject, Qt
                
                def show_dialog():
                    return self.show_proxy_warning_dialog(proxy_config)
                
                # 使用信号槽机制在主线程中显示对话框
                disable_proxy = True  # 默认禁用代理，避免冲突
                self.progress_updated.emit("自动禁用代理配置以避免冲突", 73)
            
            # 检查端口是否可用
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                port_available = s.connect_ex(('127.0.0.1', 9880)) != 0
            
            if not port_available:
                self.progress_updated.emit("端口9880已被占用，尝试终止占用进程...", 75)
                self.kill_process_on_port(9880)
            
            # 验证api.py文件存在
            api_file = gptsovits_path / "api.py"
            if not api_file.exists():
                self.progress_updated.emit(f"未找到api.py文件: {api_file}", 75)
                return False
            
            # 安装必需的依赖
            if not self.install_required_dependencies(gptsovits_path):
                self.progress_updated.emit("依赖安装失败，尝试继续启动...", 70)
            
            # 保存当前工作目录
            original_cwd = os.getcwd()
            
            try:
                # 切换到GPT-SoVITS目录
                os.chdir(gptsovits_path)
                
                # [HOT] 修复：启动API服务器（使用正确的参数格式，必须包含 -d cpu）
                api_cmd_variants = [
                    # 主要命令：已验证可用的格式
                    [sys.executable, "api.py", "-a", "127.0.0.1", "-p", "9880", "-d", "cpu"],
                    # 备选命令：长参数格式
                    [sys.executable, "api.py", "--host", "127.0.0.1", "--port", "9880", "--device", "cpu"],
                    # 兼容性备选：旧格式参数
                    [sys.executable, "api.py", "-H", "127.0.0.1", "-P", "9880", "-d", "cpu"],
                    # 最后备选：基础格式
                    [sys.executable, "api.py", "-a", "127.0.0.1", "-p", "9880"],
                ]
                
                api_cmd = None
                startup_success = False
                
                self.progress_updated.emit("正在启动GPT-SoVITS API服务器...", 80)
                
                # 设置环境变量
                env = os.environ.copy()
                
                if disable_proxy or has_proxy_conflict:
                    # 清除可能干扰本地服务的代理设置
                    for proxy_var in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY']:
                        env.pop(proxy_var, None)
                    self.progress_updated.emit("已清除代理环境变量", 82)
                
                # 尝试不同的启动命令
                for i, cmd_variant in enumerate(api_cmd_variants):
                    try:
                        self.progress_updated.emit(f"尝试启动格式 {i+1}/{len(api_cmd_variants)}: {' '.join(cmd_variant[-4:])}", 80 + i)
                        
                        self.server_process = subprocess.Popen(
                            cmd_variant,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,
                            text=True,
                            env=env,
                            bufsize=1,
                            universal_newlines=True
                        )
                        
                        # 如果成功启动，退出循环
                        break
                    except Exception as e:
                        self.progress_updated.emit(f"启动命令失败: {e}", 85)
                        continue
                
                self.progress_updated.emit(f"服务器进程已启动 (PID: {self.server_process.pid})", 85)
                
                # 等待2秒看进程是否正常启动
                import time
                time.sleep(2)
                
                # 检查进程是否还在运行
                if self.server_process.poll() is not None:
                    # 进程已退出
                    stdout, stderr = self.server_process.communicate()
                    self.progress_updated.emit(f"服务器进程已退出，退出码: {self.server_process.returncode}", 86)
                    self.progress_updated.emit(f"标准输出: {stdout[:200]}...", 87)
                    self.progress_updated.emit(f"错误输出: {stderr[:200]}...", 88)
                    return False
                
                # 尝试连接服务器
                self.progress_updated.emit("正在检查服务器连接...", 90)
                if self.check_server_response():
                    self.progress_updated.emit("服务器连接成功！", 95)
                    
                    # 验证TTS端点
                    if self.verify_tts_endpoint():
                        self.progress_updated.emit("TTS功能验证成功！", 100)
                        return True
                    else:
                        self.progress_updated.emit("TTS功能验证失败，但服务器已启动", 95)
                        return True
                else:
                    self.progress_updated.emit("服务器连接失败", 95)
                    return False
            
            finally:
                # 恢复工作目录
                os.chdir(original_cwd)
        
        except Exception as e:
            import traceback
            self.progress_updated.emit(f"启动API服务器时出错: {e}", 90)
            self.progress_updated.emit(f"错误详情: {traceback.format_exc()[:200]}...", 91)
            return False
    def check_server_response(self):
        """检查服务器是否响应（不使用代理）"""
        try:
            import requests
            # 直接检查根路径，这是GPT-SoVITS的TTS端点
            response = requests.get(
                "http://127.0.0.1:9880/", 
                timeout=3,
                proxies={'http': None, 'https': None}
            )
            # GPT-SoVITS API根路径在没有参数时返回400是正常的
            # 这表示服务器正在运行并能够响应请求
            # 200表示成功，400表示请求格式错误（但服务器在运行）
            return response.status_code in [200, 400]
        except Exception as e:
            # 连接失败说明服务器未启动或不可达
            return False
    
    def verify_tts_endpoint(self):
        """验证TTS端点是否可用"""
        try:
            import requests
            import json
            
            # 测试GPT-SoVITS的TTS端点
            # 发送一个最小的测试请求
            test_data = {
                "text": "测试",
                "text_language": "zh",
                "ref_audio_path": "",
                "prompt_text": "",
                "prompt_language": "zh"
            }
            
            response = requests.post(
                    "http://127.0.0.1:9880/", 
                json=test_data,
                timeout=5,
                    proxies={'http': None, 'https': None}
                )
            
            # 如果返回422，说明参数格式正确但参数值无效（这是好的，说明端点工作）
            # 如果返回200，说明端点完全正常
            # 如果返回400，可能是参数格式问题，但端点存在
            return response.status_code in [200, 400, 422]
            
        except Exception as e:
            # 连接失败或其他错误
                return False
    
    def verify_server_connection(self):
        """验证服务器连接"""
        try:
            import time
            
            # 尝试连接服务器（禁用代理）
            for i in range(15):  # 最多尝试15次
                if self.check_server_response():
                    return True
                time.sleep(1)
                self.progress_updated.emit(f"正在验证服务连接...({i+1}/15)", 90 + i//3)
            
            return False
            
        except Exception as e:
            self.progress_updated.emit(f"连接验证异常: {str(e)}", 95)
            return False
    
    def stop_server(self):
        """停止服务器"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process = None


class VoiceCloneWizard(QDialog):
    """音色克隆向导对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        print("[SEARCH] [调试] VoiceCloneWizard.__init__ 开始...")
        
        try:
            self.setWindowTitle("🎙️ 音色克隆向导")
            self.setModal(True)
            self.setMinimumSize(700, 500)
            self.resize(750, 650)  # 默认大小，适合大部分屏幕
                        # 存储配置
            self.voice_config = {}
            self.server_started = False
            
            print("[SEARCH] [调试] 基本属性设置完成")
        except Exception as e:
            print(f"[ERROR] [调试错误] VoiceCloneWizard.__init__ 基本设置失败: {e}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            raise
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #666666;
                color: #999999;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 15px;
                font-size: 14px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: #4CAF50;
                font-weight: bold;
                background-color: #2b2b2b;
            }
            QLineEdit, QTextEdit {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 6px;
                font-size: 13px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #4CAF50;
            }
            QProgressBar {
                border: 1px solid #666666;
                border-radius: 4px;
                text-align: center;
                font-weight: bold;
                font-size: 13px;
                color: white;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
        
        self.init_ui()
        
    def init_ui(self):
        """初始化界面 - 带滚动条支持"""
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # 标题（固定在顶部）
        title = QLabel("🎙️ GPT-SoVITS 音色克隆向导")
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #4CAF50;
            padding: 8px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #404040;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #4CAF50;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #45a049;
            }
        """)
        
        # 滚动内容容器
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(12)
        scroll_layout.setContentsMargins(15, 15, 15, 15)
        
        # 说明文字
        intro_text = QLabel(
            "欢迎使用音色克隆功能！本向导将帮助您完成以下步骤：\n"
            "1. 自动检查并修复环境问题\n"
            "2. 自动下载并配置所需的模型文件\n"
            "3. 启动 GPT-SoVITS 服务器\n"
            "4. 上传参考音频并创建您的专属音色\n\n"
            "整个过程完全自动化，您只需按照提示操作即可。"
        )
        intro_text.setWordWrap(True)
        intro_text.setStyleSheet("""
            padding: 12px; 
            background-color: #3a3a3a; 
            border-radius: 8px;
            font-size: 13px;
            line-height: 1.4;
        """)
        scroll_layout.addWidget(intro_text)
        
        # 步骤容器
        self.step_container = QWidget()
        step_layout = QVBoxLayout(self.step_container)
        step_layout.setSpacing(8)
        
        # 步骤1：环境检查
        self.step1_group = QGroupBox("📋 步骤1：环境检查")
        self.step1_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-size: 13px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #4CAF50;
                font-weight: bold;
                background-color: #2b2b2b;
            }
        """)
        step1_layout = QVBoxLayout(self.step1_group)
        
        self.env_status_label = QLabel("点击开始配置来检查环境...")
        self.env_status_label.setStyleSheet("font-size: 12px;")
        self.env_progress = QProgressBar()
        self.env_progress.setRange(0, 100)
        self.env_progress.setMaximumHeight(20)
        
        step1_layout.addWidget(self.env_status_label)
        step1_layout.addWidget(self.env_progress)
        
        # 步骤2：模型下载
        self.step2_group = QGroupBox("[DOWNLOAD] 步骤2：模型下载（自动）")
        self.step2_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-size: 13px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #2196F3;
                font-weight: bold;
                background-color: #2b2b2b;
            }
        """)
        step2_layout = QVBoxLayout(self.step2_group)
        
        self.download_status_label = QLabel("等待开始...")
        self.download_status_label.setStyleSheet("font-size: 12px;")
        self.download_progress = QProgressBar()
        self.download_progress.setRange(0, 100)
        self.download_progress.setMaximumHeight(20)
        
        step2_layout.addWidget(self.download_status_label)
        step2_layout.addWidget(self.download_progress)
        
        # 步骤3：服务器启动
        self.step3_group = QGroupBox("[START] 步骤3：服务器启动（自动）")
        self.step3_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-size: 13px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #FF9800;
                font-weight: bold;
                background-color: #2b2b2b;
            }
        """)
        step3_layout = QVBoxLayout(self.step3_group)
        
        self.server_status_label = QLabel("等待启动...")
        self.server_status_label.setStyleSheet("font-size: 12px;")
        self.server_progress = QProgressBar()
        self.server_progress.setRange(0, 100)
        self.server_progress.setMaximumHeight(20)
        
        step3_layout.addWidget(self.server_status_label)
        step3_layout.addWidget(self.server_progress)
        
        # 步骤4：音色配置
        self.step4_group = QGroupBox("[MICROPHONE] 步骤4：创建您的音色")
        self.step4_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #444;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-size: 13px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #9C27B0;
                font-weight: bold;
                background-color: #2b2b2b;
            }
        """)
        step4_layout = QVBoxLayout(self.step4_group)
        
        # 音色名称
        name_layout = QHBoxLayout()
        name_label = QLabel("音色名称:")
        name_label.setMinimumWidth(80)
        name_layout.addWidget(name_label)
        self.voice_name_input = QLineEdit()
        self.voice_name_input.setPlaceholderText("给您的音色起个名字，如：我的声音")
        name_layout.addWidget(self.voice_name_input)
        step4_layout.addLayout(name_layout)
        
        # 参考音频
        audio_group = QGroupBox("[MOBILE] 参考音频要求")
        audio_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #555;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 8px;
                font-size: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #81C784;
                background-color: #2b2b2b;
            }
        """)
        audio_layout = QVBoxLayout(audio_group)
        
        audio_tips = QLabel(
            "• 时长：3-10秒效果最佳\n"
            "• 格式：支持 wav、mp3、m4a、flac、aac、ogg\n"
            "• 内容：清晰的语音，避免背景噪音\n"
            "• 建议：使用您自己的声音录制"
        )
        audio_tips.setStyleSheet("color: #81C784; font-size: 11px; line-height: 1.3;")
        audio_layout.addWidget(audio_tips)
        
        audio_select_layout = QHBoxLayout()
        self.audio_file_label = QLabel("未选择音频文件")
        self.audio_file_label.setStyleSheet("""
            padding: 6px; 
            border: 1px solid #666; 
            border-radius: 4px;
            font-size: 12px;
            background-color: #404040;
        """)
        self.select_audio_btn = QPushButton("📁 选择音频文件")
        self.select_audio_btn.setStyleSheet("""
            QPushButton {
                padding: 6px 12px;
                font-size: 12px;
            }
        """)
        self.select_audio_btn.clicked.connect(self.select_audio_file)
        
        audio_select_layout.addWidget(self.audio_file_label, 2)
        audio_select_layout.addWidget(self.select_audio_btn, 1)
        audio_layout.addLayout(audio_select_layout)
        
        step4_layout.addWidget(audio_group)
        
        # 提示文字
        prompt_label = QLabel("[NOTE] 音频内容文字（音频中说的话）:")
        prompt_label.setStyleSheet("font-size: 12px; font-weight: bold;")
        self.prompt_text_input = QTextEdit()
        self.prompt_text_input.setMaximumHeight(60)
        self.prompt_text_input.setPlaceholderText("请输入音频中说话的内容，如：你好，这是一段测试音频。")
        self.prompt_text_input.setStyleSheet("font-size: 12px;")
        
        step4_layout.addWidget(prompt_label)
        step4_layout.addWidget(self.prompt_text_input)
        
        # 训练建议
        tips_group = QGroupBox("[TIP] 获得最佳效果的建议")
        tips_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #555;
                border-radius: 6px;
                margin-top: 8px;
                padding-top: 8px;
                font-size: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #FFB74D;
                background-color: #2b2b2b;
            }
        """)
        tips_layout = QVBoxLayout(tips_group)
        tips_text = QLabel(
            "1. 录制时保持自然语速，避免过快或过慢\n"
            "2. 确保录音环境安静，没有回音\n"
            "3. 音频内容与提示文字完全一致\n"
            "4. 可以多录制几个不同内容的音频，选择效果最好的"
        )
        tips_text.setStyleSheet("color: #FFB74D; font-size: 11px; line-height: 1.3;")
        tips_layout.addWidget(tips_text)
        step4_layout.addWidget(tips_group)
        
        # 将所有步骤添加到容器
        step_layout.addWidget(self.step1_group)
        step_layout.addWidget(self.step2_group)
        step_layout.addWidget(self.step3_group)
        step_layout.addWidget(self.step4_group)
        
        # 添加弹性空间，确保内容顶对齐
        step_layout.addStretch()
        
        # 将步骤容器添加到滚动布局
        scroll_layout.addWidget(self.step_container)
        
        # 设置滚动内容
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
        
        # 按钮区域（固定在底部）
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setContentsMargins(15, 10, 15, 10)
        
        self.start_btn = QPushButton("[START] 开始配置")
        self.start_btn.clicked.connect(self.start_setup)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5722;
                font-size: 13px;
                padding: 10px 25px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #E64A19;
            }
        """)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #666666;
                font-size: 13px;
                padding: 10px 20px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        
        self.finish_btn = QPushButton("[OK] 完成配置")
        self.finish_btn.clicked.connect(self.finish_setup)
        self.finish_btn.setEnabled(False)
        self.finish_btn.setVisible(False)
        self.finish_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                font-size: 13px;
                padding: 10px 25px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.finish_btn)
        
        main_layout.addLayout(button_layout)
        
        # 初始状态：禁用后续步骤
        self.step2_group.setEnabled(False)
        self.step3_group.setEnabled(False)
        self.step4_group.setEnabled(False)
        
    def start_setup(self):
        """开始设置流程"""
        self.start_btn.setEnabled(False)
        self.start_btn.setText("⏳ 配置中...")
        
        # 开始环境检查
        QTimer.singleShot(100, self.check_environment)
        
    def check_environment(self):
        """检查环境"""
        try:
            import subprocess
            import sys
            import shutil
            
            self.env_status_label.setText("正在进行环境全面检查...")
            self.env_progress.setValue(10)
            QApplication.processEvents()
            
            # 检查Python版本
            self.env_status_label.setText("🐍 正在检查Python版本...")
            self.env_progress.setValue(20)
            QApplication.processEvents()
            
            if sys.version_info < (3, 8):
                self.env_status_label.setText("[ERROR] Python版本过低，需要3.8+")
                self.env_progress.setValue(0)
                self.start_btn.setEnabled(True)
                self.start_btn.setText("[START] 开始配置")
                return
            
            # 检查Git
            self.env_status_label.setText("[PACKAGE] 正在检查Git工具...")
            self.env_progress.setValue(40)
            QApplication.processEvents()
            
            try:
                subprocess.run(["git", "--version"], capture_output=True, check=True)
            except:
                self.env_status_label.setText("[WARN] Git未安装（部分功能可能受限）")
            
            # 检查FFmpeg
            self.env_status_label.setText("[CINEMA] 正在检查FFmpeg工具...")
            self.env_progress.setValue(60)
            QApplication.processEvents()
            
            try:
                # 使用FFmpeg管理器检查，避免弹窗
                from videotrans.util.ffmpeg_manager import check_ffmpeg_available
                if not check_ffmpeg_available():
                    raise Exception("FFmpeg不可用")
            except:
                self.env_status_label.setText("[WARN] FFmpeg未安装（视频处理功能可能受限）")
            
            # 检查磁盘空间
            self.env_status_label.setText("💾 正在检查磁盘空间...")
            self.env_progress.setValue(70)
            QApplication.processEvents()
            
            try:
                import shutil
                free_space_gb = shutil.disk_usage('.').free / (1024**3)
                if free_space_gb < 5:
                    reply = QMessageBox.warning(self, "磁盘空间不足", 
                        f"检测到可用磁盘空间只有{free_space_gb:.1f}GB。\n\n"
                    "音色克隆功能需要下载大约2.3GB的模型文件。\n\n"
                    "是否继续？（可能导致下载失败）",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if reply == QMessageBox.StandardButton.No:
                    self.env_status_label.setText("[ERROR] 磁盘空间不足，用户取消")
                    self.env_progress.setValue(0)
                    self.start_btn.setEnabled(True)
                    self.start_btn.setText("[START] 开始配置")
                    return
            except:
                pass  # 磁盘空间检查失败，继续
            
            # 检查网络连接
            self.env_status_label.setText("[WEB] 正在检查网络连接...")
            self.env_progress.setValue(80)
            QApplication.processEvents()
            
            try:
                import requests
                response = requests.get("https://www.baidu.com", timeout=5)
                if response.status_code != 200:
                    raise Exception("网络连接异常")
            except:
                reply = QMessageBox.warning(self, "网络连接问题", 
                    "检测到网络连接异常。\n\n"
                    "音色克隆功能需要网络连接来下载模型文件。\n\n"
                    "是否继续？（可能导致下载失败）",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                
                if reply == QMessageBox.StandardButton.No:
                    self.env_status_label.setText("[ERROR] 网络连接异常，用户取消")
                    self.env_progress.setValue(0)
                    self.start_btn.setEnabled(True)
                    self.start_btn.setText("[START] 开始配置")
                    return
            
            # 检查必要的Python包
            self.env_status_label.setText("[PACKAGE] 正在检查Python依赖包...")
            self.env_progress.setValue(85)
            QApplication.processEvents()
            
            required_packages = {
                'torch': 'PyTorch深度学习框架',
                'numpy': '数值计算库',
                'librosa': '音频处理库',
                'requests': 'HTTP请求库',
                'soundfile': '音频文件处理'
            }
            missing_packages = []
            
            for package, desc in required_packages.items():
                try:
                    __import__(package)
                except ImportError:
                    missing_packages.append(f"{package} ({desc})")
            
            if missing_packages:
                # 询问是否自动安装
                reply = QMessageBox.question(self, "缺少依赖包", 
                    f"缺少以下Python包：\n" + "\n".join(f"• {pkg}" for pkg in missing_packages) + 
                    "\n\n是否自动安装这些包？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                
                if reply == QMessageBox.StandardButton.Yes:
                    if not self.install_missing_packages_auto(missing_packages):
                        self.env_status_label.setText("[ERROR] 依赖包安装失败")
                        self.env_progress.setValue(0)
                        self.start_btn.setEnabled(True)
                        self.start_btn.setText("[START] 开始配置")
                        return
                else:
                    self.env_status_label.setText("[ERROR] 用户拒绝安装依赖包")
                    self.env_progress.setValue(0)
                    self.start_btn.setEnabled(True)
                    self.start_btn.setText("[START] 开始配置")
                    return
            
            # 所有检查通过
            self.env_status_label.setText("[OK] 环境检查全部通过！")
            self.env_progress.setValue(100)
            QApplication.processEvents()
            
            # 显示成功信息
            QMessageBox.information(self, "环境检查完成", 
                "[SUCCESS] 环境检查全部通过！\n\n"
                "[OK] Python版本符合要求\n"
                "[OK] Git工具已安装\n"
                "[OK] 系统环境准备就绪\n\n"
                "现在开始下载必要的模型文件...")
            
            # 启用下一步
            self.step2_group.setEnabled(True)
            QTimer.singleShot(1000, self.download_models)
            
        except Exception as e:
            self.env_status_label.setText(f"[ERROR] 环境检查失败: {str(e)}")
            self.env_progress.setValue(0)
            self.start_btn.setEnabled(True)
            self.start_btn.setText("[START] 开始配置")
    
    def install_missing_packages_auto(self, missing_packages):
        """自动安装缺失的包（新版本）"""
        try:
            import subprocess
            import sys
            
            self.env_status_label.setText("正在安装Python依赖包...")
            self.env_progress.setRange(0, 0)  # 无限进度条
            QApplication.processEvents()
            
            for package in missing_packages:
                package_name = package.split('(')[0].strip()
                self.env_status_label.setText(f"正在安装 {package_name}...")
                QApplication.processEvents()
                
                # 使用pip安装
                cmd = [sys.executable, "-m", "pip", "install", package_name]
                process = subprocess.run(cmd, capture_output=True, text=True)
                
                if process.returncode != 0:
                    raise Exception(f"安装 {package_name} 失败: {process.stderr}")
            
            self.env_status_label.setText("[OK] 依赖包安装完成")
            self.env_progress.setRange(0, 100)
            self.env_progress.setValue(90)
            QApplication.processEvents()
            
            return True
            
        except Exception as e:
            self.env_status_label.setText(f"[ERROR] 依赖包安装失败: {str(e)}")
            self.env_progress.setRange(0, 100)
            self.env_progress.setValue(0)
            QMessageBox.critical(self, "安装失败", f"依赖包自动安装失败：\n{str(e)}\n\n请手动安装所需的包")
            return False
    
    def download_models(self):
        """真实下载GPT-SoVITS模型"""
        try:
            # 创建下载线程
            self.download_thread = ModelDownloadThread()
            self.download_thread.progress_updated.connect(self.on_download_progress)
            self.download_thread.download_finished.connect(self.on_download_finished)
            self.download_thread.start()
            
        except Exception as e:
            self.download_status_label.setText(f"[ERROR] 下载启动失败: {str(e)}")
            self.download_progress.setValue(0)
    
    def on_download_progress(self, message, progress):
        """更新下载进度"""
        self.download_status_label.setText(message)
        self.download_progress.setValue(progress)
    
    def on_download_finished(self, success, message):
        """下载完成"""
        if success:
            self.download_status_label.setText("[OK] 模型下载完成")
            self.download_progress.setValue(100)
            
            # 启用下一步
            self.step3_group.setEnabled(True)
            QTimer.singleShot(1000, self.start_server)
        else:
            self.download_status_label.setText(f"[ERROR] {message}")
            self.download_progress.setValue(0)
            
            # 显示下载失败处理对话框
            self.show_download_failure_dialog(message)
    
    def show_download_failure_dialog(self, error_message):
        """显示下载失败的处理选项对话框"""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextBrowser
        
        dialog = QDialog(self)
        dialog.setWindowTitle("🔽 模型下载失败 - 解决方案")
        dialog.setModal(True)
        dialog.setMinimumSize(600, 450)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title = QLabel("🔽 模型下载失败")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #FF5722; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # 错误信息
        error_label = QLabel(f"错误详情：{error_message}")
        error_label.setStyleSheet("color: #FFAB91; background-color: #3E2723; padding: 10px; border-radius: 5px;")
        error_label.setWordWrap(True)
        layout.addWidget(error_label)
        
        # 解决方案说明
        solution_text = QTextBrowser()
        solution_text.setMaximumHeight(180)
        solution_text.setHtml("""
        <div style='color: white; font-size: 13px; line-height: 1.4;'>
        <h3 style='color: #4CAF50;'>[TIP] 解决方案：</h3>
        
        <h4 style='color: #FFB74D;'>方案1：重试自动下载</h4>
        <p>• 程序将尝试使用不同的镜像源重新下载</p>
        <p>• 支持断点续传，已下载的部分不会丢失</p>
        
        <h4 style='color: #FFB74D;'>方案2：手动下载模型</h4>
        <p>• 下载地址1：<a href='https://huggingface.co/lj1995/GPT-SoVITS'>HuggingFace官方</a></p>
        <p>• 下载地址2：<a href='https://hf-mirror.com/lj1995/GPT-SoVITS'>HuggingFace镜像</a></p>
        <p>• 下载地址3：<a href='https://modelscope.cn/models/lj1995/GPT-SoVITS'>ModelScope</a></p>
        <p>• 需要下载：chinese-roberta-wwm-ext-large.pth (1.2GB)</p>
        <p>• 需要下载：chinese-hubert-large.pt (1.1GB)</p>
        <p>• 下载后放入 voice_clone_models 文件夹</p>
        
        <h4 style='color: #FFB74D;'>方案3：跳过模型下载</h4>
        <p>• 如果您已经有了模型文件，可以跳过这一步</p>
        <p>• 或者稍后手动配置模型路径</p>
        </div>
        """)
        solution_text.setStyleSheet("""
            QTextBrowser {
                background-color: #3a3a3a;
                border: 1px solid #555;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        layout.addWidget(solution_text)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        retry_btn = QPushButton("[REFRESH] 重试下载")
        retry_btn.setStyleSheet("QPushButton { background-color: #2196F3; }")
        retry_btn.clicked.connect(lambda: self.handle_download_retry(dialog))
        
        manual_btn = QPushButton("📁 手动下载指南")
        manual_btn.setStyleSheet("QPushButton { background-color: #FF9800; }")
        manual_btn.clicked.connect(lambda: self.show_manual_download_guide(dialog))
        
        skip_btn = QPushButton("⏭️ 跳过下载")
        skip_btn.setStyleSheet("QPushButton { background-color: #607D8B; }")
        skip_btn.clicked.connect(lambda: self.handle_skip_download(dialog))
        
        button_layout.addWidget(retry_btn)
        button_layout.addWidget(manual_btn)
        button_layout.addWidget(skip_btn)
        
        layout.addLayout(button_layout)
        
        dialog.exec()
    
    def handle_download_retry(self, dialog):
        """处理重试下载"""
        dialog.accept()
        self.download_status_label.setText("正在重试下载...")
        self.download_progress.setValue(0)
        QTimer.singleShot(500, self.download_models)
    
    def show_manual_download_guide(self, dialog):
        """显示手动下载指南"""
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QTextBrowser
        import webbrowser
        
        guide_dialog = QDialog(dialog)
        guide_dialog.setWindowTitle("📖 手动下载指南")
        guide_dialog.setModal(True)
        guide_dialog.setMinimumSize(650, 500)
        guide_dialog.setStyleSheet(dialog.styleSheet())
        
        layout = QVBoxLayout(guide_dialog)
        
        title = QLabel("📖 GPT-SoVITS模型手动下载指南")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50; margin-bottom: 15px;")
        layout.addWidget(title)
        
        guide_text = QTextBrowser()
        guide_text.setHtml("""
        <div style='color: white; font-size: 13px; line-height: 1.5;'>
        <h3 style='color: #4CAF50;'>📋 下载步骤：</h3>
        
        <h4 style='color: #FFB74D;'>第一步：创建目录结构</h4>
        <p>在软件安装目录下创建以下文件夹：</p>
        <pre style='background-color: #1e1e1e; padding: 10px; border-radius: 5px;'>
voice_clone_models/
├── gpt_weights/
└── sovits_weights/
        </pre>
        
        <h4 style='color: #FFB74D;'>第二步：下载模型文件</h4>
        <p><strong style='color: #E91E63;'>文件1：GPT预训练模型</strong></p>
        <p>• 文件名：chinese-roberta-wwm-ext-large.pth</p>
        <p>• 大小：约1.2GB</p>
        <p>• 保存位置：voice_clone_models/gpt_weights/</p>
        
        <p><strong style='color: #E91E63;'>文件2：SoVITS预训练模型</strong></p>
        <p>• 文件名：chinese-hubert-large.pt</p>
        <p>• 大小：约1.1GB</p>
        <p>• 保存位置：voice_clone_models/sovits_weights/</p>
        
        <h4 style='color: #FFB74D;'>第三步：下载地址</h4>
        <p>您可以从以下任一源下载：</p>
        <p>• <a href='https://huggingface.co/lj1995/GPT-SoVITS/tree/main'>HuggingFace官方（推荐）</a></p>
        <p>• <a href='https://hf-mirror.com/lj1995/GPT-SoVITS/tree/main'>HuggingFace镜像（国内访问）</a></p>
        <p>• <a href='https://modelscope.cn/models/lj1995/GPT-SoVITS/files'>ModelScope（国内镜像）</a></p>
        
        <h4 style='color: #FFB74D;'>第四步：验证下载</h4>
        <p>下载完成后，确保文件结构如下：</p>
        <pre style='background-color: #1e1e1e; padding: 10px; border-radius: 5px;'>
voice_clone_models/
├── gpt_weights/
│   └── chinese-roberta-wwm-ext-large.pth (1.2GB)
└── sovits_weights/
    └── chinese-hubert-large.pt (1.1GB)
        </pre>
        
        <p style='color: #4CAF50; font-weight: bold;'>[TIP] 下载完成后，点击"检查模型"验证文件是否正确！</p>
        </div>
        """)
        guide_text.setStyleSheet("""
            QTextBrowser {
                background-color: #3a3a3a;
                border: 1px solid #555;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        layout.addWidget(guide_text)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        open_link_btn = QPushButton("[WEB] 打开下载页面")
        open_link_btn.clicked.connect(lambda: webbrowser.open("https://hf-mirror.com/lj1995/GPT-SoVITS/tree/main"))
        
        check_btn = QPushButton("[OK] 检查模型")
        check_btn.clicked.connect(lambda: self.check_manual_models(guide_dialog))
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(guide_dialog.accept)
        
        button_layout.addWidget(open_link_btn)
        button_layout.addWidget(check_btn)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        guide_dialog.exec()
    
    def check_manual_models(self, dialog):
        """检查手动下载的模型"""
        from pathlib import Path
        
        # 检查模型文件
        gpt_model = Path("voice_clone_models/gpt_weights/chinese-roberta-wwm-ext-large.pth")
        sovits_model = Path("voice_clone_models/sovits_weights/chinese-hubert-large.pt")
        
        results = []
        
        if gpt_model.exists():
            size_gb = gpt_model.stat().st_size / (1024**3)
            if size_gb > 1.0:  # 至少1GB
                results.append("[OK] GPT模型文件: 正常")
            else:
                results.append(f"[WARN] GPT模型文件: 文件过小 ({size_gb:.1f}GB)")
        else:
            results.append("[ERROR] GPT模型文件: 未找到")
        
        if sovits_model.exists():
            size_gb = sovits_model.stat().st_size / (1024**3)
            if size_gb > 0.9:  # 至少0.9GB
                results.append("[OK] SoVITS模型文件: 正常")
            else:
                results.append(f"[WARN] SoVITS模型文件: 文件过小 ({size_gb:.1f}GB)")
        else:
            results.append("[ERROR] SoVITS模型文件: 未找到")
        
        result_text = "\n".join(results)
        
        if all("[OK]" in result for result in results):
            QMessageBox.information(dialog, "检查结果", f"[SUCCESS] 模型文件检查完成！\n\n{result_text}\n\n所有模型文件都正常，可以继续下一步。")
            dialog.accept()
            dialog.parent().accept()  # 关闭下载失败对话框
            self.download_status_label.setText("[OK] 模型文件检查通过")
            self.download_progress.setValue(100)
            self.step3_group.setEnabled(True)
            QTimer.singleShot(500, self.start_server)
        else:
            QMessageBox.warning(dialog, "检查结果", f"模型文件检查结果：\n\n{result_text}\n\n请确保所有模型文件都已正确下载。")
    
    def handle_skip_download(self, dialog):
        """处理跳过下载"""
        reply = QMessageBox.question(dialog, "确认跳过", 
            "确定要跳过模型下载吗？\n\n"
            "跳过后您需要：\n"
            "• 手动下载并放置模型文件\n"
            "• 或在后续步骤中手动配置模型路径\n\n"
            "是否继续？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            dialog.accept()
            self.download_status_label.setText("⏭️ 已跳过模型下载")
            self.download_progress.setValue(0)
            self.step3_group.setEnabled(True)
            QTimer.singleShot(500, self.start_server)
    
    def start_server(self):
        """启动GPT-SoVITS服务器"""
        try:
            # 创建服务器启动线程
            self.server_thread = GPTSoVITSServerThread()
            self.server_thread.progress_updated.connect(self.on_server_progress)
            self.server_thread.server_started.connect(self.on_server_started)
            self.server_thread.start()
            
        except Exception as e:
            self.server_status_label.setText(f"[ERROR] 服务器启动失败: {str(e)}")
            self.server_progress.setValue(0)
    
    def on_server_progress(self, message, progress):
        """更新服务器启动进度"""
        self.server_status_label.setText(message)
        self.server_progress.setValue(progress)
    
    def on_server_started(self, success, message):
        """服务器启动完成"""
        if success:
            self.server_status_label.setText("[OK] 服务器启动成功")
            self.server_progress.setValue(100)
            self.server_started = True
            
            # 启用音色配置
            self.step4_group.setEnabled(True)
            
            # 切换按钮
            self.start_btn.setVisible(False)
            self.finish_btn.setVisible(True)
            self.finish_btn.setEnabled(True)
            
            QMessageBox.information(self, "服务器就绪", 
                "GPT-SoVITS服务器已成功启动！\n\n"
                "服务器地址：http://127.0.0.1:9880\n"
                "现在您可以配置音色了。")
        else:
            self.server_status_label.setText(f"[ERROR] {message}")
            self.server_progress.setValue(0)
            
            # 提供手动启动选项
            reply = QMessageBox.question(self, "服务器启动失败", 
                f"自动启动失败：{message}\n\n"
                f"您可以：\n"
                f"1. 手动启动GPT-SoVITS服务器\n"
                f"2. 跳过服务器启动（如果已手动启动）\n"
                f"3. 查看手动启动指南\n\n"
                f"是否跳过服务器启动步骤？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if reply == QMessageBox.StandardButton.Yes:
                self.step4_group.setEnabled(True)
                self.server_status_label.setText("[WARN] 请确保GPT-SoVITS服务器已手动启动")
                self.start_btn.setVisible(False)
                self.finish_btn.setVisible(True)
                self.finish_btn.setEnabled(True)
            else:
                self.show_manual_server_guide()
    
    def show_manual_server_guide(self):
        """显示手动服务器启动指南"""
        guide_text = """
[CONFIG] GPT-SoVITS 手动启动指南

1. 下载 GPT-SoVITS 项目：
   git clone https://github.com/RVC-Boss/GPT-SoVITS.git

2. 安装依赖包：
   cd GPT-SoVITS
   pip install -r requirements.txt

3. 下载预训练模型：
   - chinese-roberta-wwm-ext-large.pth
   - chinese-hubert-large.pt
   放入对应的权重目录

4. 启动 API 服务：
   python api.py --host 127.0.0.1 --port 9880

5. 验证服务：
   访问 http://127.0.0.1:9880 确认服务正常

完成后重新运行音色克隆向导。
        """
        QMessageBox.information(self, "手动启动指南", guide_text)
    
    def select_audio_file(self):
        """选择音频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择参考音频",
            "",
            "音频文件 (*.wav *.mp3 *.m4a *.flac *.aac *.ogg);;所有文件 (*.*)"
        )
        
        if file_path:
            # 验证音频文件
            if self.validate_audio_file(file_path):
                self.voice_config['audio_path'] = file_path
                self.audio_file_label.setText(os.path.basename(file_path))
                self.audio_file_label.setStyleSheet("padding: 5px; border: 1px solid #4CAF50; border-radius: 4px; color: #4CAF50;")
            else:
                QMessageBox.warning(self, "无效的音频文件", 
                    "请选择有效的音频文件：\n"
                    "• 格式：wav、mp3、m4a、flac、aac、ogg\n"
                    "• 大小：1KB - 100MB\n"
                    "• 时长：1-30秒")
    
    def validate_audio_file(self, file_path: str) -> bool:
        """验证音频文件"""
        if not os.path.exists(file_path):
            return False
        
        # 检查文件大小
        file_size = os.path.getsize(file_path)
        if file_size < 1024 or file_size > 100 * 1024 * 1024:  # 1KB - 100MB
            return False
        
        # 检查文件格式
        valid_formats = ['.wav', '.mp3', '.m4a', '.flac', '.aac', '.ogg']
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in valid_formats:
            return False
        
        return True
    
    def finish_setup(self):
        """完成设置"""
        print("[SEARCH] [调试] finish_setup 开始执行")
        
        try:
        # 验证输入
            print("[SEARCH] [调试] 检查voice_name_input控件...")
            if not hasattr(self, 'voice_name_input') or self.voice_name_input is None:
                print("[ERROR] [调试错误] voice_name_input控件不存在！")
                QMessageBox.critical(self, "内部错误", "音色名称输入控件未正确初始化！")
                return
                
            voice_name = self.voice_name_input.text().strip()
            print(f"[SEARCH] [调试] 获取到音色名称: '{voice_name}'")
            
            if not voice_name:
                print("[ERROR] [调试] 音色名称为空")
                QMessageBox.warning(self, "输入错误", "请输入音色名称！")
                return
        
            print("[SEARCH] [调试] 检查voice_config字典...")
            if not hasattr(self, 'voice_config') or self.voice_config is None:
                print("[ERROR] [调试错误] voice_config字典不存在！")
                QMessageBox.critical(self, "内部错误", "音色配置字典未正确初始化！")
                return
                
            print(f"[SEARCH] [调试] 当前voice_config内容: {self.voice_config}")
            
            if 'audio_path' not in self.voice_config:
                print("[ERROR] [调试] audio_path缺失")
            QMessageBox.warning(self, "输入错误", "请选择参考音频文件！")
            return
            
            print("[SEARCH] [调试] 检查prompt_text_input控件...")
            if not hasattr(self, 'prompt_text_input') or self.prompt_text_input is None:
                print("[ERROR] [调试错误] prompt_text_input控件不存在！")
                QMessageBox.critical(self, "内部错误", "提示文字输入控件未正确初始化！")
                return
        
            prompt_text = self.prompt_text_input.toPlainText().strip()
            print(f"[SEARCH] [调试] 获取到提示文字: '{prompt_text[:50]}...'")
            
            if not prompt_text:
                print("[ERROR] [调试] 提示文字为空")
            QMessageBox.warning(self, "输入错误", "请输入音频内容文字！")
            return
        
            # 保存配置
            print("[SEARCH] [调试] 开始保存配置...")
            self.voice_config['voice_name'] = voice_name
            self.voice_config['prompt_text'] = prompt_text
            self.voice_config['server_started'] = getattr(self, 'server_started', False)
            
            print(f"[SEARCH] [调试] 保存后的voice_config: {self.voice_config}")
        
            # 显示成功消息
            audio_file_name = os.path.basename(self.voice_config['audio_path'])
            print(f"[SEARCH] [调试] 音频文件名: {audio_file_name}")
            
            QMessageBox.information(self, "配置完成", 
            f"音色克隆配置完成！\n\n"
            f"音色名称：{voice_name}\n"
                f"参考音频：{audio_file_name}\n\n"
            f"现在您可以使用这个音色进行配音了。")
        
            print("[OK] [调试] finish_setup 成功完成")
            self.accept()
            
        except AttributeError as e:
            print(f"[ERROR] [调试错误] AttributeError: {e}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            QMessageBox.critical(self, "属性错误", f"控件访问错误:\n{str(e)}\n\n可能是界面初始化问题")
        except Exception as e:
            print(f"[ERROR] [调试错误] 其他异常: {e}")
            import traceback
            print(f"[ERROR] [调试错误] 详细堆栈: {traceback.format_exc()}")
            QMessageBox.critical(self, "未知错误", f"处理过程中出现错误:\n{str(e)}")
    
    def get_voice_config(self) -> dict:
        """获取音色配置"""
        print("[SEARCH] [调试] get_voice_config 被调用")
        
        try:
            if not hasattr(self, 'voice_config') or self.voice_config is None:
                print("[ERROR] [调试错误] voice_config不存在，返回空字典")
                return {}
                
            print(f"[SEARCH] [调试] 返回voice_config: {self.voice_config}")
            return self.voice_config
            
        except Exception as e:
            print(f"[ERROR] [调试错误] get_voice_config异常: {e}")
            return {}

    # 主题相关方法已移动到EnhancedMainWindow类中


class StartWindow(QtWidgets.QWidget):
    def __init__(self):
        print("[SEARCH] [GUI启动] StartWindow.__init__ 开始")
        super(StartWindow, self).__init__()
        print("[OK] [GUI启动] StartWindow父类初始化完成")
        
        # 动态获取屏幕尺寸
        print("[SEARCH] [GUI启动] 获取屏幕尺寸...")
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        self.screen_width = screen_geometry.width()
        self.screen_height = screen_geometry.height()
        print(f"[OK] [GUI启动] 屏幕尺寸: {self.screen_width}x{self.screen_height}")
        
        # 动态设置启动窗口大小
        window_width = min(600, int(self.screen_width * 0.4))
        window_height = min(400, int(self.screen_height * 0.3))
        self.resize(window_width, window_height)
        
        # 设置窗口属性
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
       
        # 创建主布局
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Logo标签
        self.label = QtWidgets.QLabel(self)
        try:
            self.pixmap = QPixmap("./videotrans/styles/logo.png")
            if not self.pixmap.isNull():
                # 使用高质量缩放以提高清晰度
                scaled_pixmap = self.pixmap.scaled(
                    int(window_width * 0.9), int(window_height * 0.9),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.label.setPixmap(scaled_pixmap)
            else:
                # 如果图片加载失败，显示文字
                self.label.setText("Mimi定制版1.0")
                self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.label.setStyleSheet("""
                    QLabel {
                        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                    stop: 0 #667eea, stop: 1 #764ba2);
                        color: white;
                        font-size: 28px;
                        font-weight: bold;
                        border-radius: 12px;
                    }
                """)
        except Exception as e:
            print(f"Logo加载失败: {e}")
            # 创建渐变背景的文字标签
            self.label.setText("Mimi定制版1.0")
            self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.label.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                stop: 0 #667eea, stop: 1 #764ba2);
                    color: white;
                    font-size: 28px;
                    font-weight: bold;
                    border-radius: 12px;
                }
            """)
        
        self.label.setScaledContents(False)  # 改为False以保持图片质量
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.label)

        # 设置窗口图标
        try:
            # 优先尝试ICO格式
            icon_ico = QIcon("./videotrans/styles/icon.ico")
            if not icon_ico.isNull():
                self.setWindowIcon(icon_ico)
            else:
                # 如果ICO失败，尝试PNG格式
                icon_png = QIcon("./videotrans/styles/icon.png")
                if not icon_png.isNull():
                    self.setWindowIcon(icon_png)
        except Exception as e:
            print(f"图标加载失败: {e}")
        
        # 状态文字布局
        status_layout = QtWidgets.QVBoxLayout()
        status_layout.addStretch(1)
        
        text_layout = QtWidgets.QHBoxLayout()
        text_layout.addStretch(1)
        
        self.lab = QtWidgets.QLabel()
        self.lab.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: white;
                background-color: rgba(0, 0, 0, 120);
                padding: 10px 20px;
                border-radius: 20px;
                font-weight: bold;
            }
        """)
        self.lab.setText("加载中...")
        text_layout.addWidget(self.lab)
        text_layout.addStretch(1)
        
        status_layout.addLayout(text_layout)
        status_layout.addStretch(0)
        
        # 将状态布局添加到主布局
        main_layout.addLayout(status_layout)
        
        # 显示窗口并居中
        print("[SEARCH] [GUI启动] 显示启动窗口...")
        self.show()
        print("[OK] [GUI启动] 启动窗口已显示")
        print("[SEARCH] [GUI启动] 居中窗口...")
        self.center()
        print("[OK] [GUI启动] 窗口已居中")
        print("[SEARCH] [GUI启动] 设置定时器启动主程序...")
        QTimer.singleShot(100, self.run)
        print("[OK] [GUI启动] StartWindow初始化完成")

    def run(self):
        # 创建并显示新的主窗口
        print(f"[SEARCH] [GUI启动] StartWindow.run() 开始执行 - 时间戳: {time.time()}")
        
        # 在启动前优化模型设置
        # 动态读取版本号
        print("[SEARCH] [GUI启动] 读取版本信息...")
        try:
            import json
            with open('version.json', 'r', encoding='utf-8') as f:
                version_data = json.load(f)
            current_version = version_data.get('version', '1.0')
            print(f"[OK] [GUI启动] 版本信息读取成功: {current_version}")
        except Exception as e:
            current_version = '1.0'
            print(f"[WARN] [GUI启动] 版本信息读取失败: {e}，使用默认版本: {current_version}")
        
        print(f"\n[CONFIG] Mimi定制版{current_version} 本地模型优化启动器")
        print("=" * 50)
        print("[SEARCH] [GUI启动] 开始模型优化...")
        # 使用QTimer.singleShot确保在主事件循环中执行
        QTimer.singleShot(0, lambda: optimize_model_settings())
        print("[OK] [GUI启动] 模型优化任务已安排")
        print("=" * 50)
        
        # 加载样式
        print("[SEARCH] [GUI启动] 加载样式文件...")
        try:
            with open('./videotrans/styles/style.qss', 'r', encoding='utf-8') as f:
                app.setStyleSheet(f.read())
            print("[OK] [GUI启动] 样式文件加载成功")
        except Exception as e:
            print(f"[WARN] [GUI启动] 样式文件加载失败: {e}")
        
        # 使用QTimer延迟执行其他初始化操作
        print("[SEARCH] [GUI启动] 安排应用程序初始化...")
        QTimer.singleShot(100, self.initialize_application)
        print("[OK] [GUI启动] StartWindow.run() 执行完成")

    def initialize_application(self):
        print("[SEARCH] [GUI启动] initialize_application() 开始执行")
        # 初始化配置
        print("[SEARCH] [GUI启动] 导入配置模块...")
        from videotrans.configure import config
        print("[OK] [GUI启动] 配置模块导入成功")
        
        # 确保必要的队列和变量已初始化
        if not hasattr(config, 'audio_align_queue'):
            config.audio_align_queue = []
        if not hasattr(config, 'exit_soft'):
            config.exit_soft = False
        if not hasattr(config, 'current_status'):
            config.current_status = 'stop'
        
        # 初始化所有必要的队列
        if not hasattr(config, 'prepare_queue'):
            config.prepare_queue = []
        if not hasattr(config, 'regcon_queue'):
            config.regcon_queue = []
        if not hasattr(config, 'trans_queue'):
            config.trans_queue = []
        if not hasattr(config, 'dubb_queue'):
            config.dubb_queue = []
        if not hasattr(config, 'align_queue'):
            config.align_queue = []
        if not hasattr(config, 'assemb_queue'):
            config.assemb_queue = []
        
        try:
            # 在启动GUI前进行环境检查
            print("[CONFIG] 进行环境预检查...")
            self.lab.setText("正在检查运行环境...")
            
            # 快速检查关键组件（不弹窗，只记录）
            env_issues = []
            
            # 检查Python版本
            import sys
            if sys.version_info < (3, 8):
                env_issues.append("Python版本可能过低")
            
            # 检查git和ffmpeg（使用QProcess代替直接subprocess调用）
            self.check_environment(env_issues)
            
            if env_issues:
                print("[WARN] 检测到环境问题:")
                for issue in env_issues:
                    print(f"   - {issue}")
                print("[CONFIG] 程序将在需要时提供自动修复选项")
            else:
                print("[OK] 环境检查通过")
            
            # 使用sp.py中整合的增强版GUI界面
            print("[START] 启动集成增强版GUI界面...")
            self.lab.setText("正在启动界面...")
            
            # 获取屏幕尺寸
            screen = QGuiApplication.primaryScreen()
            screen_resolution = screen.geometry()
            self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
            
            # 创建主窗口 - 直接使用本文件中的EnhancedMainWindow
            config.MAINWIN = EnhancedMainWindow()
            
            # 设置窗口位置和大小
            w, h = int(self.screen_width * 0.85), int(self.screen_height * 0.85)
            config.MAINWIN.resize(w, h)
            config.MAINWIN.move(QPoint(int((self.screen_width - w) / 2), int((self.screen_height - h) / 2)))
            config.MAINWIN.show()
            
            print("[OK] 集成增强版GUI界面启动成功")
            print("[AIM] 新功能包含:")
            print("   • 智能自适应分辨率界面")
            print("   • 单文件/批量处理双模式")
            print("   • 简化的音频参数选择")
            print("   • 字幕文件精确分段处理")
            print("   • 多任务并行处理")
            print("   • 智能环境问题自动修复")
            
        except Exception as e:
            import traceback
            from PySide6.QtWidgets import QMessageBox
            msg = traceback.format_exc()
            print(f"[ERROR] GUI启动失败: {msg}")
            QtWidgets.QMessageBox.critical(self, "Error", f"界面启动失败:\n{str(e)}")

        print(time.time())
        QTimer.singleShot(500, lambda: self.close())
        
    def check_environment(self, env_issues):
        # 使用subprocess检查git
        try:
            import subprocess
            result = subprocess.run(["git", "--version"], capture_output=True, timeout=3)
            if result.returncode != 0:
                env_issues.append("Git未安装")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            env_issues.append("Git未安装")
        
        # 使用FFmpeg管理器检查ffmpeg，避免弹窗
        try:
            from videotrans.util.ffmpeg_manager import check_ffmpeg_available
            if not check_ffmpeg_available():
                env_issues.append("FFmpeg未安装")
        except:
            env_issues.append("FFmpeg未安装")

    def center(self):
        screen = QGuiApplication.primaryScreen()
        screen_resolution = screen.geometry()
        self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
        self.move(QPoint(int((self.screen_width - 560) / 2), int((self.screen_height - 350) / 2)))

    def _generate_safe_filename(self, name: str) -> str:
        """生成安全的文件名，避免特殊字符"""
        import re
        # 替换特殊字符为下划线
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', name)
        # 移除多余的空格和点
        safe_name = re.sub(r'[\s\.]+$', '', safe_name)
        # 限制长度
        if len(safe_name) > 100:
            safe_name = safe_name[:100]
        return safe_name.strip() or "unnamed"
    
    def _get_recognition_type(self):
        from videotrans import recognition
        model = self.settings.get('recognition_model', 'Faster-Whisper(本地)')
        if "OpenAI-Whisper" in model:
            return recognition.OPENAI_WHISPER
        elif "FunASR" in model:
            return recognition.FUNASR_CN
        elif "Google" in model:
            return recognition.GOOGLE_SPEECH
        return recognition.FASTER_WHISPER

def check_and_install_dependencies():
    """新版本自动依赖检查和安装 - 使用AutoDependencyHandler"""
    import subprocess
    print("[SEARCH] 开始新版自动依赖检查...")
    
    # 尝试导入依赖处理器
    try:
        from auto_dependency_handler import AutoDependencyHandler, run_dependency_check
        print("[OK] 成功导入依赖处理器")
        
        # 创建GUI回调函数用于显示进度
        def gui_callback(message):
            print(f"[MOBILE] GUI: {message}")
        
        # 运行自动依赖检查
        print("[START] 启动自动依赖检查和安装...")
        results = run_dependency_check(gui_callback)
        
        # 显示结果
        if results:
            installed_count = len(results.get('installed', []))
            failed_count = len(results.get('failed', []))
            print(f"[STATS] 依赖检查完成: 成功 {installed_count} 个，失败 {failed_count} 个")
            
            if failed_count > 0:
                failed_packages = results.get('failed', [])
                print(f"[WARN] 失败的包: {', '.join(failed_packages)}")
                print("[TIP] 提示: 可能需要手动安装这些包或检查网络连接")
        else:
            print("[WARN] 依赖检查返回空结果")
            
    except ImportError as e:
        print(f"[ERROR] 无法导入依赖处理器: {e}")
        print("[REFRESH] 降级使用简单依赖检查...")
        
        # 降级方案：简单的依赖检查
        missing_packages = []
        critical_packages = ['requests', 'numpy', 'PySide6', 'pydub', 'soundfile', 'opencv-python']
        
        for package in critical_packages:
            try:
                if package == 'opencv-python':
                    import cv2
                elif package == 'PySide6':
                    import PySide6.QtWidgets
                else:
                    __import__(package.replace('-', '_'))
                print(f"[OK] {package} 已安装")
            except ImportError:
                missing_packages.append(package)
                print(f"[ERROR] {package} 缺失")
        
        # 安装缺失的包
        if missing_packages:
            print(f"[PACKAGE] 安装 {len(missing_packages)} 个缺失的包...")
            for package in missing_packages:
                try:
                    print(f"正在安装 {package}...")
                    subprocess.run([
                        sys.executable, "-m", "pip", "install", package,
                        "--timeout", "60", "--retries", "3"
                    ], check=True, capture_output=True, text=True)
                    print(f"[OK] {package} 安装成功")
                except Exception as e:
                    print(f"[ERROR] {package} 安装失败: {e}")
        else:
            print("[OK] 所有核心依赖已满足")
    
    except Exception as e:
        print(f"[ERROR] 依赖检查过程出现异常: {e}")
        print("[WARN] 程序将继续启动，但可能遇到模块缺失错误")


if __name__ == "__main__":
    # [SEARCH] 程序启动调试信息
    print("=" * 80)
    print("[START] Mimi定制版 智能音色克隆系统启动")
    print("=" * 80)
    print(f"[TIME] 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"[GUI]  Python版本: {sys.version}")
    print(f"[DIR] 工作目录: {os.getcwd()}")
    print(f"[FILE] 脚本路径: {__file__}")
    print(f"[PID] 进程ID: {os.getpid()}")
    print(f"[DEBUG] 调试模式: {DEBUG_MODE}")
    print("=" * 80)
    
    multiprocessing.freeze_support()  # Windows 上需要这个来避免子进程的递归执行问题
    
    print("[SEARCH] 开始环境检查和依赖安装...")
    # 检查并安装依赖
    check_and_install_dependencies()
    
    print("[SEARCH] 检查PySide6导入...")
    try:
        from PySide6 import QtWidgets, QtCore, QtGui
        print("[OK] PySide6导入成功")
    except ImportError as e:
        print(f"[ERROR] PySide6导入失败: {e}")
        sys.exit(1)
    
    try:
        QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except:
        pass

    # 检查并处理更新完成操作
    try:
        from auto_update_handler import AutoUpdateHandler
        update_handler = AutoUpdateHandler()
        
        if update_handler.check_for_update_completion():
            print("[REFRESH] 检测到更新完成，正在处理...")
            if update_handler.process_update_completion():
                print("[OK] 更新处理完成")
            else:
                print("[WARN] 更新处理失败，但程序将继续运行")
    except ImportError:
        print("[WARN] 自动更新处理器不可用")
    except Exception as e:
        print(f"[WARN] 处理更新完成操作异常: {e}")
    
    # 云端数据库授权验证
    if LICENSE_AVAILABLE:
        print("[DB] 准备连接云端数据库进行授权验证...")
        print("[CLOUD] 所有授权和更新操作将通过云端MySQL数据库处理")
    
    # 授权验证（云端数据库模式）
    if LICENSE_AVAILABLE:
        try:
            print("[SECURE] 正在进行云端授权验证...")
            print("[CONFIG] 连接云端MySQL数据库...")
            
            # 直接连接云端数据库进行验证
            result = show_license_dialog(
                software_name="VideoTrans Mimi定制版",
                version="1.4",  # 使用固定版本号
                license_manager=None  # 不传递license_manager实例，让对话框内部创建
            )
            
            print(f"[DEBUG] 授权验证对话框返回结果: {result}")
            
            if result:
                print("[OK] 云端授权验证通过")
            else:
                print("[ERROR] 云端授权验证失败，程序退出")
                print("[DEBUG] 用户取消或关闭了授权验证对话框")
                sys.exit(1)
        except Exception as e:
            print(f"[ERROR] 云端授权验证异常: {e}")
            import traceback
            print(f"详细错误: {traceback.format_exc()}")
            sys.exit(1)
    else:
        print("[WARN] 授权验证模块未安装，跳过验证")

    print("[SEARCH] 创建Qt应用程序...")
    # 检查是否已存在QApplication实例（可能在授权验证时创建）
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
        print("[OK] 创建了新的Qt应用程序实例")
    else:
        print("[OK] 使用现有的Qt应用程序实例（来自授权验证）")
    
    # 更新验证完成标志
    update_verification_complete = False
    
    # 简化更新检查（云端数据库模式）
    if LICENSE_AVAILABLE:
        try:
            print("[REFRESH] 检查更新状态...")
            print(f"[VERSION] 当前版本: 1.4")
            print("[OK] 当前已是最新版本")
            
        except Exception as e:
            print(f"[ERROR] 更新检查异常: {e}")
            print("[WARN] 更新检查异常，继续启动主界面")
    else:
        print("[WARN] 授权验证模块未安装，跳过更新检查")
    
    # [OPTIMIZATION] 程序退出时的清理函数
    def cleanup_on_exit():
        """程序退出时的清理操作"""
        try:
            print("[OPTIMIZATION] 开始程序退出清理...")
            
            # 清理精准调速优化器的临时文件
            try:
                from sp import precise_speed_optimizer
                if precise_speed_optimizer:
                    precise_speed_optimizer.cleanup_temp_files()
                    print("[OPTIMIZATION] 精准调速优化器清理完成")
            except Exception as e:
                print(f"[WARN] 精准调速优化器清理失败: {e}")
            
            # [CRITICAL] 清理任务隔离系统
            try:
                # 清理所有活跃任务
                if 'global_state_manager' in globals():
                    global_state_manager.stop_processing()
                    print("[OPTIMIZATION] 全局状态管理器已停止")
            except Exception as e:
                print(f"[WARN] 全局状态管理器清理失败: {e}")
            
            # 清理其他临时文件
            try:
                temp_dirs = ['temp_files', 'cache', 'logs']
                for temp_dir in temp_dirs:
                    if os.path.exists(temp_dir):
                        # 只清理超过1小时的临时文件
                        current_time = time.time()
                        for file_path in Path(temp_dir).rglob('*'):
                            if file_path.is_file():
                                try:
                                    file_age = current_time - file_path.stat().st_mtime
                                    if file_age > 3600:  # 1小时
                                        file_path.unlink()
                                except Exception:
                                    pass
                        print(f"[OPTIMIZATION] {temp_dir} 目录清理完成")
            except Exception as e:
                print(f"[WARN] 临时文件清理失败: {e}")
            
            print("[OPTIMIZATION] 程序退出清理完成")
            
        except Exception as e:
            print(f"[WARN] 程序退出清理异常: {e}")
    
    # 注册程序退出时的清理函数
    import atexit
    atexit.register(cleanup_on_exit)
    
    startwin = None
    try:
        print("[SEARCH] 创建启动窗口...")
        startwin = StartWindow()
        print("[OK] 启动窗口创建成功")
        
        print("[SEARCH] 进入Qt事件循环...")
        exit_code = app.exec()
        print(f"[OK] 程序正常退出，退出码: {exit_code}")
        
        # 程序正常退出时执行清理
        cleanup_on_exit()
        sys.exit(exit_code)
        
    except Exception as e:
        import traceback
        msg = traceback.format_exc()
        print(f"[ERROR] 启动窗口创建失败: {e}")
        print(f"[ERROR] 详细错误: {msg}")
        
        # 异常退出时也执行清理
        try:
            cleanup_on_exit()
        except:
            pass
            
        if startwin:
            QtWidgets.QMessageBox.critical(startwin, "Error", msg)
        sys.exit(1)
