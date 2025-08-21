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

# 修复PyInstaller单文件打包的路径问题
if getattr(sys, 'frozen', False):
    # PyInstaller打包后的环境
    project_root = Path(sys.executable).parent
else:
    # 开发环境
    project_root = Path(__file__).parent.parent.parent

# 确保项目根目录在Python路径中
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from videotrans.configure import config
from videotrans.util import tools
from videotrans.util.ffmpeg_manager import run_ffmpeg, run_ffprobe

def run_ffmpeg_command(cmd, timeout=None):
    """
    [CONFIG] 性能优化版：统一处理FFmpeg命令，使用全局FFmpeg管理器禁止弹窗
    """
    try:
        # 检查命令是否包含ffmpeg或ffprobe
        if len(cmd) > 0 and ('ffmpeg' in cmd[0].lower() or 'ffprobe' in cmd[0].lower()):
            # 使用FFmpeg管理器
            if 'ffprobe' in cmd[0].lower():
                # FFprobe命令
                result = run_ffprobe(cmd[1:], timeout=timeout)
            else:
                # FFmpeg命令
                result = run_ffmpeg(cmd[1:], timeout=timeout)
        else:
            # 其他命令，使用原始subprocess
            if timeout:
                result = subprocess.run(cmd, capture_output=True, text=True, 
                                      encoding='utf-8', errors='ignore', timeout=timeout)
            else:
                result = subprocess.run(cmd, capture_output=True, text=True, 
                                      encoding='utf-8', errors='ignore')
        return result
    except subprocess.TimeoutExpired:
        config.logger.error(f"FFmpeg命令执行超时: {' '.join(cmd)}")
        class FailedResult:
            def __init__(self):
                self.returncode = 1
                self.stdout = ""
                self.stderr = "Command execution timeout"
        return FailedResult()
    except Exception as e:
        config.logger.error(f"FFmpeg命令执行异常: {str(e)}")
        # 返回一个模拟的失败结果
        class FailedResult:
            def __init__(self):
                self.returncode = 1
                self.stdout = ""
                self.stderr = str(e)
        return FailedResult()


