# -*- coding: utf-8 -*-
import json
import re
from typing import Union, List

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans
from videotrans.util import tools


class Libre(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        url = config.params['libre_address'].strip().rstrip('/')
        key = config.params['libre_key'].strip()
        if "/translate" not in url:
            url+='/translate'
        self.api_url = f"http://{url}" if not url.startswith('http') else url

            
        if not re.search(r'localhost', url) and not re.match(r'https?://(\d+\.){3}\d+', url):
            pro = self._set_proxy(type='set')
            if pro:
                self.proxies = {"https": pro, "http": pro}
        else:
            self.proxies = {"http": "", "https": ""}

    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[Libre] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[Libre] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[Libre] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[Libre] 字幕 {i+1} 翻译失败: {str(e)}")
                    # 翻译失败，保留原文
                    translated_items.append(item)
            
            # 返回逐条翻译的结果
            return "\n".join(translated_items)
        else:
            # 单条字幕，直接翻译
            text = data[0] if isinstance(data, list) else data
            return self._translate_single_item(text)
    
    def _translate_single_item(self, text: str) -> str:
        """翻译单条字幕"""
        try:
            jsondata = {
                "q": text,
                "source": 'auto',
                "api_key": config.params.get('libre_key', ''),
                "target": self.target_code[:2]
            }
            
            config.logger.info(f'[Libre] 翻译单条字幕: {text[:50]}...')

            response = requests.post(url=self.api_url, json=jsondata, proxies=self.proxies)
            config.logger.info(f'[Libre] 单条翻译返回响应: {response.text=}')
            
            if response.status_code != 200:
                raise Exception(f'Libre: status_code={response.status_code} {response.reason} {response.text}')
            
            try:
                result = response.json()
                result = tools.cleartext(result['translatedText'])
            except json.JSONDecoder:
                raise Exception(f'无有效返回:{response.text=}')
            except Exception as e:
                raise Exception(f'无有效返回 {response.status_code} {response.reason}:{response.text=} ')
            
            return result.lower() if self.target_code[:2] == 'en' else result
            
        except Exception as e:
            config.logger.error(f"[Libre] 单条翻译失败: {str(e)}")
            return text  # 返回原文
