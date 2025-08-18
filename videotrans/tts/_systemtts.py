# -*- coding: utf-8 -*-
import os
import time
from pathlib import Path
from typing import Union, List

from videotrans.configure import config
from videotrans.tts._base import BaseTTS
from videotrans.util import tools


class SystemTTS(BaseTTS):
    """系统TTS实现，使用pyttsx3进行本地语音合成"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.engine = None
        self._init_engine()

    def _init_engine(self):
        """初始化TTS引擎"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            
            # 设置默认属性
            self.engine.setProperty('rate', 200)  # 语速
            self.engine.setProperty('volume', 0.9)  # 音量
            
            # 根据目标语言选择语音
            voices = self.engine.getProperty('voices')
            if voices:
                # 优先选择日语语音
                japanese_voice = None
                for voice in voices:
                    voice_id = voice.id.lower()
                    voice_name = voice.name.lower()
                    if 'ja' in voice_id or 'japanese' in voice_name or 'jp' in voice_id:
                        japanese_voice = voice.id
                        break
                
                if japanese_voice:
                    self.engine.setProperty('voice', japanese_voice)
                    config.logger.info(f"[SYSTEM_TTS] 使用日语语音: {japanese_voice}")
                else:
                    # 如果没有日语语音，使用第一个可用语音
                    self.engine.setProperty('voice', voices[0].id)
                    config.logger.info(f"[SYSTEM_TTS] 使用默认语音: {voices[0].id}")
            
        except ImportError:
            config.logger.error("[SYSTEM_TTS] pyttsx3未安装，无法使用系统TTS")
            raise Exception("系统TTS需要安装pyttsx3库，请运行: pip install pyttsx3")
        except Exception as e:
            config.logger.error(f"[SYSTEM_TTS] 初始化引擎失败: {e}")
            raise

    def _exec(self) -> None:
        """执行TTS任务"""
        try:
            length = len(self.queue_tts)
            for i, it in enumerate(self.queue_tts):
                if self._exit():
                    return
                
                if self.inst and self.inst.precent < 80:
                    self.inst.precent += 0.05
                
                self._signal(text=f'{config.transobj["kaishipeiyin"]} [{i+1}/{length}]')
                time.sleep(self.wait_sec if self.wait_sec > 0 else 0.1)
                
                # 生成音频文件
                success = self._synthesize_text(it['text'], it['filename'])
                
                if not success:
                    config.logger.error(f"[SYSTEM_TTS] 任务{i+1}失败")
                    raise Exception(f'系统TTS合成失败: {it["text"][:50]}...')
                
                # 添加短暂延时
                time.sleep(0.5)
                
        except Exception as e:
            config.logger.error(f"[SYSTEM_TTS] 执行失败: {e}")
            raise

    def _synthesize_text(self, text: str, output_file: str) -> bool:
        """合成文本为音频文件"""
        try:
            if not self.engine:
                config.logger.error("[SYSTEM_TTS] TTS引擎未初始化")
                return False
            
            # 确保输出目录存在
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 使用pyttsx3保存音频
            self.engine.save_to_file(text, output_file)
            self.engine.runAndWait()
            
            # 验证生成的音频文件
            if os.path.exists(output_file) and os.path.getsize(output_file) > 100:
                config.logger.info(f"[SYSTEM_TTS] 成功生成音频: {output_file}")
                return True
            else:
                config.logger.error(f"[SYSTEM_TTS] 音频文件生成失败或文件太小: {output_file}")
                return False
                
        except Exception as e:
            config.logger.error(f"[SYSTEM_TTS] 文本合成失败: {e}")
            return False

    def get_available_voices(self) -> List[str]:
        """获取可用的语音列表"""
        try:
            if not self.engine:
                return ["系统默认"]
            
            voices = self.engine.getProperty('voices')
            voice_list = []
            
            for voice in voices:
                voice_name = voice.name
                voice_id = voice.id
                voice_list.append(f"{voice_name} ({voice_id})")
            
            return voice_list if voice_list else ["系统默认"]
            
        except Exception as e:
            config.logger.error(f"[SYSTEM_TTS] 获取语音列表失败: {e}")
            return ["系统默认"]
