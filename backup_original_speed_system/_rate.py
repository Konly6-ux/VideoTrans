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

# 🔥 修复：全局导入pydub
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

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
        """
        self.queue_tts = queue_tts
        self.uuid = uuid
        self.source_video = novoice_mp4
        self.source_sub = source_sub
        self.target_sub = target_sub
        self.cache_folder = cache_folder
        
        # 设置输出路径
        self.output_dir = Path(cache_folder) / "output"
        self.output_dir.mkdir(exist_ok=True)
        
        # 设置临时目录
        self.temp_dir = Path(cache_folder) / "temp_rate"
        self.temp_dir.mkdir(exist_ok=True)
        
        # 设置输出文件路径
        self.output_video = self.output_dir / f"{uuid}_output.mp4"
        self.output_audio = self.output_dir / f"{uuid}_output.mp3"
        self.output_subtitle = self.output_dir / f"{uuid}_output.srt"
        
        # 🔥 关键设置：配置TTS语速为0.823倍速（对标软件语速）
        self._setup_tts_speed_config()
        
        # 初始化片段列表
        self.subtitle_segments = []
        self.master_segments = []
        
        config.logger.info("🎯 精确调速处理器初始化完成")

    def _setup_tts_speed_config(self):
        """
        设置TTS语速配置为1.5倍速（测试版本）
        """
        try:
            # 1.5倍速对应 +50%的语速调整
            target_rate = '+50%'
            
            # 设置全局配置
            if hasattr(config, 'settings'):
                config.settings.update({
                    'voice_rate': target_rate,  # TTS语速设置
                    'audio_rate': 1.5,          # 音频倍率（测试1.5倍速）
                    'video_rate': 1.0,          # 视频倍率
                    'voice_silence': 100,       # 语句间隔100ms
                    'auto_align': True,         # 启用自动对齐
                    'use_smart_speed_adjustment': True,  # 启用智能调速
                    'fill_empty_segments_with_background': True,  # 启用背景音填充
                    'dynamic_video_segment_adjustment': True,  # 启用动态视频调整
                })
                config.logger.info(f"✅ TTS语速配置已设置: {target_rate} (1.5倍速)")
            else:
                config.logger.warning("⚠️ 全局配置对象不存在，TTS语速设置可能不生效")
            
            # 更新TTS队列中的语速设置
            if self.queue_tts:
                for item in self.queue_tts:
                    if isinstance(item, dict):
                        item['rate'] = target_rate
                        item['voice_rate'] = target_rate
                config.logger.info(f"✅ TTS队列语速已更新: {len(self.queue_tts)} 个片段")
            
        except Exception as e:
            config.logger.error(f"设置TTS语速配置失败: {str(e)}")

    def set_original_video_path(self, original_video_path):
        """
        设置原始视频文件路径（用于背景音提取）
        """
        self.original_video_path = original_video_path
        config.logger.info(f"✅ 原始视频路径已设置: {original_video_path}")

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
        识别空片段（无配音的区域），本次测试不插入任何静音间隔，直接进行调速和正常处理
        """
        try:
            all_segments = []
            video_duration_ms = self._get_video_duration_ms()
            if video_duration_ms <= 0:
                config.logger.error("无法获取视频时长")
                return subtitle_segments
            current_time_ms = 0
            for i, seg in enumerate(subtitle_segments):
                seg_start = seg['start_time_ms']
                seg_end = seg['end_time_ms']
                # 计算前一个片段结束到当前片段开始的间隔
                interval = seg_start - current_time_ms
                if interval > 0:
                    if interval > 1000:
                        # 间隔大于1秒，插入背景音片段
                        all_segments.append({
                            'segment_type': 'empty_background',
                            'start_time_ms': current_time_ms,
                            'end_time_ms': seg_start,
                            'duration_ms': interval,
                            'has_audio': False
                        })
                    # 跳过静音间隔插入（interval <= 1秒时不插入任何静音）
                # 插入当前字幕片段
                all_segments.append(seg)
                current_time_ms = seg_end
            # 结尾部分处理
            if current_time_ms < video_duration_ms:
                interval = video_duration_ms - current_time_ms
                if interval > 1000:
                    all_segments.append({
                        'segment_type': 'empty_background',
                        'start_time_ms': current_time_ms,
                        'end_time_ms': video_duration_ms,
                        'duration_ms': interval,
                        'has_audio': False
                    })
                # 跳过静音间隔插入
            return all_segments
        except Exception as e:
            config.logger.error(f"[ERROR] 识别空片段异常: {e}")
            return subtitle_segments

    def _get_video_duration_ms(self) -> int:
        """获取视频总时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', self.source_video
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
        处理音频片段，支持背景音频填充，并使用更安全的静音处理逻辑
        🔥 修复：确保背景音和静音间隔也被包含在智能调速的对比音频中
        """
        try:
            # --- START: 对有配音的片段，使用更安全的静音处理 ---
            if segment['has_audio']:
                tts_item = self._match_tts_audio(segment)
                if tts_item and 'filename' in tts_item:
                    audio_file = Path(tts_item['filename'])
                    if audio_file.is_file():
                        try:
                            from pydub import AudioSegment
                            from pydub.silence import detect_nonsilent

                            audio = AudioSegment.from_file(audio_file)
                            original_len = len(audio)
                            
                            # 🔥 更安全的静音检测和处理逻辑
                            final_audio, final_duration_ms = self._safe_process_audio_silence(audio, audio_file.name)
                            
                            # 使用新的文件名保存，避免覆盖原始缓存
                            processed_audio_file = self.temp_dir / f"processed_{audio_file.name}"
                            final_audio.export(processed_audio_file, format='mp3')
                            
                            config.logger.info(f"[AUDIO] 处理 {audio_file.name}: 原始 {original_len}ms -> 最终(含100ms) {final_duration_ms}ms")
                            
                            segment['audio_file'] = str(processed_audio_file)
                            segment['final_audio_duration_ms'] = final_duration_ms
                            
                        except Exception as e:
                            config.logger.error(f"[AUDIO] 处理音频 {audio_file.name} 时出错: {e}，使用原始音频")
                            segment['audio_file'] = tts_item['filename']
                            segment['final_audio_duration_ms'] = self._get_audio_duration_ms(tts_item['filename'])
                    else:
                        config.logger.error(f"[AUDIO] TTS音频文件不存在: {audio_file}")
                        return None
                else:
                    config.logger.error(f"[AUDIO] 无法为片段 {segment_index+1} 匹配到TTS音频")
                    return None
            # --- END: 音频处理 ---

            segment_duration_sec = segment['duration_ms'] / 1000.0
            # 🔥 修复：空片段处理逻辑，确保背景音和静音间隔也被包含在智能调速中
            if not segment['has_audio']:
                if segment_duration_sec <= 1.0:
                    # 空片段小于等于1秒，生成100ms静音音频片段作为间隔
                    silence_interval = 100  # 100ms
                    silent_audio = f"{self.temp_dir}/silent_{segment_index}.mp3"
                    self._create_silent_audio(silence_interval, silent_audio)
                    config.logger.info(f"[AUDIO] 空片段{segment_index+1} <=1s，插入100ms静音间隔: {silent_audio}")
                    return {
                        'audio_file': silent_audio,
                        'duration_ms': silence_interval,
                        'has_audio': False,
                        'segment_type': 'empty_silence_interval',
                        'final_audio_duration_ms': silence_interval,  # 🔥 关键：记录实际音频时长
                        'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
                    }
                else:
                    # 空片段大于1秒，提取背景音
                    background_audio = self._extract_background_audio_segment(segment, segment_index)
                    if background_audio:
                        config.logger.info(f"[AUDIO] 空片段{segment_index+1} >1s，背景音: {background_audio}")
                        return {
                            'audio_file': background_audio,
                            'duration_ms': segment['duration_ms'],
                            'has_audio': True,
                            'segment_type': 'background_original',
                            'final_audio_duration_ms': segment['duration_ms'],  # 🔥 关键：记录实际音频时长
                            'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
                        }
                    else:
                        # 无法提取背景音，生成静音
                        silent_audio = f"{self.temp_dir}/silent_{segment_index}.mp3"
                        self._create_silent_audio(segment['duration_ms'], silent_audio)
                        config.logger.warning(f"[AUDIO] 空片段{segment_index+1} >1s，背景音失败，静音: {silent_audio}")
                        return {
                            'audio_file': silent_audio,
                            'duration_ms': segment['duration_ms'],
                            'has_audio': False,
                            'segment_type': 'empty_fallback',
                            'final_audio_duration_ms': segment['duration_ms'],  # 🔥 关键：记录实际音频时长
                            'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
                        }
            # 有配音的片段
            tts_audio = self._match_tts_audio(segment)
            tts_duration_ms = self._get_audio_duration_ms(tts_audio['filename'])
            config.logger.info(f"[AUDIO] 配音片段{segment_index+1} TTS: {tts_audio['filename']} 时长: {tts_duration_ms/1000:.2f}s")
            return {
                'audio_file': segment.get('audio_file', tts_audio['filename']), # 使用处理后的文件
                'duration_ms': segment.get('final_audio_duration_ms', tts_duration_ms), # 使用处理后的时长
                'has_audio': True,
                'segment_type': 'tts_audio_natural',
                'original_duration_ms': tts_duration_ms,
                'speed_ratio': 1.2,
                'alignment_strategy': 'video_speed_adjustment',
                'final_audio_duration_ms': segment.get('final_audio_duration_ms', tts_duration_ms),  # 🔥 关键：记录实际音频时长
                'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
            }
        except Exception as e:
            config.logger.error(f"❌ 处理音频片段失败: {str(e)}")
            return None

    def _safe_process_audio_silence(self, audio: AudioSegment, filename: str) -> Tuple[AudioSegment, int]:
        """
        更安全的音频静音处理逻辑
        
        Args:
            audio: 原始音频
            filename: 文件名（用于日志）
            
        Returns:
            (处理后的音频, 最终时长毫秒)
        """
        try:
            original_len = len(audio)
            
            # 🔥 方法1: 使用更保守的静音检测参数
            nonsilent_ranges = detect_nonsilent(
                audio, 
                min_silence_len=150,  # 增加最小静音长度，避免误判
                silence_thresh=-35    # 提高静音阈值，更保守
            )
            
            if nonsilent_ranges:
                # 找到最后一个非静音区域的结束点
                end_of_speech = nonsilent_ranges[-1][1]
                
                # 🔥 安全检查：确保不会过度裁剪
                min_speech_duration = 500  # 最小语音时长500ms
                if end_of_speech < min_speech_duration:
                    config.logger.warning(f"[AUDIO] {filename}: 检测到的语音时长过短({end_of_speech}ms)，使用原始音频")
                    # 如果检测到的语音太短，可能是误判，使用原始音频
                    final_audio = audio + AudioSegment.silent(duration=100)
                    return final_audio, len(final_audio)
                
                # 🔥 保留更多尾部内容，避免误裁剪
                safety_margin = 200  # 保留200ms的安全边距
                safe_end = min(end_of_speech + safety_margin, original_len)
                
                # 裁剪音频
                trimmed_audio = audio[:safe_end]
                
                # 检查裁剪后的音频是否仍然有效
                if len(trimmed_audio) < min_speech_duration:
                    config.logger.warning(f"[AUDIO] {filename}: 裁剪后音频过短，使用原始音频")
                    final_audio = audio + AudioSegment.silent(duration=100)
                    return final_audio, len(final_audio)
                
                # 添加100ms静音
                final_audio = trimmed_audio + AudioSegment.silent(duration=100)
                
                config.logger.info(f"[AUDIO] {filename}: 安全裁剪完成 - 原始{original_len}ms -> 裁剪{len(trimmed_audio)}ms -> 最终{len(final_audio)}ms")
                return final_audio, len(final_audio)
            else:
                # 没有检测到非静音区域，可能是纯静音或检测失败
                config.logger.warning(f"[AUDIO] {filename}: 未检测到有效语音，使用原始音频")
                final_audio = audio + AudioSegment.silent(duration=100)
                return final_audio, len(final_audio)
                
        except Exception as e:
            config.logger.error(f"[AUDIO] {filename}: 静音处理失败: {e}，使用原始音频")
            # 出错时使用原始音频，确保不会丢失内容
            final_audio = audio + AudioSegment.silent(duration=100)
            return final_audio, len(final_audio)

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
        从原视频中提取指定时间段的背景音频
        """
        try:
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            duration_sec = segment['duration_ms'] / 1000.0
            
            # 🔥 优先使用原始视频文件提取背景音
            source_video = None
            if hasattr(self, 'original_video_path') and self.original_video_path and Path(self.original_video_path).exists():
                source_video = self.original_video_path
                config.logger.info(f"[BACKGROUND] 使用原始视频提取背景音: {source_video}")
            elif self.source_video and Path(self.source_video).exists():
                source_video = self.source_video
                config.logger.info(f"[BACKGROUND] 使用无声音视频提取背景音: {source_video}")
            else:
                config.logger.warning(f"[BACKGROUND] 无法找到视频文件，跳过背景音提取")
                return ""
            
            # 检查视频是否包含音频
            if not self._check_video_has_audio(source_video):
                config.logger.warning(f"[BACKGROUND] 视频文件不包含音频: {source_video}")
                return ""
            
            # 提取音频片段
            background_audio = f"{self.temp_dir}/background_{segment_index}.mp3"
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', source_video,
                '-ss', str(start_sec),
                '-t', str(duration_sec),
                '-vn',  # 不包含视频
                '-c:a', 'mp3',
                '-b:a', '128k',
                background_audio
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and Path(background_audio).exists():
                config.logger.info(f"[BACKGROUND] 片段{segment_index+1}: 提取背景音 {start_sec:.2f}s-{end_sec:.2f}s ({duration_sec:.2f}s)")
                return background_audio
            else:
                config.logger.warning(f"背景音提取失败: {result.stderr}")
                return ""
                
        except Exception as e:
            config.logger.error(f"提取背景音频失败: {str(e)}")
            return ""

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
        🔥 修复：确保背景音和静音间隔也被包含在智能调速的对比中
        """
        try:
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            original_duration_sec = segment['duration_ms'] / 1000.0
            video_file = f"{self.temp_dir}/video_{segment_index}.mp4"
            # 提取原始视频片段
            self._extract_video_segment(start_sec, end_sec, video_file)
            
            # 🔥 关键修复：使用处理后的音频时长作为视频调速的目标
            # 优先使用final_audio_duration_ms，如果没有则使用duration_ms
            target_duration_sec = audio_segment.get('final_audio_duration_ms', audio_segment['duration_ms']) / 1000.0
            
            # 🔥 新增：检查是否为调速目标片段
            is_speed_adjustment_target = audio_segment.get('is_speed_adjustment_target', False)
            
            if is_speed_adjustment_target:
                # 这是调速目标片段，进行智能调速
                speed_ratio = original_duration_sec / target_duration_sec if target_duration_sec > 0 else 1.0
                speed_ratio = max(0.1, min(3.0, speed_ratio))
                
                config.logger.info(f"[VIDEO] 调速目标片段{segment_index+1}: 原视频{original_duration_sec:.2f}s -> 音频{target_duration_sec:.2f}s -> 速度比例{speed_ratio:.3f}")
            else:
                # 非调速目标片段，保持原速
                speed_ratio = 1.0
                config.logger.info(f"[VIDEO] 非调速目标片段{segment_index+1}: 保持原速，音频时长{target_duration_sec:.2f}s")
            
            # 调整视频速度
            adjusted_video_file = f"{self.temp_dir}/video_adj_{segment_index}.mp4"
            self._adjust_video_speed(video_file, speed_ratio, adjusted_video_file)
            config.logger.info(f"[VIDEO] 片段{segment_index+1} 视频: {adjusted_video_file} 目标时长: {target_duration_sec:.2f}s, 速度比例: {speed_ratio:.3f}")
            return {
                'video_file': adjusted_video_file,
                'duration_ms': int(target_duration_sec * 1000),
                'segment_type': audio_segment['segment_type'],
                'is_speed_adjustment_target': is_speed_adjustment_target,  # 🔥 关键：传递调速标记
                'final_audio_duration_ms': audio_segment.get('final_audio_duration_ms', audio_segment['duration_ms'])  # 🔥 关键：传递实际音频时长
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
                '-i', self.source_video,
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
        合并所有音频和视频片段 - 使用严格对齐方法
        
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
            
            # 使用严格音视频合成
            if not self._merge_audio_and_video_strict():
                config.logger.error("严格音视频合成失败")
                return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"合并所有片段失败: {str(e)}")
            return False

    def _merge_audio_segments(self, audio_segments: List[Dict[str, Any]]) -> bool:
        """
        合并音频片段，确保背景音和静音间隔也被正确包含
        🔥 修复：添加详细的日志记录，确保所有音频片段都被正确处理
        """
        try:
            config.logger.info(f"[MERGE] 开始合并音频片段，共 {len(audio_segments)} 个片段")
            
            # 🔥 新增：记录每个音频片段的详细信息
            total_audio_duration_ms = 0
            for i, seg in enumerate(audio_segments):
                if seg['audio_file'] and Path(seg['audio_file']).exists():
                    actual_duration = self._get_audio_duration_ms_from_file(seg['audio_file'])
                    total_audio_duration_ms += actual_duration
                    config.logger.info(f"[MERGE] 音频片段{i+1}: {seg['segment_type']} - 文件: {Path(seg['audio_file']).name} - 时长: {actual_duration/1000:.2f}s")
                else:
                    config.logger.error(f"[MERGE] 音频片段{i+1}: 文件不存在或无效 - {seg.get('audio_file', 'None')}")
            
            config.logger.info(f"[MERGE] 总音频时长: {total_audio_duration_ms/1000:.2f}秒")
            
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
            if result.returncode == 0 and self.output_audio.exists():
                # 🔥 新增：验证合并后的音频时长
                final_audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio))
                config.logger.info(f"[MERGE] 音频合并成功，最终时长: {final_audio_duration/1000:.2f}秒")
                return True
            else:
                config.logger.error(f"[MERGE] 音频合并失败: {result.stderr}")
                return False
        except Exception as e:
            config.logger.error(f"合并音频片段失败: {str(e)}")
            return False

    def _merge_video_segments(self, video_segments: List[Dict[str, Any]]) -> bool:
        """
        合并视频片段，确保背景音和静音间隔对应的视频片段也被正确包含
        🔥 修复：添加详细的日志记录，确保所有视频片段都被正确处理
        """
        try:
            config.logger.info(f"[MERGE] 开始合并视频片段，共 {len(video_segments)} 个片段")
            
            # 🔥 新增：记录每个视频片段的详细信息
            total_video_duration_ms = 0
            for i, seg in enumerate(video_segments):
                if seg['video_file'] and Path(seg['video_file']).exists():
                    actual_duration = self._get_video_duration_ms_from_file(seg['video_file'])
                    total_video_duration_ms += actual_duration
                    speed_info = f"调速目标" if seg.get('is_speed_adjustment_target', False) else "保持原速"
                    config.logger.info(f"[MERGE] 视频片段{i+1}: {seg['segment_type']} - {speed_info} - 文件: {Path(seg['video_file']).name} - 时长: {actual_duration/1000:.2f}s")
                else:
                    config.logger.error(f"[MERGE] 视频片段{i+1}: 文件不存在或无效 - {seg.get('video_file', 'None')}")
            
            config.logger.info(f"[MERGE] 总视频时长: {total_video_duration_ms/1000:.2f}秒")
            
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
                # 🔥 新增：验证合并后的视频时长
                final_video_duration = self._get_video_duration_ms_from_file(temp_video)
                config.logger.info(f"[MERGE] 视频合并成功，最终时长: {final_video_duration/1000:.2f}秒")
                # 保存临时视频路径
                self.temp_merged_video = temp_video
                return True
            else:
                config.logger.error(f"[MERGE] 视频合并失败: {result.stderr}")
                return False
        except Exception as e:
            config.logger.error(f"合并视频片段失败: {str(e)}")
            return False

    def _merge_audio_and_video(self) -> bool:
        """
        合并音频和视频，确保长度匹配
        🔥 修复：添加详细的长度对比和调整逻辑
        """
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
            
            config.logger.info(f"[FINAL] 音频时长: {audio_duration:.2f}秒")
            config.logger.info(f"[FINAL] 视频时长: {video_duration:.2f}秒")
            config.logger.info(f"[FINAL] 时长差异: {abs(audio_duration - video_duration):.2f}秒")
            
            # 🔥 关键修复：移除-shortest参数，确保音频完整
            # 如果视频比音频短，延长视频；如果音频比视频短，延长音频
            if video_duration < audio_duration:
                # 视频需要延长
                config.logger.info(f"[FINAL] 视频时长({video_duration:.2f}s) < 音频时长({audio_duration:.2f}s)，将延长视频")
                extended_video = f"{self.temp_dir}/extended_video.mp4"
                self._extend_video_duration(self.temp_merged_video, audio_duration, extended_video)
                if Path(extended_video).exists():
                    self.temp_merged_video = extended_video
                    video_duration = audio_duration
                    config.logger.info(f"[FINAL] 视频延长成功，新时长: {video_duration:.2f}秒")
                else:
                    config.logger.warning("视频延长失败，使用原始视频")
            elif audio_duration < video_duration:
                # 音频需要延长（添加静音）
                config.logger.info(f"[FINAL] 音频时长({audio_duration:.2f}s) < 视频时长({video_duration:.2f}s)，将延长音频")
                extended_audio = f"{self.temp_dir}/extended_audio.mp3"
                self._extend_audio_duration(str(self.output_audio), video_duration, extended_audio)
                if Path(extended_audio).exists():
                    self.output_audio = Path(extended_audio)
                    audio_duration = video_duration
                    config.logger.info(f"[FINAL] 音频延长成功，新时长: {audio_duration:.2f}秒")
                else:
                    config.logger.warning("音频延长失败，使用原始音频")
            else:
                config.logger.info(f"[FINAL] 音频和视频时长匹配，无需调整")
            
            # 🔥 新增：最终长度验证
            final_audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            final_video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            final_diff = abs(final_audio_duration - final_video_duration)
            
            config.logger.info(f"[FINAL] 最终音频时长: {final_audio_duration:.2f}秒")
            config.logger.info(f"[FINAL] 最终视频时长: {final_video_duration:.2f}秒")
            config.logger.info(f"[FINAL] 最终时长差异: {final_diff:.2f}秒")
            
            if final_diff > 0.1:  # 如果差异大于0.1秒，发出警告
                config.logger.warning(f"[FINAL] ⚠️ 音频和视频时长仍有差异: {final_diff:.2f}秒")
            else:
                config.logger.info(f"[FINAL] ✅ 音频和视频时长匹配良好")
            
            # 最终合并音频和视频
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-strict', 'experimental',
                str(self.output_video)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and self.output_video.exists():
                # 🔥 新增：验证最终输出文件的时长
                final_output_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                config.logger.info(f"[FINAL] 最终输出视频时长: {final_output_duration:.2f}秒")
                config.logger.info(f"[FINAL] ✅ 音频和视频合并成功")
                return True
            else:
                config.logger.error(f"[FINAL] 音频和视频合并失败: {result.stderr}")
                return False
        except Exception as e:
            config.logger.error(f"合并音频和视频失败: {str(e)}")
            return False

    def _extend_video_duration(self, video_file: str, target_duration_sec: float, output_file: str) -> bool:
        """
        延长视频时长到指定时间（通过重复最后一帧）
        """
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', video_file,
                '-vf', f'tpad=stop_mode=clone:stop_duration={target_duration_sec}',
                '-c:v', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-an',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
            
        except Exception as e:
            config.logger.error(f"延长视频时长失败: {str(e)}")
            return False

    def _extend_audio_duration(self, audio_file: str, target_duration_sec: float, output_file: str) -> bool:
        """
        延长音频时长到指定时间（通过添加静音）
        """
        try:
            # 获取当前音频时长
            current_duration = self._get_audio_duration_ms_from_file(audio_file) / 1000.0
            if current_duration >= target_duration_sec:
                # 如果当前时长已经足够，直接复制
                import shutil
                shutil.copy2(audio_file, output_file)
                return True
            
            # 计算需要添加的静音时长
            silence_duration = target_duration_sec - current_duration
            
            # 创建静音音频
            silence_file = f"{self.temp_dir}/temp_silence_extend.mp3"
            self._create_silent_audio(int(silence_duration * 1000), silence_file)
            
            # 合并原音频和静音
            concat_list = f"{self.temp_dir}/extend_concat.txt"
            with open(concat_list, 'w', encoding='utf-8') as f:
                f.write(f"file '{Path(audio_file).as_posix()}'\n")
                f.write(f"file '{Path(silence_file).as_posix()}'\n")
            
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list,
                '-c', 'copy',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0 and Path(output_file).exists()
            
        except Exception as e:
            config.logger.error(f"延长音频时长失败: {str(e)}")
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
        运行精确调速处理 - 重构版本
        统一处理字幕时间轴、配音生成、间隔插入、背景音填充、视频调速
        """
        try:
            config.logger.info("🎯 开始智能精确调速处理（重构版本）...")
            
            # 1. 解析字幕时间轴，获取所有配音片段
            config.logger.info("步骤1: 解析字幕时间轴...")
            self.subtitle_segments = self._parse_subtitle_timeline(self.target_sub)
            if not self.subtitle_segments:
                config.logger.error("字幕解析失败")
                return False
            
            # 2. 生成统一的主时间轴片段队列（包含配音、静音、背景音）
            config.logger.info("步骤2: 生成主时间轴片段队列...")
            self.master_segments = self._generate_master_timeline()
            if not self.master_segments:
                config.logger.error("主时间轴生成失败")
                return False
            
            # 3. 处理所有音频片段（TTS生成、静音处理、背景音提取）
            config.logger.info("步骤3: 处理所有音频片段...")
            audio_segments = self._process_all_audio_segments()
            if not audio_segments:
                config.logger.error("音频片段处理失败")
                return False
            
            # 4. 处理所有视频片段（提取、调速）
            config.logger.info("步骤4: 处理所有视频片段...")
            video_segments = self._process_all_video_segments(audio_segments)
            if not video_segments:
                config.logger.error("视频片段处理失败")
                return False
            
            # 5. 合并所有片段
            config.logger.info("步骤5: 合并所有片段...")
            if not self._merge_all_segments(audio_segments, video_segments):
                config.logger.error("片段合并失败")
                return False
            
            # 6. 生成对齐字幕
            config.logger.info("步骤6: 生成对齐字幕...")
            if not self._generate_aligned_subtitle_from_master():
                config.logger.error("字幕生成失败")
                return False
            
            # 7. 更新输出路径
            config.logger.info("步骤7: 更新输出路径...")
            self._update_output_paths()
            
            config.logger.info("✅ 精确调速处理完成（重构版本）")
            return True
            
        except Exception as e:
            config.logger.error(f"精确调速处理失败: {str(e)}")
            return False
        finally:
            # 清理临时文件
            self._cleanup_temp_files()

    def _generate_master_timeline(self) -> List[Dict[str, Any]]:
        """
        生成严格一一对应的主时间轴片段队列，所有片段严格以字幕时间轴为锚点
        """
        try:
            master_segments = []
            video_duration_ms = self._get_video_duration_ms()
            current_time_ms = 0
            for i, subtitle_seg in enumerate(self.subtitle_segments):
                seg_start = subtitle_seg['start_time_ms']
                seg_end = subtitle_seg['end_time_ms']
                # 1. 检查前一个片段结束到当前片段开始的间隔
                interval = seg_start - current_time_ms
                if interval > 0:
                    if interval > 1000:
                        # 间隔大于1秒，插入背景音片段
                        background_segment = {
                            'start_time_ms': current_time_ms,
                            'end_time_ms': seg_start,
                            'duration_ms': interval,
                            'segment_type': 'background_audio',
                            'has_audio': True,
                            'text': '',
                            'subtitle_index': -1
                        }
                        master_segments.append(background_segment)
                        config.logger.info(f"[TIMELINE] 插入背景音片段: {current_time_ms}ms - {seg_start}ms ({interval}ms)")
                    else:
                        # 间隔小于等于1秒，插入100ms静音
                        silence_segment = {
                            'start_time_ms': current_time_ms,
                            'end_time_ms': current_time_ms + 100,
                            'duration_ms': 100,
                            'segment_type': 'silence_interval',
                            'has_audio': False,
                            'text': '',
                            'subtitle_index': -1
                        }
                        master_segments.append(silence_segment)
                        config.logger.info(f"[TIMELINE] 插入100ms静音: {current_time_ms}ms - {current_time_ms + 100}ms")
                        # 补足剩余间隔
                        if interval > 100:
                            current_time_ms += 100
                            continue
                # 2. 添加当前配音片段
                subtitle_seg['segment_type'] = 'tts_audio'
                subtitle_seg['subtitle_index'] = i
                subtitle_seg['duration_ms'] = seg_end - seg_start
                master_segments.append(subtitle_seg)
                config.logger.info(f"[TIMELINE] 插入配音片段: {seg_start}ms - {seg_end}ms ({seg_end - seg_start}ms)")
                current_time_ms = seg_end
            # 3. 检查结尾是否有空白
            if current_time_ms < video_duration_ms:
                interval = video_duration_ms - current_time_ms
                if interval > 1000:
                    background_segment = {
                        'start_time_ms': current_time_ms,
                        'end_time_ms': video_duration_ms,
                        'duration_ms': interval,
                        'segment_type': 'background_audio',
                        'has_audio': True,
                        'text': '',
                        'subtitle_index': -1
                    }
                    master_segments.append(background_segment)
                    config.logger.info(f"[TIMELINE] 结尾插入背景音: {current_time_ms}ms - {video_duration_ms}ms ({interval}ms)")
            config.logger.info(f"[TIMELINE] 主时间轴生成完成，共 {len(master_segments)} 个片段")
            return master_segments
        except Exception as e:
            config.logger.error(f"[TIMELINE] 生成主时间轴失败: {str(e)}")
            return []

    def _process_all_audio_segments(self) -> List[Dict[str, Any]]:
        """
        处理所有音频片段，严格保证每段时长与字幕时间轴一致，不足补静音，超出裁剪
        """
        try:
            audio_segments = []
            for i, segment in enumerate(self.master_segments):
                if segment['segment_type'] == 'tts_audio':
                    audio_segment = self._process_tts_audio_segment_strict(segment, i)
                elif segment['segment_type'] == 'silence_interval':
                    audio_segment = self._process_silence_segment(segment, i)
                elif segment['segment_type'] == 'background_audio':
                    audio_segment = self._process_background_audio_segment(segment, i)
                else:
                    config.logger.error(f"[AUDIO] 未知片段类型: {segment['segment_type']}")
                    return []
                if audio_segment:
                    audio_segments.append(audio_segment)
                else:
                    config.logger.error(f"[AUDIO] 音频片段 {i+1} 处理失败")
                    return []
            config.logger.info(f"[AUDIO] 音频片段处理完成，共 {len(audio_segments)} 个片段")
            return audio_segments
        except Exception as e:
            config.logger.error(f"[AUDIO] 处理音频片段失败: {str(e)}")
            return []

    def _process_tts_audio_segment_strict(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理TTS配音片段：精确设置尾部静音为100ms，确保音视频同步
        🔥 修复：添加is_speed_adjustment_target标记
        """
        try:
            tts_item = self._match_tts_audio(segment)
            if not tts_item or 'filename' not in tts_item:
                config.logger.error(f"[AUDIO] 无法匹配TTS音频: 片段{segment_index+1}")
                return None
            audio_file = Path(tts_item['filename'])
            if not audio_file.is_file():
                config.logger.error(f"[AUDIO] TTS音频文件不存在: {audio_file}")
                return None
            
            # 加载原始音频
            audio = AudioSegment.from_file(audio_file)
            original_len = len(audio)
            
            # 检测非静音区域，移除尾部多余静音
            from pydub.silence import detect_nonsilent
            nonsilent_ranges = detect_nonsilent(audio, min_silence_len=80, silence_thresh=-40)
            
            if nonsilent_ranges:
                # 找到最后一个非静音区域的结束点
                end_of_speech = nonsilent_ranges[-1][1]
                # 裁剪掉尾部静音
                trimmed_audio = audio[:end_of_speech]
                # 精确添加100ms静音
                final_audio = trimmed_audio + AudioSegment.silent(duration=100)
                final_duration_ms = len(final_audio)
                
                config.logger.info(f"[AUDIO] 配音片段{segment_index+1}: 原始{original_len}ms -> 裁剪后{len(trimmed_audio)}ms -> 最终(含100ms){final_duration_ms}ms")
            else:
                # 未检测到有效语音，保持原样
                final_audio = audio
                final_duration_ms = original_len
                config.logger.warning(f"[AUDIO] 配音片段{segment_index+1}: 未检测到有效语音，保持原始长度{final_duration_ms}ms")
            
            # 保存处理后的音频
            processed_audio_file = self.temp_dir / f"tts_processed_{segment_index}.mp3"
            final_audio.export(processed_audio_file, format='mp3')
            
            return {
                'audio_file': str(processed_audio_file),
                'duration_ms': final_duration_ms,  # 使用处理后的准确时长
                'segment_type': 'tts_audio',
                'has_audio': True,
                'start_time_ms': segment['start_time_ms'],
                'end_time_ms': segment['start_time_ms'] + final_duration_ms,  # 更新结束时间
                'text': segment['text'],
                'subtitle_index': segment['subtitle_index'],
                'final_audio_duration_ms': final_duration_ms,  # 关键：记录处理后的准确时长
                'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
            }
        except Exception as e:
            config.logger.error(f"[AUDIO] 处理TTS音频片段失败: {str(e)}")
            return None

    def _process_silence_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理静音间隔片段
        🔥 修复：添加is_speed_adjustment_target标记
        """
        try:
            silence_audio = f"{self.temp_dir}/silence_{segment_index}.mp3"
            self._create_silent_audio(100, silence_audio)
            
            return {
                'audio_file': silence_audio,
                'duration_ms': 100,
                'segment_type': 'silence_interval',
                'has_audio': False,
                'start_time_ms': segment['start_time_ms'],
                'end_time_ms': segment['end_time_ms'],
                'text': '',
                'subtitle_index': -1,
                'final_audio_duration_ms': 100,  # 🔥 关键：记录实际音频时长
                'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
            }
            
        except Exception as e:
            config.logger.error(f"处理静音片段失败: {str(e)}")
            return None

    def _process_background_audio_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理背景音片段
        🔥 修复：添加is_speed_adjustment_target标记
        """
        try:
            background_audio = self._extract_background_audio_segment(segment, segment_index)
            if background_audio:
                return {
                    'audio_file': background_audio,
                    'duration_ms': segment['duration_ms'],
                    'segment_type': 'background_audio',
                    'has_audio': True,
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms'],
                    'text': '',
                    'subtitle_index': -1,
                    'final_audio_duration_ms': segment['duration_ms'],  # 🔥 关键：记录实际音频时长
                    'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
                }
            else:
                # 背景音提取失败，生成静音
                silent_audio = f"{self.temp_dir}/background_silent_{segment_index}.mp3"
                self._create_silent_audio(segment['duration_ms'], silent_audio)
                config.logger.warning(f"[AUDIO] 背景音片段{segment_index+1}: 背景音提取失败，生成静音: {silent_audio}")
                return {
                    'audio_file': silent_audio,
                    'duration_ms': segment['duration_ms'],
                    'segment_type': 'background_fallback',
                    'has_audio': False,
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms'],
                    'text': '',
                    'subtitle_index': -1,
                    'final_audio_duration_ms': segment['duration_ms'],  # 🔥 关键：记录实际音频时长
                    'is_speed_adjustment_target': True  # 🔥 关键：标记为调速目标
                }
        except Exception as e:
            config.logger.error(f"处理背景音片段失败: {str(e)}")
            return None

    def _process_all_video_segments(self, audio_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        处理所有视频片段，严格保证每段时长与字幕时间轴一致
        """
        try:
            video_segments = []
            for i, (master_segment, audio_segment) in enumerate(zip(self.master_segments, audio_segments)):
                video_segment = self._process_single_video_segment_strict(master_segment, audio_segment, i)
                if video_segment:
                    video_segments.append(video_segment)
                else:
                    config.logger.error(f"[VIDEO] 视频片段 {i+1} 处理失败")
                    return []
            config.logger.info(f"[VIDEO] 视频片段处理完成，共 {len(video_segments)} 个片段")
            return video_segments
        except Exception as e:
            config.logger.error(f"[VIDEO] 处理视频片段失败: {str(e)}")
            return []

    def _process_single_video_segment_strict(self, master_segment: Dict[str, Any], audio_segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        处理单个视频片段：根据处理后的音频时长精确调整视频速度
        """
        try:
            start_sec = master_segment['start_time_ms'] / 1000.0
            end_sec = master_segment['end_time_ms'] / 1000.0
            original_duration_sec = (master_segment['end_time_ms'] - master_segment['start_time_ms']) / 1000.0
            
            # 🔥 关键：使用处理后的音频时长作为视频调速目标
            target_duration_sec = audio_segment.get('final_audio_duration_ms', audio_segment['duration_ms']) / 1000.0
            
            # 提取原始视频片段
            video_file = f"{self.temp_dir}/video_{segment_index}.mp4"
            if not self._extract_video_segment(start_sec, end_sec, video_file):
                return None
            
            # 计算调速比例
            speed_ratio = original_duration_sec / target_duration_sec if target_duration_sec > 0 else 1.0
            speed_ratio = max(0.1, min(3.0, speed_ratio))  # 限制调速范围
            
            # 调整视频速度
            adjusted_video_file = f"{self.temp_dir}/video_adj_{segment_index}.mp4"
            if not self._adjust_video_speed(video_file, speed_ratio, adjusted_video_file):
                return None
            
            # 验证调整后的视频时长
            actual_duration = self._get_video_duration_ms_from_file(adjusted_video_file) / 1000.0
            if abs(actual_duration - target_duration_sec) > 0.05:
                # 微调：裁剪或补齐
                if actual_duration > target_duration_sec:
                    # 裁剪
                    cmd = [
                        config.FFMPEG_BIN, '-y',
                        '-i', adjusted_video_file,
                        '-ss', '0',
                        '-t', str(target_duration_sec),
                        '-c:v', 'copy',
                        '-an',
                        adjusted_video_file
                    ]
                    subprocess.run(cmd, capture_output=True, text=True)
                    config.logger.info(f"[VIDEO] 视频片段{segment_index+1} 微调裁剪: {actual_duration}s -> {target_duration_sec}s")
                elif actual_duration < target_duration_sec:
                    # 补齐（重复最后一帧）
                    self._extend_video_duration(adjusted_video_file, target_duration_sec, adjusted_video_file)
                    config.logger.info(f"[VIDEO] 视频片段{segment_index+1} 微调补齐: {actual_duration}s -> {target_duration_sec}s")
            
            config.logger.info(f"[VIDEO] 视频片段{segment_index+1}: 原始{original_duration_sec:.2f}s -> 目标{target_duration_sec:.2f}s -> 速度{speed_ratio:.3f}x")
            
            return {
                'video_file': adjusted_video_file,
                'duration_ms': int(target_duration_sec * 1000),
                'segment_type': audio_segment['segment_type'],
                'start_time_ms': master_segment['start_time_ms'],
                'end_time_ms': master_segment['start_time_ms'] + int(target_duration_sec * 1000)
            }
        except Exception as e:
            config.logger.error(f"[VIDEO] 处理单个视频片段失败: {str(e)}")
            return None

    def _merge_audio_and_video_strict(self) -> bool:
        """
        严格的音视频合成：确保时长完全一致，禁止拉长，只允许微小裁剪
        """
        try:
            if not hasattr(self, 'temp_merged_video') or not Path(self.temp_merged_video).exists():
                config.logger.error("临时合并视频文件不存在")
                return False
            if not self.output_audio.exists():
                config.logger.error(f"音频文件不存在: {self.output_audio}")
                return False
            # 获取音频和视频时长
            audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            config.logger.info(f"[MERGE] 合成前检查 - 音频: {audio_duration:.2f}秒, 视频: {video_duration:.2f}秒")
            # 只允许微小误差（<0.05秒），否则裁剪
            if abs(audio_duration - video_duration) > 0.05:
                if audio_duration > video_duration:
                    # 裁剪音频
                    trimmed_audio = f"{self.temp_dir}/trimmed_audio.mp3"
                    cmd = [
                        config.FFMPEG_BIN, '-y',
                        '-i', str(self.output_audio),
                        '-ss', '0',
                        '-t', str(video_duration),
                        '-c:a', 'mp3',
                        '-b:a', '128k',
                        trimmed_audio
                    ]
                    subprocess.run(cmd, capture_output=True, text=True)
                    self.output_audio = Path(trimmed_audio)
                    config.logger.info(f"[MERGE] 裁剪音频: {audio_duration:.2f}s -> {video_duration:.2f}s")
                else:
                    # 裁剪视频
                    trimmed_video = f"{self.temp_dir}/trimmed_video.mp4"
                    cmd = [
                        config.FFMPEG_BIN, '-y',
                        '-i', self.temp_merged_video,
                        '-ss', '0',
                        '-t', str(audio_duration),
                        '-c:v', 'copy',
                        '-an',
                        trimmed_video
                    ]
                    subprocess.run(cmd, capture_output=True, text=True)
                    self.temp_merged_video = trimmed_video
                    config.logger.info(f"[MERGE] 裁剪视频: {video_duration:.2f}s -> {audio_duration:.2f}s")
            # 合成最终音视频
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-b:a', '128k',
                str(self.output_video)
            ]
            config.logger.info(f"[MERGE] 执行严格音视频合成: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and self.output_video.exists():
                final_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                config.logger.info(f"✅ 严格音视频合成完成，最终时长: {final_duration:.2f}秒")
                return True
            else:
                config.logger.error(f"严格音视频合成失败: {result.stderr}")
                return False
        except Exception as e:
            config.logger.error(f"严格音视频合成失败: {str(e)}")
            return False

    def _generate_aligned_subtitle_from_master(self) -> bool:
        """
        从主时间轴生成对齐字幕：只包含配音片段
        """
        try:
            # 只包含配音片段
            tts_segments = [seg for seg in self.master_segments if seg['segment_type'] == 'tts_audio']
            
            srt_content = ""
            for i, seg in enumerate(tts_segments, 1):
                start_time = self._ms_to_srt_time(seg['start_time_ms'])
                end_time = self._ms_to_srt_time(seg['end_time_ms'])
                
                srt_content += f"{i}\n{start_time} --> {end_time}\n{seg['text']}\n\n"
            
            # 写入字幕文件
            with open(self.output_subtitle, 'w', encoding='utf-8') as f:
                f.write(srt_content.strip())
            
            config.logger.info(f"✅ 对齐字幕生成完成: {self.output_subtitle}")
            return True
                
        except Exception as e:
            config.logger.error(f"生成对齐字幕失败: {str(e)}")
            return False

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
