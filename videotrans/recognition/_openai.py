# openai
from pathlib import Path
from typing import Union, List, Dict

import json
try:
	import torch
except Exception:
	torch = None
import zhconv
from pydub import AudioSegment
import faulthandler
try:
    faulthandler.enable()
except Exception:
    pass
import subprocess
import sys
import os

from videotrans.configure import config
from videotrans.recognition._base import BaseRecogn
from videotrans.util import tools
import copy,re


class OpenaiWhisperRecogn(BaseRecogn):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.raws = []
        self.model = None
    def get_srtlist(self,alllist):
        jianfan=config.settings.get('zh_hant_s')
        print(f"[CONFIG] 处理识别结果: {len(alllist)} 个片段")
        for i in alllist:
            print(f"[CONFIG] 处理片段: {i.get('text', 'N/A')}")
            if len(i.get('words', []))<1:
                print(f"[WARN] 片段无词级时间戳，跳过")
                continue
            tmp = {
                'text': zhconv.convert(i['text'], 'zh-hans') if jianfan and self.detect_language[:2]=='zh' else i['text'],
                'start_time': int(i['words'][0]['start'] * 1000),
                'end_time': int(i['words'][-1]['end'] * 1000)
            }
            tmp['startraw'] = tools.ms_to_time_string(ms=tmp['start_time'])
            tmp['endraw'] = tools.ms_to_time_string(ms=tmp['end_time'])
            tmp['time'] = f"{tmp['startraw']} --> {tmp['endraw']}"
            self.raws.append(tmp)
            print(f"[OK] 添加片段: {tmp['text']}")    
    def _exec(self) -> Union[List[Dict], None]:
        import traceback
        import tempfile
        if self._exit():
            return
        if self.model_name.find('/')>-1:
            raise Exception('huggingface上的自定义模型只可用于faster-whisper模式' if config.defaulelang=='zh' else 'The model only use when faster-whisper')
        
        # [HOT] 【性能优化】- 直接处理整个音频文件，避免分块
        print(f"[HOT] 【性能优化】开始直接处理音频文件: {self.audio_file}")
        
        msg = f'[{self.model_name}]若不存在将从 hf-mirror.com 下载到 models 目录内' if config.defaulelang == 'zh' else f'If [{self.model_name}] not exists, download model from huggingface'
        if self.inst and self.inst.status_text:
            self.inst.status_text=msg
        self._signal(text=f"{msg}" )
        prompt = config.settings.get(f'initial_prompt_{self.detect_language}') if self.detect_language!='auto' else None
        
        try:
            # [HOT] 【紧急修复】- 直接调用whisper，不使用子进程
            print(f"[HOT] 【紧急修复】直接调用whisper处理: {self.audio_file}")
            
            # 直接加载模型
            import whisper
            model_path = os.path.join("models", f"{self.model_name}.pt")
            if os.path.exists(model_path):
                print(f"[HOT] 【紧急修复】加载本地模型: {model_path}")
                model = whisper.load_model(model_path, device='cuda' if self.is_cuda else 'cpu')
            else:
                print(f"[HOT] 【紧急修复】加载模型: {self.model_name}")
                model = whisper.load_model(self.model_name, device='cuda' if self.is_cuda else 'cpu')
            
            print(f"[HOT] 【紧急修复】模型加载完成，开始识别...")
            
            # 直接调用transcribe
            transcribe_kwargs = {
                'language': self.detect_language[:2] if self.detect_language!='auto' else None,
                'word_timestamps': True,
                'initial_prompt': prompt,
                'condition_on_previous_text': config.settings.get('condition_on_previous_text', False)
            }
            
            # 移除None值
            transcribe_kwargs = {k: v for k, v in transcribe_kwargs.items() if v is not None}
            
            print(f"[HOT] 【紧急修复】开始transcribe调用...")
            result = model.transcribe(self.audio_file, **transcribe_kwargs)
            
            print(f"[HOT] 【紧急修复】识别完成，片段数: {len(result.get('segments', []))}")
            
            # 处理识别结果
            result_json = result
            if self.detect_language=='auto':
                last_detect='zh-cn' if result['language'][:2]=='zh' else result['language']
                self.detect_language=last_detect
            
            alllist=[]
            nums=0
            for segment in result['segments']:
                if self._exit():
                    return
                nums+=1
                new_seg=copy.deepcopy(segment['words'])
                text=tools.cleartext(segment['text'],remove_start_end=False)
                for idx, word in enumerate(new_seg):
                    new_seg[idx]['start']=word['start']
                    new_seg[idx]['end']=word['end']
                    del new_seg[idx]['probability']
                alllist.append({"words":new_seg,"text":text})
                self._signal(text=f"{config.transobj['yuyinshibiejindu']} {nums}" )
                self._signal(
                    text=f'{text}\n',
                    type='subtitle'
                )
            
            if len(alllist)>0:
                print(f"[CONFIG] 准备处理 {len(alllist)} 个识别片段")
                self.get_srtlist(alllist)
                print(f"[CONFIG] 处理完成，raws长度: {len(self.raws)}")
            else:
                print(f"[WARN] 没有识别片段需要处理")
                
        except Exception as e:
            raise
        finally:
            try:
                if torch is not None and getattr(torch, 'cuda', None) and torch.cuda.is_available():
                    torch.cuda.empty_cache()
                del self.model
            except Exception:
                pass
        if len(self.raws)<1:
            raise RuntimeError('识别结果为空' if config.defaulelang=='zh' else 'Recognition result is empty')
        return self.raws

