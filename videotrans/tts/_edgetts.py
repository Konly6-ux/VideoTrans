import asyncio
from pathlib import Path

import aiohttp
from edge_tts import Communicate
from edge_tts.exceptions import NoAudioReceived

from videotrans.configure import config
from videotrans.tts._base import BaseTTS
from typing import List, Dict, Any, Optional
import os


# --- 常量定义 ---
# 最大并发数，根据用户反馈，13是最稳定的并发数
MAX_CONCURRENT_TASKS = 13
# 单个任务的最大重试次数
RETRY_NUMS = 3
# 重试前的等待时间（秒）
RETRY_DELAY = 5


def clear_all_proxy_env():
    """强制清除所有代理环境变量"""
    proxy_vars = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'ALL_PROXY',
        'http_proxy', 'https_proxy', 'no_proxy', 'all_proxy'
    ]
    
    cleared_count = 0
    for var in proxy_vars:
        if var in os.environ:
            del os.environ[var]
            cleared_count += 1
    
    if cleared_count > 0:
        config.logger.info(f"Edge TTS: 强制清除了 {cleared_count} 个代理环境变量")
    
    return cleared_count


class EdgeTTS(BaseTTS):
    def __init__(self, queue_tts: List[dict] = None, language=None, inst=None, uuid=None, play=False, is_test=False):
        # 强制清除所有代理环境变量
        clear_all_proxy_env()
        
        super().__init__(queue_tts=queue_tts, language=language, inst=inst, uuid=uuid, play=play, is_test=is_test)
        
        # 彻底禁用代理，强制使用直接连接
        self.proxies = None
        config.logger.info("Edge TTS: 已禁用所有代理，使用直接连接")

    @classmethod
    async def get_available_voices(cls) -> Dict[str, List[str]]:
        """
        动态获取Edge TTS可用的语音列表
        使用新版本的API，不使用代理
        """
        try:
            # 强制清除代理环境变量
            clear_all_proxy_env()
            
            # 直接使用edge_tts模块的list_voices函数，不使用代理
            import edge_tts
            voices = await edge_tts.list_voices()
            config.logger.info(f"成功获取到 {len(voices)} 个Edge TTS语音")
            
            # 按语言分组
            voice_groups = {}
            for voice in voices:
                locale = voice.get('Locale', '')
                short_name = voice.get('ShortName', '')
                friendly_name = voice.get('FriendlyName', '')
                
                if locale and short_name:
                    # 提取语言代码
                    lang_code = locale.split('-')[0].lower()
                    
                    # 映射语言代码到中文名称
                    lang_map = {
                        'zh': '中文',
                        'en': '英语',
                        'ja': '日语',
                        'ko': '韩语',
                        'fr': '法语',
                        'de': '德语',
                        'es': '西班牙语',
                        'it': '意大利语',
                        'ru': '俄语',
                        'pt': '葡萄牙语',
                        'ar': '阿拉伯语'
                    }
                    
                    lang_name = lang_map.get(lang_code, locale)
                    
                    if lang_name not in voice_groups:
                        voice_groups[lang_name] = []
                    
                    voice_groups[lang_name].append(short_name)
            
            # 对每个语言组内的语音进行排序
            for lang_name in voice_groups:
                voice_groups[lang_name].sort()
            
            config.logger.info(f"语音分组完成: {list(voice_groups.keys())}")
            return voice_groups
            
        except Exception as e:
            config.logger.error(f"获取Edge TTS语音列表失败: {e}")
            # 如果动态获取失败，返回硬编码的备用列表
            return cls._get_fallback_voices()
    
    @classmethod
    def _get_fallback_voices(cls) -> Dict[str, List[str]]:
        """
        获取备用的硬编码语音列表
        当动态获取失败时使用
        """
        return {
            "中文": [
                "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural", 
                "zh-CN-YunjianNeural", "zh-CN-YunxiaNeural", "zh-CN-XiaoyiNeural",
                "zh-CN-XiaoyouNeural", "zh-CN-YunfengNeural", "zh-CN-XiaochenNeural",
                "zh-CN-YunzeNeural", "zh-CN-XiaomoNeural", "zh-CN-XiaoqiuNeural",
                "zh-CN-YunyeNeural", "zh-CN-XiaoruiNeural", "zh-CN-YunxiangNeural"
            ],
            "英语": [
                "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural", 
                "en-GB-SoniaNeural", "en-AU-NatashaNeural", "en-US-DavisNeural",
                "en-US-JaneNeural", "en-US-JasonNeural", "en-US-SarahNeural",
                "en-US-TonyNeural", "en-US-EmmaNeural", "en-US-RyanNeural",
                "en-US-AmyNeural", "en-US-BrandonNeural", "en-US-RachelNeural"
            ],
            "日语": [
                "ja-JP-NanamiNeural", "ja-JP-AoiNeural", "ja-JP-ShioriNeural",
                "ja-JP-MayukiNeural", "ja-JP-AyumiNeural", "ja-JP-HarukaNeural",
                "ja-JP-AyaNeural", "ja-JP-MaiNeural", "ja-JP-KeitaNeural",
                "ja-JP-NaokiNeural", "ja-JP-DaichiNeural", "ja-JP-IchiroNeural",
                "ja-JP-MasaruNeural"
            ],
            "韩语": [
                "ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural",
                "ko-KR-JiWonNeural", "ko-KR-GiJunNeural", "ko-KR-HyoMinNeural",
                "ko-KR-SeJunNeural", "ko-KR-EunKyungNeural", "ko-KR-JunNeural"
            ],
            "法语": [
                "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-CA-SylvieNeural",
                "fr-FR-ClaudeNeural", "fr-FR-IsabelleNeural", "fr-FR-PierreNeural",
                "fr-FR-MarieNeural", "fr-FR-JacquesNeural", "fr-FR-CelineNeural"
            ],
            "德语": [
                "de-DE-KatjaNeural", "de-DE-ConradNeural", "de-AT-IngridNeural",
                "de-DE-ThomasNeural", "de-DE-MonikaNeural", "de-DE-MarkusNeural",
                "de-DE-SaraNeural", "de-DE-FrankNeural", "de-DE-AnjaNeural"
            ],
            "西班牙语": [
                "es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-MX-DaliaNeural",
                "es-ES-DiegoNeural", "es-ES-PilarNeural", "es-ES-JavierNeural",
                "es-ES-LuzNeural", "es-ES-CarlosNeural", "es-ES-MariaNeural"
            ],
            "意大利语": [
                "it-IT-ElsaNeural", "it-IT-DiegoNeural", "it-IT-IsabellaNeural",
                "it-IT-GiuseppeNeural", "it-IT-FrancescaNeural", "it-IT-MarcoNeural",
                "it-IT-GiuliaNeural", "it-IT-AndreaNeural", "it-IT-ChiaraNeural"
            ],
            "俄语": [
                "ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural",
                "ru-RU-AlexanderNeural", "ru-RU-EkaterinaNeural", "ru-RU-IvanNeural",
                "ru-RU-AnnaNeural", "ru-RU-MikhailNeural", "ru-RU-OlgaNeural"
            ],
            "葡萄牙语": [
                "pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-PT-RaquelNeural",
                "pt-BR-JoseNeural", "pt-BR-MariaNeural", "pt-BR-CarlosNeural",
                "pt-BR-AnaNeural", "pt-BR-LuisNeural", "pt-BR-IsabelNeural"
            ],
            "阿拉伯语": [
                "ar-SA-ZariyahNeural", "ar-SA-HamedNeural", "ar-EG-SalmaNeural",
                "ar-SA-AhmedNeural", "ar-SA-FatimaNeural", "ar-SA-YusufNeural",
                "ar-SA-AishaNeural", "ar-SA-OmarNeural", "ar-SA-MariamNeural"
            ]
        }

    async def _create_audio_with_retry(self, item, index, total_tasks, semaphore):
        """
        为一个字幕条目创建音频，包含并发控制、延时和重试逻辑。
        不使用代理，直接连接
        """
        # 使用 aenter/aexit 语法来优雅地处理信号量
        async with semaphore:
            # 增加请求前的延时，防止请求过于频繁
            # 使用 await asyncio.sleep() 避免阻塞事件循环
            if self.wait_sec > 0:
                await asyncio.sleep(self.wait_sec)

            # 移除可能存在的说话人标签
            config.logger.info(f"[Edge-TTS]配音 [{index + 1}/{total_tasks}]: {self.rate=},{self.volume=},{self.pitch=}, {item['text']}")

            for attempt in range(RETRY_NUMS):
                try:
                    # 强制清除代理环境变量
                    clear_all_proxy_env()
                    
                    # 不使用代理，直接连接
                    communicate = Communicate(
                        item['text'],
                        voice=item['role'],
                        rate=self.rate,
                        volume=self.volume,
                        proxy=None,  # 强制不使用代理
                        pitch=self.pitch
                    )
                    await communicate.save(item['filename']+".mp3")
                    self.convert_to_wav(item['filename']+".mp3", item['filename']+".wav")
                    # 更新文件名以匹配_base.py的验证逻辑
                    item['filename'] = item['filename']+".wav"

                    # 成功后，更新进度并立即返回
                    if self.inst:
                        # 基于完成比例的精确进度更新
                        # (index + 1) 表示当前是第几个任务
                        progress = ((index + 1) / total_tasks) * 80
                        if progress > self.inst.precent:
                            self.inst.precent = progress

                    self._signal(text=f'{config.transobj["kaishipeiyin"]} [{index + 1}/{total_tasks}]')
                    config.logger.info(f"[Edge-TTS]配音 [{index + 1}/{total_tasks}] 成功.")
                    return  # 成功，退出函数

                except (NoAudioReceived, aiohttp.ClientError) as e:
                    config.logger.warning(
                        f"[Edge-TTS]配音 [{index + 1}/{total_tasks}] 第 {attempt + 1}/{RETRY_NUMS} 次尝试失败: {e}. "
                        f"{RETRY_DELAY} 秒后重试..."
                    )
                    if attempt == RETRY_NUMS - 1:  # 最后一次尝试
                        config.logger.error(f"[Edge-TTS]配音 [{index + 1}/{total_tasks}] 在 {RETRY_NUMS} 次尝试后最终失败。")
                        self.error = str(e)
                        self._signal(text=f"{item.get('line','')} retry {attempt}: "+self.error)
                        # 标记任务失败，但不抛出异常
                        item['failed'] = True
                        item['error'] = str(e)
                        return
                    await asyncio.sleep(RETRY_DELAY)
                except Exception as e:
                    # 捕获其他未知异常
                    config.logger.exception(e, exc_info=True)
                    if attempt == RETRY_NUMS - 1:  # 最后一次尝试
                        self.error = str(e)
                        self._signal(text=f"{item.get('line','')} retry {attempt}: "+self.error)
                        # 标记任务失败，但不抛出异常
                        item['failed'] = True
                        item['error'] = str(e)
                        return
                    await asyncio.sleep(RETRY_DELAY)


    async def _task_queue(self):
        """
        创建并并发执行所有配音任务。
        """
        if not self.queue_tts:
            return

        total_tasks = len(self.queue_tts)
        # 创建一个信号量，限制同时运行的任务不超过 MAX_CONCURRENT_TASKS 个
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_TASKS)

        # 为队列中的每个项目创建一个异步任务
        tasks = [
            asyncio.create_task(
                self._create_audio_with_retry(item, i, total_tasks, semaphore)
            )
            for i, item in enumerate(self.queue_tts)
        ]

        # 并发运行所有任务，并等待它们全部完成
        # return_exceptions=True 表示即使有任务失败，gather也不会抛出异常
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            config.logger.info("所有配音任务已完成。")
            
            # 检查失败的任务
            failed_tasks = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    failed_tasks.append(i)
                    config.logger.error(f"任务 {i+1} 失败: {result}")
                elif hasattr(result, 'failed') and result.get('failed'):
                    failed_tasks.append(i)
                    config.logger.error(f"任务 {i+1} 失败: {result.get('error', 'Unknown error')}")
            
            if failed_tasks:
                config.logger.warning(f"有 {len(failed_tasks)} 个任务失败: {failed_tasks}")
                # 不抛出异常，让外部处理失败的任务
            else:
                config.logger.info("所有配音任务已成功完成。")
                
        except Exception as e:
            # 如果 gather 本身出错，取消所有任务
            for task in tasks:
                if not task.done():
                    task.cancel()
            config.logger.error(f"任务队列执行出错: {e}")
            raise e
        finally:
            print('配音完毕')


    # 执行入口，外部会调用该方法
    async def _exec(self) -> None:
        if self._exit():
            return
        await self._task_queue()


