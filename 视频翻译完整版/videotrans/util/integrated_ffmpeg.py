#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
集成FFmpeg解决方案
提供无弹窗的FFmpeg调用，支持GPU加速
"""

import os
import sys
import subprocess
import platform
import logging
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple
import threading
import time

logger = logging.getLogger(__name__)

class IntegratedFFmpeg:
    """
    集成FFmpeg管理器
    提供无弹窗的FFmpeg调用，支持GPU加速
    """
    
    def __init__(self):
        self._ffmpeg_path = None
        self._ffprobe_path = None
        self._is_windows = platform.system() == 'Windows'
        self._gpu_available = False
        self._gpu_codecs = []
        self._init_paths()
        self._detect_gpu_support()
        
    def _init_paths(self):
        """初始化FFmpeg路径"""
        try:
            # 获取当前目录
            base_path = Path(__file__).parent.parent.parent
            
            # 查找FFmpeg可执行文件
            ffmpeg_paths = [
                base_path / "ffmpeg" / "ffmpeg.exe",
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
                    break
                    
            # 设置FFprobe路径
            for path in ffprobe_paths:
                if path.exists():
                    self._ffprobe_path = str(path)
                    break
                    
            if not self._ffmpeg_path:
                logger.error("找不到FFmpeg可执行文件")
            if not self._ffprobe_path:
                logger.error("找不到FFprobe可执行文件")
                
        except Exception as e:
            logger.error(f"初始化FFmpeg路径失败: {e}")
    
    def _detect_gpu_support(self):
        """检测GPU支持"""
        try:
            if not self._ffmpeg_path:
                return
                
            # 检测可用的GPU编码器
            result = self._run_ffmpeg_silent(["-encoders"], capture_output=True)
            if result and result.returncode == 0:
                output = result.stdout.lower()
                
                # 检测NVIDIA GPU编码器
                nvidia_codecs = []
                if "h264_nvenc" in output:
                    nvidia_codecs.append("h264_nvenc")
                if "hevc_nvenc" in output:
                    nvidia_codecs.append("hevc_nvenc")
                if "h264_nvenc" in output or "hevc_nvenc" in output:
                    self._gpu_available = True
                    self._gpu_codecs = nvidia_codecs
                    logger.info(f"检测到NVIDIA GPU编码器: {nvidia_codecs}")
                
                # 检测Intel GPU编码器
                intel_codecs = []
                if "h264_qsv" in output:
                    intel_codecs.append("h264_qsv")
                if "hevc_qsv" in output:
                    intel_codecs.append("hevc_qsv")
                if intel_codecs:
                    self._gpu_available = True
                    self._gpu_codecs.extend(intel_codecs)
                    logger.info(f"检测到Intel GPU编码器: {intel_codecs}")
                
                # 检测AMD GPU编码器
                amd_codecs = []
                if "h264_amf" in output:
                    amd_codecs.append("h264_amf")
                if "hevc_amf" in output:
                    amd_codecs.append("hevc_amf")
                if amd_codecs:
                    self._gpu_available = True
                    self._gpu_codecs.extend(amd_codecs)
                    logger.info(f"检测到AMD GPU编码器: {amd_codecs}")
                    
        except Exception as e:
            logger.error(f"检测GPU支持失败: {e}")
    
    def _run_ffmpeg_silent(self, args: List[str], capture_output: bool = False, **kwargs) -> Optional[subprocess.CompletedProcess]:
        """静默运行FFmpeg（无弹窗）"""
        if not self._ffmpeg_path:
            logger.error("FFmpeg路径未设置")
            return None
            
        cmd = [self._ffmpeg_path] + args
        
        # Windows下设置无窗口标志
        if self._is_windows:
            kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
            
        # 设置环境变量
        env = os.environ.copy()
        env['FFREPORT'] = 'file=ffmpeg.log:level=32'  # 禁用FFmpeg日志
        
        try:
            return subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                env=env,
                **kwargs
            )
        except Exception as e:
            logger.error(f"运行FFmpeg失败: {e}")
            return None
    
    def _run_ffprobe_silent(self, args: List[str], capture_output: bool = False, **kwargs) -> Optional[subprocess.CompletedProcess]:
        """静默运行FFprobe（无弹窗）"""
        if not self._ffprobe_path:
            logger.error("FFprobe路径未设置")
            return None
            
        cmd = [self._ffprobe_path] + args
        
        # Windows下设置无窗口标志
        if self._is_windows:
            kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
            
        # 设置环境变量
        env = os.environ.copy()
        env['FFREPORT'] = 'file=ffprobe.log:level=32'  # 禁用FFprobe日志
        
        try:
            return subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                env=env,
                **kwargs
            )
        except Exception as e:
            logger.error(f"运行FFprobe失败: {e}")
            return None
    
    def run_ffprobe_command(self, args: List[str], **kwargs) -> bool:
        """运行FFprobe命令"""
        try:
            result = self._run_ffprobe_silent(args, **kwargs)
            return result and result.returncode == 0
        except Exception as e:
            logger.error(f"运行FFprobe命令失败: {e}")
            return False
    
    def get_media_info(self, file_path: str) -> Dict[str, Any]:
        """获取媒体文件信息"""
        try:
            result = self._run_ffprobe_silent([
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                file_path
            ], capture_output=True)
            
            if result and result.returncode == 0:
                import json
                return json.loads(result.stdout)
            else:
                logger.error(f"获取媒体信息失败: {result.stderr if result else 'Unknown error'}")
                return {}
                
        except Exception as e:
            logger.error(f"获取媒体信息异常: {e}")
            return {}
    
    def get_duration(self, file_path: str) -> float:
        """获取媒体文件时长（秒）"""
        try:
            result = self._run_ffprobe_silent([
                "-v", "quiet",
                "-show_entries", "format=duration",
                "-of", "csv=p=0",
                file_path
            ], capture_output=True)
            
            if result and result.returncode == 0:
                return float(result.stdout.strip())
            else:
                logger.error(f"获取时长失败: {result.stderr if result else 'Unknown error'}")
                return 0.0
                
        except Exception as e:
            logger.error(f"获取时长异常: {e}")
            return 0.0
    
    def extract_audio(self, input_file: str, output_file: str, **kwargs) -> bool:
        """提取音频"""
        try:
            args = [
                "-i", input_file,
                "-vn",  # 不包含视频
                "-acodec", kwargs.get("codec", "aac"),
                "-y",  # 覆盖输出文件
                output_file
            ]
            
            result = self._run_ffmpeg_silent(args)
            return result and result.returncode == 0
            
        except Exception as e:
            logger.error(f"提取音频失败: {e}")
            return False
    
    def extract_video(self, input_file: str, output_file: str, start_time: float = 0, duration: float = None, **kwargs) -> bool:
        """提取视频片段"""
        try:
            args = [
                "-i", input_file,
                "-ss", str(start_time)
            ]
            
            if duration:
                args.extend(["-t", str(duration)])
            
            # 使用GPU加速编码器（如果可用）
            if self._gpu_available and kwargs.get("use_gpu", True):
                if "h264_nvenc" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_nvenc"])
                elif "h264_qsv" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_qsv"])
                elif "h264_amf" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_amf"])
                else:
                    args.extend(["-c:v", "libx264"])
            else:
                args.extend(["-c:v", "libx264"])
            
            args.extend([
                "-y",  # 覆盖输出文件
                output_file
            ])
            
            result = self._run_ffmpeg_silent(args)
            return result and result.returncode == 0
            
        except Exception as e:
            logger.error(f"提取视频失败: {e}")
            return False
    
    def merge_video_audio(self, video_file: str, audio_file: str, output_file: str, **kwargs) -> bool:
        """合并视频和音频"""
        try:
            args = [
                "-i", video_file,
                "-i", audio_file,
                "-c:v", "copy",  # 复制视频流
                "-c:a", kwargs.get("audio_codec", "aac"),
                "-y",  # 覆盖输出文件
                output_file
            ]
            
            result = self._run_ffmpeg_silent(args)
            return result and result.returncode == 0
            
        except Exception as e:
            logger.error(f"合并视频音频失败: {e}")
            return False
    
    def convert_video(self, input_file: str, output_file: str, **kwargs) -> bool:
        """转换视频格式"""
        try:
            args = [
                "-i", input_file
            ]
            
            # 使用GPU加速编码器（如果可用）
            if self._gpu_available and kwargs.get("use_gpu", True):
                if "h264_nvenc" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_nvenc"])
                elif "h264_qsv" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_qsv"])
                elif "h264_amf" in self._gpu_codecs:
                    args.extend(["-c:v", "h264_amf"])
                else:
                    args.extend(["-c:v", "libx264"])
            else:
                args.extend(["-c:v", "libx264"])
            
            # 音频编码器
            args.extend(["-c:a", kwargs.get("audio_codec", "aac")])
            
            # 质量设置
            if kwargs.get("crf"):
                args.extend(["-crf", str(kwargs["crf"])])
            
            args.extend([
                "-y",  # 覆盖输出文件
                output_file
            ])
            
            result = self._run_ffmpeg_silent(args)
            return result and result.returncode == 0
            
        except Exception as e:
            logger.error(f"转换视频失败: {e}")
            return False
    
    def run_custom_command(self, args: List[str], **kwargs) -> bool:
        """运行自定义FFmpeg命令"""
        try:
            result = self._run_ffmpeg_silent(args, **kwargs)
            return result and result.returncode == 0
            
        except Exception as e:
            logger.error(f"运行自定义命令失败: {e}")
            return False
    
    @property
    def ffmpeg_path(self) -> str:
        return self._ffmpeg_path or ""
    
    @property
    def ffprobe_path(self) -> str:
        return self._ffprobe_path or ""
    
    @property
    def gpu_available(self) -> bool:
        return self._gpu_available
    
    @property
    def gpu_codecs(self) -> List[str]:
        return self._gpu_codecs.copy()

# 全局实例
_integrated_ffmpeg = None

def get_integrated_ffmpeg() -> IntegratedFFmpeg:
    """获取集成FFmpeg实例"""
    global _integrated_ffmpeg
    if _integrated_ffmpeg is None:
        _integrated_ffmpeg = IntegratedFFmpeg()
    return _integrated_ffmpeg

# 便捷函数
def run_ffmpeg_silent(args: List[str], **kwargs) -> bool:
    """静默运行FFmpeg"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.run_custom_command(args, **kwargs)

def get_media_info(file_path: str) -> Dict[str, Any]:
    """获取媒体信息"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.get_media_info(file_path)

def get_duration(file_path: str) -> float:
    """获取媒体时长"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.get_duration(file_path)

def extract_audio(input_file: str, output_file: str, **kwargs) -> bool:
    """提取音频"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.extract_audio(input_file, output_file, **kwargs)

def extract_video(input_file: str, output_file: str, **kwargs) -> bool:
    """提取视频"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.extract_video(input_file, output_file, **kwargs)

def merge_video_audio(video_file: str, audio_file: str, output_file: str, **kwargs) -> bool:
    """合并视频音频"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.merge_video_audio(video_file, audio_file, output_file, **kwargs)

def convert_video(input_file: str, output_file: str, **kwargs) -> bool:
    """转换视频"""
    ffmpeg = get_integrated_ffmpeg()
    return ffmpeg.convert_video(input_file, output_file, **kwargs) 