import asyncio
import threading
import time
from pathlib import Path
import os
import aiohttp
from aiohttp import ClientError, WSServerHandshakeError
from edge_tts import Communicate
from edge_tts.exceptions import NoAudioReceived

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
                
                # [HOT] 字幕模式检查：如果禁用配音间隔，调整TTS参数
                disable_voice_interval = getattr(config, 'disable_voice_interval', False)
                
                # 字幕模式下使用更紧凑的语音风格
                if disable_voice_interval:
                    # 字幕模式：使用紧凑语音风格，减少停顿
                    tts_rate = self.rate
                    tts_style = 'calm'  # 平缓风格，减少自然停顿
                    config.logger.info(f"[AIM] 字幕模式TTS: 紧凑语音风格，减少停顿")
                else:
                    # 普通模式：使用正常参数
                    tts_rate = self.rate
                    tts_style = 'calm'
                
                # [HOT] 增强的重试机制：处理限流和连接问题
                max_retries = 3
                base_delay = 2.0  # 基础延时（秒）
                success = False
                
                for retry in range(max_retries):
                    try:
                        # 如果是重试，增加延时
                        if retry > 0:
                            delay = base_delay * (2 ** retry)  # 指数退避
                            config.logger.info(f"[REFRESH] 第{retry+1}次重试，等待{delay:.1f}秒...")
                            await asyncio.sleep(delay)
                        
                        # [CONFIG] 直接使用用户选择的角色，不进行替换
                        original_role = it['role']
                        config.logger.info(f"[DRAMA] 使用用户选择的角色: {original_role}")
                        
                        communicate = Communicate(
                            it['text'],
                            voice=original_role,
                            rate=tts_rate, 
                            volume=self.volume,
                            proxy=None,  # 强制不使用代理
                            pitch=self.pitch)
                        await communicate.save(it['filename'])
                        
                        # [CONFIG] 验证和修复音频文件
                        if await self._validate_and_repair_audio(it['filename']):
                            # [HOT] 立即处理静音问题
                            processed_file = remove_excessive_silence(it['filename'])
                            if processed_file:
                                config.logger.info(f"[OK] TTS音频静音处理完成: {it['filename']}")
                            else:
                                config.logger.warning(f"[WARN] TTS音频静音处理失败，使用原文件: {it['filename']}")
                            
                            success = True
                            break  # 成功则跳出重试循环
                        else:
                            config.logger.warning(f"[WARN] 音频文件验证失败，将重试: {it['filename']}")
                            continue
                        
                    except WSServerHandshakeError as e:
                        if "503" in str(e) or "Invalid response status" in str(e):
                            config.logger.warning(f"[WARN] Edge TTS服务暂时不可用 (503错误)，第{retry+1}次尝试")
                            if retry == max_retries - 1:
                                config.logger.error(f"[ERROR] Edge TTS服务在{max_retries}次重试后仍不可用")
                                raise Exception('Edge TTS服务暂时不可用，请稍后重试或使用其他TTS引擎')
                        else:
                            config.logger.warning(f"[WARN] WebSocket握手失败: {e}")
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
                    config.logger.error(f"[ERROR] TTS任务{i+1}在{max_retries}次重试后失败")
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
        