#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版Edge TTS实现
移除不必要的复杂性，提高性能和稳定性
"""

import os
import sys
import shutil
import time
from pathlib import Path

def backup_original_file():
    """备份原始文件"""
    original_file = "videotrans/tts/_edgetts.py"
    backup_file = "videotrans/tts/_edgetts.py.backup_simple_" + str(int(time.time()))
    
    if os.path.exists(original_file):
        shutil.copy2(original_file, backup_file)
        print(f"✅ 已备份原始文件: {backup_file}")
        return backup_file
    return None

def create_simplified_edge_tts():
    """创建简化版的Edge TTS实现"""
    
    simplified_code = '''import asyncio
import threading
import time
from pathlib import Path
import os
import aiohttp
import ssl
import json
import uuid
import websockets
from aiohttp import ClientError, WSServerHandshakeError
try:
    from edge_tts import Communicate
    from edge_tts.exceptions import NoAudioReceived
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    config.logger.warning("Edge TTS库未安装")

from videotrans.configure import config
from videotrans.configure._except import IPLimitExceeded
from videotrans.tts._base import BaseTTS
from videotrans.util import tools

# [CONFIG] 导入角色管理器
from videotrans.tts.edge_voice_manager import edge_voice_manager

# [SIMPLIFIED] 简化的静音处理
def remove_excessive_silence(audio_file: str) -> str:
    """移除音频中的过长静音，保留自然停顿"""
    try:
        from pydub import AudioSegment
        from pydub.silence import split_on_silence, detect_leading_silence
        
        audio = AudioSegment.from_file(audio_file)
        original_duration = len(audio)
        
        # 检测并移除开头静音（保留100ms）
        leading_silence = detect_leading_silence(audio, silence_threshold=-40.0, chunk_size=10)
        if leading_silence > 100:
            trim_start = max(0, leading_silence - 100)
            audio = audio[trim_start:]
        
        # 检测并移除结尾静音（保留100ms）
        reversed_audio = audio.reverse()
        trailing_silence = detect_leading_silence(reversed_audio, silence_threshold=-40.0, chunk_size=10)
        if trailing_silence > 100:
            trim_end = max(0, trailing_silence - 100)
            audio = audio[:-trim_end] if trim_end > 0 else audio
        
        # 保存处理后的音频
        audio.export(audio_file, format="mp3", 
                    parameters=["-codec:a", "libmp3lame", 
                              "-b:a", "128k", 
                              "-ar", "22050", 
                              "-ac", "1"])
        
        return audio_file
        
    except ImportError:
        return audio_file
    except Exception as e:
        return audio_file

class EdgeTTS(BaseTTS):
    """
    简化版Edge TTS类，移除不必要的复杂性
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 移除复杂的错误率控制，使用简单的重试机制
        
    def _force_clear_all_proxy(self):
        """清除所有代理设置"""
        try:
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'all_proxy', 'ALL_PROXY']
            for var in proxy_vars:
                if var in os.environ:
                    del os.environ[var]
        except Exception as e:
            pass

    def _setup_edge_tts_ssl(self):
        """设置Edge TTS的SSL配置"""
        try:
            import ssl
            import certifi
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            ssl._create_default_https_context = lambda: ssl_context
        except Exception as e:
            pass

    def _extract_lang_code(self, voice_name: str) -> str:
        """提取语言代码"""
        try:
            if '-' in voice_name:
                parts = voice_name.split('-')
                if len(parts) >= 2:
                    return parts[0]
            return 'en'
        except:
            return 'en'

    def _clear_all_proxy_settings(self):
        """清除所有代理设置"""
        return self._force_clear_all_proxy()

    async def _task_queue(self):
        """简化版任务队列处理"""
        task_end = False
        
        def process():
            if task_end:
                return
        
        try:
            length = len(self.queue_tts)
            for i, it in enumerate(self.queue_tts):
                if task_end or self._exit():
                    return
                if self.inst and self.inst.precent < 80:
                    self.inst.precent += 0.05
                self._signal(text=f'{config.transobj["kaishipeiyin"]} [{i+1}/{length}]')
                time.sleep(self.wait_sec if self.wait_sec > 0 else 0.1)
                
                # 清除代理设置
                self._force_clear_all_proxy()
                
                original_role = it['role']
                success = False
                
                # 简化：直接使用原始edge-tts库，减少复杂性
                if EDGE_TTS_AVAILABLE:
                    try:
                        communicate = Communicate(
                            it['text'],
                            voice=original_role,
                            rate=self.rate, 
                            volume=self.volume,
                            proxy=None,
                            pitch=self.pitch)
                        await communicate.save(it['filename'])
                        
                        # 简单的音频验证
                        if os.path.exists(it['filename']) and os.path.getsize(it['filename']) > 100:
                            # 应用静音处理
                            remove_excessive_silence(it['filename'])
                            success = True
                            
                    except Exception as e:
                        config.logger.warning(f"TTS合成失败: {e}")
                
                if not success:
                    config.logger.error(f"TTS任务{i+1}失败")
                    raise Exception(f'TTS合成失败')
                
                # 添加短暂延时，避免请求过于频繁
                await asyncio.sleep(0.5)
                
        except NoAudioReceived as e:
            config.logger.exception(e, exc_info=True)
            raise Exception(f'请检查字幕文本和所选语言是否一致')
        except aiohttp.client_exceptions.ClientHttpProxyError as e:
            config.logger.exception(e, exc_info=True)
            raise Exception(f'代理错误，请检查 {e}')
        except Exception as e:
            config.logger.exception(e, exc_info=True)
            if "可能被edge限流" in str(e) or "Invalid response status" in str(e) or "503" in str(e):
                config.logger.error("🚫 检测到Edge TTS限流，建议:")
                config.logger.error("   1. 等待10-30分钟后重试")
                config.logger.error("   2. 使用代理服务器") 
                config.logger.error("   3. 切换到其他TTS引擎")
                raise Exception('可能被edge限流，请尝试使用或切换代理节点')
            print(f"异步合成出错: {e}")
            raise
        finally:
            task_end = True
        print('配音完毕')

    def _exec(self) -> None:
        """执行配音任务"""
        try:
            # 设置SSL
            self._setup_edge_tts_ssl()
            
            # 清除代理设置
            self._force_clear_all_proxy()
            
            # 运行任务
            asyncio.run(self._task_queue())
            
        except Exception as e:
            config.logger.error(f"[ERROR] 配音执行失败: {e}")
            raise e
        finally:
            # 恢复SSL设置
            self._restore_original_ssl_settings()

    def _restore_original_ssl_settings(self):
        """恢复原始SSL设置"""
        try:
            import ssl
            ssl._create_default_https_context = ssl._create_default_context
        except Exception as e:
            pass
