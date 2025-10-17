#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频增强模块
用于提升TTS配音质量和优化背景音处理
"""

import os
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, Union
import json

from videotrans.configure import config
from videotrans.util import tools

try:
    import librosa
    import soundfile as sf
    from pydub import AudioSegment
    from pydub.effects import normalize, compress_dynamic_range
    AUDIO_LIBS_AVAILABLE = True
except ImportError:
    AUDIO_LIBS_AVAILABLE = False
    config.logger.warning("音频处理库未安装，某些音频增强功能可能不可用")


def remove_silence_from_audio(audio_file: str, silence_threshold: float = -40.0, chunk_size: int = 10) -> str:
    """
    移除音频文件中的过度静音，保留自然停顿
    
    Args:
        audio_file: 音频文件路径
        silence_threshold: 静音阈值 (dBFS)，默认-40.0
        chunk_size: 检测块大小 (ms)，默认10ms
        
    Returns:
        处理后的音频文件路径
    """
    try:
        from pydub import AudioSegment
        from pydub.silence import detect_leading_silence
        
        # 加载音频文件
        audio = AudioSegment.from_file(audio_file)
        original_duration = len(audio)
        
        # 安全检查：如果音频太短，不进行处理
        if original_duration < 200:  # 小于200ms的音频不处理
            config.logger.info(f"[SAFE] 音频过短({original_duration}ms)，跳过静音处理")
            return audio_file
        
        # 检测并移除开头静音（保留50ms，更保守）
        leading_silence = detect_leading_silence(audio, silence_threshold=silence_threshold, chunk_size=chunk_size)
        if leading_silence > 50:  # 如果开头静音超过50ms
            trim_start = max(0, leading_silence - 50)  # 保留50ms
            # 安全检查：确保不会删除太多内容
            if trim_start < original_duration * 0.8:  # 最多删除20%的内容
                audio = audio[trim_start:]
                config.logger.info(f"   移除开头静音: {leading_silence}ms -> 保留50ms")
            else:
                config.logger.warning(f"[SAFE] 开头静音过长({leading_silence}ms)，跳过处理")
        
        # 检测并移除结尾静音（保留50ms，更保守）
        reversed_audio = audio.reverse()
        trailing_silence = detect_leading_silence(reversed_audio, silence_threshold=silence_threshold, chunk_size=chunk_size)
        if trailing_silence > 50:  # 如果结尾静音超过50ms
            trim_end = max(0, trailing_silence - 50)  # 保留50ms
            # 安全检查：确保不会删除太多内容
            if trim_end < len(audio) * 0.8:  # 最多删除20%的内容
                audio = audio[:-trim_end] if trim_end > 0 else audio
                config.logger.info(f"   移除结尾静音: {trailing_silence}ms -> 保留50ms")
            else:
                config.logger.warning(f"[SAFE] 结尾静音过长({trailing_silence}ms)，跳过处理")
        
        # 最终安全检查：确保处理后的音频不会太短
        processed_duration = len(audio)
        if processed_duration < original_duration * 0.5:  # 如果处理后音频少于原音频的50%
            config.logger.warning(f"[SAFE] 处理后音频过短({processed_duration}ms < {original_duration}ms*0.5)，恢复原音频")
            return audio_file
        
        # 保存处理后的音频
        silence_removed = original_duration - processed_duration
        
        # 使用更兼容的MP3编码参数
        audio.export(audio_file, format="mp3", 
                    parameters=["-codec:a", "libmp3lame", 
                              "-b:a", "128k", 
                              "-ar", "22050", 
                              "-ac", "1"])
        
        config.logger.info(f"[OK] 静音处理完成: 移除{silence_removed}ms，剩余{processed_duration}ms")
        return audio_file
        
    except ImportError:
        config.logger.warning("[WARN] pydub未安装，跳过静音处理")
        return audio_file
    except Exception as e:
        config.logger.warning(f"[WARN] 静音处理失败: {e}")
        return audio_file


class AudioEnhancer:
    """音频增强器 - 提升TTS质量和背景音处理"""
    
    def __init__(self):
        self.high_quality_settings = {
            'sample_rate': 48000,  # 高质量采样率
            'bit_depth': 24,       # 高质量位深度
            'channels': 2,         # 立体声
            'compression_ratio': 4.0,  # 动态范围压缩比
            'target_lufs': -16.0,  # 目标响度
            'noise_reduction_strength': 0.5  # 降噪强度
        }
        
        self.standard_settings = {
            'sample_rate': 44100,
            'bit_depth': 16,
            'channels': 1,
            'compression_ratio': 2.0,
            'target_lufs': -20.0,
            'noise_reduction_strength': 0.3
        }
        
        self.current_settings = self.high_quality_settings.copy()
        
    def enhance_tts_audio(self, input_file: str, output_file: str, 
                         enhance_clarity: bool = True,
                         normalize_volume: bool = True,
                         reduce_noise: bool = True) -> bool:
        """
        增强TTS音频质量
        
        Args:
            input_file: 输入音频文件
            output_file: 输出音频文件
            enhance_clarity: 是否增强清晰度
            normalize_volume: 是否标准化音量
            reduce_noise: 是否降噪
        """
        try:
            config.logger.info(f"开始增强TTS音频: {input_file}")
            
            if not AUDIO_LIBS_AVAILABLE:
                # 降级到基本ffmpeg处理
                return self._basic_audio_enhance(input_file, output_file)
            
            # 加载音频，确保采样率为整数
            sr = int(self.current_settings['sample_rate'])
            audio, actual_sr = librosa.load(input_file, sr=sr, mono=False)
            
            # 如果是单声道，转换为立体声
            if audio.ndim == 1:
                audio = np.stack([audio, audio])
            
            # 音频增强处理
            if enhance_clarity:
                audio = self._enhance_clarity(audio, int(actual_sr))
            
            if reduce_noise:
                audio = self._reduce_noise(audio, int(actual_sr))
            
            if normalize_volume:
                audio = self._normalize_audio(audio)
            
            # 保存高质量音频
            sf.write(output_file, audio.T, actual_sr, subtype='PCM_24')
            
            config.logger.info(f"TTS音频增强完成: {output_file}")
            return True
            
        except Exception as e:
            config.logger.error(f"TTS音频增强失败: {e}")
            # 降级处理
            return self._basic_audio_enhance(input_file, output_file)
    
    def _enhance_clarity(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """增强音频清晰度"""
        try:
            # 确保 sr 是整数
            sr = int(sr)
            
            # 高频增强 - 提升人声清晰度
            # 使用高通滤波器增强高频
            try:
                from scipy.signal import butter, filtfilt
                
                # 设计高通滤波器 (增强 2kHz 以上频率)
                nyquist = sr // 2
                high_freq = 2000 / nyquist
                
                # 修复 butter 返回值解包
                filter_result = butter(4, high_freq, btype='high')
                if isinstance(filter_result, tuple) and len(filter_result) >= 2:
                    b, a = filter_result[0], filter_result[1]
                else:
                    # 降级处理
                    config.logger.warning("scipy.signal.butter 返回值格式异常，跳过清晰度增强")
                    return audio
                
                enhanced_audio = np.zeros_like(audio)
                for i in range(audio.shape[0]):
                    # 原音频与高频增强混合
                    high_enhanced = filtfilt(b, a, audio[i])
                    enhanced_audio[i] = audio[i] + 0.2 * high_enhanced  # 20%高频增强
                
                # 限制幅度
                enhanced_audio = np.clip(enhanced_audio, -1.0, 1.0)
                
                return enhanced_audio
                
            except ImportError:
                config.logger.warning("scipy未安装，跳过清晰度增强")
                return audio
            
        except Exception as e:
            config.logger.error(f"清晰度增强失败: {e}")
            return audio
    
    def _reduce_noise(self, audio: np.ndarray, sr: int) -> np.ndarray:
        """音频降噪"""
        try:
            # 确保 sr 是整数
            sr = int(sr)
            
            # 简单的频谱门限降噪
            import librosa.effects
            
            # 对每个声道进行降噪
            cleaned_audio = np.zeros_like(audio)
            for i in range(audio.shape[0]):
                # 使用 librosa 的 preemphasis 进行基本降噪
                cleaned_audio[i] = librosa.effects.preemphasis(audio[i])
            
            return cleaned_audio
            
        except Exception as e:
            config.logger.error(f"音频降噪失败: {e}")
            return audio
    
    def _normalize_audio(self, audio: np.ndarray) -> np.ndarray:
        """标准化音频音量"""
        try:
            # 计算RMS并标准化
            rms = np.sqrt(np.mean(audio**2))
            target_rms = 0.2  # 目标RMS值
            
            if rms > 0:
                scaling_factor = target_rms / rms
                # 避免过度放大
                scaling_factor = min(scaling_factor, 3.0)
                audio = audio * scaling_factor
            
            # 软限制器防止削峰
            audio = np.tanh(audio * 0.9) * 0.95
            
            return audio
            
        except Exception as e:
            config.logger.error(f"音频标准化失败: {e}")
            return audio
    
    def _basic_audio_enhance(self, input_file: str, output_file: str) -> bool:
        """基本音频增强 (使用FFmpeg)"""
        try:
            cmd = [
                '-y', '-i', input_file,
                '-af', 'aresample=48000,volume=1.2,highpass=f=80,lowpass=f=15000,dynaudnorm=g=3:f=250:r=0.9:p=0.5',
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                '-ac', '2',
                output_file
            ]
            
            return tools.runffmpeg(cmd)
            
        except Exception as e:
            config.logger.error(f"基本音频增强失败: {e}")
            return False
    
    def enhance_background_audio_mixing(self, 
                                      voice_file: str, 
                                      background_file: str, 
                                      output_file: str,
                                      voice_volume: float = 1.0,
                                      background_volume: float = 0.3,
                                      smart_ducking: bool = True) -> bool:
        """
        增强背景音与配音的混合
        
        Args:
            voice_file: 配音文件
            background_file: 背景音文件
            output_file: 输出文件
            voice_volume: 配音音量
            background_volume: 背景音音量
            smart_ducking: 是否启用智能音量调节
        """
        try:
            config.logger.info(f"开始混合音频: 配音={voice_file}, 背景={background_file}")
            
            if not AUDIO_LIBS_AVAILABLE:
                return self._basic_audio_mixing(voice_file, background_file, output_file, 
                                              voice_volume, background_volume)
            
            # 加载音频文件，确保采样率为整数
            sr = int(self.current_settings['sample_rate'])
            voice_audio, voice_sr = librosa.load(voice_file, sr=sr)
            bg_audio, bg_sr = librosa.load(background_file, sr=sr)
            
            # 匹配长度
            target_length = len(voice_audio)
            if len(bg_audio) > target_length:
                bg_audio = bg_audio[:target_length]
            elif len(bg_audio) < target_length:
                # 循环背景音
                repeat_times = (target_length // len(bg_audio)) + 1
                bg_audio = np.tile(bg_audio, repeat_times)[:target_length]
            
            # 智能音量调节
            if smart_ducking:
                bg_audio = self._apply_smart_ducking(voice_audio, bg_audio)
            
            # 音量调节
            voice_audio = voice_audio * voice_volume
            bg_audio = bg_audio * background_volume
            
            # 混合音频
            mixed_audio = voice_audio + bg_audio
            
            # 防止削峰
            max_amplitude = np.max(np.abs(mixed_audio))
            if max_amplitude > 0.95:
                mixed_audio = mixed_audio / max_amplitude * 0.95
            
            # 转换为立体声
            stereo_audio = np.stack([mixed_audio, mixed_audio])
            
            # 保存音频
            sf.write(output_file, stereo_audio.T, sr, subtype='PCM_24')
            
            config.logger.info(f"音频混合完成: {output_file}")
            return True
            
        except Exception as e:
            config.logger.error(f"高级音频混合失败: {e}")
            return self._basic_audio_mixing(voice_file, background_file, output_file, 
                                          voice_volume, background_volume)
    
    def _apply_smart_ducking(self, voice_audio: np.ndarray, bg_audio: np.ndarray) -> np.ndarray:
        """应用智能音量调节 - 在有人声时降低背景音"""
        try:
            # 检测人声活动
            frame_length = 2048
            hop_length = 512
            
            # 计算语音能量
            voice_energy = librosa.feature.rms(y=voice_audio, frame_length=frame_length, hop_length=hop_length)[0]
            
            # 设置阈值
            energy_threshold = np.percentile(voice_energy, 30)  # 30%分位数作为阈值
            
            # 创建ducking mask
            ducking_mask = np.where(voice_energy > energy_threshold, 0.2, 1.0)  # 有人声时背景音降至20%
            
            # 平滑过渡
            try:
                from scipy.ndimage import gaussian_filter1d
                ducking_mask = gaussian_filter1d(ducking_mask, sigma=2)
            except ImportError:
                config.logger.warning("scipy不可用，跳过平滑处理")
            
            # 将mask应用到背景音
            ducked_bg = np.zeros_like(bg_audio)
            for i, start in enumerate(range(0, len(bg_audio), hop_length)):
                end = min(start + hop_length, len(bg_audio))
                if i < len(ducking_mask):
                    ducked_bg[start:end] = bg_audio[start:end] * ducking_mask[i]
                else:
                    ducked_bg[start:end] = bg_audio[start:end]
            
            return ducked_bg
            
        except Exception as e:
            config.logger.error(f"智能音量调节失败: {e}")
            return bg_audio * 0.3  # 降级到固定音量
    
    def _basic_audio_mixing(self, voice_file: str, background_file: str, output_file: str,
                           voice_volume: float, background_volume: float) -> bool:
        """基本音频混合 (使用FFmpeg)"""
        try:
            # 创建临时文件
            temp_bg = os.path.join(config.TEMP_DIR, f"temp_bg_{tools.get_current_time_as_yymmddhhmmss()}.wav")
            
            # 先处理背景音 - 循环并调整音量
            voice_duration = tools.get_audio_time(voice_file)
            
            cmd_bg = [
                '-y', '-stream_loop', '-1', '-i', background_file,
                '-t', str(voice_duration),
                '-af', f'volume={background_volume},aresample=48000',
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                temp_bg
            ]
            
            if not tools.runffmpeg(cmd_bg):
                return False
            
            # 混合音频
            cmd_mix = [
                '-y',
                '-i', voice_file,
                '-i', temp_bg,
                '-filter_complex', f'[0:a]volume={voice_volume}[voice];[1:a][voice]amix=inputs=2:duration=shortest:dropout_transition=2',
                '-af', 'aresample=48000,loudnorm=I=-16:LRA=11:TP=-1.5',
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                '-ac', '2',
                output_file
            ]
            
            success = tools.runffmpeg(cmd_mix)
            
            # 清理临时文件
            if os.path.exists(temp_bg):
                os.remove(temp_bg)
            
            return success
            
        except Exception as e:
            config.logger.error(f"基本音频混合失败: {e}")
            return False
    
    def optimize_for_speech(self, input_file: str, output_file: str) -> bool:
        """针对人声优化音频"""
        try:
            # 人声优化的FFmpeg滤镜链
            cmd = [
                '-y', '-i', input_file,
                '-af', (
                    'aresample=48000,'                    # 高采样率
                    'highpass=f=85,'                      # 高通滤波去除低频噪音
                    'lowpass=f=15000,'                    # 低通滤波去除高频噪音
                    'equalizer=f=3000:width_type=h:width=1000:g=3,'  # 增强人声频段
                    'compand=attacks=0.1:decays=0.3:points=0.1/0.1|0.5/0.7|1/1,'  # 动态压缩
                    'volume=1.2,'                         # 适度增益
                    'dynaudnorm=g=3:f=250:r=0.9:p=0.5'   # 动态标准化
                ),
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                '-ac', '2',
                output_file
            ]
            
            return tools.runffmpeg(cmd)
            
        except Exception as e:
            config.logger.error(f"人声优化失败: {e}")
            return False
    
    def create_professional_mix(self, voice_files: list, background_file: str, output_file: str,
                               fade_in: float = 1.0, fade_out: float = 1.0) -> bool:
        """创建专业级音频混合"""
        try:
            config.logger.info("开始创建专业级音频混合")
            
            # 合并所有配音文件
            if len(voice_files) > 1:
                concat_file = os.path.join(config.TEMP_DIR, f"concat_voice_{tools.get_current_time_as_yymmddhhmmss()}.wav")
                if not self._concat_audio_files(voice_files, concat_file):
                    return False
                main_voice = concat_file
            else:
                main_voice = voice_files[0]
            
            # 获取总时长
            total_duration = tools.get_audio_time(main_voice)
            
            # 处理背景音
            processed_bg = os.path.join(config.TEMP_DIR, f"processed_bg_{tools.get_current_time_as_yymmddhhmmss()}.wav")
            cmd_bg = [
                '-y', '-stream_loop', '-1', '-i', background_file,
                '-t', str(total_duration),
                '-af', (
                    'aresample=48000,'
                    'volume=0.25,'                        # 背景音音量
                    f'afade=t=in:st=0:d={fade_in},'      # 淡入
                    f'afade=t=out:st={total_duration-fade_out}:d={fade_out},'  # 淡出
                    'equalizer=f=250:width_type=h:width=100:g=-6,'    # 降低低频避免混浊
                    'equalizer=f=4000:width_type=h:width=2000:g=-3'   # 降低人声频段避免冲突
                ),
                '-c:a', 'pcm_s24le',
                processed_bg
            ]
            
            if not tools.runffmpeg(cmd_bg):
                return False
            
            # 最终混合
            cmd_final = [
                '-y',
                '-i', main_voice,
                '-i', processed_bg,
                '-filter_complex', (
                    '[0:a]volume=1.0,aresample=48000[voice];'
                    '[1:a][voice]amix=inputs=2:duration=shortest:dropout_transition=3[mixed];'
                    '[mixed]loudnorm=I=-16:LRA=11:TP=-1.5:measured_I=input:measured_LRA=input:measured_TP=input'
                ),
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                '-ac', '2',
                output_file
            ]
            
            success = tools.runffmpeg(cmd_final)
            
            # 清理临时文件
            for temp_file in [processed_bg] + ([concat_file] if 'concat_file' in locals() else []):
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            
            if success:
                config.logger.info(f"专业级音频混合完成: {output_file}")
            
            return success
            
        except Exception as e:
            config.logger.error(f"专业级音频混合失败: {e}")
            return False
    
    def _concat_audio_files(self, audio_files: list, output_file: str) -> bool:
        """连接多个音频文件"""
        try:
            # 创建连接列表文件
            concat_txt = os.path.join(config.TEMP_DIR, f"audio_concat_{tools.get_current_time_as_yymmddhhmmss()}.txt")
            
            with open(concat_txt, 'w', encoding='utf-8') as f:
                for audio_file in audio_files:
                    # 确保路径格式正确
                    safe_path = audio_file.replace('\\', '/').replace("'", "'\"'\"'")
                    f.write(f"file '{safe_path}'\n")
            
            cmd = [
                '-y', '-f', 'concat', '-safe', '0', '-i', concat_txt,
                '-c:a', 'pcm_s24le',
                '-ar', '48000',
                output_file
            ]
            
            success = tools.runffmpeg(cmd)
            
            # 清理临时文件
            if os.path.exists(concat_txt):
                os.remove(concat_txt)
            
            return success
            
        except Exception as e:
            config.logger.error(f"音频文件连接失败: {e}")
            return False


# 全局音频增强器实例
audio_enhancer = AudioEnhancer()


def enhance_tts_quality(input_file: str, output_file: str, **kwargs) -> bool:
    """增强TTS音频质量的便捷函数"""
    return audio_enhancer.enhance_tts_audio(input_file, output_file, **kwargs)


def create_enhanced_background_mix(voice_file: str, background_file: str, output_file: str, **kwargs) -> bool:
    """创建增强背景音混合的便捷函数"""
    return audio_enhancer.enhance_background_audio_mixing(voice_file, background_file, output_file, **kwargs)


def optimize_speech_audio(input_file: str, output_file: str) -> bool:
    """优化人声音频的便捷函数"""
    return audio_enhancer.optimize_for_speech(input_file, output_file) 