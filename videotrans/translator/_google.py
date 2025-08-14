import random
import re
import time
from typing import Union, List
from urllib.parse import quote

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans
from videotrans.util import tools


class Google(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.aisendsrt=False
        pro = self._set_proxy(type='set')
        if pro:
            self.proxies = {"https": pro, "http": pro}

    # 实际发出请求获取结果
    def _item_task_srt(self, data: Union[List[str], str]) -> str:
        text = quote(data)
        print(f'[Google] {text=}')
        url = f"https://translate.google.com/m?sl=auto&tl={self.target_code}&hl={self.target_code}&q={text}"
        config.logger.info(f'[Google] {self.target_code} 请求数据:{url=}')
        headers = {
            'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'
        }
        response = requests.get(url, headers=headers, timeout=300, proxies=self.proxies, verify=False)
        config.logger.info(f'[Google]返回数据:{response.text=}')
        if response.status_code == 429:
            self._signal(text='Google 429 hold on retry')
            time.sleep(random.randint(1, 5))
            return self._item_task_srt(data)
        if response.status_code != 200:
            raise Exception(f'status_code={response.status_code},{response.reason}')

        re_result=re.search(r'<div\s+class=\Wresult-container\W>([^<]+?)<',response.text)
        if not re_result or len(re_result.groups())<1:
            raise Exception(f'no result:{re_result=}')
        return tools.clean_srt(re_result.group(1))


    def _item_task(self, data: Union[List[str], str]) -> str:
        if self.is_srt and self.aisendsrt:
            return self._item_task_srt(data)
        
        # [NEW] 智能分隔符检测和处理
        if isinstance(data, str) and "|||" in data:
            # 检测到智能分隔符，使用特殊处理
            config.logger.info(f"[Google] 检测到智能分隔符，使用智能翻译模式")
            return self._item_task_smart(data)
        
        # 原有逻辑：合并翻译
        text = "\n".join([quote(text) for text in data]) if isinstance(data, list) else quote(data)
        print(f'[Google] {text=}')
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=auto&tl={self.target_code}&q={text}"
        config.logger.info(f'[Google] {self.target_code} 请求数据:{url=}')
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=300, proxies=self.proxies,verify=False)
        config.logger.info(f'[Google]返回数据:{response.text=}')
        if response.status_code==429:
            self._signal(text='Google 429 hold on retry')
            time.sleep(random.randint(1,5))
            return self._item_task(data)
        if response.status_code != 200:
            raise Exception(f'status_code={response.status_code},{response.reason}')
        re_result = response.json()
        if len(re_result[0]) < 1:
            raise Exception(f'no result:{re_result=}')
        return ("".join([te[0] for te in re_result[0]])).strip()

    # [NEW] 智能分隔符翻译方法
    def _item_task_smart(self, data: str) -> str:
        """
        处理包含智能分隔符的文本，确保翻译后能正确分割
        """
        try:
            # 使用Google翻译API翻译包含分隔符的文本
            text = quote(data)
            config.logger.info(f'[Google] 智能翻译模式，文本长度: {len(data)}')
            
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=auto&tl={self.target_code}&q={text}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=300, proxies=self.proxies, verify=False)
            
            if response.status_code == 429:
                self._signal(text='Google 429 hold on retry')
                time.sleep(random.randint(1, 5))
                return self._item_task_smart(data)
                
            if response.status_code != 200:
                raise Exception(f'status_code={response.status_code},{response.reason}')
            
            re_result = response.json()
            if len(re_result[0]) < 1:
                raise Exception(f'no result:{re_result=}')
            
            # 合并翻译结果，保持分隔符
            translated_text = ("".join([te[0] for te in re_result[0]])).strip()
            
            config.logger.info(f'[Google] 智能翻译完成，结果长度: {len(translated_text)}')
            return translated_text
            
        except Exception as e:
            config.logger.error(f'[Google] 智能翻译失败: {e}')
            # 失败时降级到原有方法
            return self._item_task_fallback(data)
    
    # [NEW] 备用翻译方法
    def _item_task_fallback(self, data: str) -> str:
        """
        备用翻译方法：当智能翻译失败时使用
        """
        config.logger.warning(f'[Google] 使用备用翻译方法')
        
        # 移除分隔符，按换行符分割
        lines = [line.strip() for line in data.split('\n') if line.strip() and not line.strip().startswith('|||')]
        
        # 逐行翻译
        translated_lines = []
        for line in lines:
            try:
                # 移除序号标记
                clean_line = re.sub(r'^\[\d+\]\s*', '', line)
                if clean_line.strip():
                    translated_line = self._item_task([clean_line])
                    translated_lines.append(translated_line)
                else:
                    translated_lines.append("")
            except Exception as e:
                config.logger.error(f'[Google] 备用翻译行失败: {e}')
                translated_lines.append(line)  # 保留原文
        
        return "\n".join(translated_lines)
