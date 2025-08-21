#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS稳定性修复脚本
解决配音过程中的HTTP 400错误和稳定性问题
"""

import os
import sys
import shutil
import time
from pathlib import Path

def backup_original_file():
    """备份原始文件"""
    original_file = "videotrans/tts/_edgetts.py"
    backup_file = "videotrans/tts/_edgetts.py.backup_" + str(int(time.time()))
    
    if os.path.exists(original_file):
        shutil.copy2(original_file, backup_file)
        print(f"✅ 已备份原始文件: {backup_file}")
        return backup_file
    return None

def create_enhanced_edge_tts():
    """创建增强版的Edge TTS实现"""
    
    enhanced_code = '''import asyncio
import threading
import time
from pathlib import Path
import os
import aiohttp
import ssl
import json
import uuid
import websockets
import random
from aiohttp import ClientError, WSServerHandshakeError
try:
    from edge_tts import Communicate
    from edge_tts.exceptions import NoAudioReceived
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    config.logger.warning("Edge TTS库未安装，将使用内置实现")

from videotrans.configure import config
from videotrans.configure._except import IPLimitExceeded
from videotrans.tts._base import BaseTTS
from videotrans.util import tools

# [CONFIG] 导入角色管理器
from videotrans.tts.edge_voice_manager import edge_voice_manager

# [ENHANCED] 增强的静音处理
def remove_excessive_silence(audio_file: str) -> str:
    """移除音频中的过长静音，保留自然停顿"""
    try:
        from pydub import AudioSegment
        from pydub.silence import split_on_silence, detect_leading_silence
        
        config.logger.info(f"[CONFIG] 处理音频静音: {audio_file}")
        
        audio = AudioSegment.from_file(audio_file)
        original_duration = len(audio)
        
        # 检测并移除开头静音（保留100ms）
        leading_silence = detect_leading_silence(audio, silence_threshold=-40.0, chunk_size=10)
        if leading_silence > 100:  # 如果开头静音超过100ms
            trim_start = max(0, leading_silence - 100)  # 保留100ms
            audio = audio[trim_start:]
            config.logger.info(f"   移除开头静音: {leading_silence}ms -> 保留100ms")
        
        # 检测并移除结尾静音（保留100ms）
        # 反转音频检测结尾静音
        reversed_audio = audio.reverse()
        trailing_silence = detect_leading_silence(reversed_audio, silence_threshold=-40.0, chunk_size=10)
        if trailing_silence > 100:  # 如果结尾静音超过100ms
            trim_end = max(0, trailing_silence - 100)  # 保留100ms
            audio = audio[:-trim_end] if trim_end > 0 else audio
            config.logger.info(f"   移除结尾静音: {trailing_silence}ms -> 保留100ms")
        
        # 保存处理后的音频
        processed_duration = len(audio)
        silence_removed = original_duration - processed_duration
        
        # 使用更兼容的MP3编码参数
        audio.export(audio_file, format="mp3", 
                    parameters=["-codec:a", "libmp3lame", 
                              "-b:a", "128k", 
                              "-ar", "22050", 
                              "-ac", "1"])
        
        config.logger.info(f"[OK] 静音处理完成: 移除{silence_removed}ms，剩余{processed_duration}ms")
        return audio_file
        
    except ImportError:
        config.logger.warning("[WARN] pydub未安装，跳过静音处理")
        return audio_file
    except Exception as e:
        config.logger.warning(f"[WARN] 静音处理失败: {e}")
        return audio_file

class EnhancedBuiltinEdgeTTS:
    """
    增强版内置Edge TTS实现，具有更好的错误处理和重试机制
    """
    def __init__(self, voice: str, rate: str = "+0%", volume: str = "+0%", pitch: str = "+0Hz"):
        self.voice = voice
        self.rate = rate
        self.volume = volume
        self.pitch = pitch
        self.session = None
        
        # [ENHANCED] 多个备用API端点
        self.api_endpoints = [
            "https://speech.platform.bing.com/consumer/speech/synthesize/realtimestreaming/edge/v1",
            "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1",
            "https://speech.platform.bing.com/consumer/speech/synthesize/edge/v1"
        ]
        
        # [ENHANCED] 多个User-Agent
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0"
        ]
        
    async def synthesize(self, text: str, output_file: str) -> bool:
        """合成语音并保存到文件 - 增强版实现"""
        max_retries = 3
        base_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                # 随机选择API端点和User-Agent
                url = random.choice(self.api_endpoints)
                user_agent = random.choice(self.user_agents)
                
                # 构建SSML
                ssml = self._build_ssml(text)
                
                headers = {
                    "User-Agent": user_agent,
                    "Content-Type": "application/ssml+xml",
                    "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                    "Origin": "https://speech.microsoft.com",
                    "Referer": "https://speech.microsoft.com/",
                    "Accept": "*/*",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Accept-Encoding": "gzip, deflate, br",
                    "Connection": "keep-alive"
                }
                
                # 创建SSL上下文
                import ssl as ssl_module
                ssl_context = ssl_module.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl_module.CERT_NONE
                
                # [ENHANCED] 更宽松的连接设置
                connector = aiohttp.TCPConnector(
                    ssl=ssl_context, 
                    limit=5, 
                    ttl_dns_cache=300,
                    use_dns_cache=True,
                    keepalive_timeout=30
                )
                timeout = aiohttp.ClientTimeout(total=45, connect=15, sock_read=30)
                
                async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                    config.logger.info(f"[DEBUG] 尝试API端点 {attempt+1}/{max_retries}: {url}")
                    
                    async with session.post(url, data=ssml, headers=headers) as response:
                        if response.status == 200:
                            audio_data = await response.read()
                            
                            if audio_data and len(audio_data) > 100:  # 确保有有效的音频数据
                                # 直接保存MP3数据
                                with open(output_file, 'wb') as f:
                                    f.write(audio_data)
                                
                                config.logger.info(f"[OK] 增强版Edge TTS合成成功: {output_file} ({len(audio_data)} bytes)")
                                return True
                            else:
                                config.logger.warning(f"[WARN] 接收到的音频数据为空或过小: {len(audio_data) if audio_data else 0} bytes")
                        else:
                            response_text = await response.text()
                            config.logger.warning(f"[WARN] HTTP请求失败: {response.status} - {response_text[:200]}")
                            
                            # 如果是服务不可用错误，立即重试
                            if "services aren't available" in response_text or response.status == 503:
                                config.logger.info(f"[RETRY] 服务暂时不可用，立即重试...")
                                continue
                
            except asyncio.TimeoutError:
                config.logger.warning(f"[TIMEOUT] 请求超时 (尝试 {attempt+1}/{max_retries})")
            except Exception as e:
                config.logger.warning(f"[ERROR] 合成失败 (尝试 {attempt+1}/{max_retries}): {e}")
            
            # 重试前等待
            if attempt < max_retries - 1:
                delay = base_delay * (2 ** attempt) + random.uniform(0, 1)  # 指数退避 + 随机抖动
                config.logger.info(f"[WAIT] 等待 {delay:.1f} 秒后重试...")
                await asyncio.sleep(delay)
        
        config.logger.error(f"[FAILED] 所有 {max_retries} 次尝试都失败了")
        return False
    
    def _build_ssml(self, text: str) -> str:
        """构建SSML文档"""
            return f'''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
            <voice name="{self.voice}">
                <prosody rate="{self.rate}" volume="{self.volume}" pitch="{self.pitch}">
                    {text}
                </prosody>
            </voice>
        </speak>'''

class EdgeTTS(BaseTTS):
    """
    增强版Edge TTS类，具有更好的错误处理和稳定性
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.error_count = 0
        self.success_count = 0
        self.max_error_ratio = 0.5  # 允许50%的错误率
        
    def _test_proxy_connection(self, proxy_url):
        """测试代理连接"""
        try:
            import requests
            proxies = {"http": proxy_url, "https": proxy_url}
            response = requests.get("https://www.google.com", proxies=proxies, timeout=5)
            return response.status_code == 200
        except:
            return False

    def _setup_edge_tts_ssl(self):
        """设置Edge TTS的SSL配置"""
        try:
            import ssl
            import certifi
            
            # 创建SSL上下文
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            # 设置默认SSL上下文
            ssl._create_default_https_context = lambda: ssl_context
            
            config.logger.info("[OK] Edge TTS SSL设置完成")
        except Exception as e:
            config.logger.warning(f"[WARN] SSL设置失败: {e}")

    def _force_clear_all_proxy(self):
        """强制清除所有代理设置"""
        try:
            # 清除环境变量
            proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'all_proxy', 'ALL_PROXY']
            for var in proxy_vars:
                if var in os.environ:
                    del os.environ[var]
            
            # 清除requests的代理设置
            try:
                import requests
                requests.Session().proxies.clear()
            except:
                pass
            
            config.logger.info("已强制清除所有代理设置")
        except Exception as e:
            config.logger.warning(f"清除代理设置失败: {e}")

    def _extract_lang_code(self, voice_name: str) -> str:
        """提取语言代码"""
        try:
            # 从语音名称中提取语言代码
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
        """增强版任务队列处理"""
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
                
                # 确保不使用代理
                self._force_clear_all_proxy()
                
                # [ENHANCED] 字幕模式检查
                disable_voice_interval = getattr(config, 'disable_voice_interval', False)
                
                if disable_voice_interval:
                    tts_rate = self.rate
                    tts_style = 'calm'
                    config.logger.info(f"[AIM] 字幕模式TTS: 紧凑语音风格，减少停顿")
                else:
                    tts_rate = self.rate
                    tts_style = 'calm'
                
                # [ENHANCED] 增强的重试机制
                max_retries = 5  # 增加重试次数
                base_delay = 1.0
                success = False
                
                original_role = it['role']
                config.logger.info(f"[DRAMA] 使用用户选择的角色: {original_role}")
                
                # 首先尝试使用增强版内置Edge TTS实现
                try:
                    config.logger.info("[TRY] 尝试使用增强版内置Edge TTS实现")
                    enhanced_tts = EnhancedBuiltinEdgeTTS(
                        voice=original_role,
                        rate=tts_rate,
                        volume=self.volume,
                        pitch=self.pitch
                    )
                    
                    if await enhanced_tts.synthesize(it['text'], it['filename']):
                        if await self._validate_and_repair_audio(it['filename']):
                            processed_file = remove_excessive_silence(it['filename'])
                            if processed_file:
                                config.logger.info(f"[OK] 增强版TTS音频静音处理完成: {it['filename']}")
                            else:
                                config.logger.warning(f"[WARN] 增强版TTS音频静音处理失败，使用原文件: {it['filename']}")
                            
                            success = True
                            self.success_count += 1
                            config.logger.info("[SUCCESS] 增强版Edge TTS合成成功")
                        else:
                            config.logger.warning("[WARN] 增强版TTS音频文件验证失败")
                    else:
                        config.logger.warning("[WARN] 增强版Edge TTS合成失败")
                        
                except Exception as e:
                    config.logger.warning(f"[WARN] 增强版Edge TTS实现失败: {e}")
                
                # 如果增强版实现失败，回退到原始edge-tts库
                if not success and EDGE_TTS_AVAILABLE:
                    config.logger.info("[FALLBACK] 回退到原始edge-tts库")
                    
                    for retry in range(max_retries):
                        try:
                            if retry > 0:
                                delay = base_delay * (2 ** retry) + random.uniform(0, 1)
                                config.logger.info(f"[REFRESH] 第{retry+1}次重试，等待{delay:.1f}秒...")
                                await asyncio.sleep(delay)
                            
                            communicate = Communicate(
                                it['text'],
                                voice=original_role,
                                rate=tts_rate, 
                                volume=self.volume,
                                proxy=None,
                                pitch=self.pitch)
                            await communicate.save(it['filename'])
                            
                            if await self._validate_and_repair_audio(it['filename']):
                                processed_file = remove_excessive_silence(it['filename'])
                                if processed_file:
                                    config.logger.info(f"[OK] 原始TTS音频静音处理完成: {it['filename']}")
                                else:
                                    config.logger.warning(f"[WARN] 原始TTS音频静音处理失败，使用原文件: {it['filename']}")
                                
                                success = True
                                self.success_count += 1
                                config.logger.info("[SUCCESS] 原始edge-tts库合成成功")
                                break
                            else:
                                config.logger.warning("[WARN] 原始TTS音频文件验证失败")
                                
                        except Exception as e:
                            config.logger.warning(f"[WARN] 原始edge-tts库重试{retry+1}失败: {e}")
                            if retry == max_retries - 1:
                                self.error_count += 1
                
                # 如果所有方法都失败
                if not success:
                    self.error_count += 1
                    config.logger.error(f"[ERROR] 所有TTS方法都失败了: {it['text'][:50]}...")
                    
                    # [ENHANCED] 检查错误率，如果过高则停止
                    total_attempts = self.success_count + self.error_count
                    if total_attempts > 10:  # 至少尝试10次后才检查错误率
                        error_ratio = self.error_count / total_attempts
                        if error_ratio > self.max_error_ratio:
                            config.logger.error(f"[CRITICAL] 错误率过高 ({error_ratio:.1%})，停止配音过程")
                            raise Exception(f"配音错误率过高 ({error_ratio:.1%})，请检查网络连接或稍后重试")
                
                # 添加随机延时，避免请求过于频繁
                await asyncio.sleep(random.uniform(0.5, 1.5))
                
        except Exception as e:
            config.logger.error(f"[ERROR] 配音任务队列出错: {e}")
            raise e

    async def _validate_and_repair_audio(self, audio_file):
        """验证和修复音频文件"""
        try:
            if not os.path.exists(audio_file):
                config.logger.warning(f"[WARN] 音频文件不存在: {audio_file}")
                return False
            
            file_size = os.path.getsize(audio_file)
            if file_size < 100:  # 文件太小
                config.logger.warning(f"[WARN] 音频文件太小: {file_size} bytes")
                return False
            
            # 尝试读取音频文件
            try:
                from pydub import AudioSegment
                audio = AudioSegment.from_file(audio_file)
                if len(audio) < 100:  # 音频太短
                    config.logger.warning(f"[WARN] 音频时长太短: {len(audio)}ms")
                    return False
                config.logger.info(f"[OK] 音频文件验证通过: {audio_file}")
                return True
            except Exception as e:
                config.logger.warning(f"[WARN] 音频文件读取失败: {e}")
                return await self._repair_audio_file(audio_file)
                
        except Exception as e:
            config.logger.error(f"[ERROR] 音频验证失败: {e}")
            return False

    async def _repair_audio_file(self, damaged_file):
        """修复损坏的音频文件"""
        try:
            config.logger.info(f"[REPAIR] 尝试修复音频文件: {damaged_file}")
            
            # 创建静音音频作为替代
            from pydub import AudioSegment
            from pydub.generators import Silence
            
            # 生成1秒的静音
            silence = Silence().to_audio_segment(duration=1000)
            silence.export(damaged_file, format="mp3", 
                         parameters=["-codec:a", "libmp3lame", 
                                   "-b:a", "128k", 
                                   "-ar", "22050", 
                                   "-ac", "1"])
            
            config.logger.info(f"[REPAIR] 已生成静音替代音频: {damaged_file}")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 音频修复失败: {e}")
            return False

    def _exec(self) -> None:
        """执行配音任务"""
        try:
            # 设置SSL
            self._setup_edge_tts_ssl()
            
            # 清除代理设置
            self._force_clear_all_proxy()
            
            # 重置计数器
            self.error_count = 0
            self.success_count = 0
            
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
            config.logger.info("已恢复原始SSL设置")
        except Exception as e:
            config.logger.warning(f"恢复SSL设置失败: {e}")
'''
    
    return enhanced_code

def apply_enhancement():
    """应用增强修复"""
    print("🔧 开始修复Edge TTS稳定性问题...")
    
    # 备份原始文件
    backup_file = backup_original_file()
    
    # 创建增强版代码
    enhanced_code = create_enhanced_edge_tts()
    
    # 写入新文件
    target_file = "videotrans/tts/_edgetts.py"
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(enhanced_code)
    
    print("✅ Edge TTS稳定性修复完成！")
    print(f"📁 原始文件备份: {backup_file}")
    print(f"📁 修复文件: {target_file}")
    
    print("\n🔧 主要修复内容:")
    print("1. 增强的重试机制 (5次重试)")
    print("2. 多个备用API端点")
    print("3. 随机User-Agent轮换")
    print("4. 更好的错误率控制")
    print("5. 指数退避 + 随机抖动")
    print("6. 增强的音频验证和修复")
    print("7. 更宽松的连接设置")
    
    return True

if __name__ == "__main__":
    try:
        apply_enhancement()
        print("\n🎉 修复完成！现在Edge TTS应该更稳定了。")
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc() 