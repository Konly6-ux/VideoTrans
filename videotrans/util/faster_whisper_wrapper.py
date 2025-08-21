#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
faster_whisper包装器
避免直接导入faster_whisper，防止tokenizers和transformers依赖问题
"""

import os
import sys
from pathlib import Path

class WhisperModelWrapper:
    """WhisperModel的包装器类"""
    
    def __init__(self, *args, **kwargs):
        self._model = None
        self._args = args
        self._kwargs = kwargs
        self._initialized = False
    
    def _ensure_model_loaded(self):
        """确保模型已加载"""
        if not self._initialized:
            try:
                # 延迟导入faster_whisper
                from faster_whisper import WhisperModel
                self._model = WhisperModel(*self._args, **self._kwargs)
                self._initialized = True
            except ImportError as e:
                if 'tokenizers' in str(e) or 'transformers' in str(e):
                    print("⚠️ faster_whisper依赖tokenizers/transformers，但已排除这些模块")
                    print("💡 建议：使用OpenAI Whisper模式或安装完整依赖")
                    raise ImportError("faster_whisper不可用：缺少tokenizers/transformers依赖")
                else:
                    raise e
            except Exception as e:
                print(f"❌ faster_whisper初始化失败: {e}")
                raise e
    
    def transcribe(self, *args, **kwargs):
        """转录音频"""
        self._ensure_model_loaded()
        return self._model.transcribe(*args, **kwargs)
    
    def __getattr__(self, name):
        """代理所有其他属性到实际模型"""
        self._ensure_model_loaded()
        return getattr(self._model, name)

# 导出包装器类
WhisperModel = WhisperModelWrapper

# 导出其他可能需要的函数
def decode_audio(*args, **kwargs):
    """音频解码函数包装器"""
    try:
        from faster_whisper.audio import decode_audio as _decode_audio
        return _decode_audio(*args, **kwargs)
    except ImportError as e:
        if 'tokenizers' in str(e) or 'transformers' in str(e):
            raise ImportError("faster_whisper.audio不可用：缺少tokenizers/transformers依赖")
        else:
            raise e

# VAD相关函数包装器
def collect_chunks(*args, **kwargs):
    """收集音频块函数包装器"""
    try:
        from faster_whisper.vad import collect_chunks as _collect_chunks
        return _collect_chunks(*args, **kwargs)
    except ImportError as e:
        if 'tokenizers' in str(e) or 'transformers' in str(e):
            raise ImportError("faster_whisper.vad不可用：缺少tokenizers/transformers依赖")
        else:
            raise e

def get_speech_timestamps(*args, **kwargs):
    """获取语音时间戳函数包装器"""
    try:
        from faster_whisper.vad import get_speech_timestamps as _get_speech_timestamps
        return _get_speech_timestamps(*args, **kwargs)
    except ImportError as e:
        if 'tokenizers' in str(e) or 'transformers' in str(e):
            raise ImportError("faster_whisper.vad不可用：缺少tokenizers/transformers依赖")
        else:
            raise e
