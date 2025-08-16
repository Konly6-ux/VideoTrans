#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强视频校验和音频对齐处理器
修复配音没有说完时就结束视频的问题
确保根据配音音频长度对齐视频长度
"""

import shutil
import subprocess
from pathlib import Path
from typing import Dict

class EnhancedVideoValidator:
    """增强视频校验和音频对齐处理器"""
    
    def __init__(self):
        self.min_duration_ratio = 0.95  # 最小时长保护比例（95%）
        self.max_stretch_ratio = 1.2    # 最大音频拉伸比例
        self.max_compression_ratio = 1.3 # 最大音频压缩比例
        self.sync_threshold = 0.1       # 同步阈值（秒）
        
    def validate_video_audio_sync(self, video_path: str, audio_path: str) -> Dict:
        """
        验证视频和音频的同步状态
        
        Args:
            video_path: 视频文件路径
            audio_path: 音频文件路径
            
        Returns:
            Dict: 包含同步状态和调整建议的字典
        """
        try:
            # 获取视频时长
            video_duration = self._get_video_duration(video_path)
            
            # 获取音频时长
            audio_duration = self._get_audio_duration(audio_path)
            
            # 计算时长差异
            duration_diff = abs(audio_duration - video_duration)
            duration_ratio = audio_duration / video_duration if video_duration > 0 else 1.0
            
            # 分析同步状态
            sync_status = {
                'video_duration': video_duration,
                'audio_duration': audio_duration,
                'duration_diff': duration_diff,
                'duration_ratio': duration_ratio,
                'is_synced': duration_diff <= self.sync_threshold,
                'needs_adjustment': False,
                'adjustment_type': None,
                'recommended_action': None
            }
            
            # 判断是否需要调整
            if duration_diff > self.sync_threshold:
                sync_status['needs_adjustment'] = True
                
                if audio_duration > video_duration:
                    # 音频比视频长，需要延长视频或压缩音频
                    if duration_ratio <= self.max_compression_ratio:
                        sync_status['adjustment_type'] = 'compress_audio'
                        sync_status['recommended_action'] = f'压缩音频到 {video_duration:.2f}秒'
                    else:
                        sync_status['adjustment_type'] = 'extend_video'
                        sync_status['recommended_action'] = f'延长视频到 {audio_duration:.2f}秒'
                else:
                    # 音频比视频短，需要延长音频或压缩视频
                    if duration_ratio >= self.min_duration_ratio:
                        sync_status['adjustment_type'] = 'extend_audio'
                        sync_status['recommended_action'] = f'延长音频到 {video_duration:.2f}秒'
                    else:
                        sync_status['adjustment_type'] = 'compress_video'
                        sync_status['recommended_action'] = f'压缩视频到 {audio_duration:.2f}秒'
            
            return sync_status
            
        except Exception as e:
            print(f"验证视频音频同步失败: {e}")
            return {
                'error': str(e),
                'needs_adjustment': False
            }
    
    def align_audio_to_video(self, audio_path: str, video_path: str, output_audio: str) -> bool:
        """
        将音频对齐到视频时长（使用ffmpeg，避免librosa依赖）
        
        Args:
            audio_path: 输入音频路径
            video_path: 视频路径（用于获取目标时长）
            output_audio: 输出音频路径
            
        Returns:
            bool: 是否成功
        """
        try:
            # 获取视频时长
            video_duration = self._get_video_duration(video_path)
            if video_duration <= 0:
                print("无法获取视频时长")
                return False
            
            # 获取音频时长
            audio_duration = self._get_audio_duration(audio_path)
            if audio_duration <= 0:
                print("无法获取音频时长")
                return False
            
            print(f"视频时长: {video_duration:.2f}秒")
            print(f"音频时长: {audio_duration:.2f}秒")
            
            # 计算调整比例
            speed_ratio = audio_duration / video_duration
            
            # 智能调整策略
            if abs(speed_ratio - 1.0) <= 0.02:
                # 差异很小，直接复制
                print("时长差异很小，保持原始音频")
                shutil.copy2(audio_path, output_audio)
                return True
            
            elif speed_ratio > 1.0:
                # 音频比视频长，需要压缩
                if speed_ratio <= self.max_compression_ratio:
                    print(f"压缩音频: {speed_ratio:.2f}倍")
                    # 使用ffmpeg压缩音频
                    cmd = [
                        'ffmpeg', '-y',
                        '-i', audio_path,
                        '-filter:a', f'atempo={speed_ratio}',
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        output_audio
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    if result.returncode == 0:
                        return True
                    else:
                        print(f"ffmpeg压缩失败: {result.stderr}")
                        # 如果压缩失败，截断音频
                        print(f"音频过长，截断到视频时长")
                        cmd = [
                            'ffmpeg', '-y',
                            '-i', audio_path,
                            '-t', str(video_duration),
                            '-c:a', 'aac',
                            '-b:a', '192k',
                            output_audio
                        ]
                        result = subprocess.run(cmd, capture_output=True, text=True)
                        return result.returncode == 0
                else:
                    # 压缩比例过大，截断音频
                    print(f"音频过长，截断到视频时长")
                    cmd = [
                        'ffmpeg', '-y',
                        '-i', audio_path,
                        '-t', str(video_duration),
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        output_audio
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    return result.returncode == 0
            
            else:
                # 音频比视频短，需要延长
                if speed_ratio >= self.min_duration_ratio:
                    print(f"延长音频: {speed_ratio:.2f}倍")
                    # 使用ffmpeg延长音频
                    cmd = [
                        'ffmpeg', '-y',
                        '-i', audio_path,
                        '-filter:a', f'atempo={speed_ratio}',
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        output_audio
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    if result.returncode == 0:
                        return True
                    else:
                        print(f"ffmpeg延长失败: {result.stderr}")
                        # 如果延长失败，添加静音
                        print(f"音频过短，添加静音到视频时长")
                        cmd = [
                            'ffmpeg', '-y',
                            '-i', audio_path,
                            '-af', f'apad=pad_dur={video_duration - audio_duration}',
                            '-c:a', 'aac',
                            '-b:a', '192k',
                            output_audio
                        ]
                        result = subprocess.run(cmd, capture_output=True, text=True)
                        return result.returncode == 0
                else:
                    # 延长比例过大，添加静音
                    print(f"音频过短，添加静音到视频时长")
                    cmd = [
                        'ffmpeg', '-y',
                        '-i', audio_path,
                        '-af', f'apad=pad_dur={video_duration - audio_duration}',
                        '-c:a', 'aac',
                        '-b:a', '192k',
                        output_audio
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    return result.returncode == 0
                    
        except Exception as e:
            print(f"音频对齐失败: {e}")
            return False
    
    def extend_video_to_audio(self, video_path: str, audio_path: str, output_video: str) -> bool:
        """
        延长视频以匹配音频时长
        
        Args:
            video_path: 输入视频路径
            audio_path: 音频路径（用于获取目标时长）
            output_video: 输出视频路径
            
        Returns:
            bool: 是否成功
        """
        try:
            # 获取音频时长
            audio_duration = self._get_audio_duration(audio_path)
            if audio_duration <= 0:
                print("无法获取音频时长")
                return False
            
            # 获取视频时长
            video_duration = self._get_video_duration(video_path)
            if video_duration <= 0:
                print("无法获取视频时长")
                return False
            
            print(f"视频时长: {video_duration:.2f}秒")
            print(f"音频时长: {audio_duration:.2f}秒")
            
            if audio_duration <= video_duration:
                print("音频时长不超过视频时长，无需延长")
                shutil.copy2(video_path, output_video)
                return True
            
            # 计算需要延长的时长
            extend_duration = audio_duration - video_duration
            print(f"需要延长视频: {extend_duration:.2f}秒")
            
            # 使用FFmpeg延长视频（定格最后一帧）
            cmd = [
                'ffmpeg', '-y',
                '-i', video_path,
                '-vf', f'tpad=stop_mode=clone:stop_duration={extend_duration}',
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                output_video
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("视频延长成功")
                return True
            else:
                print(f"视频延长失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"延长视频失败: {e}")
            return False
    
    def process_video_audio_alignment(self, video_path: str, audio_path: str, 
                                    output_video: str, output_audio: str) -> bool:
        """
        处理视频音频对齐
        
        Args:
            video_path: 输入视频路径
            audio_path: 输入音频路径
            output_video: 输出视频路径
            output_audio: 输出音频路径
            
        Returns:
            bool: 是否成功
        """
        try:
            # 验证同步状态
            sync_status = self.validate_video_audio_sync(video_path, audio_path)
            
            if sync_status.get('error'):
                print(f"验证失败: {sync_status['error']}")
                return False
            
            print(f"同步状态: {sync_status}")
            
            if not sync_status['needs_adjustment']:
                print("视频音频已同步，无需调整")
                shutil.copy2(video_path, output_video)
                shutil.copy2(audio_path, output_audio)
                return True
            
            # 根据调整类型进行处理
            adjustment_type = sync_status['adjustment_type']
            
            if adjustment_type == 'compress_audio':
                print("压缩音频以匹配视频时长")
                return self.align_audio_to_video(audio_path, video_path, output_audio)
                
            elif adjustment_type == 'extend_video':
                print("延长视频以匹配音频时长")
                return self.extend_video_to_audio(video_path, audio_path, output_video)
                
            elif adjustment_type == 'extend_audio':
                print("延长音频以匹配视频时长")
                return self.align_audio_to_video(audio_path, video_path, output_audio)
                
            elif adjustment_type == 'compress_video':
                print("压缩视频以匹配音频时长")
                # 这里可以实现视频压缩逻辑
                print("视频压缩功能待实现")
                return False
            
            return False
            
        except Exception as e:
            print(f"处理视频音频对齐失败: {e}")
            return False
    
    def _get_video_duration(self, video_path: str) -> float:
        """获取视频时长"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return float(result.stdout.strip())
            else:
                print(f"获取视频时长失败: {result.stderr}")
                return 0.0
                
        except Exception as e:
            print(f"获取视频时长异常: {e}")
            return 0.0
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """获取音频时长（使用ffprobe）"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0',
                audio_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
            else:
                print(f"获取音频时长失败: {result.stderr}")
                return 0.0
        except Exception as e:
            print(f"获取音频时长异常: {e}")
            return 0.0

# 使用示例
if __name__ == "__main__":
    validator = EnhancedVideoValidator()
    print("[OK] 增强视频校验器创建完成 - 已修复视频音频对齐问题") 