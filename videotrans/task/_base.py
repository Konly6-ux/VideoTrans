import re
import shutil
from pathlib import Path
from typing import Dict

from videotrans.configure import config
from videotrans.configure._base import BaseCon
from videotrans.util import tools


class BaseTask(BaseCon):

    def __init__(self, cfg: Dict = None, obj: Dict = None):
        # 任务id
        super().__init__()
        # 配置信息
        self.cfg=cfg
        if obj:
            self.cfg.update(obj)
        # 名字规范化处理后，应该删除的
        self.shound_del_name=None
        if "uuid" in self.cfg and self.cfg['uuid']:
            self.uuid = self.cfg['uuid']

        # 进度
        self.precent = 1
        self.status_text = config.transobj['ing']
        # 存储处理好待配音信息
        self.queue_tts = []
        # 本次任务结束标识
        self.hasend = False


        # 预处理，prepare 全部需要
        self.shound_del = False
        # 是否需要语音识别
        self.shoud_recogn = False
        # 是否需要字幕翻译
        self.shoud_trans = False
        # 是否需要配音
        self.shoud_dubbing = False
        # 是否需要人声分离
        self.shoud_separate = False
        # 是否需要嵌入配音或字幕
        self.shoud_hebing = False
        # 最后一步hebing move_emd 全部需要


    # 预先处理，例如从视频中拆分音频、人声背景分离、转码等
    def prepare(self):
        pass


    # 语音识别创建原始语言字幕
    def recogn(self):
        pass

    # 将原始语言字幕翻译到目标语言字幕
    def trans(self):
        pass

    # 根据 queue_tts 进行配音
    def dubbing(self):
        pass

    # 配音加速、视频慢速对齐
    def align(self):
        pass

    # 视频、音频、字幕合并生成结果文件
    def assembling(self):
        pass

    # 删除临时文件，移动或复制，发送成功消息
    def task_done(self):
        pass

    # 字幕是否存在并且有效
    def _srt_vail(self, file):
        if not file:
            return False
        if not tools.vail_file(file):
            return False
        try:
            tools.get_subtitle_from_srt(file)
        except Exception:
            Path(file).unlink(missing_ok=True)
            return False
        return True

    # 删掉尺寸为0的无效文件
    def _unlink_size0(self, file):
        if not file:
            return
        p = Path(file)
        if p.exists() and p.stat().st_size == 0:
            p.unlink(missing_ok=True)

    # 保存字幕文件 到目标文件夹
    def _save_srt_target(self, srtstr, file):
        # 是字幕列表形式，重新组装
        try:
            tools.save_srt(srtstr, file)
        except Exception as e:
            raise
        self._signal(text=Path(file).read_text(encoding='utf-8'), type='replace_subtitle')
        return True


    def _check_target_sub(self,source_srt_list,target_srt_list):
        import re,copy

        if len(source_srt_list)==1 or len(target_srt_list)==1:
            target_srt_list[0]['line']=1
            return target_srt_list[:1]
        
        # [HOT] 修复：严格保持时间轴，不允许任何时间轴修改
        config.logger.info(f'[CHECK] 源字幕数量: {len(source_srt_list)}')
        config.logger.info(f'[CHECK] 目标字幕数量: {len(target_srt_list)}')
        
        # 创建新的结果列表，严格保持源字幕的时间轴
        result_list = []
        
        # [HOT] 严格匹配：按索引一一对应，不允许时间轴变化
        for i, source_sub in enumerate(source_srt_list):
            tmp = copy.deepcopy(source_sub)
            
            # 严格按索引匹配，不允许时间轴变化
            if i < len(target_srt_list):
                # 检查时间轴是否完全一致
                source_time = source_sub.get('time', '')
                target_time = target_srt_list[i].get('time', '')
                
                if source_time == target_time:
                    # 时间轴完全一致，使用翻译文本
                    tmp['text'] = target_srt_list[i].get('text', '')
                    config.logger.info(f'[CHECK] 字幕 {i+1}: 时间轴匹配，使用翻译')
                else:
                    # 时间轴不一致，强制保持源时间轴，使用翻译文本
                    config.logger.warning(f'[CHECK] 字幕 {i+1}: 时间轴不一致，强制保持源时间轴')
                    config.logger.warning(f'  源时间轴: {source_time}')
                    config.logger.warning(f'  目标时间轴: {target_time}')
                    
                    # 强制保持源时间轴
                    tmp['time'] = source_time
                    tmp['start_time'] = source_sub.get('start_time', 0)
                    tmp['end_time'] = source_sub.get('end_time', 0)
                    
                    # 使用翻译文本
                    tmp['text'] = target_srt_list[i].get('text', '')
            else:
                # 超出目标字幕长度，保留原文
                config.logger.warning(f'[CHECK] 字幕 {i+1}: 超出目标长度，保留原文')
                tmp['text'] = source_sub.get('text', '')
            
            # 确保文本不为空
            if not tmp['text'] or tmp['text'].strip() == '':
                tmp['text'] = source_sub.get('text', '') or '[无翻译]'
                config.logger.warning(f'[CHECK] 字幕 {i+1}: 文本为空，使用原文')
            
            result_list.append(tmp)
        
        config.logger.info(f'[CHECK] 字幕检查完成，结果数量: {len(result_list)}')
        return result_list
    


    # 完整流程判断是否需退出，子功能需重写
    def _exit(self):
        if config.exit_soft or config.current_status != 'ing':
            return True
        return False
