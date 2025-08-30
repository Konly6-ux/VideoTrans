# 执行单个视频翻译任务时 暂停等待
import copy
import json
import shutil
import time
import traceback
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from videotrans.configure import config
from videotrans.util import tools
from videotrans.task.trans_create import TransCreate

class Worker(QThread):
    uito = Signal(str)
    def __init__(self, *, parent=None, app_mode=None, txt=None, obj_list = None,cfg=None):
        super().__init__(parent=parent)
        self.app_mode = app_mode
        self.cfg=cfg
        # 等待执行的任务uuid
        self.txt = txt
        # 存放处理好的 视频路径等信息
        self.obj_list = obj_list

    def run(self) -> None:
        try:
            print("[START] Worker线程开始执行...")
            print(f"[SEARCH] 调试：Worker接收到的配置 =")
            for key, value in self.cfg.items():
                print(f"   {key} = {value}")
            
            print(f"[SEARCH] 调试：待处理对象数量 = {len(self.obj_list)}")
            
            for i, obj in enumerate(self.obj_list):
                print(f"[SEARCH] 调试：开始处理第{i+1}个对象 = {obj}")
                
                # 修复缓存清理逻辑 - 默认应该清理缓存以避免不同视频使用相同结果
                clear_cache = self.cfg.get('clear_cache', True)
                print(f"[SEARCH] 调试：clear_cache = {clear_cache}")
                
                # 仅清理临时文件，不自动删除用户目录
                print(f"[SEARCH] 调试：清理临时缓存，保留用户目录 = {obj['target_dir']}")
                
                # 仅清理可能影响识别的临时缓存
                import tempfile
                temp_cache_dirs = [
                            # [FIX] 修复：使用项目根目录的相对路径，避免系统临时目录
        f"{Path(__file__).parents[2]}/tmp/mimi_custom",
        f"{Path(__file__).parents[2]}/tmp/recogn_*"
                ]
                
                for temp_pattern in temp_cache_dirs:
                    import glob
                    for temp_dir in glob.glob(temp_pattern):
                        if Path(temp_dir).is_dir():
                            print(f"🧹 清理临时目录: {temp_dir}")
                            shutil.rmtree(temp_dir, ignore_errors=True)
                
                # 额外清理：删除可能存在的字幕文件缓存
                try:
                    import tempfile
                    temp_dirs = [
                        # 使用项目根目录的相对路径，避免系统临时目录
            f"{Path(__file__).parents[2]}/tmp/mimi_custom",
                        f"{obj.get('dirname', '')}/cache",
                        f"{obj['target_dir']}/cache"
                    ]
                    for temp_dir in temp_dirs:
                        if Path(temp_dir).is_dir():
                            print(f"[SEARCH] 调试：清理临时目录 = {temp_dir}")
                            shutil.rmtree(temp_dir, ignore_errors=True)
                except Exception as e:
                    print(f"[WARN] 调试：清理临时目录时出错 = {e}")
                
                print(f"[SEARCH] 调试：创建目录 = {obj['target_dir']}")
                Path(obj['target_dir']).mkdir(parents=True, exist_ok=True)
                
                print("[SEARCH] 调试：创建TransCreate对象...")
                trk = TransCreate(copy.deepcopy(self.cfg), obj)
                
                print("[SEARCH] 调试：设置task_countdown...")
                config.task_countdown=0
                
                print("[SEARCH] 调试：调用prepare()...")
                trk.prepare()
                
                print("[SEARCH] 调试：调用recogn()...")
                trk.recogn()
                
                print("[SEARCH] 调试：语音识别完成，发送edit_subtitle_source信号...")
                self._post(text=trk.cfg['source_sub'], type='edit_subtitle_source')
                
                print(f"[SEARCH] 调试：shoud_trans = {trk.shoud_trans}")
                if trk.shoud_trans:
                    if tools.vail_file(trk.cfg['target_sub']):
                        if tools.vail_file(trk.cfg['source_sub']):
                            print(f"[SEARCH] 调试：读取源字幕文件 = {trk.cfg['source_sub']}")
                            self._post(text=Path(trk.cfg['source_sub']).read_text(encoding='utf-8'),type='replace_subtitle')
                        self._post(text=trk.cfg['target_sub'], type="edit_subtitle_target")
                    else:
                        time.sleep(1)
                        countdown_sec = int(float(config.settings.get('countdown_sec',1)))
                        config.task_countdown = countdown_sec
                        # 等待编辑原字幕后翻译,允许修改字幕
                        print(f"[SEARCH] 调试：检查源字幕文件是否存在 = {trk.cfg['source_sub']}")
                        if tools.vail_file(trk.cfg['source_sub']):
                            print(f"[SEARCH] 调试：读取源字幕文件内容...")
                            self._post(text=Path(trk.cfg['source_sub']).read_text(encoding='utf-8'),type='replace_subtitle')
                        else:
                            print(f"[WARN] 调试：源字幕文件不存在，跳过读取")
                            self._post(text="", type='replace_subtitle')
                        self._post(text=f"{config.task_countdown} {config.transobj['jimiaohoufanyi']}", type='show_djs')
                        while config.task_countdown > 0:
                            if self._exit():
                                return
                            time.sleep(1)
                            config.task_countdown -= 1
                            if config.task_countdown > 0 and config.task_countdown <= countdown_sec:
                                self._post(text=f"{config.task_countdown} {config.transobj['jimiaohoufanyi']}",
                                           type='show_djs')
                        self._post(text='', type='timeout_djs')
                        # 等待字幕更新完毕
                        config.task_countdown=10
                        while config.task_countdown>0:
                            time.sleep(1)
                            break
                        self._post(text=trk.cfg['target_sub'], type="edit_subtitle_target")
                        print("[SEARCH] 调试：调用trans()...")
                        trk.trans()

                print(f"[SEARCH] 调试：shoud_dubbing = {trk.shoud_dubbing}")
                if trk.shoud_dubbing:
                    countdown_sec = int(float(config.settings.get('countdown_sec',1)))
                    config.task_countdown = countdown_sec
                    print(f"[SEARCH] 调试：检查目标字幕文件是否存在 = {trk.cfg['target_sub']}")
                    if tools.vail_file(trk.cfg['target_sub']):
                        print(f"[SEARCH] 调试：读取目标字幕文件内容...")
                        self._post(text=Path(trk.cfg['target_sub']).read_text(encoding='utf-8'),type='replace_subtitle')
                    else:
                        print(f"[WARN] 调试：目标字幕文件不存在，跳过读取")
                        self._post(text="", type='replace_subtitle')
                    self._post(
                        text=f"{config.task_countdown}{config.transobj['zidonghebingmiaohou']}",
                        type='show_djs')
                    while config.task_countdown > 0:
                        if self._exit():
                            return
                        # 其他情况，字幕处理完毕，未超时，等待1s，继续倒计时
                        time.sleep(1)
                        # 倒计时中
                        config.task_countdown -= 1
                        if config.task_countdown > 0 and config.task_countdown <= countdown_sec:
                            self._post(
                                text=f"{config.task_countdown}{config.transobj['zidonghebingmiaohou']}",
                                type='show_djs')
                    # 禁止修改字幕
                    self._post(text='', type='timeout_djs')
                    # 等待字幕更新完毕
                    config.task_countdown=10
                    while config.task_countdown>0:
                        time.sleep(1)
                        break
                    print("[SEARCH] 调试：调用dubbing()...")
                    trk.dubbing()
                
                try:
                    print("[SEARCH] 调试：调用align()...")
                    trk.align()
                    print("[SEARCH] 调试：调用assembling()...")
                    trk.assembling()
                    print("[SEARCH] 调试：调用task_done()...")
                    trk.task_done()
                    print("[OK] 调试：单个任务处理完成！")
                except Exception as e:
                    print(f"[ERROR] 调试：任务处理失败 = {e}")
                    print(f"[SEARCH] 调试：异常详情 = {traceback.format_exc()}")
                    raise
                    
        except Exception as e:
            print(f"[ERROR] Worker线程执行失败: {e}")
            print(f"[SEARCH] 调试：Worker异常详情 = {traceback.format_exc()}")
            config.logger.error(f"Worker线程执行失败: {e}", exc_info=True)
            raise

    def _post(self,text,type='logs'):
        try:
            self.uito.emit(json.dumps({"text":text,"type":type}))
        except:
            pass

    def _exit(self):
        if config.exit_soft or config.current_status != 'ing':
            return True
        return False

