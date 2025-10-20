import copy
from typing import Union, Dict, List

import requests
from gtts import gTTS

from videotrans.configure import config
from videotrans.tts._base import BaseTTS
from videotrans.util import tools


# 线程池并发

class GTTS(BaseTTS):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.copydata = copy.deepcopy(self.queue_tts)
        self.api_url='https://translate.google.com'
        
        # Google TTS使用系统默认代理设置，无需手动配置
        self.proxies = None
        config.logger.info("[GOOGLE_TTS] 使用系统默认代理设置")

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
            try:
                rate_pct = 0.0
                vol_pct = 0.0
                pitch_hz = 0.0
                
                # 解析参数
                if isinstance(actual_rate, str) and actual_rate.endswith('%'):
                    rate_pct = float(actual_rate.replace('%', '').replace('+', ''))
                if isinstance(actual_volume, str) and actual_volume.endswith('%'):
                    vol_pct = float(actual_volume.replace('%', '').replace('+', ''))
                if isinstance(actual_pitch, str) and actual_pitch.lower().endswith('hz'):
                    pitch_hz = float(actual_pitch[:-2].replace('+', ''))

                # atempo 范围 0.5~2.0，按百分比换算
                atempo = 1.0 + (rate_pct / 100.0)
                if atempo < 0.5:
                    atempo = 0.5
                if atempo > 2.0:
                    atempo = 2.0
                # 音量换算
                vol_factor = 1.0 + (vol_pct / 100.0)

                # 应用语速调整（与EdgeTTS完全一致，包括+0%的情况）
                filters = [f"volume={vol_factor}"]
                # 始终应用atempo，确保与EdgeTTS的SSML rate属性保持一致
                filters.append(f"atempo={atempo}")

                # 可选：粗略音调（可能影响时长），小幅度才应用
                if abs(pitch_hz) >= 1.0:
                    # 以 22050 为基准采样率做轻微偏移
                    ratio = 1.0 + (pitch_hz / 1000.0)
                    if ratio > 0:
                        filters.insert(0, f"asetrate=22050*{ratio},aresample=22050")

                if filters:
                    out_tmp = data_item['filename'] + '.tmp.mp3'
                    tools.runffmpeg([
                        '-y', '-i', data_item['filename'],
                        '-af', ','.join(filters),
                        '-b:a', '128k', out_tmp
                    ])
                    if tools.vail_file(out_tmp):
                        tools.runffmpeg(['-y', '-i', out_tmp, data_item['filename']])
            except Exception as _:
                # 参数后处理失败不影响主流程
                pass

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
