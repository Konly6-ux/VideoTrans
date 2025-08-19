# -*- coding: utf-8 -*-
import json
import re
from typing import Union, List

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans
from videotrans.util import tools


class DeepLX(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        url = config.params['deeplx_address'].strip().rstrip('/')
        key = config.params['deeplx_key'].strip()
        if "/translate" not in url:
            url+='/translate'
        self.api_url = f"http://{url}" if not url.startswith('http') else url
        if key and "key=" not in self.api_url:
            if "?" in self.api_url:
                self.api_url+=f"&key={key}"
            else:
                self.api_url+=f"?key={key}"
            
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
            config.logger.info(f"[DeepLX] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[DeepLX] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[DeepLX] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[DeepLX] 字幕 {i+1} 翻译失败: {str(e)}")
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
            target_code = self.target_code.upper()
            if target_code == 'EN':
                target_code = 'EN-US'
            elif target_code == 'ZH-CN':
                target_code = 'ZH-HANS'
            elif target_code == 'ZH-TW':
                target_code = 'ZH-HANT'
            
            sourcecode = self.source_code.upper()[:2] if self.source_code else None
            sourcecode = sourcecode if sourcecode != 'AUTO' else None 
            
            jsondata = {
                "text": text,
                "source_lang": sourcecode,
                "target_lang": target_code
            }
            
            config.logger.info(f'[DeepLX] 翻译单条字幕: {text[:50]}...')
            
            response = requests.post(url=self.api_url, json=jsondata, proxies=self.proxies)
            if response.status_code != 200:
                raise Exception(f'DeepLx: status_code={response.status_code} {response.reason} {response.text}')
            
            config.logger.info(f'[DeepLX] 单条翻译返回响应: {response.text=}')
            
            try:
                result = response.json()
                result = tools.cleartext(result['data'])
            except json.JSONDecoder:
                raise Exception(f'无有效返回:{response.text=}')
            except Exception as e:
                raise Exception(f'无有效返回 {response.status_code} {response.reason}:{response.text=} ')
            
            return result
            
        except Exception as e:
            config.logger.error(f"[DeepLX] 单条翻译失败: {str(e)}")
            return text  # 返回原文
