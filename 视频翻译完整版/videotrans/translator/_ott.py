from typing import Union, List

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans


class OTT(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        url = config.params['ott_address'].strip().rstrip('/').lower().replace('/translate', '') + '/translate'
        url = url.replace('//translate', '/translate')
        if not url.startswith('http'):
            url = f"http://{url}"
        self.api_url = url
        pro = self._set_proxy(type='set')
        if pro:
            self.proxies = {"https": pro, "http": pro}

    # 实际发出请求获取结果
    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[OTT] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[OTT] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[OTT] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[OTT] 字幕 {i+1} 翻译失败: {str(e)}")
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
                "source": "auto",
                "target": self.target_code[:2]
            }
            
            config.logger.info(f"[OTT] 翻译单条字幕: {text[:50]}...")
            
            response = requests.post(url=self.api_url, json=jsondata, proxies=self.proxies)
            if response.status_code != 200:
                raise Exception(f'status_code={response.status_code} {response.reason}')
            
            result = response.json()
            if "error" in result:
                raise Exception(f'{result=}')
            
            return result['translatedText'].strip()
            
        except Exception as e:
            config.logger.error(f"[OTT] 单条翻译失败: {str(e)}")
            return text  # 返回原文
