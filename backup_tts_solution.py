#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
备用TTS方案
当Edge-TTS无法使用时，提供其他TTS选项
"""

import os
import sys
import subprocess
import tempfile
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackupTTS:
    """备用TTS方案"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        
    def check_available_tts(self):
        """检查可用的TTS方案"""
        available = []
        
        # 检查Edge-TTS
        try:
            import edge_tts
            available.append("edge_tts")
            logger.info("[OK] Edge-TTS可用")
        except ImportError:
            logger.warning("[ERROR] Edge-TTS不可用")
        
        # 检查pyttsx3
        try:
            import pyttsx3
            available.append("pyttsx3")
            logger.info("[OK] pyttsx3可用")
        except ImportError:
            logger.warning("[ERROR] pyttsx3不可用")
        
        # 检查gTTS
        try:
            from gtts import gTTS
            available.append("gtts")
            logger.info("[OK] gTTS可用")
        except ImportError:
            logger.warning("[ERROR] gTTS不可用")
        
        return available
    
    def install_missing_tts(self):
        """安装缺失的TTS包"""
        logger.info("[PACKAGE] 安装缺失的TTS包...")
        
        packages = [
            "edge-tts",
            "pyttsx3", 
            "gTTS"
        ]
        
        for package in packages:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                logger.info(f"[OK] 安装成功: {package}")
            except subprocess.CalledProcessError:
                logger.error(f"[ERROR] 安装失败: {package}")
    
    def test_all_tts(self):
        """测试所有TTS方案"""
        logger.info("🧪 测试所有TTS方案...")
        
        available = self.check_available_tts()
        
        if not available:
            logger.info("[PACKAGE] 没有可用的TTS方案，正在安装...")
            self.install_missing_tts()
            available = self.check_available_tts()
        
        results = {}
        
        for tts in available:
            try:
                if tts == "edge_tts":
                    results[tts] = self.test_edge_tts()
                elif tts == "pyttsx3":
                    results[tts] = self.test_pyttsx3()
                elif tts == "gtts":
                    results[tts] = self.test_gtts()
            except Exception as e:
                logger.error(f"测试{tts}失败: {e}")
                results[tts] = False
        
        return results
    
    def test_edge_tts(self):
        """测试Edge-TTS"""
        try:
            import edge_tts
            # 这里可以添加具体的测试代码
            return True
        except Exception as e:
            logger.error(f"Edge-TTS测试失败: {e}")
            return False
    
    def test_pyttsx3(self):
        """测试pyttsx3"""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            return True
        except Exception as e:
            logger.error(f"pyttsx3测试失败: {e}")
            return False
    
    def test_gtts(self):
        """测试gTTS"""
        try:
            from gtts import gTTS
            # 这里可以添加具体的测试代码
            return True
        except Exception as e:
            logger.error(f"gTTS测试失败: {e}")
            return False

if __name__ == "__main__":
    backup = BackupTTS()
    results = backup.test_all_tts()
    
    print("\n[STATS] TTS测试结果:")
    for tts, result in results.items():
        status = "[OK] 可用" if result else "[ERROR] 不可用"
        print(f"{tts}: {status}")
