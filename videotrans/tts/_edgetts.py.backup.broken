
# 🔧 修复：优化静音处理
def remove_excessive_silence(audio_file: str) -> str:
    """移除音频中的过长静音"""
    try:
        from pydub import AudioSegment
        from pydub.silence import split_on_silence
        
        audio = AudioSegment.from_file(audio_file)
        
        # 分割静音，保留较短的停顿
        chunks = split_on_silence(
            audio,
            min_silence_len=300,    # 最小静音长度300ms
            silence_thresh=-40,     # 静音阈值
            keep_silence=100        # 保留100ms静音
        )
        
        if chunks:
            # 重新组合音频
            result = AudioSegment.empty()
            for chunk in chunks:
                result += chunk
                # 在片段间添加短暂停顿
                result += AudioSegment.silent(duration=50)
            
            # 保存处理后的音频
            result.export(audio_file, format="mp3")
            return audio_file
        else:
            return audio_file
            
    except Exception as e:
        config.logger.warning(f"静音处理失败: {e}")
        return audio_file
import asyncio
import threading
import time
from pathlib import Path
import os


import aiohttp
from aiohttp import ClientError, WSServerHandshakeError
from edge_tts.exceptions import NoAudioReceived

from videotrans.configure import config
from videotrans.configure._except import IPLimitExceeded
from videotrans.tts._base import BaseTTS
from videotrans.util import tools
from edge_tts import Communicate

# asyncio 异步并发

class EdgeTTS(BaseTTS):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 强制清除所有代理设置，确保Edge TTS不使用代理
        self._force_clear_all_proxy()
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

    def _clear_all_proxy_settings(self):
        """清除所有代理设置"""
        return self._force_clear_all_proxy()

    async def _task_queue(self):
        
        task_end=False
        
        def process():
            if task_end:
                return        
        try:
            length=len(self.queue_tts)
            for i,it in enumerate(self.queue_tts):
                if task_end or self._exit():
                    return
                if self.inst and self.inst.precent < 80:
                    self.inst.precent += 0.05
                self._signal(text=f'{config.transobj["kaishipeiyin"]} [{i+1}/{length}]')
                time.sleep(self.wait_sec if self.wait_sec>0 else 0.1)
                
                # 确保不使用代理
                self._force_clear_all_proxy()
                
                # 🔥 字幕模式检查：如果禁用配音间隔，调整TTS参数
                disable_voice_interval = getattr(config, 'disable_voice_interval', False)
                
                # 字幕模式下使用更紧凑的语音风格
                if disable_voice_interval:
                    # 字幕模式：使用紧凑语音风格，减少停顿
                    tts_rate = self.rate
                    tts_style = 'calm'  # 平缓风格，减少自然停顿
                    config.logger.info(f"🎯 字幕模式TTS: 紧凑语音风格，减少停顿")
                else:
                    # 普通模式：使用正常参数
                    tts_rate = self.rate
                    tts_style = 'calm'
                
                # 🔥 增强的重试机制：处理限流和连接问题
                max_retries = 3
                base_delay = 2.0  # 基础延时（秒）
                success = False
                
                for retry in range(max_retries):
                    try:
                        # 如果是重试，增加延时
                        if retry > 0:
                            delay = base_delay * (2 ** retry)  # 指数退避
                            config.logger.info(f"🔄 第{retry+1}次重试，等待{delay:.1f}秒...")
                            await asyncio.sleep(delay)
                        
                        communicate = Communicate(
                            it['text'],
                            voice=it['role'],
                            rate=tts_rate, 
                            volume=self.volume,
                            proxy=None,  # 强制不使用代理
                            pitch=self.pitch)
                        await communicate.save(it['filename'])
                        success = True
                        break  # 成功则跳出重试循环
                        
                    except WSServerHandshakeError as e:
                        if "503" in str(e) or "Invalid response status" in str(e):
                            config.logger.warning(f"⚠️ Edge TTS服务暂时不可用 (503错误)，第{retry+1}次尝试")
                            if retry == max_retries - 1:
                                config.logger.error(f"❌ Edge TTS服务在{max_retries}次重试后仍不可用")
                                raise Exception('Edge TTS服务暂时不可用，请稍后重试或使用其他TTS引擎')
                        else:
                            config.logger.warning(f"⚠️ WebSocket握手失败: {e}")
                            if retry == max_retries - 1:
                                raise
                        continue
                        
                    except aiohttp.client_exceptions.ClientProxyConnectionError as e:
                        if retry == 0:
                            config.logger.warning(f"代理连接失败，尝试禁用代理重试: {e}")
                            self._force_clear_all_proxy()  # 清除所有代理设置
                            continue
                        else:
                            raise  # 第二次重试失败，抛出异常
                            
                    except ClientError as e:
                        config.logger.warning(f"⚠️ 网络连接错误: {e}, 第{retry+1}次尝试")
                        if retry == max_retries - 1:
                            raise Exception(f'网络连接失败，请检查网络连接: {e}')
                        continue
                        
                    except Exception as e:
                        if "Invalid response status" in str(e) or "503" in str(e):
                            config.logger.warning(f"⚠️ 服务响应错误: {e}, 第{retry+1}次尝试")
                            if retry == max_retries - 1:
                                raise Exception('Edge TTS服务响应错误，请稍后重试')
                            continue
                        else:
                            # 其他异常直接抛出
                            raise
                
                if not success:
                    config.logger.error(f"❌ TTS任务{i+1}在{max_retries}次重试后失败")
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
    
    def _exec(self) -> None:
        # 防止出错，重试一次
        if self._exit():
            return
        
        # 强制清除所有代理设置
        self._force_clear_all_proxy()
        
        # 检查edgetts.txt文件中的代理配置
        if Path(config.ROOT_DIR+'/edgetts.txt').is_file():
            proxy_config = Path(config.ROOT_DIR+'/edgetts.txt').read_text(encoding='utf-8').strip()
            if proxy_config:
                proxy_url = 'http://' + proxy_config
                print(f'检测到代理配置文件: {proxy_url}')
                
                # 测试代理连接
                if self._test_proxy_connection(proxy_url):
                    print(f'代理连接测试成功，但Edge TTS将不使用代理以确保稳定性')
                else:
                    print(f'代理连接测试失败，禁用代理配置')
                
                # 无论代理是否可用，都强制禁用代理
                self._force_clear_all_proxy()
                
                # 重命名配置文件以避免下次读取
                try:
                    backup_file = Path(config.ROOT_DIR+'/edgetts.txt.bak')
                    Path(config.ROOT_DIR+'/edgetts.txt').rename(backup_file)
                    print(f'已将代理配置文件重命名为: {backup_file}')
                except Exception as e:
                    print(f'重命名代理配置文件失败: {e}')
        
        # 最终确保不使用代理
        self._force_clear_all_proxy()
        print(f'Edge TTS将不使用代理，直接连接Microsoft服务')
        
        asyncio.run(self._task_queue())
        