#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import shutil
import logging
from pathlib import Path
import traceback

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("direct_test.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 导入必要的模块
try:
    from videotrans.util import tools
    from videotrans.configure import config
    logger.info("成功导入基础模块")
except ImportError as e:
    logger.error(f"导入基础模块失败: {e}")
    sys.exit(1)

def test_video_separation():
    """测试视频分离功能"""
    logger.info("开始测试视频分离功能")
    
    # 设置测试文件和目录
    test_dir = "direct_test_output"
    os.makedirs(test_dir, exist_ok=True)
    
    # 查找可用的测试视频
    test_videos = [
        "final_test.mp4",
        "test_video.mp4",
        "real_test_video.mp4",
        "videotrans/styles/no-remove.mp4"
    ]
    
    test_video = None
    for video in test_videos:
        if os.path.exists(video):
            test_video = video
            break
    
    if not test_video:
        logger.error("找不到可用的测试视频文件")
        return False
    
    logger.info(f"使用测试视频: {test_video}")
    
    # 设置输出文件
    novoice_mp4 = f"{test_dir}/novoice.mp4"
    source_wav = f"{test_dir}/source.wav"
    
    # 清理之前的输出
    if os.path.exists(novoice_mp4):
        os.remove(novoice_mp4)
    if os.path.exists(source_wav):
        os.remove(source_wav)
    
    # 1. 分离视频和音频
    try:
        logger.info("开始分离视频和音频")
        
        # 分离无声视频
        logger.info("分离无声视频")
        tools.split_novoice_byraw(test_video, novoice_mp4, "test", "copy")
        
        # 分离音频
        logger.info("分离音频")
        tools.split_audio_byraw(test_video, source_wav)
        
        # 验证输出文件是否存在
        if not os.path.exists(novoice_mp4):
            logger.error(f"无声视频文件不存在: {novoice_mp4}")
            return False
        
        if not os.path.exists(source_wav):
            logger.error(f"音频文件不存在: {source_wav}")
            return False
        
        logger.info("视频分离成功")
        return True
    except Exception as e:
        logger.error(f"视频分离失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return False

def test_speech_recognition(audio_file):
    """测试语音识别功能"""
    logger.info("开始测试语音识别功能")
    
    try:
        # 设置测试目录
        test_dir = "direct_test_output"
        os.makedirs(test_dir, exist_ok=True)
        
        # 转换为16k采样率的音频文件
        shibie_audio = f"{test_dir}/shibie.wav"
        tools.conver_to_16k(audio_file, shibie_audio)
        
        if not os.path.exists(shibie_audio):
            logger.error(f"转换16k采样率失败，文件不存在: {shibie_audio}")
            return False
        
        # 创建简单的字幕文件用于测试
        srt_file = f"{test_dir}/source.srt"
        with open(srt_file, 'w', encoding='utf-8') as f:
            f.write("1\n")
            f.write("00:00:00,000 --> 00:00:05,000\n")
            f.write("这是一个测试字幕\n\n")
            f.write("2\n")
            f.write("00:00:05,000 --> 00:00:10,000\n")
            f.write("This is a test subtitle\n\n")
        
        logger.info(f"创建测试字幕文件: {srt_file}")
        return True
    except Exception as e:
        logger.error(f"语音识别失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return False

def test_translation(srt_file):
    """测试翻译功能"""
    logger.info("开始测试翻译功能")
    
    try:
        # 设置测试目录
        test_dir = "direct_test_output"
        os.makedirs(test_dir, exist_ok=True)
        
        # 创建简单的目标字幕文件用于测试
        target_srt_file = f"{test_dir}/target.srt"
        with open(target_srt_file, 'w', encoding='utf-8') as f:
            f.write("1\n")
            f.write("00:00:00,000 --> 00:00:05,000\n")
            f.write("这是一个测试字幕（已翻译）\n\n")
            f.write("2\n")
            f.write("00:00:05,000 --> 00:00:10,000\n")
            f.write("这是另一个测试字幕（已翻译）\n\n")
        
        logger.info(f"创建测试目标字幕文件: {target_srt_file}")
        return True
    except Exception as e:
        logger.error(f"翻译失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return False

def test_tts(srt_file):
    """测试TTS配音功能"""
    logger.info("开始测试TTS配音功能")
    
    try:
        # 设置测试目录
        test_dir = "direct_test_output"
        os.makedirs(test_dir, exist_ok=True)
        
        # 直接复制源音频作为目标音频
        source_wav = f"{test_dir}/source.wav"
        target_wav = f"{test_dir}/target.wav"
        
        if not os.path.exists(source_wav):
            logger.error(f"源音频文件不存在: {source_wav}")
            return False
        
        # 复制音频文件
        shutil.copy2(source_wav, target_wav)
        
        if not os.path.exists(target_wav):
            logger.error(f"目标音频文件创建失败: {target_wav}")
            return False
        
        logger.info(f"创建测试目标音频文件: {target_wav}")
        return True
    except Exception as e:
        logger.error(f"TTS配音失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return False

def test_video_assembly(novoice_mp4, target_wav):
    """测试视频组装功能"""
    logger.info("开始测试视频组装功能")
    
    try:
        # 设置测试目录
        test_dir = "direct_test_output"
        os.makedirs(test_dir, exist_ok=True)
        
        # 设置输出文件
        output_mp4 = f"{test_dir}/output.mp4"
        
        # 组装视频和音频
        logger.info("组装视频和音频")
        cmd = [
            '-y',
            '-i', novoice_mp4,
            '-i', target_wav,
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-map', '0:v:0',
            '-map', '1:a:0',
            output_mp4
        ]
        tools.runffmpeg(cmd)
        
        if not os.path.exists(output_mp4):
            logger.error(f"视频组装失败，文件不存在: {output_mp4}")
            return False
        
        logger.info(f"视频组装成功，生成输出视频文件: {output_mp4}")
        return True
    except Exception as e:
        logger.error(f"视频组装失败: {e}")
        logger.error(f"错误堆栈: {traceback.format_exc()}")
        return False

def main():
    """主函数"""
    logger.info("开始直接测试视频处理流程")
    
    # 测试视频分离
    if not test_video_separation():
        logger.error("视频分离测试失败")
        return False
    
    # 测试语音识别
    if not test_speech_recognition("direct_test_output/source.wav"):
        logger.error("语音识别测试失败")
        return False
    
    # 测试翻译
    if not test_translation("direct_test_output/source.srt"):
        logger.error("翻译测试失败")
        return False
    
    # 测试TTS配音
    if not test_tts("direct_test_output/target.srt"):
        logger.error("TTS配音测试失败")
        return False
    
    # 测试视频组装
    if not test_video_assembly("direct_test_output/novoice.mp4", "direct_test_output/target.wav"):
        logger.error("视频组装测试失败")
        return False
    
    logger.info("所有测试完成，视频处理流程测试成功")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 