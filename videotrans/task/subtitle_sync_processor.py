import os
import re
import json
import math
from pathlib import Path
from typing import List, Dict, Any, Tuple

from videotrans.configure import config
from videotrans.util import tools


class SubtitleSyncProcessor:
    """
    字幕分段音画同步处理器
    
    实现按字幕时间轴分段处理配音，支持有气口/无气口模式
    """
    
    def __init__(self, preserve_breath: bool = True):
        """
        初始化处理器
        
        Args:
            preserve_breath: True=有气口模式, False=无气口模式
        """
        self.preserve_breath = preserve_breath
        self.breath_duration = 0.1  # 气口时长(秒)
        
        # 调速参数
        self.max_video_slowdown = 1.5  # 最大视频减速倍率
        self.max_audio_speedup = 1.3   # 最大音频加速倍率
        self.sync_threshold = 0.05     # 同步阈值(秒)
        
        config.logger.info(f"初始化字幕分段同步处理器 - 气口模式: {'有气口' if preserve_breath else '无气口'}")
    
    def process_queue_with_sync(self, queue_tts: List[Dict]) -> Tuple[List[Dict], bool]:
        """
        使用分段同步处理配音队列
        
        Args:
            queue_tts: TTS配音队列
            
        Returns:
            Tuple[处理后的队列, 是否需要视频调速]
        """
        try:
            config.logger.info("开始分段同步处理...")
            
            processed_queue = []
            needs_video_adjustment = False
            
            for i, tts_item in enumerate(queue_tts):
                # 处理该段配音
                processed_item, segment_needs_video_adj = self._process_single_segment(tts_item, i, len(queue_tts))
                
                processed_queue.append(processed_item)
                if segment_needs_video_adj:
                    needs_video_adjustment = True
            
            config.logger.info(f"分段同步处理完成 - 共处理 {len(processed_queue)} 段")
            return processed_queue, needs_video_adjustment
                
        except Exception as e:
            config.logger.error(f"分段同步处理失败: {e}")
            return queue_tts, False
    
    def _process_single_segment(self, tts_item: Dict, segment_index: int, total_segments: int) -> Tuple[Dict, bool]:
        """
        处理单个配音段落
        
        Returns:
            Tuple[处理后的配音项, 是否需要视频调整]
        """
        audio_file = tts_item.get('filename')
        if not audio_file or not os.path.exists(audio_file):
            return tts_item, False
        
        try:
            # 计算目标时长（原始字幕时长）
            start_time = tts_item.get('start_time', 0) / 1000.0  # 转换为秒
            end_time = tts_item.get('end_time', 1000) / 1000.0
            target_duration = end_time - start_time
            
            # 获取实际配音时长
            actual_audio_duration = tools.get_audio_duration(audio_file)
            
            config.logger.info(f"段落 {segment_index + 1}/{total_segments} - 目标: {target_duration:.2f}s, 实际: {actual_audio_duration:.2f}s")
            
            # 计算时长差异
            time_diff = actual_audio_duration - target_duration
            
            # 如果差异在阈值内，只添加气口
            if abs(time_diff) <= self.sync_threshold:
                config.logger.info(f"时长差异 {time_diff:.2f}s 在阈值内，仅添加气口")
                return self._add_breath_effect(tts_item, segment_index, total_segments), False
            
            # 根据策略决定调整方式
            if time_diff > 0:
                # 配音太长，加速配音
                return self._speed_up_audio(tts_item, target_duration, segment_index, total_segments)
            else:
                # 配音太短，需要填充或减速视频
                return self._handle_short_audio(tts_item, target_duration, segment_index, total_segments)
                
        except Exception as e:
            config.logger.error(f"处理段落 {segment_index + 1} 失败: {e}")
            return tts_item, False
    
    def _speed_up_audio(self, tts_item: Dict, target_duration: float, segment_index: int, total_segments: int) -> Tuple[Dict, bool]:
        """加速配音以匹配目标时长"""
        try:
            from pydub import AudioSegment
            
            audio_file = tts_item['filename']
            audio = AudioSegment.from_file(audio_file)
            current_duration = len(audio) / 1000.0
            required_speedup = current_duration / target_duration
            
            # 限制最大加速倍率
            actual_speedup = min(required_speedup, self.max_audio_speedup)
            
            # 执行音频加速
            speeded_audio = audio.speedup(playback_speed=actual_speedup)
            
            # 添加气口效果
            final_audio = self._apply_breath_effect(speeded_audio, segment_index, total_segments)
            
            # 保存处理后的音频
            original_path = Path(audio_file)
            final_path = original_path.parent / f"{original_path.stem}_sync{original_path.suffix}"
            final_audio.export(str(final_path), format=original_path.suffix[1:])
            
            # 更新配音项
            processed_item = tts_item.copy()
            processed_item['filename'] = str(final_path)
            processed_item['speed_adjusted'] = True
            processed_item['speed_ratio'] = actual_speedup
            
            config.logger.info(f"段落 {segment_index + 1} 音频加速 {actual_speedup:.2f}x 完成")
            return processed_item, False
            
        except Exception as e:
            config.logger.error(f"段落 {segment_index + 1} 音频加速失败: {e}")
            return tts_item, False
    
    def _handle_short_audio(self, tts_item: Dict, target_duration: float, segment_index: int, total_segments: int) -> Tuple[Dict, bool]:
        """处理配音过短的情况"""
        try:
            from pydub import AudioSegment
            
            audio_file = tts_item['filename']
            audio = AudioSegment.from_file(audio_file)
            current_duration = len(audio) / 1000.0
            time_shortage = target_duration - current_duration
            
            config.logger.info(f"段落 {segment_index + 1} 配音短缺 {time_shortage:.2f}s")
            
            # 策略1: 如果短缺不大，通过添加静音填充
            if time_shortage <= 0.5:  # 短缺少于0.5秒
                silence = AudioSegment.silent(duration=int(time_shortage * 1000))
                filled_audio = audio + silence
                
                # 添加气口效果
                final_audio = self._apply_breath_effect(filled_audio, segment_index, total_segments)
                
                # 保存填充后的音频
                original_path = Path(audio_file)
                final_path = original_path.parent / f"{original_path.stem}_sync{original_path.suffix}"
                final_audio.export(str(final_path), format=original_path.suffix[1:])
                
                processed_item = tts_item.copy()
                processed_item['filename'] = str(final_path)
                processed_item['silence_filled'] = True
                
                config.logger.info(f"段落 {segment_index + 1} 使用静音填充")
                return processed_item, False
            
            # 策略2: 需要视频减速
            else:
                required_slowdown = target_duration / current_duration
                actual_slowdown = min(required_slowdown, self.max_video_slowdown)
                
                # 添加气口效果
                final_audio = self._apply_breath_effect(audio, segment_index, total_segments)
                
                # 保存处理后的音频
                original_path = Path(audio_file)
                final_path = original_path.parent / f"{original_path.stem}_sync{original_path.suffix}"
                final_audio.export(str(final_path), format=original_path.suffix[1:])
                
                processed_item = tts_item.copy()
                processed_item['filename'] = str(final_path)
                processed_item['requires_video_slowdown'] = True
                processed_item['slowdown_ratio'] = actual_slowdown
                
                config.logger.info(f"段落 {segment_index + 1} 需要视频减速 {actual_slowdown:.2f}x")
                return processed_item, True
                
        except Exception as e:
            config.logger.error(f"处理段落 {segment_index + 1} 短音频失败: {e}")
            return tts_item, False
    
    def _add_breath_effect(self, tts_item: Dict, segment_index: int, total_segments: int) -> Dict:
        """为音频添加气口效果（不调速的情况）"""
        if not self.preserve_breath:
            return tts_item
        
        try:
            from pydub import AudioSegment
            
            audio_file = tts_item['filename']
            audio = AudioSegment.from_file(audio_file)
            
            # 添加气口效果
            final_audio = self._apply_breath_effect(audio, segment_index, total_segments)
            
            # 保存处理后的音频
            original_path = Path(audio_file)
            final_path = original_path.parent / f"{original_path.stem}_sync{original_path.suffix}"
            final_audio.export(str(final_path), format=original_path.suffix[1:])
            
            processed_item = tts_item.copy()
            processed_item['filename'] = str(final_path)
            processed_item['breath_added'] = True
            
            return processed_item
            
        except Exception as e:
            config.logger.error(f"添加气口效果失败: {e}")
            return tts_item
    
    def _apply_breath_effect(self, audio, segment_index: int, total_segments: int):
        """向音频应用气口效果"""
        if not self.preserve_breath:
            return audio
        
        # 最后一段不添加气口
        if segment_index >= total_segments - 1:
            return audio
        
        try:
            from pydub import AudioSegment
            import numpy as np
            
            # 创建气口音效 - 使用轻微的粉红噪声模拟呼吸声
            breath_duration_ms = int(self.breath_duration * 1000)
            
            # 生成粉红噪声
            sample_rate = 44100
            samples = int(sample_rate * self.breath_duration)
            
            # 简单的粉红噪声生成
            white_noise = np.random.normal(0, 0.05, samples)
            
            # 应用包络，让气口声音更自然
            envelope = np.exp(-np.linspace(0, 2, len(white_noise)))
            breath_samples = white_noise * envelope
            
            # 转换为AudioSegment
            breath_audio = AudioSegment(
                breath_samples.astype(np.float32).tobytes(), 
                frame_rate=sample_rate,
                sample_width=4,
                channels=1
            )
            
            # 降低气口音量
            breath_audio = breath_audio - 25  # 降低25dB
            
            # 在音频末尾添加气口
            return audio + breath_audio
            
        except Exception as e:
            config.logger.error(f"生成气口音效失败: {e}")
            # 如果生成失败，使用静音替代
            try:
                from pydub import AudioSegment
                silence = AudioSegment.silent(duration=int(self.breath_duration * 1000))
                return audio + silence
            except:
                return audio


def create_breath_mode_processor(preserve_breath: bool = True) -> SubtitleSyncProcessor:
    """
    创建气口模式处理器的工厂函数
    
    Args:
        preserve_breath: True=有气口模式, False=无气口模式
    
    Returns:
        配置好的处理器实例
    """
    return SubtitleSyncProcessor(preserve_breath=preserve_breath) 