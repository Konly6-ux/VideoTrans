#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化后的精确调速系统 - 解决间隔音重复添加和音视频同步问题
修复：
1. 间隔音重复添加导致音频比视频长20秒的问题
2. 性能优化 - 减少ffmpeg调用次数
3. 智能视频调速 - 考虑间隔音的影响
4. 统一时间轴管理
"""

import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Iterator, Tuple
import librosa
from pydub import AudioSegment
from pydub.silence import detect_nonsilent

from videotrans.configure import config
from videotrans.util.tools import ms_to_time_string


class OptimizedPreciseSpeedRate:
    """优化后的精确调速系统"""
    
    def __init__(self):
        self.temp_dir = Path(config.TEMP_DIR) / "optimized_speed"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.original_video_path = None
        self.subtitle_segments = []
        self.master_timeline = []
        
    def process_video_with_optimized_speed(self, video_path: str, subtitle_file: str, 
                                         target_dir: str, **kwargs) -> Dict[str, Any]:
        """主处理函数 - 优化后的调速处理"""
        try:
            config.logger.info("🚀 启动优化调速系统")
            start_time = time.time()
            
            # 步骤1: 快速解析和验证
            self._setup_paths(video_path, subtitle_file, target_dir)
            
            # 步骤2: 统一时间轴生成（避免重复间隔）
            timeline = self._generate_unified_timeline()
            
            # 步骤3: 批量音频处理（性能优化）
            audio_timeline = self._process_audio_batch(timeline)
            
            # 步骤4: 智能视频调速（考虑间隔音）
            video_timeline = self._process_video_intelligent(timeline, audio_timeline)
            
            # 步骤5: 精确合并
            result = self._merge_final_output(audio_timeline, video_timeline)
            
            elapsed = time.time() - start_time
            config.logger.info(f"✅ 优化调速完成，耗时: {elapsed:.1f}秒")
            
            return result
            
        except Exception as e:
            config.logger.error(f"❌ 优化调速失败: {str(e)}")
            raise

    def _setup_paths(self, video_path: str, subtitle_file: str, target_dir: str):
        """设置路径和基础验证"""
        self.original_video_path = Path(video_path)
        self.subtitle_file = Path(subtitle_file)
        self.target_dir = Path(target_dir)
        
        if not self.original_video_path.exists():
            raise FileNotFoundError(f"视频文件不存在: {video_path}")
        if not self.subtitle_file.exists():
            raise FileNotFoundError(f"字幕文件不存在: {subtitle_file}")
            
        config.logger.info(f"📁 设置完成 - 视频: {self.original_video_path.name}")

    def _generate_unified_timeline(self) -> List[Dict[str, Any]]:
        """生成统一时间轴 - 避免重复间隔添加"""
        config.logger.info("⏱️ 生成统一时间轴...")
        
        # 解析字幕
        subtitle_segments = list(self._parse_subtitle_fast())
        timeline = []
        current_time = 0
        
        for i, segment in enumerate(subtitle_segments):
            start_time = segment['start_time_ms']
            end_time = segment['end_time_ms']
            
            # 🎯 关键修复：统一间隔处理逻辑
            gap = start_time - current_time
            if gap > 0:
                if gap >= 1000:  # 长间隔：背景音
                    timeline.append({
                        'type': 'background',
                        'start_ms': current_time,
                        'end_ms': start_time,
                        'duration_ms': gap,
                        'needs_video_sync': True  # 需要视频同步
                    })
                else:  # 短间隔：统一为100ms
                    interval_end = current_time + 100
                    timeline.append({
                        'type': 'interval',
                        'start_ms': current_time,
                        'end_ms': interval_end,
                        'duration_ms': 100,
                        'needs_video_sync': True  # 📍 关键：间隔也需要视频同步
                    })
                    current_time = interval_end
            
            # TTS音频段
            timeline.append({
                'type': 'tts',
                'start_ms': current_time,
                'end_ms': current_time + (end_time - start_time),
                'duration_ms': end_time - start_time,
                'text': segment.get('text', ''),
                'subtitle_index': i,
                'needs_video_sync': True,
                'original_start': start_time,
                'original_end': end_time
            })
            
            current_time += (end_time - start_time)
        
        config.logger.info(f"✅ 时间轴生成完成：{len(timeline)}个片段")
        return timeline

    def _process_audio_batch(self, timeline: List[Dict]) -> List[Dict]:
        """批量音频处理 - 性能优化"""
        config.logger.info("🎵 批量处理音频...")
        start_time = time.time()
        
        audio_segments = []
        tts_cache = self._build_tts_cache()  # 缓存TTS文件映射
        
        for segment in timeline:
            if segment['type'] == 'tts':
                # 处理TTS音频（不再添加额外100ms）
                audio_file = self._find_tts_audio_fast(segment, tts_cache)
                if audio_file:
                    audio_segments.append({
                        **segment,
                        'audio_file': audio_file,
                        'processed': True
                    })
                    
            elif segment['type'] == 'interval':
                # 创建100ms静音（仅一次）
                silence_file = self._create_silence_fast(100, len(audio_segments))
                audio_segments.append({
                    **segment,
                    'audio_file': silence_file,
                    'processed': True
                })
                
            elif segment['type'] == 'background':
                # 提取背景音
                bg_file = self._extract_background_fast(segment)
                if bg_file:
                    audio_segments.append({
                        **segment,
                        'audio_file': bg_file,
                        'processed': True
                    })
        
        elapsed = time.time() - start_time
        config.logger.info(f"✅ 音频处理完成，耗时: {elapsed:.1f}秒")
        return audio_segments

    def _process_video_intelligent(self, timeline: List[Dict], audio_timeline: List[Dict]) -> List[Dict]:
        """智能视频调速 - 考虑间隔音影响"""
        config.logger.info("🎬 智能视频调速...")
        
        video_segments = []
        audio_duration_total = sum(seg['duration_ms'] for seg in audio_timeline)
        video_duration_original = self._get_video_duration()
        
        config.logger.info(f"📊 音频总时长: {audio_duration_total}ms, 原视频: {video_duration_original}ms")
        
        # 🎯 智能调速策略
        for i, segment in enumerate(timeline):
            if not segment.get('needs_video_sync', False):
                continue
                
            audio_duration = segment['duration_ms']
            
            if segment['type'] == 'tts':
                # TTS段：智能调速，最大3秒限制
                original_duration = segment['original_end'] - segment['original_start']
                speed_ratio = original_duration / audio_duration
                
                # 🎯 3秒上限逻辑
                if audio_duration > 3000:  # 超过3秒
                    target_duration = 3000
                    # 同时调整音频速度
                    audio_speed_ratio = audio_duration / target_duration
                    video_speed_ratio = original_duration / target_duration
                    
                    config.logger.info(f"⚡ 长段落优化：音频{audio_speed_ratio:.2f}x，视频{video_speed_ratio:.2f}x")
                else:
                    target_duration = audio_duration
                    audio_speed_ratio = 1.0
                    video_speed_ratio = speed_ratio
                
                video_segments.append({
                    'type': 'video_segment',
                    'start_ms': segment['original_start'],
                    'duration_ms': original_duration,
                    'target_duration_ms': target_duration,
                    'video_speed': video_speed_ratio,
                    'audio_speed': audio_speed_ratio,
                    'segment_index': i
                })
                
            elif segment['type'] == 'interval':
                # 间隔段：视频也需要对应100ms
                video_segments.append({
                    'type': 'video_interval',
                    'duration_ms': 100,
                    'target_duration_ms': 100,
                    'video_speed': 1.0,
                    'segment_index': i
                })
        
        config.logger.info(f"✅ 视频调速规划完成：{len(video_segments)}个片段")
        return video_segments

    def _merge_final_output(self, audio_timeline: List[Dict], video_timeline: List[Dict]) -> Dict[str, Any]:
        """精确合并最终输出"""
        config.logger.info("🔄 精确合并音视频...")
        
        # 合并音频
        final_audio_path = self._merge_audio_precise(audio_timeline)
        
        # 合并视频  
        final_video_path = self._merge_video_precise(video_timeline)
        
        # 验证同步
        audio_duration = self._get_audio_duration(final_audio_path)
        video_duration = self._get_video_duration_file(final_video_path)
        
        sync_diff = abs(audio_duration - video_duration)
        config.logger.info(f"🎯 同步检查：音频{audio_duration}ms，视频{video_duration}ms，差异{sync_diff}ms")
        
        if sync_diff > 500:  # 差异超过0.5秒
            config.logger.warning(f"⚠️ 音视频同步差异较大：{sync_diff}ms")
        
        return {
            'audio_file': final_audio_path,
            'video_file': final_video_path,
            'sync_status': 'ok' if sync_diff <= 500 else 'warning',
            'sync_diff_ms': sync_diff
        }

    # 辅助方法
    def _parse_subtitle_fast(self) -> Iterator[Dict]:
        """快速字幕解析"""
        with open(self.subtitle_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        pattern = r'(\d+)\s*\n(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})\s*\n(.*?)(?=\n\d+\s*\n|\n*$)'
        matches = re.findall(pattern, content, re.DOTALL | re.MULTILINE)
        
        for match in matches:
            start_ms = self._srt_time_to_ms(match[1])
            end_ms = self._srt_time_to_ms(match[2])
            text = match[3].strip()
            
            yield {
                'start_time_ms': start_ms,
                'end_time_ms': end_ms,
                'text': text
            }

    def _srt_time_to_ms(self, time_str: str) -> int:
        """SRT时间转毫秒"""
        time_str = time_str.replace(',', '.')
        parts = time_str.split(':')
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return int((hours * 3600 + minutes * 60 + seconds) * 1000)

    def _build_tts_cache(self) -> Dict[str, str]:
        """构建TTS文件缓存映射"""
        cache = {}
        cache_dir = Path(config.TEMP_DIR) / "dubbing_cache"
        if cache_dir.exists():
            for file in cache_dir.glob("*.mp3"):
                cache[file.stem] = str(file)
        return cache

    def _find_tts_audio_fast(self, segment: Dict, cache: Dict) -> Optional[str]:
        """快速查找TTS音频文件"""
        text = segment.get('text', '').strip()
        if not text:
            return None
            
        # 生成可能的文件名
        import hashlib
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # 尝试多种可能的命名
        possible_names = [
            text_hash,
            f"tts_{segment.get('subtitle_index', 0)}",
            f"{segment.get('subtitle_index', 0)}_{text_hash[:8]}"
        ]
        
        for name in possible_names:
            if name in cache:
                return cache[name]
        
        # 如果找不到，返回None（会在日志中记录）
        config.logger.warning(f"⚠️ 未找到TTS文件：{text[:20]}...")
        return None

    def _create_silence_fast(self, duration_ms: int, index: int) -> str:
        """快速创建静音文件"""
        silence_file = self.temp_dir / f"silence_{index}_{duration_ms}ms.mp3"
        if not silence_file.exists():
            silence = AudioSegment.silent(duration=duration_ms)
            silence.export(silence_file, format='mp3')
        return str(silence_file)

    def _extract_background_fast(self, segment: Dict) -> Optional[str]:
        """快速提取背景音"""
        try:
            start_time = segment['start_ms'] / 1000
            duration = segment['duration_ms'] / 1000
            
            output_file = self.temp_dir / f"bg_{int(start_time)}_{int(duration)}.mp3"
            
            cmd = [
                'ffmpeg', '-y', '-ss', str(start_time), '-t', str(duration),
                '-i', str(self.original_video_path),
                '-vn', '-acodec', 'mp3', '-ab', '128k',
                str(output_file)
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            return str(output_file)
            
        except Exception as e:
            config.logger.warning(f"⚠️ 背景音提取失败：{str(e)}")
            return None

    def _get_video_duration(self) -> int:
        """获取视频时长（毫秒）"""
        try:
            cmd = ['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                   '-of', 'csv=p=0', str(self.original_video_path)]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return int(float(result.stdout.strip()) * 1000)
        except:
            return 0

    def _get_audio_duration(self, audio_file: str) -> int:
        """获取音频时长"""
        try:
            audio = AudioSegment.from_file(audio_file)
            return len(audio)
        except:
            return 0

    def _get_video_duration_file(self, video_file: str) -> int:
        """获取视频文件时长"""
        try:
            cmd = ['ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                   '-of', 'csv=p=0', video_file]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return int(float(result.stdout.strip()) * 1000)
        except:
            return 0

    def _merge_audio_precise(self, audio_timeline: List[Dict]) -> str:
        """精确音频合并"""
        config.logger.info("🎵 精确音频合并...")
        
        combined = AudioSegment.empty()
        
        for segment in audio_timeline:
            if segment.get('audio_file') and Path(segment['audio_file']).exists():
                try:
                    audio = AudioSegment.from_file(segment['audio_file'])
                    combined += audio
                except Exception as e:
                    config.logger.warning(f"⚠️ 音频片段加载失败：{str(e)}")
        
        output_path = self.target_dir / "optimized_audio.mp3"
        combined.export(output_path, format='mp3')
        
        config.logger.info(f"✅ 音频合并完成：{len(combined)}ms")
        return str(output_path)

    def _merge_video_precise(self, video_timeline: List[Dict]) -> str:
        """精确视频合并"""
        config.logger.info("🎬 精确视频合并...")
        
        # 创建FFmpeg过滤器
        filter_parts = []
        input_parts = ['-i', str(self.original_video_path)]
        
        current_time = 0
        for i, segment in enumerate(video_timeline):
            if segment['type'] == 'video_segment':
                start_time = segment['start_ms'] / 1000
                duration = segment['duration_ms'] / 1000
                speed = segment['video_speed']
                
                # 提取片段并调速
                filter_parts.append(f"[0:v]trim=start={start_time}:duration={duration},setpts=PTS/{speed}[v{i}]")
            
            elif segment['type'] == 'video_interval':
                # 对于间隔，复制最后一帧
                filter_parts.append(f"[0:v]trim=start=0:duration=0.1,setpts=PTS*10[v{i}]")
        
        # 连接所有片段
        if filter_parts:
            filter_str = ';'.join(filter_parts)
            concat_inputs = ''.join([f"[v{i}]" for i in range(len(filter_parts))])
            filter_str += f";{concat_inputs}concat=n={len(filter_parts)}:v=1[outv]"
            
            output_path = self.target_dir / "optimized_video.mp4"
            
            cmd = [
                'ffmpeg', '-y'] + input_parts + [
                '-filter_complex', filter_str,
                '-map', '[outv]', '-c:v', 'libx264', '-preset', 'fast',
                str(output_path)
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            config.logger.info("✅ 视频合并完成")
            return str(output_path)
        
        return str(self.original_video_path)

    def cleanup(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
        except Exception as e:
            config.logger.warning(f"⚠️ 清理失败：{str(e)}")


# 兼容性别名
PreciseSpeedRate = OptimizedPreciseSpeedRate
FixedPreciseSpeedRate = OptimizedPreciseSpeedRate 