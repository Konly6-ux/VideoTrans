import json
import os,sys
from typing import Union, List


from alibabacloud_alimt20181012.client import Client as alimt20181012Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_alimt20181012 import models as alimt_20181012_models
from alibabacloud_tea_util import models as util_models
from alibabacloud_tea_util.client import Client as UtilClient

from videotrans.configure import config
from videotrans.translator._base import BaseTrans


class Ali(BaseTrans):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt=False
        proxy = os.environ.get('http_proxy')
        if proxy:
            del os.environ['http_proxy']
            del os.environ['https_proxy']
            del os.environ['all_proxy']
    
    
    def create_client(self) -> alimt20181012Client:
        """
        使用AK&SK初始化账号Client
        @return: Client
        @throws Exception
        """
        cf = open_api_models.Config(
            access_key_id= config.params['ali_id'],
            access_key_secret= config.params['ali_key']
        )
        # Endpoint 请参考 https://api.aliyun.com/product/alimt
        cf.endpoint = f'mt.cn-hangzhou.aliyuncs.com'
        return alimt20181012Client(cf)
    
    def _item_task(self, data: Union[List[str], str]) -> str:
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[阿里翻译] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[阿里翻译] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[阿里翻译] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[阿里翻译] 字幕 {i+1} 翻译失败: {str(e)}")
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
            client = self.create_client()
            translate_general_request = alimt_20181012_models.TranslateGeneralRequest(
                format_type='text',
                source_language='auto',
                target_language= 'zh' if self.target_code[:2]=='zh' else self.target_code ,
                source_text=text,
                scene='general'
            )
            runtime = util_models.RuntimeOptions()
            
            res = client.translate_with_options(translate_general_request, runtime)
            config.logger.info(f'[阿里翻译] 单条翻译响应: {res.body=}')
            
            if int(res.body.code) != 200:
                raise Exception(f'error:{res.body.code}')
            
            return res.body.data.translated
            
        except Exception as error:
            config.logger.error(f"[阿里翻译] 单条翻译失败: {str(error)}")
            return text  # 返回原文
        