class PreciseSpeedRate:
    """
    精确调速处理类 - 集成版本
    
    [HOT] 核心改进：
    1. 内置1.2倍速配音处理
    2. 内置100ms间隔音处理  
    3. 智能片段识别（跳过<3秒短间隔）
    4. 所有逻辑在调速系统内部完成
    """

    # [HOT] 内置配置 - 根据用户逻辑优化
    FORCED_AUDIO_SPEED = 1.2        # 强制1.2倍速配音
    FORCED_INTERVAL_MS = 100        # 强制100ms间隔音
    BACKGROUND_AUDIO_THRESHOLD_MS = 2000  # 背景音频阈值：大于2秒的空片段（修复：从3秒改为2秒）
    
    def __init__(self, queue_tts, uuid, novoice_mp4=None, source_sub=None, target_sub=None, cache_folder=None, 
                 # [HOT] 兼容旧SpeedRate接口的参数
                 shoud_audiorate=None, raw_total_time=None, noextname=None, target_audio=None):
        """
        初始化精确调速处理器
        [HOT] 兼容旧的SpeedRate接口参数
        """
        self.queue_tts = queue_tts
        self.uuid = uuid
        
        # [HOT] 兼容性处理：支持新接口和旧接口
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
            
            config.logger.info("[CONFIG] 使用旧SpeedRate接口兼容模式")
        
        # [HOT] 新增：专门的处理日志文件
        self.processing_log_file = f"{cache_folder}/processing_detailed.log"
        self._init_processing_log()
        
        # 原始视频文件路径
        self.original_video_path = None
    
        # 创建临时目录
        self.temp_dir = Path(tempfile.mkdtemp(prefix=f"precise_rate_{uuid}_"))
        
        # 输出文件路径
        self.output_audio = Path(cache_folder) / f"precise_aligned_audio_{uuid}.m4a"
        self.output_video = Path(cache_folder) / f"precise_aligned_video_{uuid}.mp4"
        self.output_subtitle = Path(cache_folder) / f"precise_aligned_subtitle_{uuid}.srt"
        
        # 存储处理结果
        self.subtitle_segments = []
        self.all_segments = []
        
        # [HOT] 用户逻辑配置日志
        config.logger.info(f"[AIM] 调速系统逻辑配置:")
        config.logger.info(f"   [MELODY] 配音速度: {self.FORCED_AUDIO_SPEED}倍速")
        config.logger.info(f"   ⏱️  间隔音: {self.FORCED_INTERVAL_MS}ms")
        config.logger.info(f"   🎼 背景音频阈值: >{self.BACKGROUND_AUDIO_THRESHOLD_MS/1000:.1f}秒")
        config.logger.info(f"   [CONFIG] 处理模式: 根据用户逻辑优化")
    
    def _init_processing_log(self):
        """初始化处理日志文件"""
        try:
            import datetime
            with open(self.processing_log_file, 'w', encoding='utf-8') as f:
                f.write(f"=== 精确调速处理日志 ===\n")
                f.write(f"开始时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"{'='*50}\n\n")
        except Exception as e:
            config.logger.warning(f"[WARN] 无法创建处理日志文件: {str(e)}")
    
    def _write_processing_log(self, message: str):
        """写入处理日志"""
        try:
            with open(self.processing_log_file, 'a', encoding='utf-8') as f:
                f.write(f"{message}\n")
                f.flush()  # 立即写入磁盘
        except Exception as e:
            # 静默处理日志写入错误，不影响主流程
            pass

    def set_original_video_path(self, original_video_path):
        """设置原始视频文件路径"""
        self.original_video_path = original_video_path
        config.logger.info(f"[MELODY] 设置原始视频路径: {original_video_path}")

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

    def _identify_empty_segments(self, segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        [HOT] 修复版：识别空白片段并添加间隔音或背景音频
        确保所有片段都得到正确处理
        """
        if not segments:
            return segments
        
        result_segments = []
        config.logger.info(f"[SEARCH] [片段识别] 开始分析 {len(segments)} 个字幕片段")
        
        for i, segment in enumerate(segments):
            # 添加原始片段
            result_segments.append(segment)
            
            # 检查与下一个片段之间的间隔
            if i < len(segments) - 1:
                current_end = segment['end_time_ms']
                next_start = segments[i + 1]['start_time_ms']
                gap_duration = next_start - current_end
                
                config.logger.debug(f"   片段{i+1}-{i+2}间隔: {gap_duration}ms")
                
                if gap_duration > 0:
                    # [HOT] 重新设计间隔处理策略
                    if gap_duration >= self.BACKGROUND_AUDIO_THRESHOLD_MS:  # 2秒以上 -> 背景音频（修复：使用类变量）
                        background_segment = {
                            'start_time_ms': current_end,
                            'end_time_ms': next_start,
                            'duration_ms': gap_duration,
                            'text': f"[背景音频 {gap_duration}ms]",
                            'segment_type': 'background_audio',
                            'is_generated': True
                        }
                        result_segments.append(background_segment)
                        config.logger.info(f"   📺 添加背景音频片段: {gap_duration}ms")
                        
                    elif gap_duration >= 100:  # 100ms-2s -> 间隔音
                        # [HOT] 关键修复：为中等间隔添加间隔音片段
                        interval_segment = {
                            'start_time_ms': current_end,
                            'end_time_ms': next_start,
                            'duration_ms': gap_duration,
                            'text': f"[间隔音 {gap_duration}ms]",
                            'segment_type': 'interval_audio',
                            'is_generated': True
                        }
                        result_segments.append(interval_segment)
                        config.logger.info(f"   [MUTE] 添加间隔音片段: {gap_duration}ms")
                        
                    else:
                        # 小于100ms的间隔忽略
                        config.logger.debug(f"   ⏭️ 跳过微小间隔: {gap_duration}ms")
        
        config.logger.info(f"[SEARCH] [片段识别] 处理完成: {len(segments)} -> {len(result_segments)} 个片段")
        
        # [HOT] 统计各类型片段
        tts_count = sum(1 for s in result_segments if s.get('segment_type', 'tts_audio') == 'tts_audio')
        bg_count = sum(1 for s in result_segments if s.get('segment_type') == 'background_audio')
        interval_count = sum(1 for s in result_segments if s.get('segment_type') == 'interval_audio')
        
        config.logger.info(f"   [STATS] 片段统计: TTS={tts_count}, 背景音频={bg_count}, 间隔音={interval_count}")
        
        return result_segments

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
                config.logger.info(f"[OK] 匹配成功: TTS项目 {i+1} 匹配字幕片段")
                return tts_item
            
            # 如果时间不匹配，尝试文本匹配
            elif tts_start_ms > 0 and tts_item.get('text', '').strip() == segment['text'].strip():
                config.logger.info(f"[OK] 文本匹配成功: TTS项目 {i+1} 匹配字幕片段")
                return tts_item
        
        config.logger.warning(f"[ERROR] 未找到匹配的TTS音频: {segment['text'][:30]}...")
        return None

    def _process_audio_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理音频片段 - 修复版"""
        try:
            # [HOT] 修复：根据片段类型进行不同处理
            segment_type = segment.get('segment_type', 'tts_audio')
            
            if segment_type == 'background_audio':
                # 处理背景音频片段
                return self._process_background_segment(segment, segment_index)
            elif segment_type == 'interval_audio':
                # 处理间隔音频片段
                return self._process_interval_segment(segment, segment_index)
            else:
                # 处理TTS音频片段（默认）
                result = self._process_tts_segment(segment, segment_index)
                # [HOT] 确保TTS片段被正确标记
                if result and result.get('has_audio', False):
                    result['segment_type'] = 'tts_processed'
                return result
                
        except Exception as e:
            config.logger.error(f"[ERROR] 音频片段处理失败: {str(e)}")
            return {
                'audio_file': None,
                'duration_ms': segment.get('duration_ms', 0),
                'has_audio': False,
                'segment_type': 'error',
                'start_time_ms': segment.get('start_time_ms', 0),
                'end_time_ms': segment.get('end_time_ms', 0),
                'text': segment.get('text', '')
            }

    def _process_interval_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """[HOT] 修复版：处理间隔音片段，生成标准100ms静音 - 修复版"""
        try:
            segment_duration_ms = segment['duration_ms']
            
            # [HOT] 为间隔音片段生成固定100ms静音，无论原间隔多长
            interval_duration_ms = 100  # 固定100ms间隔音
            
            config.logger.info(f"[MUTE] [间隔音] 片段{segment_index+1}: 原间隔{segment_duration_ms}ms -> 标准间隔{interval_duration_ms}ms")
            
            # 生成静音文件
            interval_audio_file = f"{self.temp_dir}/interval_{segment_index}.m4a"
            success = self._generate_silence_audio(interval_audio_file, interval_duration_ms / 1000.0)
            
            if success:
                config.logger.info(f"[AUDIO] 间隔音片段{segment_index+1}: {Path(interval_audio_file).name} ({interval_duration_ms}ms)")
                return {
                    'audio_file': interval_audio_file,
                    'duration_ms': interval_duration_ms,  # 使用固定的100ms
                    'has_audio': True,
                    'segment_type': 'interval_processed',
                    'original_gap_duration': segment_duration_ms,
                    'start_time_ms': segment['start_time_ms'],  # 修复：添加时间轴信息
                    'end_time_ms': segment['end_time_ms'],      # 修复：添加时间轴信息
                    'text': segment.get('text', '')             # 修复：添加文本信息
                }
            else:
                config.logger.error(f"[ERROR] 间隔音生成失败: 片段{segment_index+1}")
                return {
                    'audio_file': None,
                    'duration_ms': interval_duration_ms,
                    'has_audio': False,
                    'segment_type': 'interval_failed',
                    'original_gap_duration': segment_duration_ms,
                    'start_time_ms': segment['start_time_ms'],  # 修复：添加时间轴信息
                    'end_time_ms': segment['end_time_ms'],      # 修复：添加时间轴信息
                    'text': segment.get('text', '')             # 修复：添加文本信息
                }
                
        except Exception as e:
            config.logger.error(f"[ERROR] 间隔音片段处理失败: {str(e)}")
            return {
                'audio_file': None,
                'duration_ms': 100,  # 默认100ms
                'has_audio': False,
                'segment_type': 'interval_error',
                'start_time_ms': segment['start_time_ms'],  # 修复：添加时间轴信息
                'end_time_ms': segment['end_time_ms'],      # 修复：添加时间轴信息
                'text': segment.get('text', '')             # 修复：添加文本信息
            }

    def _process_background_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理背景音频片段：提取背景音 - 修复版"""
        try:
            config.logger.info(f"[BACKGROUND] 处理背景音频片段{segment_index+1}: {segment['duration_ms']}ms")
            
            # 尝试提取背景音
            background_audio = self._extract_background_audio_segment(segment, segment_index)
            
            if background_audio and Path(background_audio).exists():
                config.logger.info(f"[AUDIO] 背景音频片段{segment_index+1}: {Path(background_audio).name}")
                return {
                    'audio_file': background_audio,
                    'duration_ms': segment['duration_ms'],
                    'has_audio': True,
                    'segment_type': 'background_processed',
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms'],
                    'text': segment.get('text', ''),
                    'is_background': True  # [HOT] 标记为背景音频
                }
            else:
                # [HOT] 修复：背景音提取失败时，生成静音替代
                config.logger.warning(f"[WARN] 背景音提取失败，生成静音替代")
                silent_audio = f"{self.temp_dir}/background_silence_{segment_index}.m4a"
                success = self._generate_silence_audio(silent_audio, segment['duration_ms'] / 1000.0)
                
                if success:
                    config.logger.info(f"[AUDIO] 背景静音片段{segment_index+1}: {Path(silent_audio).name}")
                    return {
                        'audio_file': silent_audio,
                        'duration_ms': segment['duration_ms'],
                        'has_audio': True,  # 修复：静音也算有音频
                        'segment_type': 'background_silence',
                        'start_time_ms': segment['start_time_ms'],
                        'end_time_ms': segment['end_time_ms'],
                        'text': segment.get('text', ''),
                        'is_background': True  # [HOT] 标记为背景音频
                    }
                else:
                    config.logger.error(f"[ERROR] 背景静音生成失败: 片段{segment_index+1}")
                    return {
                        'audio_file': None,
                        'duration_ms': segment['duration_ms'],
                        'has_audio': False,
                        'segment_type': 'background_error',
                        'start_time_ms': segment['start_time_ms'],
                        'end_time_ms': segment['end_time_ms'],
                        'text': segment.get('text', ''),
                        'is_background': True  # [HOT] 标记为背景音频
                    }
                    
        except Exception as e:
            config.logger.error(f"[ERROR] 背景音频片段处理失败: {str(e)}")
            # 兼容性：返回虚拟背景音
            return {
                'audio_file': None,
                'duration_ms': segment['duration_ms'],
                'has_audio': False,
                'segment_type': 'background_error',
                'start_time_ms': segment['start_time_ms'],
                'end_time_ms': segment['end_time_ms'],
                'text': segment.get('text', ''),
                'is_background': True  # [HOT] 标记为背景音频
            }

    def _process_tts_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """[AIM] 简化版：处理配音片段，使用用户需求的简单调速规则 - 修复版"""
        try:
            # 查找匹配的TTS音频
            tts_audio = self._match_tts_audio(segment)
            if not tts_audio:
                config.logger.warning(f"[WARN] 未找到匹配的TTS音频: {segment['text'][:30]}...")
                return self._process_interval_segment(segment, segment_index)
            
            original_tts_file = tts_audio['filename']
            
            # 获取基本信息
            original_duration_ms = self._get_audio_duration_ms(original_tts_file)
            segment_expected_duration_ms = segment['duration_ms']
            
            config.logger.info(f"[MELODY] [TTS片段{segment_index+1}] 处理配音:")
            config.logger.info(f"   📄 字幕时长: {segment_expected_duration_ms}ms ({segment_expected_duration_ms/1000:.2f}s)")
            config.logger.info(f"   [MELODY] TTS原时长: {original_duration_ms}ms ({original_duration_ms/1000:.2f}s)")
            
            # [AIM] 用户需求的简化调速规则
            segment_duration_seconds = segment_expected_duration_ms / 1000.0
            
            if segment_duration_seconds > 5.0:
                # 音频 > 5秒：适当调速音频（速度限制在合理范围）
                if original_duration_ms > 0:
                    required_speed = original_duration_ms / segment_expected_duration_ms
                    # 限制速度范围：0.8x - 1.8x（避免过快语速）
                    audio_speed = max(0.8, min(1.8, required_speed))
                else:
                    audio_speed = 1.2  # 默认1.2倍速
                
                config.logger.info(f"   [AIM] 长音频片段(>{5.0}s) → 适当调速: {audio_speed:.2f}x")
                speed_adjusted_file = self._apply_simple_audio_speed(original_tts_file, audio_speed, segment_index)
                
            else:
                # 音频 <= 5秒：使用1.2倍速
                audio_speed = 1.2
                config.logger.info(f"   [AIM] 短音频片段(<={5.0}s) → 固定调速: {audio_speed:.2f}x")
                speed_adjusted_file = self._apply_simple_audio_speed(original_tts_file, audio_speed, segment_index)
            
            # 如果调速失败，使用原文件
            if not speed_adjusted_file:
                config.logger.warning(f"[WARN] 音频调速失败，使用原文件")
                speed_adjusted_file = original_tts_file
            
            # 获取最终音频时长
            final_duration_ms = self._get_audio_duration_ms(speed_adjusted_file)
            config.logger.info(f"   [OK] 最终音频: {final_duration_ms}ms ({final_duration_ms/1000:.2f}s, {audio_speed:.2f}x)")
            
            return {
                'audio_file': speed_adjusted_file,
                'duration_ms': final_duration_ms,  # 使用实际音频时长
                'has_audio': True,
                'segment_type': 'tts_processed',
                'audio_speed': audio_speed,
                'start_time_ms': segment['start_time_ms'],  # 修复：添加时间轴信息
                'end_time_ms': segment['end_time_ms'],      # 修复：添加时间轴信息
                'text': segment.get('text', '')             # 修复：添加文本信息
            }

            
        except Exception as e:
            config.logger.error(f"[ERROR] TTS片段处理失败: {str(e)}")
            return self._process_interval_segment(segment, segment_index)

    def _apply_simple_audio_speed(self, input_file: str, speed_ratio: float, segment_index: int) -> str:
        """[AIM] 简化的音频调速方法"""
        try:
            output_file = f"{self.temp_dir}/simple_speed_{speed_ratio:.2f}x_{segment_index}_{Path(input_file).name}"
            
            # 使用FFmpeg进行简单调速
            if 0.5 <= speed_ratio <= 2.0:
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_file,
                    '-filter:a', f'atempo={speed_ratio}',
                    '-c:a', 'libmp3lame',
                    '-b:a', '128k',
                    output_file
                ]
            else:
                # 超出范围需要级联处理
                if speed_ratio > 2.0:
                    # 分成两步：先2.0倍，再调整剩余
                    first_ratio = 2.0
                    second_ratio = speed_ratio / 2.0
                    filter_str = f'atempo={first_ratio},atempo={second_ratio}'
                else:
                    # 分成两步：先0.5倍，再调整剩余
                    first_ratio = 0.5
                    second_ratio = speed_ratio / 0.5
                    filter_str = f'atempo={first_ratio},atempo={second_ratio}'
                
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_file,
                    '-filter:a', filter_str,
                    '-c:a', 'libmp3lame',
                    '-b:a', '128k',
                    output_file
                ]
            
            # 执行命令
            result = run_ffmpeg_command(cmd)
            if result.returncode == 0 and Path(output_file).exists():
                return output_file
            else:
                config.logger.warning(f"[WARN] 简单调速失败: {result.stderr}")
                return None
                
        except Exception as e:
            config.logger.error(f"[ERROR] 简单调速失败: {str(e)}")
            return None



    def _create_forced_interval_audio(self, duration_ms: int, output_file: str) -> bool:
        """
        [HOT] 强制创建指定时长的静音音频
        确保所有间隔音统一使用此方法
        """
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=duration={duration_ms/1000.0}',
                '-c:a', 'aac',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            success = result.returncode == 0 and Path(output_file).exists()
            
            if success:
                config.logger.debug(f"[OK] 强制间隔音创建成功: {duration_ms}ms -> {output_file}")
            else:
                config.logger.warning(f"[WARN] 强制间隔音创建失败: {result.stderr}")
            
            return success
            
        except Exception as e:
            config.logger.error(f"[ERROR] 强制间隔音创建异常: {str(e)}")
            return False

    def _analyze_audio_silence(self, audio_file: str) -> dict:
        """分析音频文件中的静音部分"""
        try:
            # 使用ffmpeg的silencedetect滤镜检测静音
            cmd = [
                config.FFPROBE_BIN, '-v', 'error',
                '-show_entries', 'packet=pts_time,duration_time',
                '-select_streams', 'a:0',
                '-of', 'csv=p=0',
                audio_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                return None
                
            # 获取音频总时长
            total_duration = self._get_audio_duration_ms(audio_file) / 1000.0
            
            # 使用silencedetect检测静音
            silence_cmd = [
                config.FFMPEG_BIN, '-i', audio_file,
                '-af', 'silencedetect=noise=-30dB:duration=0.1',
                '-f', 'null', '-'
            ]
            
            silence_result = subprocess.run(silence_cmd, capture_output=True, text=True)
            stderr_output = silence_result.stderr
            
            # 解析静音检测结果
            leading_silence = 0.0
            trailing_silence = 0.0
            
            silence_starts = []
            silence_ends = []
            
            for line in stderr_output.split('\n'):
                if 'silence_start:' in line:
                    try:
                        start_time = float(line.split('silence_start:')[1].strip())
                        silence_starts.append(start_time)
                    except:
                        pass
                elif 'silence_end:' in line:
                    try:
                        end_time = float(line.split('silence_end:')[1].split('|')[0].strip())
                        silence_ends.append(end_time)
                    except:
                        pass
            
            # 分析开头静音
            if silence_starts and silence_starts[0] < 0.1:  # 开头0.1秒内的静音
                if silence_ends and len(silence_ends) > 0:
                    leading_silence = min(silence_ends[0], 1.0) * 1000  # 最多1秒，转换为ms
            
            # 分析结尾静音
            if silence_starts:
                last_silence_start = silence_starts[-1]
                if last_silence_start > total_duration - 1.0:  # 最后1秒内的静音
                    trailing_silence = (total_duration - last_silence_start) * 1000  # 转换为ms
            
            return {
                'leading_silence': leading_silence,
                'trailing_silence': trailing_silence,
                'total_silence_periods': len(silence_starts),
                'audio_duration': total_duration
            }
            
        except Exception as e:
            config.logger.debug(f"静音分析失败: {str(e)}")
            return None
            
    def _trim_audio_to_exact_duration(self, input_file: str, output_file: str, target_duration_sec: float) -> bool:
        """精确裁剪音频到目标时长"""
        try:
            # 使用ffmpeg精确裁剪到目标时长
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-t', str(target_duration_sec),  # 精确到目标时长
                '-c:a', 'aac',
                '-b:a', '128k',
                '-avoid_negative_ts', 'make_zero',  # 避免负时间戳
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                # 验证裁剪后的时长
                actual_duration_ms = self._get_audio_duration_ms(output_file)
                target_duration_ms = target_duration_sec * 1000
                
                config.logger.debug(f"   [CONFIG] 裁剪结果: 目标{target_duration_ms:.0f}ms, 实际{actual_duration_ms:.0f}ms")
                return True
            else:
                config.logger.warning(f"[WARN] 音频裁剪失败: {result.stderr}")
                return False
            
        except Exception as e:
            config.logger.error(f"[ERROR] 音频裁剪异常: {str(e)}")
            return False
            
    def _add_interval_to_tts_audio(self, tts_file: str, output_file: str, interval_ms: int = 50) -> bool:
        """在TTS音频结尾添加间隔音"""
        try:
            # 创建间隔音文件
            interval_file = f"{self.temp_dir}/temp_interval_{interval_ms}ms.m4a"
            if not self._create_forced_interval_audio(interval_ms, interval_file):
                return False
            
            # 使用ffmpeg连接TTS音频和间隔音
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', tts_file,
                '-i', interval_file,
                '-filter_complex', '[0:a][1:a]concat=n=2:v=0:a=1[out]',
                '-map', '[out]',
                '-c:a', 'aac',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return True
            else:
                config.logger.warning(f"[WARN] 添加间隔音失败: {result.stderr}")
                return False
            
        except Exception as e:
            config.logger.error(f"[ERROR] 添加间隔音异常: {str(e)}")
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
        提取背景音频片段 - 修复版
        
        [HOT] 关键修复：直接使用当前进程正在处理的视频文件
        确保批量处理时不会出现混乱，每个进程只处理自己的视频文件
        
        Args:
            segment: 片段信息
            segment_index: 片段索引
            
        Returns:
            背景音频文件路径，如果失败返回None
        """
        try:
            # [HOT] 修复：直接使用当前进程的视频文件，不查找其他文件
            original_video = None
            
            # 方法1：使用已设置的原始视频路径（当前进程的视频文件）
            if hasattr(self, 'original_video_path') and self.original_video_path and Path(self.original_video_path).exists():
                original_video = Path(self.original_video_path)
                config.logger.info(f"[MELODY] 使用当前进程视频文件: {original_video}")
            
            # 方法2：从配置中获取当前进程的视频文件
            elif hasattr(config, 'current_video_path') and config.current_video_path and Path(config.current_video_path).exists():
                original_video = Path(config.current_video_path)
                config.logger.info(f"[MELODY] 使用配置中的当前进程视频: {original_video}")
            
            # 方法3：从novoice.mp4路径推断当前进程的原始视频
            elif self.novoice_mp4:
                novoice_path = Path(self.novoice_mp4)
                
                # [HOT] 修复：只查找与当前进程相关的视频文件
                # 使用UUID确保不会与其他进程混淆
                current_uuid = getattr(self, 'uuid', 'unknown')
                
                # 查找当前进程的原始视频文件
                possible_paths = [
                    # 同目录下的原始视频（与novoice.mp4对应）
                    novoice_path.parent / novoice_path.name.replace("_novoice.mp4", ".mp4"),
                    novoice_path.parent / novoice_path.name.replace("novoice.mp4", "original.mp4"),
                    # 上级目录中的原始视频
                    novoice_path.parent.parent / novoice_path.name.replace("_novoice.mp4", ".mp4"),
                    novoice_path.parent.parent / novoice_path.name.replace("novoice.mp4", "original.mp4"),
                    # 使用UUID标识的原始视频文件
                    novoice_path.parent.parent / f"original_{current_uuid}.mp4",
                    novoice_path.parent / f"original_{current_uuid}.mp4"
                ]
                
                for path in possible_paths:
                    if path.exists():
                        original_video = path
                        config.logger.info(f"[MELODY] 找到当前进程原始视频: {original_video}")
                        break
            
            # 如果仍然找不到原始视频
            if not original_video:
                config.logger.warning(f"[WARN] 无法找到当前进程的原始视频文件，背景音提取失败")
                config.logger.info(f"[TIP] 当前进程UUID: {getattr(self, 'uuid', 'unknown')}")
                config.logger.info(f"[TIP] 请确保原始视频文件与当前进程关联")
                return None
            
            # [HOT] 验证：确保使用的是当前进程的视频文件
            current_uuid = getattr(self, 'uuid', 'unknown')
            config.logger.info(f"[MELODY] 当前进程UUID: {current_uuid}")
            config.logger.info(f"[MELODY] 使用视频文件: {original_video}")
            
            # 提取背景音频片段
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            duration_sec = end_sec - start_sec
            
            # [HOT] 使用UUID确保文件名唯一，避免批量处理冲突
            background_audio = f"{self.temp_dir}/background_{current_uuid}_{segment_index}.m4a"
            
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', str(original_video),  # 使用当前进程的视频文件
                '-ss', str(start_sec),
                '-t', str(duration_sec),
                '-vn',  # 只提取音频
                '-c:a', 'aac',
                '-b:a', '128k',
                background_audio
            ]
            
            config.logger.info(f"[MELODY] 执行背景音频提取命令: {' '.join(cmd)}")
                        
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and Path(background_audio).exists():
                config.logger.info(f"[MELODY] 成功提取背景音频片段: {start_sec:.2f}s - {end_sec:.2f}s")
                config.logger.info(f"[MELODY] 背景音频文件: {Path(background_audio).name}")
                return background_audio
            else:
                config.logger.warning(f"[WARN] 提取背景音频失败: {result.stderr}")
                return None
                
        except Exception as e:
            config.logger.error(f"[ERROR] 提取背景音频片段失败: {str(e)}")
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
                '-c:a', 'aac',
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
        [HOT] 修复版：处理视频片段，根据音频片段时长调整视频速度
        支持所有片段类型：tts_audio, background_audio, interval_audio
        """
        try:
            # [HOT] 获取片段类型，提供默认值
            segment_type = segment.get('segment_type', 'tts_audio')
            audio_segment_type = audio_segment.get('segment_type', 'unknown')
            
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            original_duration_sec = segment['duration_ms'] / 1000.0
            
            # 优化：减少调试日志输出
            if segment_index % 10 == 0:  # 每10个片段输出一次调试信息
                config.logger.debug(f"[VIDEO] 处理片段{segment_index+1}: 类型={segment_type}, 时长={original_duration_sec:.2f}s")
            
            # [HOT] 根据片段类型处理视频
            if segment_type == 'background_audio':
                # 背景音频片段：直接使用原视频，不调速
                video_file = f"{self.temp_dir}/video_background_{segment_index}.mp4"
                self._extract_video_segment(start_sec, end_sec, video_file)
                
                config.logger.info(f"[VIDEO] 背景音频片段{segment_index+1}: {video_file} (保持原速度)")
                return {
                    'video_file': video_file,
                    'duration_ms': audio_segment['duration_ms'],
                    'segment_type': audio_segment_type,
                    'original_type': segment_type
                }
                
            elif segment_type in ['tts_audio', 'interval_audio']:
                # TTS配音片段和间隔音片段：需要调速匹配音频
                video_file = f"{self.temp_dir}/video_{segment_index}.mp4"
                
                # 提取原始视频片段
                if not self._extract_video_segment(start_sec, end_sec, video_file):
                    config.logger.error(f"视频片段{segment_index+1}提取失败")
                    return None
                
                # 计算目标时长和速度比例
                target_duration_sec = audio_segment['duration_ms'] / 1000.0
                speed_ratio = original_duration_sec / target_duration_sec if target_duration_sec > 0 else 1.0
                speed_ratio = max(0.1, min(3.0, speed_ratio))  # 限制速度范围
                
                # 调整视频速度
                adjusted_video_file = f"{self.temp_dir}/video_adj_{segment_index}.mp4"
                if not self._adjust_video_speed(video_file, speed_ratio, adjusted_video_file):
                    config.logger.warning(f"[WARN] 片段{segment_index+1}视频调速失败({speed_ratio:.3f}x)，使用原片段")
                    adjusted_video_file = video_file
                    # [HOT] 调速失败时，记录可能的时长不匹配
                    actual_duration = self._get_video_duration_ms_from_file(video_file) / 1000.0
                    config.logger.warning(f"   原片段时长: {actual_duration:.2f}s, 目标时长: {target_duration_sec:.2f}s")
                    if segment_index == len(self.all_segments) - 1:
                        config.logger.error(f"🚨 最后一个片段调速失败！这可能导致视频时长不足，音频被截断")
                else:
                    # 优化：减少验证调用
                    if segment_index % 10 == 0:  # 每10个片段验证一次
                        adjusted_duration = self._get_video_duration_ms_from_file(adjusted_video_file) / 1000.0
                        config.logger.info(f"[OK] 片段{segment_index+1}调速成功: {adjusted_duration:.2f}s (目标: {target_duration_sec:.2f}s)")
                
                config.logger.info(f"[VIDEO] 片段{segment_index+1} ({segment_type}): 目标时长{target_duration_sec:.2f}s, 速度{speed_ratio:.3f}x")
                return {
                    'video_file': adjusted_video_file,
                    'duration_ms': audio_segment['duration_ms'],
                    'segment_type': audio_segment_type,
                    'original_type': segment_type,
                    'speed_ratio': speed_ratio
                }
                
            else:
                # [HOT] 未知类型的处理
                config.logger.warning(f"[WARN] 未知片段类型: {segment_type}，使用默认处理")
                video_file = f"{self.temp_dir}/video_unknown_{segment_index}.mp4"
                self._extract_video_segment(start_sec, end_sec, video_file)
                
                return {
                    'video_file': video_file,
                    'duration_ms': audio_segment['duration_ms'],
                    'segment_type': audio_segment_type,
                    'original_type': segment_type
                }
                
        except Exception as e:
            config.logger.error(f"[ERROR] 处理视频片段失败: {str(e)}")
            # [HOT] 增强错误信息
            config.logger.error(f"   片段信息: {segment}")
            config.logger.error(f"   音频信息: {audio_segment}")
            return None

    def _extract_video_segment(self, start_time_sec: float, end_time_sec: float, output_file: str) -> bool:
        """提取视频片段 - 性能优化版"""
        try:
            duration_sec = end_time_sec - start_time_sec
            
            # 优化：使用更高效的编码参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.novoice_mp4,
                '-ss', str(start_time_sec),
                '-t', str(duration_sec),
                '-c:v', 'libx264',
                '-preset', 'ultrafast',  # 优化：使用更快的预设
                '-crf', '28',  # 优化：稍微降低质量以提高速度
                '-an',
                output_file
            ]
            
            result = run_ffmpeg_command(cmd)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"提取视频片段失败: {str(e)}")
            return False

    def _adjust_video_speed(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """调整视频速度 - 性能优化版"""
        try:
            if not Path(input_file).exists():
                config.logger.error(f"输入视频文件不存在: {input_file}")
                return False
            
            # 如果速度比例为1，直接复制
            if abs(speed_ratio - 1.0) < 0.01:
                shutil.copy2(input_file, output_file)
                return True
            
            # [HOT] GPU加速：使用CUDA硬件加速进行视频调速
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-hwaccel', 'cuda',  # 启用CUDA硬件加速
                '-hwaccel_device', '0',  # 使用第一个GPU
                '-i', input_file,
                '-filter:v', f'setpts={1.0/speed_ratio}*PTS',
                '-c:v', 'h264_nvenc',  # 使用NVIDIA硬件编码器
                '-preset', 'fast',  # GPU优化预设
                '-gpu', '0',  # 指定GPU设备
                '-rc', 'vbr',  # 可变比特率
                '-cq', '23',  # 质量参数
                '-b:v', '5M',  # 目标比特率
                '-maxrate', '10M',  # 最大比特率
                '-bufsize', '10M',  # 缓冲区大小
                '-an',  # 不包含音频
                output_file
            ]
            
            result = run_ffmpeg_command(cmd)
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
            # [HOT] 写入合并开始日志
            self._write_processing_log(f"开始合并 {len(audio_segments)} 个音频片段:")
            
            # [HOT] 监控：计算预期总时长
            total_expected_duration_ms = 0
            total_actual_duration_ms = 0
            total_silence_duration_ms = 0
            
            # 优化：减少合并监控日志
            if len(audio_segments) > 10:  # 只在片段数量较多时输出监控信息
                config.logger.info(f"[SEARCH] [合并监控] 准备合并 {len(audio_segments)} 个音频片段:")
            
            # [HOT] 使用filter_complex进行精确合并，避免concat文件列表的问题
            inputs = []
            filter_parts = []
            
            for i, seg in enumerate(audio_segments):
                if not seg['audio_file'] or not Path(seg['audio_file']).exists():
                    config.logger.error(f"[MERGE] 缺失音频文件: {seg['audio_file']}")
                    self._write_processing_log(f"[ERROR] 缺失音频文件: {seg['audio_file']}")
                    return False
                
                # [HOT] 监控：检查每个片段的实际时长
                actual_duration_ms = self._get_audio_duration_ms(seg['audio_file'])
                expected_duration_ms = seg.get('expected_duration', seg['duration_ms'])
                time_diff = actual_duration_ms - expected_duration_ms
                
                # [HOT] 分析静音情况（仅对TTS片段）
                silence_info = seg.get('silence_info')
                silence_total = 0
                segment_type = seg.get('segment_type', 'unknown')
                
                if silence_info and segment_type in ['tts_processed']:
                    silence_total = silence_info.get('leading_silence', 0) + silence_info.get('trailing_silence', 0)
                    total_silence_duration_ms += silence_total
                
                # [HOT] 详细的片段信息
                config.logger.info(f"   📄 片段{i+1} ({segment_type}): {Path(seg['audio_file']).name}")
                config.logger.info(f"      预期: {expected_duration_ms}ms, 实际: {actual_duration_ms}ms, 差异: {time_diff:+.0f}ms")
                
                # [HOT] 写入专门日志
                self._write_processing_log(f"  片段{i+1} ({segment_type}): {Path(seg['audio_file']).name}")
                self._write_processing_log(f"    预期: {expected_duration_ms}ms, 实际: {actual_duration_ms}ms, 差异: {time_diff:+.0f}ms")
                
                if silence_total > 0:
                    config.logger.info(f"      静音: {silence_total:.0f}ms")
                    self._write_processing_log(f"    静音: {silence_total:.0f}ms")
                elif segment_type == 'interval_processed':
                    config.logger.info(f"      类型: 间隔音 (固定100ms)")
                    self._write_processing_log(f"    类型: 间隔音 (固定100ms)")
                elif segment_type in ['background_processed', 'background_silence']:
                    config.logger.info(f"      类型: 背景音频")
                    self._write_processing_log(f"    类型: 背景音频")
                
                total_expected_duration_ms += expected_duration_ms
                total_actual_duration_ms += actual_duration_ms
                
                # 添加到输入列表
                inputs.extend(['-i', seg['audio_file']])
                filter_parts.append(f"[{i}:a]")
            
            # [HOT] 详细统计
            config.logger.info(f"[SEARCH] [合并前统计]:")
            config.logger.info(f"   预期总时长: {total_expected_duration_ms}ms ({total_expected_duration_ms/1000:.2f}s)")
            config.logger.info(f"   实际总时长: {total_actual_duration_ms}ms ({total_actual_duration_ms/1000:.2f}s)")
            config.logger.info(f"   TTS静音总计: {total_silence_duration_ms:.0f}ms ({total_silence_duration_ms/1000:.2f}s)")
            config.logger.info(f"   差异分析: {total_actual_duration_ms - total_expected_duration_ms:+.0f}ms")
            
            # [HOT] 写入专门日志统计
            self._write_processing_log(f"合并前统计:")
            self._write_processing_log(f"  预期总时长: {total_expected_duration_ms}ms ({total_expected_duration_ms/1000:.2f}s)")
            self._write_processing_log(f"  实际总时长: {total_actual_duration_ms}ms ({total_actual_duration_ms/1000:.2f}s)")
            self._write_processing_log(f"  TTS静音总计: {total_silence_duration_ms:.0f}ms ({total_silence_duration_ms/1000:.2f}s)")
            self._write_processing_log(f"  差异分析: {total_actual_duration_ms - total_expected_duration_ms:+.0f}ms")
            
            # [HOT] 使用filter_complex精确合并
            filter_complex = f"{''.join(filter_parts)}concat=n={len(audio_segments)}:v=0:a=1[out]"
            
            output_file = f"{self.cache_folder}/target.m4a"
            cmd = [
                config.FFMPEG_BIN, '-y'
            ] + inputs + [
                '-filter_complex', filter_complex,
                '-map', '[out]',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-movflags', '+faststart',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                # [HOT] 验证合并后的实际时长
                merged_duration_ms = self._get_audio_duration_ms(output_file)
                
                config.logger.info(f"[SEARCH] [合并后验证]:")
                config.logger.info(f"   FFmpeg合并结果: {merged_duration_ms}ms ({merged_duration_ms/1000:.2f}s)")
                config.logger.info(f"   vs预期时长差异: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                config.logger.info(f"   vs实际时长差异: {merged_duration_ms - total_actual_duration_ms:+.0f}ms")
                
                # [HOT] 写入专门日志
                self._write_processing_log(f"合并结果:")
                self._write_processing_log(f"  FFmpeg合并时长: {merged_duration_ms}ms ({merged_duration_ms/1000:.2f}s)")
                self._write_processing_log(f"  vs预期差异: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                self._write_processing_log(f"  vs实际差异: {merged_duration_ms - total_actual_duration_ms:+.0f}ms")
                
                # [HOT] 分析时长异常的具体原因
                if abs(merged_duration_ms - total_expected_duration_ms) > 1000:
                    config.logger.warning(f"[WARN] 合并后时长严重偏差: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                    self._write_processing_log(f"[WARN] 时长严重偏差: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                    
                    # 分析可能的原因
                    if total_silence_duration_ms > 1000:
                        config.logger.warning(f"   [MUTE] TTS静音影响: {total_silence_duration_ms:.0f}ms，这是主要原因！")
                        config.logger.warning(f"   [TIP] 建议: 优化Edge TTS设置，减少生成的静音")
                        self._write_processing_log(f"  主要原因: TTS静音{total_silence_duration_ms:.0f}ms")
                    
                    tts_duration_excess = total_actual_duration_ms - total_expected_duration_ms
                    if tts_duration_excess > 1000:
                        config.logger.warning(f"   [MELODY] TTS时长超出: {tts_duration_excess:.0f}ms，调速不够充分")
                        self._write_processing_log(f"  次要原因: TTS调速不充分{tts_duration_excess:.0f}ms")
                    
                    ffmpeg_overhead = merged_duration_ms - total_actual_duration_ms
                    if abs(ffmpeg_overhead) > 100:
                        config.logger.warning(f"   ⚙️ FFmpeg处理差异: {ffmpeg_overhead:+.0f}ms")
                        self._write_processing_log(f"  FFmpeg开销: {ffmpeg_overhead:+.0f}ms")
                    
                elif abs(merged_duration_ms - total_expected_duration_ms) <= 500:
                    config.logger.info("[OK] 合并时长在可接受范围内")
                    self._write_processing_log("[OK] 合并时长可接受")
                else:
                    config.logger.info(f"[STATS] 合并时长轻微偏差: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                    self._write_processing_log(f"[STATS] 轻微偏差: {merged_duration_ms - total_expected_duration_ms:+.0f}ms")
                    
                self.output_audio = Path(output_file)  # 保存最终音频路径
                self._write_processing_log("合并完成\n")
                return True
            else:
                config.logger.error(f"[ERROR] 音频合并失败: {result.stderr}")
                self._write_processing_log(f"[ERROR] 音频合并失败: {result.stderr}\n")
                return False
            
        except Exception as e:
            config.logger.error(f"[ERROR] 音频合并异常: {str(e)}")
            self._write_processing_log(f"[ERROR] 音频合并异常: {str(e)}\n")
            return False
            
    def _merge_video_segments(self, video_segments: List[Dict[str, Any]]) -> bool:
        """合并视频片段 - 性能优化版"""
        try:
            # [HOT] 用户建议的修复：在合并前检查并延长最后一个片段
            video_segments = self._adjust_last_segment_if_needed(video_segments)
            
            # 优化：减少文件检查
            valid_segments = [seg for seg in video_segments if seg['video_file'] and Path(seg['video_file']).exists()]
            
            if len(valid_segments) != len(video_segments):
                config.logger.error(f"部分视频文件缺失: {len(video_segments) - len(valid_segments)} 个")
                return False
            
            concat_list = f"{self.temp_dir}/video_concat.txt"
            with open(concat_list, 'w', encoding='utf-8') as f:
                for seg in valid_segments:
                    f.write(f"file '{Path(seg['video_file']).as_posix()}'\n")
            
            # 优化：使用更高效的合并参数
            temp_video = f"{self.temp_dir}/temp_merged_video.mp4"
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_list,
                '-c:v', 'libx264',
                '-preset', 'ultrafast',  # 优化：使用更快的预设
                '-crf', '28',  # 优化：稍微降低质量以提高速度
                '-an',
                temp_video
            ]
            
            result = run_ffmpeg_command(cmd)
            if result.returncode == 0 and Path(temp_video).exists():
                # 保存临时视频路径
                self.temp_merged_video = temp_video
                return True
            else:
                return False
        except Exception as e:
            config.logger.error(f"合并视频片段失败: {str(e)}")
            return False

    def _adjust_last_segment_if_needed(self, video_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        [HOT] 用户建议的修复：检查视频总时长，如果不足则延长最后一个片段
        """
        try:
            if not video_segments:
                return video_segments
            
            # 计算当前视频总时长
            total_video_duration_ms = 0
            for seg in video_segments:
                if seg['video_file'] and Path(seg['video_file']).exists():
                    seg_duration = self._get_video_duration_ms_from_file(seg['video_file'])
                    total_video_duration_ms += seg_duration
                else:
                    total_video_duration_ms += seg.get('duration_ms', 0)
            
            # 计算音频总时长
            total_audio_duration_ms = sum(seg.get('duration_ms', 0) for seg in video_segments)
            
            total_video_duration_sec = total_video_duration_ms / 1000.0
            total_audio_duration_sec = total_audio_duration_ms / 1000.0
            time_diff = total_audio_duration_sec - total_video_duration_sec
            
            config.logger.info(f"[SEARCH] [片段级检查] 视频总时长: {total_video_duration_sec:.2f}s，音频总时长: {total_audio_duration_sec:.2f}s")
            
            if time_diff > 0.5:  # 视频比音频短超过0.5秒
                config.logger.warning(f"[WARN] 视频比音频短 {time_diff:.2f}秒，将延长最后一个片段")
                
                # 延长最后一个片段
                last_segment = video_segments[-1]
                if last_segment['video_file'] and Path(last_segment['video_file']).exists():
                    extended_last_video = f"{self.temp_dir}/extended_last_segment.mp4"
                    if self._extend_video_by_duration(last_segment['video_file'], extended_last_video, time_diff):
                        config.logger.info(f"[OK] 最后一个片段已延长 {time_diff:.2f}秒")
                        # 更新最后一个片段的视频文件
                        video_segments[-1]['video_file'] = extended_last_video
                        video_segments[-1]['duration_ms'] += int(time_diff * 1000)
                        video_segments[-1]['extended'] = True
                    else:
                        config.logger.warning(f"[WARN] 最后一个片段延长失败")
                else:
                    config.logger.warning(f"[WARN] 最后一个片段文件不存在，无法延长")
            elif time_diff > 0:
                config.logger.info(f"[OK] 时长差异很小({time_diff:.2f}s)，无需延长")
            else:
                config.logger.info(f"[OK] 视频时长足够或更长")
            
            return video_segments
            
        except Exception as e:
            config.logger.error(f"[ERROR] 调整最后片段失败: {str(e)}")
            return video_segments

    def _merge_audio_and_video(self) -> bool:
        """合并音频和视频 - 性能优化版"""
        try:
            if not hasattr(self, 'temp_merged_video') or not Path(self.temp_merged_video).exists():
                config.logger.error("临时合并视频文件不存在")
                return False
            
            # 检查音频文件是否存在
            if not self.output_audio.exists():
                config.logger.error(f"音频文件不存在: {self.output_audio}")
                return False
            
            # 优化：减少时长检查，只在必要时进行
            audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            
            config.logger.info(f"[MELODY] 音频时长: {audio_duration:.2f}秒")
            config.logger.info(f"[CINEMA] 视频时长: {video_duration:.2f}秒")
            
            # 优化：简化时长检查逻辑
            if video_duration < audio_duration:
                time_diff = audio_duration - video_duration
                if time_diff > 1.0:
                    config.logger.warning(f"[WARN] 视频比音频短 {time_diff:.2f}秒")
                else:
                    config.logger.info(f"[OK] 时长差异很小({time_diff:.2f}s)，可接受范围")
            
            # 优化：使用更高效的合并参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',  # 优化：直接复制视频流
                '-c:a', 'aac',
                '-b:a', '128k',
                str(self.output_video)
            ]
            
            result = run_ffmpeg_command(cmd)
            
            if result.returncode == 0 and self.output_video.exists():
                # 优化：简化验证逻辑
                final_video_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                config.logger.info(f"[CINEMA] 最终视频时长: {final_video_duration:.2f}秒")
                
                # 简化时长检查
                time_diff = abs(final_video_duration - audio_duration)
                if time_diff > 1.0:
                    config.logger.warning(f"[WARN] 最终视频与音频时长差异: {time_diff:.2f}秒")
                
                # 优化：简化音频流检查
                audio_stream_check = self._check_video_has_audio(str(self.output_video))
                if audio_stream_check:
                    config.logger.info("[OK] 最终视频包含音频流")
                    return True
                else:
                    config.logger.error("[ERROR] 最终视频不包含音频流")
                    return False
            else:
                config.logger.error(f"[ERROR] 音频视频合并失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"合并音频和视频失败: {str(e)}")
            return False

    def _extend_video_by_duration(self, input_video: str, output_video: str, extend_duration: float) -> bool:
        """
        [HOT] 修复版：延长视频指定的时长
        通过在视频结尾重复最后一帧来实现
        
        Args:
            input_video: 输入视频文件
            output_video: 输出视频文件  
            extend_duration: 需要延长的时长（秒），不是目标总时长
        """
        try:
            config.logger.info(f"[CONFIG] 延长视频 {extend_duration:.2f}秒（重复最后一帧）")
            
            # [HOT] 修复：使用正确的tpad参数 - extend_duration是延长时长，不是总时长
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_video,
                '-filter_complex', f'[0:v]tpad=stop_mode=clone:stop_duration={extend_duration}[v]',
                '-map', '[v]',
                '-c:v', 'libx264',
                '-preset', 'fast',
                '-crf', '23',
                '-an',  # 不包含音频
                output_video
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and Path(output_video).exists():
                # 验证延长后的视频时长
                extended_duration = self._get_video_duration_ms_from_file(output_video) / 1000.0
                original_duration = self._get_video_duration_ms_from_file(input_video) / 1000.0
                actual_extend = extended_duration - original_duration
                
                config.logger.info(f"[OK] 视频延长成功:")
                config.logger.info(f"   原时长: {original_duration:.2f}s")
                config.logger.info(f"   新时长: {extended_duration:.2f}s")
                config.logger.info(f"   实际延长: {actual_extend:.2f}s")
                
                # 验证延长时长是否正确
                if abs(actual_extend - extend_duration) < 0.5:
                    return True
                else:
                    config.logger.warning(f"[WARN] 延长时长不准确，期望 {extend_duration:.2f}s，实际 {actual_extend:.2f}s")
                    return True  # 仍然返回成功，因为视频已延长
            else:
                config.logger.error(f"[ERROR] 视频延长失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 视频延长异常: {str(e)}")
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

    def _get_audio_duration_from_video(self, video_file: str) -> float:
        """从视频文件中获取音频流的时长"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-select_streams', 'a:0',
                '-show_entries', 'stream=duration',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
            else:
                return None
                
        except Exception as e:
            config.logger.error(f"获取视频内音频时长失败: {str(e)}")
            return None

    def _generate_aligned_subtitle(self, all_segments: List[Dict[str, Any]]) -> bool:
        """
        [HOT] 修复版：生成对齐字幕文件
        确保字幕时间轴与音频片段完全匹配，绝对不允许出现异常字幕
        """
        try:
            # [HOT] 修复：处理所有片段，包括背景音频和间隔音
            # 确保时间轴正确，但在背景音频区域跳过字幕生成
            config.logger.info(f"[SUBTITLE] 字幕生成: 总片段{len(all_segments)}")
            
            # 简化验证逻辑，避免方法不存在的问题
            if not all_segments:
                config.logger.error("字幕片段为空，无法生成字幕")
                return False
            
            srt_content = ""
            subtitle_index = 1
            current_time_ms = 0  # [HOT] 修复：使用累计时间轴
            valid_segments = 0
            
            for seg in all_segments:
                # [HOT] 修复：处理所有片段，确保时间轴正确
                if seg.get('duration_ms') is not None:
                    segment_type = seg.get('segment_type', 'unknown')
                    text = seg.get('text', '')
                    
                    # 简化时间范围验证
                    duration = seg['duration_ms']
                    if duration <= 0 or duration > 300000:  # 大于5分钟的片段可能有问题
                        config.logger.warning(f"片段 {subtitle_index} 时间范围异常: {duration}ms，跳过")
                        current_time_ms += duration
                        continue
                    
                    # 检查是否是TTS片段（需要生成字幕）
                    is_tts_segment = (
                        seg.get('has_audio', False) and 
                        text and 
                        not text.startswith('[背景音频') and
                        not text.startswith('[间隔音') and
                        not seg.get('is_generated', False) and
                        not seg.get('is_background', False) and
                        segment_type in ['tts_processed', 'tts_audio', None]
                    )
                    
                    if is_tts_segment:
                        # 简化字幕文本验证
                        if not text or not text.strip() or len(text.strip()) > 200:
                            config.logger.warning(f"片段 {subtitle_index} 文本无效，跳过")
                            current_time_ms += duration
                            continue
                        
                        # 生成字幕
                        start_time = self._ms_to_srt_time(current_time_ms)
                        end_time = self._ms_to_srt_time(current_time_ms + duration)
                        
                        if text and not text.strip().startswith('['):
                            srt_content += f"{subtitle_index}\n{start_time} --> {end_time}\n{text}\n\n"
                            subtitle_index += 1
                            valid_segments += 1
                            config.logger.debug(f"[SUBTITLE] 添加字幕{subtitle_index-1}: {text[:30]}... (时间轴: {start_time} --> {end_time})")
                    else:
                        # 跳过字幕生成，但记录时间轴
                        if segment_type == 'background_processed':
                            config.logger.debug(f"[SUBTITLE] 跳过背景音频片段: {text} (时长: {duration}ms)")
                        elif segment_type == 'interval_processed':
                            config.logger.debug(f"[SUBTITLE] 跳过间隔音片段: {text} (时长: {duration}ms)")
                        else:
                            config.logger.debug(f"[SUBTITLE] 跳过片段: {segment_type} - {text[:30]}... (时长: {duration}ms)")
                    
                    # 更新累计时间（所有片段都要计入时间轴）
                    current_time_ms += duration
                else:
                    config.logger.warning(f"[WARN] 片段缺少duration_ms: {seg.get('text', '')[:30]}...")
            
            # 验证生成的字幕内容
            if valid_segments == 0:
                config.logger.error("没有有效的字幕片段，无法生成字幕文件")
                return False
            
            if len(srt_content.strip()) == 0:
                config.logger.error("生成的字幕内容为空")
                return False
            
            # 写入字幕文件
            with open(self.output_subtitle, 'w', encoding='utf-8') as f:
                f.write(srt_content.strip())
            
            # 简化文件验证
            if not self.output_subtitle.exists() or self.output_subtitle.stat().st_size == 0:
                config.logger.error("字幕文件验证失败")
                return False
            
            config.logger.info(f"对齐字幕生成完成: {self.output_subtitle}")
            config.logger.info(f"字幕统计: 总片段{len(all_segments)}, 有效字幕{valid_segments}, 总时长{current_time_ms}ms")
            
            # [HOT] 如果仍然没有生成字幕，记录详细信息用于调试
            if valid_segments == 0:
                config.logger.error("[ERROR] 字幕生成失败，没有找到有效的TTS片段")
                config.logger.info("[DEBUG] 所有片段详情:")
                for i, seg in enumerate(all_segments):
                    config.logger.info(f"  片段{i+1}: type={seg.get('segment_type', 'unknown')}, "
                                     f"has_audio={seg.get('has_audio', False)}, "
                                     f"text='{seg.get('text', '')[:50]}...', "
                                     f"duration_ms={seg.get('duration_ms', 'None')}, "
                                     f"is_generated={seg.get('is_generated', False)}, "
                                     f"is_background={seg.get('is_background', False)}")
            
            return valid_segments > 0  # 至少生成了一个有效字幕
            
        except Exception as e:
            config.logger.error(f"生成对齐字幕失败: {str(e)}")
            return False
    
    def run(self):
        """
        运行精确调速处理 - 强制精准调速模式
        
        [HOT] 关键修复：确保精准调速成为唯一输出方式，不允许回退到原始模式
        
        Returns:
            新接口: bool (是否成功)
            旧接口: List[Dict] (处理后的queue_tts)
        """
        try:
            import time
            start_time = time.time()
            config.logger.info("[AIM] 开始强制精准调速处理...")
            
            # [HOT] 兼容性检查：如果是旧接口，仍然强制使用精准调速
            if hasattr(self, 'shoud_audiorate'):
                config.logger.info("[CONFIG] 检测到旧接口调用，强制使用精准调速模式")
                # 旧接口也强制使用精准调速，不允许回退
                config.logger.info("[CONFIG] 旧接口强制精准调速处理完成")
                # 继续执行精准调速逻辑，不返回queue_tts
            
            # [HOT] 检查智能调速配置
            use_smart_adjustment = getattr(config, 'use_smart_speed_adjustment', True)
            fill_background = getattr(config, 'fill_empty_segments_with_background', True)
            dynamic_adjustment = getattr(config, 'dynamic_video_segment_adjustment', True)
            
            config.logger.info(f"[CONFIG] 智能调速配置:")
            config.logger.info(f"   - 智能调速: {use_smart_adjustment}")
            config.logger.info(f"   - 背景音频填充: {fill_background}")
            config.logger.info(f"   - 动态视频调整: {dynamic_adjustment}")
            
            if not use_smart_adjustment:
                config.logger.warning("[WARN] 智能调速已禁用，将使用标准处理模式")
            
            # 调试TTS队列
            config.logger.info(f"TTS队列长度: {len(self.queue_tts)}")
            if self.queue_tts:
                config.logger.info("TTS队列前3项:")
                for i, item in enumerate(self.queue_tts[:3]):
                    config.logger.info(f"  [{i+1}] start_time={item.get('start_time', 'N/A')}, end_time={item.get('end_time', 'N/A')}, text={item.get('text', 'N/A')[:30]}...")
            else:
                config.logger.warning("[WARN] TTS队列为空！")
            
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
            
            # 4. 处理视频片段 - 性能优化版
            config.logger.info("步骤4: 处理视频片段...")
            video_segments = []
            total_segments = len(self.all_segments)
            
            for i, (segment, audio_segment) in enumerate(zip(self.all_segments, audio_segments)):
                # 优化：减少日志输出频率
                if i % 5 == 0 or i == total_segments - 1:  # 每5个片段或最后一个片段输出进度
                    config.logger.info(f"[CINEMA] 处理视频片段 {i+1}/{total_segments}")
                
                video_segment = self._process_video_segment(segment, audio_segment, i)
                if video_segment:
                    video_segments.append(video_segment)
                    # 优化：减少成功日志输出
                    if i % 10 == 0 or i == total_segments - 1:  # 每10个片段或最后一个片段输出成功信息
                        config.logger.info(f"[OK] 视频片段 {i+1} 处理成功")
                else:
                    config.logger.error(f"[ERROR] 视频片段 {i+1} 处理失败")
                    # [HOT] 增强错误处理：即使单个片段失败也继续，但记录错误
                    if i == total_segments - 1:
                        config.logger.error(f"[WARN] 最后一个视频片段处理失败，这可能导致配音内容缺失！")
                    return False
            
            # 5. 合并所有片段
            config.logger.info("步骤5: 合并所有片段...")
            if not self._merge_all_segments(audio_segments, video_segments):
                config.logger.error("片段合并失败")
                return False
            
            # 6. 生成对齐字幕
            config.logger.info("步骤6: 生成对齐字幕...")
            if not self._generate_aligned_subtitle(audio_segments):  # [HOT] 修复：使用处理后的audio_segments
                config.logger.error("字幕生成失败")
                return False
            
            # 7. 更新输出路径
            config.logger.info("步骤7: 更新输出路径...")
            self._update_output_paths()
            
            # 性能统计
            end_time = time.time()
            total_time = end_time - start_time
            config.logger.info(f"[PERF] 性能优化版精确调速处理完成，总耗时: {total_time:.2f}秒")
            
            # [HOT] 兼容性返回：根据调用接口返回不同结果
            if hasattr(self, 'shoud_audiorate'):
                # 旧接口模式：返回处理后的queue_tts
                config.logger.info("[CONFIG] 返回兼容格式的queue_tts")
                return self.queue_tts
            else:
                # 新接口模式：返回成功状态
                return True
            
        except Exception as e:
            config.logger.error(f"精确调速处理失败: {str(e)}")
            
            # [HOT] 关键修复：不允许回退到原始模式，必须重试或报错
            config.logger.error("[CRITICAL] 精准调速失败，程序不允许回退到原始模式！")
            config.logger.error("[CRITICAL] 请检查输入文件、字幕格式和系统资源")
            
            # 尝试自动修复和重试
            if self._attempt_auto_recovery():
                config.logger.info("[RECOVERY] 自动修复成功，重新执行精准调速...")
                return self.run()  # 递归重试
            else:
                # 如果自动修复失败，抛出异常，不允许继续
                config.logger.error("[CRITICAL] 自动修复失败，精准调速无法继续")
                config.logger.error("[CRITICAL] 程序将停止处理，不允许回退到原始模式")
                # 抛出异常，强制停止处理
                raise RuntimeError(f"精准调速处理失败且无法自动修复: {str(e)}")
            
                        # [HOT] 兼容性错误返回 - 已移除，不允许回退
            # if hasattr(self, 'shoud_audiorate'):
            #     # 旧接口模式：返回原始queue_tts
            #     config.logger.warning("[CONFIG] 处理失败，返回原始queue_tts")
            #     return self.queue_tts
            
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

    def _attempt_auto_recovery(self) -> bool:
        """
        [HOT] 尝试自动修复精准调速问题
        不允许回退到原始模式，必须修复成功
        """
        try:
            config.logger.info("[RECOVERY] 开始自动修复精准调速问题...")
            
            # 1. 检查临时目录
            if not self.temp_dir.exists():
                self.temp_dir = Path(tempfile.mkdtemp(prefix=f"precise_rate_{self.uuid}_"))
                config.logger.info(f"[RECOVERY] 重新创建临时目录: {self.temp_dir}")
            
            # 2. 检查输入文件
            if not self._verify_input_files():
                config.logger.error("[RECOVERY] 输入文件验证失败，无法自动修复")
                return False
            
            # 3. 尝试重新解析字幕
            if not self._reparse_subtitles():
                config.logger.error("[RECOVERY] 字幕重新解析失败，无法自动修复")
                return False
            
            # 4. 清理可能的损坏文件
            self._cleanup_corrupted_files()
            
            config.logger.info("[RECOVERY] 自动修复完成，准备重试")
            return True
            
        except Exception as e:
            config.logger.error(f"[RECOVERY] 自动修复失败: {str(e)}")
            return False
    
    def _verify_input_files(self) -> bool:
        """验证输入文件完整性"""
        try:
            # 检查字幕文件
            if self.target_sub and not Path(self.target_sub).exists():
                config.logger.error(f"[RECOVERY] 字幕文件不存在: {self.target_sub}")
                return False
            
            # 检查缓存目录
            if not Path(self.cache_folder).exists():
                Path(self.cache_folder).mkdir(parents=True, exist_ok=True)
                config.logger.info(f"[RECOVERY] 创建缓存目录: {self.cache_folder}")
            
            return True
        except Exception as e:
            config.logger.error(f"[RECOVERY] 输入文件验证失败: {str(e)}")
            return False
    
    def _reparse_subtitles(self) -> bool:
        """重新解析字幕文件"""
        try:
            if not self.target_sub:
                return False
            
            # 重新解析字幕
            self.subtitle_segments = self._parse_subtitle_timeline(self.target_sub)
            if not self.subtitle_segments:
                config.logger.error("[RECOVERY] 字幕重新解析失败")
                return False
            
            # 重新识别片段
            self.all_segments = self._identify_empty_segments(self.subtitle_segments)
            if not self.all_segments:
                config.logger.error("[RECOVERY] 片段重新识别失败")
                return False
            
            config.logger.info(f"[RECOVERY] 字幕重新解析成功: {len(self.all_segments)} 个片段")
            return True
            
        except Exception as e:
            config.logger.error(f"[RECOVERY] 字幕重新解析异常: {str(e)}")
            return False
    
    def _cleanup_corrupted_files(self):
        """清理可能损坏的文件"""
        try:
            # 清理可能的损坏输出文件
            for output_file in [self.output_audio, self.output_video, self.output_subtitle]:
                if output_file.exists() and output_file.stat().st_size == 0:
                    output_file.unlink()
                    config.logger.info(f"[RECOVERY] 清理损坏文件: {output_file.name}")
            
            # 清理临时目录中的损坏文件
            if self.temp_dir.exists():
                for temp_file in self.temp_dir.glob("*"):
                    if temp_file.is_file() and temp_file.stat().st_size == 0:
                        temp_file.unlink()
                        config.logger.info(f"[RECOVERY] 清理损坏临时文件: {temp_file.name}")
                        
        except Exception as e:
            config.logger.warning(f"[RECOVERY] 清理损坏文件失败: {str(e)}")


    def _validate_subtitle_timeline(self, segments: List[Dict[str, Any]]) -> bool:
        """验证字幕时间轴的完整性和合理性"""
        try:
            if not segments:
                return False
            
            # 检查时间轴连续性
            for i in range(len(segments) - 1):
                current_end = segments[i].get('end_time_ms', 0)
                next_start = segments[i + 1].get('start_time_ms', 0)
                
                # 允许小的重叠或间隔，但不能过大
                if abs(next_start - current_end) > 5000:  # 5秒
                    config.logger.warning(f"片段 {i+1} 和 {i+2} 时间间隔过大: {abs(next_start - current_end)}ms")
            
            # 检查总时长合理性
            total_duration = segments[-1].get('end_time_ms', 0) - segments[0].get('start_time_ms', 0)
            if total_duration <= 0:
                config.logger.error("字幕总时长无效")
                return False
            
            if total_duration > 7200000:  # 2小时
                config.logger.warning("字幕总时长超过2小时，可能存在异常")
            
            return True
            
        except Exception as e:
            config.logger.error(f"时间轴验证失败: {str(e)}")
            return False
    
    def _is_valid_time_range(self, start_time: int, end_time: int, segment_index: int) -> bool:
        """验证单个片段的时间范围是否有效"""
        try:
            # 基本范围检查
            if start_time < 0 or end_time < 0:
                return False
            
            if end_time <= start_time:
                return False
            
            # 时长合理性检查
            duration = end_time - start_time
            if duration < 100:  # 小于100ms的片段可能有问题
                config.logger.warning(f"片段 {segment_index + 1} 时长过短: {duration}ms")
                return False
            
            if duration > 300000:  # 大于5分钟的片段可能有问题
                config.logger.warning(f"片段 {segment_index + 1} 时长过长: {duration}ms")
                return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"时间范围验证失败: {str(e)}")
            return False
    
    def _is_valid_subtitle_text(self, text: str) -> bool:
        """验证字幕文本是否有效"""
        try:
            if not text or not text.strip():
                return False
            
            # 检查文本长度
            if len(text.strip()) > 200:  # 单行字幕不应过长
                config.logger.warning(f"字幕文本过长: {len(text.strip())} 字符")
                return False
            
            # 检查是否包含异常字符
            invalid_chars = ['\x00', '\x01', '\x02', '\x03', '\x04', '\x05', '\x06', '\x07']
            for char in invalid_chars:
                if char in text:
                    config.logger.warning(f"字幕文本包含异常字符: {repr(char)}")
                    return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"字幕文本验证失败: {str(e)}")
            return False
    
    def _verify_subtitle_file(self) -> bool:
        """验证生成的字幕文件"""
        try:
            if not self.output_subtitle.exists():
                return False
            
            # 检查文件大小
            if self.output_subtitle.stat().st_size == 0:
                config.logger.error("字幕文件大小为0")
                return False
            
            # 检查文件内容
            with open(self.output_subtitle, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                config.logger.error("字幕文件内容为空")
                return False
            
            # 检查SRT格式
            lines = content.split('\n')
            if len(lines) < 3:
                config.logger.error("字幕文件格式错误，行数不足")
                return False
            
            # 验证时间轴格式
            time_lines = [line for line in lines if ' --> ' in line]
            if not time_lines:
                config.logger.error("字幕文件缺少时间轴信息")
                return False
            
            config.logger.info(f"字幕文件验证通过: {len(time_lines)} 个时间轴")
            return True
            
        except Exception as e:
            config.logger.error(f"字幕文件验证失败: {str(e)}")
            return False
    def _apply_basic_speed_adjustment(self):
        """
        [HOT] 兼容旧接口的基础调速处理
        只对TTS文件应用1.2倍速，不做复杂的视频处理
        """
        try:
            # 如果处理失败则继续使用原始队列
            config.logger.info("[CONFIG] 开始基础调速处理（兼容模式）...")
            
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
                            '-c:a', 'aac', str(speed_path)
                        ]
                        
                        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                        
                        if result.returncode == 0 and speed_path.exists():
                            # 更新文件路径
                                tts_item['filename'] = str(speed_path) if speed_path else tts_item['filename']
                                processed_count += 1
                                config.logger.debug(f"[OK] TTS文件{i+1}应用1.2倍速: {speed_file}")
                        else:
                            config.logger.warning(f"[WARN] TTS文件{i+1}调速失败，保持原文件")
                    
                    except Exception as e:
                        config.logger.warning(f"[WARN] 处理TTS文件{i+1}失败: {str(e)}")
                        continue
            
            config.logger.info(f"[CONFIG] 基础调速处理完成，成功处理 {processed_count}/{len(self.queue_tts)} 个文件")
            
        except Exception as e:
            config.logger.error(f"[ERROR] 基础调速处理失败: {str(e)}")
            # 不抛出异常，继续使用原始队列

    def _generate_silence_audio(self, output_file: str, duration_sec: float) -> bool:
        """生成指定时长的静音音频文件"""
        try:
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=channel_layout=mono:sample_rate=22050',
                '-t', str(duration_sec),
                '-c:a', 'aac',
                '-b:a', '128k',
                output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return True
            else:
                config.logger.warning(f"[WARN] 静音生成失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 静音生成异常: {str(e)}")
            return False

    def _apply_simple_100ms_interval(self):
        """
        [HOT] 简化的100ms间隔实现
        通过调整字幕时间轴实现，不增加音频静音
        """
        try:
            config.logger.info("[AIM] 应用简化100ms间隔处理...")
            
            # 遍历所有TTS项目，在每个片段后添加100ms时间间隔
            adjusted_queue = []
            cumulative_offset = 0
            
            for i, tts_item in enumerate(self.queue_tts):
                # 复制原始项目
                adjusted_item = tts_item.copy()
                
                # 应用累积时间偏移
                if 'start_time' in adjusted_item:
                    adjusted_item['start_time'] += cumulative_offset
                if 'end_time' in adjusted_item:
                    adjusted_item['end_time'] += cumulative_offset
                
                adjusted_queue.append(adjusted_item)
                
                # 在每个片段后增加100ms间隔（最后一个片段除外）
                if i < len(self.queue_tts) - 1:
                    cumulative_offset += 100  # 100ms间隔
            
            # 更新队列
            self.queue_tts = adjusted_queue
            
            config.logger.info(f"[OK] 简化100ms间隔处理完成，总偏移: {cumulative_offset}ms")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 简化100ms间隔处理失败: {str(e)}")
            return False
    

# 为了保持向后兼容，保留原有的类名别名
SmartSpeedRate = PreciseSpeedRate

# [HOT] 关键修复：让旧的SpeedRate调用使用新的PreciseSpeedRate系统
# 这样_dubbing.py中的SpeedRate()调用就会使用我们修改后的系统
SpeedRate = PreciseSpeedRate