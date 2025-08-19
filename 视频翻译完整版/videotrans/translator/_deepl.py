# -*- coding: utf-8 -*-
import re
from typing import Union, List

import deepl
import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans


class DeepL(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_url = None if not config.params['deepl_api'] else config.params['deepl_api'].rstrip('/')
        self.aisendsrt=False

        pro = self._set_proxy(type='set')
        if pro:
            self.proxies = {"https": pro, "http": pro}

    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[DeepL] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[DeepL] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[DeepL] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[DeepL] 字幕 {i+1} 翻译失败: {str(e)}")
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
            text = text.strip()
            # text可能是中文 英文 日文 越南语等任何一种语言，也可能text全部由特殊符号组成，键盘上可以打出来的所有特殊符号，如果全是符号，则返回原text
            if not text or re.match(r'^[\s ~`!@#$%^&*()_+\-=\[\]{}\\|;,./?><:"\'，。、；''""：《》？【】｛｝（）—！·￥…ー]+$', text):
                return text

            deepltranslator = deepl.Translator(config.params['deepl_authkey'], server_url=self.api_url, proxy=self.proxies)
            config.logger.info(f'[DeepL] 翻译单条字幕: {text[:50]}...')
            
            target_code = self.target_code.upper()
            if target_code == 'EN':
                target_code = 'EN-US'
            elif target_code == 'ZH-CN':
                target_code = 'ZH-HANS'
            elif target_code == 'ZH-TW':
                target_code = 'ZH-HANT'
            
            sourcecode = self.source_code.upper()[:2] if self.source_code else None
            sourcecode = sourcecode if sourcecode != 'AUTO' else None
            
            result = deepltranslator.translate_text(
                    text,
                    source_lang=sourcecode,
                    target_lang=target_code,
                    glossary=config.params['deepl_gid'] if config.params['deepl_gid'] else None
                )

            config.logger.info(f'[DeepL] 单条翻译返回: {result=}')
            return result.text
            
        except Exception as e:
            config.logger.error(f"[DeepL] 单条翻译失败: {str(e)}")
            return text  # 返回原文
