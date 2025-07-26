#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台兼容性工具
针对Mac开发环境和Windows发布环境的特定优化
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import tempfile
import stat

# 平台检测
IS_WINDOWS = platform.system() == 'Windows'
IS_MAC = platform.system() == 'Darwin'
IS_LINUX = platform.system() == 'Linux'

class CrossPlatformManager:
    """跨平台兼容性管理器"""
    
    def __init__(self):
        self.platform_info = self._detect_platform_info()
        self.ffmpeg_config = self._setup_ffmpeg_config()
        self.path_config = self._setup_path_config()
        
        print(f"🌍 跨平台管理器初始化:")
        print(f"   平台: {self.platform_info['system']} {self.platform_info['version']}")
        print(f"   架构: {self.platform_info['machine']}")
        print(f"   CPU核心: {self.platform_info['cpu_count']}")

    def _detect_platform_info(self) -> Dict[str, str]:
        """检测平台信息"""
        return {
            'system': platform.system(),
            'version': platform.release(),
            'machine': platform.machine(),
            'cpu_count': str(os.cpu_count()),
            'python_version': platform.python_version(),
            'is_64bit': 'x64' if platform.machine().endswith('64') else 'x86'
        }

    def _setup_ffmpeg_config(self) -> Dict[str, any]:
        """设置平台特定的FFmpeg配置"""
        config = {
            'threads': min(os.cpu_count(), 8),  # 默认线程数
            'preset': 'medium',  # 默认预设
            'hwaccel': None,  # 硬件加速
            'extra_args': []  # 额外参数
        }
        
        if IS_WINDOWS:
            # Windows优化配置
            config.update({
                'threads': min(os.cpu_count(), 8),
                'preset': 'fast',  # Windows上使用fast预设
                'hwaccel': 'auto',  # 尝试硬件加速
                'extra_args': ['-hide_banner', '-loglevel', 'error']
            })
            
        elif IS_MAC:
            # Mac优化配置（考虑散热）
            config.update({
                'threads': min(os.cpu_count(), 6),  # Mac散热限制
                'preset': 'medium',  # 平衡质量和速度
                'hwaccel': 'videotoolbox',  # Mac硬件加速
                'extra_args': ['-hide_banner', '-loglevel', 'warning']
            })
            
        return config

    def _setup_path_config(self) -> Dict[str, str]:
        """设置平台特定的路径配置"""
        config = {}
        
        if IS_WINDOWS:
            config.update({
                'path_separator': '\\',
                'line_ending': '\r\n',
                'temp_dir': os.environ.get('TEMP', tempfile.gettempdir()),
                'max_path_length': 260,  # Windows传统限制
                'use_long_path_prefix': True  # 使用\\?\前缀
            })
            
        elif IS_MAC:
            config.update({
                'path_separator': '/',
                'line_ending': '\n',
                'temp_dir': '/tmp',
                'max_path_length': 1024,  # Mac/Unix限制
                'use_long_path_prefix': False
            })
            
        return config

    def normalize_path(self, path_str: str) -> str:
        """跨平台路径规范化"""
        if not path_str:
            return ""
        
        # 转换为Path对象进行规范化
        path = Path(path_str)
        
        if IS_WINDOWS:
            # Windows特殊处理
            normalized = str(path.resolve())
            
            # 处理长路径问题
            if len(normalized) > self.path_config['max_path_length'] and self.path_config['use_long_path_prefix']:
                if not normalized.startswith('\\\\?\\'):
                    normalized = f'\\\\?\\{normalized}'
            
            return normalized
            
        else:
            # Mac/Linux处理
            return str(path.resolve())

    def create_safe_filename(self, filename: str) -> str:
        """创建跨平台安全的文件名"""
        # 移除不安全字符
        unsafe_chars = r'<>:"/\|?*'
        safe_name = filename
        
        for char in unsafe_chars:
            safe_name = safe_name.replace(char, '_')
        
        # Windows额外限制
        if IS_WINDOWS:
            # 移除保留名称
            reserved_names = [
                'CON', 'PRN', 'AUX', 'NUL',
                'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
                'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
            ]
            
            name_without_ext = Path(safe_name).stem
            if name_without_ext.upper() in reserved_names:
                safe_name = f"_{safe_name}"
            
            # 移除尾部的点和空格
            safe_name = safe_name.rstrip('. ')
        
        return safe_name

    def get_ffmpeg_command(self, base_args: List[str]) -> List[str]:
        """获取平台优化的FFmpeg命令"""
        cmd = base_args.copy()
        
        # 添加平台特定参数
        config = self.ffmpeg_config
        
        # 添加线程数
        if '-threads' not in cmd:
            cmd.extend(['-threads', str(config['threads'])])
        
        # 添加预设（如果是视频编码）
        if '-c:v' in cmd and 'libx264' in cmd:
            preset_idx = None
            for i, arg in enumerate(cmd):
                if arg == '-preset':
                    preset_idx = i + 1
                    break
            
            if preset_idx is None:
                cmd.extend(['-preset', config['preset']])
        
        # 添加硬件加速
        if config['hwaccel'] and '-hwaccel' not in cmd:
            cmd = [cmd[0]] + ['-hwaccel', config['hwaccel']] + cmd[1:]
        
        # 添加额外参数
        cmd.extend(config['extra_args'])
        
        return cmd

    def run_subprocess(self, cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
        """跨平台子进程执行"""
        # 平台特定的subprocess参数
        if IS_WINDOWS:
            kwargs.setdefault('creationflags', subprocess.CREATE_NO_WINDOW)
            kwargs.setdefault('encoding', 'utf-8')
        
        kwargs.setdefault('capture_output', True)
        kwargs.setdefault('text', True)
        
        try:
            return subprocess.run(cmd, **kwargs)
        except FileNotFoundError as e:
            print(f"❌ 命令未找到: {cmd[0]} - {str(e)}")
            raise
        except Exception as e:
            print(f"❌ 子进程执行失败: {str(e)}")
            raise

    def create_temp_directory(self, prefix: str = "cross_platform_") -> Path:
        """创建跨平台临时目录"""
        base_temp = self.path_config['temp_dir']
        
        temp_dir = Path(tempfile.mkdtemp(prefix=prefix, dir=base_temp))
        
        # 设置权限（Unix系统）
        if not IS_WINDOWS:
            temp_dir.chmod(0o755)
        
        return temp_dir

    def safe_remove_readonly(self, path: Path):
        """安全移除只读文件/目录"""
        try:
            if not path.exists():
                return
            
            if IS_WINDOWS:
                # Windows需要特殊处理只读文件
                def remove_readonly(func, path, _):
                    """移除只读属性并删除"""
                    os.chmod(path, stat.S_IWRITE)
                    func(path)
                
                if path.is_file():
                    os.chmod(path, stat.S_IWRITE)
                    path.unlink()
                else:
                    shutil.rmtree(path, onerror=remove_readonly)
            else:
                # Unix系统
                if path.is_file():
                    path.unlink()
                else:
                    shutil.rmtree(path)
                    
        except Exception as e:
            print(f"⚠️ 删除文件/目录失败: {path} - {str(e)}")

    def get_available_memory_gb(self) -> float:
        """获取可用内存（GB）"""
        try:
            import psutil
            return psutil.virtual_memory().available / (1024**3)
        except ImportError:
            # 没有psutil，使用平台特定方法
            if IS_WINDOWS:
                try:
                    import ctypes
                    kernel32 = ctypes.windll.kernel32
                    c_ulong = ctypes.c_ulong
                    class MEMORYSTATUSEX(ctypes.Structure):
                        _fields_ = [
                            ('dwLength', c_ulong),
                            ('dwMemoryLoad', c_ulong),
                            ('ullTotalPhys', ctypes.c_ulonglong),
                            ('ullAvailPhys', ctypes.c_ulonglong),
                        ]
                    
                    memory_status = MEMORYSTATUSEX()
                    memory_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                    kernel32.GlobalMemoryStatusEx(ctypes.byref(memory_status))
                    
                    return memory_status.ullAvailPhys / (1024**3)
                except:
                    return 4.0  # 默认假设4GB
            else:
                # Mac/Linux
                try:
                    with open('/proc/meminfo', 'r') as f:
                        for line in f:
                            if line.startswith('MemAvailable:'):
                                return int(line.split()[1]) / (1024**2)
                except:
                    return 4.0  # 默认假设4GB

    def optimize_for_platform(self) -> Dict[str, any]:
        """根据平台返回优化建议"""
        optimizations = {
            'memory_limit_gb': min(self.get_available_memory_gb() * 0.7, 6.0),
            'max_workers': min(os.cpu_count(), 8 if IS_WINDOWS else 6),
            'chunk_size': 10 if IS_WINDOWS else 8,
            'use_hardware_accel': IS_MAC or IS_WINDOWS,
            'temp_cleanup_aggressive': IS_WINDOWS  # Windows磁盘空间通常更紧张
        }
        
        if IS_MAC:
            # Mac特定优化
            optimizations.update({
                'thermal_management': True,
                'max_workers': min(os.cpu_count(), 6),  # 散热考虑
                'video_preset': 'medium',  # 平衡质量和性能
            })
            
        elif IS_WINDOWS:
            # Windows特定优化
            optimizations.update({
                'path_handling': 'long_path_aware',
                'encoding_handling': 'utf-8',
                'max_workers': min(os.cpu_count(), 8),
                'video_preset': 'fast',  # 性能优先
            })
        
        return optimizations

    def check_dependencies(self) -> Dict[str, bool]:
        """检查平台依赖"""
        dependencies = {}
        
        # 检查FFmpeg
        try:
            result = self.run_subprocess(['ffmpeg', '-version'], timeout=10)
            dependencies['ffmpeg'] = result.returncode == 0
        except:
            dependencies['ffmpeg'] = False
        
        # 检查FFprobe
        try:
            result = self.run_subprocess(['ffprobe', '-version'], timeout=10)
            dependencies['ffprobe'] = result.returncode == 0
        except:
            dependencies['ffprobe'] = False
        
        # 检查Python库
        try:
            import pydub
            dependencies['pydub'] = True
        except ImportError:
            dependencies['pydub'] = False
        
        try:
            import psutil
            dependencies['psutil'] = True
        except ImportError:
            dependencies['psutil'] = False
        
        # 平台特定检查
        if IS_WINDOWS:
            # 检查Windows Media Foundation
            dependencies['wmf'] = True  # 假设现代Windows都有
            
        elif IS_MAC:
            # 检查VideoToolbox
            dependencies['videotoolbox'] = True  # 现代Mac都有
        
        return dependencies

    def get_recommended_settings(self) -> Dict[str, any]:
        """获取平台推荐设置"""
        settings = self.optimize_for_platform()
        deps = self.check_dependencies()
        
        # 根据依赖调整设置
        if not deps.get('ffmpeg', False):
            print("⚠️ FFmpeg未找到，某些功能可能不可用")
            settings['fallback_mode'] = True
        
        if not deps.get('pydub', False):
            print("⚠️ pydub未安装，将使用FFmpeg处理音频")
            settings['audio_processor'] = 'ffmpeg'
        else:
            settings['audio_processor'] = 'pydub'
        
        return settings


# 全局跨平台管理器实例
_global_cross_platform_manager = None

def get_cross_platform_manager() -> CrossPlatformManager:
    """获取全局跨平台管理器实例"""
    global _global_cross_platform_manager
    if _global_cross_platform_manager is None:
        _global_cross_platform_manager = CrossPlatformManager()
    return _global_cross_platform_manager

def normalize_path(path_str: str) -> str:
    """快捷函数：跨平台路径规范化"""
    return get_cross_platform_manager().normalize_path(path_str)

def create_safe_filename(filename: str) -> str:
    """快捷函数：创建安全文件名"""
    return get_cross_platform_manager().create_safe_filename(filename)

def get_platform_optimized_ffmpeg_cmd(base_cmd: List[str]) -> List[str]:
    """快捷函数：获取平台优化的FFmpeg命令"""
    return get_cross_platform_manager().get_ffmpeg_command(base_cmd) 