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
        logging.FileHandler("video_processing_test.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 导入必要的模块
try:
    from videotrans.task.trans_create import TransCreate
    logger.info("成功导入 TransCreate")
except ImportError as e:
    logger.error(f"导入 TransCreate 失败: {e}")
    sys.exit(1)

class VideoProcessingTester:
    """视频处理测试类"""
    
    def __init__(self):
        """初始化测试环境"""
        self.test_dir = "test_output"
        self.cache_dir = os.path.join(self.test_dir, "cache")
        self.result_dir = os.path.join(self.test_dir, "test")
        
        # 查找可用的测试视频
        test_videos = [
            "final_test.mp4",
            "test_video.mp4",
            "real_test_video.mp4",
            "videotrans/styles/no-remove.mp4"
        ]
        
        self.test_video = None
        for video in test_videos:
            if os.path.exists(video):
                self.test_video = video
                break
                
        if not self.test_video:
            logger.error("找不到可用的测试视频文件")
            sys.exit(1)
            
        logger.info(f"使用测试视频: {self.test_video}")
        
        # 创建输出目录
        os.makedirs(self.test_dir, exist_ok=True)
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.result_dir, exist_ok=True)
        
        logger.info(f"测试环境初始化完成，输出目录: {self.test_dir}")
    
    def clean_output(self):
        """清理之前的输出文件"""
        try:
            for item in os.listdir(self.cache_dir):
                path = os.path.join(self.cache_dir, item)
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
            
            for item in os.listdir(self.result_dir):
                path = os.path.join(self.result_dir, item)
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
            
            logger.info("清理之前的输出文件成功")
        except Exception as e:
            logger.error(f"清理输出文件失败: {e}")
    
    def create_config(self):
        """创建处理配置"""
        # 获取视频文件的纯文件名（不含扩展名）
        if self.test_video:  # 确保test_video不为None
            video_name = os.path.basename(self.test_video)
            noextname = os.path.splitext(video_name)[0]
        else:
            noextname = "test"  # 提供一个默认值
        
        # 创建完整配置
        config = {
            'back_audio': '',  # 背景音频，留空
            'noextname': noextname,  # 不含扩展名的文件名
            'name': self.test_video,  # 视频文件路径
            'target_dir': self.result_dir,  # 输出目录
            'cache_folder': self.cache_dir,  # 缓存目录
            'source_language': '自动检测',  # 源语言
            'target_language': '中文',  # 目标语言
            'voice_role': 'zh-CN-YunxiNeural-Male',  # 配音角色
            'is_separate': False,  # 是否分离音频
            'subtitle_type': 0,  # 字幕类型
            'app_mode': 'normal',  # 应用模式
            'tts_type': 'edge-tts',  # TTS类型
            'trans_type': 'google',  # 翻译类型
            'recogn_type': 'faster_whisper',  # 识别类型
            'recogn_model': 'base',  # 识别模型
            'is_align': True,  # 是否对齐
            'is_translate': True,  # 是否翻译
            'is_tts': True,  # 是否TTS
            'volume_factor': 1.0,  # 音量因子
            'rate_factor': 1.0,  # 速率因子
        }
        
        logger.info(f"处理配置创建完成: {config}")
        return config
    
    def test_step(self, step_name, func, *args, **kwargs):
        """测试单个处理步骤"""
        logger.info(f"开始执行 {step_name} 步骤")
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            
            # 如果是prepare步骤，需要等待视频分离完成
            if step_name == "准备":
                logger.info("等待视频分离完成...")
                # 等待视频分离完成
                from videotrans.configure import config
                noextname = self.create_config()['noextname']
                max_wait_time = 300  # 最大等待时间（秒）
                wait_start = time.time()
                
                while True:
                    if noextname in config.queue_novice and config.queue_novice[noextname] == 'end':
                        logger.info("视频分离完成")
                        break
                    
                    if time.time() - wait_start > max_wait_time:
                        logger.warning(f"等待视频分离超时（{max_wait_time}秒），继续执行")
                        break
                    
                    logger.info(f"视频分离状态: {config.queue_novice.get(noextname, 'unknown')}")
                    time.sleep(5)
            
            elapsed = time.time() - start_time
            logger.info(f"{step_name} 步骤执行成功，耗时 {elapsed:.2f} 秒")
            return True
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(f"{step_name} 步骤执行失败，耗时 {elapsed:.2f} 秒")
            logger.error(f"错误信息: {e}")
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            return False
    
    def wait_for_file(self, file_path, timeout=300, check_interval=5):
        """等待文件生成"""
        logger.info(f"等待文件生成: {file_path}")
        start_time = time.time()
        
        while not os.path.exists(file_path):
            if time.time() - start_time > timeout:
                logger.warning(f"等待文件 {file_path} 生成超时（{timeout}秒）")
                return False
            
            logger.info(f"文件 {file_path} 尚未生成，继续等待...")
            time.sleep(check_interval)
        
        logger.info(f"文件 {file_path} 已生成")
        return True
    
    def run_test(self):
        """运行完整的测试流程"""
        logger.info("开始视频处理测试")
        
        # 清理之前的输出
        self.clean_output()
        
        # 创建配置
        config = self.create_config()
        
        # 创建转换任务
        try:
            logger.info("创建转换任务实例")
            trans = TransCreate(config, {})
            logger.info("转换任务实例创建成功")
        except Exception as e:
            logger.error(f"创建转换任务实例失败: {e}")
            logger.error(f"错误堆栈: {traceback.format_exc()}")
            return False
        
        # 执行各个处理步骤
        steps = [
            ("准备", trans.prepare),
            ("语音识别", trans.recogn),
            ("翻译", trans.trans),
            ("配音", trans.dubbing),
            ("对齐", trans.align),
            ("组装", trans.assembling),
            ("完成", trans.task_done)
        ]
        
        all_success = True
        for step_name, step_func in steps:
            success = self.test_step(step_name, step_func)
            if not success:
                all_success = False
                logger.error(f"{step_name} 步骤失败，中断测试")
                break
                
            # 根据步骤等待相应文件生成
            if step_name == "语音识别":
                self.wait_for_file(trans.cfg['source_sub'])
            elif step_name == "翻译" and trans.shoud_trans:
                self.wait_for_file(trans.cfg['target_sub'])
            elif step_name == "配音" and trans.shoud_dubbing:
                self.wait_for_file(trans.cfg['target_wav'])
            
            # 每步执行后等待一段时间，让异步任务有时间处理
            time.sleep(5)
        
        # 检查输出文件
        if all_success:
            output_files = os.listdir(self.result_dir)
            logger.info(f"处理完成，输出文件: {output_files}")
            
            # 检查是否生成了必要的输出文件
            expected_files = ["shibie.wav", "zh-cn.m4a"]
            missing_files = [f for f in expected_files if f not in output_files]
            
            if missing_files:
                logger.error(f"缺少预期的输出文件: {missing_files}")
                all_success = False
            else:
                logger.info("所有预期的输出文件都已生成")
        
        if all_success:
            logger.info("视频处理测试全部成功！")
        else:
            logger.error("视频处理测试失败")
        
        return all_success

if __name__ == "__main__":
    tester = VideoProcessingTester()
    success = tester.run_test()
    sys.exit(0 if success else 1) 