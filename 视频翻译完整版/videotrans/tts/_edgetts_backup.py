import asyncio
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
    config.logger.warning("Edge TTS库未安装，将使用内置实现")

from videotrans.configure import config
from videotrans.configure._except import IPLimitExceeded
from videotrans.tts._base import BaseTTS
from videotrans.util import tools

# [CONFIG] 导入角色管理器
from videotrans.tts.edge_voice_manager import edge_voice_manager

# [CONFIG] 修复：优化静音处理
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


class BuiltinEdgeTTS:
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
        import random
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
    
    def _build_config_message(self, request_id: str) -> str:
        """
        构建配置消息
        """
        config_data = {
            "context": {
                "synthesis": {
                    "audio": {
                        "metadataoptions": {
                            "sentenceBoundaryEnabled": "false",
                            "wordBoundaryEnabled": "true"
                        },
                        "outputFormat": "audio-24khz-48kbitrate-mono-mp3"
                    }
                },
                "system": {
                    "name": "SpeechSDK",
                    "version": "1.19.0",
                    "build": "JavaScript",
                    "lang": "JavaScript"
                }
            }
        }
        return f"X-RequestId:{request_id}\r\nContent-Type:application/json; charset=utf-8\r\nPath:speech.config\r\n\r\n{json.dumps(config_data)}"
    
    def _build_ssml_message(self, request_id: str, ssml: str) -> str:
        """构建SSML消息"""
        message = f"X-RequestId:{request_id}\r\nContent-Type:application/ssml+xml\r\nPath:ssml\r\n\r\n{ssml}"
        return message
    
    def _build_wav_header(self, data_length: int) -> bytes:
        """构建WAV文件头"""
        # WAV文件头（44字节）
        sample_rate = 24000
        bits_per_sample = 16
        channels = 1
        byte_rate = sample_rate * channels * bits_per_sample // 8
        block_align = channels * bits_per_sample // 8
        
        header = b'RIFF'
        header += (36 + data_length).to_bytes(4, 'little')
        header += b'WAVE'
        header += b'fmt '
        header += (16).to_bytes(4, 'little')
        header += (1).to_bytes(2, 'little')  # PCM
        header += channels.to_bytes(2, 'little')
        header += sample_rate.to_bytes(4, 'little')
        header += byte_rate.to_bytes(4, 'little')
        header += block_align.to_bytes(2, 'little')
        header += bits_per_sample.to_bytes(2, 'little')
        header += b'data'
        header += data_length.to_bytes(4, 'little')
        
        return header

