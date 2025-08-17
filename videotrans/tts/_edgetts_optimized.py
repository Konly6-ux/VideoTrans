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
    
    # 检测网络连接问题
    network_keywords = [
        "403",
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
    
    # 如果包含网络问题关键词，可能是服务不可用
    network_error_count = sum(1 for keyword in network_keywords if keyword in error_msg_lower)
    if network_error_count >= 2:  # 多个网络错误同时出现
        return True
    
    return False

class OptimizedEdgeTTS(BaseTTS):
    """优化版本的Edge TTS实现"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_concurrent = 13  # 恢复为13
        self.max_retries = 2
        self.base_delay = 0.5
        self.error_count = 0
        self.success_count = 0
        self.max_error_ratio = 0.3  # 最大错误率30%
        # 强制清除所有代理设置
        self._force_clear_all_proxy()
    
    def _force_clear_all_proxy(self):
        """强制清除所有代理设置"""
        try:
            os.environ.pop('HTTP_PROXY', None)
            os.environ.pop('HTTPS_PROXY', None)
            os.environ.pop('http_proxy', None)
            os.environ.pop('https_proxy', None)
            os.environ.pop('ALL_PROXY', None)
            os.environ.pop('all_proxy', None)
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
                success = False
                
                for retry in range(self.max_retries):
                    try:
                        # 如果是重试，增加延时
                        if retry > 0:
                            delay = self.base_delay * (2 ** retry)
                            await asyncio.sleep(delay)
                        
                        communicate = Communicate(
                            task_data['text'],
                            voice=actual_role,
                            rate=actual_rate, 
                            volume=actual_volume,
                            proxy=None,  # 强制不使用代理
                            pitch=actual_pitch)
                        await communicate.save(task_data['filename'])
                        
                        # 验证文件
                        if os.path.exists(task_data['filename']) and os.path.getsize(task_data['filename']) > 100:
                            # 恢复静音裁剪
                            remove_excessive_silence(task_data['filename'])
                            
                            success = True
                            self.success_count += 1
                            return True
                        else:
                            continue
                    
                    except WSServerHandshakeError as e:
                        error_msg = str(e)
                        config.logger.warning(f"[WARN] Edge TTS连接错误: {error_msg}")
                        
                        # 检测服务是否不可用
                        if is_edge_tts_service_unavailable(error_msg):
                            if retry == self.max_retries - 1:
                                raise Exception('Edge TTS服务暂时不可用，请稍后重试或切换到其他TTS服务')
                            else:
                                # 服务不可用时增加更长的等待时间
                                wait_time = 5.0 * (2 ** retry)
                                await asyncio.sleep(wait_time)
                                continue
                        
                        # 其他网络错误
                        if "403" in error_msg or "Invalid response status" in error_msg:
                            if retry == self.max_retries - 1:
                                raise Exception('Edge TTS服务认证失败，请检查网络连接')
                        elif "503" in error_msg:
                            if retry == self.max_retries - 1:
                                raise Exception('Edge TTS服务暂时不可用，请稍后重试')
                        else:
                            if retry == self.max_retries - 1:
                                raise Exception(f'Edge TTS连接失败: {error_msg}')
                        
                        wait_time = 2.0 * (2 ** retry)
                        await asyncio.sleep(wait_time)
                        continue
                    
                    except aiohttp.client.exceptions.ClientProxyConnectionError as e:
                        if retry == 0:
                            self._force_clear_all_proxy()
                            continue
                        else:
                            raise
                    
                    except ClientError as e:
                        if retry == self.max_retries - 1:
                            raise Exception(f'网络连接失败: {e}')
                        continue
                    
                    except Exception as e:
                        error_msg = str(e)
                        config.logger.warning(f"[WARN] Edge TTS处理异常: {error_msg}")
                        
                        # 检测服务是否不可用
                        if is_edge_tts_service_unavailable(error_msg):
                            if retry == self.max_retries - 1:
                                raise Exception('Edge TTS服务暂时不可用，请稍后重试或切换到其他TTS服务')
                            else:
                                wait_time = 5.0 * (2 ** retry)
                                await asyncio.sleep(wait_time)
                                continue
                        
                        # 其他错误处理
                        if "Invalid response status" in error_msg or "503" in error_msg:
                            if retry == self.max_retries - 1:
                                raise Exception('Edge TTS服务响应错误，请稍后重试')
                            continue
                        else:
                            if retry == self.max_retries - 1:
                                raise Exception(f'Edge TTS处理失败: {error_msg}')
                            continue
                
                if not success:
                    self.error_count += 1
                    raise Exception(f'TTS合成失败，已重试{self.max_retries}次')
            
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
                config.logger.error("🚫 Edge TTS服务暂时不可用，建议：")
                config.logger.error("   1. 等待10-30分钟后重试")
                config.logger.error("   2. 切换到其他TTS服务（如Azure TTS、Google TTS等）")
                config.logger.error("   3. 检查网络连接是否正常")
                raise Exception('Edge TTS服务暂时不可用，请稍后重试或切换到其他TTS服务')
            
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
            
            # 执行异步任务
            asyncio.run(self._task_queue())
        except Exception as e:
            config.logger.error(f"TTS处理失败: {e}")
            raise 