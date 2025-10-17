#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局FFmpeg管理器
统一管理所有FFmpeg调用，禁止命令行弹窗，提升用户体验
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
import logging

# 设置日志
logger = logging.getLogger(__name__)

# 全局FFmpeg弹窗禁用补丁
def _patch_subprocess_for_ffmpeg():
    """全局补丁subprocess.run以禁用FFmpeg弹窗"""
    original_run = subprocess.run
    
    def patched_run(*args, **kwargs):
        # 检查是否是FFmpeg相关命令
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            # 强制添加CREATE_NO_WINDOW标志
            if sys.platform == 'win32':
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
        return original_run(*args, **kwargs)
    
    # 替换subprocess.run
    subprocess.run = patched_run

# 在模块导入时应用补丁
_patch_subprocess_for_ffmpeg()

class FFmpegManager:
    """
    全局FFmpeg管理器
    统一管理所有FFmpeg调用，确保在构建版本中不出现命令行弹窗
    """
    
    def __init__(self):
        self._ffmpeg_path = None
        self._ffprobe_path = None
        self._is_built_version = self._detect_built_version()
        self._creation_flags = self._get_creation_flags()
        self._init_paths()
        
        logger.info(f"FFmpeg管理器初始化完成 - 构建版本: {self._is_built_version}")
    
    def _detect_built_version(self) -> bool:
        """检测是否为构建版本"""
        try:
            # 检查是否为PyInstaller打包的版本
            return hasattr(sys, '_MEIPASS')
        except:
            return False
    
    def _get_creation_flags(self) -> int:
        """获取进程创建标志"""
        if platform.system() == 'Windows':
            # Windows: 使用CREATE_NO_WINDOW标志禁止弹窗
            return subprocess.CREATE_NO_WINDOW
        else:
            # 其他系统: 不使用特殊标志
            return 0
    
    def _init_paths(self):
        """初始化FFmpeg路径"""
        try:
            # 获取当前目录
            if self._is_built_version:
                # 构建版本：从_MEIPASS获取路径
                base_path = Path(sys._MEIPASS)
            else:
                # 开发版本：从当前文件获取路径
                base_path = Path(__file__).parent.parent.parent
            
            # 查找FFmpeg可执行文件（优先使用PE修改后的版本）
            ffmpeg_paths = [
                base_path / "ffmpeg" / "ffmpeg.exe",  # PE修改后的版本
                base_path / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffmpeg.exe",
                base_path / "ffmpeg.exe",
                Path("ffmpeg.exe"),
                Path("ffmpeg/ffmpeg.exe"),
            ]
            
            # 查找FFprobe可执行文件
            ffprobe_paths = [
                base_path / "ffmpeg" / "ffprobe.exe",
                base_path / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin" / "ffprobe.exe",
                base_path / "ffprobe.exe",
                Path("ffprobe.exe"),
                Path("ffmpeg/ffprobe.exe"),
            ]
            
            # 设置FFmpeg路径
            for path in ffmpeg_paths:
                if path.exists():
                    self._ffmpeg_path = str(path)
                    logger.info(f"找到FFmpeg: {self._ffmpeg_path}")
                    break
            
            # 设置FFprobe路径
            for path in ffprobe_paths:
                if path.exists():
                    self._ffprobe_path = str(path)
                    logger.info(f"找到FFprobe: {self._ffprobe_path}")
                    break
            
            # 如果没找到，使用系统PATH中的版本
            if not self._ffmpeg_path:
                self._ffmpeg_path = "ffmpeg"
                logger.info("使用系统PATH中的FFmpeg")
            
            if not self._ffprobe_path:
                self._ffprobe_path = "ffprobe"
                logger.info("使用系统PATH中的FFprobe")
                
        except Exception as e:
            logger.error(f"初始化FFmpeg路径失败: {e}")
            # 使用默认值
            self._ffmpeg_path = "ffmpeg"
            self._ffprobe_path = "ffprobe"
    
    def run_ffmpeg(self, cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
        """
        运行FFmpeg命令
        
        Args:
            cmd: 命令参数列表（不包含ffmpeg可执行文件路径）
            **kwargs: 其他subprocess.run参数
            
        Returns:
            subprocess.CompletedProcess对象
        """
        try:
            # 构建完整命令
            full_cmd = [self._ffmpeg_path] + cmd
            
            # 设置默认参数
            default_kwargs = {
                'capture_output': True,
                'text': True,
                'encoding': 'utf-8',
                'errors': 'replace',
                'creationflags': self._creation_flags
            }
            
            # 合并参数
            run_kwargs = {**default_kwargs, **kwargs}
            
            # 记录命令（调试用）
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"执行FFmpeg命令: {' '.join(full_cmd)}")
            
            # 执行命令
            result = subprocess.run(full_cmd, **run_kwargs)
            
            # 记录结果
            if result.returncode != 0:
                logger.warning(f"FFmpeg命令执行失败 (返回码: {result.returncode})")
                if result.stderr:
                    logger.warning(f"错误信息: {result.stderr}")
            
            return result
            
        except Exception as e:
            logger.error(f"FFmpeg命令执行异常: {e}")
            # 返回一个模拟的失败结果
            class FailedResult:
                def __init__(self):
                    self.returncode = 1
                    self.stdout = ""
                    self.stderr = str(e)
            return FailedResult()
    
    def run_ffprobe(self, cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
        """
        运行FFprobe命令
        
        Args:
            cmd: 命令参数列表（不包含ffprobe可执行文件路径）
            **kwargs: 其他subprocess.run参数
            
        Returns:
            subprocess.CompletedProcess对象
        """
        try:
            # 构建完整命令
            full_cmd = [self._ffprobe_path] + cmd
            
            # 设置默认参数
            default_kwargs = {
                'capture_output': True,
                'text': True,
                'encoding': 'utf-8',
                'errors': 'replace',
                'creationflags': self._creation_flags
            }
            
            # 合并参数
            run_kwargs = {**default_kwargs, **kwargs}
            
            # 记录命令（调试用）
            if logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"执行FFprobe命令: {' '.join(full_cmd)}")
            
            # 执行命令
            result = subprocess.run(full_cmd, **run_kwargs)
            
            # 记录结果
            if result.returncode != 0:
                logger.warning(f"FFprobe命令执行失败 (返回码: {result.returncode})")
                if result.stderr:
                    logger.warning(f"错误信息: {result.stderr}")
            
            return result
            
        except Exception as e:
            logger.error(f"FFprobe命令执行异常: {e}")
            # 返回一个模拟的失败结果
            class FailedResult:
                def __init__(self):
                    self.returncode = 1
                    self.stdout = ""
                    self.stderr = str(e)
            return FailedResult()
    
    def check_ffmpeg_available(self) -> bool:
        """检查FFmpeg是否可用"""
        try:
            result = self.run_ffmpeg(['-version'], timeout=10)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"检查FFmpeg可用性失败: {e}")
            return False
    
    def check_ffprobe_available(self) -> bool:
        """检查FFprobe是否可用"""
        try:
            result = self.run_ffprobe(['-version'], timeout=10)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"检查FFprobe可用性失败: {e}")
            return False
    
    def get_media_info(self, file_path: str) -> Dict[str, Any]:
        """
        获取媒体文件信息
        
        Args:
            file_path: 媒体文件路径
            
        Returns:
            媒体信息字典
        """
        try:
            cmd = [
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                file_path
            ]
            
            result = self.run_ffprobe(cmd, timeout=30)
            
            if result.returncode == 0 and result.stdout:
                import json
                return json.loads(result.stdout)
            else:
                logger.error(f"获取媒体信息失败: {result.stderr}")
                return {}
                
        except Exception as e:
            logger.error(f"获取媒体信息异常: {e}")
            return {}
    
    def get_duration(self, file_path: str) -> float:
        """
        获取媒体文件时长（秒）
        
        Args:
            file_path: 媒体文件路径
            
        Returns:
            时长（秒），失败返回0
        """
        try:
            cmd = [
                '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0',
                file_path
            ]
            
            result = self.run_ffprobe(cmd, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
            else:
                logger.error(f"获取时长失败: {result.stderr}")
                return 0.0
                
        except Exception as e:
            logger.error(f"获取时长异常: {e}")
            return 0.0
    
    def extract_audio(self, input_file: str, output_file: str, **kwargs) -> bool:
        """
        提取音频
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径
            **kwargs: 其他FFmpeg参数
            
        Returns:
            是否成功
        """
        try:
            cmd = ['-i', input_file, '-vn']
            
            # 添加音频编码参数
            audio_codec = kwargs.get('audio_codec', 'aac')
            bitrate = kwargs.get('bitrate', '128k')
            
            cmd.extend(['-c:a', audio_codec, '-b:a', bitrate])
            
            # 添加输出文件
            cmd.append(output_file)
            
            result = self.run_ffmpeg(cmd, timeout=300)
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"提取音频异常: {e}")
            return False
    
    def extract_video(self, input_file: str, output_file: str, start_time: float = 0, duration: float = None, **kwargs) -> bool:
        """
        提取视频片段
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径
            start_time: 开始时间（秒）
            duration: 持续时间（秒），None表示到结尾
            **kwargs: 其他FFmpeg参数
            
        Returns:
            是否成功
        """
        try:
            cmd = ['-i', input_file]
            
            # 添加时间参数
            cmd.extend(['-ss', str(start_time)])
            if duration is not None:
                cmd.extend(['-t', str(duration)])
            
            # 添加视频编码参数
            video_codec = kwargs.get('video_codec', 'libx264')
            preset = kwargs.get('preset', 'ultrafast')
            crf = kwargs.get('crf', '28')
            
            cmd.extend(['-c:v', video_codec, '-preset', preset, '-crf', crf])
            
            # 添加输出文件
            cmd.append(output_file)
            
            result = self.run_ffmpeg(cmd, timeout=300)
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"提取视频片段异常: {e}")
            return False
    
    def adjust_speed(self, input_file: str, output_file: str, speed_ratio: float, **kwargs) -> bool:
        """
        调整视频速度
        
        Args:
            input_file: 输入文件路径
            output_file: 输出文件路径
            speed_ratio: 速度比例（1.0为正常速度）
            **kwargs: 其他FFmpeg参数
            
        Returns:
            是否成功
        """
        try:
            # [HOT] GPU加速：使用CUDA硬件加速进行视频调速
            cmd = [
                '-hwaccel', 'cuda',  # 启用CUDA硬件加速
                '-hwaccel_device', '0',  # 使用第一个GPU
                '-i', input_file
            ]
            
            # 添加速度调整滤镜
            filter_complex = f'setpts={1.0/speed_ratio}*PTS'
            cmd.extend(['-filter:v', filter_complex])
            
            # 添加GPU视频编码参数
            video_codec = kwargs.get('video_codec', 'h264_nvenc')  # 默认使用GPU编码器
            preset = kwargs.get('preset', 'fast')  # GPU优化预设
            gpu_device = kwargs.get('gpu_device', '0')  # GPU设备ID
            
            cmd.extend([
                '-c:v', video_codec, 
                '-preset', preset, 
                '-gpu', gpu_device,
                '-rc', 'vbr',  # 可变比特率
                '-cq', '23',  # 质量参数
                '-b:v', '5M'  # 目标比特率
            ])
            
            # 添加输出文件
            cmd.append(output_file)
            
            result = self.run_ffmpeg(cmd, timeout=300)
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"调整视频速度异常: {e}")
            return False
    
    def merge_video_audio(self, video_file: str, audio_file: str, output_file: str, **kwargs) -> bool:
        """
        合并视频和音频
        
        Args:
            video_file: 视频文件路径
            audio_file: 音频文件路径
            output_file: 输出文件路径
            **kwargs: 其他FFmpeg参数
            
        Returns:
            是否成功
        """
        try:
            cmd = ['-i', video_file, '-i', audio_file]
            
            # 添加编码参数
            video_codec = kwargs.get('video_codec', 'copy')
            audio_codec = kwargs.get('audio_codec', 'aac')
            audio_bitrate = kwargs.get('audio_bitrate', '128k')
            
            cmd.extend(['-c:v', video_codec, '-c:a', audio_codec, '-b:a', audio_bitrate])
            
            # 添加输出文件
            cmd.append(output_file)
            
            result = self.run_ffmpeg(cmd, timeout=300)
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"合并视频音频异常: {e}")
            return False
    
    def concat_videos(self, video_files: List[str], output_file: str, **kwargs) -> bool:
        """
        连接多个视频文件
        
        Args:
            video_files: 视频文件路径列表
            output_file: 输出文件路径
            **kwargs: 其他FFmpeg参数
            
        Returns:
            是否成功
        """
        try:
            # 创建concat文件
            concat_file = Path(output_file).parent / "concat_list.txt"
            with open(concat_file, 'w', encoding='utf-8') as f:
                for video_file in video_files:
                    f.write(f"file '{video_file}'\n")
            
            cmd = [
                '-f', 'concat',
                '-safe', '0',
                '-i', str(concat_file),
                '-c', 'copy',
                output_file
            ]
            
            result = self.run_ffmpeg(cmd, timeout=600)
            
            # 清理临时文件
            try:
                concat_file.unlink()
            except:
                pass
            
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"连接视频文件异常: {e}")
            return False
    
    @property
    def ffmpeg_path(self) -> str:
        """获取FFmpeg路径"""
        return self._ffmpeg_path
    
    @property
    def ffprobe_path(self) -> str:
        """获取FFprobe路径"""
        return self._ffprobe_path
    
    @property
    def is_built_version(self) -> bool:
        """是否为构建版本"""
        return self._is_built_version

# 创建全局实例
_ffmpeg_manager = None

def get_ffmpeg_manager() -> FFmpegManager:
    """获取全局FFmpeg管理器实例"""
    global _ffmpeg_manager
    if _ffmpeg_manager is None:
        _ffmpeg_manager = FFmpegManager()
    return _ffmpeg_manager

# 便捷函数
def run_ffmpeg(cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
    """便捷的FFmpeg执行函数"""
    return get_ffmpeg_manager().run_ffmpeg(cmd, **kwargs)

def run_ffprobe(cmd: List[str], **kwargs) -> subprocess.CompletedProcess:
    """便捷的FFprobe执行函数"""
    return get_ffmpeg_manager().run_ffprobe(cmd, **kwargs)

def check_ffmpeg_available() -> bool:
    """检查FFmpeg是否可用"""
    return get_ffmpeg_manager().check_ffmpeg_available()

def get_media_info(file_path: str) -> Dict[str, Any]:
    """获取媒体文件信息"""
    return get_ffmpeg_manager().get_media_info(file_path)

def get_duration(file_path: str) -> float:
    """获取媒体文件时长"""
    return get_ffmpeg_manager().get_duration(file_path) 