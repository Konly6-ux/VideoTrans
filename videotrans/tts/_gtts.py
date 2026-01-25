import copy
import os
import asyncio
from typing import Union, Dict, List, Optional
from pathlib import Path

import requests
from gtts import gTTS

from videotrans.configure import config
from videotrans.tts._base import BaseTTS
from videotrans.util import tools


def get_system_proxy() -> Optional[str]:
    """
    自动获取系统代理设置
    支持 Windows、macOS、Linux
    """
    proxy = None
    
    # 1. 首先检查环境变量
    for key in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
        proxy = os.environ.get(key)
        if proxy:
            config.logger.info(f"[PROXY] 从环境变量获取代理: {key}={proxy}")
            return proxy
    
    # 2. Windows: 从注册表获取
    if os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                              r'Software\Microsoft\Windows\CurrentVersion\Internet Settings') as key:
                proxy_enable, _ = winreg.QueryValueEx(key, 'ProxyEnable')
                if proxy_enable:
                    proxy_server, _ = winreg.QueryValueEx(key, 'ProxyServer')
                    if proxy_server:
                        # 处理格式：可能是 "host:port" 或 "http=host:port;https=host:port"
                        if '=' in proxy_server:
                            for part in proxy_server.split(';'):
                                if part.startswith('http=') or part.startswith('https='):
                                    proxy = part.split('=')[1]
                                    break
                        else:
                            proxy = proxy_server
                        
                        if proxy and not proxy.startswith('http'):
                            proxy = f"http://{proxy}"
                        
                        config.logger.info(f"[PROXY] 从 Windows 注册表获取代理: {proxy}")
                        return proxy
        except Exception as e:
            config.logger.debug(f"[PROXY] 读取 Windows 注册表失败: {e}")
    
    # 3. macOS: 从系统偏好设置获取
    elif os.name == 'posix' and hasattr(os, 'uname') and os.uname().sysname == 'Darwin':
        try:
            import subprocess
            result = subprocess.run(
                ['networksetup', '-getwebproxy', 'Wi-Fi'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                enabled = False
                server = None
                port = None
                for line in lines:
                    if 'Enabled:' in line and 'Yes' in line:
                        enabled = True
                    elif 'Server:' in line:
                        server = line.split(':')[1].strip()
                    elif 'Port:' in line:
                        port = line.split(':')[1].strip()
                
                if enabled and server and port:
                    proxy = f"http://{server}:{port}"
                    config.logger.info(f"[PROXY] 从 macOS 系统设置获取代理: {proxy}")
                    return proxy
        except Exception as e:
            config.logger.debug(f"[PROXY] 读取 macOS 代理设置失败: {e}")
    
    return None


def setup_proxy_for_google_tts() -> Optional[str]:
    """为 Google TTS 设置代理"""
    proxy = get_system_proxy()
    
    if proxy:
        os.environ['HTTP_PROXY'] = proxy
        os.environ['HTTPS_PROXY'] = proxy
        os.environ['http_proxy'] = proxy
        os.environ['https_proxy'] = proxy
        config.logger.info(f"[GOOGLE_TTS] 已自动设置代理: {proxy}")
        return proxy
    else:
        config.logger.warning("[GOOGLE_TTS] 未检测到系统代理，Google TTS 可能无法正常工作")
        return None


class GTTS(BaseTTS):
    """
    增强版 Google TTS 实现
    - 自动检测和使用系统代理
    - 与 Edge TTS 完全对齐的参数处理（语速、音量、音调）
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.copydata = copy.deepcopy(self.queue_tts)
        self.api_url = 'https://translate.google.com'
        
        # 自动获取并设置系统代理
        self.proxy = setup_proxy_for_google_tts()
        
        # 并发控制（与 Edge TTS 相同）
        self.max_concurrent = 5
        
        # 记录从 GUI 获取的参数（调试用）
        config.logger.info(f"[GOOGLE_TTS] 初始化参数: rate={self.rate}, volume={self.volume}, pitch={self.pitch}")

    def _exec(self):
        self._local_mul_thread()

    def _item_task(self, data_item: Union[Dict, List, None]):
        """处理单个TTS任务（与EdgeTTS完全相同的逻辑）"""
        if self._exit():
            return
        if not data_item or tools.vail_file(data_item['filename']):
            return
        try:
            text = data_item['text'].strip()
            if not text:
                return
            
            original_role = data_item.get('role', '')
            
            # 智能角色替换逻辑（与EdgeTTS完全相同）
            actual_role = original_role
            actual_rate = self.rate
            actual_volume = self.volume
            actual_pitch = self.pitch
            
            # 检查角色是否可用，如果不可用则进行智能替换
            try:
                from videotrans.tts.google_voice_manager import google_voice_manager
                if not google_voice_manager.is_voice_available(original_role):
                    replacement_role, adjustment_params = google_voice_manager.find_replacement_voice(original_role)
                    
                    if replacement_role != original_role:
                        actual_role = replacement_role
                        actual_pitch = adjustment_params['pitch']
                        actual_volume = adjustment_params['volume']
                        actual_rate = adjustment_params['rate']
            except Exception as e:
                config.logger.warning(f"[WARN] 角色替换逻辑失败: {e}")
            
            # gTTS 仅支持 ISO639-1 简码，不支持区域码
            # 角色可能是 "ja-JP-xxx"，统一映射为 "ja"
            lang_source = actual_role if (actual_role and actual_role != '自动') else (self.language or '')
            base = lang_source.split('-')[0].lower() if lang_source else ''
            if base in ['zh', 'zhcn', 'zh-cn']:
                base = 'zh-cn'
            if base in ['zhtw', 'zh-tw']:
                base = 'zh-tw'
            if not base:
                base = 'en'
            
            # 创建gTTS实例，传入代理设置
            response = gTTS(text, lang=base, lang_check=False)
            
            # 保存音频文件（使用与试听功能相同的方式）
            response.save(data_item['filename'])

            # 应用音调、音量、语速调整（与EdgeTTS完全相同的逻辑）
            # Edge TTS 使用 SSML prosody 标签：rate, volume, pitch
            # Google TTS 不支持这些参数，使用 FFmpeg 后处理实现相同效果
            try:
                rate_pct = 0.0
                vol_pct = 0.0
                pitch_hz = 0.0
                
                # 解析参数（与 Edge TTS SSML 格式完全一致）
                # 格式示例: "+20%", "-10%", "+0%", "+10Hz"
                if isinstance(actual_rate, str):
                    # 保留负号，只移除 % 和 +
                    rate_str = actual_rate.replace('%', '').strip()
                    if rate_str.startswith('+'):
                        rate_str = rate_str[1:]
                    if rate_str:
                        try:
                            rate_pct = float(rate_str)
                        except ValueError:
                            rate_pct = 0.0
                            
                if isinstance(actual_volume, str):
                    vol_str = actual_volume.replace('%', '').strip()
                    if vol_str.startswith('+'):
                        vol_str = vol_str[1:]
                    if vol_str:
                        try:
                            vol_pct = float(vol_str)
                        except ValueError:
                            vol_pct = 0.0
                            
                if isinstance(actual_pitch, str):
                    pitch_str = actual_pitch.lower().replace('hz', '').strip()
                    if pitch_str.startswith('+'):
                        pitch_str = pitch_str[1:]
                    if pitch_str:
                        try:
                            pitch_hz = float(pitch_str)
                        except ValueError:
                            pitch_hz = 0.0
                
                # 记录解析后的参数值（调试用）
                config.logger.info(f"[GOOGLE_TTS] 音频参数: rate_pct={rate_pct}%, vol_pct={vol_pct}%, pitch_hz={pitch_hz}Hz")

                filters = []
                
                # 1. 音调调整（与 Edge TTS pitch 对齐）
                # Edge TTS pitch 范围约 -50Hz 到 +50Hz
                if abs(pitch_hz) >= 1.0:
                    # 使用 asetrate + aresample 实现音调变化
                    # 更精细的调整系数，与 Edge TTS 效果对齐
                    ratio = 1.0 + (pitch_hz / 500.0)
                    ratio = max(0.5, min(2.0, ratio))
                    filters.append(f"asetrate=22050*{ratio},aresample=22050")
                
                # 2. 语速调整（与 Edge TTS rate 对齐）
                # Edge TTS rate 范围约 -50% 到 +100%
                # 关键修复：gTTS 默认语速比 Edge TTS 慢约 15-20%
                # 需要基础加速来对齐
                # 经过测试，1.15 的基础加速更接近 Edge TTS 的默认语速
                base_speed_adjustment = 1.15  # 基础加速 15% 以对齐 Edge TTS
                
                # 计算最终语速倍率
                # rate_pct: 用户选择的语速调整百分比（如 +20% 表示 1.2 倍速）
                user_speed_multiplier = 1.0 + (rate_pct / 100.0)
                atempo = base_speed_adjustment * user_speed_multiplier
                atempo = max(0.5, min(2.5, atempo))  # 扩大范围以支持更高语速
                filters.append(f"atempo={atempo:.3f}")
                
                config.logger.info(f"[GOOGLE_TTS] 语速计算: base={base_speed_adjustment}, rate_pct={rate_pct}%, user_multiplier={user_speed_multiplier:.2f}, atempo={atempo:.3f}")
                
                # 3. 音量调整（与 Edge TTS volume 对齐）
                vol_factor = 1.0 + (vol_pct / 100.0)
                vol_factor = max(0.1, min(3.0, vol_factor))
                filters.append(f"volume={vol_factor:.3f}")

                if filters:
                    out_tmp = data_item['filename'] + '.tmp.mp3'
                    try:
                        tools.runffmpeg([
                            '-y', '-i', data_item['filename'],
                            '-af', ','.join(filters),
                            '-b:a', '128k',
                            '-ar', '22050',  # 统一采样率
                            '-ac', '1',      # 单声道（与 Edge TTS 一致）
                            out_tmp
                        ])
                        if tools.vail_file(out_tmp):
                            tools.runffmpeg(['-y', '-i', out_tmp, data_item['filename']])
                    finally:
                        # 清理临时文件
                        if os.path.exists(out_tmp):
                            try:
                                os.remove(out_tmp)
                            except:
                                pass
            except Exception as e:
                config.logger.warning(f"[GOOGLE_TTS] 音频效果处理失败: {e}")
                # 参数后处理失败不影响主流程

            # 应用静音处理（与EdgeTTS完全相同）
            try:
                from videotrans.tts._edgetts import remove_excessive_silence
                remove_excessive_silence(data_item['filename'])
            except Exception as e:
                config.logger.warning(f"[WARN] 静音处理失败: {e}")

            if self.inst and self.inst.precent < 80:
                self.inst.precent += 0.1
            self.error = ''
            self.has_done += 1
            
        except requests.ConnectionError as e:
            error_msg = f"Google TTS连接失败: {str(e)}"
            if "proxy" in str(e).lower() or "timeout" in str(e).lower():
                error_msg = f"Google TTS代理连接失败: {str(e)}\n\n请检查代理设置是否正确，当前代理地址: {getattr(self, 'proxies', '未设置')}"
            self.error = error_msg
            config.logger.error(f"[GOOGLE_TTS] {error_msg}")
        except Exception as e:
            error_msg = f"Google TTS处理失败: {str(e)}"
            if "proxy" in str(e).lower():
                error_msg = f"Google TTS代理配置错误: {str(e)}\n\n请检查系统代理设置或切换到其他TTS服务"
            self.error = error_msg
            config.logger.error(f"[GOOGLE_TTS] {error_msg}")
        finally:
            if self.error:
                self._signal(text=self.error)
            else:
                self._signal(text=f'{config.transobj["kaishipeiyin"]} {self.has_done}/{self.len}')
