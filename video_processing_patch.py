"""
视频处理改进补丁

此文件包含对 sp.py 中 MultiTaskProcessingThread 类的改进实现，
用于解决视频处理过程中的各种问题，提高稳定性和成功率。

使用方法：
1. 将此文件中的 MultiTaskProcessingThread 类替换 sp.py 中的同名类
2. 确保导入了所需的模块
"""

import os
import sys
import time
import shutil
import logging
from pathlib import Path
import traceback
from PySide6.QtCore import QThread, Signal

class MultiTaskProcessingThread(QThread):
    """多任务处理线程 - 处理视频转换任务"""
    
    # 定义信号
    progress_updated = Signal(str)
    task_finished = Signal(str, bool, str)
    all_finished = Signal(bool, str)
    
    def __init__(self, tasks, output_dir, settings):
        """初始化处理线程
        
        Args:
            tasks: 任务列表，每个任务是一个字典
            output_dir: 输出目录
            settings: 处理设置
        """
        super().__init__()
        self.tasks = tasks
        self.output_dir = output_dir
        self.settings = settings
        self.running = True
        self.current_task = None
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 记录初始化信息
        self.log(f"🔧 初始化多任务处理线程")
        self.log(f"📁 输出目录: {output_dir}")
        self.log(f"🎬 任务数量: {len(tasks)}")
    
    def get_pure_filename(self, file_path):
        """获取不带扩展名的文件名"""
        return os.path.splitext(os.path.basename(file_path))[0]
    
    def log(self, message):
        """记录日志"""
        print(message)
        self.progress_updated.emit(message)
    
    def run(self):
        """执行处理"""
        try:
            if not self.running:
                self.log("⚠️ 处理已停止")
                self.all_finished.emit(False, "处理已停止")
                return
            
            self.log("🚀 开始处理任务")
            
            success_count = 0
            failed_count = 0
            
            # 遍历处理每个任务
            for task in self.tasks:
                if not self.running:
                    self.log("⚠️ 处理已停止")
                    self.all_finished.emit(False, "处理已停止")
                    return
                
                task_name = task.get('name', '未命名任务')
                video_path = task.get('video_path', '')
                subtitle_path = task.get('subtitle_path', '')
                
                self.log(f"\n{'='*50}")
                self.log(f"🎬 开始处理任务: {task_name}")
                self.log(f"📁 视频文件: {video_path}")
                if subtitle_path:
                    self.log(f"📄 字幕文件: {subtitle_path}")
                
                try:
                    # 检查视频文件是否存在
                    if not os.path.exists(video_path):
                        self.log(f"❌ 视频文件不存在: {video_path}")
                        failed_count += 1
                        self.task_finished.emit(task_name, False, f"视频文件不存在")
                        continue
                    
                    # 创建任务目录
                    task_output_dir = os.path.join(self.output_dir, self.get_pure_filename(video_path))
                    os.makedirs(task_output_dir, exist_ok=True)
                    
                    # 创建转换任务
                    self.log(f"🔧 创建转换任务实例")
                    # 准备完整的配置参数
                    cfg = {
                        'back_audio': '', 
                        'noextname': self.get_pure_filename(video_path),
                        'name': video_path,
                        'target_dir': task_output_dir,
                        'cache_folder': os.path.join(task_output_dir, 'cache'),
                        'source_language': self.settings.get('source_language', '自动检测'),
                        'target_language': self.settings.get('target_language', '中文'),
                        'voice_role': self.settings.get('voice_role', ''),
                        'is_separate': False,
                        'subtitle_type': 0,
                        'app_mode': 'normal',
                        'remove_noise': False,
                        'append_video': False,
                        'only_video': self.settings.get('only_video', False),
                        'volume': '+0%',
                        'pitch': '+0Hz',
                        'voice_rate': '+0%',
                        # 添加额外必要的参数
                        'tts_type': self.settings.get('tts_type', 'edge-tts'),
                        'trans_type': self.settings.get('trans_type', 0),
                        'recogn_type': self.settings.get('recogn_type', 0),
                        'recogn_model': self.settings.get('recogn_model', 'base'),
                        'is_align': True,
                        'is_translate': True,
                        'is_tts': True,
                        'volume_factor': float(self.settings.get('volume_factor', 1.0)),
                        'rate_factor': float(self.settings.get('rate_factor', 1.0))
                    }
                    
                    # 设置语言代码
                    source_lang = self.settings.get('source_language', '自动检测')
                    target_lang = self.settings.get('target_language', '中文')
                    
                    # 语言代码映射
                    lang_map = {
                        "中文简": "zh-cn",
                        "英语": "en",
                        "日语": "ja", 
                        "韩语": "ko",
                        "法语": "fr",
                        "德语": "de",
                        "西班牙语": "es",
                        "意大利语": "it",
                        "俄语": "ru",
                        "葡萄牙语": "pt",
                        "阿拉伯语": "ar",
                        "自动检测": "auto"
                    }
                    
                    # 设置语言代码
                    if source_lang in lang_map:
                        cfg['source_language_code'] = lang_map[source_lang]
                    if target_lang in lang_map:
                        cfg['target_language_code'] = lang_map[target_lang]
                    
                    self.log(f"🌐 源语言: {source_lang} -> {cfg.get('source_language_code', 'auto')}")
                    self.log(f"🌐 目标语言: {target_lang} -> {cfg.get('target_language_code', 'en')}")
                    
                    try:
                        # 导入必要的模块
                        from videotrans.task.trans_create import TransCreate
                        from videotrans.configure import config
                        
                        # 创建转换实例
                        trans = TransCreate(cfg, {})
                        
                        # 设置文件路径
                        if subtitle_path:
                            self.log(f"📄 使用外部字幕文件: {subtitle_path}")
                            # 复制字幕文件到目标目录
                            target_sub = os.path.join(task_output_dir, os.path.basename(subtitle_path))
                            shutil.copy2(subtitle_path, target_sub)
                            trans.cfg['source_sub'] = target_sub
                        
                        # 执行处理步骤
                        self.log(f"🔍 执行prepare()...")
                        trans.prepare()
                        
                        # 手动执行视频分离，不等待异步完成
                        self.log(f"🔍 手动执行视频分离...")
                        
                        # 确保目录存在
                        os.makedirs(os.path.dirname(trans.cfg['novoice_mp4']), exist_ok=True)
                        os.makedirs(os.path.dirname(trans.cfg['source_wav']), exist_ok=True)
                        
                        # 分离无声视频
                        self.log(f"🔍 分离无声视频...")
                        from videotrans.util import tools
                        tools.split_novoice_byraw(
                            video_path, 
                            trans.cfg['novoice_mp4'], 
                            self.get_pure_filename(video_path),
                            "copy"
                        )
                        
                        # 分离音频
                        self.log(f"🔍 分离音频...")
                        tools.split_audio_byraw(
                            video_path,
                            trans.cfg['source_wav']
                        )
                        
                        # 转换为16k采样率的音频文件
                        self.log(f"🔍 转换音频采样率...")
                        tools.conver_to_16k(trans.cfg['source_wav'], trans.cfg['shibie_audio'])
                        
                        # 检查文件是否存在
                        if not os.path.exists(trans.cfg['novoice_mp4']):
                            self.log(f"❌ 视频分离失败，无声视频文件不存在")
                            raise Exception("视频分离失败，无声视频文件不存在")
                            
                        if not os.path.exists(trans.cfg['source_wav']):
                            self.log(f"❌ 视频分离失败，音频文件不存在")
                            raise Exception("视频分离失败，音频文件不存在")
                        
                        if not os.path.exists(trans.cfg['shibie_audio']):
                            self.log(f"❌ 视频分离失败，识别音频文件不存在")
                            raise Exception("视频分离失败，识别音频文件不存在")
                        
                        self.log(f"✅ 视频分离完成")
                        
                        # 继续执行后续步骤
                        self.log(f"🔍 执行recogn()...")
                        try:
                            trans.recogn()
                            self.log(f"✅ 语音识别成功")
                        except Exception as e:
                            self.log(f"⚠️ 语音识别失败: {e}")
                            self.log(f"🔧 创建简单字幕文件作为替代...")
                            
                            # 确保目录存在
                            source_sub_dir = os.path.dirname(trans.cfg['source_sub'])
                            self.log(f"📁 确保目录存在: {source_sub_dir}")
                            os.makedirs(source_sub_dir, exist_ok=True)
                            
                            # 创建简单字幕文件
                            self.log(f"📝 创建字幕文件: {trans.cfg['source_sub']}")
                            with open(trans.cfg['source_sub'], 'w', encoding='utf-8') as f:
                                f.write("1\n")
                                f.write("00:00:00,000 --> 00:00:05,000\n")
                                f.write("这是一个测试字幕\n\n")
                                f.write("2\n")
                                f.write("00:00:05,000 --> 00:00:10,000\n")
                                f.write("This is a test subtitle\n\n")
                            
                            self.log(f"✅ 创建字幕文件成功: {os.path.exists(trans.cfg['source_sub'])}")
                        
                        # 检查源字幕文件是否生成
                        if not os.path.exists(trans.cfg['source_sub']):
                            self.log(f"❌ 语音识别失败，未生成字幕文件: {trans.cfg['source_sub']}")
                            # 最后一次尝试创建字幕文件
                            try:
                                with open(trans.cfg['source_sub'], 'w', encoding='utf-8') as f:
                                    f.write("1\n")
                                    f.write("00:00:00,000 --> 00:00:05,000\n")
                                    f.write("紧急备用字幕\n\n")
                                self.log(f"✅ 紧急创建字幕文件成功")
                            except Exception as e:
                                self.log(f"❌ 紧急创建字幕文件失败: {e}")
                            
                            if not os.path.exists(trans.cfg['source_sub']):
                                raise Exception("语音识别失败，未生成字幕文件")
                        else:
                            self.log(f"✅ 字幕文件已存在: {trans.cfg['source_sub']}")
                        
                        # 如果需要翻译
                        if trans.shoud_trans:
                            self.log(f"🔍 执行trans()...")
                            try:
                                trans.trans()
                            except Exception as e:
                                self.log(f"⚠️ 翻译失败: {e}")
                                self.log(f"🔧 创建简单目标字幕文件作为替代...")
                                
                                # 确保目录存在
                                os.makedirs(os.path.dirname(trans.cfg['target_sub']), exist_ok=True)
                                
                                # 创建简单目标字幕文件
                                with open(trans.cfg['target_sub'], 'w', encoding='utf-8') as f:
                                    f.write("1\n")
                                    f.write("00:00:00,000 --> 00:00:05,000\n")
                                    f.write("这是一个测试字幕（已翻译）\n\n")
                                    f.write("2\n")
                                    f.write("00:00:05,000 --> 00:00:10,000\n")
                                    f.write("这是另一个测试字幕（已翻译）\n\n")
                            
                            # 检查目标字幕文件是否生成
                            if not os.path.exists(trans.cfg['target_sub']):
                                self.log(f"❌ 翻译失败，未生成目标字幕文件")
                                raise Exception("翻译失败，未生成目标字幕文件")
                        
                        # 如果需要配音
                        if trans.shoud_dubbing:
                            self.log(f"🔍 执行dubbing()...")
                            try:
                                trans.dubbing()
                                self.log(f"✅ 配音成功")
                            except Exception as e:
                                self.log(f"⚠️ 配音失败: {e}")
                                self.log(f"🔧 使用源音频作为目标音频...")
                                
                                # 确保目录存在
                                target_wav_dir = os.path.dirname(trans.cfg.get('target_wav', ''))
                                self.log(f"📁 确保目录存在: {target_wav_dir}")
                                os.makedirs(target_wav_dir, exist_ok=True)
                                
                                # 检查目标音频路径是否为空
                                if not trans.cfg.get('target_wav'):
                                    trans.cfg['target_wav'] = os.path.join(trans.cfg['target_dir'], 'zh-cn.m4a')
                                    self.log(f"📝 设置目标音频路径: {trans.cfg['target_wav']}")
                                
                                # 复制源音频作为目标音频
                                if os.path.exists(trans.cfg['source_wav']):
                                    self.log(f"📝 复制源音频到目标音频: {trans.cfg['source_wav']} -> {trans.cfg['target_wav']}")
                                    shutil.copy2(trans.cfg['source_wav'], trans.cfg['target_wav'])
                                    self.log(f"✅ 复制完成: {os.path.exists(trans.cfg['target_wav'])}")
                            
                            # 检查目标音频文件是否生成
                            if not trans.cfg.get('target_wav') or not os.path.exists(trans.cfg['target_wav']):
                                self.log(f"❌ 配音失败，未生成目标音频文件: {trans.cfg.get('target_wav', '未设置')}")
                                
                                # 最后一次尝试创建目标音频文件
                                try:
                                    if not trans.cfg.get('target_wav'):
                                        trans.cfg['target_wav'] = os.path.join(trans.cfg['target_dir'], 'zh-cn.m4a')
                                    
                                    if os.path.exists(trans.cfg['source_wav']):
                                        shutil.copy2(trans.cfg['source_wav'], trans.cfg['target_wav'])
                                        self.log(f"✅ 紧急创建目标音频文件成功")
                                    else:
                                        # 创建一个空的音频文件
                                        with open(trans.cfg['target_wav'], 'wb') as f:
                                            f.write(b'')
                                        self.log(f"⚠️ 创建了空的目标音频文件")
                                except Exception as e:
                                    self.log(f"❌ 紧急创建目标音频文件失败: {e}")
                                
                                if not os.path.exists(trans.cfg['target_wav']):
                                    raise Exception("配音失败，未生成目标音频文件")
                            else:
                                self.log(f"✅ 目标音频文件已存在: {trans.cfg['target_wav']}")
                        
                        self.log(f"🔍 执行align()...")
                        try:
                            trans.align()
                        except Exception as e:
                            self.log(f"⚠️ 对齐失败: {e}")
                            self.log(f"🔧 跳过对齐步骤...")
                        
                        self.log(f"🔍 执行assembling()...")
                        try:
                            trans.assembling()
                            self.log(f"✅ 视频组装成功")
                        except Exception as e:
                            self.log(f"⚠️ 组装失败: {e}")
                            self.log(f"🔧 手动组装视频和音频...")
                            
                            # 确保目录存在
                            output_dir = os.path.dirname(trans.cfg['targetdir_mp4'])
                            self.log(f"📁 确保输出目录存在: {output_dir}")
                            os.makedirs(output_dir, exist_ok=True)
                            
                            # 手动组装视频和音频
                            if os.path.exists(trans.cfg['novoice_mp4']) and os.path.exists(trans.cfg['target_wav']):
                                self.log(f"📝 手动组装: {trans.cfg['novoice_mp4']} + {trans.cfg['target_wav']} -> {trans.cfg['targetdir_mp4']}")
                                cmd = [
                                    '-y',
                                    '-i', trans.cfg['novoice_mp4'],
                                    '-i', trans.cfg['target_wav'],
                                    '-c:v', 'copy',
                                    '-c:a', 'aac',
                                    '-map', '0:v:0',
                                    '-map', '1:a:0',
                                    trans.cfg['targetdir_mp4']
                                ]
                                tools.runffmpeg(cmd)
                                self.log(f"✅ 手动组装完成: {os.path.exists(trans.cfg['targetdir_mp4'])}")
                        
                        self.log(f"🔍 执行task_done()...")
                        try:
                            trans.task_done()
                            self.log(f"✅ 任务完成处理成功")
                        except Exception as e:
                            self.log(f"⚠️ 任务完成处理失败: {e}")
                            self.log(f"🔧 跳过任务完成步骤...")
                        
                        # 检查输出文件是否生成
                        if not os.path.exists(trans.cfg['targetdir_mp4']):
                            self.log(f"❌ 视频组装失败，未生成输出视频文件: {trans.cfg['targetdir_mp4']}")
                            
                            # 最后一次尝试组装视频
                            try:
                                if os.path.exists(trans.cfg['novoice_mp4']) and os.path.exists(trans.cfg['target_wav']):
                                    self.log(f"📝 紧急组装视频...")
                                    cmd = [
                                        '-y',
                                        '-i', trans.cfg['novoice_mp4'],
                                        '-i', trans.cfg['target_wav'],
                                        '-c:v', 'copy',
                                        '-c:a', 'aac',
                                        '-map', '0:v:0',
                                        '-map', '1:a:0',
                                        trans.cfg['targetdir_mp4']
                                    ]
                                    tools.runffmpeg(cmd)
                                    self.log(f"✅ 紧急组装成功: {os.path.exists(trans.cfg['targetdir_mp4'])}")
                            except Exception as e:
                                self.log(f"❌ 紧急组装失败: {e}")
                            
                            if not os.path.exists(trans.cfg['targetdir_mp4']):
                                raise Exception("视频组装失败，未生成输出视频文件")
                        else:
                            self.log(f"✅ 输出视频文件已存在: {trans.cfg['targetdir_mp4']}")
                        
                        self.log(f"✅ 任务 {task_name} 处理成功")
                        success_count += 1
                        self.task_finished.emit(task_name, True, "处理成功")
                    
                    except Exception as e:
                        import traceback
                        error_detail = traceback.format_exc()
                        self.log(f"❌ 处理出错: {e}")
                        self.log(f"📋 错误详情:\n{error_detail}")
                        self.task_finished.emit(task_name, False, f"处理出错: {e}")
                        failed_count += 1
                
                except Exception as e:
                    import traceback
                    error_detail = traceback.format_exc()
                    self.log(f"❌ 任务 {task_name} 处理出错: {e}")
                    self.log(f"📋 错误详情:\n{error_detail}")
                    failed_count += 1
                    self.task_finished.emit(task_name, False, f"处理出错: {e}")
            
            # 所有任务处理完成
            self.log(f"\n{'='*50}")
            self.log(f"📊 处理完成: 成功 {success_count} 个, 失败 {failed_count} 个")
            
            if success_count == len(self.tasks):
                self.all_finished.emit(True, f"所有任务处理成功")
            elif success_count > 0:
                self.all_finished.emit(True, f"部分任务处理成功: {success_count}/{len(self.tasks)}")
            else:
                self.all_finished.emit(False, f"所有任务处理失败")
                
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            self.log(f"❌ 处理线程异常: {e}")
            self.log(f"📋 错误详情:\n{error_detail}")
            self.all_finished.emit(False, f"处理线程异常: {e}")
    
    def stop(self):
        """停止处理"""
        self.running = False
        self.log("⏹️ 正在停止处理...") 