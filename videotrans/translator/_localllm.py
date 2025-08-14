# -*- coding: utf-8 -*-
import re
from typing import Union, List

import httpx,requests
from openai import OpenAI, APIConnectionError, APIError

from videotrans.configure import config
from videotrans.translator._base import BaseTrans
from videotrans.util import tools


class LocalLLM(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.trans_thread=int(config.settings.get('aitrans_thread',50))
        self.api_url = config.params['localllm_api']
        self.prompt = tools.get_prompt(ainame='localllm',is_srt=self.is_srt).replace('{lang}', self.target_language_name)
        self._check_proxy()
        if not self.api_url:
            raise Exception('Input your API URL')
        self.model_name=config.params["localllm_model"]

        
    def _check_proxy(self):
        if re.search('localhost', self.api_url) or re.match(r'^https?://(\d+\.){3}\d+(:\d+)?', self.api_url):
            return
        try:
            c=httpx.Client(proxy=None)
            c.get(self.api_url)
        except Exception as e:
            pro = self._set_proxy(type='set')
            if pro:
                self.proxies =  pro
                
    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[LocalLLM] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[LocalLLM] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[LocalLLM] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[LocalLLM] 字幕 {i+1} 翻译失败: {str(e)}")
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
            model = OpenAI(api_key=config.params['localllm_key'], base_url=self.api_url,
                           http_client=httpx.Client(proxy=self.proxies))
            
            message = [
                {'role': 'system',
                 'content': "You are a translation assistant specializing in converting SRT subtitle content from one language to another while maintaining the original format and structure." if config.defaulelang != 'zh' else '您是一名翻译助理，专门负责将 SRT 字幕内容从一种语言转换为另一种语言，同时保持原始格式和结构。'},
                {'role': 'user',
                 'content': self.prompt.replace('<INPUT></INPUT>',f'<INPUT>{text}</INPUT>')},
            ]
            
            config.logger.info(f"[LocalLLM] 翻译单条字幕: {text[:50]}...")
            
            response = model.chat.completions.create(
                model=config.params['localllm_model'],
                max_tokens= int(config.params.get('localllm_max_token')) if config.params.get('localllm_max_token') else 4096,
                temperature=float(config.params.get('localllm_temperature',0.7)),
                top_p=float(config.params.get('localllm_top_p',1.0)),
                messages=message
            )
            
            config.logger.info(f'[LocalLLM] 单条翻译响应:{response=}')

            if isinstance(response, str):
                raise Exception(f'{response=}')

            if response.choices:
                result = re.sub(r'<think>.*?</think>', '', response.choices[0].message.content.strip(), re.I)
                match = re.search(r'<TRANSLATE_TEXT>(.*?)</TRANSLATE_TEXT>', result, re.S|re.I)
                if match:
                    return match.group(1)
                return result.strip()
            
            raise Exception(f'[LocalLLM] 单条翻译请求失败:{response=}')
            
        except Exception as e:
            config.logger.error(f"[LocalLLM] 单条翻译失败: {str(e)}")
            return text  # 返回原文

