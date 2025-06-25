import json
import os
import time
import math
from pathlib import Path
from typing import List, Dict, Any, Tuple

from videotrans.configure import config
from videotrans.util import tools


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
        self.audio_rate = float(config.settings.get('audio_rate', 1.0))
        self.video_rate = float(config.settings.get('video_rate', 1.2))
        self.sync_threshold = float(config.settings.get('sync_threshold', 0.5))
        
        # 🔥 关键修复：气口模式策略
        self.preserve_breath = getattr(config, 'preserve_breath', True)
        
        # 🔥 修复：正确处理音频调速参数
        if self.audio_rate > 1.0:
            config.logger.info(f"启用音频调速: {self.audio_rate}x")
        else:
            if self.shoud_audiorate:
                config.logger.info(f"强制启用音频调速: {self.audio_rate}x") 
            else:
                config.logger.info(f"音频调速倍率{self.audio_rate}x，但未强制启用调速")
        
        # 当前使用的策略
        self.current_strategy = config.settings.get('sync_strategy', 'intelligent')
        
        config.logger.info(f"初始化智能调速处理器 - 策略: {self.current_strategy}")
        config.logger.info(f"气口模式: {'有气口' if self.preserve_breath else '无气口'}")
        config.logger.info(f"音频调速: {'启用' if self.shoud_audiorate else '禁用'} (倍率: {self.audio_rate}x)")
        config.logger.info(f"视频调速: {'启用' if self.shoud_videorate else '禁用'} (倍率: {self.video_rate}x)")
    
    def run(self) -> List[Dict]:
        """运行分段音画同步处理 - 按字幕段落精细调整"""
        try:
            from videotrans.configure import config
            
            # 获取气口模式设置
            preserve_breath = getattr(config, 'preserve_breath', True)
            
            config.logger.info(f"🎯 开始分段音画同步处理 - 气口模式: {'有气口' if preserve_breath else '无气口'}")
            
            # 预估气口模式对总时长的影响
            total_segments = len(self.queue_tts)
            if preserve_breath:
                # 有气口模式：除了最后一个段落，每个段落后都有间隔
                estimated_breath_time = (total_segments - 1) * 0.15  # 优化后的150ms
                config.logger.info(f"🫁 有气口模式预估：{total_segments-1} 个气口间隔 × 150ms = +{estimated_breath_time:.1f}s 总时长")
            else:
                # 无气口模式：短间隔，影响较小
                estimated_breath_time = (total_segments - 1) * 0.05  # 50ms
                config.logger.info(f"🎵 无气口模式预估：{total_segments-1} 个短间隔 × 50ms = +{estimated_breath_time:.1f}s 总时长")
            
            # 分段处理每个配音片段
            processed_queue = []
            segments_need_stretch = []  # 需要拉长的视频段落
            
            for i, item in enumerate(self.queue_tts):
                config.logger.info(f"处理段落 {i+1}/{len(self.queue_tts)}")
                
                # 处理单个段落
                processed_item, needs_stretch, stretch_info = self._process_single_segment(item, i, preserve_breath)
                processed_queue.append(processed_item)
                
                if needs_stretch:
                    segments_need_stretch.append(stretch_info)
            
            # 如果有需要拉长的段落，处理视频
            if segments_need_stretch:
                config.logger.info(f"🎬 需要拉长 {len(segments_need_stretch)} 个视频段落")
                success = self._stretch_video_segments(segments_need_stretch)
                if success:
                    config.logger.info("✅ 分段视频拉长完成")
                else:
                    config.logger.warning("⚠️ 分段视频拉长失败")
            else:
                config.logger.info("✅ 所有段落时长匹配，无需调整视频")
            
            config.logger.info(f"🎉 分段音画同步处理完成 - 处理了 {len(processed_queue)} 个段落")
            return processed_queue
                    
        except Exception as e:
            config.logger.error(f"分段音画同步处理失败: {e}")
            return self.queue_tts
    
    def _process_single_segment(self, item: Dict, segment_index: int, preserve_breath: bool) -> tuple:
        """处理单个字幕段落"""
        try:
            audio_path = item.get('filename')
            if not audio_path or not os.path.exists(audio_path):
                return item, False, None
            
            # 获取该段落的原始时间信息
            start_time_ms = item.get('start_time', 0)
            end_time_ms = item.get('end_time', 1000)
            original_segment_duration = (end_time_ms - start_time_ms) / 1000.0
            
            # 获取配音时长
            try:
                audio_duration = tools.get_audio_time(audio_path)
            except:
                audio_duration = original_segment_duration
            
            config.logger.debug(f"段落 {segment_index+1}: 原始{original_segment_duration:.2f}s, 配音{audio_duration:.2f}s")
            
            # 添加气口间隔
            interval_duration = 0
            if segment_index < len(self.queue_tts) - 1:  # 不是最后一个段落
                if preserve_breath:
                    # 有气口模式：动态调整间隔
                    if audio_duration < 2.0:
                        interval_duration = 0.1  # 100ms短间隔
                    elif audio_duration < 4.0:
                        interval_duration = 0.15  # 150ms中等间隔
                    else:
                        interval_duration = 0.18  # 180ms长间隔
                else:
                    # 无气口模式：紧凑间隔
                    interval_duration = 0.05  # 50ms极短间隔
            
            # 处理音频（简化版本）
            processed_item = item.copy()
            if interval_duration > 0:
                try:
                    from pydub import AudioSegment
                    audio = AudioSegment.from_file(audio_path)
                    silence = AudioSegment.silent(duration=int(interval_duration * 1000))
                    final_audio = audio + silence
                    
                    # 保存处理后的音频
                    file_path = Path(audio_path)
                    processed_path = file_path.parent / f"{file_path.stem}_processed{file_path.suffix}"
                    final_audio.export(str(processed_path), format=file_path.suffix[1:])
                    
                    processed_item['filename'] = str(processed_path)
                    audio_duration += interval_duration
                    
                except Exception as e:
                    config.logger.error(f"段落 {segment_index+1} 音频处理失败: {e}")
            
            # 检查是否需要拉长视频
            needs_stretch = False
            stretch_info = None
            
            time_diff = audio_duration - original_segment_duration
            if time_diff > 0.02:  # 配音比原视频长20ms以上
                stretch_ratio = audio_duration / original_segment_duration
                max_stretch = 1.6  # 最大拉长1.6倍
                if stretch_ratio > max_stretch:
                    stretch_ratio = max_stretch
                
                needs_stretch = True
                stretch_info = {
                    'segment_index': segment_index,
                    'start_time': start_time_ms / 1000.0,
                    'end_time': end_time_ms / 1000.0,
                    'original_duration': original_segment_duration,
                    'new_duration': audio_duration,
                    'stretch_ratio': stretch_ratio,
                    'time_diff': time_diff
                }
                config.logger.info(f"🎬 段落 {segment_index+1} 需要拉长: {stretch_ratio:.2f}x")
            
            return processed_item, needs_stretch, stretch_info
            
        except Exception as e:
            config.logger.error(f"处理段落 {segment_index+1} 失败: {e}")
            return item, False, None
    
    def _stretch_video_segments(self, segments_info: List[Dict]) -> bool:
        """拉长指定的视频段落"""
        if not self.novoice_mp4 or not os.path.exists(self.novoice_mp4):
            config.logger.error("无声视频文件不存在，无法进行分段拉长")
            return False
        
        try:
            config.logger.info(f"开始处理 {len(segments_info)} 个需要拉长的视频段落")
            
            # 构建FFmpeg滤镜链
            filter_parts = []
            input_sections = []
            
            # 创建所有段落的处理
            stretch_dict = {seg['segment_index']: seg for seg in segments_info}
            
            for i in range(len(self.queue_tts)):
                segment = self.queue_tts[i]
                start_time = segment.get('start_time', 0) / 1000.0
                end_time = segment.get('end_time', 1000) / 1000.0
                
                if i in stretch_dict:
                    # 需要拉长的段落
                    stretch_info = stretch_dict[i]
                    stretch_ratio = stretch_info['stretch_ratio']
                    # 🔥 修复：正确的FFmpeg setpts滤镜，用乘法拉长视频
                    filter_parts.append(f"[0:v]trim=start={start_time:.3f}:end={end_time:.3f},setpts=PTS-STARTPTS,setpts=PTS*{stretch_ratio:.3f}[seg{i}];")
                    input_sections.append(f"[seg{i}]")
                else:
                    # 正常段落
                    filter_parts.append(f"[0:v]trim=start={start_time:.3f}:end={end_time:.3f},setpts=PTS-STARTPTS[seg{i}];")
                    input_sections.append(f"[seg{i}]")
            
            # 拼接所有段落
            concat_filter = "".join(input_sections) + f"concat=n={len(input_sections)}:v=1[outv]"
            full_filter = "".join(filter_parts) + concat_filter
            
            # 执行FFmpeg命令
            video_path = Path(self.novoice_mp4)
            output_path = video_path.parent / f"{video_path.stem}_stretched{video_path.suffix}"
            
            cmd = [
                '-y',
                '-i', str(self.novoice_mp4),
                '-filter_complex', full_filter,
                '-map', '[outv]',
                '-c:v', 'libx264',
                '-crf', '23',
                '-preset', 'medium',
                str(output_path)
            ]
            
            config.logger.info("执行分段视频拉长...")
            result = tools.runffmpeg(cmd)
            
            if result and os.path.exists(output_path):
                # 备份原文件并替换
                backup_path = video_path.parent / f"{video_path.stem}_backup{video_path.suffix}"
                if os.path.exists(self.novoice_mp4):
                    os.rename(self.novoice_mp4, str(backup_path))
                
                os.rename(str(output_path), self.novoice_mp4)
                config.logger.info("✅ 分段视频拉长成功")
                return True
            else:
                config.logger.error("分段视频拉长失败")
                return False
                
        except Exception as e:
            config.logger.error(f"分段视频拉长异常: {e}")
            return False 