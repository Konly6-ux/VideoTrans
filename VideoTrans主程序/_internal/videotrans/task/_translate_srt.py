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
            # 按需读取源字幕，仅用于后续流程可能的引用，但不做任何写出/修改
            source_sub_list = tools.get_subtitle_from_srt(self.cfg['source_sub'])
            _ = source_sub_list  # 保留读取，避免未使用告警
            # 根据诉求：完全不在流程中生成或保存任何字幕文件
            config.logger.info("[SUBTITLE] 已按要求禁用字幕翻译与写出，本步骤不做任何输出")
            return
        except Exception as e:
            config.logger.error(f"[SUBTITLE] 禁用字幕流程时发生异常: {e}")
            return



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
