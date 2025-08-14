import copy
import math
import os
import random
import re
import shutil
import textwrap
import threading
import time
from pathlib import Path
from typing import Dict, List

from pydub import AudioSegment

from videotrans import translator
from videotrans.configure import config
from videotrans.recognition import run as run_recogn,Faster_Whisper_XXL
from videotrans.translator import run as run_trans, get_audio_code
from videotrans.tts import run as run_tts, CLONE_VOICE_TTS, COSYVOICE_TTS,F5_TTS,EDGE_TTS,AZURE_TTS,ELEVENLABS_TTS
from videotrans.util import tools
from videotrans.util.path_manager import PathManager
from ._base import BaseTask
from ._rate import PreciseSpeedRate, SmartSpeedRate
from ._remove_noise import remove_noise


class TransCreate(BaseTask):
    """
    obj={name,dirname,basename,noextname,ext,target_dir,uuid}
    """

    def __init__(self, cfg: Dict = None, obj: Dict = None):

        cfg_default = {
            "cache_folder": None,
            "target_dir": None,
            "remove_noise":False,

            "detect_language": None,
            'subtitle_language': None,

            "source_language_code": None,
            "target_language_code": None,

            "source_sub": None,
            "target_sub": None,

            "source_wav": "",
            "source_wav_output": "",
            "target_wav": "",
            "target_wav_output": "",

            "novoice_mp4": None,
            "targetdir_mp4": None,

            "instrument": None,
            "vocal": None,

            "shibie_audio": None,

            'background_music': None,

            'app_mode': "biaozhun",

            "subtitle_type": 0,
            "append_video": False,
            'only_video': False,

            "volume":"+0%",
            "pitch":"+0Hz",
            "voice_rate":"+0%",
        }
        cfg_default.update(cfg)
        super().__init__(cfg_default, obj)
        if "app_mode" not in self.cfg:
            self.cfg['app_mode'] = 'biaozhun'
        # 存放原始语言字幕
        self.source_srt_list = []
        # 存放目标语言字幕
        self.target_srt_list = []

        # 原始视频时长  在慢速处理合并后，时长更新至此
        self.video_time = 0
        # 存储视频信息
        # 视频信息
        """
        result={
            "video_fps":0,
            "video_codec_name":"h264",
            "audio_codec_name":"aac",
            "width":0,
            "height":0,
            "time":0
        }
        """
        self.ignore_align=False
        self.video_info = None
        # 如果输入编码和输出编码一致，只需copy视频流，无需编码，除非嵌入硬字幕
        self.is_copy_video = False
        # 需要输出的视频编码选择，使用 h.264或h.265 : int   264 | 265
        self.video_codec_num = int(config.settings['video_codec'])
        # 存在添加的背景音乐
        if tools.vail_file(self.cfg['back_audio']):
            self.cfg['background_music'] = Path(self.cfg['back_audio']).as_posix()

        # 如果不是仅提取，则获取视频信息
        if self.cfg['app_mode'] not in ['tiqu']:
            # 获取视频信息
            try:
                self._signal(text="分析视频数据，用时可能较久请稍等.." if config.defaulelang == 'zh' else "Hold on a monment")
                self.video_info = tools.get_video_info(self.cfg['name'])
                self.video_time = self.video_info['time']
            except Exception as e:
                raise Exception(f"{config.transobj['get video_info error']}:{str(e)}")

            if not self.video_info:
                raise Exception(config.transobj['get video_info error'])
            vcodec_name = 'h264' if self.video_codec_num == 264 else 'hevc'
            # 如果获得原始视频编码格式同需要输出编码格式一致，设 is_copy_video=True
            if self.video_info['video_codec_name'] == vcodec_name and self.video_info['color']=='yuv420p':
                self.is_copy_video = True

        # 临时文件夹
        if 'cache_folder' not in self.cfg or not self.cfg['cache_folder']:
            self.cfg['cache_folder'] = PathManager.make_task_cache(self.uuid)
        #if 'target_dir' not in self.cfg or not self.cfg['target_dir']:
        #    self.cfg['target_dir'] = Path(self.cfg['target_dir']).as_posix()
        # 设定最终输出目录：批量模式 -> 用户输出目录/输出；非批量 -> 用户输出目录
        try:
            user_out = self.cfg.get('user_output_dir')
            if user_out:
                user_out = Path(user_out).as_posix()
                if self.cfg.get('app_mode') == 'batch_processing':
                    base_out = Path(user_out) / "输出"
                    target_out = base_out
                    # 若"输出"已存在，递增后缀 输出_1, 输出_2...
                    if target_out.exists():
                        idx = 1
                        while (Path(user_out) / f"输出_{idx}").exists():
                            idx += 1
                        target_out = Path(user_out) / f"输出_{idx}"
                        config.logger.warning(f"[OUTPUT] 发现已存在的 '输出' 目录，改用: {target_out}")
                        try:
                            config.push_queue(self.uuid, {"type": "info", "text": f"批量输出目录已存在，改用: {target_out}"})
                        except Exception:
                            pass
                    self.cfg['target_dir'] = target_out.as_posix()
                else:
                    self.cfg['target_dir'] = user_out
        except Exception:
            pass
        # 创建文件夹
        self.cfg['target_dir']=re.sub(r'/{2,}','/',self.cfg['target_dir'])
        Path(self.cfg['target_dir']).mkdir(parents=True, exist_ok=True)
        Path(self.cfg['cache_folder']).mkdir(parents=True, exist_ok=True)
        # 存放分离后的无声音mp4
        self.cfg['novoice_mp4'] = f"{self.cfg['cache_folder']}/novoice.mp4"
        
        # 统一路径管理（不改变处理命名，仅规范根位置）
        PathManager.ensure_task_dirs(self.cfg)

        self.set_source_language(self.cfg['source_language'],is_del=True)

        # 如果配音角色不是No 并且不存在目标音频，则需要配音
        if self.cfg['voice_role'] and self.cfg['voice_role'] not in ['No', '', ' '] and self.cfg[
            'target_language'] not in ['No', '-']:
            self.shoud_dubbing = True

        # 如果不是tiqu，则均需要合并
        if self.cfg['app_mode'] != 'tiqu' and (self.shoud_dubbing or self.cfg['subtitle_type'] > 0):
            self.shoud_hebing = True

        # 最终需要输出的mp4视频
        # 确保名称末尾是.mp4
        mp4_name = self.cfg['noextname'] if self.cfg['noextname'].endswith('.mp4') else f"{self.cfg['noextname']}.mp4"
        self.cfg['targetdir_mp4'] = f"{self.cfg['target_dir']}/{mp4_name}"
        config.logger.info(f"设置输出视频路径: {self.cfg['targetdir_mp4']}")
        self._unlink_size0(self.cfg['targetdir_mp4'])

        # 是否需要背景音分离：分离出的原始音频文件
        if self.cfg['is_separate']:
            # 背景音乐
            self.cfg['instrument'] = f"{self.cfg['cache_folder']}/instrument.wav"
            # 转为8k采样率，降低文件
            self.cfg['vocal'] = f"{self.cfg['cache_folder']}/vocal.wav"
            self.shoud_separate = True
            self._unlink_size0(self.cfg['instrument'])
            self._unlink_size0(self.cfg['vocal'])

        # [HOT] 严格检查：如果存在字幕文件，绝对不允许使用识别模型
        has_subtitle_file = False
        
        # 检查方式1：subtitles字段
        if "subtitles" in self.cfg and self.cfg['subtitles'].strip():
            has_subtitle_file = True
            config.logger.info(f"[OK] 检测到subtitles字段，内容长度: {len(self.cfg['subtitles'])}")
        
        # 检查方式2：subtitle_file字段
        if "subtitle_file" in self.cfg and self.cfg['subtitle_file'].strip():
            subtitle_path = Path(self.cfg['subtitle_file'])
            if subtitle_path.exists():
                has_subtitle_file = True
                config.logger.info(f"[OK] 检测到字幕文件: {subtitle_path}")
        
        # 检查方式3：use_external_srt标志
        if self.cfg.get('use_external_srt', False):
            has_subtitle_file = True
            config.logger.info(f"[OK] 检测到use_external_srt标志")
        
        # 检查方式4：skip_recognition标志
        if self.cfg.get('skip_recognition', False):
            has_subtitle_file = True
            config.logger.info(f"[OK] 检测到skip_recognition标志")
        
        if has_subtitle_file:
            config.logger.info("🚫 检测到字幕文件，严格禁止使用识别模型")
            self.shoud_recogn = False
            
            # 如果有subtitles内容，写入源字幕文件
            if "subtitles" in self.cfg and self.cfg['subtitles'].strip():
                sub_file = self.cfg['source_sub']
                with open(sub_file, 'w', encoding="utf-8", errors="ignore") as f:
                    txt = re.sub(r':\d+\.\d+', lambda m: m.group().replace('.', ','),
                                 self.cfg['subtitles'].strip(), re.S | re.M)
                    f.write(txt)
                config.logger.info(f"[OK] 已写入源字幕文件: {sub_file}")
        else:
            config.logger.info("[OK] 未检测到字幕文件，允许使用识别模型")
            self.shoud_recogn = True
        config.logger.info(f"{self.cfg=}")
        # 获取set.ini配置
        config.settings = config.parse_init()
        # 禁止修改字幕
        self._signal(text="forbid", type="disabled_edit")

        # 开启一个线程读秒
        def runing():
            t = 0
            while not self.hasend:
                if self._exit():
                    return
                time.sleep(2)
                t += 2
                self._signal(text=f"{self.status_text} {t}s???{self.precent}", type="set_precent", nologs=True)

        threading.Thread(target=runing).start()

    ### 同原始语言相关，当原始语言变化或检测出结果时，需要修改==========
    # 原始语言代码
    def set_source_language(self, source_language_code=None,is_del=False):
        self.cfg['source_language'] = source_language_code
        source_code = self.cfg['source_language'] if self.cfg[
                                                         'source_language'] in config.langlist else config.rev_langlist.get(
            self.cfg['source_language'], None)
        if source_code:
            self.cfg['source_language_code'] = source_code
        # 检测字幕原始语言 - 修复语言代码错误
        if self.cfg['source_language_code'] != 'auto':
            detect_lang = get_audio_code(show_source=self.cfg['source_language_code'])
            # 修复常见的语言代码错误
            if detect_lang in ['ch', 'chi', 'cn']:
                detect_lang = 'zh'
            elif detect_lang == 'zh-cn' or detect_lang == 'zh-CN':
                detect_lang = 'zh'
            elif detect_lang and len(detect_lang) > 2 and detect_lang.startswith('zh'):
                detect_lang = 'zh'  # 所有zh开头的都改为zh
            self.cfg['detect_language'] = detect_lang
            print(f"[WEB] 检测语言代码: {self.cfg['source_language_code']} -> {detect_lang}")
        else:
            self.cfg['detect_language'] = 'auto'
        # 原始语言一定存在
        batch_mode = self.cfg.get('app_mode') == 'batch_processing'
        base_prefix = Path(self.cfg['noextname']).name if batch_mode else ''
        self.cfg['source_sub'] = (
			f"{self.cfg['target_dir']}/{base_prefix}_{self.cfg['source_language_code']}.srt"
			if batch_mode else f"{self.cfg['target_dir']}/{self.cfg['source_language_code']}.srt"
		)
        # 原始语言wav
        self.cfg['source_wav_output'] = (
			f"{self.cfg['target_dir']}/{base_prefix}_{self.cfg['source_language_code']}.m4a"
			if batch_mode else f"{self.cfg['target_dir']}/{self.cfg['source_language_code']}.m4a"
		)
        self.cfg['source_wav'] = f"{self.cfg['cache_folder']}/{self.cfg['source_language_code']}.m4a"

        if self.cfg['source_language_code'] != 'auto' and Path(f"{self.cfg['cache_folder']}/auto.m4a").exists():
            Path(f"{self.cfg['cache_folder']}/auto.m4a").rename(self.cfg['source_wav'])
        # [HOT] 严格检查：如果已经检测到字幕文件，绝对不允许覆盖识别设置
        if not hasattr(self, 'shoud_recogn') or self.shoud_recogn is None:
            # 只有在没有明确设置的情况下才默认需要识别
            self.shoud_recogn = True
            config.logger.info("[OK] 默认设置：需要语音识别")
        else:
            config.logger.info(f"[OK] 保持现有识别设置: {self.shoud_recogn}")
        # 作为识别音频
        self.cfg['shibie_audio'] = (
			f"{self.cfg['target_dir']}/{base_prefix}_shibie.wav" if batch_mode else f"{self.cfg['target_dir']}/shibie.wav"
		)

        # 目标语言代码
        target_code = self.cfg['target_language'] if self.cfg[
                                                         'target_language'] in config.langlist else config.rev_langlist.get(
            self.cfg['target_language'], None)
        if target_code:
            self.cfg['target_language_code'] = target_code

        # 目标语言字幕文件
        if self.cfg['target_language_code']:
            self.cfg['target_sub'] = (
				f"{self.cfg['target_dir']}/{base_prefix}_{self.cfg['target_language_code']}.srt"
				if batch_mode else f"{self.cfg['target_dir']}/{self.cfg['target_language_code']}.srt"
			)
            # 配音后的目标语言音频文件
            if batch_mode:
                self.cfg['target_wav_output'] = f"{self.cfg['target_dir']}/{base_prefix}_{self.cfg['target_language_code']}.m4a"
            else:
                self.cfg['target_wav_output'] = f"{self.cfg['target_dir']}/{self.cfg['target_language_code']}.m4a"
            self.cfg['target_wav'] = f"{self.cfg['cache_folder']}/target.m4a"

        # 是否需要翻译:存在目标语言代码并且不等于原始语言，并且不存在目标字幕文件，则需要翻译
        if self.cfg['target_language_code'] and self.cfg['target_language_code'] != self.cfg[
            'source_language_code']:
            self.shoud_trans = True

        # 如果原语言和目标语言相等，并且存在配音角色，则替换配音
        if self.cfg['voice_role'] != 'No' and self.cfg['source_language_code'] == self.cfg['target_language_code']:
            if batch_mode:
                self.cfg['target_wav_output'] = f"{self.cfg['target_dir']}/{base_prefix}_{self.cfg['target_language_code']}-dubbing.m4a"
            else:
                self.cfg['target_wav_output'] = f"{self.cfg['target_dir']}/{self.cfg['target_language_code']}-dubbing.m4a"
            self.cfg['target_wav'] = f"{self.cfg['cache_folder']}/target-dubbing.m4a"

        # 修复：强制删除所有相关字幕文件，确保重新处理
        # 删除源字幕文件，确保重新语音识别
        if Path(self.cfg['source_sub']).exists():
            print(f'🗑️ [set_source_language] 删除已存在的源字幕文件: {self.cfg["source_sub"]}')
            Path(self.cfg['source_sub']).unlink(missing_ok=True)
        
        # 删除目标字幕文件，确保重新翻译
        if self.cfg.get('target_sub') and Path(self.cfg['target_sub']).exists():
            print(f'🗑️ [set_source_language] 删除已存在的目标字幕文件: {self.cfg["target_sub"]}')
            Path(self.cfg['target_sub']).unlink(missing_ok=True)
        
        if is_del:
            self._unlink_size0(self.cfg['source_sub'])
            self._unlink_size0(self.cfg['target_sub'])
        if self.cfg['source_wav']:
            Path(self.cfg['source_wav']).unlink(missing_ok=True)
        if self.cfg['source_wav_output']:
            Path(self.cfg['source_wav_output']).unlink(missing_ok=True)
        if self.cfg['target_wav']:
            Path(self.cfg['target_wav']).unlink(missing_ok=True)
        if self.cfg['target_wav_output']:
            Path(self.cfg['target_wav_output']).unlink(missing_ok=True)
        if self.cfg['shibie_audio']:
            Path(self.cfg['shibie_audio']).unlink(missing_ok=True)

    # 预处理，分离音视频、分离人声等
    # 修改不规则的名字
    def prepare(self) -> None:
        if self._exit():
            return
        # 将原始视频分离为无声视频和音频
        self._split_wav_novicemp4()

    def _recogn_succeed(self) -> None:
        # 仅提取字幕
        self.precent += 5
        
        # [HOT] 【倒计时测试】- 后期要删除，做记号
        print("[HOT] 【倒计时测试】识别完成！如果看到这个消息，说明识别在2分钟内正常完成")
        self._signal(text="[HOT] 【倒计时测试】识别完成！如果看到这个消息，说明识别在2分钟内正常完成", type='info')
        
        if self.cfg['app_mode'] == 'tiqu':
            dest_name=f"{self.cfg['target_dir']}/{self.cfg['noextname']}"
            if not self.shoud_trans:
                self.hasend = True
                self.precent = 100
                dest_name+='.srt'
                shutil.copy2(self.cfg['source_sub'],dest_name)
                Path(self.cfg['source_sub']).unlink(missing_ok=True)
            else:
                dest_name+=f"-{self.cfg['source_language_code']}.srt"
                shutil.copy2(self.cfg['source_sub'],dest_name)
        self.status_text = config.transobj['endtiquzimu']


    # 开始识别
    def recogn(self) -> None:
        if self._exit():
            return
        
        # [HOT] 严格检查：如果检测到字幕文件，绝对不允许进行识别
        has_subtitle_file = False
        
        # 检查方式1：subtitles字段
        if "subtitles" in self.cfg and self.cfg['subtitles'].strip():
            has_subtitle_file = True
        
        # 检查方式2：subtitle_file字段
        if "subtitle_file" in self.cfg and self.cfg['subtitle_file'].strip():
            subtitle_path = Path(self.cfg['subtitle_file'])
            if subtitle_path.exists():
                has_subtitle_file = True
        
        # 检查方式3：use_external_srt标志
        if self.cfg.get('use_external_srt', False):
            has_subtitle_file = True
        
        # 检查方式4：skip_recognition标志
        if self.cfg.get('skip_recognition', False):
            has_subtitle_file = True
        
        if has_subtitle_file:
            config.logger.warning("🚫 检测到字幕文件，严格禁止使用识别模型，跳过识别阶段")
            self._signal(text="检测到字幕文件，跳过语音识别阶段", type='info')
            return
        
        if not self.shoud_recogn:
            config.logger.info("[OK] 识别已禁用，跳过识别阶段")
            return
        self.status_text = '开始识别创建字幕' if config.defaulelang=='zh' else 'Start to create subtitles'
        self.precent += 3
        self._signal(text=config.transobj["kaishishibie"])
        
        # [HOT] 【倒计时测试】- 后期要删除，做记号
        print("[HOT] 【倒计时测试】开始：2分钟倒计时启动")
        self._signal(text="[HOT] 【倒计时测试】开始：2分钟倒计时启动", type='info')
        
        # 启动倒计时线程
        import threading
        import time
        
        def countdown_timer():
            remaining_time = 120  # 2分钟 = 120秒
            while remaining_time > 0:
                if self._exit():
                    print("[HOT] 【倒计时测试】被中断")
                    return
                time.sleep(1)
                remaining_time -= 1
                if remaining_time % 30 == 0:  # 每30秒输出一次
                    print(f"[HOT] 【倒计时测试】剩余时间: {remaining_time}秒")
                    self._signal(text=f"[HOT] 【倒计时测试】剩余时间: {remaining_time}秒", type='info')
            
            print("[HOT] 【倒计时测试】时间到！如果看到这个消息，说明识别过程超过了2分钟")
            self._signal(text="[HOT] 【倒计时测试】时间到！如果看到这个消息，说明识别过程超过了2分钟", type='error')
        
        # 启动倒计时线程
        countdown_thread = threading.Thread(target=countdown_timer, daemon=True)
        countdown_thread.start()
        print("[HOT] 【倒计时测试】线程已启动")
        
        # 修复：强制重新进行语音识别，避免使用缓存的源字幕文件
        # 检查是否有明确要求使用现有源字幕的标志
        use_existing_source_sub = self.cfg.get('use_existing_source_sub', False)
        
        if use_existing_source_sub and tools.vail_file(self.cfg['source_sub']):
            print(f'用户明确要求使用现有源字幕文件: {self.cfg["source_sub"]}')
            self._recogn_succeed()
            return
        else:
            # 强制删除已存在的源字幕文件，确保重新识别
            if Path(self.cfg['source_sub']).exists():
                print(f'🗑️ 删除已存在的源字幕文件，强制重新识别: {self.cfg["source_sub"]}')
                Path(self.cfg['source_sub']).unlink(missing_ok=True)
        # 分离未完成，需等待
        if not tools.vail_file(self.cfg['source_wav']):
            error="分离音频失败，请检查日志或重试" if config.defaulelang=='zh' else "Failed to separate audio, please check the log or retry"
            self._signal(text=error, type='error')
            tools.send_notification(error, f'{self.cfg["basename"]}')
            self.hasend = True
            raise Exception(error)

        try:
            if not tools.vail_file(self.cfg['shibie_audio']):
                tools.conver_to_16k(self.cfg['source_wav'], self.cfg['shibie_audio'])
            # todo
            if self.cfg['remove_noise']:
                self.status_text='开始语音降噪处理，用时可能较久，请耐心等待' if config.defaulelang=='zh' else 'Starting to process speech noise reduction, which may take a long time, please be patient'
                self.cfg['shibie_audio']=remove_noise(self.cfg['shibie_audio'],f"{self.cfg['cache_folder']}/remove_noise.wav")
            self.status_text = '语音识别文字处理中' if config.defaulelang == 'zh' else 'Speech Recognition to Word Processing'
            
            if self.cfg['recogn_type']==Faster_Whisper_XXL:
                import subprocess,shutil
                cmd=[
                    config.settings.get('Faster_Whisper_XXL',''),
                    self.cfg['shibie_audio'],
                    "-f","srt"
                ]
                if self.cfg['detect_language']!='auto':
                    cmd.extend(['-l',self.cfg['detect_language'][:2]])
                cmd.extend(['--model',self.cfg['model_name'],'--output_dir',self.cfg['target_dir']])
                txt_file=Path(config.settings.get('Faster_Whisper_XXL','')).parent.as_posix()+'/pymimi_custom.txt'
                if Path(txt_file).exists():
                    cmd.extend(Path(txt_file).read_text(encoding='utf-8').strip().split(' '))
                
                while 1:
                    if not config.copying:
                        break
                    time.sleep(1)
                
                subprocess.run(cmd)
                outsrt_file=self.cfg['target_dir']+'/'+Path(self.cfg['shibie_audio']).stem+".srt"
                if outsrt_file!=self.cfg['source_sub']:
                    shutil.copy2(outsrt_file,self.cfg['source_sub'])
                    Path(outsrt_file).unlink(missing_ok=True)
                self._signal(text=Path(self.cfg['source_sub']).read_text(encoding='utf-8'), type='replace_subtitle')
            else:
                raw_subtitles = run_recogn(
                    # faster-whisper openai-whisper googlespeech
                    recogn_type=self.cfg['recogn_type'],
                    # 整体 预先 均等
                    split_type=self.cfg['split_type'],
                    uuid=self.uuid,
                    # 模型名
                    model_name=self.cfg['model_name'],
                    # 识别音频
                    audio_file=self.cfg['shibie_audio'],
                    detect_language=self.cfg['detect_language'],
                    cache_folder=self.cfg['cache_folder'],
                    is_cuda=self.cfg['cuda'],
                    subtitle_type=self.cfg.get('subtitle_type', 0),
                    target_code=self.cfg['target_language_code'] if self.shoud_trans else None,
                    inst=self)
                if self._exit():
                    return
                if not raw_subtitles or len(raw_subtitles) < 1:
                    raise Exception(
                        self.cfg['basename'] + config.transobj['recogn result is empty'].replace('{lang}',  self.cfg['source_language']))
                if isinstance(raw_subtitles,tuple):
                    self._save_srt_target(raw_subtitles[0], self.cfg['source_sub'])
                    self.source_srt_list = raw_subtitles[0]
                    if len(raw_subtitles)==2:
                        self._save_srt_target(raw_subtitles[1], self.cfg['target_sub'])
                else:
                    self._save_srt_target(raw_subtitles, self.cfg['source_sub'])
                    self.source_srt_list = raw_subtitles
            self._recogn_succeed()

            
        except Exception as e:
            msg = f'{str(e)}{str(e.args)}'
            if re.search(r'cub[a-zA-Z0-9_.-]+?\.dll', msg, re.I | re.M) is not None:
                msg = f'【缺少cuBLAS.dll】请点击菜单栏-帮助/支持-下载cublasxx.dll,或者切换为openai模型 {msg} ' if config.defaulelang == 'zh' else f'[missing cublasxx.dll] Open menubar Help&Support->Download cuBLASxx.dll or use openai model {msg}'
            elif re.search(r'out\s+?of.*?memory', msg, re.I):
                msg = f'显存不足，请使用较小模型，比如 tiny/base/small {msg}' if config.defaulelang == 'zh' else f'Insufficient video memory, use a smaller model such as tiny/base/small {msg}'
            elif re.search(r'cudnn', msg, re.I):
                msg = f'cuDNN错误，请尝试升级显卡驱动，重新安装CUDA12.x和cuDNN9 {msg}' if config.defaulelang == 'zh' else f'cuDNN error, please try upgrading the graphics card driver and reinstalling CUDA12.x and cuDNN9 {msg}'
            elif re.search(r'没有识别到任何说话声', msg, re.I):
                import sys
                if sys.platform == 'darwin':
                    msg = f'Mac系统上没有检测到语音。可能原因：1.输入文件没有语音 2.Mac系统兼容性问题。请尝试：1.检查输入文件是否有语音 2.使用较小的模型(tiny) 3.确保已安装samplerate库' if config.defaulelang == 'zh' else f'No speech detected on Mac system. Possible reasons: 1.Input file has no speech 2.Mac system compatibility issue. Try: 1.Check if input file has speech 2.Use smaller model(tiny) 3.Make sure samplerate library is installed'
                else:
                    msg = f'没有识别到任何说话声，请检查输入文件是否有语音' if config.defaulelang == 'zh' else f'No speech detected, please check if the input file has speech'
            self.hasend = True
            self._signal(text=msg, type='error')
            tools.send_notification(str(e), f'{self.cfg["basename"]}')
            raise

    def trans(self) -> None:
        if self._exit():
            return
        if not self.shoud_trans:
            return
        self.status_text = config.transobj['starttrans']

        # 修复：强制重新翻译，避免不同视频使用相同的缓存结果
        # 检查是否有明确要求使用现有字幕的标志
        use_existing_subtitles = self.cfg.get('use_existing_subtitles', False)
        
        if use_existing_subtitles and self._srt_vail(self.cfg['target_sub']):
            print(f'用户明确要求使用现有字幕文件==')
            # 判断已存在的字幕文件中是否存在有效字幕纪录
            # 通知前端替换字幕
            self._signal(
                text=Path(self.cfg['target_sub']).read_text(encoding="utf-8", errors="ignore"),
                type='replace_subtitle'
            )
            return
        else:
            # 强制删除已存在的目标字幕文件，确保重新翻译
            if Path(self.cfg['target_sub']).exists():
                print(f'🗑️ 删除已存在的目标字幕文件，强制重新翻译: {self.cfg["target_sub"]}')
                Path(self.cfg['target_sub']).unlink(missing_ok=True)
        try:
            # 开始翻译,从目标文件夹读取原始字幕
            rawsrt = tools.get_subtitle_from_srt(self.cfg['source_sub'], is_file=True)
            self.status_text = config.transobj['kaishitiquhefanyi']
            target_srt = run_trans(
                translate_type=self.cfg['translate_type'],
                text_list=copy.deepcopy(rawsrt),
                inst=self,
                uuid=self.uuid,
                source_code=self.cfg['source_language_code'],
                target_code=self.cfg['target_language_code']
            )
            #

            # 修复：只在特定条件下使用字幕时间轴对齐
            # 条件1：用户上传了外部字幕文件
            # 条件2：没有设置任何调速参数
            use_external_srt = self.cfg.get('use_external_srt', False)
            has_speed_adjustment = (
                self.cfg.get('voice_autorate', False) or 
                self.cfg.get('video_autorate', False) or 
                str(self.cfg.get('voice_rate', '+0%')).replace('%', '').replace('+', '') != '0'
            )
            
            print(f"[SEARCH] 调试字幕对齐条件:")
            print(f"   📄 使用外部字幕: {use_external_srt}")
            print(f"   🏃 有调速设置: {has_speed_adjustment}")
            print(f"   [MELODY] 语音速度: {self.cfg.get('voice_rate', '+0%')}")
            print(f"   [CINEMA] 音频调速: {self.cfg.get('voice_autorate', False)}")
            print(f"   📺 视频调速: {self.cfg.get('video_autorate', False)}")
            
            # [CONFIG] 修复：直接使用翻译结果，避免语序问题
            print("[OK] 直接使用翻译结果，保持正确语序")
            
            # [CONFIG] 修复：添加None检查，防止程序被停止时的崩溃
            if target_srt is None:
                self.status_text = "[ERROR] 翻译过程被中断或失败"
                self.error = "翻译过程返回了空结果，可能是由于程序被停止或翻译失败"
                config.logger.error(f"翻译返回None: 可能原因 - 程序被停止或翻译通道错误")
                return
                
            self._save_srt_target(target_srt, self.cfg['target_sub'])

            # 仅提取，该名字删原
            if self.cfg['app_mode'] == 'tiqu':
                shutil.copy2(self.cfg['target_sub'],
                             f"{self.cfg['target_dir']}/{self.cfg['noextname']}.srt")
                if self.cfg.get('copysrt_rawvideo'):
                    p=Path(self.cfg['name'])
                    shutil.copy2(self.cfg['target_sub'],f'{p.parent.as_posix()}/{p.stem}.srt')
                Path(self.cfg['source_sub']).unlink(missing_ok=True)
                Path(self.cfg['target_sub']).unlink(missing_ok=True)
                self.hasend = True
                self.precent = 100
        except Exception as e:
            self.hasend = True
            error_msg = str(e)
            config.logger.error(f"配音阶段出错: {error_msg}", exc_info=True)
            
            # 详细的错误分析
            if "target_wav" in error_msg:
                config.logger.error(f"目标音频文件路径: {self.cfg.get('target_wav', 'None')}")
                config.logger.error(f"目标音频文件是否存在: {Path(self.cfg.get('target_wav', '')).exists() if self.cfg.get('target_wav') else False}")
            
            self._signal(text=f"配音阶段出错: {error_msg}", type='error')
            tools.send_notification(str(e), f'{self.cfg["basename"]}')
            raise
        self.status_text = config.transobj['endtrans']


    def dubbing(self) -> None:
        if self._exit():
            return
        if self.cfg['app_mode'] == 'tiqu':
            self.precent = 100
            return
        if not self.shoud_dubbing:
            return

        self.status_text = config.transobj['kaishipeiyin']
        self.precent += 3
        try:
            if self.cfg['voice_role']=='clone' and self.cfg['tts_type']==ELEVENLABS_TTS:
                if (self.cfg['source_language_code'] !='auto' and self.cfg['source_language_code'][:2] not in config.ELEVENLABS_CLONE) or (self.cfg['target_language_code'][:2] not in config.ELEVENLABS_CLONE):
                    self.hasend = True
                    raise Exception('ElevenLabs: Cloning of the selected language is not supported')
                

                self.ignore_align=True
                from videotrans.tts._elevenlabs import ElevenLabsClone
                ElevenLabsClone(self.cfg['source_wav'],self.cfg['target_wav'],self.cfg['source_language_code'],self.cfg['target_language_code']).run()
            else:
                self._tts()
        except Exception as e:
            self.hasend = True
            error_msg = str(e)
            config.logger.error(f"配音阶段出错: {error_msg}", exc_info=True)
            
            # 详细的错误分析
            if "target_wav" in error_msg:
                config.logger.error(f"目标音频文件路径: {self.cfg.get('target_wav', 'None')}")
                config.logger.error(f"目标音频文件是否存在: {Path(self.cfg.get('target_wav', '')).exists() if self.cfg.get('target_wav') else False}")
            
            self._signal(text=f"配音阶段出错: {error_msg}", type='error')
            tools.send_notification(str(e), f'{self.cfg["basename"]}')
            raise


    def align(self) -> None:
        if self._exit():
            return
        if self.cfg['app_mode'] == 'tiqu':
            self.precent = 100
            return

        # [HOT] 修复：强制启用调速处理，确保在subtitle_based模式下也能正常进行调速
        # 检查是否需要调速处理
        needs_speed_adjustment = (
            self.shoud_dubbing and 
            (self.cfg.get('voice_autorate', True) or self.cfg.get('video_autorate', True))
        )
        
        if not needs_speed_adjustment:
            config.logger.info("[CONFIG] 调速处理已禁用，跳过调速阶段")
            return

        # [HOT] 强制重置ignore_align，确保调速处理不被跳过
        self.ignore_align = False
        config.logger.info("[HOT] 强制启用调速处理，重置ignore_align=False")

        self.status_text = config.transobj['duiqicaozuo']
        self.precent += 3
        if self.cfg['voice_autorate'] or self.cfg['video_autorate']:
            self.status_text = '精确音频调速对齐阶段' if config.defaulelang == 'zh' else 'Precise audio speed alignment stage'
        try:
            # [AIM] 精确调速：严格按照原始字幕时间轴进行配音
            # 从配置文件中读取调速设置
            voice_autorate = self.cfg.get('voice_autorate', config.settings.get('voice_autorate', True))
            video_autorate = self.cfg.get('video_autorate', config.settings.get('video_autorate', True))
            
            config.logger.info(f"[AIM] 精确调速检查: voice_autorate={voice_autorate}, video_autorate={video_autorate}")
            
            # 确保视频文件准备就绪
            if video_autorate or self.cfg['append_video']:
                tools.is_novoice_mp4(self.cfg['novoice_mp4'], self.cfg['noextname'])
            
            # [HOT] 传递智能调速配置到全局配置
            config.use_smart_speed_adjustment = self.cfg.get('use_smart_speed_adjustment', True)
            config.fill_empty_segments_with_background = self.cfg.get('fill_empty_segments_with_background', True)
            config.dynamic_video_segment_adjustment = self.cfg.get('dynamic_video_segment_adjustment', True)
            config.disable_voice_interval = self.cfg.get('disable_voice_interval', False)
            
            config.logger.info(f"[CONFIG] 传递智能调速配置:")
            config.logger.info(f"   - 智能调速: {config.use_smart_speed_adjustment}")
            config.logger.info(f"   - 背景音频填充: {config.fill_empty_segments_with_background}")
            config.logger.info(f"   - 动态视频调整: {config.dynamic_video_segment_adjustment}")
            config.logger.info(f"   - 禁用配音间隔: {config.disable_voice_interval}")
            
            # 使用新的精确调速处理器
            rate_inst = PreciseSpeedRate(
                queue_tts=self.queue_tts,
                uuid=self.uuid,
                novoice_mp4=self.cfg['novoice_mp4'],
                source_sub=self.cfg.get('source_sub', ''),
                target_sub=self.cfg.get('target_sub', ''),
                cache_folder=self.cfg['cache_folder']
            )
            
            # [HOT] 设置原始视频路径
            rate_inst.set_original_video_path(self.cfg['name'])
            config.logger.info(f"[MELODY] 设置原始视频路径: {self.cfg['name']}")
            
            success = rate_inst.run()
            output_files = {}  # 初始化输出文件字典
            if success:
                config.logger.info("[AIM] 精确调速处理成功")
                # 获取输出文件路径
                output_files = rate_inst.get_output_files()
                
                # 更新配置文件中的路径
                if output_files.get('audio'):
                    self.cfg['target_wav'] = output_files['audio']
                    config.logger.info(f"更新音频文件路径: {self.cfg['target_wav']}")
                
                if output_files.get('video'):
                    self.cfg['novoice_mp4'] = output_files['video']
                    config.logger.info(f"更新视频文件路径: {self.cfg['novoice_mp4']}")
                
                if output_files.get('subtitle'):
                    # [HOT] 修复：确保精确调速生成的字幕文件覆盖原始字幕文件
                    precise_subtitle = output_files['subtitle']
                    original_target_sub = self.cfg['target_sub']
                    
                    # 如果精确调速生成的字幕文件存在，则复制到原始位置
                    if Path(precise_subtitle).exists():
                        config.logger.info(f"复制精确调速字幕文件: {precise_subtitle} -> {original_target_sub}")
                        shutil.copy2(precise_subtitle, original_target_sub)
                        config.logger.info(f"更新字幕文件路径: {original_target_sub}")
                    else:
                        config.logger.warning(f"精确调速字幕文件不存在: {precise_subtitle}")
                        self.cfg['target_sub'] = precise_subtitle
                        config.logger.info(f"更新字幕文件路径: {self.cfg['target_sub']}")
                
                # 更新视频总时长
                try:
                    self.video_time = tools.get_video_duration(self.cfg['novoice_mp4'])
                    config.logger.info(f"更新视频总时长: {self.video_time}ms")
                except Exception as e:
                    config.logger.warning(f"获取视频时长失败: {str(e)}")
            else:
                config.logger.warning("[AIM] 精确调速处理失败：将使用原始音频和视频")
                # 如果精确调速失败，尝试合并TTS分段音频
                if not tools.vail_file(self.cfg['target_wav']):
                    config.logger.info("尝试合并TTS分段音频...")
                    self._merge_tts_segments()
            
            # 更新字幕（如果精确调速没有生成新的字幕）
            if not success or not output_files.get('subtitle'):
                config.logger.warning("[WARN] 精确调速未生成字幕文件，跳过字幕更新")
                # [HOT] 删除旧的字幕生成逻辑，避免使用原始时间轴
                # 字幕应该由精确调速系统根据处理后的音频片段生成
                pass
        except Exception as e:
            self.hasend = True
            error_msg = str(e)
            config.logger.error(f"精确调速阶段出错: {error_msg}", exc_info=True)
            
            # 详细的错误分析
            if "target_wav" in error_msg:
                config.logger.error(f"目标音频文件路径: {self.cfg.get('target_wav', 'None')}")
                config.logger.error(f"目标音频文件是否存在: {Path(self.cfg.get('target_wav', '')).exists() if self.cfg.get('target_wav') else False}")
            
            self._signal(text=f"精确调速阶段出错: {error_msg}", type='error')
            tools.send_notification(str(e), f'{self.cfg["basename"]}')
            raise

        # 成功后，如果存在 音量，则调节音量
        if self.cfg['tts_type'] not in [EDGE_TTS,AZURE_TTS] and self.cfg['volume']!='+0%' and tools.vail_file(self.cfg['target_wav']):
            volume=self.cfg['volume'].replace('%','').strip()
            try:
                volume=1+float(volume)/100
                tmp_name=self.cfg['cache_folder']+f'/volume-{volume}-{Path(self.cfg["target_wav"]).name}'
                tools.runffmpeg(['-y','-i',self.cfg['target_wav'],'-af',f"volume={volume}",tmp_name])
            except:
                pass
            else:
                shutil.copy2(tmp_name,self.cfg['target_wav'])

    # 将 视频、音频、字幕合成
    def assembling(self) -> None:
        if self._exit():
            return
        if self.cfg['app_mode'] == 'tiqu':
            self.precent = 100
            return
        if not self.shoud_hebing:
            self.precent = 100
            return
        if self.precent < 95:
            self.precent += 3
        self.status_text = config.transobj['kaishihebing']
        try:
            self._join_video_audio_srt()
        except Exception as e:
            self.hasend = True
            error_msg = str(e)
            config.logger.error(f"配音阶段出错: {error_msg}", exc_info=True)
            
            # 详细的错误分析
            if "target_wav" in error_msg:
                config.logger.error(f"目标音频文件路径: {self.cfg.get('target_wav', 'None')}")
                config.logger.error(f"目标音频文件是否存在: {Path(self.cfg.get('target_wav', '')).exists() if self.cfg.get('target_wav') else False}")
            
            self._signal(text=f"配音阶段出错: {error_msg}", type='error')
            tools.send_notification(str(e), f'{self.cfg["basename"]}')
            raise
        self.precent = 100

    # 收尾，根据 output和 linshi_output是否相同，不相同，则移动
    def task_done(self) -> None:
        """任务完成后的处理"""
        # 正常完成仍是 ing，手动停止变为 stop
        self.hasend = True
        self.precent = 100
        self._signal(text=f"{self.cfg['name']}", type='succeed')
        tools.send_notification(config.transobj['Succeed'], f"{self.cfg['basename']}")
        
        try:
            # 清理临时文件
            if 'shound_del_name' in self.cfg:
                Path(self.cfg['shound_del_name']).unlink(missing_ok=True)
            
            # [FIX] 修复输出目录问题：确保文件输出到用户选择的目录
            self._ensure_final_output()
            
        except Exception as e:
            config.logger.error(f"任务完成处理失败: {e}")
    
    def _ensure_final_output(self):
        """确保最终文件输出到用户选择的目录（若已在用户目录下，直接跳过复制仅校验）。"""
        try:
            user_output_dir = self.cfg.get('user_output_dir') or self.cfg.get('target_dir')
            user_output_path = Path(user_output_dir).resolve()
            target_dir_path = Path(self.cfg.get('target_dir', user_output_dir)).resolve()
            user_output_path.mkdir(parents=True, exist_ok=True)
            
            # 若目标目录已经在用户输出目录之内（例如批量模式 user_output_dir/输出），跳过复制
            already_in_user_dir = False
            try:
                already_in_user_dir = target_dir_path.is_relative_to(user_output_path)
            except Exception:
                # 兼容旧Python：手工判断
                already_in_user_dir = str(target_dir_path).startswith(str(user_output_path))
            
            if already_in_user_dir:
                config.logger.info(f"[OUTPUT] 目标目录已在用户输出目录内: {target_dir_path}，跳过复制")
                # 基础校验
                for p in [self.cfg.get('targetdir_mp4'), self.cfg.get('target_sub'), self.cfg.get('target_wav_output')]:
                    if p and Path(p).exists():
                        config.logger.info(f"[OUTPUT] 已生成: {p}")
                    else:
                        if p:
                            config.logger.warning(f"[OUTPUT] 期望生成但缺失: {p}")
                return
            
            # 否则执行复制（兼容非规范任务）
            files_to_copy = []
            if self.cfg.get('targetdir_mp4') and Path(self.cfg['targetdir_mp4']).exists():
                files_to_copy.append(('video', self.cfg['targetdir_mp4'], user_output_path / Path(self.cfg['targetdir_mp4']).name))
            if self.cfg.get('target_sub') and Path(self.cfg['target_sub']).exists():
                files_to_copy.append(('subtitle', self.cfg['target_sub'], user_output_path / Path(self.cfg['target_sub']).name))
            if self.cfg.get('target_wav_output') and Path(self.cfg['target_wav_output']).exists():
                files_to_copy.append(('audio', self.cfg['target_wav_output'], user_output_path / Path(self.cfg['target_wav_output']).name))
            if self.cfg.get('source_sub') and Path(self.cfg['source_sub']).exists():
                files_to_copy.append(('source_subtitle', self.cfg['source_sub'], user_output_path / Path(self.cfg['source_sub']).name))
            
            copied_files = []
            for file_type, src_path, dest_path in files_to_copy:
                try:
                    if Path(src_path).exists():
                        if dest_path.exists():
                            dest_path.unlink()
                        shutil.copy2(src_path, dest_path)
                        if dest_path.exists():
                            src_size = Path(src_path).stat().st_size
                            dest_size = dest_path.stat().st_size
                            if src_size == dest_size:
                                copied_files.append(str(dest_path))
                                config.logger.info(f"[OUTPUT] 成功复制{file_type}文件: {dest_path}")
                            else:
                                config.logger.error(f"[OUTPUT] 文件大小不匹配: {src_size} vs {dest_size}")
                        else:
                            config.logger.error(f"[OUTPUT] 复制后文件不存在: {dest_path}")
                    else:
                        config.logger.warning(f"[OUTPUT] 源文件不存在: {src_path}")
                except Exception as e:
                    config.logger.error(f"[OUTPUT] 复制{file_type}文件失败: {e}")
            
            if copied_files:
                config.logger.info(f"[OUTPUT] 成功复制{len(copied_files)}个文件到用户输出目录: {user_output_dir}")
            else:
                config.logger.info("[OUTPUT] 未复制任何文件（可能已直接输出到用户目录）")
        except Exception as e:
            config.logger.error(f"[OUTPUT] 确保输出失败: {e}")

    # [RESTORE] 恢复被意外删除的方法
    def _split_wav_novicemp4(self) -> None:
        """分离音频和novoice.mp4"""
        # 不是提取字幕时，需要分离出视频
        if self.cfg['app_mode'] not in ['tiqu']:
            config.queue_novice[self.cfg['noextname']] = 'ing'
            threading.Thread(
                target=tools.split_novoice_byraw,
                args=(self.cfg['name'],
                      self.cfg['novoice_mp4'],
                      self.cfg['noextname'],
                      "copy" if self.is_copy_video else f"libx{self.video_codec_num}")).start()
            if not self.is_copy_video:
                self.status_text = '视频需要转码，耗时可能较久..' if config.defaulelang == 'zh' else 'Video needs transcoded and take a long time..'
        else:
            config.queue_novice[self.cfg['noextname']] = 'end'

        # 添加是否保留背景选项
        if self.cfg['is_separate']:
            try:
                self._signal(text=config.transobj['Separating background music'])
                self.status_text = config.transobj['Separating background music']
                tools.split_audio_byraw(
                    self.cfg['name'],
                    self.cfg['source_wav'],
                    True,
                    uuid=self.uuid)
            except Exception as e:
                pass
            finally:
                if not tools.vail_file(self.cfg['vocal']):
                    # 分离失败
                    self.cfg['instrument'] = None
                    self.cfg['vocal'] = None
                    self.cfg['is_separate'] = False
                    self.shoud_separate = False
                elif self.shoud_recogn:
                    # 需要识别时
                    # 分离成功后转为16k待识别音频
                    tools.conver_to_16k(self.cfg['vocal'], self.cfg['shibie_audio'])
        
        # 不分离，或分离失败
        if not self.cfg['is_separate']:
            try:
                self.status_text = config.transobj['kaishitiquyinpin']
                tools.split_audio_byraw(self.cfg['name'], self.cfg['source_wav'])
                # 需要识别
                if self.shoud_recogn:
                    tools.conver_to_16k(self.cfg['source_wav'], self.cfg['shibie_audio'])
            except Exception as e:
                self._signal(text=str(e), type='error')
                raise
        
        if self.cfg['source_wav']:
            shutil.copy2(self.cfg['source_wav'], self.cfg['target_dir']+f"/{os.path.basename(self.cfg['source_wav'])}")
        self.status_text = config.transobj['endfenliyinpin']

    # 最终合成视频 source_mp4=原始mp4视频文件，noextname=无扩展名的视频文件名字
    def _join_video_audio_srt(self) -> None:
        if self._exit():
            return
        if not self.shoud_hebing:
            return True

        # 判断novoice_mp4是否完成
        tools.is_novoice_mp4(self.cfg['novoice_mp4'], self.cfg['noextname'])
        config.logger.info(f"准备视频合成，无声视频文件: {self.cfg['novoice_mp4']}, 是否存在: {Path(self.cfg['novoice_mp4']).exists()}")

        # [PATH_FIX] 使用智能音频文件查找逻辑
        target_audio_file = self._find_audio_file_smart()
        
        if not target_audio_file:
            config.logger.error("[PATH_FIX] 无法找到有效的音频文件，跳过视频合成")
            return

        # 验证音频文件
        try:
            audio_duration = tools.get_audio_time(target_audio_file)
            config.logger.info(f"[FIX] 音频文件验证成功: {target_audio_file}, 时长: {audio_duration}秒")
        except Exception as e:
            config.logger.error(f"[FIX] 音频文件验证失败: {e}")
            return

        # [CONFIG] 修复：默认不嵌入字幕，除非用户明确选择
        subtitles_file, subtitle_langcode = None, None
        if self.cfg['subtitle_type'] > 0:
            # 检查是否是批量处理或字幕文件处理模式
            is_batch_processing = self.cfg.get('app_mode') == 'batch_processing'
            is_subtitle_based = self.cfg.get('app_mode') == 'subtitle_based'
            use_external_srt = self.cfg.get('use_external_srt', False)
            
            # 如果是批量处理或字幕文件处理，默认不嵌入字幕
            if is_batch_processing or is_subtitle_based or use_external_srt:
                config.logger.info("[CONFIG] 批量处理/字幕文件模式：默认不嵌入字幕到视频中")
                self.cfg['subtitle_type'] = 0  # 强制设置为不嵌入字幕
            else:
                subtitles_file, subtitle_langcode = self._process_subtitles()
                config.logger.info(f"处理字幕文件: {subtitles_file}, 语言代码: {subtitle_langcode}")

        self.precent = 90 if self.precent < 90 else self.precent
        # 添加背景音乐
        self._back_music()
        # 重新嵌入分离出的背景音
        self._separate()
        # 有配音 延长视频或音频对齐
        self._append_video()
        
        # [HOT] 新增：增强视频音频对齐校验
        if self.shoud_dubbing and tools.vail_file(target_audio_file):
            self._enhanced_video_audio_validation()

        self.precent = min(max(90, self.precent), 90)

        protxt = config.TEMP_DIR + f"/compose{time.time()}.txt"
        threading.Thread(target=self._hebing_pro, args=(protxt,)).start()

        # 确保目标目录存在
        Path(self.cfg['target_dir']).mkdir(parents=True, exist_ok=True)
        # 确保目标文件的目录存在
        Path(self.cfg['targetdir_mp4']).parent.mkdir(parents=True, exist_ok=True)
        
        # 字幕嵌入时进入视频目录下
        video_dir = Path(self.cfg['novoice_mp4']).parent.resolve()
        os.chdir(video_dir)
        config.logger.info(f"切换到视频目录: {video_dir}")
        
        if tools.vail_file(target_audio_file):
            shutil.copy2(target_audio_file, self.cfg['target_wav_output'])
            config.logger.info(f"已复制音频文件: {target_audio_file} -> {self.cfg['target_wav_output']}")
        
        try:
            self.status_text = '视频+字幕+配音合并中' if config.defaulelang == 'zh' else 'Video + Subtitles + Dubbing in merge'
            config.logger.info(f"开始合成视频，输出路径: {self.cfg['targetdir_mp4']}")
            
            # [ENHANCED] 增强音频文件验证
            if not target_audio_file or not Path(target_audio_file).exists():
                config.logger.error(f"[ENHANCED] 音频文件不存在或无效: {target_audio_file}")
                raise Exception(f"音频文件不存在或无效: {target_audio_file}")
            
            # 验证音频文件大小
            audio_size = Path(target_audio_file).stat().st_size
            if audio_size == 0:
                config.logger.error(f"[ENHANCED] 音频文件大小为0字节: {target_audio_file}")
                raise Exception(f"音频文件大小为0字节: {target_audio_file}")
            
            config.logger.info(f"[ENHANCED] 音频文件验证通过: {target_audio_file}, 大小: {audio_size} 字节")
            
            # [CONFIG] 修复：根据字幕类型决定是否嵌入字幕
            if self.cfg['voice_role'] != 'No' and self.cfg['subtitle_type'] > 0:
                if self.cfg['subtitle_type'] in [1, 3]:
                    self._signal(text=config.transobj['peiyin-yingzimu'])
                    config.logger.info("使用配音+硬字幕模式")
                    # 需要配音+硬字幕
                    ffmpeg_cmd = [
                        "-y",
                        "-progress",
                        protxt,
                        "-i",
                        self.cfg['novoice_mp4'],
                        "-i",
                        Path(target_audio_file).as_posix(),
                        "-c:v",
                        f"libx{self.video_codec_num}",
                        "-c:a",
                        "aac",
                        "-b:a",
                        "192k",
                        "-vf",
                        f"subtitles={subtitles_file}",
                        "-movflags",
                        "+faststart",
                        '-crf',
                        f'{config.settings["crf"]}',
                        '-preset',
                        config.settings['preset'],
                        Path(self.cfg['targetdir_mp4']).as_posix()
                    ]
                    config.logger.info(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}")
                    success = self._execute_ffmpeg_with_retry(ffmpeg_cmd, "配音+硬字幕")
                    if not success:
                        raise Exception("配音+硬字幕模式FFmpeg执行失败")
                else:
                    # 配音+软字幕
                    self._signal(text=config.transobj['peiyin-ruanzimu'])
                    config.logger.info("使用配音+软字幕模式")
                    ffmpeg_cmd = [
                        "-y",
                        "-progress",
                        protxt,
                        "-i",
                        self.cfg['novoice_mp4'],
                        "-i",
                        Path(target_audio_file).as_posix(),
                        "-i",
                        subtitles_file,
                        "-c:v",
                        "copy",
                        "-c:a",
                        "aac",
                        "-c:s",
                        "mov_text",
                        "-metadata:s:s:0",
                        f"language={subtitle_langcode}",
                        "-b:a",
                        "192k",
                        "-movflags",
                        "+faststart",
                        Path(self.cfg['targetdir_mp4']).as_posix()
                    ]
                    config.logger.info(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}")
                    success = self._execute_ffmpeg_with_retry(ffmpeg_cmd, "配音+软字幕")
                    if not success:
                        raise Exception("配音+软字幕模式FFmpeg执行失败")
            elif self.cfg['voice_role'] != 'No':
                # 有配音无字幕 - 这是默认模式
                self._signal(text=config.transobj['onlypeiyin'])
                config.logger.info("使用仅配音模式（默认）")
                ffmpeg_cmd = [
                    "-y",
                    "-progress",
                    protxt,
                    "-i",
                    self.cfg['novoice_mp4'],
                    "-i",
                    Path(target_audio_file).as_posix(),
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-movflags",
                    "+faststart",
                    Path(self.cfg['targetdir_mp4']).as_posix()
                ]
                config.logger.info(f"执行ffmpeg命令: {' '.join(ffmpeg_cmd)}")
                success = self._execute_ffmpeg_with_retry(ffmpeg_cmd, "仅配音")
                if not success:
                    raise Exception("仅配音模式FFmpeg执行失败")
            # 硬字幕无配音  原始 wav 合并
            elif self.cfg['subtitle_type'] in [1, 3]:
                self._signal(text=config.transobj['onlyyingzimu'])
                config.logger.info("使用仅硬字幕模式")
                cmd = [
                    "-y",
                    "-progress",
                    protxt,
                    "-i",
                    self.cfg['novoice_mp4']
                ]
                if tools.vail_file(self.cfg['source_wav']):
                    cmd.append('-i')
                    cmd.append(Path(self.cfg['source_wav']).as_posix())
                    config.logger.info(f"添加原始音频: {self.cfg['source_wav']}")

                cmd.append('-c:v')
                cmd.append(f'libx{self.video_codec_num}')
                if tools.vail_file(self.cfg['source_wav']):
                    cmd.append('-c:a')
                    cmd.append('aac')
                cmd += [
                    "-b:a",
                    "192k",
                    "-vf",
                    f"subtitles={subtitles_file}",
                    "-movflags",
                    "+faststart",
                    '-crf',
                    f'{config.settings["crf"]}',
                    '-preset',
                    config.settings['preset'],
                    Path(self.cfg['targetdir_mp4']).as_posix(),
                ]
                config.logger.info(f"执行ffmpeg命令: {' '.join(cmd)}")
                success = self._execute_ffmpeg_with_retry(cmd, "仅硬字幕")
                if not success:
                    raise Exception("仅硬字幕模式FFmpeg执行失败")
            elif self.cfg['subtitle_type'] in [2, 4]:
                # 无配音软字幕
                self._signal(text=config.transobj['onlyruanzimu'])
                config.logger.info("使用仅软字幕模式")
                # 原视频
                cmd = [
                    "-y",
                    "-progress",
                    protxt,
                    "-i",
                    self.cfg['novoice_mp4']
                ]
                # 原配音流
                if tools.vail_file(self.cfg['source_wav']):
                    cmd.append("-i")
                    cmd.append(Path(self.cfg['source_wav']).as_posix())
                    config.logger.info(f"添加原始音频: {self.cfg['source_wav']}")
                # 目标字幕流
                cmd += [
                    "-i",
                    subtitles_file,
                    "-c:v",
                    "copy"
                ]
                if tools.vail_file(self.cfg['source_wav']):
                    cmd.append('-c:a')
                    cmd.append('aac')
                cmd += [
                    "-c:s",
                    "mov_text",
                    "-metadata:s:s:0",
                    f"language={subtitle_langcode}",
                    "-b:a",
                    "192k",
                    "-movflags",
                    "+faststart",
                    Path(self.cfg['targetdir_mp4']).as_posix()
                ]
                config.logger.info(f"执行ffmpeg命令: {' '.join(cmd)}")
                success = self._execute_ffmpeg_with_retry(cmd, "仅软字幕")
                if not success:
                    raise Exception("仅软字幕模式FFmpeg执行失败")
            else:
                # [CONFIG] 修复：默认模式 - 仅视频，不嵌入字幕
                self._signal(text="仅处理视频，不嵌入字幕")
                config.logger.info("使用默认模式：仅处理视频，不嵌入字幕")
                cmd = [
                    "-y",
                    "-progress",
                    protxt,
                    "-i",
                    self.cfg['novoice_mp4']
                ]
                if tools.vail_file(self.cfg['source_wav']):
                    cmd.append('-i')
                    cmd.append(Path(self.cfg['source_wav']).as_posix())
                    cmd.append('-c:a')
                    cmd.append('aac')
                    cmd.append("-b:a")
                    cmd.append("192k")
                
                cmd += [
                    "-c:v",
                    "copy",
                    "-movflags",
                    "+faststart",
                    Path(self.cfg['targetdir_mp4']).as_posix()
                ]
                config.logger.info(f"执行ffmpeg命令: {' '.join(cmd)}")
                success = self._execute_ffmpeg_with_retry(cmd, "仅视频")
                if not success:
                    raise Exception("仅视频模式FFmpeg执行失败")

        except Exception as e:
            config.logger.exception(f"视频合成失败: {str(e)}", exc_info=True)
            # [ENHANCED] 尝试清理失败的文件
            self._cleanup_failed_output()
            raise Exception(f"视频合成失败: {str(e)}")

        # [ENHANCED] 增强视频文件验证
        self._validate_output_video()

        self._signal(text=f"{self.cfg['targetdir_mp4']}")
        config.logger.info(f"{self.cfg['targetdir_mp4']}")
        try:
            tools.send_notification(f"处理完成", f'{self.cfg["basename"]}')
        except:
            pass
        config.logger.info("清理完成")
        try:
            os.chdir(config.ROOT_DIR)
            config.logger.info(f"切回到程序根目录: {config.ROOT_DIR}")
        except Exception as _e:
            config.logger.warning(f"切回ROOT_DIR失败: {_e}")

    def _execute_ffmpeg_with_retry(self, cmd: List[str], mode_name: str, max_retries: int = 3) -> bool:
        """
        执行FFmpeg命令，支持重试和错误处理
        """
        for attempt in range(max_retries):
            try:
                config.logger.info(f"[FFMPEG] {mode_name}模式，第{attempt + 1}次尝试")
                
                # 执行FFmpeg命令
                tools.runffmpeg(cmd)
                
                # 验证输出文件
                if Path(self.cfg['targetdir_mp4']).exists():
                    file_size = Path(self.cfg['targetdir_mp4']).stat().st_size
                    if file_size > 0:
                        config.logger.info(f"[FFMPEG] {mode_name}模式成功，文件大小: {file_size} 字节")
                        return True
                    else:
                        config.logger.warning(f"[FFMPEG] {mode_name}模式生成文件大小为0字节，尝试重试")
                else:
                    config.logger.warning(f"[FFMPEG] {mode_name}模式未生成输出文件，尝试重试")
                
                # 如果不是最后一次尝试，等待后重试
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2)  # 等待2秒后重试
                    
            except Exception as e:
                config.logger.error(f"[FFMPEG] {mode_name}模式第{attempt + 1}次尝试失败: {e}")
                if attempt < max_retries - 1:
                    config.logger.info(f"[FFMPEG] 等待后重试...")
                    import time
                    time.sleep(2)
                else:
                    config.logger.error(f"[FFMPEG] {mode_name}模式所有尝试都失败")
        
        return False

    def _validate_output_video(self):
        """
        验证输出视频文件
        """
        try:
            if not Path(self.cfg['targetdir_mp4']).exists():
                config.logger.error(f"[VALIDATE] 输出视频文件不存在: {self.cfg['targetdir_mp4']}")
                raise Exception("输出视频文件不存在")
            
            file_size = Path(self.cfg['targetdir_mp4']).stat().st_size
            if file_size == 0:
                config.logger.error(f"[VALIDATE] 输出视频文件大小为0字节: {self.cfg['targetdir_mp4']}")
                raise Exception("输出视频文件大小为0字节，FFmpeg处理失败")
            
            # 验证文件完整性
            try:
                # 使用ffprobe验证文件
                import subprocess
                result = subprocess.run([
                    'ffprobe', '-v', 'quiet', '-print_format', 'json', 
                    '-show_format', '-show_streams', self.cfg['targetdir_mp4']
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    config.logger.info(f"[VALIDATE] 视频文件验证成功: {self.cfg['targetdir_mp4']}, 大小: {file_size} 字节")
                else:
                    config.logger.warning(f"[VALIDATE] 视频文件验证警告: {result.stderr}")
                    
            except Exception as e:
                config.logger.warning(f"[VALIDATE] 视频文件完整性检查失败: {e}")
                # 即使完整性检查失败，只要文件大小正常就继续
                if file_size > 0:
                    config.logger.info(f"[VALIDATE] 视频文件大小正常: {file_size} 字节")
                else:
                    raise Exception("视频文件验证失败")
                    
        except Exception as e:
            config.logger.error(f"[VALIDATE] 视频文件验证失败: {e}")
            raise Exception(f"视频文件验证失败: {e}")

    def _cleanup_failed_output(self):
        """
        清理失败的输出文件
        """
        try:
            failed_file = Path(self.cfg['targetdir_mp4'])
            if failed_file.exists():
                failed_file.unlink()
                config.logger.info(f"[CLEANUP] 已清理失败的输出文件: {failed_file}")
        except Exception as e:
            config.logger.warning(f"[CLEANUP] 清理失败文件时出错: {e}")

    # ffmpeg进度日志
    def _hebing_pro(self, protxt) -> None:
        basenum = 100 - self.precent
        video_time = self.video_time
        while 1:
            if self.precent >= 100:
                return
            if not os.path.exists(protxt):
                time.sleep(1)
                continue
            with open(protxt, 'r', encoding='utf-8') as f:
                content = f.read().strip().split("\n")
                if content[-1] == 'progress=end':
                    return
                idx = len(content) - 1
                end_time = "00:00:00"
                while idx > 0:
                    if content[idx].startswith('out_time='):
                        end_time = content[idx].split('=')[1].strip()
                        break
                    idx -= 1
                try:
                    h, m, s = end_time.split(':')
                except Exception:
                    time.sleep(1)
                    continue
                else:
                    h, m, s = end_time.split(':')
                    precent = round((int(h) * 3600000 + int(m) * 60000 + int(s[:2]) * 1000) * basenum / video_time, 2)
                    if self.precent + 0.1 < 99:
                        self.precent += 0.1
                    else:
                        self._signal(text=config.transobj['kaishihebing'] + f' -> {precent * 100}%')
                    time.sleep(1)

    # 创建说明txt

    def _merge_tts_segments(self):
        """合并TTS分段音频文件"""
        try:
            config.logger.info("尝试合并TTS分段音频...")
            
            # [CONFIG] 修复：按时间顺序排序音频文件，确保配音顺序正确
            # 收集所有生成的音频文件，并按时间顺序排序
            audio_items = []
            for item in self.queue_tts:
                if tools.vail_file(item['filename']):
                    audio_items.append({
                        'filename': item['filename'],
                        'start_time': item.get('start_time', 0),
                        'text': item.get('text', '')
                    })
                    config.logger.info(f"找到音频文件: {item['filename']}")
                else:
                    config.logger.warning(f"音频文件不存在: {item['filename']}")
            
            if not audio_items:
                config.logger.error("没有找到任何TTS生成的音频文件")
                return False
            
            # [CONFIG] 关键修复：按开始时间排序，确保配音顺序正确
            audio_items.sort(key=lambda x: x['start_time'])
            
            config.logger.info(f"找到 {len(audio_items)} 个音频片段，按时间顺序排序")
            for i, item in enumerate(audio_items):
                config.logger.info(f"  片段 {i+1}: {item['start_time']}ms - {item['text'][:30]}...")
            
            # 使用ffmpeg合并音频
            concat_txt = self.cfg['cache_folder'] + '/tts_concat.txt'
            with open(concat_txt, 'w', encoding='utf-8') as f:
                for item in audio_items:
                    # [CONFIG] 修复：使用绝对路径，避免路径问题
                    abs_path = str(Path(item['filename']).resolve())
                    f.write(f"file '{abs_path}'\n")
                    config.logger.info(f"添加音频文件到合并列表: {abs_path}")
            
            # [CONFIG] 修复：确保输出目录存在
            output_dir = Path(self.cfg['target_wav']).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 修复：使用MP4容器和AAC编码，兼容.m4a扩展名
            cmd = [
                '-y', '-f', 'concat', '-safe', '0', 
                '-i', concat_txt, 
                '-c:a', 'aac', '-b:a', '128k',  # 使用AAC编码
                '-ac', '1',  # 明确指定单声道
                '-ar', '22050',  # 明确指定采样率
                '-f', 'mp4',  # 使用MP4容器格式，兼容.m4a扩展名
                self.cfg['target_wav']
            ]
            
            config.logger.info(f"执行音频合并命令: {' '.join(cmd)}")
            result = tools.runffmpeg(cmd)
            
            if tools.vail_file(self.cfg['target_wav']):
                file_size = Path(self.cfg['target_wav']).stat().st_size
                config.logger.info(f"成功合并音频文件: {self.cfg['target_wav']} (大小: {file_size} 字节)")
                return True
            else:
                config.logger.error("音频合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"合并TTS音频时出错: {e}")
            return False

    def _enhanced_video_audio_validation(self) -> None:
        """增强视频音频对齐验证"""
        if self._exit():
            return
            
        try:
            self.status_text = '增强视频音频对齐验证' if config.defaulelang == 'zh' else 'Enhanced video-audio alignment validation'
            
            # 导入增强视频校验器
            try:
                from enhanced_video_validator import EnhancedVideoValidator
                validator = EnhancedVideoValidator()
            except ImportError:
                config.logger.warning("无法导入增强视频校验器，使用基础验证")
                return
            
            # 验证视频音频同步
            video_path = self.cfg['novoice_mp4']
            audio_path = self.cfg['target_wav']
            
            if not tools.vail_file(video_path) or not tools.vail_file(audio_path):
                config.logger.warning("视频或音频文件不存在，跳过增强验证")
                return
            
            sync_status = validator.validate_video_audio_sync(video_path, audio_path)
            
            if sync_status.get('error'):
                config.logger.error(f"视频音频同步验证失败: {sync_status['error']}")
                return
            
            config.logger.info(f"视频音频同步状态: {sync_status}")
            
            # 如果需要调整，进行处理
            if sync_status['needs_adjustment']:
                config.logger.info(f"需要调整: {sync_status['recommended_action']}")
                
                # 创建临时文件
                temp_audio = f"{self.cfg['cache_folder']}/enhanced_aligned_audio.m4a"
                temp_video = f"{self.cfg['cache_folder']}/enhanced_aligned_video.mp4"
                
                # 根据调整类型进行处理
                if sync_status['adjustment_type'] == 'extend_video':
                    # 延长视频以匹配音频
                    if validator.extend_video_to_audio(video_path, audio_path, temp_video):
                        shutil.copy2(temp_video, video_path)
                        config.logger.info("视频延长成功")
                    else:
                        config.logger.warning("视频延长失败")
                        
                elif sync_status['adjustment_type'] == 'compress_audio':
                    # 压缩音频以匹配视频
                    if validator.align_audio_to_video(audio_path, video_path, temp_audio):
                        shutil.copy2(temp_audio, audio_path)
                        config.logger.info("音频压缩成功")
                    else:
                        config.logger.warning("音频压缩失败")
                        
                elif sync_status['adjustment_type'] == 'extend_audio':
                    # 延长音频以匹配视频
                    if validator.align_audio_to_video(audio_path, video_path, temp_audio):
                        shutil.copy2(temp_audio, audio_path)
                        config.logger.info("音频延长成功")
                    else:
                        config.logger.warning("音频延长失败")
                
                # 清理临时文件
                for temp_file in [temp_audio, temp_video]:
                    if Path(temp_file).exists():
                        Path(temp_file).unlink(missing_ok=True)
            else:
                config.logger.info("视频音频已同步，无需调整")
                
        except Exception as e:
            config.logger.exception(f'增强视频音频验证失败:{str(e)}', exc_info=True)

    def _create_txt(self) -> None:
        try:
            # Path(self.cfg['novoice_mp4']).unlink(missing_ok=True)
            if not self.cfg['only_video']:
                with open(
                        self.cfg['target_dir'] + f'/{"readme" if config.defaulelang != "zh" else "文件说明"}.txt',
                        'w', encoding="utf-8", errors="ignore") as f:
                    f.write(f"""以下是可能生成的全部文件, 根据执行时配置的选项不同, 某些文件可能不会生成, 之所以生成这些文件和素材，是为了方便有需要的用户, 进一步使用其他软件进行处理, 而不必再进行语音导出、音视频分离、字幕识别等重复工作

        *.mp4 = 最终完成的目标视频文件
        {self.cfg['source_language_code']}.m4a|.wav = 原始视频中的音频文件(包含所有背景音和人声)
        {self.cfg['target_language_code']}.m4a = 配音后的音频文件(若选择了保留背景音乐则已混入)
        {self.cfg['source_language_code']}.srt = 原始视频中根据声音识别出的字幕文件
        {self.cfg['target_language_code']}.srt = 翻译为目标语言后字幕文件
        shuang.srt = 双语字幕
        vocal.wav = 原始视频中分离出的人声音频文件
        instrument.wav = 原始视频中分离出的背景音乐音频文件

        ====

        Here are the descriptions of all possible files that might exist. Depending on the configuration options when executing, some files may not be generated.

        *.mp4 = The final completed target video file
        {self.cfg['source_language_code']}.m4a|.wav = The audio file in the original video (containing all sounds)
        {self.cfg['target_language_code']}.m4a = The dubbed audio file (if you choose to keep the background music, it is already mixed in)
        {self.cfg['source_language_code']}.srt = Subtitles recognized in the original video
        {self.cfg['target_language_code']}.srt = Subtitles translated into the target language
        shuang.srt = Source language and target language subtitles srt 
        vocal.wav = The vocal audio file separated from the original video
        instrument.wav = The background music audio file separated from the original video
                        """)
        except:
            pass

    def _enhanced_merge_recovery(self):
        """增强的合并恢复方法"""
        try:
            config.logger.info("开始增强合并恢复...")
            
            # 1. 检查所有分段文件
            valid_segments = []
            for item in self.queue_tts:
                if tools.vail_file(item['filename']):
                    file_size = Path(item['filename']).stat().st_size
                    if file_size > 1000:  # 大于1KB
                        valid_segments.append(item)
                        config.logger.info(f"有效片段: {item['filename']} ({file_size} 字节)")
                    else:
                        config.logger.warning(f"片段过小: {item['filename']} ({file_size} 字节)")
                else:
                    config.logger.warning(f"片段缺失: {item['filename']}")
            
            if not valid_segments:
                config.logger.error("没有有效的音频片段可以合并")
                return False
            
            # 2. 使用pydub进行合并
            try:
                from pydub import AudioSegment
                
                # 按时间排序
                valid_segments.sort(key=lambda x: x.get('start_time', 0))
                
                # 合并音频
                result = AudioSegment.empty()
                for item in valid_segments:
                    try:
                        audio = AudioSegment.from_file(item['filename'])
                        result += audio
                        config.logger.debug(f"已添加片段: {item['filename']}")
                    except Exception as e:
                        config.logger.warning(f"片段加载失败: {e}")
                        continue
                
                if len(result) > 0:
                    # 确保输出目录存在
                    output_dir = Path(self.cfg['target_wav']).parent
                    output_dir.mkdir(parents=True, exist_ok=True)
                    
                    # 导出结果
                    result.export(self.cfg['target_wav'], format="mp4")
                    
                    if tools.vail_file(self.cfg['target_wav']):
                        file_size = Path(self.cfg['target_wav']).stat().st_size
                        config.logger.info(f"pydub合并成功: {self.cfg['target_wav']} ({file_size} 字节)")
                        return True
                
                config.logger.error("pydub合并失败")
                return False
                
            except ImportError:
                config.logger.warning("pydub未安装，使用FFmpeg重试")
                return self._ffmpeg_merge_retry(valid_segments)
                
        except Exception as e:
            config.logger.error(f"增强合并恢复失败: {e}")
            return False
    
    def _ffmpeg_merge_retry(self, valid_segments):
        """使用FFmpeg重试合并"""
        try:
            config.logger.info("使用FFmpeg重试合并...")
            
            # 创建合并列表文件
            concat_file = self.cfg['cache_folder'] + '/retry_concat.txt'
            with open(concat_file, 'w', encoding='utf-8') as f:
                for item in valid_segments:
                    abs_path = str(Path(item['filename']).resolve())
                    f.write(f"file '{abs_path}'\n")
            
            # 执行FFmpeg合并
            cmd = [
                '-y', '-f', 'concat', '-safe', '0',
                '-i', concat_file,
                '-c:a', 'aac', '-b:a', '128k',
                self.cfg['target_wav']
            ]
            
            result = tools.runffmpeg(cmd)
            
            if tools.vail_file(self.cfg['target_wav']):
                file_size = Path(self.cfg['target_wav']).stat().st_size
                config.logger.info(f"FFmpeg重试合并成功: {file_size} 字节")
                return True
            else:
                config.logger.error("FFmpeg重试合并失败")
                return False
                
        except Exception as e:
            config.logger.error(f"FFmpeg重试失败: {e}")
            return False
        
    # 配音预处理，去掉无效字符，整理开始时间
    def _tts(self) -> None:
        queue_tts = []
        # 获取字幕 可能之前写入尚未释放，暂停1s等待并重试一次
        subs = tools.get_subtitle_from_srt(self.cfg['target_sub'])
        source_subs = tools.get_subtitle_from_srt(self.cfg['source_sub'])
        if len(subs) < 1:
            raise Exception(f"字幕格式不正确，请打开查看:{self.cfg['target_sub']}")
        try:
            rate = int(str(self.cfg['voice_rate']).replace('%', ''))
        except:
            rate = 0
        if rate >= 0:
            rate = f"+{rate}%"
        else:
            rate = f"{rate}%"
        # 取出设置的每行角色
        line_roles = config.line_roles
        # 🔧 修复：按时间顺序排序字幕，确保配音顺序正确
        # 按开始时间排序字幕
        sorted_subs = sorted(subs, key=lambda x: x.get('start_time', 0))
        sorted_source_subs = sorted(source_subs, key=lambda x: x.get('start_time', 0)) if source_subs else []
        
        # 🔧 修复：确保用户选择的角色被正确使用
        user_selected_role = self.cfg['voice_role']
        config.logger.info(f"🔧 用户选择的配音角色: {user_selected_role}")
        
        # 🔧 修复：确保角色名称格式正确（使用原始API名称）
        if user_selected_role and user_selected_role not in ['No', 'default']:
            # 验证角色名称是否为有效的EdgeTTS格式
            if not user_selected_role.startswith(('zh-CN-', 'en-US-', 'ja-JP-', 'ko-KR-', 'fr-FR-', 'de-DE-', 'es-ES-', 'it-IT-', 'ru-RU-', 'pt-BR-', 'ar-SA-')):
                config.logger.warning(f"🔧 角色名称格式可能不正确: {user_selected_role}")
        
        # 取出每一条字幕，行号\n开始时间 --> 结束时间\n内容
        for i, it in enumerate(sorted_subs):
            if it['end_time'] <= it['start_time']:
                continue
                
            # 🔧 修复：优先使用用户选择的角色，只有在特定条件下才使用行角色
            voice_role = user_selected_role
            
            # 只有在用户选择了默认角色且存在行角色设置时才使用行角色
            if (user_selected_role == 'No' or user_selected_role == 'default') and line_roles and f'{it["line"]}' in line_roles:
                voice_role = line_roles[f'{it["line"]}']
                config.logger.info(f"🔧 使用行角色设置: 第{it['line']}行使用角色 {voice_role}")
            else:
                config.logger.info(f"🔧 使用用户选择的角色: {voice_role}")
            
            # 🔧 修复：确保文本内容完整，不进行截取
            original_text = it['text'].strip()
            if not original_text:
                config.logger.warning(f"🔧 跳过空文本字幕: 第{it['line']}行")
                continue
                
            # 记录原始文本长度，用于验证
            text_length = len(original_text)
            config.logger.info(f"🔧 处理字幕 {i+1}: 长度={text_length}, 内容='{original_text[:50]}{'...' if text_length > 50 else ''}'")
            
            filename_md5=tools.get_md5(f"{self.cfg['tts_type']}-{it['start_time']}-{it['end_time']}-{voice_role}-{rate}-{self.cfg['volume']}-{self.cfg['pitch']}-{len(original_text)}-{i}")
            tmp_dict = {
                "text": original_text,  # 🔧 使用完整文本，不截取
                "ref_text": sorted_source_subs[i]['text'] if sorted_source_subs and i<len(sorted_source_subs) else '',
                "role": voice_role,
                "start_time_source": sorted_source_subs[i]['start_time'] if sorted_source_subs and i<len(sorted_source_subs) else it['start_time'],
                "end_time_source": sorted_source_subs[i]['end_time'] if sorted_source_subs and i<len(sorted_source_subs) else it['end_time'],
                "start_time": it['start_time'],
                "end_time": it['end_time'],
                "rate": rate,
                "startraw": it['startraw'],
                "endraw": it['endraw'],
                "volume": self.cfg['volume'],
                "pitch": self.cfg['pitch'],
                "tts_type": self.cfg['tts_type'],
                "filename": config.TEMP_DIR + f"/dubbing_cache/{filename_md5}.mp3"
            }
            # 如果是clone-voice类型， 需要截取对应片段
            # 是克隆
            if self.cfg['tts_type'] in [COSYVOICE_TTS, CLONE_VOICE_TTS,F5_TTS] and voice_role == 'clone':
                if self.cfg['is_separate'] and not tools.vail_file(self.cfg['vocal']):
                    raise Exception(
                        f"背景分离出错,请使用其他角色名" if config.defaulelang == 'zh' else 'Background separation error, please use another character name.')

                if tools.vail_file(self.cfg['source_wav']):
                    tmp_dict['ref_wav']=config.TEMP_DIR + f"/dubbing_cache/{it['start_time']}-{it['end_time']}-{time.time()}-{i}.wav"
                    tools.cut_from_audio(
                        audio_file=self.cfg['vocal'] if self.cfg[
                            'is_separate'] else self.cfg['source_wav'],
                        ss=it['startraw'],
                        to=it['endraw'],
                        out_file=tmp_dict['ref_wav']
                    )
            queue_tts.append(tmp_dict)

        self.queue_tts = copy.deepcopy(queue_tts)
        Path(config.TEMP_DIR + "/dubbing_cache").mkdir(parents=True, exist_ok=True)
        if not self.queue_tts or len(self.queue_tts) < 1:
            raise Exception(f'Queue tts length is 0')
            
        config.logger.info(f"🔧 TTS队列准备完成，共 {len(self.queue_tts)} 个任务")
        for i, task in enumerate(self.queue_tts[:3]):  # 只显示前3个任务的信息
            config.logger.info(f"🔧 任务 {i+1}: 角色={task['role']}, 文本长度={len(task['text'])}, 内容='{task['text'][:30]}{'...' if len(task['text']) > 30 else ''}'")
        
        # 具体配音操作
        run_tts(
            queue_tts=copy.deepcopy(self.queue_tts),
            language=self.cfg['target_language_code'],
            uuid=self.uuid,
            inst=self
        )
        
        # 检查配音是否成功完成
        config.logger.info(f"TTS完成，检查目标音频文件: {self.cfg['target_wav']}")
        if not tools.vail_file(self.cfg['target_wav']):
            config.logger.error(f"TTS完成但目标音频文件不存在: {self.cfg['target_wav']}")
            # 尝试合并分段音频
            self._merge_tts_segments()
        
        # 🎯 新增：音频时间轴对齐处理
        # 根据字幕时间轴精确对齐音频片段
        if tools.vail_file(self.cfg['target_wav']) and self.cfg.get('use_timeline_alignment', True):
            try:
                config.logger.info("开始音频时间轴对齐处理")
                from videotrans.process.audio_timeline_aligner import AudioTimelineAligner
                
                # 创建音频时间轴对齐器
                aligner = AudioTimelineAligner(self.cfg['cache_folder'])
                
                # 创建对齐后的音频文件
                aligned_audio = self.cfg['cache_folder'] + '/timeline_aligned_audio.m4a'
                
                # 执行时间轴对齐
                success = aligner.align_audio_to_subtitle_timeline(
                    queue_tts=self.queue_tts,
                    source_sub=self.cfg.get('source_sub', ''),
                    target_sub=self.cfg.get('target_sub', ''),
                    output_audio=aligned_audio
                )
                
                if success and tools.vail_file(aligned_audio):
                    # 备份原始音频并替换为对齐后的音频
                    original_audio = self.cfg['target_wav']
                    backup_audio = original_audio.replace('.m4a', '_original.m4a').replace('.mp3', '_original.mp3')
                    shutil.copy2(original_audio, backup_audio)
                    shutil.copy2(aligned_audio, original_audio)
                    config.logger.info(f"音频时间轴对齐成功，已替换原始音频文件")
                else:
                    config.logger.warning("音频时间轴对齐失败，使用原始音频")
                
                # 清理对齐器
                aligner.cleanup()
                
            except Exception as e:
                config.logger.error(f"音频时间轴对齐处理失败: {str(e)}")
        
        # 🎯 智能调速处理已移至align()方法中统一处理，避免重复调用
        # 这里不再重复调用SmartSpeedRate，由align()方法统一处理
        
        if config.settings.get('save_segment_audio',False):
            outname=self.cfg['target_dir']+f'/segment_audio_{self.cfg["noextname"]}'
            Path(outname).mkdir(parents=True, exist_ok=True)
            for it in self.queue_tts:
                text=re.sub(r'["\'*?\\/\|:<>\r\n\t]+','',it['text'])
                name= f'{outname}/{it["start_time"]}-{text[:60]}.mp3'
                shutil.copy2(it['filename'],name)
        
    def _find_audio_file_smart(self):
        """
        智能查找音频文件 - 完全重写的路径发现逻辑
        """
        config.logger.info("[PATH_FIX] 开始智能查找音频文件...")
        
        # 获取所有可能的音频文件位置
        possible_locations = []
        
        # 1. 基于当前任务ID的路径
        if self.cfg.get('cache_folder'):
            task_id = Path(self.cfg['cache_folder']).name
            possible_locations.extend([
                f"cache/{task_id}/target.m4a",
                f"cache/{task_id}/ja.m4a", 
                f"cache/{task_id}/zh-cn.m4a"
            ])
            
            # 检查output目录
            possible_locations.extend([
                f"output/{task_id}/target.m4a",
                f"output/{task_id}/ja.m4a",
                f"output/{task_id}/zh-cn.m4a"
            ])
        
        # 2. 基于配置的路径
        if self.cfg.get('target_wav'):
            possible_locations.append(self.cfg['target_wav'])
        if self.cfg.get('target_wav_output'):
            possible_locations.append(self.cfg['target_wav_output'])
            
        # 3. 全局搜索 - 在所有可能的目录中查找
        search_dirs = ['cache', 'output', 'temp_files', 'temp_build']
        for search_dir in search_dirs:
            if Path(search_dir).exists():
                for subdir in Path(search_dir).iterdir():
                    if subdir.is_dir():
                        # 查找音频文件（严格限定音频扩展名）
                        for audio_ext in ['*.m4a', '*.mp3', '*.wav']:
                            audio_files = list(subdir.glob(audio_ext))
                            for audio_file in audio_files:
                                if audio_file.stat().st_size > 0:  # 确保文件不为空
                                    possible_locations.append(str(audio_file))
        
        # 去重并排序
        possible_locations = list(set(possible_locations))
        possible_locations.sort()
        
        config.logger.info(f"[PATH_FIX] 发现 {len(possible_locations)} 个可能的音频文件位置")
        
        # 验证每个位置
        valid_audio_files = []
        for location in possible_locations:
            try:
                path_obj = Path(location)
                if path_obj.exists() and path_obj.stat().st_size > 0:
                    # 使用ffprobe验证音频文件完整性
                    if self._validate_audio_file(path_obj):
                        valid_audio_files.append({
                            'path': str(path_obj),
                            'size': path_obj.stat().st_size,
                            'priority': self._calculate_priority(path_obj)
                        })
                        config.logger.info(f"[PATH_FIX] 有效音频文件: {location} (大小: {path_obj.stat().st_size} 字节)")
                    else:
                        config.logger.warning(f"[PATH_FIX] 音频文件验证失败: {location}")
                else:
                    config.logger.debug(f"[PATH_FIX] 文件不存在或为空: {location}")
            except Exception as e:
                config.logger.debug(f"[PATH_FIX] 检查文件时出错: {location} - {e}")
        
        if not valid_audio_files:
            config.logger.error("[PATH_FIX] 未找到任何有效的音频文件！")
            return None
            
        # 按优先级排序并选择最佳音频文件
        valid_audio_files.sort(key=lambda x: x['priority'], reverse=True)
        best_audio = valid_audio_files[0]
        
        best_path_abs = Path(best_audio['path']).resolve().as_posix()
        config.logger.info(f"[PATH_FIX] 选择最佳音频文件: {best_path_abs} (优先级: {best_audio['priority']})")
        return best_path_abs
    
    def _validate_audio_file(self, audio_path):
        """
        验证音频文件完整性
        """
        try:
            import subprocess
            result = subprocess.run([
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_format', '-show_streams', str(audio_path)
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                return True
            else:
                config.logger.warning(f"[PATH_FIX] ffprobe验证失败: {result.stderr}")
                return False
        except Exception as e:
            config.logger.warning(f"[PATH_FIX] 音频文件验证异常: {e}")
            # 如果ffprobe不可用，至少检查文件大小
            return audio_path.stat().st_size > 1024  # 至少1KB
    
    def _calculate_priority(self, audio_path):
        """
        计算音频文件的优先级
        """
        priority = 0
        path_str = str(audio_path)
        
        # 优先级规则
        if 'target.m4a' in path_str:
            priority += 100  # 最高优先级
        elif 'zh-cn.m4a' in path_str:
            priority += 80   # 中文音频
        elif 'ja.m4a' in path_str:
            priority += 60   # 日文音频
        elif 'output' in path_str:
            priority += 40   # output目录
        elif 'cache' in path_str:
            priority += 20   # cache目录
        
        # 文件大小优先级（越大越好）
        try:
            size_mb = audio_path.stat().st_size / (1024 * 1024)
            if size_mb > 10:  # 大于10MB
                priority += 30
            elif size_mb > 5:  # 大于5MB
                priority += 20
            elif size_mb > 1:  # 大于1MB
                priority += 10
        except:
            pass
            
        return priority
        
    def _back_music(self) -> None:
        if self._exit() or not self.shoud_dubbing:
            return

        if tools.vail_file(self.cfg['target_wav']) and tools.vail_file(
                self.cfg['background_music']):
            try:
                self.status_text = '添加背景音频' if config.defaulelang == 'zh' else 'Adding background audio'
                # 获取视频长度
                vtime = tools.get_audio_time(self.cfg['target_wav'])
                # 获取背景音频长度
                atime = tools.get_audio_time(self.cfg['background_music'])

                # 转为m4a
                bgm_file = self.cfg['cache_folder'] + f'/bgm_file.m4a'
                if not self.cfg['background_music'].lower().endswith('.m4a'):
                    tools.wav2m4a(self.cfg['background_music'], bgm_file)
                    self.cfg['background_music'] = bgm_file
                else:
                    shutil.copy2(self.cfg['background_music'], bgm_file)
                    self.cfg['background_music'] = bgm_file

                beishu = math.ceil(vtime / atime)
                if config.settings['loop_backaudio'] and beishu > 1 and vtime - 1 > atime:
                    # 获取延长片段
                    file_list = [self.cfg['background_music'] for n in range(beishu + 1)]
                    concat_txt = self.cfg['cache_folder'] + f'/{time.time()}.txt'
                    tools.create_concat_txt(file_list, concat_txt=concat_txt)
                    tools.concat_multi_audio(
                        concat_txt=concat_txt,
                        out=self.cfg['cache_folder'] + "/bgm_file_extend.m4a")
                    self.cfg['background_music'] = self.cfg['cache_folder'] + "/bgm_file_extend.m4a"
                # 背景音频降低音量
                tools.runffmpeg(
                    ['-y', '-i', self.cfg['background_music'], "-filter:a",
                     f"volume={config.settings['backaudio_volume']}",
                     '-c:a', 'aac',
                     self.cfg['cache_folder'] + f"/bgm_file_extend_volume.m4a"])
                # 背景音频和配音合并
                cmd = ['-y', '-i', self.cfg['target_wav'], '-i',
                       self.cfg['cache_folder'] + f"/bgm_file_extend_volume.m4a",
                       '-filter_complex', "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2", '-ac', '2',
                       self.cfg['cache_folder'] + f"/lastend.m4a"]
                tools.runffmpeg(cmd)
                self.cfg['target_wav'] = self.cfg['cache_folder'] + f"/lastend.m4a"
            except Exception as e:
                config.logger.exception(f'添加背景音乐失败:{str(e)}', exc_info=True)
        
    def _separate(self) -> None:
        if self._exit() or not self.shoud_separate:
            return

        if tools.vail_file(self.cfg['target_wav']):
            try:
                self.status_text = '重新嵌入背景音' if config.defaulelang == 'zh' else 'Re-embedded background sounds'
                # 原始背景音乐 wav,和配音后的文件m4a合并
                # 获取视频长度
                vtime = tools.get_audio_time(self.cfg['target_wav'])
                # 获取音频长度
                atime = tools.get_audio_time(self.cfg['instrument'])
                beishu = math.ceil(vtime / atime)
                instrument_file = self.cfg['instrument']
                config.logger.info(f'合并背景音 {beishu=},{atime=},{vtime=}')
                if config.settings['loop_backaudio'] and atime + 1 < vtime:
                    # 背景音连接延长片段
                    file_list = [instrument_file for n in range(beishu + 1)]
                    concat_txt = self.cfg['cache_folder'] + f'/{time.time()}.txt'
                    tools.create_concat_txt(file_list, concat_txt=concat_txt)
                    tools.concat_multi_audio(
                        concat_txt=concat_txt,
                        out=self.cfg['cache_folder'] + "/instrument-concat.m4a"
                    )
                    self.cfg['instrument'] = self.cfg['cache_folder'] + f"/instrument-concat.m4a"
                # 背景音合并配音
                tools.backandvocal(self.cfg['instrument'], self.cfg['target_wav'])
            except Exception as e:
                config.logger.exception('合并原始背景失败' + config.transobj['Error merging background and dubbing'] + str(e), exc_info=True)

    # 延长视频末尾对齐声音
    def _append_video(self) -> None:
        # 有配音 延长视频或音频对齐
        if self._exit() or not self.shoud_dubbing:
            return
        video_time = self.video_time
        try:
            audio_length = int(tools.get_audio_time(self.cfg['target_wav']) * 1000)
        except Exception:
            audio_length = 0
        if audio_length <= 0 or audio_length == video_time:
            return

        # 不延长视频末尾，如果音频大于时长则截断
        if not self.cfg['append_video']:
            if audio_length > video_time:
                ext = self.cfg['target_wav'].split('.')[-1]
                m = AudioSegment.from_file(self.cfg['target_wav'], format="mp4" if ext == 'm4a' else ext)
                m[0:video_time].export(self.cfg['target_wav'], format="mp4" if ext == 'm4a' else ext)
            return

        if audio_length > video_time:
            try:
                # 先对音频末尾移除静音
                tools.remove_silence_from_end(self.cfg['target_wav'], is_start=False)
                audio_length = int(tools.get_audio_time(self.cfg['target_wav']) * 1000)
            except Exception:
                audio_length = 0

        if audio_length <= 0 or audio_length == video_time:
            return

        if audio_length > video_time:
            # 视频末尾延长
            try:
                # 对视频末尾定格延长
                self.status_text = '视频末尾延长中' if config.defaulelang == 'zh' else 'Extension at the end of the video'
                self._novoicemp4_add_time(audio_length - video_time)
            except Exception as e:
                config.logger.exception(f'视频末尾延长失败:{str(e)}', exc_info=True)
        else:
            ext = self.cfg['target_wav'].split('.')[-1]
            m = AudioSegment.from_file(
                self.cfg['target_wav'],
                format="mp4" if ext == 'm4a' else ext
            ) + AudioSegment.silent(duration=video_time - audio_length)
            m.export(self.cfg['target_wav'], format="mp4" if ext == 'm4a' else ext)

    def _novoicemp4_add_time(self, duration_ms):
        if duration_ms < 1000 or self._exit():
            return
        self._signal(text=f'{config.transobj["shipinmoweiyanchang"]} {duration_ms}ms')
        # 等待无声视频分离结束
        tools.is_novoice_mp4(self.cfg['novoice_mp4'], self.cfg['noextname'], uuid=self.uuid)

        shutil.copy2(self.cfg['novoice_mp4'], self.cfg['novoice_mp4'] + ".raw.mp4")

        # 计算需要定格的时长
        freeze_duration = duration_ms / 1000

        if freeze_duration <= 0:
            return
        try:
            # 构建 FFmpeg 命令
            default_codec = f"libx{config.settings['video_codec']}"
            cmd = [
                '-y',
                '-i',
                self.cfg['novoice_mp4'],
                '-vf',
                f'tpad=stop_mode=clone:stop_duration={freeze_duration}',
                '-c:v',
                default_codec,
                '-crf', f'{config.settings["crf"]}',
                '-preset', config.settings['preset'],
                self.cfg['cache_folder'] + "/last-all.mp4"
            ]
            tools.runffmpeg(cmd)
            shutil.copy2(self.cfg['cache_folder'] + "/last-all.mp4", self.cfg['novoice_mp4'])
        except Exception as  e:
            # 延长失败
            config.logger.exception(e, exc_info=True)
            shutil.copy2(self.cfg['novoice_mp4'] + ".raw.mp4", self.cfg['novoice_mp4'])
        finally:
            Path(f"{self.cfg['novoice_mp4']}.raw.mp4").unlink(missing_ok=True)