'''
    
    return simplified_code

def apply_simplification():
    """应用简化修复"""
    print("🔧 开始简化Edge TTS，移除不必要的复杂性...")
    
    # 备份原始文件
    backup_file = backup_original_file()
    
    # 创建简化版代码
    simplified_code = create_simplified_edge_tts()
    
    # 写入新文件
    target_file = "videotrans/tts/_edgetts.py"
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(simplified_code)
    
    print("✅ Edge TTS简化完成！")
    print(f"📁 原始文件备份: {backup_file}")
    print(f"📁 简化文件: {target_file}")
    
    print("\n🔧 主要简化内容:")
    print("1. 移除复杂的错误率控制机制")
    print("2. 移除多个API端点和User-Agent轮换")
    print("3. 移除复杂的重试机制")
    print("4. 移除详细的音频验证和修复")
    print("5. 移除大量DEBUG日志输出")
    print("6. 简化静音处理逻辑")
    print("7. 直接使用原始edge-tts库")
    
    print("\n🎯 预期效果:")
    print("1. 减少程序负载")
    print("2. 提高处理速度")
    print("3. 减少日志噪音")
    print("4. 保持核心功能")
    
    return True

if __name__ == "__main__":
    try:
        apply_simplification()
        print("\n🎉 简化完成！现在Edge TTS应该更轻量、更快速。")
    except Exception as e:
        print(f"❌ 简化失败: {e}")
        import traceback
        traceback.print_exc() 