import json
import os
from typing import Union, List

from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.tmt.v20180321 import tmt_client, models

from videotrans.configure import config
from videotrans.translator._base import BaseTrans


class Tencent(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        proxy = os.environ.get('http_proxy')
        if proxy:
            del os.environ['http_proxy']
            del os.environ['https_proxy']
            del os.environ['all_proxy']

    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[腾讯翻译] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[腾讯翻译] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[腾讯翻译] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[腾讯翻译] 字幕 {i+1} 翻译失败: {str(e)}")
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
            cred = credential.Credential(config.params.get('tencent_SecretId','').strip(), config.params['tencent_SecretKey'])
            # 实例化一个http选项，可选的，没有特殊需求可以跳过
            httpProfile = HttpProfile(proxy="")
            httpProfile.endpoint = "tmt.tencentcloudapi.com"

            # 实例化一个client选项，可选的，没有特殊需求可以跳过
            clientProfile = ClientProfile()
            clientProfile.httpProfile = httpProfile
            # 实例化要请求产品的client对象,clientProfile是可选的
            client = tmt_client.TmtClient(cred, "ap-beijing", clientProfile)

            reqdata = {
                "SourceText": text,
                "Source": 'zh' if self.source_code.lower()=='zh-cn' else self.source_code,
                "Target": 'zh' if self.target_code.lower()=='zh-cn' else self.target_code,
                "ProjectId": 0,
            }
            if config.params['tencent_termlist']:
                reqdata['TermRepoIDList'] = config.params['tencent_termlist'].split(',')

            req = models.TextTranslateRequest()
            config.logger.info(f'[腾讯翻译] 翻译单条字幕: {text[:50]}...')
            req.from_json_string(json.dumps(reqdata))
            resp = client.TextTranslate(req)
            config.logger.info(f'[腾讯翻译] 单条翻译返回: {resp.TargetText=}')
            return resp.TargetText.strip()
            
        except Exception as e:
            config.logger.error(f"[腾讯翻译] 单条翻译失败: {str(e)}")
            return text  # 返回原文
