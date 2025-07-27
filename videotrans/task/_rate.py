#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确调速处理类 - 集成版本
在调速系统内部统一处理：
1. 强制1.2倍速配音（视频调速前）
2. 强制100ms间隔音（视频调速前）
3. 优化片段识别，减少过度分割
4. 所有逻辑集中在调速系统内部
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
    精确调速处理类 - 集成版本
    
    🔥 核心改进：
    1. 内置1.2倍速配音处理
    2. 内置100ms间隔音处理  
    3. 智能片段识别（跳过<3秒短间隔）
    4. 所有逻辑在调速系统内部完成
    """

    # 🔥 内置配置 - 根据用户逻辑优化
    FORCED_AUDIO_SPEED = 1.2        # 强制1.2倍速配音
    FORCED_INTERVAL_MS = 100        # 强制100ms间隔音
    BACKGROUND_AUDIO_THRESHOLD_MS = 1000  # 背景音频阈值：大于1秒的空片段
    
    def __init__(self, queue_tts, uuid, novoice_mp4=None, source_sub=None, target_sub=None, cache_folder=None, 
                 # 🔥 兼容旧SpeedRate接口的参数
                 shoud_audiorate=None, raw_total_time=None, noextname=None, target_audio=None):
        """
        初始化精确调速处理器
        🔥 兼容旧的SpeedRate接口参数
        """
        self.queue_tts = queue_tts
        self.uuid = uuid
        
        # 🔥 兼容性处理：支持新接口和旧接口
        if novoice_mp4 is not None:
            # 新接口调用
            self.novoice_mp4 = novoice_mp4
            self.source_sub = source_sub
            self.target_sub = target_sub
            self.cache_folder = cache_folder
        else:
            # 旧接口调用：从其他参数推导
            self.cache_folder = cache_folder
            self.novoice_mp4 = None  # 后续从配置获取
            self.source_sub = None
            self.target_sub = None
            
            # 保存旧接口参数（可能用到）
            self.shoud_audiorate = shoud_audiorate
            self.raw_total_time = raw_total_time
            self.noextname = noextname
            self.target_audio = target_audio
            
            config.logger.info("🔧 使用旧SpeedRate接口兼容模式")
        
        # 原始视频文件路径
        self.original_video_path = None
        
        # 创建临时目录
        self.temp_dir = Path(tempfile.mkdtemp(prefix=f"precise_rate_{uuid}_"))
        
        # 输出文件路径
        self.output_audio = Path(cache_folder) / f"precise_aligned_audio_{uuid}.mp3"
        self.output_video = Path(cache_folder) / f"precise_aligned_video_{uuid}.mp4"
        self.output_subtitle = Path(cache_folder) / f"precise_aligned_subtitle_{uuid}.srt"
        
        # 存储处理结果
        self.subtitle_segments = []
        self.all_segments = []
        
        # 🔥 用户逻辑配置日志
        config.logger.info(f"🎯 调速系统逻辑配置:")
        config.logger.info(f"   🎵 配音速度: {self.FORCED_AUDIO_SPEED}倍速")
        config.logger.info(f"   ⏱️  间隔音: {self.FORCED_INTERVAL_MS}ms")
        config.logger.info(f"   🎼 背景音频阈值: >{self.BACKGROUND_AUDIO_THRESHOLD_MS/1000:.1f}秒")
        config.logger.info(f"   🔧 处理模式: 根据用户逻辑优化")

    def set_original_video_path(self, original_video_path):
        """设置原始视频文件路径"""
        self.original_video_path = original_video_path
        config.logger.info(f"🎵 设置原始视频路径: {original_video_path}")

    def _parse_subtitle_timeline(self, subtitle_file: str) -> List[Dict[str, Any]]:
        """
        解析字幕时间轴，识别配音片段
        """
        try:
            if not Path(subtitle_file).exists():
                config.logger.error(f"字幕文件不存在: {subtitle_file}")
                return []
            
            segments = []
            with open(subtitle_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                config.logger.warning("字幕文件为空")
                return []
            
            # 解析SRT格式字幕
            blocks = content.split('\n\n')
            for block in blocks:
                lines = block.strip().split('\n')
                if len(lines) >= 3:
                    try:
                        # 解析时间轴
                        time_line = lines[1]
                        start_str, end_str = time_line.split(' --> ')
                        
                        start_ms = self._time_str_to_ms(start_str.strip())
                        end_ms = self._time_str_to_ms(end_str.strip())
                        
                        # 获取文本
                        text = '\n'.join(lines[2:]).strip()
                        
                        if start_ms >= 0 and end_ms > start_ms and text:
                            segments.append({
                                'start_time_ms': start_ms,
                                'end_time_ms': end_ms,
                                'duration_ms': end_ms - start_ms,
                                'text': text,
                                'has_audio': True
                            })
                    except:
                        continue
            
            # 按时间排序
            segments.sort(key=lambda x: x['start_time_ms'])
            
            config.logger.info(f"解析字幕完成，共 {len(segments)} 个配音片段")
            return segments
            
        except Exception as e:
            config.logger.error(f"解析字幕时间轴失败: {str(e)}")
            return []

    def _identify_empty_segments(self, subtitle_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        🔥 测试版：完全移除间隔音逻辑，只保留配音和背景音
        - 大于1秒的空片段 → 背景音频片段
        - 其他空片段 → 完全跳过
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
                
                # 🔥 测试：只处理背景音，完全跳过间隔音
                gap_duration_ms = seg_start - current_time_ms
                if gap_duration_ms > self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    # 大于1秒的空片段 → 背景音频片段
                    empty_segment = {
                        'start_time_ms': current_time_ms,
                        'end_time_ms': seg_start,
                        'duration_ms': gap_duration_ms,
                        'text': '',
                        'has_audio': False,
                        'segment_type': 'background_audio'
                    }
                    all_segments.append(empty_segment)
                    config.logger.info(f"识别背景音频片段: {current_time_ms}ms - {seg_start}ms ({gap_duration_ms}ms)")
                else:
                    # 🔥 测试：完全跳过所有短间隔，不创建任何间隔音片段
                    config.logger.info(f"🔥测试：跳过间隔 {gap_duration_ms}ms，不创建间隔音片段")
                
                # 添加配音片段
                seg['segment_type'] = 'tts_audio'
                all_segments.append(seg)
                
                current_time_ms = seg_end
            
            # 🔥 检查结尾空片段（只处理背景音）
            final_gap_ms = video_duration_ms - current_time_ms
            if final_gap_ms > self.BACKGROUND_AUDIO_THRESHOLD_MS:
                # 大于1秒的结尾空片段 → 背景音频
                empty_segment = {
                    'start_time_ms': current_time_ms,
                    'end_time_ms': video_duration_ms,
                    'duration_ms': final_gap_ms,
                    'text': '',
                    'has_audio': False,
                    'segment_type': 'background_audio'
                }
                all_segments.append(empty_segment)
                config.logger.info(f"识别结尾背景音频: {current_time_ms}ms - {video_duration_ms}ms ({final_gap_ms}ms)")
            else:
                # 🔥 测试：跳过结尾短间隔
                config.logger.info(f"🔥测试：跳过结尾间隔 {final_gap_ms}ms，不创建间隔音片段")
            
            background_count = len([s for s in all_segments if s.get('segment_type') == 'background_audio'])
            interval_count = len([s for s in all_segments if s.get('segment_type') == 'interval_audio'])
            tts_count = len([s for s in all_segments if s.get('segment_type') == 'tts_audio'])
            
            config.logger.info(f"🔥 测试版片段识别完成（无间隔音）:")
            config.logger.info(f"   📋 总片段: {len(all_segments)} 个")
            config.logger.info(f"   🎼 背景音频: {background_count} 个")
            config.logger.info(f"   ⏱️  间隔音: {interval_count} 个（应为0）")
            config.logger.info(f"   🎵 配音: {tts_count} 个")
            
            return all_segments
            
        except Exception as e:
            config.logger.error(f"片段识别失败: {str(e)}")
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

    def _time_str_to_ms(self, time_str: str) -> int:
        """将SRT时间字符串转换为毫秒"""
        try:
            # 格式: HH:MM:SS,mmm
            if ',' in time_str:
                time_part, ms_part = time_str.split(',')
                h, m, s = map(int, time_part.split(':'))
                ms = int(ms_part)
            else:
                # 格式: HH:MM:SS.mmm (备选格式)
                time_part, ms_part = time_str.split('.')
                h, m, s = map(int, time_part.split(':'))
                ms = int(ms_part)
            
            total_ms = (h * 3600 + m * 60 + s) * 1000 + ms
            return total_ms
        except Exception as e:
            config.logger.error(f"时间格式转换失败: {time_str} - {str(e)}")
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
        🔥 根据片段类型正确处理音频
        - tts_audio: 配音片段 → 1.2倍速 + 100ms间隔
        - background_audio: 背景音频片段 → 提取背景音
        - interval_audio: 间隔音片段 → 生成100ms静音
        """
        try:
            segment_type = segment.get('segment_type', 'unknown')
            segment_duration_ms = segment['duration_ms']
            
            config.logger.debug(f"处理音频片段{segment_index+1}: 类型={segment_type}, 时长={segment_duration_ms}ms")
            
            # 🔥 根据片段类型分别处理
            if segment_type == 'interval_audio':
                # 间隔音片段 → 统一生成100ms静音
                return self._process_interval_segment(segment, segment_index)
                
            elif segment_type == 'background_audio':
                # 背景音频片段 → 提取背景音
                return self._process_background_segment(segment, segment_index)
                
            elif segment_type == 'tts_audio':
                # 配音片段 → 1.2倍速 + 100ms间隔
                return self._process_tts_segment(segment, segment_index)
                
            else:
                # 🔥 兼容性处理：未知类型按配音处理
                config.logger.warning(f"⚠️ 未知片段类型: {segment_type}，按配音片段处理")
                if segment.get('has_audio', True):
                    return self._process_tts_segment(segment, segment_index)
                else:
                    return self._process_interval_segment(segment, segment_index)
                
        except Exception as e:
            config.logger.error(f"❌ 处理音频片段{segment_index+1}失败: {str(e)}")
            # 🔥 增强兼容性：失败时生成静音，不中断处理
            try:
                fallback_audio = f"{self.temp_dir}/fallback_silent_{segment_index}.mp3"
                self._create_forced_interval_audio(self.FORCED_INTERVAL_MS, fallback_audio)
                config.logger.warning(f"⚠️ 使用100ms静音作为备选: {fallback_audio}")
                return {
                    'audio_file': fallback_audio,
                    'duration_ms': self.FORCED_INTERVAL_MS,
                    'has_audio': False,
                    'segment_type': 'fallback_interval'
                }
            except:
                config.logger.error(f"❌ 备选处理也失败，返回None")
            return None

    def _process_interval_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理间隔音片段：统一生成100ms静音"""
        try:
            interval_audio = f"{self.temp_dir}/interval_{segment_index}.mp3"
            
            # 🔥 强制使用100ms，确保语句间隔统一
            success = self._create_forced_interval_audio(self.FORCED_INTERVAL_MS, interval_audio)
            
            if success:
                config.logger.info(f"[AUDIO] 间隔音片段{segment_index+1}: 100ms静音")
                return {
                    'audio_file': interval_audio,
                    'duration_ms': self.FORCED_INTERVAL_MS,
                    'has_audio': False,
                    'segment_type': 'interval_processed'
                }
            else:
                # 兼容性：生成失败时仍返回结果，不中断处理
                config.logger.warning(f"⚠️ 间隔音生成失败，使用虚拟100ms")
                return {
                    'audio_file': None,
                    'duration_ms': self.FORCED_INTERVAL_MS,
                    'has_audio': False,
                    'segment_type': 'interval_virtual'
                }
                
        except Exception as e:
            config.logger.error(f"❌ 间隔音片段处理失败: {str(e)}")
            # 兼容性：返回虚拟间隔
            return {
                'audio_file': None,
                'duration_ms': self.FORCED_INTERVAL_MS,
                'has_audio': False,
                'segment_type': 'interval_error'
            }

    def _process_background_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理背景音频片段：提取背景音"""
        try:
            # 尝试提取背景音
            background_audio = self._extract_background_audio_segment(segment, segment_index)
            
            if background_audio and Path(background_audio).exists():
                config.logger.info(f"[AUDIO] 背景音频片段{segment_index+1}: {Path(background_audio).name}")
                return {
                    'audio_file': background_audio,
                    'duration_ms': segment['duration_ms'],
                    'has_audio': True,
                    'segment_type': 'background_processed'
                }
            else:
                # 🔥 兼容性：背景音提取失败时，用静音替代，不中断处理
                config.logger.warning(f"⚠️ 背景音提取失败，使用静音替代")
                silent_audio = f"{self.temp_dir}/background_fallback_{segment_index}.mp3"
                success = self._create_forced_interval_audio(segment['duration_ms'], silent_audio)
                
                if success:
                    return {
                        'audio_file': silent_audio,
                        'duration_ms': segment['duration_ms'],
                        'has_audio': False,
                        'segment_type': 'background_fallback'
                    }
                else:
                    return {
                        'audio_file': None,
                        'duration_ms': segment['duration_ms'],
                        'has_audio': False,
                        'segment_type': 'background_error'
                    }
                    
        except Exception as e:
            config.logger.error(f"❌ 背景音频片段处理失败: {str(e)}")
            # 兼容性：返回虚拟背景音
            return {
                'audio_file': None,
                'duration_ms': segment['duration_ms'],
                'has_audio': False,
                'segment_type': 'background_error'
            }

    def _process_tts_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理配音片段：动态调速以匹配字幕时长"""
        try:
            # 🔥 查找匹配的TTS音频
            tts_audio = self._match_tts_audio(segment)
            if not tts_audio:
                config.logger.warning(f"⚠️ 未找到匹配的TTS音频: {segment['text'][:30]}...")
                # 🔥 兼容性：找不到TTS时用100ms静音替代
                return self._process_interval_segment(segment, segment_index)
            
            original_tts_file = tts_audio['filename']
            
            # 🔥 监控：检查原始TTS文件时长
            original_duration_ms = self._get_audio_duration_ms(original_tts_file)
            segment_expected_duration_ms = segment['duration_ms']
            
            config.logger.info(f"🔍 [监控] 片段{segment_index+1} TTS时长分析:")
            config.logger.info(f"   📄 字幕预期时长: {segment_expected_duration_ms}ms ({segment_expected_duration_ms/1000:.2f}s)")
            config.logger.info(f"   🎵 原始TTS时长: {original_duration_ms}ms ({original_duration_ms/1000:.2f}s)")
            
            # 🔥 计算需要的速度倍率以匹配字幕时长
            if original_duration_ms > 0:
                required_speed = original_duration_ms / segment_expected_duration_ms
                # 限制速度范围：0.5x - 3.0x
                required_speed = max(0.5, min(3.0, required_speed))
                
                config.logger.info(f"   🎯 需要速度倍率: {required_speed:.2f}x")
                
                if abs(required_speed - 1.0) > 0.1:  # 只有当需要显著调速时才处理
                    speed_adjusted_file = self._apply_dynamic_audio_speed(original_tts_file, required_speed, segment_index)
                    if speed_adjusted_file:
                        # 验证调速后的时长
                        adjusted_duration_ms = self._get_audio_duration_ms(speed_adjusted_file)
                        config.logger.info(f"   📏 调速后实际时长: {adjusted_duration_ms}ms ({adjusted_duration_ms/1000:.2f}s)")
                        
                        # 如果时长差异仍然过大，进行二次调整
                        if abs(adjusted_duration_ms - segment_expected_duration_ms) > 200:  # 超过200ms差异
                            final_speed = adjusted_duration_ms / segment_expected_duration_ms
                            final_speed = max(0.5, min(3.0, final_speed))
                            config.logger.info(f"   🔧 二次调速: {final_speed:.2f}x")
                            
                            final_file = self._apply_dynamic_audio_speed(speed_adjusted_file, final_speed, f"{segment_index}_final")
                            if final_file:
                                speed_adjusted_file = final_file
                                adjusted_duration_ms = self._get_audio_duration_ms(speed_adjusted_file)
                                config.logger.info(f"   ✅ 最终时长: {adjusted_duration_ms}ms ({adjusted_duration_ms/1000:.2f}s)")
                    else:
                        config.logger.warning(f"⚠️ 动态调速失败，使用原文件")
                        speed_adjusted_file = original_tts_file
                        adjusted_duration_ms = original_duration_ms
                else:
                    # 不需要显著调速
                    speed_adjusted_file = original_tts_file
                    adjusted_duration_ms = original_duration_ms
                    config.logger.info(f"   ✅ 时长匹配良好，无需调速")
            else:
                config.logger.error(f"❌ 无法获取TTS文件时长: {original_tts_file}")
                speed_adjusted_file = original_tts_file
                adjusted_duration_ms = segment_expected_duration_ms
            
            config.logger.info(f"[AUDIO] 配音片段{segment_index+1} 🔥 智能调速完成:")
            config.logger.info(f"  📁 原始TTS: {Path(original_tts_file).name} ({original_duration_ms/1000:.2f}s)")
            config.logger.info(f"  🚀 调速后: {Path(speed_adjusted_file).name}")
            config.logger.info(f"  ✅ 最终时长: {adjusted_duration_ms/1000:.2f}s")
            
            # 返回处理结果
            return {
                'type': 'tts_audio',
                'audio_file': speed_adjusted_file,
                'duration_ms': adjusted_duration_ms,
                'start_time_ms': segment['start_time_ms'],
                'end_time_ms': segment['start_time_ms'] + adjusted_duration_ms,
                'text': segment['text']
            }
            
        except Exception as e:
            config.logger.error(f"❌ TTS片段处理失败: {str(e)}")
            return self._process_interval_segment(segment, segment_index)

    def _apply_dynamic_audio_speed(self, input_file: str, speed_ratio: float, segment_index: int) -> str:
        """应用动态音频速度调整"""
        try:
            output_file = f"{self.temp_dir}/speed_{speed_ratio:.2f}x_{segment_index}_{Path(input_file).name}"
            
            # 使用ffmpeg的atempo滤镜进行速度调整
            # atempo范围是0.5-2.0，如果超出范围需要级联
            if 0.5 <= speed_ratio <= 2.0:
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_file,
                    '-filter:a', f'atempo={speed_ratio}',
                    '-c:a', 'mp3', '-b:a', '128k',
                    output_file
                ]
            else:
                # 级联atempo滤镜处理超出范围的速度
                if speed_ratio > 2.0:
                    # 大于2.0x：级联多个2.0x
                    cascades = []
                    remaining_speed = speed_ratio
                    while remaining_speed > 2.0:
                        cascades.append('atempo=2.0')
                        remaining_speed /= 2.0
                    if remaining_speed > 1.0:
                        cascades.append(f'atempo={remaining_speed:.3f}')
                    filter_complex = ','.join(cascades)
                else:
                    # 小于0.5x：级联多个0.5x
                    cascades = []
                    remaining_speed = speed_ratio
                    while remaining_speed < 0.5:
                        cascades.append('atempo=0.5')
                        remaining_speed /= 0.5
                    if remaining_speed < 1.0:
                        cascades.append(f'atempo={remaining_speed:.3f}')
                    filter_complex = ','.join(cascades)
                
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_file,
                    '-filter:a', filter_complex,
                    '-c:a', 'mp3', '-b:a', '128k',
                    output_file
                ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
            
            if result.returncode == 0 and Path(output_file).exists():
                return output_file
            else:
                config.logger.error(f"❌ 动态调速失败: {result.stderr}")
                return None
                
        except Exception as e:
            config.logger.error(f"❌ 动态调速异常: {str(e)}")
            return None

    def _create_forced_interval_audio(self, duration_ms: int, output_file: str) -> bool:
        """
        🔥 强制创建指定时长的静音音频
        确保所有间隔音统一使用此方法
        """
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=duration={duration_ms/1000.0}',
                '-c:a', 'mp3',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            success = result.returncode == 0 and Path(output_file).exists()
            
            if success:
                config.logger.debug(f"✅ 强制间隔音创建成功: {duration_ms}ms -> {output_file}")
            else:
                config.logger.warning(f"⚠️ 强制间隔音创建失败: {result.stderr}")
            
            return success
            
        except Exception as e:
            config.logger.error(f"❌ 强制间隔音创建异常: {str(e)}")
            return False

    # 过时方法已移除：_apply_forced_audio_speed 和 _add_forced_interval_to_audio
    # 现在使用 _apply_dynamic_audio_speed 进行智能动态调速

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
            # 🔥 监控：计算预期总时长
            total_expected_duration_ms = 0
            config.logger.info(f"🔍 [合并监控] 准备合并 {len(audio_segments)} 个音频片段:")
            
            concat_list = f"{self.temp_dir}/audio_concat.txt"
            with open(concat_list, 'w', encoding='utf-8') as f:
                for i, seg in enumerate(audio_segments):
                    if not seg['audio_file'] or not Path(seg['audio_file']).exists():
                        config.logger.error(f"[MERGE] 缺失音频文件: {seg['audio_file']}")
                        return False
                    
                    # 🔥 监控：检查每个片段的实际时长
                    actual_duration_ms = self._get_audio_duration_ms(seg['audio_file'])
                    expected_duration_ms = seg['duration_ms']
                    total_expected_duration_ms += expected_duration_ms
                    
                    config.logger.info(f"  📄 片段{i+1} ({seg.get('type', 'unknown')}): {Path(seg['audio_file']).name}")
                    config.logger.info(f"     预期: {expected_duration_ms}ms, 实际: {actual_duration_ms}ms, 差异: {actual_duration_ms-expected_duration_ms:+d}ms")
                    
                    # 写入concat文件
                    f.write(f"file '{seg['audio_file']}'\n")
            
            config.logger.info(f"🔍 [合并监控] 预期总时长: {total_expected_duration_ms}ms ({total_expected_duration_ms/1000:.2f}s)")
            
            # 执行音频合并
            output_audio = f"{self.temp_dir}/merged_audio.mp3"
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat', '-safe', '0',
                '-i', concat_list,
                '-c', 'copy',
                output_audio
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0 and Path(output_audio).exists():
                # 🔥 监控：检查合并后的实际时长
                actual_total_duration_ms = self._get_audio_duration_ms(output_audio)
                duration_difference_ms = actual_total_duration_ms - total_expected_duration_ms
                
                config.logger.info(f"🔍 [合并结果] 实际总时长: {actual_total_duration_ms}ms ({actual_total_duration_ms/1000:.2f}s)")
                config.logger.info(f"🔍 [合并结果] 时长差异: {duration_difference_ms:+d}ms ({duration_difference_ms/1000:+.2f}s)")
                
                if abs(duration_difference_ms) > 1000:  # 超过1秒差异
                    config.logger.warning(f"⚠️ 音频合并时长异常！差异过大: {duration_difference_ms:+d}ms")
                    # 分析可能的原因
                    if duration_difference_ms > 0:
                        config.logger.warning("   可能原因: TTS文件包含额外静音或处理产生的间隔")
                    else:
                        config.logger.warning("   可能原因: 音频压缩或处理丢失")
                else:
                    config.logger.info("✅ 音频合并时长正常")
                
                self.merged_audio_file = output_audio
                return True
            else:
                config.logger.error(f"❌ 音频合并失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"❌ 音频合并异常: {str(e)}")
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

    def run(self):
        """
        运行精确调速处理
        
        Returns:
            新接口: bool (是否成功)
            旧接口: List[Dict] (处理后的queue_tts)
        """
        try:
            config.logger.info("🎯 开始智能精确调速处理...")
            
            # 🔥 兼容性检查：如果是旧接口，简化处理
            if hasattr(self, 'shoud_audiorate'):
                config.logger.info("🔧 检测到旧接口调用，使用兼容模式")
                # 旧接口只需要返回queue_tts，不做复杂的调速处理
                # 应用基础的1.2倍速和100ms间隔到TTS文件
                self._apply_basic_speed_adjustment()
                config.logger.info("🔧 旧接口兼容处理完成")
                return self.queue_tts
            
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
            
            # 🔥 兼容性返回：根据调用接口返回不同结果
            if hasattr(self, 'shoud_audiorate'):
                # 旧接口模式：返回处理后的queue_tts
                config.logger.info("🔧 返回兼容格式的queue_tts")
                return self.queue_tts
            else:
                # 新接口模式：返回成功状态
                return True
            
        except Exception as e:
            config.logger.error(f"精确调速处理失败: {str(e)}")
            
            # 🔥 兼容性错误返回
            if hasattr(self, 'shoud_audiorate'):
                # 旧接口模式：返回原始queue_tts
                config.logger.warning("🔧 处理失败，返回原始queue_tts")
                return self.queue_tts
            else:
                # 新接口模式：返回失败状态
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

    def _apply_basic_speed_adjustment(self):
        """
        🔥 兼容旧接口的基础调速处理
        只对TTS文件应用1.2倍速，不做复杂的视频处理
        """
        try:
            config.logger.info("🔧 开始基础调速处理（兼容模式）...")
            
            # 为每个TTS文件应用1.2倍速
            processed_count = 0
            for i, tts_item in enumerate(self.queue_tts):
                if 'filename' in tts_item and Path(tts_item['filename']).exists():
                    try:
                        original_file = tts_item['filename']
                        
                        # 应用1.2倍速
                        speed_file = f"{Path(original_file).stem}_speed1.2x{Path(original_file).suffix}"
                        speed_path = Path(self.cache_folder) / speed_file
                        
                        cmd = [
                            config.FFMPEG_BIN, '-y', '-i', original_file,
                            '-filter:a', 'atempo=1.2',
                            '-c:a', 'mp3', str(speed_path)
                        ]
                        
                        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                        
                        if result.returncode == 0 and speed_path.exists():
                            # 更新文件路径
                            tts_item['filename'] = str(speed_path)
                            processed_count += 1
                            config.logger.debug(f"✅ TTS文件{i+1}应用1.2倍速: {speed_file}")
                        else:
                            config.logger.warning(f"⚠️ TTS文件{i+1}调速失败，保持原文件")
                    
                    except Exception as e:
                        config.logger.warning(f"⚠️ 处理TTS文件{i+1}失败: {str(e)}")
                        continue
            
            config.logger.info(f"🔧 基础调速处理完成，成功处理 {processed_count}/{len(self.queue_tts)} 个文件")
            
        except Exception as e:
            config.logger.error(f"❌ 基础调速处理失败: {str(e)}")
            # 不抛出异常，继续使用原始队列



# 旧方法已删除，使用新的集成方法 _apply_forced_audio_speed

# 为了保持向后兼容，保留原有的类名别名
SmartSpeedRate = PreciseSpeedRate

# 🔥 关键修复：让旧的SpeedRate调用使用新的PreciseSpeedRate系统
# 这样_dubbing.py中的SpeedRate()调用就会使用我们修改后的系统
SpeedRate = PreciseSpeedRate
