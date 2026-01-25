#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化版本的Edge TTS实现
- 支持并发处理（并发数=5）
- 减少日志输出
- 优化处理速度
- 改进错误处理和服务状态检测
"""

import os
import time
import asyncio
import aiohttp
import re
from pathlib import Path
from websockets.exceptions import WebSocketException
from aiohttp.client_exceptions import ClientError, WSServerHandshakeError
from videotrans.tts._base import BaseTTS
from videotrans.configure import config
from videotrans.util import tools
from videotrans.tts.edge_voice_manager import edge_voice_manager

try:
    import edge_tts
    from edge_tts import Communicate
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

def remove_excessive_silence(audio_file: str) -> str:
    """移除开头过长静音；保留结尾静音以用于字幕间隔"""
    try:
        # 为 pydub/ffmpeg 设置稳定的临时目录，避免被任务清理
        try:
            import tempfile
            temp_root = Path(config.TEMP_DIR) / 'pydub_tmp'
            temp_root.mkdir(parents=True, exist_ok=True)
            os.environ['TMPDIR'] = str(temp_root)
            os.environ['TEMP'] = str(temp_root)
            os.environ['TMP'] = str(temp_root)
            tempfile.tempdir = str(temp_root)
        except Exception:
            pass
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
        
        # 不裁剪结尾静音：保留尾部自然停顿，供字幕间隔对齐
        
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

def is_edge_tts_service_unavailable(error_msg: str) -> bool:
    """
    检测 Edge TTS 服务是否不可用
    基于错误信息判断服务状态
    """
    error_msg_lower = error_msg.lower()
    
    # 检测服务不可用的关键词
    unavailable_keywords = [
        "our services aren't available right now",
        "we're working to restore all services",
        "please check back soon",
        "service unavailable",
        "maintenance",
        "temporarily unavailable"
    ]
    
    # 检测网络连接问题（403 是最常见的失效标志）
    network_keywords = [
        "403",  # 最常见的 Edge TTS 失效错误
        "503", 
        "invalid response status",
        "wsserverhandshakeerror",
        "connection refused",
        "timeout"
    ]
    
    # 如果包含服务不可用关键词，直接返回True
    for keyword in unavailable_keywords:
        if keyword in error_msg_lower:
            return True
    
    # 如果包含 403 错误，直接返回 True（Edge TTS 最常见的失效标志）
    if "403" in error_msg_lower:
        return True
    
    # 如果包含其他网络问题关键词，可能是服务不可用
    network_error_count = sum(1 for keyword in network_keywords if keyword in error_msg_lower)
    if network_error_count >= 2:  # 多个网络错误同时出现
        return True
    
    return False

class OptimizedEdgeTTS(BaseTTS):
    """优化版本的Edge TTS实现"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 仅控制并发；不再重试
        self.max_concurrent = 3
        self.max_retries = 1
        self.base_delay = 0.0
        self.error_count = 0
        self.success_count = 0
        self.max_error_ratio = 0.3  # 最大错误率30%
        # 强制清除所有代理设置
        self._force_clear_all_proxy()
    
    async def _http_fallback_synthesize(self, text: str, voice: str, rate: str, volume: str, pitch: str, output_file: str) -> bool:
        """当 edge-tts WebSocket 403 时，走 HTTPS 直连备用端点。"""
        endpoints = [
            "https://speech.platform.bing.com/consumer/speech/synthesize/realtimestreaming/edge/v1",
            "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1",
            "https://speech.platform.bing.com/consumer/speech/synthesize/edge/v1",
        ]
        headers_base = {
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "Origin": "https://speech.microsoft.com",
            "Referer": "https://speech.microsoft.com/",
            "Accept": "*/*",
        }
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
          <voice name="{voice}">
            <prosody rate="{rate}" volume="{volume}" pitch="{pitch}">{tools.cleartext(text)}</prosody>
          </voice>
        </speak>
        """.strip()
        timeout = aiohttp.ClientTimeout(total=45, connect=15, sock_read=30)
        for url in endpoints:
            try:
                async with aiohttp.ClientSession(timeout=timeout, trust_env=False) as session:
                    async with session.post(url, data=ssml.encode('utf-8'), headers=headers_base) as resp:
                        if resp.status == 200:
                            data = await resp.read()
                            if data and len(data) > 100:
                                Path(output_file).parent.mkdir(parents=True, exist_ok=True)
                                with open(output_file, 'wb') as f:
                                    f.write(data)
                                return True
                        else:
                            _ = await resp.text()
            except Exception:
                continue
        return False

    def _force_clear_all_proxy(self):
        """强制清除所有代理设置"""
        try:
            os.environ.pop('HTTP_PROXY', None)
            os.environ.pop('HTTPS_PROXY', None)
            os.environ.pop('http_proxy', None)
            os.environ.pop('https_proxy', None)
            os.environ.pop('ALL_PROXY', None)
            os.environ.pop('all_proxy', None)
            # 明确声明不走任何代理（防止 aiohttp 继承系统代理）
            os.environ['NO_PROXY'] = '*'
            os.environ['no_proxy'] = '*'
        except:
            pass
    
    async def _process_single_task(self, task_data, task_index, total_length, semaphore):
        """处理单个TTS任务"""
        async with semaphore:  # 限制并发数
            if self._exit():
                return False
            
            if self.inst and self.inst.precent < 80:
                self.inst.precent += 0.05
            
            # 只保留关键进度信息
            if task_index % 5 == 0 or task_index == total_length - 1:  # 每5个任务显示一次进度
                self._signal(text=f'{config.transobj["kaishipeiyin"]} [{task_index+1}/{total_length}]')
            
            original_role = task_data['role']
            
            # 智能角色替换逻辑
            actual_role = original_role
            actual_rate = self.rate
            actual_volume = self.volume
            actual_pitch = self.pitch
            
            # 检查角色是否可用，如果不可用则进行智能替换
            if not edge_voice_manager.is_voice_available(original_role):
                replacement_role, adjustment_params = edge_voice_manager.find_replacement_voice(original_role)
                
                if replacement_role != original_role:
                    actual_role = replacement_role
                    actual_pitch = adjustment_params['pitch']
                    actual_volume = adjustment_params['volume']
                    actual_rate = adjustment_params['rate']
            
            # 使用Edge TTS
            if EDGE_TTS_AVAILABLE:
                try:
                    # 每句开始前，强制清除所有代理
                    self._force_clear_all_proxy()
                    communicate = Communicate(
                        task_data['text'],
                        voice=actual_role,
                        rate=actual_rate, 
                        volume=actual_volume,
                        proxy=None,
                        pitch=actual_pitch)
                    # 保存前确保父目录存在（批量模式下每任务独立子目录）
                    Path(task_data['filename']).parent.mkdir(parents=True, exist_ok=True)
                    await communicate.save(task_data['filename'])
                    
                    if os.path.exists(task_data['filename']) and os.path.getsize(task_data['filename']) > 100:
                        remove_excessive_silence(task_data['filename'])
                        self.success_count += 1
                        return True
                    else:
                        raise Exception('Edge TTS未生成音频或文件为空')
                except Exception as e:
                    raise
            
            return False
    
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
            
            # 设置并发控制
            semaphore = asyncio.Semaphore(self.max_concurrent)
            
            # 确保不使用代理
            self._force_clear_all_proxy()
            
            # 创建并发任务
            tasks = []
            for i, task_data in enumerate(self.queue_tts):
                if task_end or self._exit():
                    return
                task = self._process_single_task(task_data, i, length, semaphore)
                tasks.append(task)
            
            # 等待所有任务完成
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 检查结果
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    config.logger.error(f"[ERROR] 任务{i+1}失败: {result}")
                    raise result
                        
        except Exception as e:
            error_msg = str(e)
            config.logger.exception(e, exc_info=True)
            
            # 检测服务是否不可用
            if is_edge_tts_service_unavailable(error_msg):
                config.logger.error("🚫 Edge TTS服务暂时不可用")
                config.logger.info("🔧 启动自动修复程序...")
                
                try:
                    # 尝试使用带进度条的自动修复
                    from videotrans.util.update_progress_dialog import show_update_progress_dialog
                    
                    config.logger.info("📊 显示更新进度对话框...")
                    fix_success, fix_message = show_update_progress_dialog()
                    
                    if fix_success:
                        config.logger.info(f"✅ Edge TTS 自动修复成功: {fix_message}")
                        config.logger.info("🔄 请重新启动程序以应用更新")
                        raise Exception(f'Edge TTS 已自动修复完成\n\n{fix_message}\n\n⚠️ 请重新启动程序以应用更新')
                    else:
                        config.logger.error(f"❌ Edge TTS 自动修复失败: {fix_message}")
                        config.logger.error("💡 建议：")
                        config.logger.error("   1. 手动运行：一键更新EdgeTTS到最新版本.bat")
                        config.logger.error("   2. 或切换到其他TTS服务（如Google TTS）")
                        raise Exception(f'Edge TTS服务不可用且自动修复失败\n\n{fix_message}\n\n💡 请手动运行修复脚本或切换TTS服务')
                
                except ImportError as ie:
                    config.logger.warning(f"⚠️ 无法加载图形界面: {ie}")
                    config.logger.info("🔧 尝试命令行模式修复...")
                    
                    try:
                        # 降级到命令行模式
                        from videotrans.util.auto_dependency_updater import auto_fix_dependencies
                        
                        fix_success, fix_message = auto_fix_dependencies()
                        
                        if fix_success:
                            config.logger.info(f"✅ Edge TTS 自动修复成功: {fix_message}")
                            config.logger.info("🔄 请重新启动程序以应用更新")
                            raise Exception(f'Edge TTS 已自动修复完成\n\n{fix_message}\n\n⚠️ 请重新启动程序以应用更新')
                        else:
                            config.logger.error(f"❌ Edge TTS 自动修复失败: {fix_message}")
                            raise Exception(f'Edge TTS服务不可用且自动修复失败\n\n{fix_message}')
                    
                    except ImportError:
                        config.logger.error("⚠️ 自动修复模块不可用")
                        config.logger.error("💡 建议：")
                        config.logger.error("   1. 手动运行：一键更新EdgeTTS到最新版本.bat")
                        config.logger.error("   2. 切换到其他TTS服务（如Google TTS）")
                        config.logger.error("   3. 检查网络连接是否正常")
                        raise Exception('Edge TTS服务暂时不可用，请手动更新或切换到其他TTS服务')
            
            # 检测限流问题
            if "可能被edge限流" in error_msg or "Invalid response status" in error_msg or "503" in error_msg:
                config.logger.error("🚫 检测到Edge TTS限流，建议等待10-30分钟后重试")
                raise Exception('Edge TTS服务限流，请稍后重试')
            
            # 其他错误
            raise
        finally:
            task_end = True
    
    def _exec(self) -> None:
        """执行TTS处理"""
        try:
            # 确保有任务需要处理
            if not self.queue_tts or len(self.queue_tts) == 0:
                config.logger.warning("没有TTS任务需要处理")
                return
            
            # 格式化参数
            self._fomat_vrp()
            # 调试当前代理环境，确保已清空
            try:
                proxy_state = {
                    'HTTP_PROXY': os.environ.get('HTTP_PROXY'),
                    'HTTPS_PROXY': os.environ.get('HTTPS_PROXY'),
                    'http_proxy': os.environ.get('http_proxy'),
                    'https_proxy': os.environ.get('https_proxy'),
                    'ALL_PROXY': os.environ.get('ALL_PROXY'),
                    'all_proxy': os.environ.get('all_proxy'),
                    'NO_PROXY': os.environ.get('NO_PROXY'),
                    'no_proxy': os.environ.get('no_proxy'),
                }
                config.logger.info(f"[EDGE_ENV] 代理环境: {proxy_state}")
            except Exception:
                pass
            
            # 执行异步任务
            asyncio.run(self._task_queue())
        except Exception as e:
            config.logger.error(f"TTS处理失败: {e}")
            raise 