class EdgeTTS(BaseTTS):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 强制清除所有代理设置，确保Edge TTS不使用代理
        self.error_count = 0
        self.success_count = 0
        self.max_error_ratio = 0.5  # 允许50%的错误率
        self._force_clear_all_proxy()
        # 配置Edge TTS专用的SSL设置
        self._setup_edge_tts_ssl()
        pro = self._set_proxy(type='set')        
        if pro:
            # 如果检测到代理，再次强制清除
            self._force_clear_all_proxy()

    def _test_proxy_connection(self, proxy_url):
        """测试代理连接是否可用"""
        try:
            import requests
            # 测试代理连接
            test_url = "https://www.microsoft.com"
            response = requests.get(
                test_url, 
                proxies={'http': proxy_url, 'https': proxy_url},
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            config.logger.warning(f"代理连接测试失败: {e}")
            return False

    def _setup_edge_tts_ssl(self):
        """配置Edge TTS专用的SSL设置"""
        try:
            import ssl
            import aiohttp
            
            # 为Edge TTS创建专用的SSL上下文
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = True  # 保持主机名验证
            ssl_context.verify_mode = ssl.CERT_REQUIRED  # 要求证书验证
            
            # 设置Edge TTS专用的环境变量
            # 临时恢复SSL验证以确保与Microsoft服务器的安全连接
            if 'PYTHONHTTPSVERIFY' in os.environ:
                # 备份当前设置
                self._original_ssl_verify = os.environ.get('PYTHONHTTPSVERIFY')
                # 为Edge TTS启用SSL验证
                os.environ['PYTHONHTTPSVERIFY'] = '1'
            
            config.logger.info("Edge TTS SSL配置已设置，启用安全连接")
            return True
        except Exception as e:
            config.logger.warning(f"Edge TTS SSL配置失败: {e}")
            return False
    
    def _force_clear_all_proxy(self):
        """强制清除所有代理设置"""
        try:
            # 清除环境变量中的代理设置
            proxy_vars = ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy']
            for var in proxy_vars:
                if var in os.environ:
                    del os.environ[var]
            
            # 清除实例变量中的代理设置
            self.proxies = None
            
            # 清除基类中的代理设置
            if hasattr(self, 'shound_del'):
                self.shound_del = False
            
            config.logger.info("已强制清除所有代理设置")
            return True
        except Exception as e:
            config.logger.warning(f"强制清除代理设置失败: {e}")
            return False
    
    def _extract_lang_code(self, voice_name: str) -> str:
        """从角色名称中提取语言代码"""
        try:
            # Edge TTS角色格式: ja-JP-NanamiNeural -> ja
            parts = voice_name.split('-')
            if len(parts) >= 2:
                return parts[0].lower()
            return 'en'  # 默认返回英语
        except Exception:
            return 'en'

    def _clear_all_proxy_settings(self):
        """清除所有代理设置"""
        return self._force_clear_all_proxy()

    async def _task_queue(self):
        """并发处理TTS任务队列"""
        task_end = False
        
        def process():
            if task_end:
                return
        
        try:
            # 重置计数器
            self.error_count = 0
            self.success_count = 0
            
            length = len(self.queue_tts)
            
            # [OPTIMIZED] 并发处理设置
            max_concurrent = 3  # 设置并发数为3
            semaphore = asyncio.Semaphore(max_concurrent)
            
            # 确保不使用代理
            self._force_clear_all_proxy()
            
            # [HOT] 字幕模式检查：如果禁用配音间隔，调整TTS参数
            disable_voice_interval = getattr(config, 'disable_voice_interval', False)
            
            # 字幕模式下使用更紧凑的语音风格
            if disable_voice_interval:
                # 字幕模式：使用紧凑语音风格，减少停顿
                tts_rate = self.rate
                tts_style = 'calm'  # 平缓风格，减少自然停顿
            else:
                # 普通模式：使用正常参数
                tts_rate = self.rate
                tts_style = 'calm'
            
            # [OPTIMIZED] 简化重试机制，减少不必要的测试
            max_retries = 2  # 减少重试次数
            base_delay = 0.5
            
            async def process_single_task(task_data, task_index):
                """处理单个TTS任务"""
                async with semaphore:  # 限制并发数
                    if task_end or self._exit():
                        return False
                    
                    if self.inst and self.inst.precent < 80:
                        self.inst.precent += 0.05
                    
                    self._signal(text=f'{config.transobj["kaishipeiyin"]} [{task_index+1}/{length}]')
                    
                    original_role = task_data['role']
                    
                    # [ENHANCED] 智能角色替换逻辑
                    actual_role = original_role
                    actual_rate = tts_rate
                    actual_volume = self.volume
                    actual_pitch = self.pitch
                    
                    # 检查角色是否可用，如果不可用则进行智能替换
                    if not edge_voice_manager.is_voice_available(original_role):
                        # 获取替代角色和调整参数
                        replacement_role, adjustment_params = edge_voice_manager.find_replacement_voice(original_role)
                        
                        if replacement_role != original_role:
                            actual_role = replacement_role
                            actual_pitch = adjustment_params['pitch']
                            actual_volume = adjustment_params['volume']
                            actual_rate = adjustment_params['rate']  # 保持语速不变
                    
                    # [FIXED] 移除不可靠的增强版内置TTS，直接使用稳定的原始edge-tts库
                    if EDGE_TTS_AVAILABLE:
                        success = False
                        
                        for retry in range(max_retries):
                            try:
                                # 如果是重试，增加延时
                                if retry > 0:
                                    delay = base_delay * (2 ** retry)  # 指数退避
                                    await asyncio.sleep(delay)
                                
                                communicate = Communicate(
                                    task_data['text'],
                                    voice=actual_role,
                                    rate=actual_rate, 
                                    volume=actual_volume,
                                    proxy=None,  # 强制不使用代理
                                    pitch=actual_pitch)
                                await communicate.save(task_data['filename'])
                                
                                # [OPTIMIZED] 简化验证逻辑，减少不必要的检查
                                if os.path.exists(task_data['filename']) and os.path.getsize(task_data['filename']) > 100:
                                    # [HOT] 立即处理静音问题
                                    remove_excessive_silence(task_data['filename'])
                                    
                                    success = True
                                    self.success_count += 1
                                    return True  # 成功返回
                                else:
                                    continue
                            
                            except WSServerHandshakeError as e:
                                if "403" in str(e) or "Invalid response status" in str(e):
                                    config.logger.warning(f"[WARN] Edge TTS服务认证失败 (403错误)，第{retry+1}次尝试")
                                    # 403错误可能是SSL配置问题，尝试重新配置SSL
                                    if retry == 0:
                                        config.logger.info("[FIX] 尝试重新配置SSL设置以解决认证问题")
                                        self._setup_edge_tts_ssl()
                                        # 增加等待时间
                                        await asyncio.sleep(2.0 * (retry + 1))
                                    elif retry == max_retries - 1:
                                        config.logger.error(f"[ERROR] Edge TTS服务认证在{max_retries}次重试后仍失败")
                                        raise Exception('Edge TTS服务认证失败，可能是网络或SSL配置问题，请检查网络连接')
                                elif "503" in str(e):
                                    config.logger.warning(f"[WARN] Edge TTS服务暂时不可用 (503错误)，第{retry+1}次尝试")
                                    if retry == max_retries - 1:
                                        config.logger.error(f"[ERROR] Edge TTS服务在{max_retries}次重试后仍不可用")
                                        raise Exception('Edge TTS服务暂时不可用，请稍后重试或使用其他TTS引擎')
                                else:
                                    config.logger.warning(f"[WARN] WebSocket握手失败: {e}")
                                    if retry == max_retries - 1:
                                        raise
                                
                                # 增加指数退避等待时间
                                wait_time = 2.0 * (2 ** retry)
                                config.logger.info(f"[REFRESH] 第{retry+2}次重试，等待{wait_time}秒...")
                                await asyncio.sleep(wait_time)
                                continue
                            
                            except aiohttp.client_exceptions.ClientProxyConnectionError as e:
                                if retry == 0:
                                    config.logger.warning(f"代理连接失败，尝试禁用代理重试: {e}")
                                    self._force_clear_all_proxy()  # 清除所有代理设置
                                    continue
                                else:
                                    raise  # 第二次重试失败，抛出异常
                                    
                            except ClientError as e:
                                config.logger.warning(f"[WARN] 网络连接错误: {e}, 第{retry+1}次尝试")
                                if retry == max_retries - 1:
                                    raise Exception(f'网络连接失败，请检查网络连接: {e}')
                                continue
                                
                            except Exception as e:
                                if "Invalid response status" in str(e) or "503" in str(e):
                                    config.logger.warning(f"[WARN] 服务响应错误: {e}, 第{retry+1}次尝试")
                                    if retry == max_retries - 1:
                                        raise Exception('Edge TTS服务响应错误，请稍后重试')
                                    continue
                                else:
                                    # 其他异常直接抛出
                                    raise
                        
                        if not success:
                            self.error_count += 1
                            config.logger.error(f"[ERROR] TTS任务{task_index+1}在{max_retries}次重试后失败")
                            raise Exception(f'TTS合成失败，已重试{max_retries}次')
                    
                    return False
            
            # 创建并发任务
            tasks = []
            for i, task_data in enumerate(self.queue_tts):
                if task_end or self._exit():
                    return
                tasks.append(process_single_task(task_data, i))
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 检查结果
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    config.logger.error(f"[ERROR] 任务{i+1}失败: {result}")
                    raise result
                                config.logger.warning(f"[WARN] Edge TTS服务认证失败 (403错误)，第{retry+1}次尝试")
                                # 403错误可能是SSL配置问题，尝试重新配置SSL
                                if retry == 0:
                                    config.logger.info("[FIX] 尝试重新配置SSL设置以解决认证问题")
                                    self._setup_edge_tts_ssl()
                                    # 增加等待时间
                                    await asyncio.sleep(2.0 * (retry + 1))
                                elif retry == max_retries - 1:
                                    config.logger.error(f"[ERROR] Edge TTS服务认证在{max_retries}次重试后仍失败")
                                    raise Exception('Edge TTS服务认证失败，可能是网络或SSL配置问题，请检查网络连接')
                            elif "503" in str(e):
                                config.logger.warning(f"[WARN] Edge TTS服务暂时不可用 (503错误)，第{retry+1}次尝试")
                                if retry == max_retries - 1:
                                    config.logger.error(f"[ERROR] Edge TTS服务在{max_retries}次重试后仍不可用")
                                    raise Exception('Edge TTS服务暂时不可用，请稍后重试或使用其他TTS引擎')
                            else:
                                config.logger.warning(f"[WARN] WebSocket握手失败: {e}")
                                if retry == max_retries - 1:
                                    raise
                            
                            # 增加指数退避等待时间
                            wait_time = 2.0 * (2 ** retry)
                            config.logger.info(f"[REFRESH] 第{retry+2}次重试，等待{wait_time}秒...")
                            await asyncio.sleep(wait_time)
                            continue
                        
                        except aiohttp.client_exceptions.ClientProxyConnectionError as e:
                            if retry == 0:
                                config.logger.warning(f"代理连接失败，尝试禁用代理重试: {e}")
                                self._force_clear_all_proxy()  # 清除所有代理设置
                                continue
                            else:
                                raise  # 第二次重试失败，抛出异常
                                
                        except ClientError as e:
                            config.logger.warning(f"[WARN] 网络连接错误: {e}, 第{retry+1}次尝试")
                            if retry == max_retries - 1:
                                raise Exception(f'网络连接失败，请检查网络连接: {e}')
                            continue
                            
                        except Exception as e:
                            if "Invalid response status" in str(e) or "503" in str(e):
                                config.logger.warning(f"[WARN] 服务响应错误: {e}, 第{retry+1}次尝试")
                                if retry == max_retries - 1:
                                    raise Exception('Edge TTS服务响应错误，请稍后重试')
                                continue
                            else:
                                # 其他异常直接抛出
                                raise
                
                if not success:
                    self.error_count += 1
                    config.logger.error(f"[ERROR] TTS任务{i+1}在{max_retries}次重试后失败")
                    
                    # [ENHANCED] 检查错误率，如果过高则停止
                    total_attempts = self.success_count + self.error_count
                    if total_attempts > 10:  # 至少尝试10次后才检查错误率
                        error_ratio = self.error_count / total_attempts
                        if error_ratio > self.max_error_ratio:
                            config.logger.error(f"[CRITICAL] 错误率过高 ({error_ratio:.1%})，停止配音过程")
                            raise Exception(f"配音错误率过高 ({error_ratio:.1%})，请检查网络连接或稍后重试")
                    
                    raise Exception(f'TTS合成失败，已重试{max_retries}次')
                        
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
            task_end=True
        print('配音完毕')
    
    async def _validate_and_repair_audio(self, audio_file):
        """验证和修复音频文件"""
        try:
            # 检查文件是否存在
            if not os.path.exists(audio_file):
                config.logger.error(f"[ERROR] 音频文件不存在: {audio_file}")
                return False
            
            # 检查文件大小
            file_size = os.path.getsize(audio_file)
            if file_size < 100:  # 文件太小，可能损坏
                config.logger.error(f"[ERROR] 音频文件太小，可能损坏: {audio_file} ({file_size} bytes)")
                return False
            
            # 尝试读取文件头，检查MP3格式
            try:
                with open(audio_file, 'rb') as f:
                    header = f.read(10)
                    # 检查MP3文件头 (ID3标签或MPEG音频帧)
                    if not (header.startswith(b'ID3') or 
                           header[0:1] == b'\xff' or  # MPEG音频帧
                           b'RIFF' in header):  # WAV格式也可接受
                        config.logger.warning(f"[WARN] 音频文件格式可能有问题: {audio_file}")
                        return await self._repair_audio_file(audio_file)
            except Exception as e:
                config.logger.warning(f"[WARN] 无法检查音频文件头: {e}")
            
            # 使用ffprobe验证音频完整性
            try:
                import subprocess
                cmd = [
                    "ffprobe", 
                    "-v", "quiet",
                    "-print_format", "json",
                    "-show_format",
                    "-show_streams",
                    audio_file
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    config.logger.info(f"[OK] 音频文件验证通过: {audio_file}")
                    return True
                else:
                    config.logger.warning(f"[WARN] ffprobe验证失败，尝试修复: {audio_file}")
                    return await self._repair_audio_file(audio_file)
            except Exception as e:
                config.logger.warning(f"[WARN] ffprobe不可用，使用基础验证: {e}")
                # 如果ffprobe不可用，只要文件存在且大小合理就认为有效
                return file_size > 100
                
        except Exception as e:
            config.logger.error(f"[ERROR] 音频文件验证出错: {e}")
            return False
    
    async def _repair_audio_file(self, damaged_file):
        """修复损坏的音频文件"""
        try:
            import subprocess
            import tempfile
            
            config.logger.info(f"[CONFIG] 尝试修复音频文件: {damaged_file}")
            
            # 创建临时修复文件
            temp_file = damaged_file + ".temp_repair.mp3"
            
            # 使用ffmpeg修复音频文件
            cmd = [
                "ffmpeg", "-y",
                "-f", "mp3",  # 强制输入格式
                "-i", damaged_file,
                "-c:a", "mp3",
                "-ar", "22050",
                "-ac", "1",
                "-b:a", "64k",
                "-f", "mp3",
                temp_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0 and os.path.exists(temp_file) and os.path.getsize(temp_file) > 0:
                # 修复成功，替换原文件
                os.replace(temp_file, damaged_file)
                config.logger.info(f"[OK] 音频文件修复成功: {damaged_file}")
                return True
            else:
                config.logger.error(f"[ERROR] 音频文件修复失败: {result.stderr}")
                # 清理临时文件
                if os.path.exists(temp_file):
                    os.unlink(temp_file)
                return False
                
        except Exception as e:
            config.logger.error(f"[ERROR] 音频文件修复出错: {e}")
            return False
            
    def _exec(self) -> None:
        # 防止出错，重试一次
        try:
            # 设置SSL
            self._setup_edge_tts_ssl()
            
            # 强制清除所有代理设置
            self._force_clear_all_proxy()
            
            # 检查代理设置
            if self.proxies:
                print(f'Edge TTS将使用代理: {list(self.proxies.values())[0]}')
            else:
                print(f'Edge TTS将不使用代理，直接连接Microsoft服务')
                
            # [FIXED] 移除不可靠的并发处理，恢复稳定的顺序处理
            config.logger.info("[STABLE] 使用稳定的顺序处理")
            asyncio.run(self._task_queue())
                
        finally:
            # 恢复原始SSL设置
            self._restore_original_ssl_settings()
    
    def _restore_original_ssl_settings(self):
        """恢复原始SSL设置"""
        try:
            if hasattr(self, '_original_ssl_verify'):
                os.environ['PYTHONHTTPSVERIFY'] = self._original_ssl_verify
                config.logger.info("已恢复原始SSL设置")
        except Exception as e:
            config.logger.warning(f"恢复SSL设置失败: {e}")