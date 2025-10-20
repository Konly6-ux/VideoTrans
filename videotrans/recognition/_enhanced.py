# -*- coding: utf-8 -*-
"""
Enhanced Speech Recognition Module - Optimized for Movie/TV Content
"""

import re
import os
import time
import threading
import multiprocessing
from pathlib import Path
from typing import List, Dict, Union, Optional

import librosa
import numpy as np
from pydub import AudioSegment
try:
	import torch
except Exception:
	torch = None

from videotrans.configure import config
from videotrans.recognition._base import BaseRecogn
from videotrans.util import tools


class EnhancedMovieRecogn(BaseRecogn):
    """
    Enhanced Movie Content Speech Recognizer
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.movie_mode = config.settings.get('movie_mode', False)
        self.preserve_timeline = config.settings.get('preserve_timeline', True)
        self.enhanced_vad = config.settings.get('enhanced_vad', True)
        self.background_music_filter = config.settings.get('background_music_filter', True)
        self.dialogue_detection = config.settings.get('dialogue_detection', True)
        self.noise_reduction_level = config.settings.get('noise_reduction_level', 0.3)
        self.min_dialogue_gap = config.settings.get('min_dialogue_gap', 500)
        self.max_dialogue_length = config.settings.get('max_dialogue_length', 30000)
        self.smart_punctuation = config.settings.get('smart_punctuation', True)
        self.movie_genre = config.settings.get('movie_genre', 'general')
        
        # 影视内容特定参数
        self.dialogue_patterns = self._load_dialogue_patterns()
        self.music_frequencies = [440, 880, 1760]  # 常见音乐频率
        self.raws = []

    def _load_dialogue_patterns(self) -> Dict:
        """加载对话模式配置"""
        patterns = {
            'general': {
                'min_words': 2,
                'max_gap': 2000,
                'confidence_threshold': 0.7
            },
            'action': {
                'min_words': 1,
                'max_gap': 1500,
                'confidence_threshold': 0.6,
                'noise_tolerance': 0.8
            },
            'drama': {
                'min_words': 3,
                'max_gap': 3000,
                'confidence_threshold': 0.8
            },
            'comedy': {
                'min_words': 2,
                'max_gap': 1000,
                'confidence_threshold': 0.7
            },
            'documentary': {
                'min_words': 4,
                'max_gap': 4000,
                'confidence_threshold': 0.9
            }
        }
        return patterns.get(self.movie_genre, patterns['general'])

    def _enhanced_audio_preprocessing(self, audio_path: str) -> str:
        """
        Enhanced audio preprocessing for movie content
        """
        try:
            msg = "正在进行影视内容音频预处理..." if config.defaulelang == 'zh' else "Preprocessing audio for movie content..."
            self._signal(text=msg)
            
            # 加载音频
            audio = AudioSegment.from_file(audio_path)
            
            # 1. 噪音降低
            if self.noise_reduction_level > 0:
                audio = self._reduce_noise(audio)
            
            # 2. 背景音乐过滤
            if self.background_music_filter:
                audio = self._filter_background_music(audio)
            
            # 3. 人声增强
            audio = self._enhance_voice(audio)
            
            # 4. 音量标准化
            audio = self._normalize_audio(audio)
            
            # 保存预处理后的音频
            processed_path = f"{config.TEMP_DIR}/enhanced_{Path(audio_path).name}"
            audio.export(processed_path, format="wav")
            
            return processed_path
            
        except Exception as e:
            config.logger.error(f"音频预处理失败: {str(e)}")
            return audio_path  # 如果预处理失败，返回原始文件

    def _reduce_noise(self, audio: AudioSegment) -> AudioSegment:
        """噪音降低处理"""
        try:
            # 转换为numpy数组进行处理
            samples = audio.get_array_of_samples()
            audio_array = np.array(samples).astype(np.float32)
            
            if audio.channels == 2:
                audio_array = audio_array.reshape((-1, 2))
                audio_array = np.mean(audio_array, axis=1)  # 转为单声道
            
            # 简单的噪音门限处理
            threshold = np.max(audio_array) * self.noise_reduction_level
            audio_array = np.where(np.abs(audio_array) < threshold, 
                                 audio_array * 0.1, audio_array)
            
            # 转换回AudioSegment
            processed_audio = AudioSegment(
                audio_array.tobytes(),
                frame_rate=audio.frame_rate,
                sample_width=audio.sample_width,
                channels=1
            )
            
            return processed_audio
        except Exception as e:
            config.logger.warning(f"噪音降低处理失败: {str(e)}")
            return audio

    def _filter_background_music(self, audio: AudioSegment) -> AudioSegment:
        """背景音乐过滤"""
        try:
            # 使用FFmpeg进行音频过滤（如果可用）
            temp_input = f"{config.TEMP_DIR}/temp_input.wav"
            temp_output = f"{config.TEMP_DIR}/temp_filtered.wav"
            
            audio.export(temp_input, format="wav")
            
            # 高通滤波器，去除低频音乐
            cmd = [
                config.FFMPEG_BIN, '-i', temp_input,
                '-af', 'highpass=f=300,lowpass=f=3000',
                '-ac', '1', '-ar', '16000',
                temp_output, '-y'
            ]
            
            import subprocess
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            
            if result.returncode == 0 and Path(temp_output).exists():
                filtered_audio = AudioSegment.from_wav(temp_output)
                # 清理临时文件
                Path(temp_input).unlink(missing_ok=True)
                Path(temp_output).unlink(missing_ok=True)
                return filtered_audio
            else:
                config.logger.warning("FFmpeg过滤失败，使用原始音频")
                Path(temp_input).unlink(missing_ok=True)
                Path(temp_output).unlink(missing_ok=True)
                return audio
                
        except Exception as e:
            config.logger.warning(f"背景音乐过滤失败: {str(e)}")
            return audio

    def _enhance_voice(self, audio: AudioSegment) -> AudioSegment:
        """人声增强处理"""
        try:
            # 人声频率范围处理 (AudioSegment doesn't have built-in filters)
            # 这里可以添加其他音频增强逻辑
            return audio
        except Exception as e:
            config.logger.warning(f"人声增强失败: {str(e)}")
            return audio

    def _normalize_audio(self, audio: AudioSegment) -> AudioSegment:
        """音频标准化"""
        try:
            # 标准化音量到 -20dB
            target_dBFS = -20.0
            current_dBFS = audio.dBFS
            if current_dBFS != float('-inf'):
                change_in_dBFS = target_dBFS - current_dBFS
                normalized_audio = audio.apply_gain(change_in_dBFS)
                return normalized_audio
            return audio
        except Exception as e:
            config.logger.warning(f"音频标准化失败: {str(e)}")
            return audio

    def _enhanced_vad_detection(self, audio_path: str) -> List[Dict]:
        """
        Enhanced Voice Activity Detection for movie content
        """
        try:
            msg = "正在进行增强语音活动检测..." if config.defaulelang == 'zh' else "Performing enhanced voice activity detection..."
            self._signal(text=msg)
            
            # 使用librosa进行更精确的VAD
            y, sr = librosa.load(audio_path, sr=16000)
            
            # 计算短时能量
            frame_length = int(0.025 * sr)  # 25ms窗口
            hop_length = int(0.010 * sr)    # 10ms跳跃
            
            # 计算RMS能量
            rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
            
            # 计算过零率
            zcr = librosa.feature.zero_crossing_rate(y, frame_length=frame_length, hop_length=hop_length)[0]
            
            # 计算频谱质心
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop_length)[0]
            
            # 组合特征进行VAD决策
            voice_segments = []
            threshold_rms = np.mean(rms) + 0.5 * np.std(rms)
            threshold_zcr = np.mean(zcr)
            
            in_speech = False
            start_time = 0
            
            for i, (r, z, sc) in enumerate(zip(rms, zcr, spectral_centroids)):
                time_sec = i * hop_length / sr
                
                # 语音判断条件
                is_voice = (r > threshold_rms and 
                           z < threshold_zcr and 
                           1000 < sc < 4000)  # 人声频率范围
                
                if is_voice and not in_speech:
                    start_time = time_sec
                    in_speech = True
                elif not is_voice and in_speech:
                    # 结束语音段
                    duration = time_sec - start_time
                    if duration > 0.3:  # 最小语音段长度
                        voice_segments.append({
                            'start': start_time,
                            'end': time_sec,
                            'duration': duration
                        })
                    in_speech = False
            
            # 处理最后一个语音段
            if in_speech:
                voice_segments.append({
                    'start': start_time,
                    'end': len(y) / sr,
                    'duration': len(y) / sr - start_time
                })
            
            return voice_segments
            
        except Exception as e:
            config.logger.error(f"增强VAD检测失败: {str(e)}")
            return []

    def _smart_segment_merge(self, segments: List[Dict]) -> List[Dict]:
        """
        Smart segment merging based on dialogue patterns
        """
        if not segments:
            return segments
        
        merged_segments = []
        current_segment = segments[0].copy()
        
        for next_segment in segments[1:]:
            gap = next_segment['start_time'] - current_segment['end_time']
            
            # 根据影视类型调整合并策略
            max_gap = self.dialogue_patterns['max_gap']
            
            if gap <= max_gap:
                # 合并片段
                current_segment['end_time'] = next_segment['end_time']
                current_segment['endraw'] = next_segment['endraw']
                current_segment['text'] += ' ' + next_segment['text']
                current_segment['time'] = f"{current_segment['startraw']} --> {current_segment['endraw']}"
            else:
                # 开始新片段
                merged_segments.append(current_segment)
                current_segment = next_segment.copy()
        
        merged_segments.append(current_segment)
        
        # 重新编号
        for i, segment in enumerate(merged_segments):
            segment['line'] = i + 1
        
        return merged_segments

    def _apply_smart_punctuation(self, text: str) -> str:
        """智能标点符号处理"""
        if not self.smart_punctuation:
            return text
        
        # 影视对话常见模式
        patterns = [
            (r'\b(什么|啥|咋|怎么)\b.*$', '？'),
            (r'\b(天哪|我的天|不会吧)\b.*$', '！'),
            (r'\b(是的|对|没错|当然)\b.*$', '。'),
            (r'\b(不|不是|没有|不对)\b.*$', '。'),
            (r'^(哇|呀|呃|额|嗯)\b.*$', '...'),
        ]
        
        for pattern, punct in patterns:
            if re.search(pattern, text):
                if not text.endswith(('。', '？', '！', '...', '.', '?', '!')):
                    text += punct
                break
        
        return text

    def _exec(self) -> Union[List[Dict], None]:
        """执行增强识别"""
        if self._exit():
            return
        
        try:
            msg = "开始影视内容增强识别..." if config.defaulelang == 'zh' else "Starting enhanced movie content recognition..."
            self._signal(text=msg)
            
            # 1. 音频预处理
            if not self.audio_file:
                raise Exception("音频文件路径无效")
            
            if self.movie_mode:
                processed_audio = self._enhanced_audio_preprocessing(self.audio_file)
            else:
                processed_audio = self.audio_file
            
            # 2. 使用faster-whisper进行基础识别
            from videotrans.recognition._overall import FasterAll
            base_recognizer = FasterAll(
                detect_language=self.detect_language,
                audio_file=processed_audio,
                cache_folder=self.cache_folder,
                model_name=self.model_name,
                inst=self.inst,
                uuid=self.uuid,
                is_cuda=self.is_cuda,
                subtitle_type=self.subtitle_type
            )
            
            # 获取基础识别结果
            base_results = base_recognizer._exec()
            
            if not base_results:
                raise Exception("基础识别未获得结果")
            
            # 3. 如果开启了影视模式，进行后处理
            if self.movie_mode:
                msg = "正在进行影视内容后处理..." if config.defaulelang == 'zh' else "Post-processing for movie content..."
                self._signal(text=msg)
                
                # 智能片段合并
                if not self.preserve_timeline:
                    base_results = self._smart_segment_merge(base_results)
                
                # 智能标点符号
                for segment in base_results:
                    segment['text'] = self._apply_smart_punctuation(segment['text'])
                    self._signal(text=segment['text'] + "\n", type='subtitle')
            
            # 清理临时文件
            if processed_audio != self.audio_file and processed_audio:
                Path(processed_audio).unlink(missing_ok=True)
            
            self.raws = base_results
            return self.raws
            
        except Exception as e:
            config.logger.error(f"增强识别失败: {str(e)}")
            # 如果增强识别失败，回退到标准识别
            msg = "增强识别失败，回退到标准模式..." if config.defaulelang == 'zh' else "Enhanced recognition failed, falling back to standard mode..."
            self._signal(text=msg)
            
            from videotrans.recognition._overall import FasterAll
            fallback_recognizer = FasterAll(
                detect_language=self.detect_language,
                audio_file=self.audio_file,
                cache_folder=self.cache_folder,
                model_name=self.model_name,
                inst=self.inst,
                uuid=self.uuid,
                is_cuda=self.is_cuda,
                subtitle_type=self.subtitle_type
            )
            return fallback_recognizer._exec() 