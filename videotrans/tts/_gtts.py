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
        
        # 获取代理设置
        pro = self._set_proxy(type='set')
        if pro:
            self.proxies = {"https": pro, "http": pro}
            config.logger.info(f"[GOOGLE_TTS] 使用代理: {pro}")
        else:
            self.proxies = None
            config.logger.info("[GOOGLE_TTS] 未使用代理，直接连接")

    def _exec(self):
        self._local_mul_thread()

    def _item_task(self, data_item: Union[Dict, List, None]):
        if self._exit():
            return
        if not data_item or tools.vail_file(data_item['filename']):
            return
        try:
            text = data_item['text'].strip()
            if not text:
                return
            
            # gTTS 仅支持 ISO639-1 简码，不支持区域码
            # 角色可能是 "ja-JP-xxx"，统一映射为 "ja"
            voice_role = data_item.get('role', '') or ''
            lang_source = voice_role if (voice_role and voice_role != '自动') else (self.language or '')
            base = lang_source.split('-')[0].lower() if lang_source else ''
            if base in ['zh', 'zhcn', 'zh-cn']:
                base = 'zh-cn'
            if base in ['zhtw', 'zh-tw']:
                base = 'zh-tw'
            if not base:
                base = 'en'
            
            # 创建gTTS实例，传入代理设置
            response = gTTS(text, lang=base, lang_check=False)
            
            # 保存音频文件
            response.save(data_item['filename'])

            # 对齐 Edge 参数：语速/音量/音调（用 ffmpeg 近似处理）
            try:
                rate_pct = 0.0
                vol_pct = 0.0
                pitch_hz = 0.0
                # self.rate like '+20%'
                if isinstance(self.rate, str) and self.rate.endswith('%'):
                    rate_pct = float(self.rate.replace('%', '').replace('+', ''))
                if isinstance(self.volume, str) and self.volume.endswith('%'):
                    vol_pct = float(self.volume.replace('%', '').replace('+', ''))
                if isinstance(self.pitch, str) and self.pitch.lower().endswith('hz'):
                    pitch_hz = float(self.pitch[:-2].replace('+', ''))

                # atempo 范围 0.5~2.0，按百分比换算
                atempo = 1.0 + (rate_pct / 100.0)
                if atempo < 0.5:
                    atempo = 0.5
                if atempo > 2.0:
                    atempo = 2.0
                # 音量换算
                vol_factor = 1.0 + (vol_pct / 100.0)

                # 简化处理：用 atempo 和 volume 近似，忽略 pitch 或用 asetrate 轻微调整
                filters = [f"volume={vol_factor}"]
                if abs(atempo - 1.0) > 1e-3:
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
