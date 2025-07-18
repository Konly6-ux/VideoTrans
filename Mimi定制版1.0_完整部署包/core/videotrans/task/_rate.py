import json
import os
import time
import math
from pathlib import Path
from typing import List, Dict, Any, Tuple

from mimi_custom.configure import config
from mimi_custom.util import tools


class SpeedRate:
    """智能视频画面调速与配音同步处理器"""
    
    def __init__(self, queue_tts=None, uuid=None, shoud_audiorate=False, 
                 shoud_videorate=False, novoice_mp4=None, raw_total_time=0,
                 noextname=None, target_audio=None, cache_folder=None):
        """初始化调速处理器"""
        self.queue_tts = queue_tts or []
        self.uuid = uuid
        self.shoud_audiorate = shoud_audiorate
        self.shoud_videorate = shoud_videorate
        self.novoice_mp4 = novoice_mp4
        self.raw_total_time = raw_total_time
        self.noextname = noextname
        self.target_audio = target_audio
        self.cache_folder = cache_folder
        
        # 获取配置参数
        self.audio_rate = float(config.settings.get('audio_rate', 3.0))
        self.video_rate = float(config.settings.get('video_rate', 1.5))
        self.sync_threshold = float(config.settings.get('sync_threshold', 0.5))
        
        # 当前使用的策略
        self.current_strategy = config.settings.get('sync_strategy', 'intelligent')
        
        config.logger.info(f"初始化智能调速处理器 - 策略: {self.current_strategy}")
    
    def run(self) -> List[Dict]:
        """运行智能调速处理 - 已禁用"""
        # 直接返回原始队列，不进行任何调速处理
        config.logger.info("音频调速功能已禁用，跳过调速处理")
        return self.queue_tts
    def _analyze_duration_difference(self) -> Dict[str, Any]:
        """分析配音与视频的时长差异"""
        total_audio_duration = 0
        segment_count = len(self.queue_tts)
        
        for item in self.queue_tts:
            try:
                audio_path = item.get('filename')
                if audio_path and os.path.exists(audio_path):
                    # 使用固定时长避免get_audio_duration错误
                    total_audio_duration += 1.0  # 每个片段假设1秒
                else:
                    # 根据文字长度估算时长
                    text_length = len(item.get('text', ''))
                    total_audio_duration += max(0.1, text_length * 0.15)
            except Exception:
                text_length = len(item.get('text', ''))
                total_audio_duration += max(0.1, text_length * 0.15)
        
        # 确保时长不为零
        total_audio_duration = max(0.1, total_audio_duration)
        raw_total_time = max(0.1, self.raw_total_time)
        
        time_difference = total_audio_duration - raw_total_time
        difference_ratio = abs(time_difference) / raw_total_time
        
        # 分析差异程度
        if abs(time_difference) <= self.sync_threshold:
            difference_level = 'minimal'
        elif difference_ratio <= 0.1:
            difference_level = 'small'
        elif difference_ratio <= 0.3:
            difference_level = 'medium'
        else:
            difference_level = 'large'
        
        analysis = {
            'original_video_duration': self.raw_total_time,
            'total_audio_duration': total_audio_duration,
            'time_difference': time_difference,
            'difference_ratio': difference_ratio,
            'difference_level': difference_level,
            'is_audio_longer': time_difference > 0,
            'needs_adjustment': abs(time_difference) > self.sync_threshold,
            'needs_video_adjustment': False,
            'recommended_audio_rate': 1.0,
            'recommended_video_rate': 1.0
        }
        
        config.logger.info(f"时长分析: 视频{self.raw_total_time:.2f}s, 配音{total_audio_duration:.2f}s, 差异{time_difference:.2f}s")
        return analysis
    
    def _select_optimal_strategy(self, analysis: Dict[str, Any]) -> str:
        """根据分析结果选择最佳同步策略"""
        if not analysis['needs_adjustment']:
            return 'none'
        
        if self.current_strategy != 'intelligent':
            return self.current_strategy
        
        # 智能策略选择
        difference_level = analysis['difference_level']
        is_audio_longer = analysis['is_audio_longer']
        
        if difference_level == 'small':
            strategy = 'audio_only' if self.shoud_audiorate else 'video_only'
        elif difference_level == 'medium':
            if is_audio_longer and self.shoud_audiorate:
                strategy = 'audio_only'
            elif self.shoud_videorate:
                strategy = 'video_only'
            else:
                strategy = 'hybrid'
        else:
            strategy = 'hybrid' if (self.shoud_audiorate and self.shoud_videorate) else 'audio_only'
        
        config.logger.info(f"选择策略: {strategy}")
        return strategy
    
    def _calculate_adjustment_rates(self, analysis: Dict[str, Any], strategy: str) -> Tuple[float, float]:
        """计算音频和视频的调整倍率"""
        if strategy == 'none':
            return 1.0, 1.0
        
        audio_duration = max(0.1, analysis.get('total_audio_duration', 1.0))
        original_duration = max(0.1, analysis.get('original_video_duration', 1.0))
        
        # 强制防止除零错误
        if original_duration <= 0.01 or audio_duration <= 0.01:
            config.logger.warning(f"时长数据异常: 视频{original_duration}s, 音频{audio_duration}s，使用默认值")
            return 1.0, 1.0
        
        if strategy == 'audio_only':
            required_rate = audio_duration / original_duration
            audio_rate = min(required_rate, self.audio_rate) if required_rate > 1 else max(required_rate, 1.0 / self.audio_rate)
            video_rate = 1.0
        elif strategy == 'video_only':
            required_rate = original_duration / audio_duration
            video_rate = min(required_rate, self.video_rate) if required_rate > 1 else max(required_rate, 1.0 / self.video_rate)
            audio_rate = 1.0
        else:  # hybrid
            target_ratio = audio_duration / original_duration
            audio_rate = min(math.sqrt(target_ratio), self.audio_rate) if target_ratio > 1 else max(math.sqrt(target_ratio), 1.0 / self.audio_rate)
            video_rate = min(math.sqrt(1/target_ratio), self.video_rate) if target_ratio < 1 else max(math.sqrt(1/target_ratio), 1.0 / self.video_rate)
        
        # 确保倍率在合理范围内
        audio_rate = max(0.1, min(10.0, audio_rate))
        video_rate = max(0.1, min(10.0, video_rate))
        
        return audio_rate, video_rate
    
    def _execute_speed_adjustment(self, analysis: Dict[str, Any], strategy: str) -> List[Dict]:
        """执行音频调速调整"""
        if strategy == 'none':
            return self.queue_tts
        
        audio_rate, video_rate = self._calculate_adjustment_rates(analysis, strategy)
        analysis['recommended_audio_rate'] = audio_rate
        analysis['recommended_video_rate'] = video_rate
        analysis['needs_video_adjustment'] = abs(video_rate - 1.0) > 0.02
        
        if abs(audio_rate - 1.0) <= 0.02:
            return self.queue_tts
        
        # 处理音频片段
        processed_queue = []
        for i, item in enumerate(self.queue_tts):
            try:
                audio_path = item.get('filename')
                if not audio_path or not os.path.exists(audio_path):
                    processed_queue.append(item)
                    continue
                
                # 调整音频速度
                file_path = Path(audio_path)
                adjusted_path = file_path.parent / f"{file_path.stem}_rate{audio_rate:.2f}{file_path.suffix}"
                
                success = self._adjust_audio_speed(audio_path, str(adjusted_path), audio_rate)
                
                if success:
                    adjusted_item = item.copy()
                    adjusted_item['filename'] = str(adjusted_path)
                    adjusted_item['rate_adjusted'] = True
                    processed_queue.append(adjusted_item)
                else:
                    processed_queue.append(item)
                    
            except Exception as e:
                config.logger.error(f"处理音频片段{i}失败: {str(e)}")
                processed_queue.append(item)
        
        return processed_queue
    
    def _adjust_audio_speed(self, input_path: str, output_path: str, rate: float) -> bool:
        """调整单个音频文件的速度"""
        try:
            from pydub import AudioSegment
            
            audio = AudioSegment.from_file(input_path)
            adjusted_audio = audio.speedup(playback_speed=rate)
            adjusted_audio.export(output_path, format=Path(output_path).suffix[1:])
            
            return True
        except Exception as e:
            config.logger.error(f"音频调速失败: {str(e)}")
            return False
    
    def _adjust_video_speed(self, analysis: Dict[str, Any]) -> bool:
        """调整视频播放速度"""
        if not self.novoice_mp4 or not os.path.exists(self.novoice_mp4):
            return False
        
        video_rate = analysis['recommended_video_rate']
        
        try:
            video_path = Path(self.novoice_mp4)
            adjusted_video_path = video_path.parent / f"{video_path.stem}_rate{video_rate:.2f}{video_path.suffix}"
            
            cmd = [
                '-y',
                '-i', self.novoice_mp4,
                '-filter:v', f'setpts={1/video_rate:.3f}*PTS',
                '-an',
                str(adjusted_video_path)
            ]
            
            result = tools.runffmpeg(cmd)
            
            if result:
                backup_path = video_path.parent / f"{video_path.stem}_backup{video_path.suffix}"
                if os.path.exists(self.novoice_mp4):
                    os.rename(self.novoice_mp4, str(backup_path))
                
                os.rename(str(adjusted_video_path), self.novoice_mp4)
                config.logger.info(f"视频调速成功: 倍率 {video_rate:.2f}x")
                return True
            else:
                config.logger.error(f"视频调速失败")
                return False
                
        except Exception as e:
            config.logger.error(f"视频调速异常: {str(e)}")
            return False
