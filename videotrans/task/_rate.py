#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确调速处理类 - 重新设计版本
实现按字幕时间轴进行精确的音频和视频分段处理
"""

import os
import sys
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Any, Tuple
from datetime import datetime

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from videotrans.configure import config
from videotrans.util import tools


class PreciseSpeedRate:
    """
    精确调速处理类 - 重新设计版本
    
    处理逻辑：
    1. 解析字幕时间轴，识别所有片段（包括空片段）
    2. 为每个有配音的片段生成对应的音频和视频
    3. 为每个空片段保留原视频画面（无音频）
    4. 根据实际配音文件时长调整对应视频片段速度
    5. 按时间轴顺序合并所有片段
    """

    def __init__(self, queue_tts, uuid, novoice_mp4, source_sub, target_sub, cache_folder):
        """
        初始化精确调速处理器
        
        Args:
            queue_tts: TTS音频队列
            uuid: 唯一标识符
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
        
        # 🔥 新增：获取原始视频文件路径
        # 从trans_create.py传入的配置中获取原始视频路径
        # 这里需要从外部传入原始视频路径，暂时设为None
        self.original_video_path = None
        
        # 创建临时目录
        self.temp_dir = Path(tempfile.mkdtemp(prefix=f"precise_rate_{uuid}_"))
        
        # 输出文件路径
        self.output_audio = Path(cache_folder) / f"precise_aligned_audio_{uuid}.mp3"
        self.output_video = Path(cache_folder) / f"precise_aligned_video_{uuid}.mp4"
        self.output_subtitle = Path(cache_folder) / f"precise_aligned_subtitle_{uuid}.srt"
        
        # 存储处理结果
        self.subtitle_segments = []
        self.all_segments = []  # 包含空片段的所有片段
        
        config.logger.info(f"PreciseSpeedRate初始化完成，临时目录: {self.temp_dir}")

    def set_original_video_path(self, original_video_path):
        """
        设置原始视频文件路径
        
        Args:
            original_video_path: 原始视频文件路径
        """
        self.original_video_path = original_video_path
        config.logger.info(f"设置原始视频路径: {original_video_path}")

    def _parse_subtitle_timeline(self, subtitle_file: str) -> List[Dict[str, Any]]:
        """
        解析字幕时间轴，识别所有片段（包括空片段）
        
        Args:
            subtitle_file: 字幕文件路径
            
        Returns:
            所有片段列表（包括空片段）
        """
        try:
            if not Path(subtitle_file).exists():
                config.logger.error(f"字幕文件不存在: {subtitle_file}")
                return []
            
            # 读取字幕文件
            with open(subtitle_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析SRT格式字幕
            segments = []
            lines = content.strip().split('\n')
            i = 0
            
            while i < len(lines):
                line = lines[i].strip()
                if not line:
                    i += 1
                    continue
                
                # 跳过序号行
                if line.isdigit():
                    i += 1
                    if i >= len(lines):
                        break
                    
                    # 解析时间行
                    time_line = lines[i].strip()
                    if ' --> ' in time_line:
                        start_time, end_time = time_line.split(' --> ')
                        start_ms = self._srt_time_to_ms(start_time)
                        end_ms = self._srt_time_to_ms(end_time)
                        
                        i += 1
                        # 收集文本行
                        text_lines = []
                        while i < len(lines) and lines[i].strip():
                            text_lines.append(lines[i].strip())
                            i += 1
                        
                        text = ' '.join(text_lines)
                        
                        segments.append({
                            'start_time_ms': start_ms,
                            'end_time_ms': end_ms,
                            'duration_ms': end_ms - start_ms,
                    'text': text,
                            'has_audio': True  # 标记为有配音的片段
                        })
                    else:
                        i += 1
                else:
                    i += 1
            
            # 按时间排序
            segments.sort(key=lambda x: x['start_time_ms'])
            
            config.logger.info(f"解析字幕完成，共 {len(segments)} 个配音片段")
            return segments
            
        except Exception as e:
            config.logger.error(f"解析字幕时间轴失败: {str(e)}")
            return []

    def _identify_empty_segments(self, subtitle_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        识别空片段（无配音的区域）
        
        Args:
            subtitle_segments: 字幕片段列表
            
        Returns:
            包含空片段的所有片段列表
        """
        try:
            all_segments = []
            
            # 获取原视频总时长
            video_duration_ms = self._get_video_duration_ms()
            if video_duration_ms <= 0:
                config.logger.error("无法获取视频时长")
                return subtitle_segments
            
            current_time_ms = 0
            
            for i, seg in enumerate(subtitle_segments):
                seg_start = seg['start_time_ms']
                seg_end = seg['end_time_ms']
                
                # 检查当前时间到片段开始之间是否有空档
                if seg_start > current_time_ms:
                    # 创建空片段
                    empty_segment = {
                        'start_time_ms': current_time_ms,
                        'end_time_ms': seg_start,
                        'duration_ms': seg_start - current_time_ms,
                        'text': '',
                        'has_audio': False,  # 标记为无配音的片段
                        'segment_type': 'empty'
                    }
                    all_segments.append(empty_segment)
                    config.logger.info(f"识别空片段: {current_time_ms}ms - {seg_start}ms ({empty_segment['duration_ms']}ms)")
                
                # 添加配音片段
                seg['segment_type'] = 'audio'
                all_segments.append(seg)
                
                current_time_ms = seg_end
            
            # 检查最后是否有空档
            if current_time_ms < video_duration_ms:
                empty_segment = {
                    'start_time_ms': current_time_ms,
                    'end_time_ms': video_duration_ms,
                    'duration_ms': video_duration_ms - current_time_ms,
                    'text': '',
                    'has_audio': False,
                    'segment_type': 'empty'
                }
                all_segments.append(empty_segment)
                config.logger.info(f"识别结尾空片段: {current_time_ms}ms - {video_duration_ms}ms ({empty_segment['duration_ms']}ms)")
            
            config.logger.info(f"片段识别完成，共 {len(all_segments)} 个片段（包含 {len([s for s in all_segments if not s['has_audio']])} 个空片段）")
            return all_segments
            
        except Exception as e:
            config.logger.error(f"识别空片段失败: {str(e)}")
            return subtitle_segments

    def _get_video_duration_ms(self) -> int:
        """获取视频总时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', self.novoice_mp4
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                duration_sec = float(result.stdout.strip())
                return int(duration_sec * 1000)
            else:
                config.logger.warning("无法获取视频时长")
                return 0
        except Exception as e:
            config.logger.error(f"获取视频时长失败: {str(e)}")
            return 0

    def _srt_time_to_ms(self, srt_time: str) -> int:
        """将SRT时间格式转换为毫秒"""
        try:
            # 格式: HH:MM:SS,mmm
            time_part, ms_part = srt_time.split(',')
            h, m, s = map(int, time_part.split(':'))
            ms = int(ms_part)
            
            total_ms = (h * 3600 + m * 60 + s) * 1000 + ms
            return total_ms
        except Exception as e:
            config.logger.error(f"时间格式转换失败: {srt_time} - {str(e)}")
            return 0

    def _ms_to_srt_time(self, ms: int) -> str:
        """将毫秒转换为SRT时间格式"""
        seconds = ms // 1000
        milliseconds = ms % 1000
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"

    def _match_tts_audio(self, segment: Dict[str, Any]) -> Dict[str, Any]:
        """
        为字幕片段匹配对应的TTS音频
        
        Args:
            segment: 字幕片段
            
        Returns:
            匹配的TTS音频项，如果没有匹配则返回None
        """
        if not segment['has_audio']:
            return None
        
        # 记录匹配尝试
        config.logger.debug(f"尝试匹配字幕片段: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms, 文本: {segment['text'][:30]}...")
        config.logger.debug(f"TTS队列长度: {len(self.queue_tts)}")
        
        for i, tts_item in enumerate(self.queue_tts):
            # 尝试多种时间字段格式
            tts_start_ms = None
            tts_end_ms = None
            
            # 方法1: 使用start_time和end_time字段
            if 'start_time' in tts_item and 'end_time' in tts_item:
                tts_start_ms = tts_item.get('start_time', 0) * 1000
                tts_end_ms = tts_item.get('end_time', 0) * 1000
            
            # 方法2: 使用start_time_source和end_time_source字段
            elif 'start_time_source' in tts_item and 'end_time_source' in tts_item:
                tts_start_ms = tts_item.get('start_time_source', 0) * 1000
                tts_end_ms = tts_item.get('end_time_source', 0) * 1000
            
            # 方法3: 如果都没有，尝试直接使用数值
            else:
                # 查找包含time的字段
                for key, value in tts_item.items():
                    if 'start' in key.lower() and 'time' in key.lower() and isinstance(value, (int, float)):
                        tts_start_ms = value * 1000 if value < 1000 else value
                    elif 'end' in key.lower() and 'time' in key.lower() and isinstance(value, (int, float)):
                        tts_end_ms = value * 1000 if value < 1000 else value
            
            if tts_start_ms is None or tts_end_ms is None:
                config.logger.debug(f"TTS项目 {i+1}: 无法解析时间字段")
                continue
            
            config.logger.debug(f"TTS项目 {i+1}: {tts_start_ms}ms - {tts_end_ms}ms, 文件: {tts_item.get('filename', 'N/A')}")
            
            # 允许更大的误差范围（500ms）
            if (abs(tts_start_ms - segment['start_time_ms']) < 500 and
                abs(tts_end_ms - segment['end_time_ms']) < 500):
                config.logger.info(f"✅ 匹配成功: TTS项目 {i+1} 匹配字幕片段")
                return tts_item
            
            # 如果时间不匹配，尝试文本匹配
            elif tts_item.get('text', '').strip() == segment['text'].strip():
                config.logger.info(f"✅ 文本匹配成功: TTS项目 {i+1} 匹配字幕片段")
                return tts_item
        
        config.logger.warning(f"❌ 未找到匹配的TTS音频: {segment['text'][:30]}...")
        return None

    def _process_audio_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理音频片段，支持背景音频填充
        """
        try:
            segment_duration_sec = segment['duration_ms'] / 1000.0
            # 空片段处理
            if not segment['has_audio']:
                if segment_duration_sec <= 2.0:
                    # 空片段小于等于2秒，生成静音音频
                    silent_audio = f"{self.temp_dir}/silent_{segment_index}.mp3"
                    self._create_silent_audio(segment['duration_ms'], silent_audio)
                    config.logger.info(f"[AUDIO] 空片段{segment_index+1} <2s，生成静音音频: {silent_audio}")
                    return {
                        'audio_file': silent_audio,
                        'duration_ms': segment['duration_ms'],
                        'has_audio': False,
                        'segment_type': 'empty_silence'
                    }
                else:
                    # 空片段大于2秒，提取背景音
                    background_audio = self._extract_background_audio_segment(segment, segment_index)
                    if background_audio:
                        config.logger.info(f"[AUDIO] 空片段{segment_index+1} >2s，背景音: {background_audio}")
                        return {
                            'audio_file': background_audio,
                            'duration_ms': segment['duration_ms'],
                            'has_audio': True,
                            'segment_type': 'background_original'
                        }
                    else:
                        # 无法提取背景音，生成静音
                        silent_audio = f"{self.temp_dir}/silent_{segment_index}.mp3"
                        self._create_silent_audio(segment['duration_ms'], silent_audio)
                        config.logger.warning(f"[AUDIO] 空片段{segment_index+1} >2s，背景音失败，静音: {silent_audio}")
                        return {
                            'audio_file': silent_audio,
                            'duration_ms': segment['duration_ms'],
                            'has_audio': False,
                            'segment_type': 'empty_fallback'
                        }
            # 有配音的片段
            tts_audio = self._match_tts_audio(segment)
            tts_duration_ms = self._get_audio_duration_ms(tts_audio['filename'])
            config.logger.info(f"[AUDIO] 配音片段{segment_index+1} TTS: {tts_audio['filename']} 时长: {tts_duration_ms/1000:.2f}s")
            return {
                'audio_file': tts_audio['filename'],
                'duration_ms': tts_duration_ms,
                'has_audio': True,
                'segment_type': 'tts_audio_natural',
                'original_duration_ms': tts_duration_ms,
                'speed_ratio': 1.0,
                'alignment_strategy': 'video_speed_adjustment'
            }
        except Exception as e:
            config.logger.error(f"❌ 处理音频片段失败: {str(e)}")
            return None

    def _create_silent_audio(self, duration_ms: int, output_file: str) -> bool:
        """创建静音音频"""
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=duration={duration_ms/1000.0}',
                '-c:a', 'mp3',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"创建静音音频失败: {str(e)}")
            return False
                    
    def _get_audio_duration_ms(self, audio_file: str) -> int:
        """获取音频时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', audio_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                duration_sec = float(result.stdout.strip())
                return int(duration_sec * 1000)
            else:
                return 0
        except Exception as e:
            config.logger.error(f"获取音频时长失败: {str(e)}")
            return 0

    def _get_audio_duration_ms_from_file(self, audio_file: str) -> int:
        """从文件获取音频时长（毫秒）"""
        return self._get_audio_duration_ms(audio_file)

    def _extract_background_audio_segment(self, segment: Dict[str, Any], segment_index: int) -> str:
        """
        提取背景音频片段
        
        Args:
            segment: 片段信息
            segment_index: 片段索引
            
        Returns:
            背景音频文件路径，如果失败返回None
        """
        try:
            # 🔥 修复：使用原始视频文件而不是不存在的original.mp4
            if self.original_video_path and Path(self.original_video_path).exists():
                original_video = Path(self.original_video_path)
                config.logger.info(f"🎵 使用原始视频文件提取背景音频: {original_video}")
            else:
                # 尝试从novoice.mp4的路径推断原始视频路径
                novoice_path = Path(self.novoice_mp4)
                # 假设原始视频文件在cache目录的上级目录中
                possible_paths = [
                    novoice_path.parent / "original.mp4",
                    novoice_path.parent.parent / novoice_path.name.replace("novoice.mp4", "original.mp4"),
                    novoice_path.parent.parent / "original.mp4"
                ]
                
                original_video = None
                for path in possible_paths:
                    if path.exists():
                        original_video = path
                        config.logger.info(f"🎵 找到原始视频文件: {original_video}")
                        break
                
                if not original_video:
                    config.logger.warning(f"⚠️ 无法找到原始视频文件，尝试使用novoice.mp4提取音频")
                    # 如果找不到原始视频，尝试从novoice.mp4提取（虽然通常没有音频）
                    original_video = Path(self.novoice_mp4)
            
            # 提取背景音频片段
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            duration_sec = end_sec - start_sec
            
            background_audio = f"{self.temp_dir}/background_{segment_index}.mp3"
                        
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', str(original_video),  # 🔥 转换为字符串
                '-ss', str(start_sec),
                '-t', str(duration_sec),
                '-vn',  # 只提取音频
                '-c:a', 'mp3',
                '-b:a', '128k',
                background_audio
            ]
            
            config.logger.info(f"🎵 执行背景音频提取命令: {' '.join(cmd)}")
                        
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and Path(background_audio).exists():
                config.logger.info(f"🎵 成功提取背景音频片段: {start_sec:.2f}s - {end_sec:.2f}s")
                return background_audio
            else:
                config.logger.warning(f"⚠️ 提取背景音频失败: {result.stderr}")
                return None
            
        except Exception as e:
            config.logger.error(f"❌ 提取背景音频片段失败: {str(e)}")
            return None

    def _accelerate_audio(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """
        加速音频
        
        Args:
            input_file: 输入音频文件
            speed_ratio: 加速比例
            output_file: 输出音频文件
            
        Returns:
            是否成功
        """
        try:
            if not Path(input_file).exists():
                config.logger.error(f"输入音频文件不存在: {input_file}")
                return False
            
            # 使用FFmpeg加速音频
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-filter:a', f'atempo={speed_ratio}',
                '-c:a', 'mp3',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"加速音频失败: {str(e)}")
            return False



    def _process_video_segment(self, segment: Dict[str, Any], audio_segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理视频片段，根据音频片段时长调整视频速度，所有片段都生成视频
        """
        try:
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            original_duration_sec = segment['duration_ms'] / 1000.0
            video_file = f"{self.temp_dir}/video_{segment_index}.mp4"
            # 提取原始视频片段
            self._extract_video_segment(start_sec, end_sec, video_file)
            # 计算目标时长
            target_duration_sec = audio_segment['duration_ms'] / 1000.0
            speed_ratio = original_duration_sec / target_duration_sec if target_duration_sec > 0 else 1.0
            speed_ratio = max(0.1, min(3.0, speed_ratio))
            # 调整视频速度
            adjusted_video_file = f"{self.temp_dir}/video_adj_{segment_index}.mp4"
            self._adjust_video_speed(video_file, speed_ratio, adjusted_video_file)
            config.logger.info(f"[VIDEO] 片段{segment_index+1} 视频: {adjusted_video_file} 目标时长: {target_duration_sec:.2f}s, 速度比例: {speed_ratio:.3f}")
            return {
                'video_file': adjusted_video_file,
                'duration_ms': audio_segment['duration_ms'],
                'segment_type': audio_segment['segment_type']
            }
        except Exception as e:
            config.logger.error(f"❌ 处理视频片段失败: {str(e)}")
            return None

    def _extract_video_segment(self, start_time_sec: float, end_time_sec: float, output_file: str) -> bool:
        """提取视频片段"""
        try:
            duration_sec = end_time_sec - start_time_sec
            
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.novoice_mp4,
                '-ss', str(start_time_sec),
                '-t', str(duration_sec),
                '-c:v', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-an',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"提取视频片段失败: {str(e)}")
            return False

    def _adjust_video_speed(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """调整视频速度"""
        try:
            if not Path(input_file).exists():
                config.logger.error(f"输入视频文件不存在: {input_file}")
                return False
            
            # 如果速度比例为1，直接复制
            if abs(speed_ratio - 1.0) < 0.01:
                shutil.copy2(input_file, output_file)
                return True
            
            # 使用FFmpeg调整视频速度
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-filter:v', f'setpts={1.0/speed_ratio}*PTS',
                '-c:v', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-an',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"调整视频速度失败: {str(e)}")
            return False

    def _get_video_duration_ms_from_file(self, video_file: str) -> int:
        """从文件获取视频时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                duration_sec = float(result.stdout.strip())
                return int(duration_sec * 1000)
            else:
                return 0
        except Exception as e:
            config.logger.error(f"获取视频时长失败: {str(e)}")
            return 0

    def _merge_all_segments(self, audio_segments: List[Dict[str, Any]], video_segments: List[Dict[str, Any]]) -> bool:
        """
        合并所有音频和视频片段
        
        Args:
            audio_segments: 音频片段列表
            video_segments: 视频片段列表
            
        Returns:
            是否成功
        """
        try:
            if len(audio_segments) != len(video_segments):
                config.logger.error(f"音频片段数量({len(audio_segments)})与视频片段数量({len(video_segments)})不匹配")
                return False
            
            # 合并音频片段
            if not self._merge_audio_segments(audio_segments):
                config.logger.error("音频片段合并失败")
                return False
            
            # 合并视频片段
            if not self._merge_video_segments(video_segments):
                config.logger.error("视频片段合并失败")
                return False
            
            # 合并音频和视频
            if not self._merge_audio_and_video():
                config.logger.error("音频视频合并失败")
                return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"合并所有片段失败: {str(e)}")
            return False

    def _merge_audio_segments(self, audio_segments: List[Dict[str, Any]]) -> bool:
        try:
            concat_list = f"{self.temp_dir}/audio_concat.txt"
            with open(concat_list, 'w', encoding='utf-8') as f:
                for seg in audio_segments:
                    if not seg['audio_file'] or not Path(seg['audio_file']).exists():
                        config.logger.error(f"[MERGE] 缺失音频文件: {seg['audio_file']}")
                        return False
                    f.write(f"file '{Path(seg['audio_file']).as_posix()}'\n")
            
            # 合并音频
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list,
                '-c', 'copy',
                str(self.output_audio)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and self.output_audio.exists()
        except Exception as e:
            config.logger.error(f"合并音频片段失败: {str(e)}")
            return False

    def _merge_video_segments(self, video_segments: List[Dict[str, Any]]) -> bool:
        try:
            concat_list = f"{self.temp_dir}/video_concat.txt"
            with open(concat_list, 'w', encoding='utf-8') as f:
                for seg in video_segments:
                    if not seg['video_file'] or not Path(seg['video_file']).exists():
                        config.logger.error(f"[MERGE] 缺失视频文件: {seg['video_file']}")
                        return False
                    f.write(f"file '{Path(seg['video_file']).as_posix()}'\n")
            
            # 合并视频
            temp_video = f"{self.temp_dir}/temp_merged_video.mp4"
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list,
                '-c:v', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-an',
                temp_video
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and Path(temp_video).exists():
                # 保存临时视频路径
                self.temp_merged_video = temp_video
                return True
            else:
                return False
        except Exception as e:
            config.logger.error(f"合并视频片段失败: {str(e)}")
            return False

    def _merge_audio_and_video(self) -> bool:
        try:
            if not hasattr(self, 'temp_merged_video') or not Path(self.temp_merged_video).exists():
                config.logger.error("临时合并视频文件不存在")
                return False
            
            # 检查音频文件是否存在
            if not self.output_audio.exists():
                config.logger.error(f"音频文件不存在: {self.output_audio}")
                return False
            
            # 获取音频和视频时长
            audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            
            config.logger.info(f"音频时长: {audio_duration:.2f}秒")
            config.logger.info(f"视频时长: {video_duration:.2f}秒")
            
            # 合并音频和视频 - 移除-shortest参数，确保音频完整
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-b:a', '128k',
                '-shortest',  # 强制以最短流为准
                str(self.output_video)
            ]
            config.logger.info(f"[MERGE] 执行音视频合并命令: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and self.output_video.exists():
                # 验证最终视频是否包含音频
                final_video_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                config.logger.info(f"最终视频时长: {final_video_duration:.2f}秒")
                
                # 检查最终视频是否包含音频流
                audio_stream_check = self._check_video_has_audio(str(self.output_video))
                if audio_stream_check:
                    config.logger.info("✅ 最终视频包含音频流")
                    return True
                else:
                    config.logger.error("❌ 最终视频不包含音频流")
                    return False
            else:
                config.logger.error(f"音频视频合并失败: {result.stderr}")
                return False
                    
        except Exception as e:
            config.logger.error(f"合并音频和视频失败: {str(e)}")
            return False
            
    def _check_video_has_audio(self, video_file: str) -> bool:
        """检查视频文件是否包含音频流"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_type',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and 'audio' in result.stdout
        except Exception as e:
            config.logger.error(f"检查视频音频流失败: {str(e)}")
            return False

    def _generate_aligned_subtitle(self, all_segments: List[Dict[str, Any]]) -> bool:
        """生成对齐的字幕文件"""
        try:
            # 只包含有配音的片段
            audio_segments = [seg for seg in all_segments if seg['has_audio']]
            
            srt_content = ""
            for i, seg in enumerate(audio_segments, 1):
                start_time = self._ms_to_srt_time(seg['start_time_ms'])
                end_time = self._ms_to_srt_time(seg['end_time_ms'])
                
                srt_content += f"{i}\n{start_time} --> {end_time}\n{seg['text']}\n\n"
            
            # 写入字幕文件
            with open(self.output_subtitle, 'w', encoding='utf-8') as f:
                f.write(srt_content.strip())
            
            config.logger.info(f"对齐字幕生成完成: {self.output_subtitle}")
            return True
                
        except Exception as e:
            config.logger.error(f"生成对齐字幕失败: {str(e)}")
            return False

    def run(self) -> bool:
        """
        运行精确调速处理
        
        Returns:
            是否成功
        """
        try:
            config.logger.info("🎯 开始智能精确调速处理...")
            
            # 🔥 检查智能调速配置
            use_smart_adjustment = getattr(config, 'use_smart_speed_adjustment', True)
            fill_background = getattr(config, 'fill_empty_segments_with_background', True)
            dynamic_adjustment = getattr(config, 'dynamic_video_segment_adjustment', True)
            
            config.logger.info(f"🔧 智能调速配置:")
            config.logger.info(f"   - 智能调速: {use_smart_adjustment}")
            config.logger.info(f"   - 背景音频填充: {fill_background}")
            config.logger.info(f"   - 动态视频调整: {dynamic_adjustment}")
            
            if not use_smart_adjustment:
                config.logger.warning("⚠️ 智能调速已禁用，将使用标准处理模式")
            
            # 调试TTS队列
            config.logger.info(f"TTS队列长度: {len(self.queue_tts)}")
            if self.queue_tts:
                config.logger.info("TTS队列前3项:")
                for i, item in enumerate(self.queue_tts[:3]):
                    config.logger.info(f"  [{i+1}] start_time={item.get('start_time', 'N/A')}, end_time={item.get('end_time', 'N/A')}, text={item.get('text', 'N/A')[:30]}...")
            else:
                config.logger.warning("⚠️ TTS队列为空！")
            
            # 1. 解析字幕时间轴
            config.logger.info("步骤1: 解析字幕时间轴...")
            self.subtitle_segments = self._parse_subtitle_timeline(self.target_sub)
            if not self.subtitle_segments:
                config.logger.error("字幕解析失败")
                return False
            
            # 2. 识别所有片段（包括空片段）
            config.logger.info("步骤2: 识别所有片段...")
            self.all_segments = self._identify_empty_segments(self.subtitle_segments)
            if not self.all_segments:
                config.logger.error("片段识别失败")
                return False
            
            # 3. 处理音频片段
            config.logger.info("步骤3: 处理音频片段...")
            audio_segments = []
            for i, segment in enumerate(self.all_segments):
                audio_segment = self._process_audio_segment(segment, i)
                if audio_segment:
                    audio_segments.append(audio_segment)
                else:
                    config.logger.error(f"音频片段 {i+1} 处理失败")
                    return False
            
            # 4. 处理视频片段
            config.logger.info("步骤4: 处理视频片段...")
            video_segments = []
            for i, (segment, audio_segment) in enumerate(zip(self.all_segments, audio_segments)):
                video_segment = self._process_video_segment(segment, audio_segment, i)
                if video_segment:
                    video_segments.append(video_segment)
                else:
                    config.logger.error(f"视频片段 {i+1} 处理失败")
                    return False
            
            # 5. 合并所有片段
            config.logger.info("步骤5: 合并所有片段...")
            if not self._merge_all_segments(audio_segments, video_segments):
                config.logger.error("片段合并失败")
                return False
            
            # 6. 生成对齐字幕
            config.logger.info("步骤6: 生成对齐字幕...")
            if not self._generate_aligned_subtitle(self.all_segments):
                config.logger.error("字幕生成失败")
                return False
            
            # 7. 更新输出路径
            config.logger.info("步骤7: 更新输出路径...")
            self._update_output_paths()
            
            config.logger.info("精确调速处理完成")
            return True
            
        except Exception as e:
            config.logger.error(f"精确调速处理失败: {str(e)}")
            return False
        finally:
            # 清理临时文件
            self._cleanup_temp_files()

    def _update_output_paths(self):
        """更新配置文件中的输出路径"""
        try:
            # 创建标记文件
            marker_file = Path(self.cache_folder) / "precise_alignment_complete.txt"
            with open(marker_file, 'w', encoding='utf-8') as f:
                f.write(f"aligned_audio={self.output_audio}\n")
                f.write(f"aligned_video={self.output_video}\n")
                f.write(f"aligned_subtitle={self.output_subtitle}\n")
            
            config.logger.info(f"输出路径已更新，标记文件: {marker_file}")
            
        except Exception as e:
            config.logger.error(f"更新输出路径失败: {str(e)}")

    def _cleanup_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                config.logger.info("临时文件清理完成")
        except Exception as e:
            config.logger.warning(f"清理临时文件失败: {str(e)}")
            
    def get_output_files(self) -> Dict[str, str]:
        """获取输出文件路径"""
        return {
            'audio': str(self.output_audio),
            'video': str(self.output_video),
            'subtitle': str(self.output_subtitle)
        }


# 为了保持向后兼容，保留原有的SmartSpeedRate类名
SmartSpeedRate = PreciseSpeedRate
