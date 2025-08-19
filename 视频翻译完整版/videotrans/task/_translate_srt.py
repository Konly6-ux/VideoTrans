import copy
from pathlib import Path
from typing import Dict
import datetime
from videotrans.configure import config

from videotrans.task._base import BaseTask
from videotrans.translator import run
from videotrans.util import tools
import shutil
"""
仅字幕翻译
"""


class TranslateSrt(BaseTask):
    """
    obj={
    name:原始音视频完整路径和名字
    dirname
    basename
    noextname
    ext
    target_dir
    uuid
    }

    cfg={
        translate_type
        text_list
        target_language
        inst
        uuid
        source_code
    }
    """

    def __init__(self, cfg: Dict = None, obj: Dict = None):
        super().__init__(cfg, obj)
        self.shoud_trans = True
        # 存放目标文件夹
        if 'target_dir' not in self.cfg or not self.cfg['target_dir']:
            self.cfg['target_dir'] = config.HOME_DIR + f"/translate"
        if not Path(self.cfg['target_dir']).exists():
            Path(self.cfg['target_dir']).mkdir(parents=True, exist_ok=True)
        self.out_format=int(cfg.get('out_format',0))
        # 生成目标字幕文件
        self.cfg['target_sub'] = self.cfg['target_dir'] + '/' + self.cfg[
            'noextname'] + f'.{self.cfg["target_code"]}.srt'
        self.cfg['source_sub'] = self.cfg['name']
        if self.cfg['name']==self.cfg['target_sub']:
            shutil.copy2(self.cfg['source_sub'],f"{self.cfg['source_sub']}-Raw-Subtitle.srt")
        self._signal(text='字幕翻译处理中' if config.defaulelang == 'zh' else ' Transation subtitles ')
        self.rename=cfg.get('rename',False)


    def prepare(self):
        if self._exit():
            return

    def recogn(self):
        pass

    def trans(self):
        if self._exit():
            return
        try:
            # [HOT] 修复：逐条翻译，保持时间轴不变
            config.logger.info("[TRANSLATE] 开始逐条字幕翻译，保持时间轴不变")
            
            source_sub_list = tools.get_subtitle_from_srt(self.cfg['source_sub'])
            config.logger.info(f"[TRANSLATE] 源字幕数量: {len(source_sub_list)}")
            
            # 逐条翻译，确保每条字幕都有对应的翻译
            translated_subtitles = []
            
            for i, source_sub in enumerate(source_sub_list):
                try:
                    # 单独翻译每条字幕
                    single_subtitle_list = [source_sub]
                    
                    config.logger.info(f"[TRANSLATE] 翻译字幕 {i+1}: '{source_sub.get('text', '')[:50]}...'")
                    
                    # 调用翻译器
                    translated_result = run(
                        translate_type=self.cfg['translate_type'],
                        text_list=copy.deepcopy(single_subtitle_list),
                        uuid=self.uuid,
                        source_code=self.cfg['source_code'],
                        target_code=self.cfg['target_code'],
                    )
                    
                    if translated_result and len(translated_result) > 0:
                        # 保持原有时间轴，只更新文本内容
                        translated_sub = copy.deepcopy(source_sub)
                        translated_sub['text'] = translated_result[0]['text']
                        translated_subtitles.append(translated_sub)
                        
                        config.logger.info(f"[TRANSLATE] 字幕 {i+1} 翻译成功: '{translated_sub['text'][:50]}...'")
                    else:
                        # 翻译失败，保留原文
                        config.logger.warning(f"[TRANSLATE] 字幕 {i+1} 翻译失败，保留原文")
                        translated_subtitles.append(source_sub)
                        
                except Exception as e:
                    config.logger.error(f"[TRANSLATE] 字幕 {i+1} 翻译异常: {str(e)}")
                    # 翻译异常，保留原文
                    translated_subtitles.append(source_sub)
            
            config.logger.info(f"[TRANSLATE] 逐条翻译完成，共 {len(translated_subtitles)} 条字幕")
            
            # 验证翻译结果
            if not translated_subtitles or len(translated_subtitles) < 1:
                raise Exception('翻译结果为空: ' + self.cfg['basename'])
            
            # 确保时间轴完全一致
            for i, (source, translated) in enumerate(zip(source_sub_list, translated_subtitles)):
                if source['time'] != translated['time']:
                    config.logger.error(f"[TRANSLATE] 时间轴不匹配: 第{i+1}条")
                    config.logger.error(f"  源: {source['time']}")
                    config.logger.error(f"  翻译: {translated['time']}")
                    # 强制保持源时间轴
                    translated['time'] = source['time']
                    translated['start_time'] = source['start_time']
                    translated['end_time'] = source['end_time']
            
            # 保存翻译结果
            if self.out_format == 0:
                # 单语言模式：只保存翻译后的字幕
                tools.save_srt(translated_subtitles, self.cfg['target_sub'])
                config.logger.info(f"[TRANSLATE] 单语言字幕已保存: {self.cfg['target_sub']}")
                self._signal(text=Path(self.cfg['target_sub']).read_text(encoding='utf-8'), type='replace')
            else:
                # 双语模式：源语言+目标语言
                target_length = len(translated_subtitles)
                srt_string = ""
                
                for i, source_sub in enumerate(source_sub_list):
                    if i < target_length:
                        translated_text = translated_subtitles[i]['text'].strip()
                    else:
                        translated_text = source_sub['text'].strip()
                    
                    if self.out_format == 1:
                        # 目标语言在上，源语言在下
                        tmp_text = f"{translated_text}\n{source_sub['text'].strip()}"
                    else:
                        # 源语言在上，目标语言在下
                        tmp_text = f"{source_sub['text'].strip()}\n{translated_text}"
                    
                    srt_string += f"{source_sub['line']}\n{source_sub['time']}\n{tmp_text}\n\n"
                
                # 保存双语字幕
                self.cfg['target_sub'] = self.cfg['target_sub'][:-4] + f'-{self.out_format}.srt'
                with Path(self.cfg['target_sub']).open('w', encoding='utf-8') as f:
                    f.write(srt_string)
                
                config.logger.info(f"[TRANSLATE] 双语字幕已保存: {self.cfg['target_sub']}")
                self._signal(text=srt_string, type='replace')
                
        except Exception as e:
            msg = f'{str(e)}{str(e.args)}'
            tools.send_notification(msg, f'{self.cfg["basename"]}')
            self._signal(text=f"{msg}", type='error')
            raise



    def task_done(self):
        if self._exit():
            return
        self.hasend = True
        self.precent = 100
        if Path(self.cfg['target_sub']).is_file():
            self._signal(text=f"{self.cfg['name']}", type='succeed')
            tools.send_notification(config.transobj['Succeed'], f"{self.cfg['basename']}")
        if 'shound_del_name' in self.cfg:
            Path(self.cfg['shound_del_name']).unlink(missing_ok=True)

    def _exit(self):
        if config.exit_soft or config.box_trans!='ing':
            return True
        return False
