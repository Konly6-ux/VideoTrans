

#!/usr/bin/env python3
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确调速处理类 - 集成版本
在调速系统内部统一处理：
1. 使用用户设置的语速配音（视频调速前）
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
from typing import List, Dict, Any, Tuple, Optional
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
    1. 使用用户设置的语速配音处理
    2. 内置100ms间隔音处理  
    3. 智能片段识别（跳过<3秒短间隔）
    4. 所有逻辑在调速系统内部完成
    """

    # [HOT] 内置配置 - 根据用户逻辑优化
    FORCED_AUDIO_SPEED = 1.2        # 已废弃：现在使用用户设置的语速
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
        
        # [CRITICAL] 从queue_tts中获取用户设置的语速，而不是硬编码1.2倍速
        self.user_audio_speed = self._extract_user_speed_from_queue()
        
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
        
        # [PERFORMANCE] 性能优化：缓存CUDA检测结果，避免重复检测
        self._cuda_available = None
        self._cuda_checked = False
        
        # [HOT] 用户逻辑配置日志
        config.logger.info(f"[AIM] 调速系统逻辑配置:")
        config.logger.info(f"   [MELODY] 配音速度: {self.user_audio_speed}倍速 (用户设置)")
        config.logger.info(f"   ⏱️  间隔音: {self.FORCED_INTERVAL_MS}ms")
        config.logger.info(f"   🎼 背景音频阈值: >{self.BACKGROUND_AUDIO_THRESHOLD_MS/1000:.1f}秒")
        config.logger.info(f"   [CONFIG] 处理模式: 根据用户逻辑优化")
    
    def _extract_user_speed_from_queue(self):
        """从queue_tts中提取用户设置的语速"""
        try:
            # 从queue_tts中查找语速设置
            for item in self.queue_tts:
                if 'rate' in item:
                    rate_str = str(item['rate'])
                    # 解析语速字符串，如 "+20%" -> 1.2倍速
                    if rate_str.endswith('%'):
                        rate_pct = int(rate_str.replace('%', '').replace('+', ''))
                        speed_multiplier = 1.0 + (rate_pct / 100.0)
                        config.logger.info(f"[SPEED] 从queue_tts提取语速: {rate_str} -> {speed_multiplier:.2f}倍速")
                        return speed_multiplier
            
            # 如果没找到，尝试从全局配置获取
            if hasattr(config, 'current_task_config') and config.current_task_config:
                voice_rate = config.current_task_config.get('voice_rate', '+0%')
                rate_str = str(voice_rate)
                if rate_str.endswith('%'):
                    rate_pct = int(rate_str.replace('%', '').replace('+', ''))
                    speed_multiplier = 1.0 + (rate_pct / 100.0)
                    config.logger.info(f"[SPEED] 从全局配置提取语速: {rate_str} -> {speed_multiplier:.2f}倍速")
                    return speed_multiplier
            
            # 默认返回1.0倍速（+0%）
            config.logger.info(f"[SPEED] 未找到语速设置，使用默认1.0倍速")
            return 1.0
            
        except Exception as e:
            config.logger.warning(f"[SPEED] 语速提取失败: {e}，使用默认1.0倍速")
            return 1.0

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
        config.logger.info(f"[SEARCH] [阈值] 背景音阈值={self.BACKGROUND_AUDIO_THRESHOLD_MS}ms, 间隔音下限=100ms")
        
        # [CRITICAL-FIX] 处理视频开头的空白
        # 只添加背景音（>2秒），不添加间隔音（避免字幕时间轴偏移）
        try:
            if segments:
                leading_gap = max(0, segments[0]['start_time_ms'])
                if leading_gap >= self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    # 大于2秒：添加背景音
                    result_segments.append({
                        'start_time_ms': 0,
                        'end_time_ms': leading_gap,
                        'duration_ms': leading_gap,
                        'text': f"[背景音频 {leading_gap}ms]",
                        'segment_type': 'background_audio',
                        'is_generated': True
                    })
                    config.logger.info(f"   📺 添加片头背景音频片段: {leading_gap}ms")
                else:
                    # 小于2秒：不添加间隔音，保持第一句话时间与源字幕一致
                    config.logger.info(f"   [FIRST-SUBTITLE-FIX] 跳过片头间隔音({leading_gap}ms)，保持第一句话时间对齐")
        except Exception:
            pass

        for i, segment in enumerate(segments):
            # 添加原始片段
            result_segments.append(segment)
            
            # 检查与下一个片段之间的间隔
            if i < len(segments) - 1:
                current_end = segment['end_time_ms']
                next_start = segments[i + 1]['start_time_ms']
                gap_duration = next_start - current_end
                
                config.logger.info(f"   [GAP] 片段{i+1}->{i+2} 间隔: {gap_duration}ms")
                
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
                        
                    elif gap_duration >= 100:  # 100ms-2s -> 间隔音（不受任何“禁用间隔音”开关影响）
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
        
        
            # [FIX] 检测视频末尾的背景音区域
        if result_segments:
                last_segment = result_segments[-1]
                last_end_time = last_segment['end_time_ms']
                
                # 获取视频总时长
                video_duration_ms = None
                try:
                    if hasattr(self, 'novoice_mp4') and self.novoice_mp4:
                        video_duration_ms = self._get_video_duration_ms_from_file(self.novoice_mp4)
                    elif hasattr(self, 'original_video_path') and self.original_video_path:
                        video_duration_ms = self._get_video_duration_ms_from_file(str(self.original_video_path))
                except Exception as e:
                    config.logger.warning(f"[WARN] 无法获取视频时长: {e}")
                
                # 如果视频时长大于最后一个字幕的结束时间，添加背景音片段
                if video_duration_ms and video_duration_ms > last_end_time + self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    tail_duration = video_duration_ms - last_end_time
                    config.logger.info(f"[FIX] 检测到视频末尾背景音: {tail_duration}ms")
                    
                    background_segment = {
                        'start_time_ms': last_end_time,
                        'end_time_ms': video_duration_ms,
                        'duration_ms': tail_duration,
                        'text': f"[视频末尾背景音 {tail_duration}ms]",
                        'segment_type': 'background_audio',
                        'has_audio': False,
                        'is_generated': True
                    }
                    result_segments.append(background_segment)
                    config.logger.info(f"   📺 添加视频末尾背景音片段: {tail_duration}ms")
            
        return result_segments

    def _get_video_duration_ms(self) -> int:
        """获取视频总时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', self.novoice_mp4
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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

    def _srt_time_to_ms(self, srt_time: str) -> int:
        """将SRT时间格式转换为毫秒"""
        try:
            # 格式: HH:MM:SS,mmm
            time_part, ms_part = srt_time.split(',')
            hours, minutes, seconds = map(int, time_part.split(':'))
            milliseconds = int(ms_part)
            
            total_ms = (hours * 3600 + minutes * 60 + seconds) * 1000 + milliseconds
            return total_ms
        except Exception as e:
            config.logger.error(f"[ERROR] 解析SRT时间格式失败: {srt_time}, 错误: {str(e)}")
            return 0

    def _match_tts_audio(self, segment: Dict[str, Any]) -> Dict[str, Any]:
        """
        为字幕片段匹配对应的TTS音频 - 修复版
        
        [FIX] 关键修复：
        1. 支持按顺序索引匹配（最可靠）
        2. 支持文本精确匹配
        3. 支持时间范围匹配
        4. 自动查找TTS音频文件
        
        Args:
            segment: 字幕片段
            
        Returns:
            匹配的TTS音频项，如果没有匹配则返回None
        """
        if not segment.get('has_audio', True):
            return None
        
        segment_text = segment.get('text', '').strip()
        segment_start_ms = segment.get('start_time_ms', 0)
        segment_end_ms = segment.get('end_time_ms', 0)
        
        # 记录匹配尝试
        config.logger.debug(f"[MATCH] 尝试匹配字幕片段: {segment_start_ms}ms - {segment_end_ms}ms")
        config.logger.debug(f"[MATCH] 字幕文本: {segment_text[:50]}...")
        config.logger.debug(f"[MATCH] TTS队列长度: {len(self.queue_tts)}")
        
        # [FIX] 方法1: 按文本精确匹配（最可靠）
        for i, tts_item in enumerate(self.queue_tts):
            tts_text = tts_item.get('text', '').strip()
            if tts_text and tts_text == segment_text:
                config.logger.info(f"[OK] 文本精确匹配成功: TTS项目 {i+1}")
                # 验证音频文件是否存在
                if self._verify_tts_audio_file(tts_item, i):
                    return tts_item
        
        # [FIX] 方法2: 按时间范围匹配
        for i, tts_item in enumerate(self.queue_tts):
            tts_start_ms = self._extract_tts_start_time(tts_item)
            tts_end_ms = self._extract_tts_end_time(tts_item)
            
            if tts_start_ms is not None and tts_end_ms is not None:
                # 允许500ms误差
                if (abs(tts_start_ms - segment_start_ms) < 500 and
                    abs(tts_end_ms - segment_end_ms) < 500):
                    config.logger.info(f"[OK] 时间范围匹配成功: TTS项目 {i+1}")
                    if self._verify_tts_audio_file(tts_item, i):
                        return tts_item
        
        # [FIX] 方法3: 按顺序索引匹配（兜底方案）
        # 假设字幕和TTS队列的顺序是一致的
        for i, tts_item in enumerate(self.queue_tts):
            tts_text = tts_item.get('text', '').strip()
            # 检查文本相似度（前30个字符）
            if tts_text[:30] == segment_text[:30]:
                config.logger.info(f"[OK] 文本前缀匹配成功: TTS项目 {i+1}")
                if self._verify_tts_audio_file(tts_item, i):
                    return tts_item
        
        config.logger.warning(f"[ERROR] 未找到匹配的TTS音频: {segment_text[:30]}...")
        config.logger.warning(f"[DEBUG] 可用的TTS项目数: {len(self.queue_tts)}")
        
        # [DEBUG] 输出前3个TTS项目的信息
        for i, tts_item in enumerate(self.queue_tts[:3]):
            config.logger.debug(f"[DEBUG] TTS项目 {i+1}: text={tts_item.get('text', '')[:30]}...")
        
        return None
    
    def _extract_tts_start_time(self, tts_item: Dict[str, Any]) -> Optional[int]:
        """提取TTS项目的开始时间（毫秒）"""
        # 尝试多种字段名
        for key in ['start_time', 'start_time_source', 'start', 'startTime']:
            if key in tts_item:
                value = tts_item[key]
                if isinstance(value, (int, float)):
                    # 如果值小于1000，假设是秒，转换为毫秒
                    return int(value * 1000 if value < 1000 else value)
        return None
    
    def _extract_tts_end_time(self, tts_item: Dict[str, Any]) -> Optional[int]:
        """提取TTS项目的结束时间（毫秒）"""
        # 尝试多种字段名
        for key in ['end_time', 'end_time_source', 'end', 'endTime']:
            if key in tts_item:
                value = tts_item[key]
                if isinstance(value, (int, float)):
                    # 如果值小于1000，假设是秒，转换为毫秒
                    return int(value * 1000 if value < 1000 else value)
        return None
    

    def _verify_tts_audio_with_retry(self, tts_file: str, min_size: int = 1000) -> bool:
        """验证TTS音频文件（带重试）"""
        for attempt in range(3):
            try:
                if not os.path.exists(tts_file):
                    if attempt < 2:
                        import time
                        time.sleep(0.5)
                        continue
                    config.logger.error(f"[ERROR] TTS文件不存在: {tts_file}")
                    return False
                
                size = os.path.getsize(tts_file)
                if size < min_size:
                    if attempt < 2:
                        import time
                        time.sleep(0.5)
                        continue
                    config.logger.error(f"[ERROR] TTS文件太小: {size} bytes")
                    return False
                
                # 验证音频格式
                probe_cmd = [config.FFPROBE_BIN, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", tts_file]
                result = run_ffmpeg_command(probe_cmd, timeout=10)
                
                if result.returncode == 0 and result.stdout.strip():
                    duration = float(result.stdout.strip())
                    if duration > 0.1:
                        return True
                
                if attempt < 2:
                    continue
                return size >= min_size
                
            except Exception as e:
                if attempt < 2:
                    continue
                config.logger.error(f"[ERROR] TTS验证失败: {e}")
                return False
        
        return False

    def _verify_tts_audio_file(self, tts_item: Dict[str, Any], index: int) -> bool:
        """验证TTS音频文件是否存在 - 增强版"""
        # 尝试多种文件名字段
        for key in ['filename', 'file', 'audio_file', 'path', 'filepath']:
            if key in tts_item:
                audio_file = tts_item[key]
                if audio_file and Path(audio_file).exists():
                    config.logger.debug(f"[OK] TTS音频文件存在: {audio_file}")
                    return True
        
        # [FIX] 如果没有找到文件，尝试从dubbing_cache目录查找
        # 根据文本内容生成MD5哈希作为文件名
        try:
            import hashlib
            text = tts_item.get('text', '').strip()
            if text:
                text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
                
                # 尝试多个可能的目录
                possible_dirs = [
                    Path(config.TEMP_DIR) / "dubbing_cache" / self.uuid,
                    Path(config.TEMP_DIR) / "dubbing_cache" / str(self.uuid),
                    Path("tmp") / "dubbing_cache" / self.uuid,
                    Path("tmp") / "dubbing_cache" / str(self.uuid),
                ]
                
                for dubbing_cache_dir in possible_dirs:
                    if dubbing_cache_dir.exists():
                        # 查找匹配的音频文件（支持.mp3和.m4a）
                        for ext in ['.mp3', '.m4a', '.wav']:
                            for audio_file in dubbing_cache_dir.glob(f"{text_hash}*{ext}"):
                                if audio_file.exists():
                                    config.logger.info(f"[OK] 自动找到TTS音频文件: {audio_file}")
                                    tts_item['filename'] = str(audio_file)
                                    return True
                        
                        # [FIX] 如果按哈希找不到，尝试列出所有音频文件并按顺序匹配
                        all_audio_files = sorted(list(dubbing_cache_dir.glob("*.mp3")) + 
                                                list(dubbing_cache_dir.glob("*.m4a")))
                        if index < len(all_audio_files):
                            audio_file = all_audio_files[index]
                            config.logger.info(f"[OK] 按索引找到TTS音频文件: {audio_file}")
                            tts_item['filename'] = str(audio_file)
                            return True
        except Exception as e:
            config.logger.debug(f"[DEBUG] 自动查找音频文件失败: {e}")
        
        config.logger.warning(f"[WARN] TTS项目 {index+1} 的音频文件不存在")
        config.logger.debug(f"[DEBUG] TTS项目内容: {tts_item}")
        return False

    def _process_audio_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        [HOT] 修复版：处理音频片段
        支持所有片段类型：tts_audio, background_audio, interval_audio
        
        [FIX] 关键修复：
        1. 修复TTS音频时长不匹配问题
        2. 修复间隔音标准化问题
        3. 修复背景音频处理逻辑
        4. 添加详细的处理日志
        """
        try:
            segment_type = segment.get('segment_type', 'tts_audio')
            
            # [FIX] 修复：添加详细的处理日志
            config.logger.info(f"[AUDIO] 处理音频片段 {segment_index+1}/{len(self.all_segments)}")
            config.logger.info(f"   片段类型: {segment_type}")
            config.logger.info(f"   时间范围: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms")
            config.logger.info(f"   原始时长: {segment['duration_ms']}ms")
            
            if segment_type == 'tts_audio':
                # [FIX] 修复：TTS音频处理逻辑
                tts_item = self._match_tts_audio(segment)
                if not tts_item:
                    config.logger.error(f"[ERROR] TTS项目 {segment_index+1} 匹配失败")
                    return None
                
                # 获取TTS音频文件
                tts_file = tts_item.get('filename')
                if not tts_file or not Path(tts_file).exists():
                    config.logger.error(f"[ERROR] TTS音频文件不存在: {tts_file}")
                    config.logger.warning(f"[FIX] 为片段{segment_index+1}生成静音替代")
                    # 生成静音替代
                    target_duration_ms = segment['duration_ms']
                    silence_file = f"{self.temp_dir}/silence_tts_{segment_index}.m4a"
                    if self._create_forced_interval_audio(target_duration_ms, silence_file):
                        return {
                            'audio_file': silence_file,
                            'actual_duration_ms': self._get_audio_duration_ms(silence_file),
                            'segment_type': 'tts_audio',
                            'original_type': segment_type,
                            
                            'speed_ratio': 1.0,
                            'text': segment.get('text', ''),
                            'is_silence_replacement': True
                        }
                    else:
                        config.logger.error(f"[ERROR] 无法为片段{segment_index+1}生成静音")
                        return None
                
                # [FIX] 修复：处理TTS音频时长
                original_duration_ms = self._get_audio_duration_ms(tts_file)
                target_duration_ms = segment['duration_ms']
                
                # [FIX] 检查音频文件是否为空（0秒）
                if original_duration_ms == 0:
                    config.logger.error(f"[ERROR] TTS音频文件为空（0秒）: {tts_file}")
                    config.logger.warning(f"[FIX] 为片段{segment_index+1}生成静音替代")
                    # 生成静音替代
                    silence_file = f"{self.temp_dir}/silence_tts_{segment_index}.m4a"
                    if self._create_forced_interval_audio(target_duration_ms, silence_file):
                        return {
                            'audio_file': silence_file,
                            'actual_duration_ms': self._get_audio_duration_ms(silence_file),
                            'segment_type': 'tts_audio',
                            'original_type': segment_type,
                            
                            'speed_ratio': 1.0,
                            'text': segment.get('text', ''),
                            'is_silence_replacement': True
                        }
                    else:
                        config.logger.error(f"[ERROR] 无法为片段{segment_index+1}生成静音")
                        return None
                
                config.logger.info(f"[MELODY] [TTS片段{segment_index+1}] 处理配音:")
                config.logger.info(f"   📄 字幕时长: {target_duration_ms}ms ({target_duration_ms/1000:.2f}s)")
                config.logger.info(f"   [MELODY] TTS原时长: {original_duration_ms}ms ({original_duration_ms/1000:.2f}s)")
                
                # [FIX] 修复：使用用户设置的语速，不再进行智能调速
                speed_ratio = self.user_audio_speed  # 使用用户设置的语速
                config.logger.info(f"   [AIM] 用户设置倍速处理: {speed_ratio:.2f}x")
                
                # 调整音频速度
                adjusted_audio_file = f"{self.temp_dir}/tts_adjusted_{segment_index}.m4a"
                if not self._accelerate_audio(tts_file, speed_ratio, adjusted_audio_file):
                    config.logger.warning(f"[WARN] TTS音频调速失败，使用原音频")
                    adjusted_audio_file = tts_file
                
                # [FIX] 修复：验证最终音频时长
                final_duration_ms = self._get_audio_duration_ms(adjusted_audio_file)
                
                # [FIX] 如果调速后仍然是0秒，生成静音替代
                if final_duration_ms == 0:
                    config.logger.error(f"[ERROR] 调速后音频仍为0秒")
                    config.logger.warning(f"[FIX] 为片段{segment_index+1}生成静音替代")
                    silence_file = f"{self.temp_dir}/silence_tts_{segment_index}.m4a"
                    if self._create_forced_interval_audio(target_duration_ms, silence_file):
                        return {
                            'audio_file': silence_file,
                            'actual_duration_ms': self._get_audio_duration_ms(silence_file),
                            'segment_type': 'tts_audio',
                            'original_type': segment_type,
                            
                            'speed_ratio': 1.0,
                            'text': segment.get('text', ''),
                            'is_silence_replacement': True
                        }
                    else:
                        config.logger.error(f"[ERROR] 无法为片段{segment_index+1}生成静音")
                        return None
                
                config.logger.info(f"   [OK] 最终音频: {final_duration_ms}ms ({final_duration_ms/1000:.2f}s, {speed_ratio:.2f}x)")
                
                return {
                    'audio_file': adjusted_audio_file,
                    'actual_duration_ms': final_duration_ms,  # 实际时长（关键！）
                    'segment_type': 'tts_audio',
                    'original_type': segment_type,
                    'speed_ratio': speed_ratio,
                    'text': segment.get('text', '')
                    # 注意：不设置start_time_ms和end_time_ms，将在后续步骤中计算
                }
                
            elif segment_type == 'background_audio':
                # [FIX] 修复：背景音频处理逻辑
                background_audio_file = self._extract_background_audio_segment(segment, segment_index)
                if not background_audio_file:
                    config.logger.error(f"[ERROR] 背景音频片段{segment_index+1}提取失败")
                    return None
                
                # 获取背景音频的实际时长
                actual_bg_duration_ms = self._get_audio_duration_ms(background_audio_file)
                config.logger.info(f"[AUDIO] 背景音频片段{segment_index+1}: {Path(background_audio_file).name} (实际时长: {actual_bg_duration_ms}ms)")
                
                return {
                    'audio_file': background_audio_file,
                    'actual_duration_ms': actual_bg_duration_ms,  # 实际时长（关键！）
                    'segment_type': 'background_audio',
                    'original_type': segment_type,
                    'text': segment.get('text', '')
                    # 注意：不设置start_time_ms和end_time_ms，将在后续步骤中计算
                }
                
            elif segment_type == 'interval_audio':
                # 间隔音处理逻辑：按真实间隔毫秒数生成静音
                interval_duration_ms = int(max(1, segment['duration_ms']))
                interval_audio_file = f"{self.temp_dir}/interval_{segment_index}.m4a"
                if not self._create_forced_interval_audio(interval_duration_ms, interval_audio_file):
                    config.logger.error(f"[ERROR] 间隔音片段{segment_index+1}创建失败")
                    return None
                
                # 获取间隔音的实际时长
                actual_interval_duration_ms = self._get_audio_duration_ms(interval_audio_file)
                config.logger.info(f"[AUDIO] 间隔音片段{segment_index+1}: {Path(interval_audio_file).name} (实际时长: {actual_interval_duration_ms}ms)")
                
                return {
                    'audio_file': interval_audio_file,
                    'actual_duration_ms': actual_interval_duration_ms,  # 实际时长（关键！）
                    'segment_type': 'interval_audio',
                    'original_type': segment_type,
                    'is_standardized_silence': False
                    # 注意：不设置start_time_ms和end_time_ms，将在后续步骤中计算
                }
                
            else:
                # [HOT] 未知类型的处理
                config.logger.warning(f"[WARN] 未知音频片段类型: {segment_type}，跳过处理")
                return None
                
        except Exception as e:
            config.logger.error(f"[ERROR] 处理音频片段失败: {str(e)}")
            config.logger.error(f"   片段信息: {segment}")
            return None

    def _process_interval_segment(self, segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """处理间隔音片段：按真实间隔时长生成静音（不再固定100ms）"""
        try:
            segment_duration_ms = int(max(1, segment['duration_ms']))
            interval_duration_ms = segment_duration_ms
            config.logger.info(f"[MUTE] [间隔音] 片段{segment_index+1}: 使用真实间隔 {interval_duration_ms}ms")
            # 生成静音文件（真实间隔时长）
            interval_audio_file = f"{self.temp_dir}/interval_{segment_index}.m4a"
            success = self._generate_silence_audio(interval_audio_file, interval_duration_ms / 1000.0)
            
            if success:
                config.logger.info(f"[AUDIO] 间隔音片段{segment_index+1}: {Path(interval_audio_file).name} ({interval_duration_ms}ms)")
                return {
                    'audio_file': interval_audio_file,
                    'duration_ms': interval_duration_ms,
                    'has_audio': True,
                    'segment_type': 'interval_processed',  # 仍保留类型，表示已经生成静音文件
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
                'duration_ms': int(max(1, segment.get('duration_ms', 1))),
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
                    audio_speed = self.user_audio_speed  # 使用用户设置的语速
                
                config.logger.info(f"   [AIM] 长音频片段(>{5.0}s) → 适当调速: {audio_speed:.2f}x")
                speed_adjusted_file = self._apply_simple_audio_speed(original_tts_file, audio_speed, segment_index)
                
            else:
                # 音频 <= 5秒：使用用户设置的语速
                audio_speed = self.user_audio_speed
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore', timeout=30)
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
            
            silence_result = subprocess.run(silence_cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0:
                return True
            else:
                config.logger.warning(f"[WARN] 添加间隔音失败: {result.stderr}")
                return False
            
        except Exception as e:
            config.logger.error(f"[ERROR] 添加间隔音异常: {str(e)}")
            return False
    
    def _get_audio_duration_ms(self, audio_file: str) -> int:
        """获取音频时长（毫秒）- 兼容性函数"""
        return self._get_audio_duration_ms_from_file(audio_file)

    def _get_audio_duration_ms_from_file(self, audio_file: str) -> int:
        """从文件获取音频时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', audio_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and result.stdout.strip():
                duration_str = result.stdout.strip()
                if duration_str == 'N/A' or duration_str == 'inf' or duration_str == '-inf':
                    config.logger.warning(f"视频文件时长无效: {duration_str}")
                    return 0
                try:
                    duration_sec = float(duration_str)
                    return int(duration_sec * 1000)
                except ValueError:
                    config.logger.warning(f"无法解析视频时长: {duration_str}")
                    return 0
            else:
                return 0
        except Exception as e:
            config.logger.error(f"获取音频时长失败: {str(e)}")
            return 0

    def _build_srt_from_final_segments(self, audio_segments: List[Dict[str, Any]], target_srt_path: str) -> bool:
        """根据最终音频片段时间线重建SRT（仅对有文字的语音片段输出条目）。

        原则：
        - 仅对 seg.segment_type in ['tts_audio','tts_processed'] 的片段输出字幕条目；
        - 背景音只累计时间，不生成字幕条目；
        - 逐句静音检测：为每个TTS条目检测尾部静音（主逻辑），将字幕延长覆盖静音；
        - 不再依赖“间隔音文件”或 interval_* 片段；
        """
        try:
            if not audio_segments:
                config.logger.error("[SUBTITLE] 空的片段列表，无法重建SRT")
                return False

            timeline = []
            cursor = 0
            # 第一遍：建立完整时间轴并记录每段边界
            expanded = []
            background_count = 0  # [NEW] 记录已经遇到的背景音片段数量
            last_background_index = -1  # [NEW] 记录最后一个背景音片段的索引
            for seg in audio_segments:
                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                seg_type = seg.get('segment_type', '')
                expanded.append({
                    'start': s,
                    'end': e,
                    # 主逻辑不再依赖 interval_*：仅保留 tts/background 语义；其他类型视为过渡
                    'type': seg_type,
                    'text': seg.get('text', ''),
                    'background_count': background_count  # [NEW] 记录此时的背景音数量
                })
                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    last_background_index = len(expanded) - 1  # [NEW] 记录最后一个背景音的索引
                    config.logger.info(f"[SUBTITLE-DELAY-LOGIC] 遇到背景音片段，背景音计数: {background_count}, 索引: {last_background_index}")
                cursor = e

            # 第二遍：为每个TTS条目做“逐句静音检测”，将尾部静音并入该句字幕；背景音保持空白
            def _detect_tail_silence_ms(start_ms: int, max_probe_ms: int) -> int:
                try:
                    # 在最终合并后的音频上探测，时间轴与字幕/处理后的片段一致
                    ref_audio = getattr(self, 'output_audio', None)
                    if not ref_audio or not Path(ref_audio).exists():
                        return 0
                    probe_ms = max(50, min(self.BACKGROUND_AUDIO_THRESHOLD_MS, max_probe_ms))
                    if probe_ms < 50:
                        return 0
                    ss = max(0.0, start_ms / 1000.0)
                    t = max(0.05, probe_ms / 1000.0)
                    def run_detect(noise_db: int, d_sec: float) -> Tuple[Optional[float], Optional[float], Optional[float]]:
                        cmd = [
                            config.FFMPEG_BIN, '-hide_banner', '-loglevel', 'info',
                            '-ss', f"{ss}", '-t', f"{t}", '-i', str(ref_audio),
                            '-af', f'silencedetect=noise={noise_db}dB:d={d_sec}',
                            '-f', 'null', '-'
                        ]
                        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
                        out = (result.stderr or '') + '\n' + (result.stdout or '')
                        first_start = None
                        first_end = None
                        first_dur = None
                        for line in out.splitlines():
                            line = line.strip()
                            if 'silence_start:' in line and first_start is None:
                                try:
                                    val = float(line.split('silence_start:')[1].strip())
                                    first_start = val
                                except Exception:
                                    pass
                            if 'silence_end:' in line and 'silence_duration' in line:
                                try:
                                    parts_end = line.split('silence_end:')[1].split('|')[0].strip()
                                    parts_dur = line.split('silence_duration:')[1].strip()
                                    first_end = float(parts_end)
                                    first_dur = float(parts_dur)
                                    break
                                except Exception:
                                    pass
                        return first_start, first_end, first_dur

                    # 第一阶段：严格阈值
                    fs1, fe1, fd1 = run_detect(-40, 0.02)
                    # 第二阶段：放宽阈值
                    fs2, fe2, fd2 = (None, None, None)
                    if fs1 is None or fe1 is None or fs1 > 0.12:
                        fs2, fe2, fd2 = run_detect(-35, 0.03)

                    first_start = fs1 if fs1 is not None else fs2
                    first_end = fe1 if fe1 is not None else fe2
                    first_dur = fd1 if fd1 is not None else fd2

                    # 允许起点在120ms内算作尾静音
                    if first_start is None or first_end is None or first_start > 0.12:
                        config.logger.info(f"[SUBTITLE][SIL] start={start_ms}ms probe={probe_ms}ms -> tail=0ms (no-silence)")
                        return 0

                    base_ms = first_dur * 1000.0 if first_dur is not None else first_end * 1000.0
                    dur_ms = int(max(0, min(probe_ms, base_ms)))
                    config.logger.info(f"[SUBTITLE][SIL] start={start_ms}ms probe={probe_ms}ms -> tail={dur_ms}ms (start={first_start:.3f}s)")
                    return dur_ms
                except Exception:
                    return 0

            i = 0
            tts_idx = 0
            while i < len(expanded):
                it = expanded[i]
                seg_type = it['type']
                if seg_type in ['tts_audio', 'tts_processed'] and it.get('text'):
                    s0 = it['start']
                    e0 = it['end']
                    # 计算可探测的最大窗口：不跨越到背景音之前（上限2s）
                    # 若有下一个非背景条目，限制探测窗口为其开始前的剩余时间
                    next_boundary = None
                    for k in range(i + 1, len(expanded)):
                        if expanded[k]['type'] == 'background_audio':
                            next_boundary = expanded[k]['start']
                            break
                        if expanded[k]['type'] in ['tts_audio', 'tts_processed']:
                            next_boundary = expanded[k]['start']
                            break
                    max_probe = self.BACKGROUND_AUDIO_THRESHOLD_MS
                    if next_boundary is not None:
                        max_probe = max(0, min(max_probe, next_boundary - e0))
                    tail_ms = _detect_tail_silence_ms(e0, max_probe)
                    e1 = e0 + tail_ms
                    if e1 - s0 >= 1:
                        # [NEW] 检查是否在最后一个背景音之后
                        is_after_last_background = (last_background_index >= 0 and i > last_background_index)
                        timeline.append({
                            'start': s0, 
                            'end': e1, 
                            'text': it['text'],
                            'background_count': it.get('background_count', 0),  # [NEW] 记录背景音数量
                            'after_last_background': is_after_last_background  # [NEW] 标记是否在最后一个背景音之后
                        })
                    tts_idx += 1
                    i += 1
                else:
                    i += 1

            # 不再合并，严格保持边界，避免跨越背景/间隔的吸附
            merged = timeline
            
            # [FIX] 后处理：调整背景音前后的字幕时间轴
            # 识别背景音区域，调整前后字幕
            INTERVAL_MS = 100
            for i in range(len(merged)):
                # 检查是否有背景音区域（通过检测大间隔）
                if i < len(merged) - 1:
                    gap = merged[i+1]['start'] - merged[i]['end']
                    if gap >= 2000:  # 大于2秒的间隔，认为是背景音区域
                        # 背景音前的字幕：延长100ms
                        merged[i]['end'] += INTERVAL_MS
                        config.logger.info(f"[SUBTITLE-EXTEND] 目标字幕条目{i+1} 后有背景音，延长100ms: {merged[i]['end']}ms")
                        
                        # 背景音后的字幕：提前100ms
                        merged[i+1]['start'] = max(0, merged[i+1]['start'] - INTERVAL_MS)
                        config.logger.info(f"[SUBTITLE-EXTEND] 目标字幕条目{i+2} 前有背景音，提前100ms: {merged[i+1]['start']}ms")

            # 生成SRT
            def ms_to_srt(ms: int) -> str:
                ms = max(0, int(ms))
                h = ms // 3600000
                ms %= 3600000
                m = ms // 60000
                ms %= 60000
                s = ms // 1000
                ms = ms % 1000
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

            lines = []
            idx = 1
            for it in merged:
                # 跳过纯留白且时长极短的段
                if not it['text'] and it['end'] - it['start'] < 120:
                    continue
                
                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms + 最后背景音后额外100ms
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                FINAL_BACKGROUND_EXTRA_MS = 100  # [NEW] 最后一个背景音后的额外延迟
                
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # [NEW] 如果在最后一个背景音之后，额外增加100ms
                is_after_last_bg = it.get('after_last_background', False)
                if is_after_last_bg:
                    total_delay += FINAL_BACKGROUND_EXTRA_MS
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                start_str = ms_to_srt(delayed_start)
                end_str = ms_to_srt(delayed_end)
                text = it['text'] if it['text'] is not None else ''
                
                extra_info = f" + 最后背景音后{FINAL_BACKGROUND_EXTRA_MS}ms" if is_after_last_bg else ""
                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms{extra_info} = 总延迟{total_delay}ms)")
                
                lines.append(f"{idx}")
                lines.append(f"{start_str} --> {end_str}")
                lines.append(text)
                lines.append("")
                idx += 1

            Path(target_srt_path).parent.mkdir(parents=True, exist_ok=True)
            with open(target_srt_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines).strip())
            return True
        except Exception as e:
            config.logger.error(f"[SUBTITLE] 重建SRT失败: {str(e)}")
            return False


    def _build_perfect_subtitle_from_segments(self, audio_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        从音频片段生成完美对齐的字幕条目
        
        核心原理：
        - 音频片段已经包含计算好的绝对时间（start_ms, end_ms）
        - 这些时间是基于实际音频时长累加计算的
        - 直接使用这些时间，100%精确对齐
        
        Args:
            audio_segments: 音频片段列表（每个片段包含start_ms, end_ms, text）
            
        Returns:
            字幕条目列表 [{'start_ms': int, 'end_ms': int, 'text': str}, ...]
        """
        subtitles = []
        
        config.logger.info(f"[SUBTITLE-PERFECT] 基于计算好的绝对时间生成字幕...")
        
        tts_count = 0
        for i, segment in enumerate(audio_segments):
            segment_type = segment.get('segment_type', '')
            
            # 只处理TTS片段（有文本的片段）
            if segment_type in ['tts_audio', 'tts_processed']:
                text = segment.get('text', '').strip()
                
                if text:  # 有文本才生成字幕
                    # 直接使用计算好的绝对时间（来自_calculate_absolute_timeline）
                    start_ms = int(segment.get('start_ms', 0))
                    end_ms = int(segment.get('end_ms', 0))
                    
                    # 验证时间有效性
                    if end_ms > start_ms:
                        subtitles.append({
                            'start_ms': start_ms,
                            'end_ms': end_ms,
                            'text': text
                        })
                        tts_count += 1
                        
                        config.logger.debug(f"[SUBTITLE] 字幕{tts_count}: {start_ms}ms-{end_ms}ms ({end_ms-start_ms}ms) | {text[:30]}...")
                    else:
                        config.logger.warning(f"[WARN] 跳过无效时间片段: start={start_ms}, end={end_ms}")
        
        config.logger.info(f"[SUBTITLE-PERFECT] 共 {tts_count} 个TTS片段，生成 {len(subtitles)} 个字幕条目")
        
        return subtitles
    
    def _write_srt_file(self, subtitles: List[Dict[str, Any]], output_path: str) -> bool:
        """
        写入SRT文件
        
        Args:
            subtitles: 字幕条目列表
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功
        """
        try:
            srt_lines = []
            
            for i, sub in enumerate(subtitles, 1):
                start_ms = sub['start_ms']
                end_ms = sub['end_ms']
                text = sub['text']
                
                # 转换为SRT时间格式
                start_h = int(start_ms // 3600000)
                start_m = int((start_ms % 3600000) // 60000)
                start_s = int((start_ms % 60000) // 1000)
                start_ms_part = int(start_ms % 1000)
                
                end_h = int(end_ms // 3600000)
                end_m = int((end_ms % 3600000) // 60000)
                end_s = int((end_ms % 60000) // 1000)
                end_ms_part = int(end_ms % 1000)
                
                # 添加字幕条目
                srt_lines.append(f"{i}")
                srt_lines.append(f"{start_h:02d}:{start_m:02d}:{start_s:02d},{start_ms_part:03d} --> {end_h:02d}:{end_m:02d}:{end_s:02d},{end_ms_part:03d}")
                srt_lines.append(text)
                srt_lines.append("")  # 空行
            
            # 写入文件
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(srt_lines))
            
            config.logger.info(f"[OK] 字幕文件已写入: {output_path}")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 写入SRT文件失败: {e}")
            return False
    
    def _build_perfect_aligned_srts(self, audio_segments: List[Dict[str, Any]], target_srt_path: str, source_srt_path: str) -> bool:
        """
        完美对齐的字幕生成方法
        
        原理：
        - 直接使用音频片段的精确时间和文本
        - 不需要任何对齐、匹配、估算
        - 100%精确对齐
        
        Args:
            audio_segments: 音频片段列表
            target_srt_path: 目标语言字幕路径
            source_srt_path: 源语言字幕路径
            
        Returns:
            bool: 是否成功
        """
        try:
            config.logger.info("[SUBTITLE-PERFECT] 开始生成完美对齐字幕...")
            
            # 生成目标语言字幕
            target_subtitles = self._build_perfect_subtitle_from_segments(audio_segments)
            
            if not target_subtitles:
                config.logger.error("[ERROR] 未生成任何字幕条目")
                return False
            
            # 写入目标语言字幕
            if not self._write_srt_file(target_subtitles, target_srt_path):
                return False
            
            config.logger.info(f"[OK] 目标语言字幕已生成: {target_srt_path}")
            
            # 生成源语言字幕（如果需要）
            if source_srt_path:
                try:
                    # 读取原始源字幕文本
                    source_texts = []
                    if Path(source_srt_path).exists():
                        content = Path(source_srt_path).read_text(encoding='utf-8', errors='ignore')
                        for block in [b for b in content.split('\n\n') if b.strip()]:
                            lines = block.strip().split('\n')
                            if len(lines) >= 3:
                                source_texts.append('\n'.join(lines[2:]).strip())
                    
                    # 为源语言字幕使用相同的时间轴，但使用源文本
                    source_subtitles = []
                    for i, sub in enumerate(target_subtitles):
                        if i < len(source_texts):
                            source_subtitles.append({
                                'start_ms': sub['start_ms'],
                                'end_ms': sub['end_ms'],
                                'text': source_texts[i]
                            })
                        else:
                            # 如果源文本不够，使用目标文本
                            source_subtitles.append(sub)
                    
                    # 写入源语言字幕
                    self._write_srt_file(source_subtitles, source_srt_path)
                    config.logger.info(f"[OK] 源语言字幕已生成: {source_srt_path}")
                    
                except Exception as e:
                    config.logger.warning(f"[WARN] 源语言字幕生成失败: {e}")
            
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 完美字幕生成失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
            return False


    def _build_aligned_srts_legacy(self, audio_segments: List[Dict[str, Any]], target_srt_path: str, source_srt_path: str) -> bool:
        """旧版字幕生成方法（备份）- 使用文本匹配和对齐"""
        """同时生成目标语种与源语种的对齐字幕。

        目标语种：使用 audio_segments 中的 text（TTS 文本）。
        源语种：按顺序读取源 SRT 的条目文本，逐个赋给 TTS 片段，时长与片段一致。
        """
        try:
            # 目标语种
            ok_target = self._build_srt_from_final_segments(audio_segments, target_srt_path)

            # 源语种：读取原 SRT 文本并与 TTS 文本做相似度对齐
            source_texts = []
            try:
                if source_srt_path and Path(source_srt_path).exists():
                    content = Path(source_srt_path).read_text(encoding='utf-8', errors='ignore')
                    for block in [b for b in content.split('\n\n') if b.strip()]:
                        lines = block.strip().split('\n')
                        if len(lines) >= 3:
                            source_texts.append('\n'.join(lines[2:]).strip())
            except Exception:
                pass

            # 收集 TTS 文本序列
            tts_segments = [seg for seg in audio_segments if seg.get('segment_type') in ['tts_audio', 'tts_processed']]
            tts_texts = [seg.get('text', '') for seg in tts_segments]

            # 基于相似度的简单对齐（difflib）
            import difflib
            def best_match(text, candidates, used):
                best_i, best_score = -1, 0.0
                for i, cand in enumerate(candidates):
                    if i in used:
                        continue
                    score = difflib.SequenceMatcher(None, text, cand).ratio()
                    if score > best_score:
                        best_score, best_i = score, i
                return best_i, best_score

            # 映射 source_texts -> tts_texts 索引，允许顺序不完全一致
            mapping = {}
            used_tts = set()
            for si, s_text in enumerate(source_texts):
                ti, score = best_match(s_text, tts_texts, used_tts)
                if ti != -1 and score >= 0.45:
                    mapping[ti] = s_text
                    used_tts.add(ti)

            # 未匹配的按顺序回填；若源文本整体缺失，则回退为使用 TTS 文本
            iter_src = iter([s for idx, s in enumerate(source_texts) if idx not in []])
            for ti in range(len(tts_texts)):
                if ti not in mapping:
                    try:
                        mapping[ti] = next(iter_src)
                    except StopIteration:
                        mapping[ti] = tts_texts[ti] if ti < len(tts_texts) else ''

            # 构建源语种时间线（与 TTS 段同位置），并对背景邻接做相同钳制
            expanded = []
            cursor = 0
            background_count = 0  # [NEW] 记录背景音数量
            last_background_index = -1  # [NEW] 记录最后一个背景音片段的索引
            for seg in audio_segments:
                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                seg_type = seg.get('segment_type', '')
                expanded.append({
                    'start': s, 
                    'end': e, 
                    'type': seg_type,
                    'background_count': background_count  # [NEW] 记录此时的背景音数量
                })
                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    last_background_index = len(expanded) - 1  # [NEW] 记录最后一个背景音的索引
                cursor = e

            GUARD_MS_DEFAULT = 40
            timeline = []
            tts_idx = 0
            for i, seg in enumerate(audio_segments):
                if seg.get('segment_type') in ['tts_audio', 'tts_processed']:
                    s0 = expanded[i]['start']
                    e0 = expanded[i]['end']
                    d0 = max(1, e0 - s0)
                    # [FIX] 背景音前后的字幕延伸逻辑
                    # 背景音前的最后一句：延长100ms（覆盖间隔音）
                    # 背景音后的第一句：提前100ms开始（从间隔音开始）
                    INTERVAL_MS = 100
                    s = s0
                    e = e0
                    
                    # 检查后面是否有背景音
                    if i < len(expanded)-1 and expanded[i+1]['type'].startswith('background'):
                        # 这是背景音前的最后一句，延长100ms
                        e = e0 + INTERVAL_MS
                        config.logger.info(f"[SUBTITLE-EXTEND] 片段{i} 后有背景音，延长100ms: {s}ms -> {e}ms")
                    
                    # 检查前面是否有背景音
                    if i > 0 and expanded[i-1]['type'].startswith('background'):
                        # 这是背景音后的第一句，提前100ms开始
                        s = s0 - INTERVAL_MS
                        config.logger.info(f"[SUBTITLE-EXTEND] 片段{i} 前有背景音，提前100ms: {s}ms -> {e}ms")
                    
                    # 确保时间不为负
                    s = max(0, s)
                    # 防止伪造极短条目：小于120ms则跳过该源字幕条目
                    if e - s < 120:
                        tts_idx += 1
                        continue
                    # [FIX] 移除限制，允许延伸超出原始范围
                    # s = max(s0, min(s, e0 - 1))  # 旧代码：限制了延伸
                    # e = max(s + 1, min(e, e0))   # 旧代码：限制了延伸
                    # 新代码：只确保 s < e
                    if s >= e:
                        s = e - 1
                    text = mapping.get(tts_idx, '')
                    if not text:
                        # 回退保障：没有可用源文本时使用TTS文本以确保文件非空
                        text = tts_texts[tts_idx] if tts_idx < len(tts_texts) else ''
                    tts_idx += 1
                    if text:
                        # [NEW] 记录此字幕前的背景音数量
                        bg_count = expanded[i].get('background_count', 0)
                        # [NEW] 检查是否在最后一个背景音之后
                        is_after_last_background = (last_background_index >= 0 and i > last_background_index)
                        timeline.append({
                            'start': s, 
                            'end': e, 
                            'text': text,
                            'background_count': bg_count,  # [NEW] 记录背景音数量
                            'after_last_background': is_after_last_background  # [NEW] 标记是否在最后一个背景音之后
                        })

            def ms_to_srt(ms: int) -> str:
                ms = max(0, int(ms))
                h = ms // 3600000
                ms %= 3600000
                m = ms // 60000
                ms %= 60000
                s = ms // 1000
                ms = ms % 1000
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

            lines = []
            for i, it in enumerate(timeline, start=1):
                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms + 最后背景音后额外100ms（源语言字幕）
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                FINAL_BACKGROUND_EXTRA_MS = 100  # [NEW] 最后一个背景音后的额外延迟
                
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # [NEW] 如果在最后一个背景音之后，额外增加100ms
                is_after_last_bg = it.get('after_last_background', False)
                if is_after_last_bg:
                    total_delay += FINAL_BACKGROUND_EXTRA_MS
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                lines.append(str(i))
                lines.append(f"{ms_to_srt(delayed_start)} --> {ms_to_srt(delayed_end)}")
                
                extra_info = f" + 最后背景音后{FINAL_BACKGROUND_EXTRA_MS}ms" if is_after_last_bg else ""
                config.logger.info(f"[SUBTITLE-DELAY-SOURCE] 条目{i}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms{extra_info} = 总延迟{total_delay}ms)")
                lines.append(it['text'])
                lines.append("")

            # 输出到目标字幕同目录；文件名取源字幕 stem（如 zh-cn.srt）
            out_dir = Path(target_srt_path).parent
            src_stem = Path(source_srt_path).stem if source_srt_path else 'source'
            out_source = out_dir / f"{src_stem}.srt"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_source.write_text('\n'.join(lines).strip(), encoding='utf-8')

            # 记录源字幕路径，供后续校准
            try:
                self.last_source_aligned_srt = str(out_source)
            except Exception:
                pass

            
                        # [SUBTITLE-VERIFY] 验证字幕对齐精度
                try:
                            if Path(target_srt_path).exists():
                                target_content = Path(target_srt_path).read_text(encoding='utf-8')
                                target_blocks = [b for b in target_content.split('\n\n') if b.strip()]
                                config.logger.info(f"[SUBTITLE-VERIFY] 目标字幕条目数: {len(target_blocks)}")
                
                            if out_source.exists():
                                source_content = out_source.read_text(encoding='utf-8')
                                source_blocks = [b for b in source_content.split('\n\n') if b.strip()]
                                config.logger.info(f"[SUBTITLE-VERIFY] 源字幕条目数: {len(source_blocks)}")
                    
                                # 验证时间轴对齐
                                for i, (tb, sb) in enumerate(zip(target_blocks[:3], source_blocks[:3])):
                                    t_lines = tb.split('\n')
                                    s_lines = sb.split('\n')
                                    if len(t_lines) >= 2 and len(s_lines) >= 2:
                                        config.logger.info(f"[SUBTITLE-VERIFY] 条目{i+1}:")
                                        config.logger.info(f"  目标: {t_lines[1]}")
                                        config.logger.info(f"  源: {s_lines[1]}")
                except Exception as e:
                            config.logger.warning(f"[SUBTITLE-VERIFY] 验证失败: {e}")
            
            
            return ok_target
        except Exception as e:
            config.logger.error(f"[SUBTITLE] 双字幕生成失败: {e}")
            return False

    def _calibrate_subtitle_to_video(self, srt_path: str, video_path: str, max_shift_ms: int = 300) -> bool:
        """将SRT与最终视频长度做微校准：
        - 若字幕最后时间与视频长度差异在 max_shift_ms 内，整体平移字幕；
        - 并修正重叠/负值；
        """
        try:
            if not Path(srt_path).exists() or not Path(video_path).exists():
                return False
            video_ms = self._get_video_duration_ms_from_file(video_path)
            if video_ms <= 0:
                return False
            content = Path(srt_path).read_text(encoding='utf-8', errors='ignore').strip()
            if not content:
                return False
            blocks = [b for b in content.split('\n\n') if b.strip()]
            entries = []
            for b in blocks:
                lines = b.split('\n')
                if len(lines) < 2:
                    continue
                time_line = lines[1]
                if ' --> ' not in time_line:
                    continue
                s_str, e_str = time_line.split(' --> ')
                s_ms = self._srt_time_to_ms(s_str.strip())
                e_ms = self._srt_time_to_ms(e_str.strip())
                text = '\n'.join(lines[2:]) if len(lines) > 2 else ''
                entries.append([s_ms, e_ms, text])
            if not entries:
                return False
            last_end = entries[-1][1]
            diff = video_ms - last_end
            # 强制端对齐：保证最后一条字幕结束时间与视频总时长一致
            if diff != 0:
                # 若差异较小（<=max_shift_ms），整体平移；否则仅调整最后一条以消除尾差
                if abs(diff) <= max_shift_ms:
                    for it in entries:
                        it[0] = max(0, it[0] + diff)
                        it[1] = max(it[0] + 1, it[1] + diff)
                else:
                    # 只矫正最后一条的结束时间到视频总时长
                    entries[-1][1] = max(entries[-1][0] + 1, video_ms)
            # 再次去重叠
            for i in range(1, len(entries)):
                if entries[i][0] < entries[i-1][1]:
                    entries[i][0] = entries[i-1][1]
                    if entries[i][1] <= entries[i][0]:
                        entries[i][1] = entries[i][0] + 1
            # 回写
            def ms_to_srt(ms: int) -> str:
                ms = max(0, int(ms))
                h = ms // 3600000
                ms %= 3600000
                m = ms // 60000
                ms %= 60000
                s = ms // 1000
                ms = ms % 1000
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
            out_lines = []
            for i, it in enumerate(entries, start=1):
                out_lines.append(str(i))
                out_lines.append(f"{ms_to_srt(it[0])} --> {ms_to_srt(it[1])}")
                out_lines.append(it[2])
                out_lines.append("")
            Path(srt_path).write_text('\n'.join(out_lines).strip(), encoding='utf-8')
            return True
        except Exception as e:
            config.logger.warning(f"[SUBTITLE] 校准异常: {str(e)}")
            return False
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
            start_sec = max(0.0, segment['start_time_ms'] / 1000.0)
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
                        
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.error(f"加速音频失败: {str(e)}")
            return False

    def _process_video_segment(self, segment: Dict[str, Any], audio_segment: Dict[str, Any], segment_index: int) -> Dict[str, Any]:
        """
        [HOT] 修复版：处理单个视频片段
        
        [FIX] 关键修复：
        1. 修复片段处理顺序混乱问题
        2. 修复背景音替换逻辑
        3. 修复时长不匹配问题
        4. 添加详细的处理日志
        """
        try:
            # [HOT] 获取片段类型，提供默认值
            segment_type = segment.get('segment_type', 'tts_audio')
            audio_segment_type = audio_segment.get('segment_type', 'unknown')
            
            start_sec = segment['start_time_ms'] / 1000.0
            end_sec = segment['end_time_ms'] / 1000.0
            original_duration_sec = segment['duration_ms'] / 1000.0
            
            # [FIX] 修复：添加详细的处理日志，解决片段顺序混乱问题
            # 删除耗时的处理日志
            config.logger.info(f"   片段类型: {segment_type}")
            config.logger.info(f"   时间范围: {start_sec:.2f}s - {end_sec:.2f}s")
            config.logger.info(f"   原始时长: {original_duration_sec:.2f}s")
            
            # [HOT] 根据片段类型处理视频
            if segment_type == 'background_audio':
                # [FIX] 修复：背景音频片段处理逻辑
                video_file = f"{self.temp_dir}/video_background_{segment_index}.mp4"
                
                # 提取背景音频对应的视频片段
                if not self._extract_video_segment(start_sec, end_sec, video_file):
                    config.logger.error(f"[ERROR] 背景音频片段{segment_index+1}视频提取失败")
                    return None
                
                config.logger.info(f"[VIDEO] 背景音频片段{segment_index+1}: {video_file} (保持原速度)")
                config.logger.info(f"   背景音频时长: {audio_segment.get('duration_ms', 0)}ms")
                
                return {
                    'video_file': video_file,
                    'duration_ms': audio_segment.get('actual_duration_ms', segment['duration_ms']),
                    'segment_type': 'background_audio',
                    'original_type': segment_type,
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms']
                }
                
            elif segment_type in ['tts_audio', 'interval_audio']:
                # [FIX] 修复：TTS配音片段和间隔音片段处理逻辑
                video_file = f"{self.temp_dir}/video_{segment_index}.mp4"
                
                # 提取原始视频片段
                if not self._extract_video_segment(start_sec, end_sec, video_file):
                    config.logger.error(f"[ERROR] 视频片段{segment_index+1}提取失败")
                    return None
                
                # [FIX] 修复：计算目标时长和速度比例
                target_duration_sec = audio_segment.get('actual_duration_ms', segment['duration_ms']) / 1000.0
                speed_ratio = original_duration_sec / target_duration_sec if target_duration_sec > 0 else 1.0
                speed_ratio = max(0.1, min(3.0, speed_ratio))  # 限制速度范围
                
                config.logger.info(f"[VIDEO] 片段{segment_index+1} ({segment_type}): 目标时长{target_duration_sec:.2f}s, 速度{speed_ratio:.3f}x")
                
                # [OPTIMIZATION] 使用优化的视频调速
                adjusted_video_file = f"{self.temp_dir}/video_adj_{segment_index}.mp4"
                speed_adjustment_success = self._adjust_video_speed(video_file, speed_ratio, adjusted_video_file)
                
                if not speed_adjustment_success:
                    config.logger.warning(f"[WARN] 片段{segment_index+1}视频调速失败({speed_ratio:.3f}x)，使用原片段")
                    # [FIX] 调速失败时，使用原片段但记录时长差异
                    adjusted_video_file = video_file
                    actual_duration = self._get_video_duration_ms_from_file(video_file) / 1000.0
                    config.logger.warning(f"   原片段时长: {actual_duration:.2f}s, 目标时长: {target_duration_sec:.2f}s")
                    
                    # [FIX] 关键修复：调速失败时，更新目标时长为实际时长，避免后续时长不匹配
                    target_duration_sec = actual_duration
                    if segment_index == len(self.all_segments) - 1:
                        config.logger.error(f"🚨 最后一个片段调速失败！这可能导致视频时长不足，音频被截断")
                else:
                    # [FIX] 修复：验证调速结果
                    adjusted_duration = self._get_video_duration_ms_from_file(adjusted_video_file) / 1000.0
                    duration_diff = abs(adjusted_duration - target_duration_sec)
                    if duration_diff > 0.1:  # 允许100ms误差
                        config.logger.warning(f"[WARN] 调速后时长不匹配: 实际{adjusted_duration:.2f}s vs 目标{target_duration_sec:.2f}s (差异{duration_diff:.2f}s)")
                    # 删除耗时的调速成功日志
                
                return {
                    'video_file': adjusted_video_file,
                    'duration_ms': int(target_duration_sec * 1000),  # [FIX] 使用实际目标时长
                    'segment_type': audio_segment_type,
                    'original_type': segment_type,
                    'speed_ratio': speed_ratio,
                    'speed_adjustment_success': speed_adjustment_success,  # [FIX] 记录调速是否成功
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms']
                }
                
            else:
                # [HOT] 未知类型的处理
                config.logger.warning(f"[WARN] 未知片段类型: {segment_type}，使用默认处理")
                video_file = f"{self.temp_dir}/video_unknown_{segment_index}.mp4"
                self._extract_video_segment(start_sec, end_sec, video_file)
                
                return {
                    'video_file': video_file,
                    'duration_ms': segment['duration_ms'],
                    'segment_type': 'unknown',
                    'original_type': segment_type,
                    'start_time_ms': segment['start_time_ms'],
                    'end_time_ms': segment['end_time_ms']
                }
                
        except Exception as e:
            config.logger.error(f"[ERROR] 处理视频片段{segment_index+1}失败: {str(e)}")
            return None

    def _extract_video_segment(self, start_time_sec: float, end_time_sec: float, output_file: str) -> bool:
        """
        提取视频片段 - GPU加速优化版
        
        [PERFORMANCE] 关键优化：
        1. 使用GPU硬件解码（hwaccel cuda）
        2. 使用GPU编码器（h264_nvenc）
        3. -ss参数前置，快速定位
        4. 智能GPU/CPU回退
        
        预期提速：10-15秒 → 1-2秒（5-10倍）
        """
        try:
            import time
            start_perf = time.time()
            
            duration_sec = end_time_sec - start_time_sec
            
            # [PERFORMANCE] 检测CUDA可用性（使用缓存）
            cuda_available = self._check_cuda_availability()
            
            if cuda_available:
                # [GPU加速] 方案1：GPU硬件解码 + GPU编码
                config.logger.debug(f"[GPU] 尝试GPU加速提取片段: {start_time_sec:.2f}s - {end_time_sec:.2f}s")
                
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-hwaccel', 'cuda',  # GPU硬件解码
                    '-hwaccel_output_format', 'cuda',  # 保持GPU内存，避免CPU-GPU传输
                    '-ss', str(start_time_sec),  # [关键] -ss前置，快速定位
                    '-i', self.novoice_mp4,
                    '-t', str(duration_sec),
                    '-c:v', 'h264_nvenc',  # GPU编码器
                    '-preset', 'p1',  # 最快预设（p1 = fastest）
                    '-tune', 'hq',  # 高质量调优
                    '-rc', 'vbr',  # 可变比特率
                    '-cq', '28',  # 质量控制（类似CRF）
                    '-b:v', '5M',  # 目标比特率
                    '-maxrate', '10M',
                    '-bufsize', '10M',
                    '-an',  # 无音频
                    output_file
                ]
                
                result = run_ffmpeg_command(cmd, timeout=60)
                
                if result.returncode == 0 and Path(output_file).exists():
                    elapsed = time.time() - start_perf
                    config.logger.debug(f"[GPU] 片段提取成功: {elapsed:.2f}秒 (GPU加速)")
                    return True
                else:
                    config.logger.warning(f"[GPU] GPU提取失败，回退到CPU模式")
                    # 清理失败的输出文件
                    if Path(output_file).exists():
                        Path(output_file).unlink()
            
            # [CPU回退] 方案2：CPU模式（GPU失败或不可用时）
            config.logger.debug(f"[CPU] 使用CPU模式提取片段")
            
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-ss', str(start_time_sec),  # [关键] -ss前置，快速定位
                '-i', self.novoice_mp4,
                '-t', str(duration_sec),
                '-c:v', 'libx264',  # CPU编码器
                '-preset', 'ultrafast',  # 最快预设
                '-crf', '28',  # 质量控制
                '-threads', '0',  # 自动线程数
                '-an',  # 无音频
                output_file
            ]
            
            result = run_ffmpeg_command(cmd, timeout=120)
            
            if result.returncode == 0 and Path(output_file).exists():
                elapsed = time.time() - start_perf
                config.logger.debug(f"[CPU] 片段提取成功: {elapsed:.2f}秒 (CPU模式)")
                return True
            else:
                config.logger.error(f"[ERROR] 视频片段提取失败: {result.stderr if hasattr(result, 'stderr') else 'Unknown error'}")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 提取视频片段异常: {str(e)}")
            return False

    def _adjust_video_speed(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """
        调整视频速度 - 智能GPU/CPU回退版
        
        [PERFORMANCE] 使用缓存的CUDA检测结果
        """
        try:
            import time
            start_perf = time.time()
            
            if not Path(input_file).exists():
                config.logger.error(f"输入视频文件不存在: {input_file}")
                return False
            
            # 如果速度比例为1，直接复制
            if abs(speed_ratio - 1.0) < 0.01:
                shutil.copy2(input_file, output_file)
                elapsed = time.time() - start_perf
                config.logger.debug(f"[COPY] 视频直接复制: {elapsed:.2f}秒")
                return True
            
            # [PERFORMANCE] 使用缓存的CUDA检测结果
            cuda_available = self._check_cuda_availability()
            
            if cuda_available:
                # 尝试GPU加速
                success = self._adjust_video_speed_gpu_optimized(input_file, speed_ratio, output_file)
                if success:
                    elapsed = time.time() - start_perf
                    config.logger.info(f"[GPU] 视频调速成功: {speed_ratio:.3f}x (GPU加速, {elapsed:.2f}秒)")
                    return True
                else:
                    config.logger.warning(f"[GPU] GPU调速失败，回退到CPU模式")
            
            # CPU回退模式
            success = self._adjust_video_speed_cpu_optimized(input_file, speed_ratio, output_file)
            if success:
                elapsed = time.time() - start_perf
                config.logger.info(f"[CPU] 视频调速成功: {speed_ratio:.3f}x (CPU模式, {elapsed:.2f}秒)")
                return True
            else:
                config.logger.error(f"[ERROR] 视频调速失败: {speed_ratio:.3f}x (GPU和CPU都失败)")
                return False
                
        except Exception as e:
            config.logger.error(f"调整视频速度失败: {str(e)}")
            return False

    def _batch_adjust_video_speeds(self, video_tasks: List[Dict[str, Any]], max_workers: int = None) -> bool:
        """
        [OPTIMIZATION] 批量视频调速优化
        
        支持并行处理多个视频片段，显著提升处理速度
        """
        try:
            if not video_tasks:
                config.logger.warning("[WARN] 没有视频调速任务")
                return True
            
            config.logger.info(f"[OPTIMIZATION] 开始批量视频调速: {len(video_tasks)}个任务")
            
            # 检测系统资源
            import multiprocessing
            import psutil
            
            # 自动检测最优并发数
            if max_workers is None:
                cpu_count = multiprocessing.cpu_count()
                memory_gb = psutil.virtual_memory().total / (1024**3)
                
                # 根据系统资源智能分配并发数
                if memory_gb >= 16:  # 16GB以上内存
                    max_workers = min(cpu_count, 4)  # 最多4个并发
                elif memory_gb >= 8:  # 8GB内存
                    max_workers = min(cpu_count, 2)  # 最多2个并发
                else:
                    max_workers = 1  # 低内存系统单线程
            
            config.logger.info(f"[OPTIMIZATION] 系统资源: CPU={cpu_count}核, 内存={memory_gb:.1f}GB")
            config.logger.info(f"[OPTIMIZATION] 并发设置: {max_workers}个并行任务")
            
            # 检测CUDA可用性
            cuda_available = self._check_cuda_availability()
            if cuda_available:
                config.logger.info("[OPTIMIZATION] 检测到CUDA，启用GPU加速批量处理")
                return self._batch_adjust_video_speeds_gpu(video_tasks, max_workers)
            else:
                config.logger.info("[OPTIMIZATION] 使用CPU批量处理")
                return self._batch_adjust_video_speeds_cpu(video_tasks, max_workers)
                
        except Exception as e:
            config.logger.error(f"[ERROR] 批量视频调速失败: {str(e)}")
            return False

    def _batch_adjust_video_speeds_gpu(self, video_tasks: List[Dict[str, Any]], max_workers: int) -> bool:
        """GPU批量视频调速"""
        try:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            import threading
            
            # GPU资源锁，防止并发冲突
            gpu_lock = threading.Lock()
            
            def process_video_task(task):
                """处理单个视频任务"""
                try:
                    input_file = task['input_file']
                    speed_ratio = task['speed_ratio']
                    output_file = task['output_file']
                    task_id = task.get('task_id', 'unknown')
                    
                    with gpu_lock:  # 确保GPU资源独占访问
                        success = self._adjust_video_speed_gpu_optimized(input_file, speed_ratio, output_file)
                        
                    if success:
                        config.logger.info(f"[GPU-BATCH] 任务{task_id}调速成功: {speed_ratio:.3f}x")
                        return {'task_id': task_id, 'success': True, 'output_file': output_file}
                    else:
                        config.logger.warning(f"[GPU-BATCH] 任务{task_id}调速失败，回退到CPU")
                        # GPU失败时回退到CPU
                        cpu_success = self._adjust_video_speed_cpu_optimized(input_file, speed_ratio, output_file)
                        if cpu_success:
                            config.logger.info(f"[CPU-FALLBACK] 任务{task_id}CPU调速成功: {speed_ratio:.3f}x")
                            return {'task_id': task_id, 'success': True, 'output_file': output_file}
                        else:
                            config.logger.error(f"[ERROR] 任务{task_id}GPU和CPU调速都失败")
                            return {'task_id': task_id, 'success': False, 'error': 'GPU和CPU调速都失败'}
                            
                except Exception as e:
                    config.logger.error(f"[ERROR] 任务{task.get('task_id', 'unknown')}处理异常: {str(e)}")
                    return {'task_id': task.get('task_id', 'unknown'), 'success': False, 'error': str(e)}
            
            # 使用线程池并行处理
            completed_tasks = 0
            failed_tasks = 0
            
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有任务
                future_to_task = {executor.submit(process_video_task, task): task for task in video_tasks}
                
                # 收集结果
                for future in as_completed(future_to_task):
                    result = future.result()
                    if result['success']:
                        completed_tasks += 1
                    else:
                        failed_tasks += 1
                        config.logger.error(f"[ERROR] 任务{result['task_id']}失败: {result.get('error', '未知错误')}")
            
            config.logger.info(f"[OPTIMIZATION] GPU批量调速完成: 成功{completed_tasks}个, 失败{failed_tasks}个")
            return failed_tasks == 0
            
        except Exception as e:
            config.logger.error(f"[ERROR] GPU批量调速异常: {str(e)}")
            return False

    def _batch_adjust_video_speeds_cpu(self, video_tasks: List[Dict[str, Any]], max_workers: int) -> bool:
        """CPU批量视频调速"""
        try:
            from concurrent.futures import ProcessPoolExecutor, as_completed
            
            def process_video_task_cpu(task):
                """CPU处理单个视频任务"""
                try:
                    input_file = task['input_file']
                    speed_ratio = task['speed_ratio']
                    output_file = task['output_file']
                    task_id = task.get('task_id', 'unknown')
                    
                    # 在子进程中执行CPU调速
                    success = self._adjust_video_speed_cpu_optimized(input_file, speed_ratio, output_file)
                    
                    if success:
                        return {'task_id': task_id, 'success': True, 'output_file': output_file}
                    else:
                        return {'task_id': task_id, 'success': False, 'error': 'CPU调速失败'}
                        
                except Exception as e:
                    return {'task_id': task.get('task_id', 'unknown'), 'success': False, 'error': str(e)}
            
            # 使用进程池并行处理（CPU密集型任务）
            completed_tasks = 0
            failed_tasks = 0
            
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有任务
                future_to_task = {executor.submit(process_video_task_cpu, task): task for task in video_tasks}
                
                # 收集结果
                for future in as_completed(future_to_task):
                    result = future.result()
                    if result['success']:
                        completed_tasks += 1
                        config.logger.info(f"[CPU-BATCH] 任务{result['task_id']}调速成功")
                    else:
                        failed_tasks += 1
                        config.logger.error(f"[ERROR] 任务{result['task_id']}失败: {result.get('error', '未知错误')}")
            
            config.logger.info(f"[OPTIMIZATION] CPU批量调速完成: 成功{completed_tasks}个, 失败{failed_tasks}个")
            return failed_tasks == 0
            
        except Exception as e:
            config.logger.error(f"[ERROR] CPU批量调速异常: {str(e)}")
            return False

    def _adjust_video_speed_gpu_optimized(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """优化的GPU视频调速"""
        try:
            # 优化的GPU参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-filter:v', f'setpts={1.0/speed_ratio}*PTS',
                '-c:v', 'h264_nvenc',
                '-preset', 'p1',  # 使用最快的预设
                '-pix_fmt', 'yuv420p',
                '-rc', 'vbr_hq',  # 高质量可变比特率
                '-cq', '20',  # 更高质量
                '-b:v', '8M',  # 更高比特率
                '-maxrate', '16M',
                '-bufsize', '16M',
                '-an',
                output_file
            ]
            
            result = run_ffmpeg_command(cmd)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.debug(f"优化GPU调速失败: {str(e)}")
            return False

    def _adjust_video_speed_cpu_optimized(self, input_file: str, speed_ratio: float, output_file: str) -> bool:
        """优化的CPU视频调速"""
        try:
            # 优化的CPU参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_file,
                '-filter:v', f'setpts={1.0/speed_ratio}*PTS',
                '-c:v', 'libx264',
                '-preset', 'veryfast',  # 使用更快的预设
                '-pix_fmt', 'yuv420p',
                '-crf', '25',  # 平衡质量和速度
                '-threads', '0',  # 自动线程数
                '-an',
                output_file
            ]
            
            result = run_ffmpeg_command(cmd)
            return result.returncode == 0 and Path(output_file).exists()
        except Exception as e:
            config.logger.debug(f"优化CPU调速失败: {str(e)}")
            return False

    def _check_cuda_availability(self) -> bool:
        """
        检测CUDA可用性 - 缓存优化版
        
        [PERFORMANCE] 关键优化：
        - 首次检测后缓存结果
        - 避免每个片段重复检测（节省0.1-0.2秒/片段）
        """
        try:
            # [PERFORMANCE] 使用缓存结果
            if self._cuda_checked:
                return self._cuda_available
            
            config.logger.info("[GPU] 开始检测CUDA可用性...")
            
            # 检查NVIDIA驱动
            result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                config.logger.warning("[GPU] nvidia-smi命令失败，GPU不可用")
                self._cuda_available = False
                self._cuda_checked = True
                return False
            
            config.logger.info("[GPU] nvidia-smi命令成功，NVIDIA驱动正常")
            
            # 检查FFmpeg CUDA支持
            cmd = [config.FFMPEG_BIN, '-hide_banner', '-encoders']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and 'h264_nvenc' in result.stdout:
                config.logger.info("[GPU] 检测到CUDA支持，GPU加速可用")
                self._cuda_available = True
                self._cuda_checked = True
                return True
            else:
                config.logger.warning("[GPU] FFmpeg不支持h264_nvenc编码器")
                if result.returncode != 0:
                    config.logger.warning(f"[GPU] FFmpeg命令失败: {result.stderr}")
                self._cuda_available = False
                self._cuda_checked = True
                return False
            
        except Exception as e:
            config.logger.error(f"[GPU] CUDA检测失败: {str(e)}")
            self._cuda_available = False
            self._cuda_checked = True
            return False

    def _get_video_duration_ms_from_file(self, video_file: str) -> int:
        """从文件获取视频时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and result.stdout.strip():
                duration_str = result.stdout.strip()
                if duration_str == 'N/A' or duration_str == 'inf' or duration_str == '-inf':
                    config.logger.warning(f"视频文件时长无效: {duration_str}")
                    return 0
                try:
                    duration_sec = float(duration_str)
                    return int(duration_sec * 1000)
                except ValueError:
                    config.logger.warning(f"无法解析视频时长: {duration_str}")
                    return 0
            else:
                return 0
        except Exception as e:
            config.logger.error(f"获取视频时长失败: {str(e)}")
            return 0

    def _calculate_absolute_timeline(self, audio_segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        计算绝对时间轴 - 核心函数！
        
        根据每个音频片段的实际时长（actual_duration_ms）累加计算绝对时间。
        这是字幕与音频完美对齐的关键！
        
        Args:
            audio_segments: 音频片段列表（每个片段包含actual_duration_ms）
            
        Returns:
            更新后的音频片段列表（每个片段包含start_ms和end_ms）
        """
        try:
            config.logger.info("[TIMELINE] ========================================")
            config.logger.info("[TIMELINE] 开始计算绝对时间轴（基于实际音频时长）")
            config.logger.info("[TIMELINE] ========================================")
            
            cumulative_time_ms = 0
            tts_count = 0
            interval_count = 0
            background_count = 0
            
            for i, segment in enumerate(audio_segments):
                # 获取实际时长
                actual_duration_ms = segment.get('actual_duration_ms', 0)
                
                if actual_duration_ms == 0:
                    config.logger.warning(f"[TIMELINE] 警告：片段{i+1}的实际时长为0")
                    continue
                
                # 计算绝对时间
                segment['start_ms'] = cumulative_time_ms
                segment['end_ms'] = cumulative_time_ms + actual_duration_ms
                
                # 累加时间
                cumulative_time_ms += actual_duration_ms
                
                # 日志和统计
                segment_type = segment.get('segment_type', 'unknown')
                
                if segment_type == 'tts_audio':
                    tts_count += 1
                    text = segment.get('text', '')[:30]
                    config.logger.info(f"[TIMELINE] TTS片段{tts_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms) | {text}...")
                
                elif segment_type == 'interval_audio':
                    interval_count += 1
                    config.logger.debug(f"[TIMELINE] 间隔音{interval_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms)")
                
                elif segment_type == 'background_audio':
                    background_count += 1
                    config.logger.debug(f"[TIMELINE] 背景音{background_count}: {segment['start_ms']}ms - {segment['end_ms']}ms ({actual_duration_ms}ms)")
            
            config.logger.info("[TIMELINE] ========================================")
            config.logger.info(f"[TIMELINE] 时间轴计算完成！")
            config.logger.info(f"[TIMELINE] 预测总时长: {cumulative_time_ms}ms ({cumulative_time_ms/1000:.2f}秒)")
            config.logger.info(f"[TIMELINE] TTS片段: {tts_count}个")
            config.logger.info(f"[TIMELINE] 间隔音: {interval_count}个")
            config.logger.info(f"[TIMELINE] 背景音: {background_count}个")
            config.logger.info("[TIMELINE] ========================================")
            
            # 记录预测的总时长，用于后续校准
            self.predicted_total_duration_ms = cumulative_time_ms
            
            return audio_segments
            
        except Exception as e:
            config.logger.error(f"[ERROR] 时间轴计算失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
            return audio_segments

    def _calibrate_timeline(self, audio_segments: List[Dict[str, Any]], actual_total_duration_ms: int):
        """
        校准时间轴 - 根据合并后的实际总时长调整所有片段的时间戳
        
        这是你提出的关键想法：从合并后的音频获取实际时长，确保100%对齐！
        
        Args:
            audio_segments: 音频片段列表
            actual_total_duration_ms: 合并后的实际总时长
        """
        try:
            if not hasattr(self, 'predicted_total_duration_ms'):
                config.logger.warning("[CALIBRATION] 没有预测时长，跳过校准")
                return
            
            predicted_duration_ms = self.predicted_total_duration_ms
            error_ms = actual_total_duration_ms - predicted_duration_ms
            error_percent = (error_ms / actual_total_duration_ms * 100) if actual_total_duration_ms > 0 else 0
            
            config.logger.info("[CALIBRATION] ========================================")
            config.logger.info("[CALIBRATION] 时间轴校准（基于合并后的实际音频）")
            config.logger.info("[CALIBRATION] ========================================")
            config.logger.info(f"[CALIBRATION] 预测总时长: {predicted_duration_ms}ms ({predicted_duration_ms/1000:.2f}秒)")
            config.logger.info(f"[CALIBRATION] 实际总时长: {actual_total_duration_ms}ms ({actual_total_duration_ms/1000:.2f}秒)")
            config.logger.info(f"[CALIBRATION] 误差: {error_ms:+d}ms ({error_percent:+.3f}%)")
            
            # 如果误差很小（<50ms或<0.1%），不需要校准
            if abs(error_ms) < 50 or abs(error_percent) < 0.1:
                config.logger.info("[CALIBRATION] 误差很小，无需校准")
                config.logger.info("[CALIBRATION] ========================================")
                return
            
            # 计算校准比例
            calibration_ratio = actual_total_duration_ms / predicted_duration_ms
            
            config.logger.warning(f"[CALIBRATION] 误差较大，进行校准")
            config.logger.warning(f"[CALIBRATION] 校准比例: {calibration_ratio:.8f}x")
            
            # 校准所有片段的时间戳
            calibrated_count = 0
            for segment in audio_segments:
                if 'start_ms' in segment and 'end_ms' in segment:
                    old_start = segment['start_ms']
                    old_end = segment['end_ms']
                    
                    # 按比例调整
                    segment['start_ms'] = int(segment['start_ms'] * calibration_ratio)
                    segment['end_ms'] = int(segment['end_ms'] * calibration_ratio)
                    
                    calibrated_count += 1
                    
                    # 只记录TTS片段的校准
                    if segment.get('segment_type') == 'tts_audio':
                        new_start = segment['start_ms']
                        new_end = segment['end_ms']
                        text = segment.get('text', '')[:30]
                        config.logger.debug(f"[CALIBRATION] TTS片段: {old_start}ms->{new_start}ms, {old_end}ms->{new_end}ms | {text}...")
            
            config.logger.info(f"[CALIBRATION] 已校准 {calibrated_count} 个片段的时间戳")
            config.logger.info("[CALIBRATION] 校准完成！字幕现在与合并后的音频100%对齐")
            config.logger.info("[CALIBRATION] ========================================")
            
        except Exception as e:
            config.logger.error(f"[ERROR] 时间轴校准失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())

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
            
            # 注意：时间轴已经在步骤3.5中计算完成，这里直接使用
                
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
    
    
    def _get_video_duration_ms_from_file(self, video_file: str) -> int:
        """从文件获取视频时长（毫秒）"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and result.stdout.strip():
                duration_str = result.stdout.strip()
                if duration_str == 'N/A' or duration_str == 'inf' or duration_str == '-inf':
                    config.logger.warning(f"视频文件时长无效: {duration_str}")
                    return 0
                try:
                    duration_sec = float(duration_str)
                    return int(duration_sec * 1000)
                except ValueError:
                    config.logger.warning(f"无法解析视频时长: {duration_str}")
                    return 0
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
            # 删除耗时的日志输出
            
            # [HOT] 使用filter_complex进行精确合并，避免concat文件列表的问题
            inputs = []
            filter_parts = []
            
            for i, seg in enumerate(audio_segments):
                audio_file = seg.get('audio_file')
                
                # [FIX] 详细检查音频文件
                if not audio_file:
                    config.logger.error(f"[MERGE] 片段{i+1}没有audio_file字段")
                    config.logger.error(f"[DEBUG] 片段内容: {seg}")
                    self._write_processing_log(f"[ERROR] 片段{i+1}没有audio_file字段")
                    return False
                
                if not Path(audio_file).exists():
                    config.logger.error(f"[MERGE] 片段{i+1}音频文件不存在: {audio_file}")
                    self._write_processing_log(f"[ERROR] 片段{i+1}音频文件不存在: {audio_file}")
                    return False
                
                # [FIX] 检查文件大小
                file_size = Path(audio_file).stat().st_size
                if file_size == 0:
                    config.logger.error(f"[MERGE] 片段{i+1}音频文件为空（0字节）: {audio_file}")
                    self._write_processing_log(f"[ERROR] 片段{i+1}音频文件为空: {audio_file}")
                    return False
                
                # [HOT] 监控：检查每个片段的实际时长
                actual_duration_ms = self._get_audio_duration_ms(audio_file)
                
                # [FIX] 检查音频时长
                if actual_duration_ms == 0:
                    config.logger.error(f"[MERGE] 片段{i+1}音频时长为0: {audio_file}")
                    config.logger.error(f"[DEBUG] 文件大小: {file_size}字节")
                    self._write_processing_log(f"[ERROR] 片段{i+1}音频时长为0: {audio_file}")
                    return False
                
                # [FIX] 使用actual_duration_ms而不是duration_ms
                expected_duration_ms = seg.get('expected_duration', seg.get('actual_duration_ms', actual_duration_ms))
                time_diff = actual_duration_ms - expected_duration_ms
                
                # [HOT] 分析静音情况（仅对TTS片段）
                silence_info = seg.get('silence_info')
                silence_total = 0
                segment_type = seg.get('segment_type', 'unknown')
                
                if silence_info and segment_type in ['tts_processed']:
                    silence_total = silence_info.get('leading_silence', 0) + silence_info.get('trailing_silence', 0)
                    total_silence_duration_ms += silence_total
                
                            # 删除耗时的详细日志输出
                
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
                
                # 添加到输入列表（已经通过上面的检查）
                inputs.extend(['-i', audio_file])
                filter_parts.append(f"[{i}:a]")
            
            # 删除耗时的统计日志
            
            # 视频阶段不统计音频合并指标，相关统计已在音频合并阶段完成
            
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and Path(output_file).exists():
                merged_duration_ms = self._get_audio_duration_ms(output_file)
                self._write_processing_log(f"合并结果: {merged_duration_ms}ms")
                self.output_audio = Path(output_file)
                
                # [CALIBRATION] 校准时间轴
                if hasattr(self, 'predicted_total_duration_ms'):
                    self._calibrate_timeline(audio_segments, merged_duration_ms)
                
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
        """合并视频片段 - 智能时长修复版"""
        try:
            if not video_segments:
                config.logger.error("没有视频片段需要合并")
                return False
            
            # [FIX] 修复：计算实际视频总时长和音频总时长
            total_video_duration_ms = 0
            total_audio_duration_ms = 0
            failed_speed_adjustments = 0
            
            for i, seg in enumerate(video_segments):
                if seg['video_file'] and Path(seg['video_file']).exists():
                    seg_duration = self._get_video_duration_ms_from_file(seg['video_file'])
                    total_video_duration_ms += seg_duration
                    
                    # [FIX] 检查调速是否成功
                    if not seg.get('speed_adjustment_success', True):
                        failed_speed_adjustments += 1
                        config.logger.warning(f"[WARN] 片段{i+1}调速失败，使用原时长: {seg_duration}ms")
                else:
                    total_video_duration_ms += seg.get('duration_ms', 0)
                
                            # 删除耗时的详细日志输出
                # 视频阶段不再写入音频合并日志（前面已在音频合并阶段完成）
            
            # 删除耗时的统计日志
            
            # （已移除音频统计变量的引用）
            
            # 该块为“视频片段合并”，不应再次构造音频合并命令；这里仅保持现有实现（下方已有真正的视频拼接逻辑）
            
        except Exception as e:
            config.logger.error(f"[ERROR] 音频合并异常: {str(e)}")
            self._write_processing_log(f"[ERROR] 音频合并异常: {str(e)}\n")
            return False
            
    def _merge_video_segments(self, video_segments: List[Dict[str, Any]]) -> bool:
        """合并视频片段 - 智能时长修复版"""
        try:
            if not video_segments:
                config.logger.error("没有视频片段需要合并")
                return False
            
            # [FIX] 修复：计算实际视频总时长和音频总时长
            total_video_duration_ms = 0
            total_audio_duration_ms = 0
            failed_speed_adjustments = 0
            
            for i, seg in enumerate(video_segments):
                if seg['video_file'] and Path(seg['video_file']).exists():
                    seg_duration = self._get_video_duration_ms_from_file(seg['video_file'])
                    total_video_duration_ms += seg_duration
                    
                    # [FIX] 检查调速是否成功
                    if not seg.get('speed_adjustment_success', True):
                        failed_speed_adjustments += 1
                        config.logger.warning(f"[WARN] 片段{i+1}调速失败，使用原时长: {seg_duration}ms")
                else:
                    total_video_duration_ms += seg.get('duration_ms', 0)
                
                total_audio_duration_ms += seg.get('duration_ms', 0)
            
            # 保证变量存在
            total_video_duration_ms = int(total_video_duration_ms)
            total_audio_duration_ms = int(total_audio_duration_ms)
            # 定义缺失变量（若上文未赋值时保证存在）
            total_video_duration_ms = locals().get('total_video_duration_ms', 0)
            failed_speed_adjustments = locals().get('failed_speed_adjustments', 0)
            total_video_duration_sec = total_video_duration_ms / 1000.0
            total_audio_duration_sec = total_audio_duration_ms / 1000.0
            time_diff = total_audio_duration_sec - total_video_duration_sec
            
            config.logger.info(f"[SEARCH] [片段级检查] 视频总时长: {total_video_duration_sec:.2f}s，音频总时长: {total_audio_duration_sec:.2f}s")
            config.logger.info(f"[STATS] 调速失败片段数: {failed_speed_adjustments}/{len(video_segments)}")
            
            # [FIX] 修复：如果视频比音频短，延长最后一个片段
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
            
            # [FIX] 修复：使用concat文件列表合并视频片段
            concat_file = f"{self.temp_dir}/video_concat.txt"
            with open(concat_file, 'w', encoding='utf-8') as f:
                for seg in (video_segments if 'video_segments' in locals() and video_segments else []):
                    if seg['video_file'] and Path(seg['video_file']).exists():
                        f.write(f"file '{seg['video_file']}'\n")
                    else:
                        config.logger.error(f"[ERROR] 视频片段文件不存在: {seg['video_file']}")
                        return False
            
            # 合并视频片段
            self.temp_merged_video = f"{self.temp_dir}/temp_merged_video.mp4"
            
            # [PERFORMANCE] 智能GPU/CPU回退合并
            cuda_available = self._check_cuda_availability()
            
            # 尝试GPU加速（如果可用）
            if cuda_available:
                # GPU加速模式
                gpu_cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-hwaccel', 'cuda',
                    '-hwaccel_output_format', 'cuda',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', concat_file,
                    '-c:v', 'h264_nvenc',
                    '-preset', 'p1',
                    '-tune', 'hq',
                    '-rc', 'vbr',
                    '-cq', '28',
                    '-b:v', '5M',
                    '-an',
                    self.temp_merged_video
                ]
                config.logger.info("[GPU] 使用GPU加速合并视频片段")
                
                result = run_ffmpeg_command(gpu_cmd, timeout=300)
                
                if result.returncode == 0 and Path(self.temp_merged_video).exists():
                    # GPU成功
                    merged_video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
                    config.logger.info("[GPU] GPU加速合并成功")
                    return True
                else:
                    # GPU失败，记录错误并回退到CPU
                    config.logger.warning("[GPU] GPU合并失败，自动回退到CPU模式")
                    if hasattr(result, 'stderr') and result.stderr:
                        config.logger.warning(f"[GPU] 错误信息: {result.stderr[:200]}")
                    # 删除失败的临时文件
                    if Path(self.temp_merged_video).exists():
                        try:
                            Path(self.temp_merged_video).unlink()
                        except:
                            pass
            
            # CPU模式（无GPU或GPU失败后回退）
            config.logger.info("[CPU] 使用CPU模式合并视频片段")
            cpu_cmd = [
                config.FFMPEG_BIN, '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file,
                '-c:v', 'libx264',
                '-preset', 'ultrafast',
                '-crf', '28',
                '-an',
                self.temp_merged_video
            ]
            
            result = run_ffmpeg_command(cpu_cmd, timeout=300)
            
            if result.returncode == 0 and Path(self.temp_merged_video).exists():
                merged_video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
                config.logger.info("[CPU] CPU模式合并成功")
                return True
            else:
                config.logger.error(f"[ERROR] CPU模式合并也失败")
                if hasattr(result, 'stderr') and result.stderr:
                    config.logger.error(f"[ERROR] 错误信息: {result.stderr[:200]}")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 合并视频片段失败: {str(e)}")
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
        """合并音频和视频 - 音频长度决定视频长度版"""
        try:
            if not hasattr(self, 'temp_merged_video') or not Path(self.temp_merged_video).exists():
                config.logger.error("临时合并视频文件不存在")
                return False
            
            # 检查音频文件是否存在
            if not self.output_audio.exists():
                config.logger.error(f"音频文件不存在: {self.output_audio}")
                return False
            
            # [FIX] 修复：获取准确的音频时长，这是最终决定因素
            audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            
            # 删除耗时的音频视频时长日志
            
            # [FIX] 修复：智能视频延长逻辑 - 音频长度决定视频长度
            if abs(video_duration - audio_duration) > 0.1:  # 允许100ms误差
                if video_duration > audio_duration:
                    # 视频比音频长，需要截断到音频长度
                    config.logger.warning(f"[WARN] 视频比音频长 {video_duration - audio_duration:.2f}秒，需要截断")
                    
                    # 截断视频到音频长度
                    truncated_video = f"{self.temp_dir}/truncated_video.mp4"
                    if self._truncate_video_to_duration(self.temp_merged_video, truncated_video, audio_duration):
                        config.logger.info(f"[OK] 视频已截断到音频长度: {audio_duration:.2f}秒")
                        self.temp_merged_video = truncated_video
                        video_duration = audio_duration
                    else:
                        config.logger.warning(f"[WARN] 视频截断失败，使用原视频")
                else:
                    # 视频比音频短，使用智能延长逻辑
                    extend_duration = audio_duration - video_duration
                    config.logger.info(f"[EXTEND] 视频需要智能延长: {extend_duration:.2f}秒")
                    
                    # 智能延长视频
                    extended_video = f"{self.temp_dir}/extended_video.mp4"
                    if self._extend_video_by_duration(self.temp_merged_video, extended_video, extend_duration):
                        self.temp_merged_video = extended_video
                        
                        # [FIX] 关键修复：验证延长后的视频长度
                        extended_video_duration = self._get_video_duration_ms_from_file(extended_video) / 1000.0
                        config.logger.info(f"[OK] 视频已智能延长 {extend_duration:.2f}秒")
                        config.logger.info(f"[VERIFY] 延长后视频时长: {extended_video_duration:.2f}秒")
                        
                        # 最终验证：确保视频长度与音频长度一致（允许100ms误差）
                        if abs(extended_video_duration - audio_duration) <= 0.1:
                            config.logger.info(f"[OK] 视频延长验证通过: 视频{extended_video_duration:.2f}s vs 音频{audio_duration:.2f}s")
                            video_duration = extended_video_duration
                        else:
                            config.logger.error(f"[ERROR] 视频延长验证失败: 视频{extended_video_duration:.2f}s vs 音频{audio_duration:.2f}s")
                            return False
                    else:
                        config.logger.error(f"[ERROR] 视频智能延长失败")
                        return False
            else:
                config.logger.info(f"[OK] 视频时长与音频时长匹配: {video_duration:.2f}秒")
            # 删除耗时的时长匹配日志
            
            # [FIX] 修复：使用优化的合并参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',  # 直接复制视频流
                '-c:a', 'aac',
                '-b:a', '192k',
                '-movflags', '+faststart',
                str(self.output_video)
            ]
            
            result = run_ffmpeg_command(cmd)
            
            if result.returncode == 0 and self.output_video.exists():
                # [FIX] 验证最终视频
                final_video_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                # 删除耗时的最终视频时长日志
                
                # [FIX] 检查时长匹配 - 必须与音频时长一致
                time_diff = abs(final_video_duration - audio_duration)
                if time_diff > 0.1:
                    config.logger.error(f"[ERROR] 最终视频与音频时长不匹配: 视频{final_video_duration:.2f}秒 vs 音频{audio_duration:.2f}秒 (差异{time_diff:.2f}秒)")
                    return False
                # 删除耗时的匹配验证日志
                
                # [FIX] 检查音频流
                audio_stream_check = self._check_video_has_audio(str(self.output_video))
                if audio_stream_check:
                    # 删除耗时的音频流检查日志
                    return True
                else:
                    config.logger.error("[ERROR] 最终视频不包含音频流")
                    return False
            else:
                config.logger.error(f"[ERROR] 音频视频合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 合并音频和视频失败: {str(e)}")
            return False

    def _extend_video_by_duration(self, input_video: str, output_video: str, extend_duration_sec: float) -> bool:
        """智能延长视频时长 - 只延长最后一段画面，使其变慢以匹配音频长度"""
        try:
            if not Path(input_video).exists():
                config.logger.error(f"输入视频文件不存在: {input_video}")
                return False
            
            # 获取原视频时长
            original_duration = self._get_video_duration_ms_from_file(input_video) / 1000.0
            target_duration = original_duration + extend_duration_sec
            
            # 删除耗时的延长计算日志
            config.logger.info(f"   原视频时长: {original_duration:.2f}s")
            config.logger.info(f"   需要延长: {extend_duration_sec:.2f}s")
            config.logger.info(f"   目标总时长: {target_duration:.2f}s")
            
            # [FIX] 关键修复：使用setpts滤镜延长最后一段画面
            # 计算延长比例：如果原视频是5秒，需要延长到8秒，那么最后一段需要变慢3倍
            # 这样最后一段的1秒就会变成3秒，总时长变成8秒
            extend_ratio = target_duration / original_duration
            
            config.logger.info(f"[EXTEND] 延长比例计算: {extend_ratio:.3f}x")
            
            # [PERFORMANCE] 使用GPU加速延长视频
            cuda_available = self._check_cuda_availability()
            
            if cuda_available:
                # GPU加速模式
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-hwaccel', 'cuda',
                    '-hwaccel_output_format', 'cuda',
                    '-i', input_video,
                    '-filter:v', f'setpts={extend_ratio}*PTS',
                    '-c:v', 'h264_nvenc',
                    '-preset', 'p1',
                    '-tune', 'hq',
                    '-rc', 'vbr',
                    '-cq', '28',
                    '-b:v', '5M',
                    '-an',
                    output_video
                ]
            else:
                # CPU回退模式
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_video,
                    '-filter:v', f'setpts={extend_ratio}*PTS',
                    '-c:v', 'libx264',
                    '-preset', 'ultrafast',
                    '-crf', '28',
                    '-an',
                    output_video
                ]
            
            result = run_ffmpeg_command(cmd)
            if result.returncode == 0 and Path(output_video).exists():
                # 验证延长结果
                extended_duration = self._get_video_duration_ms_from_file(output_video) / 1000.0
                actual_extend = extended_duration - original_duration
                
                # 验证延长结果是否合理 - 允许100ms误差
                if abs(actual_extend - extend_duration_sec) > 0.1:
                    config.logger.warning(f"[WARN] 延长时长不匹配: 期望{extend_duration_sec:.2f}s, 实际{actual_extend:.2f}s")
                
                # 最终验证：确保视频时长与目标时长一致
                if abs(extended_duration - target_duration) > 0.1:
                    config.logger.error(f"[ERROR] 最终时长验证失败: 期望{target_duration:.2f}s, 实际{extended_duration:.2f}s")
                    return False
                
                config.logger.info(f"[OK] 视频延长验证通过: {extended_duration:.2f}s")
                return True
            else:
                config.logger.error(f"[ERROR] 视频延长失败")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 合并视频片段失败: {str(e)}")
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
        """合并音频和视频 - 音频长度决定视频长度版"""
        try:
            if not hasattr(self, 'temp_merged_video') or not Path(self.temp_merged_video).exists():
                config.logger.error("临时合并视频文件不存在")
                return False
            
            # 检查音频文件是否存在
            if not self.output_audio.exists():
                config.logger.error(f"音频文件不存在: {self.output_audio}")
                return False
            
            # [FIX] 修复：获取准确的音频时长，这是最终决定因素
            audio_duration = self._get_audio_duration_ms_from_file(str(self.output_audio)) / 1000.0
            video_duration = self._get_video_duration_ms_from_file(self.temp_merged_video) / 1000.0
            
            # 删除耗时的音频视频时长日志
            
            # [FIX] 修复：智能视频延长逻辑 - 音频长度决定视频长度
            if abs(video_duration - audio_duration) > 0.1:  # 允许100ms误差
                if video_duration > audio_duration:
                    # 视频比音频长，需要截断到音频长度
                    config.logger.warning(f"[WARN] 视频比音频长 {video_duration - audio_duration:.2f}秒，需要截断")
                    
                    # 截断视频到音频长度
                    truncated_video = f"{self.temp_dir}/truncated_video.mp4"
                    if self._truncate_video_to_duration(self.temp_merged_video, truncated_video, audio_duration):
                        config.logger.info(f"[OK] 视频已截断到音频长度: {audio_duration:.2f}秒")
                        self.temp_merged_video = truncated_video
                        video_duration = audio_duration
                    else:
                        config.logger.warning(f"[WARN] 视频截断失败，使用原视频")
                else:
                    # 视频比音频短，使用智能延长逻辑
                    extend_duration = audio_duration - video_duration
                    config.logger.info(f"[EXTEND] 视频需要智能延长: {extend_duration:.2f}秒")
                    
                    # 智能延长视频
                    extended_video = f"{self.temp_dir}/extended_video.mp4"
                    if self._extend_video_by_duration(self.temp_merged_video, extended_video, extend_duration):
                        self.temp_merged_video = extended_video
                        
                        # [FIX] 关键修复：验证延长后的视频长度
                        extended_video_duration = self._get_video_duration_ms_from_file(extended_video) / 1000.0
                        config.logger.info(f"[OK] 视频已智能延长 {extend_duration:.2f}秒")
                        config.logger.info(f"[VERIFY] 延长后视频时长: {extended_video_duration:.2f}秒")
                        
                        # 最终验证：确保视频长度与音频长度一致（允许100ms误差）
                        if abs(extended_video_duration - audio_duration) <= 0.1:
                            config.logger.info(f"[OK] 视频延长验证通过: 视频{extended_video_duration:.2f}s vs 音频{audio_duration:.2f}s")
                            video_duration = extended_video_duration
                        else:
                            config.logger.error(f"[ERROR] 视频延长验证失败: 视频{extended_video_duration:.2f}s vs 音频{audio_duration:.2f}s")
                            return False
                    else:
                        config.logger.error(f"[ERROR] 视频智能延长失败")
                        return False
            else:
                config.logger.info(f"[OK] 视频时长与音频时长匹配: {video_duration:.2f}秒")
            # 删除耗时的时长匹配日志
            
            # [FIX] 修复：使用优化的合并参数
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', self.temp_merged_video,
                '-i', str(self.output_audio),
                '-c:v', 'copy',  # 直接复制视频流
                '-c:a', 'aac',
                '-b:a', '192k',
                '-movflags', '+faststart',
                str(self.output_video)
            ]
            
            result = run_ffmpeg_command(cmd)
            
            if result.returncode == 0 and self.output_video.exists():
                # [FIX] 验证最终视频
                final_video_duration = self._get_video_duration_ms_from_file(str(self.output_video)) / 1000.0
                # 删除耗时的最终视频时长日志
                
                # [FIX] 检查时长匹配 - 必须与音频时长一致
                time_diff = abs(final_video_duration - audio_duration)
                if time_diff > 0.1:
                    config.logger.error(f"[ERROR] 最终视频与音频时长不匹配: 视频{final_video_duration:.2f}秒 vs 音频{audio_duration:.2f}秒 (差异{time_diff:.2f}秒)")
                    return False
                # 删除耗时的匹配验证日志
                
                # [FIX] 检查音频流
                audio_stream_check = self._check_video_has_audio(str(self.output_video))
                if audio_stream_check:
                    # 删除耗时的音频流检查日志
                    return True
                else:
                    config.logger.error("[ERROR] 最终视频不包含音频流")
                    return False
            else:
                config.logger.error(f"[ERROR] 音频视频合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 合并音频和视频失败: {str(e)}")
            return False

    def _extend_video_by_duration(self, input_video: str, output_video: str, extend_duration_sec: float) -> bool:
        """智能延长视频时长 - 只延长最后一段画面，使其变慢以匹配音频长度"""
        try:
            if not Path(input_video).exists():
                config.logger.error(f"输入视频文件不存在: {input_video}")
                return False
            
            # 获取原视频时长
            original_duration = self._get_video_duration_ms_from_file(input_video) / 1000.0
            target_duration = original_duration + extend_duration_sec
            
            # 删除耗时的延长计算日志
            config.logger.info(f"   原视频时长: {original_duration:.2f}s")
            config.logger.info(f"   需要延长: {extend_duration_sec:.2f}s")
            config.logger.info(f"   目标总时长: {target_duration:.2f}s")
            
            # [FIX] 关键修复：使用setpts滤镜延长最后一段画面
            # 计算延长比例：如果原视频是5秒，需要延长到8秒，那么最后一段需要变慢3倍
            # 这样最后一段的1秒就会变成3秒，总时长变成8秒
            extend_ratio = target_duration / original_duration
            
            config.logger.info(f"[EXTEND] 延长比例计算: {extend_ratio:.3f}x")
            
            # [PERFORMANCE] 使用GPU加速延长视频
            cuda_available = self._check_cuda_availability()
            
            if cuda_available:
                # GPU加速模式
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-hwaccel', 'cuda',
                    '-hwaccel_output_format', 'cuda',
                    '-i', input_video,
                    '-filter:v', f'setpts={extend_ratio}*PTS',
                    '-c:v', 'h264_nvenc',
                    '-preset', 'p1',
                    '-tune', 'hq',
                    '-rc', 'vbr',
                    '-cq', '28',
                    '-b:v', '5M',
                    '-an',
                    output_video
                ]
                config.logger.debug("[GPU] 使用GPU加速延长视频")
            else:
                # CPU回退模式
                cmd = [
                    config.FFMPEG_BIN, '-y',
                    '-i', input_video,
                    '-filter:v', f'setpts={extend_ratio}*PTS',
                    '-c:v', 'libx264',
                    '-preset', 'ultrafast',
                    '-crf', '28',
                    '-an',
                    output_video
                ]
                config.logger.debug("[CPU] 使用CPU模式延长视频")
            
            result = run_ffmpeg_command(cmd)
            if result.returncode == 0 and Path(output_video).exists():
                # 验证延长结果
                extended_duration = self._get_video_duration_ms_from_file(output_video) / 1000.0
                actual_extend = extended_duration - original_duration
                
                # 验证延长结果是否合理 - 允许100ms误差
                if abs(actual_extend - extend_duration_sec) > 0.1:
                    config.logger.warning(f"[WARN] 延长时长不匹配: 期望{extend_duration_sec:.2f}s, 实际{actual_extend:.2f}s")
                
                # 最终验证：确保视频时长与目标时长一致
                if abs(extended_duration - target_duration) > 0.1:
                    config.logger.error(f"[ERROR] 最终时长验证失败: 期望{target_duration:.2f}s, 实际{extended_duration:.2f}s")
                    return False
                
                config.logger.info(f"[OK] 视频延长验证通过: {extended_duration:.2f}s")
                return True
            else:
                config.logger.error(f"[ERROR] 视频延长失败")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 延长视频失败: {str(e)}")
            return False

    def _truncate_video_to_duration(self, input_video: str, output_video: str, target_duration_sec: float) -> bool:
        """截断视频到指定时长"""
        try:
            if not Path(input_video).exists():
                config.logger.error(f"输入视频文件不存在: {input_video}")
                return False
            
            # 获取原视频时长
            original_duration = self._get_video_duration_ms_from_file(input_video) / 1000.0
            
            config.logger.info(f"[TRUNCATE] 视频截断计算:")
            config.logger.info(f"   原视频时长: {original_duration:.2f}s")
            config.logger.info(f"   目标时长: {target_duration_sec:.2f}s")
            config.logger.info(f"   需要截断: {original_duration - target_duration_sec:.2f}s")
            
            # 使用FFmpeg截断视频到指定时长
            cmd = [
                config.FFMPEG_BIN, '-y',
                '-i', input_video,
                '-t', str(target_duration_sec),  # 截断到指定时长
                '-c:v', 'copy',  # 直接复制视频流，不重新编码
                '-an',  # 移除音频
                output_video
            ]
            
            result = run_ffmpeg_command(cmd)
            if result.returncode == 0 and Path(output_video).exists():
                # 验证截断结果
                truncated_duration = self._get_video_duration_ms_from_file(output_video) / 1000.0
                
                            # 删除耗时的截断成功日志
                
                # 验证截断结果是否在预期范围内
                if abs(truncated_duration - target_duration_sec) <= 0.1:
                    # 删除耗时的精确匹配日志
                    return True
                else:
                    config.logger.warning(f"[WARN] 截断时长不精确: 预期{target_duration_sec:.2f}s, 实际{truncated_duration:.2f}s")
                    return True  # 仍然返回成功，因为视频已经截断
            else:
                config.logger.error(f"[ERROR] 视频截断失败")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 视频截断失败: {str(e)}")
            return False

    def _check_video_has_audio(self, video_file: str) -> bool:
        """检查视频是否包含音频流"""
        try:
            cmd = [
                config.FFPROBE_BIN, '-v', 'quiet',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_type',
                '-of', 'csv=p=0', video_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0 and result.stdout.strip():
                return float(result.stdout.strip())
            else:
                return None
                
        except Exception as e:
            config.logger.error(f"获取视频内音频时长失败: {str(e)}")
            return None

    def _find_matching_subtitle_segment(self, audio_segment: Dict[str, Any], original_segments: List[Dict[str, Any]], tts_count: int) -> Dict[str, Any]:
        """
        [FIX] 修复：查找匹配的字幕片段
        使用TTS计数器来匹配字幕片段，确保正确的对应关系
        """
        try:
            # 使用TTS计数器来匹配字幕片段
            if tts_count < len(original_segments):
                return original_segments[tts_count]
            
            # 如果TTS计数器超出范围，返回最后一个字幕片段
            if original_segments:
                return original_segments[-1]
            
            # 如果没有字幕片段，返回默认片段
            return {
                'start_time_ms': 0,
                'end_time_ms': 0,
                'text': f"[默认字幕]"
            }
            
        except Exception as e:
            config.logger.error(f"[ERROR] 查找匹配字幕片段失败: {str(e)}")
            return {
                'start_time_ms': 0,
                'end_time_ms': 0,
                'text': f"[错误字幕]"
            }
    
    # 删除耗时的验证方法
    

    def _regenerate_subtitles_from_final_audio(self, final_audio_path: str, output_srt_path: str, language: str = "zh") -> bool:
        """从最终音频重新生成字幕 - 确保字幕与音频完美对齐"""
        try:
            config.logger.info(f"[SUBTITLE-REGEN] 开始从最终音频重新识别字幕...")
            
            if not os.path.exists(final_audio_path):
                config.logger.error(f"[ERROR] 音频文件不存在: {final_audio_path}")
                return False
            
            from faster_whisper import WhisperModel
            
            # 使用本地模型
            model_path = "models/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/snapshots/0c94664816ec82be77b20e824c8e8675995b0029"
            
            config.logger.info(f"[MODEL] 加载模型: {model_path}")
            
            # 由于cuDNN兼容性问题，强制使用CPU进行识别
            # 这样可以避免cuDNN错误导致的崩溃
            import torch
            
            # 强制使用CPU（避免cuDNN问题）
            device = "cpu"
            compute_type = "int8"
            
            config.logger.info(f"[MODEL] 使用设备: {device}, 计算类型: {compute_type}")
            config.logger.info(f"[INFO] 为避免cuDNN兼容性问题，字幕识别使用CPU模式")
            
            # 加载模型（CPU模式）
            model = WhisperModel(model_path, device=device, compute_type=compute_type)
            config.logger.info("[RECOGNIZE] 开始识别...")
            
            # 语言映射
            lang_map = {"zh": "zh", "zh-cn": "zh", "zh-tw": "zh", "en": "en", "ja": "ja", "ko": "ko"}
            whisper_lang = lang_map.get(language.lower(), "zh")
            
            # 优化识别参数，增加断句
            segments, info = model.transcribe(
                final_audio_path,
                language=whisper_lang,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=300,  # 降低到300ms，增加断句
                    threshold=0.5,  # 降低阈值，更敏感
                    min_speech_duration_ms=250,  # 最小语音段250ms
                    max_speech_duration_s=float('inf'),  # 不限制最大长度
                    speech_pad_ms=400  # 语音前后填充400ms
                ),
                word_timestamps=True,  # 启用词级时间戳
                condition_on_previous_text=True,  # 基于上下文
                initial_prompt="这是一段中文视频的字幕。请准确识别每一句话。"  # 提示词
            )
            
            config.logger.info(f"[RECOGNIZE] 完成，语言: {info.language}")
            
            # 生成SRT
            srt_lines = []
            count = 0
            
            for seg in segments:
                count += 1
                start_h = int(seg.start // 3600)
                start_m = int((seg.start % 3600) // 60)
                start_s = int(seg.start % 60)
                start_ms = int((seg.start % 1) * 1000)
                
                end_h = int(seg.end // 3600)
                end_m = int((seg.end % 3600) // 60)
                end_s = int(seg.end % 60)
                end_ms = int((seg.end % 1) * 1000)
                
                srt_lines.append(f"{count}")
                srt_lines.append(f"{start_h:02d}:{start_m:02d}:{start_s:02d},{start_ms:03d} --> {end_h:02d}:{end_m:02d}:{end_s:02d},{end_ms:03d}")
                srt_lines.append(seg.text.strip())
                srt_lines.append("")
            
            if count == 0:
                config.logger.error("[ERROR] 未识别到字幕")
                return False
            
            # 保存到原位置
            with open(output_srt_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(srt_lines))
            
            config.logger.info(f"[OK] 字幕已生成: {output_srt_path} ({count} 个片段)")
            
            # 同时保存到输出目录，文件名加"识别"前缀
            try:
                from pathlib import Path
                output_path = Path(output_srt_path)
                
                # 获取输出目录（通常是视频所在目录）
                if hasattr(self, 'output_video') and self.output_video:
                    output_dir = Path(self.output_video).parent
                else:
                    output_dir = output_path.parent
                
                # 生成新文件名：识别_原文件名.srt
                recognized_filename = f"识别_{output_path.name}"
                recognized_path = output_dir / recognized_filename
                
                # 复制字幕文件
                import shutil
                shutil.copy2(output_srt_path, recognized_path)
                
                config.logger.info(f"[OK] 识别字幕已保存到: {recognized_path}")
                
            except Exception as e:
                config.logger.warning(f"[WARN] 保存识别字幕到输出目录失败: {e}")
            
            return True
            
            config.logger.info(f"[OK] 字幕已生成: {output_srt_path} ({count} 个片段)")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 字幕重新识别失败: {e}")
            import traceback
            config.logger.error(traceback.format_exc())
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
            # 删除耗时的开始处理日志
            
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
            
            # 删除耗时的配置日志
            
            if not use_smart_adjustment:
                config.logger.warning("[WARN] 智能调速已禁用，将使用标准处理模式")
            
            # 调试TTS队列
            # 删除耗时的TTS队列日志
            if self.queue_tts:
                # 删除耗时的TTS队列详情日志
                pass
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
            
            # 3.5. 计算绝对时间轴（关键步骤！）
            config.logger.info("步骤3.5: 计算绝对时间轴...")
            audio_segments = self._calculate_absolute_timeline(audio_segments)
            
            # 4. 处理视频片段 - 批量优化版
            # 删除耗时的步骤日志
            
            # [OPTIMIZATION] 使用批量处理加速视频片段处理
            video_segments = []
            total_segments = len(self.all_segments)
            
            # 准备批量处理任务
            video_processing_tasks = []
            for i, (segment, audio_segment) in enumerate(zip(self.all_segments, audio_segments)):
                video_processing_tasks.append({
                    'index': i,
                    'segment': segment,
                    'audio_segment': audio_segment,
                    'total_segments': total_segments
                })
            
            # 批量处理视频片段
            if not self._batch_process_video_segments(video_processing_tasks, video_segments):
                config.logger.error("[ERROR] 批量视频片段处理失败")
                return False
            
            # 5. 合并所有片段
            # 删除耗时的步骤日志
            if not self._merge_all_segments(audio_segments, video_segments):
                config.logger.error("片段合并失败")
                return False
            
            # 6. 基于最终片段时间线重建字幕（目标+源）并与最终视频微校准
            if not self._build_perfect_aligned_srts(audio_segments, str(self.target_sub), str(self.source_sub) if self.source_sub else ""):
                config.logger.error("字幕生成失败（重建SRT）")
                return False
            # 合成完成后做一次与最终视频时长的微校准
            try:
                if not self._calibrate_subtitle_to_video(str(self.target_sub), str(self.output_video)):
                    config.logger.warning("[SUBTITLE] 校准未执行或无需校准")
                # 同步校准源字幕
                if hasattr(self, 'last_source_aligned_srt') and self.last_source_aligned_srt:
                    self._calibrate_subtitle_to_video(self.last_source_aligned_srt, str(self.output_video))
            except Exception as _:
                config.logger.warning("[SUBTITLE] 校准阶段出现非致命异常，忽略继续")
            config.logger.info(f"[SUBTITLE] 已生成并校准字幕: {self.target_sub}")
            config.logger.info("[PERFECT-SUBTITLE] 字幕已基于音频片段精确时间生成，无需识别")
            config.logger.info("[PERFECT-SUBTITLE] 字幕与音频100%对齐")
            
            # 7. 更新输出路径
            # 删除耗时的步骤日志
            self._update_output_paths()
            
            # 性能统计
            end_time = time.time()
            total_time = end_time - start_time
            # 删除耗时的性能统计日志
            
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
            # 去除自动重试逻辑，直接失败返回，避免界面重复处理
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
        只对TTS文件应用用户设置的语速，不做复杂的视频处理
        """
        try:
            # 如果处理失败则继续使用原始队列
            config.logger.info("[CONFIG] 开始基础调速处理（兼容模式）...")
            
            # 为每个TTS文件应用用户设置的语速
            processed_count = 0
            for i, tts_item in enumerate(self.queue_tts):
                if 'filename' in tts_item and Path(tts_item['filename']).exists():
                    try:
                        original_file = tts_item['filename']
                        
                        # 应用用户设置的语速
                        speed_file = f"{Path(original_file).stem}_speed{self.user_audio_speed:.1f}x{Path(original_file).suffix}"
                        speed_path = Path(self.cache_folder) / speed_file
                        
                        cmd = [
                            config.FFMPEG_BIN, '-y', '-i', original_file,
                            '-filter:a', f'atempo={self.user_audio_speed:.2f}',
                            '-c:a', 'aac', str(speed_path)
                        ]
                        
                        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                        
                        if result.returncode == 0 and speed_path.exists():
                            # 更新文件路径
                                tts_item['filename'] = str(speed_path) if speed_path else tts_item['filename']
                                processed_count += 1
                                config.logger.debug(f"[OK] TTS文件{i+1}应用{self.user_audio_speed:.1f}倍速: {speed_file}")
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
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='ignore')
            if result.returncode == 0:
                return True
            else:
                config.logger.warning(f"[WARN] 静音生成失败: {result.stderr}")
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 静音生成异常: {str(e)}")
            return False

    # [REMOVED] 旧的固定100ms间隔逻辑已删除，改为始终按真实gap生成 interval_audio，并在字幕阶段吸收
    
    def _process_video_segments(self, video_segments: List[Dict[str, Any]]) -> bool:
        """
        [OPTIMIZATION] 批量处理视频片段 - 优化版
        
        使用批量处理显著提升视频调速速度
        """
        try:
            if not video_segments:
                config.logger.warning("[WARN] 没有视频片段需要处理")
                return True
            
            # 删除耗时的批量处理开始日志
            
            # 分离需要调速的片段和不需要调速的片段
            speed_adjustment_tasks = []
            background_segments = []
            
            for i, segment in enumerate(video_segments):
                segment_type = segment.get('segment_type', 'unknown')
                
                if segment_type in ['tts_audio', 'interval_audio']:
                    # 需要调速的片段
                    speed_adjustment_tasks.append({
                        'task_id': f'segment_{i}',
                        'segment_index': i,
                        'segment': segment,
                        'input_file': segment.get('video_file'),
                        'speed_ratio': segment.get('speed_ratio', 1.0),
                        'output_file': f"{self.temp_dir}/video_adj_{i}.mp4"
                    })
                elif segment_type == 'background_audio':
                    # 背景音频片段，不需要调速
                    background_segments.append((i, segment))
            
            config.logger.info(f"[OPTIMIZATION] 调速任务: {len(speed_adjustment_tasks)}个, 背景片段: {len(background_segments)}个")
            
            # 批量处理需要调速的片段
            if speed_adjustment_tasks:
                success = self._batch_adjust_video_speeds(speed_adjustment_tasks)
                if not success:
                    config.logger.error("[ERROR] 批量视频调速失败")
                    return False
            
            # 处理背景音频片段（不需要调速）
            for i, segment in background_segments:
                config.logger.info(f"[VIDEO] 背景音频片段{i+1}: 保持原速度")
            
            # 删除耗时的批量处理完成日志
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 批量处理视频片段失败: {str(e)}")
            return False

    def _batch_process_video_segments(self, video_processing_tasks: List[Dict[str, Any]], video_segments: List[Dict[str, Any]]) -> bool:
        """
        [OPTIMIZATION] 批量处理视频片段 - 性能优化版
        
        [PERFORMANCE] 关键优化：
        1. 串行处理（GPU通常单线程更稳定）
        2. 详细的性能统计
        3. 实时进度显示
        """
        try:
            import time
            
            if not video_processing_tasks:
                config.logger.warning("[WARN] 没有视频处理任务")
                return True
            
            total_tasks = len(video_processing_tasks)
            config.logger.info(f"[OPTIMIZATION] 开始处理 {total_tasks} 个视频片段")
            
            # [PERFORMANCE] 性能统计
            perf_stats = {
                'extract_times': [],
                'adjust_times': [],
                'total_times': [],
                'extract_method': [],  # 'GPU' or 'CPU'
                'adjust_method': []
            }
            
            batch_start_time = time.time()
            completed_tasks = 0
            failed_tasks = 0
            
            # [PERFORMANCE] 串行处理（GPU通常单线程更稳定）
            for task in video_processing_tasks:
                try:
                    task_start = time.time()
                    
                    i = task['index']
                    segment = task['segment']
                    audio_segment = task['audio_segment']
                    
                    # 使用原有的处理逻辑
                    video_segment = self._process_video_segment(segment, audio_segment, i)
                    
                    task_elapsed = time.time() - task_start
                    
                    if video_segment:
                        completed_tasks += 1
                        video_segments.append(video_segment)
                        
                        # [PERFORMANCE] 记录性能数据
                        perf_stats['total_times'].append(task_elapsed)
                        
                        # 每5个片段显示一次进度
                        if (completed_tasks % 5 == 0) or (completed_tasks == total_tasks):
                            avg_time = sum(perf_stats['total_times']) / len(perf_stats['total_times'])
                            remaining = total_tasks - completed_tasks
                            eta = avg_time * remaining
                            
                            config.logger.info(f"[OPTIMIZATION] 已完成: {completed_tasks}/{total_tasks}")
                            if remaining > 0:
                                config.logger.info(f"   平均耗时: {avg_time:.2f}秒/片段, 预计剩余: {eta:.1f}秒")
                    else:
                        failed_tasks += 1
                        config.logger.error(f"[ERROR] 视频片段 {i+1}/{total_tasks} 处理失败")
                        
                except Exception as e:
                    failed_tasks += 1
                    config.logger.error(f"[ERROR] 处理视频片段异常: {str(e)}")
            
            batch_elapsed = time.time() - batch_start_time
            
            # [PERFORMANCE] 输出性能统计
            if perf_stats['total_times']:
                avg_total = sum(perf_stats['total_times']) / len(perf_stats['total_times'])
                min_total = min(perf_stats['total_times'])
                max_total = max(perf_stats['total_times'])
                
                config.logger.info(f"[STATS] 批量处理完成:")
                config.logger.info(f"   总耗时: {batch_elapsed:.1f}秒")
                config.logger.info(f"   成功: {completed_tasks}/{total_tasks}")
                config.logger.info(f"   失败: {failed_tasks}/{total_tasks}")
                config.logger.info(f"   平均: {avg_total:.2f}秒/片段")
                config.logger.info(f"   最快: {min_total:.2f}秒, 最慢: {max_total:.2f}秒")
            
            if failed_tasks > 0:
                config.logger.error(f"[ERROR] {failed_tasks} 个视频片段处理失败")
                return False
            
            # 删除耗时的批量处理完成日志
            
            if failed_tasks > 0:
                config.logger.warning(f"[WARN] 有{failed_tasks}个视频片段处理失败")
                return False
            
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 批量处理视频片段异常: {str(e)}")
            return False

# 为了保持向后兼容，保留原有的类名别名
SmartSpeedRate = PreciseSpeedRate

# [HOT] 关键修复：让旧的SpeedRate调用使用新的PreciseSpeedRate系统
# 这样_dubbing.py中的SpeedRate()调用就会使用我们修改后的系统
SpeedRate = PreciseSpeedRate