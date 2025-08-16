# stt项目识别接口
import json
import os
from typing import Union, List, Dict

import requests
import zhconv
from mimi_custom.configure import config
from mimi_custom.util import tools
from mimi_custom.recognition._base import BaseRecogn
from deepgram import (
    DeepgramClient,
    PrerecordedOptions,
    FileSource,
)
from deepgram_captions import DeepgramConverter, srt
import httpx

class DeepgramRecogn(BaseRecogn):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.raws = []
        self.zimu_len=config.settings.get('cjk_len') if self.detect_language[:2] in ['zh','ja','ko'] else config.settings.get('other_len')
        self.join_flag='' if self.detect_language[:2] in ['zh','ja','ko'] else ' '
        self.proxies=self._set_proxy(type='set')

    def _exec(self) -> Union[List[Dict], None]:
        if self._exit():
            return
        if os.path.getsize(self.audio_file) > 52428800:
            tools.runffmpeg(
                ['-y', '-i', self.audio_file, '-ac', '1', '-ar', '16000', self.cache_folder + '/deepgram-tmp.mp3'])
            self.audio_file = self.cache_folder + '/deepgram-tmp.mp3'
        with open(self.audio_file, "rb") as file:
            buffer_data = file.read()
        self._signal(
            text=f"识别可能较久，请耐心等待" if config.defaulelang == 'zh' else 'Recognition may take a while, please be patient')
        try:
            if self.proxies:
                httpx.HTTPTransport(proxy=self.proxies)
            # STEP 1 Create a Deepgram client using the API key
            deepgram = DeepgramClient(config.params.get('deepgram_apikey'))
            payload: FileSource = {
                "buffer": buffer_data,
            }

            # STEP 2: Configure Deepgram options for audio analysis
            options = PrerecordedOptions(
                model=self.model_name,
                # detect_language=True,
                language=self.detect_language[:2],
                smart_format=True,
                punctuate=True,
                paragraphs=True,
                utterances=True,

                utt_split=int(config.params.get('deepgram_utt',200))/1000,
            )

            # STEP 3: Call the transcribe_file method with the text payload and options
            res = deepgram.listen.rest.v("1").transcribe_file(payload, options,timeout=600)


            # STEP 4: Print the response
            # res=response.to_json()
            # LLM重新断句功能已移除，直接使用原始分段
            # LLM rephrase feature removed, using original segmentation
            raws=[]
                transcription = DeepgramConverter(res)
                srt_str = srt(transcription, line_length= config.settings.get('cjk_len') if self.detect_language[:2] in ['zh','ja','ko'] else config.settings.get('other_len'))
                raws=tools.get_subtitle_from_srt(srt_str, is_file=False)
                if self.detect_language[:2] in ['zh','ja','ko']:
                    for i,it in enumerate(raws):
                        if self.detect_language[:2]=='zh':
                            it['text']=zhconv.convert(it['text'], 'zh-hans')
                        raws[i]['text']=it['text'].replace(' ','')

            return raws
        except Exception as e:
            raise
