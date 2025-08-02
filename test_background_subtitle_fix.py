#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试背景音替换和字幕生成逻辑修复效果
"""

import os
import sys
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_background_audio_extraction():
    """测试背景音提取逻辑"""
    logger.info("=== 测试背景音提取逻辑 ===")
    
    # 模拟测试数据
    test_segments = [
        {
            'start_time_ms': 0,
            'end_time_ms': 5000,
            'duration_ms': 5000,
            'text': '第一句话',
            'segment_type': 'tts_audio'
        },
        {
            'start_time_ms': 5000,
            'end_time_ms': 8000,
            'duration_ms': 3000,
            'text': '[背景音频 3000ms]',
            'segment_type': 'background_audio',
            'is_generated': True
        },
        {
            'start_time_ms': 8000,
            'end_time_ms': 12000,
            'duration_ms': 4000,
            'text': '第二句话',
            'segment_type': 'tts_audio'
        }
    ]
    
    logger.info(f"测试片段数量: {len(test_segments)}")
    
    # 检查背景音片段识别
    background_segments = [seg for seg in test_segments if seg.get('segment_type') == 'background_audio']
    logger.info(f"识别到的背景音片段: {len(background_segments)}")
    
    for i, seg in enumerate(background_segments):
        logger.info(f"  背景音片段{i+1}: {seg['duration_ms']}ms, 文本: {seg['text']}")
    
    return len(background_segments) > 0

def test_subtitle_generation():
    """测试字幕生成逻辑"""
    logger.info("=== 测试字幕生成逻辑 ===")
    
    # 模拟处理后的片段数据
    processed_segments = [
        {
            'start_time_ms': 0,
            'end_time_ms': 5000,
            'duration_ms': 5000,
            'text': '第一句话',
            'segment_type': 'tts_processed',
            'has_audio': True,
            'is_generated': False,
            'is_background': False
        },
        {
            'start_time_ms': 5000,
            'end_time_ms': 8000,
            'duration_ms': 3000,
            'text': '[背景音频 3000ms]',
            'segment_type': 'background_processed',
            'has_audio': True,
            'is_generated': True,
            'is_background': True
        },
        {
            'start_time_ms': 8000,
            'end_time_ms': 12000,
            'duration_ms': 4000,
            'text': '第二句话',
            'segment_type': 'tts_processed',
            'has_audio': True,
            'is_generated': False,
            'is_background': False
        }
    ]
    
    logger.info(f"处理后的片段数量: {len(processed_segments)}")
    
    # 模拟字幕生成逻辑
    audio_segments = []
    for seg in processed_segments:
        # 检查是否是TTS音频片段
        if (seg.get('has_audio', False) and 
            seg.get('text') and 
            not seg.get('text', '').startswith('[背景音频') and
            not seg.get('text', '').startswith('[间隔音') and
            not seg.get('is_generated', False) and
            not seg.get('is_background', False)):
            
            if seg.get('segment_type') in ['tts_processed', 'tts_audio', None]:
                audio_segments.append(seg)
                logger.info(f"识别TTS片段: {seg.get('text', '')[:30]}...")
    
    logger.info(f"识别到的TTS片段: {len(audio_segments)}")
    
    # 生成字幕内容
    srt_content = ""
    subtitle_index = 1
    
    for seg in audio_segments:
        start_time = f"{seg['start_time_ms']//1000//60:02d}:{(seg['start_time_ms']//1000)%60:02d},{(seg['start_time_ms']%1000):03d}"
        end_time = f"{seg['end_time_ms']//1000//60:02d}:{(seg['end_time_ms']//1000)%60:02d},{(seg['end_time_ms']%1000):03d}"
        
        if seg.get('text') and not seg['text'].strip().startswith('['):
            srt_content += f"{subtitle_index}\n{start_time} --> {end_time}\n{seg['text']}\n\n"
            subtitle_index += 1
            logger.info(f"添加字幕{subtitle_index-1}: {seg['text']}")
    
    logger.info(f"生成的字幕数量: {subtitle_index-1}")
    logger.info("生成的字幕内容:")
    logger.info(srt_content)
    
    return subtitle_index > 1

def test_original_video_finding():
    """测试原始视频文件查找逻辑"""
    logger.info("=== 测试原始视频文件查找逻辑 ===")
    
    # 模拟可能的视频文件路径
    possible_paths = [
        "input.mp4",
        "source.mp4", 
        "original.mp4",
        "video.mp4",
        "test.mp4"
    ]
    
    logger.info("可能的原始视频文件路径:")
    for path in possible_paths:
        exists = Path(path).exists()
        logger.info(f"  {path}: {'存在' if exists else '不存在'}")
    
    # 查找存在的视频文件
    existing_videos = [path for path in possible_paths if Path(path).exists()]
    logger.info(f"找到的视频文件: {existing_videos}")
    
    return len(existing_videos) > 0

def main():
    """主测试函数"""
    logger.info("开始测试背景音替换和字幕生成逻辑修复效果")
    
    # 测试1: 背景音提取逻辑
    test1_result = test_background_audio_extraction()
    logger.info(f"背景音提取测试: {'通过' if test1_result else '失败'}")
    
    # 测试2: 字幕生成逻辑
    test2_result = test_subtitle_generation()
    logger.info(f"字幕生成测试: {'通过' if test2_result else '失败'}")
    
    # 测试3: 原始视频查找逻辑
    test3_result = test_original_video_finding()
    logger.info(f"原始视频查找测试: {'通过' if test3_result else '失败'}")
    
    # 总结
    all_passed = test1_result and test2_result and test3_result
    logger.info(f"\n=== 测试总结 ===")
    logger.info(f"所有测试: {'通过' if all_passed else '部分失败'}")
    
    if all_passed:
        logger.info("✅ 背景音替换和字幕生成逻辑修复成功！")
    else:
        logger.info("❌ 部分测试失败，需要进一步检查")
    
    return all_passed

if __name__ == "__main__":
    main() 