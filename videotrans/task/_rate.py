#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能调速功能 - 段落级别处理（完美版）
按原字幕时间轴分段，每段独立进行智能调速，并在合并时正确处理时间轴位置
"""

import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any

from videotrans.configure import config
from videotrans.util import tools


class SmartSpeedRate:
    """
    智能调速类 - 段落级别处理（完美版）
    按原字幕时间轴分段，每段独立进行智能调速，并在合并时正确处理时间轴位置
    """

    def __init__(self, queue_tts, uuid, novoice_mp4, source_sub, target_sub, cache_folder):
        """
        初始化智能调速实例
        
        Args:
            queue_tts: TTS队列
            uuid: 唯一标识
            novoice_mp4: 无声音视频文件路径
            source_sub: 源字幕文件路径
            target_sub: 目标字幕文件路径
            cache_folder: 缓存文件夹路径
        """
        self.queue_tts = queue_tts
        self.uuid = uuid
        self.novoice_mp4 = novoice_mp4
        self.source_sub = source_sub
        self.target_sub = target_sub
        self.cache_folder = cache_folder
        
        # 存储段落信息
        self.segments = []
        self.processed_segments = []
        
        # 临时文件
        self.temp_dir = Path(tempfile.mkdtemp(prefix=f"smart_rate_{uuid}_"))
        self.segment_videos_dir = self.temp_dir / "segment_videos"
        self.segment_videos_dir.mkdir(exist_ok=True)
        
        config.logger.info(f"智能调速初始化完成，临时目录: {self.temp_dir}")

    def _check_prerequisites(self) -> bool:
        """检查前置条件"""
        try:
            # 检查必要文件是否存在
            if not Path(self.novoice_mp4).exists():
                config.logger.error(f"视频文件不存在: {self.novoice_mp4}")
                return False
            
            if not Path(self.source_sub).exists():
                config.logger.error(f"源字幕文件不存在: {self.source_sub}")
                return False
            
            if not Path(self.target_sub).exists():
                config.logger.error(f"目标字幕文件不存在: {self.target_sub}")
                return False
            
            # 检查TTS队列
            if not self.queue_tts or len(self.queue_tts) == 0:
                config.logger.error("TTS队列为空")
                return False
            
            config.logger.info("前置条件检查通过")
            return True
            
        except Exception as e:
            config.logger.error(f"前置条件检查失败: {str(e)}")
            return False

    def _parse_subtitles(self, subtitle_file: str) -> List[Dict[str, Any]]:
        """
        解析字幕文件，提取时间轴信息
        
        Args:
            subtitle_file: 字幕文件路径
            
        Returns:
            字幕段落列表，每个段落包含时间轴信息
        """
        segments = []
        
        try:
            with open(subtitle_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 解析SRT格式
            pattern = r'(\d+)\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*\n(.*?)(?=\n\s*\n|\Z)'
            matches = re.findall(pattern, content, re.DOTALL)
            
            for match in matches:
                # 解析时间
                start_h, start_m, start_s, start_ms = map(int, match[1:5])
                end_h, end_m, end_s, end_ms = map(int, match[5:9])
                
                start_time = start_h * 3600 + start_m * 60 + start_s + start_ms / 1000
                end_time = end_h * 3600 + end_m * 60 + end_s + end_ms / 1000
                
                # 提取文本内容
                text = match[9].strip()
                
                segment = {
                    'index': int(match[0]),
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': end_time - start_time,
                    'text': text,
                    'audio_file': None,
                    'audio_duration': 0.0
                }
                
                segments.append(segment)
            
            config.logger.info(f"解析字幕文件成功，共 {len(segments)} 个段落")
            return segments
            
        except Exception as e:
            config.logger.error(f"解析字幕文件失败: {str(e)}")
            return []

    def _get_audio_duration(self, audio_file: str) -> float:
        """
        获取音频文件时长
        
        Args:
            audio_file: 音频文件路径
            
        Returns:
            音频时长（秒）
        """
        try:
            if not Path(audio_file).exists():
                return 0.0
            
            # 使用ffprobe获取音频时长
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', audio_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                duration = float(result.stdout.strip())
                return duration
            else:
                config.logger.warning(f"获取音频时长失败: {result.stderr}")
                return 0.0
                
        except Exception as e:
            config.logger.warning(f"获取音频时长失败: {str(e)}")
            return 0.0

    def _extract_video_segment(self, start_time: float, end_time: float, output_file: str) -> bool:
        """
        提取视频片段
        
        Args:
            start_time: 开始时间（秒）
            end_time: 结束时间（秒）
            output_file: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            duration = end_time - start_time
            
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.novoice_mp4,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c', 'copy',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(output_file).exists():
                config.logger.info(f"提取视频片段成功: {start_time:.2f}s - {end_time:.2f}s")
                return True
            else:
                config.logger.error(f"提取视频片段失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"提取视频片段失败: {str(e)}")
            return False

    def _adjust_video_speed(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """
        调整视频片段速度
        
        Args:
            input_file: 输入视频文件路径
            speed_ratio: 速度比例 (0.1-10.0)
            output_file: 输出视频文件路径
            
        Returns:
            是否成功
        """
        try:
            config.logger.info(f"调整视频速度: {speed_ratio:.3f}x")
            
            # FFmpeg的atempo过滤器限制在0.5-2.0之间
            # 如果超出范围，需要分段处理
            if speed_ratio < 0.5 or speed_ratio > 2.0:
                config.logger.info(f"速度比例 {speed_ratio:.3f} 超出FFmpeg atempo限制，使用分段处理")
                return self._adjust_video_speed_segmented(input_file, speed_ratio, output_file)
            
            # 构建FFmpeg命令
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-filter_complex', f'[0:v]setpts={1/speed_ratio:.6f}*PTS[v];[0:a]atempo={speed_ratio:.6f}[a]',
                '-map', '[v]',
                '-map', '[a]',
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-preset', 'fast',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(output_file).exists():
                config.logger.info(f"视频速度调整成功: {speed_ratio:.3f}x")
                return True
            else:
                config.logger.error(f"调整视频速度失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"调整视频速度失败: {str(e)}")
            return False
    
    def _adjust_video_speed_segmented(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """
        分段调整视频速度（处理超出FFmpeg限制的情况）
        
        Args:
            input_file: 输入视频文件路径
            speed_ratio: 速度比例
            output_file: 输出视频文件路径
            
        Returns:
            是否成功
        """
        try:
            config.logger.info(f"使用分段处理调整视频速度: {speed_ratio:.3f}x")
            
            # 对于超出限制的速度比例，使用分段处理
            if speed_ratio < 0.5:
                # 速度太慢，使用多次atempo
                # 例如：0.25 = 0.5 * 0.5
                segments = []
                remaining_ratio = speed_ratio
                
                while remaining_ratio < 0.5:
                    segments.append(0.5)
                    remaining_ratio /= 0.5
                
                if remaining_ratio > 0.5:
                    segments.append(remaining_ratio)
                
                config.logger.info(f"分段处理: {segments}")
                
                # 创建临时文件
                temp_dir = Path(tempfile.mkdtemp())
                current_input = input_file
                
                try:
                    for i, segment_ratio in enumerate(segments):
                        temp_output = temp_dir / f"segment_{i}.mp4"
                        
                        cmd = [
                            config.FFMPEG_BIN, '-y',
                            '-i', current_input,
                            '-filter_complex', f'[0:v]setpts={1/segment_ratio:.6f}*PTS[v];[0:a]atempo={segment_ratio:.6f}[a]',
                            '-map', '[v]',
                            '-map', '[a]',
                            '-c:v', 'libx264',
                            '-c:a', 'aac',
                            '-preset', 'fast',
                            str(temp_output)
                        ]
                        
                        result = subprocess.run(cmd, capture_output=True, text=True)
                        
                        if result.returncode == 0 and temp_output.exists():
                            current_input = str(temp_output)
                        else:
                            config.logger.error(f"分段处理失败: {result.stderr}")
                            return False
                    
                    # 复制最终结果
                    import shutil
                    shutil.copy2(current_input, output_file)
                    config.logger.info(f"分段处理完成: {speed_ratio:.3f}x")
                    return True
                    
                finally:
                    # 清理临时文件
                    shutil.rmtree(temp_dir, ignore_errors=True)
            
            elif speed_ratio > 2.0:
                # 速度太快，使用多次atempo
                # 例如：4.0 = 2.0 * 2.0
                segments = []
                remaining_ratio = speed_ratio
                
                while remaining_ratio > 2.0:
                    segments.append(2.0)
                    remaining_ratio /= 2.0
                
                if remaining_ratio > 1.0:
                    segments.append(remaining_ratio)
                
                config.logger.info(f"分段处理: {segments}")
                
                # 创建临时文件
                temp_dir = Path(tempfile.mkdtemp())
                current_input = input_file
                
                try:
                    for i, segment_ratio in enumerate(segments):
                        temp_output = temp_dir / f"segment_{i}.mp4"
                        
                        cmd = [
                            config.FFMPEG_BIN, '-y',
                            '-i', current_input,
                            '-filter_complex', f'[0:v]setpts={1/segment_ratio:.6f}*PTS[v];[0:a]atempo={segment_ratio:.6f}[a]',
                            '-map', '[v]',
                            '-map', '[a]',
                            '-c:v', 'libx264',
                            '-c:a', 'aac',
                            '-preset', 'fast',
                            str(temp_output)
                        ]
                        
                        result = subprocess.run(cmd, capture_output=True, text=True)
                        
                        if result.returncode == 0 and temp_output.exists():
                            current_input = str(temp_output)
                        else:
                            config.logger.error(f"分段处理失败: {result.stderr}")
                            return False
                    
                    # 复制最终结果
                    import shutil
                    shutil.copy2(current_input, output_file)
                    config.logger.info(f"分段处理完成: {speed_ratio:.3f}x")
                    return True
                    
                finally:
                    # 清理临时文件
                    shutil.rmtree(temp_dir, ignore_errors=True)
            
            return False
            
        except Exception as e:
            config.logger.error(f"分段调整视频速度失败: {str(e)}")
            return False

    def _create_silent_video(self, duration: float, output_file: str) -> bool:
        """
        创建静音视频片段
        
        Args:
            duration: 时长（秒）
            output_file: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi',
                '-i', f'color=black:size=1920x1080:duration={duration}',
                '-f', 'lavfi',
                '-i', f'anullsrc=channel_layout=stereo:sample_rate=44100:duration={duration}',
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-shortest',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(output_file).exists():
                config.logger.info(f"创建静音视频成功: {duration:.2f}秒")
                return True
            else:
                config.logger.error(f"创建静音视频失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"创建静音视频失败: {str(e)}")
            return False

    def _process_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理单个段落
        
        Args:
            segment: 段落信息
            segment_index: 段落索引
            
        Returns:
            处理后的段落信息
        """
        try:
            # 获取对应的TTS音频
            if segment_index < len(self.queue_tts):
                tts_item = self.queue_tts[segment_index]
                audio_file = tts_item.get('filename', '')
                audio_duration = tts_item.get('duration', 0.0)
                
                # 更新段落信息
                segment['audio_file'] = audio_file
                segment['audio_duration'] = audio_duration
                
                config.logger.info(f"段落 {segment_index + 1}: 原时长 {segment['duration']:.2f}s, 配音时长 {audio_duration:.2f}s")
                
                # 判断是否需要调速
                if audio_duration > segment['duration']:
                    # 配音时长大于原字幕时长，需要放慢视频
                    speed_ratio = segment['duration'] / audio_duration
                    
                    # 提取原视频片段
                    segment_video = str(self.segment_videos_dir / f"segment_{segment_index:03d}_original.mp4")
                    if self._extract_video_segment(segment['start_time'], segment['end_time'], segment_video):
                        # 调整视频速度
                        adjusted_video = str(self.segment_videos_dir / f"segment_{segment_index:03d}_adjusted.mp4")
                        if self._adjust_video_speed(segment_video, speed_ratio, adjusted_video):
                            segment['adjusted_video'] = adjusted_video
                            segment['speed_ratio'] = speed_ratio
                            segment['needs_adjustment'] = True
                            segment['final_duration'] = audio_duration  # 最终时长等于配音时长
                            config.logger.info(f"段落 {segment_index + 1}: 放慢视频 {speed_ratio:.3f}x，最终时长 {audio_duration:.2f}s")
                        else:
                            segment['needs_adjustment'] = False
                            segment['speed_ratio'] = 1.0
                            segment['final_duration'] = segment['duration']
                            config.logger.warning(f"段落 {segment_index + 1}: 调速失败，使用原视频")
                    else:
                        segment['needs_adjustment'] = False
                        segment['speed_ratio'] = 1.0
                        segment['final_duration'] = segment['duration']
                        config.logger.warning(f"段落 {segment_index + 1}: 提取视频片段失败")
                else:
                    # 配音时长小于等于原字幕时长，不需要调速
                    segment['needs_adjustment'] = False
                    segment['speed_ratio'] = 1.0
                    segment['final_duration'] = segment['duration']
                    config.logger.info(f"段落 {segment_index + 1}: 配音时长合适，无需调速")
                
            else:
                config.logger.warning(f"段落 {segment_index + 1}: 没有对应的TTS音频")
                segment['needs_adjustment'] = False
                segment['speed_ratio'] = 1.0
                segment['final_duration'] = segment['duration']
            
            return segment
            
        except Exception as e:
            config.logger.error(f"处理段落 {segment_index + 1} 失败: {str(e)}")
            segment['needs_adjustment'] = False
            segment['speed_ratio'] = 1.0
            segment['final_duration'] = segment['duration']
            return segment

    def _merge_segments_with_timeline(self, output_file: str) -> bool:
        """
        按时间轴合并所有段落为最终视频（简化版）
        
        Args:
            output_file: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            config.logger.info("开始按时间轴合并段落（简化版）...")
            
            # 创建临时输出文件，避免覆盖原文件
            temp_output = str(self.temp_dir / "timeline_merged_temp.mp4")
            
            # 获取原视频信息
            cmd_info = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', self.novoice_mp4
            ]
            
            result = subprocess.run(cmd_info, capture_output=True, text=True)
            if result.returncode == 0:
                original_duration = float(result.stdout.strip())
            else:
                original_duration = 300.0  # 默认5分钟
            
            config.logger.info(f"原视频时长: {original_duration:.2f}秒")
            
            # 简化方法：直接使用原视频，只调整需要调整的段落
            # 对于需要调整的段落，创建单独的调整文件
            adjusted_segments = []
            
            for i, segment in enumerate(self.processed_segments):
                if segment.get('needs_adjustment') and segment.get('adjusted_video'):
                    # 这个段落需要调整
                    adjusted_segments.append({
                        'index': i,
                        'start_time': segment['start_time'],
                        'end_time': segment['end_time'],
                        'adjusted_video': segment['adjusted_video'],
                        'original_duration': segment['duration'],
                        'final_duration': segment['final_duration']
                    })
                    config.logger.info(f"段落 {i+1} 需要调整: {segment['start_time']:.2f}s - {segment['start_time'] + segment['final_duration']:.2f}s")
            
            if not adjusted_segments:
                config.logger.info("没有需要调整的段落，直接复制原视频")
                import shutil
                shutil.copy2(self.novoice_mp4, temp_output)
                shutil.copy2(temp_output, output_file)
                return True
            
            # 如果有需要调整的段落，使用更简单的方法
            config.logger.info(f"共有 {len(adjusted_segments)} 个段落需要调整")
            
            # 使用concat方法，但先创建调整后的完整视频
            # 方法：创建一个新的视频，其中需要调整的段落被替换为调整后的版本
            
            # 构建简单的filter_complex
            filter_complex = []
            input_index = 0
            
            # 添加原视频作为主输入
            filter_complex.append(f"[{input_index}:v]format=yuv420p[main_video]")
            filter_complex.append(f"[{input_index}:a]aformat=sample_rates=44100:channel_layouts=stereo[main_audio]")
            input_index += 1
            
            # 为每个需要调整的段落添加输入
            for i, adj_seg in enumerate(adjusted_segments):
                filter_complex.append(f"[{input_index}:v]setpts=PTS+{adj_seg['start_time']}/TB[segment_v{i}]")
                filter_complex.append(f"[{input_index}:a]adelay={int(adj_seg['start_time']*1000)}|{int(adj_seg['start_time']*1000)}[segment_a{i}]")
                input_index += 1
            
            # 叠加所有调整后的段落
            current_video = "main_video"
            current_audio = "main_audio"
            
            for i, adj_seg in enumerate(adjusted_segments):
                end_time = adj_seg['start_time'] + adj_seg['final_duration']
                filter_complex.append(f"[{current_video}][segment_v{i}]overlay=0:0:enable='between(t,{adj_seg['start_time']},{end_time})'[overlay_v{i}]")
                filter_complex.append(f"[{current_audio}][segment_a{i}]amix=inputs=2:duration=longest[mix_a{i}]")
                current_video = f"overlay_v{i}"
                current_audio = f"mix_a{i}"
            
            # 构建完整的FFmpeg命令
            cmd = [config.FFMPEG_BIN, '-y']
            
            # 添加输入文件
            cmd.extend(['-i', self.novoice_mp4])  # 主视频
            
            # 添加调整后的段落视频文件
            for adj_seg in adjusted_segments:
                cmd.extend(['-i', adj_seg['adjusted_video']])
            
            # 添加filter_complex
            cmd.extend(['-filter_complex', ';'.join(filter_complex)])
            
            # 添加输出映射
            final_video_index = len(adjusted_segments) - 1
            final_audio_index = len(adjusted_segments) - 1
            
            cmd.extend([
                '-map', f'[overlay_v{final_video_index}]',
                '-map', f'[mix_a{final_audio_index}]',
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-preset', 'fast',
                temp_output  # 使用临时输出文件
            ])
            
            config.logger.info("执行简化的filter_complex命令...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(temp_output).exists():
                config.logger.info("按时间轴合并段落成功")
                # 将临时文件复制到目标位置
                import shutil
                shutil.copy2(temp_output, output_file)
                config.logger.info(f"文件已复制到目标位置: {output_file}")
                return True
            else:
                config.logger.error(f"按时间轴合并段落失败: {result.stderr}")
                # 如果复杂方法失败，回退到简单方法
                return self._merge_segments_simple(output_file)
                
        except Exception as e:
            config.logger.error(f"按时间轴合并段落失败: {str(e)}")
            # 回退到简单方法
            return self._merge_segments_simple(output_file)

    def _merge_segments_simple(self, output_file: str) -> bool:
        """
        简单的段落合并方法（回退方案）
        
        Args:
            output_file: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            config.logger.info("使用简单合并方法...")
            
            # 创建临时输出文件
            temp_output = str(self.temp_dir / "simple_merged_temp.mp4")
            
            # 创建文件列表
            file_list = self.temp_dir / "file_list.txt"
            
            with open(file_list, 'w', encoding='utf-8') as f:
                for i, segment in enumerate(self.processed_segments):
                    if segment.get('needs_adjustment') and segment.get('adjusted_video'):
                        # 使用调整后的视频
                        video_file = segment['adjusted_video']
                    else:
                        # 使用原视频片段
                        video_file = str(self.segment_videos_dir / f"segment_{i:03d}_original.mp4")
                        if not Path(video_file).exists():
                            # 提取原视频片段
                            if not self._extract_video_segment(segment['start_time'], segment['end_time'], video_file):
                                config.logger.error(f"提取原视频片段失败: 段落 {i + 1}")
                                return False
                    
                    f.write(f"file '{video_file}'\n")
            
            # 使用concat demuxer合并视频
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', str(file_list),
                '-c', 'copy',
                temp_output  # 使用临时输出文件
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(temp_output).exists():
                config.logger.info("简单合并段落成功")
                # 将临时文件复制到目标位置
                import shutil
                shutil.copy2(temp_output, output_file)
                config.logger.info(f"文件已复制到目标位置: {output_file}")
                return True
            else:
                config.logger.error(f"简单合并段落失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"简单合并段落失败: {str(e)}")
            return False

    def run(self) -> bool:
        """
        运行智能调速处理
        
        Returns:
            是否成功
        """
        try:
            config.logger.info("开始智能调速处理")
            
            # 检查前置条件
            if not self._check_prerequisites():
                return False
            
            # 解析字幕文件
            self.segments = self._parse_subtitles(self.source_sub)
            if not self.segments:
                config.logger.error("解析字幕文件失败")
                return False
            
            config.logger.info(f"共处理 {len(self.segments)} 个段落")
            
            # 处理每个段落
            self.processed_segments = []
            for i, segment in enumerate(self.segments):
                config.logger.info(f"处理段落 {i + 1}/{len(self.segments)}")
                processed_segment = self._process_segment(segment, i)
                self.processed_segments.append(processed_segment)
            
            # 统计调速情况
            adjusted_count = sum(1 for seg in self.processed_segments if seg.get('needs_adjustment'))
            config.logger.info(f"调速统计: 共 {len(self.processed_segments)} 个段落，其中 {adjusted_count} 个需要调速")
            
            # 按时间轴合并段落 - 使用临时输出文件
            temp_output_file = str(self.temp_dir / "final_output.mp4")
            if not self._merge_segments_with_timeline(temp_output_file):
                config.logger.error("合并段落失败")
                return False
            
            # 将结果复制到原文件位置
            import shutil
            shutil.copy2(temp_output_file, self.novoice_mp4)
            config.logger.info(f"智能调速结果已保存到: {self.novoice_mp4}")
            
            # 清理临时文件
            try:
                shutil.rmtree(self.temp_dir)
                config.logger.info("清理临时文件完成")
            except Exception as e:
                config.logger.warning(f"清理临时文件失败: {str(e)}")
            
            config.logger.info("智能调速处理完成")
            return True
            
        except Exception as e:
            config.logger.error(f"智能调速处理失败: {str(e)}")
            return False
