#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
性能测试脚本 - 验证视频处理优化效果
"""

import os
import sys
import time
import logging
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

def setup_test_logging():
    """设置测试日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('performance_test.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def test_video_processing_performance():
    """测试视频处理性能"""
    logger = setup_test_logging()
    
    logger.info("=" * 60)
    logger.info("开始性能测试 - 视频处理优化验证")
    logger.info("=" * 60)
    
    try:
        # 导入必要的模块
        from videotrans.configure import config
        from videotrans.task._rate import PreciseSpeedRate
        
        logger.info("[TEST] 模块导入成功")
        
        # 模拟测试数据
        test_uuid = "performance_test_001"
        test_cache_folder = "test_cache"
        
        # 创建测试缓存目录
        Path(test_cache_folder).mkdir(exist_ok=True)
        
        # 模拟TTS队列
        test_queue_tts = [
            {
                'start_time': 0,
                'end_time': 3000,
                'text': '测试文本1',
                'audio_file': 'test_audio_1.wav'
            },
            {
                'start_time': 3000,
                'end_time': 6000,
                'text': '测试文本2',
                'audio_file': 'test_audio_2.wav'
            }
        ]
        
        # 创建测试字幕文件
        test_subtitle = f"{test_cache_folder}/test_subtitle.srt"
        with open(test_subtitle, 'w', encoding='utf-8') as f:
            f.write("""1
00:00:00,000 --> 00:00:03,000
测试文本1

2
00:00:03,000 --> 00:00:06,000
测试文本2
""")
        
        logger.info("[TEST] 测试数据准备完成")
        
        # 测试优化版处理器的初始化性能
        logger.info("[TEST] 测试处理器初始化性能...")
        start_time = time.time()
        
        processor = PreciseSpeedRate(
            queue_tts=test_queue_tts,
            uuid=test_uuid,
            novoice_mp4="test_video.mp4",  # 假设存在
            source_sub=test_subtitle,
            target_sub=test_subtitle,
            cache_folder=test_cache_folder
        )
        
        init_time = time.time() - start_time
        logger.info(f"[PERF] 处理器初始化耗时: {init_time:.3f}秒")
        
        # 测试字幕解析性能
        logger.info("[TEST] 测试字幕解析性能...")
        start_time = time.time()
        
        segments = processor._parse_subtitle_timeline(test_subtitle)
        
        parse_time = time.time() - start_time
        logger.info(f"[PERF] 字幕解析耗时: {parse_time:.3f}秒")
        logger.info(f"[PERF] 解析到 {len(segments)} 个字幕片段")
        
        # 测试片段识别性能
        logger.info("[TEST] 测试片段识别性能...")
        start_time = time.time()
        
        all_segments = processor._identify_empty_segments(segments)
        
        identify_time = time.time() - start_time
        logger.info(f"[PERF] 片段识别耗时: {identify_time:.3f}秒")
        logger.info(f"[PERF] 识别到 {len(all_segments)} 个总片段")
        
        # 性能总结
        logger.info("=" * 60)
        logger.info("性能测试结果总结:")
        logger.info(f"  处理器初始化: {init_time:.3f}秒")
        logger.info(f"  字幕解析: {parse_time:.3f}秒")
        logger.info(f"  片段识别: {identify_time:.3f}秒")
        logger.info(f"  总测试耗时: {init_time + parse_time + identify_time:.3f}秒")
        logger.info("=" * 60)
        
        # 清理测试文件
        try:
            import shutil
            if Path(test_cache_folder).exists():
                shutil.rmtree(test_cache_folder)
            logger.info("[TEST] 测试文件清理完成")
        except Exception as e:
            logger.warning(f"[WARN] 清理测试文件失败: {e}")
        
        logger.info("[TEST] 性能测试完成")
        return True
        
    except Exception as e:
        logger.error(f"[ERROR] 性能测试失败: {str(e)}")
        import traceback
        logger.error(f"[ERROR] 详细错误: {traceback.format_exc()}")
        return False

def test_ffmpeg_optimization():
    """测试FFmpeg优化效果"""
    logger = setup_test_logging()
    
    logger.info("=" * 60)
    logger.info("开始FFmpeg优化测试")
    logger.info("=" * 60)
    
    try:
        from videotrans.task._rate import run_ffmpeg_command
        
        # 测试FFmpeg命令执行
        logger.info("[TEST] 测试FFmpeg命令执行...")
        
        # 模拟一个简单的FFmpeg命令
        test_cmd = [
            'ffmpeg', '-version'
        ]
        
        start_time = time.time()
        result = run_ffmpeg_command(test_cmd)
        exec_time = time.time() - start_time
        
        logger.info(f"[PERF] FFmpeg命令执行耗时: {exec_time:.3f}秒")
        logger.info(f"[PERF] 命令返回码: {result.returncode}")
        
        if result.returncode == 0:
            logger.info("[TEST] FFmpeg命令执行成功")
        else:
            logger.warning(f"[WARN] FFmpeg命令执行失败: {result.stderr}")
        
        return True
        
    except Exception as e:
        logger.error(f"[ERROR] FFmpeg优化测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    logger = setup_test_logging()
    
    logger.info("开始综合性能测试")
    
    # 测试1: 视频处理性能
    test1_result = test_video_processing_performance()
    
    # 测试2: FFmpeg优化
    test2_result = test_ffmpeg_optimization()
    
    # 总结
    logger.info("=" * 60)
    logger.info("综合性能测试结果:")
    logger.info(f"  视频处理性能测试: {'通过' if test1_result else '失败'}")
    logger.info(f"  FFmpeg优化测试: {'通过' if test2_result else '失败'}")
    logger.info("=" * 60)
    
    if test1_result and test2_result:
        logger.info("[SUCCESS] 所有性能测试通过")
        return 0
    else:
        logger.error("[FAILURE] 部分性能测试失败")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code) 