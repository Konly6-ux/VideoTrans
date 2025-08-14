# -*- coding: utf-8 -*-
import time
from typing import Union, List

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans


class Microsoft(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        self.auth = ""
        # 强制无代理：清空环境代理并禁用 requests 代理
        import os
        for k in ('HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy','NO_PROXY','no_proxy'):
            os.environ.pop(k, None)
        self.proxies = {"http": "", "https": ""}

    def _item_task(self, data: Union[List[str], str]) -> str:
        # [NEW] 智能分隔符检测和处理
        if isinstance(data, str) and "|||" in data:
            # 检测到智能分隔符，使用特殊处理
            config.logger.info(f"[Microsoft] 检测到智能分隔符，使用智能翻译模式")
            return self._item_task_smart(data)
        
        # 原有逻辑：合并翻译
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        }
        auth_num = 3
        while 1:
            auth_num -= 1
            try:
                if not self.auth:
                    self.auth = requests.get('https://edge.microsoft.com/translate/auth', headers=headers,
                                             proxies=self.proxies,verify=False, timeout=15)
                    if self.auth.status_code!=200:
                        raise Exception(f'[Mircosoft]:status_code={self.auth.status_code} {self.auth.reason}')
            except (requests.ConnectionError,requests.HTTPError,requests.Timeout,requests.exceptions.ProxyError):
                raise
            except Exception as e:
                if auth_num <= 0:
                    raise Exception(
                        f'连接微软翻译失败，请更换其他翻译渠道 {e}' if config.defaulelang == 'zh' else f'Failed to connect to Microsoft Translate, please change to another translation channel:{e}')
                time.sleep(5)
            else:
                break
        tocode=self.target_code
        if tocode.lower()=='zh-cn':
            tocode='zh-Hans'
        elif tocode.lower()=='zh-tw':
            tocode='zh-Hant'
        url = f"https://api-edge.cognitive.microsofttranslator.com/translate?from=&to={tocode}&api-version=3.0&includeSentenceLength=true"
        headers['Authorization'] = f"Bearer {self.auth.text}"
        config.logger.info(f'[Mircosoft]请求数据:{url=},{self.auth.text=}')
        response = requests.post(url, json=[{"Text": "\n".join(data)}], proxies=self.proxies, headers=headers,verify=False,  timeout=300)
        config.logger.info(f'[Mircosoft]返回:{response.text=}')
        if response.status_code != 200:
            raise Exception(f'[Mircosoft] status={response.status_code=}')
        re_result = response.json()
        if len(re_result) == 0 or len(re_result[0]['translations']) == 0:
            raise Exception(f'no result:{re_result=}')
        return re_result[0]['translations'][0]['text'].strip()

    # [NEW] 智能分隔符翻译方法
    def _item_task_smart(self, data: str) -> str:
        """
        处理包含智能分隔符的文本，确保翻译后能正确分割
        """
        try:
            config.logger.info(f'[Microsoft] 智能翻译模式，文本长度: {len(data)}')
            
            # 获取认证
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            }
            auth_num = 3
            while 1:
                auth_num -= 1
                try:
                    if not self.auth:
                        self.auth = requests.get('https://edge.microsoft.com/translate/auth', headers=headers,
                                                 proxies=self.proxies,verify=False, timeout=15)
                        if self.auth.status_code!=200:
                            raise Exception(f'[Mircosoft]:status_code={self.auth.status_code} {self.auth.reason}')
                except (requests.ConnectionError,requests.HTTPError,requests.Timeout,requests.exceptions.ProxyError):
                    raise
                except Exception as e:
                    if auth_num <= 0:
                        raise Exception(
                            f'连接微软翻译失败，请更换其他翻译渠道 {e}' if config.defaulelang == 'zh' else f'Failed to connect to Microsoft Translate, please change to another translation channel:{e}')
                    time.sleep(5)
                else:
                    break
            
            tocode=self.target_code
            if tocode.lower()=='zh-cn':
                tocode='zh-Hans'
            elif tocode.lower()=='zh-tw':
                tocode='zh-Hant'
            
            url = f"https://api-edge.cognitive.microsofttranslator.com/translate?from=&to={tocode}&api-version=3.0&includeSentenceLength=true"
            headers['Authorization'] = f"Bearer {self.auth.text}"
            
            # 发送包含分隔符的文本进行翻译
            response = requests.post(url, json=[{"Text": data}], proxies=self.proxies, headers=headers,verify=False,  timeout=300)
            
            if response.status_code != 200:
                raise Exception(f'[Mircosoft] status={response.status_code=}')
            
            re_result = response.json()
            if len(re_result) == 0 or len(re_result[0]['translations']) == 0:
                raise Exception(f'no result:{re_result=}')
            
            translated_text = re_result[0]['translations'][0]['text'].strip()
            config.logger.info(f'[Microsoft] 智能翻译完成，结果长度: {len(translated_text)}')
            return translated_text
            
        except Exception as e:
            config.logger.error(f'[Microsoft] 智能翻译失败: {e}')
            # 失败时降级到备用方法
            return self._item_task_fallback(data)
    
    # [NEW] 备用翻译方法
    def _item_task_fallback(self, data: str) -> str:
        """
        备用翻译方法：当智能翻译失败时使用
        """
        config.logger.warning(f'[Microsoft] 使用备用翻译方法')
        
        # 移除分隔符，按换行符分割
        import re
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
                config.logger.error(f'[Microsoft] 备用翻译行失败: {e}')
                translated_lines.append(line)  # 保留原文
        
        return "\n".join(translated_lines)
