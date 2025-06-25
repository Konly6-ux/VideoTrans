"""
增强版VideoTrans主窗口
包含三个核心模型选择：识别模型、翻译模型、配音模型
实现模型间的联动逻辑
"""
import os
import sys
import time
import subprocess
from pathlib import Path
from typing import Optional, Dict, List

from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont, QIcon, QDragEnterEvent, QDropEvent, QGuiApplication
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QComboBox, QProgressBar, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QCheckBox, QFrame, QSplitter, QRadioButton, QButtonGroup
)

# 导入模型定义
try:
    from videotrans import recognition, translator, tts
    from videotrans.configure import config
except ImportError:
    # 如果导入失败，使用简化的定义
    class recognition:
        FASTER_WHISPER = 0
        OPENAI_WHISPER = 1
        FUNASR_CN = 2
        GOOGLE_SPEECH = 8
        
    class translator:
        GOOGLE_INDEX = 0
        MICROSOFT_INDEX = 1
        MyMemoryAPI_INDEX = 2
        OTT_INDEX = 6
        FREEGOOGLE_INDEX = 14
        LIBRE_INDEX = 16
        GLM4FLASH_INDEX = 19
        QWEN257B_INDEX = 20
        
    class tts:
        EDGE_TTS = 0
        COSYVOICE_TTS = 1
        CHATTTS = 2
        FISHTTS = 4
        GPTSOVITS_TTS = 6
        CLONE_VOICE_TTS = 7
        GOOGLE_TTS = 10
        F5_TTS = 13
        KOKORO_TTS = 14


class ModelManager:
    """模型管理器，处理模型选择和联动逻辑"""
    
    def __init__(self):
        self.init_model_configs()
    
    def init_model_configs(self):
        """初始化模型配置"""
        # 识别模型配置（仅免费和本地）
        self.recognition_models = {
            "Faster-Whisper(本地)": {
                "type": recognition.FASTER_WHISPER,
                "models": ["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
                "free": True,
                "local": True,
                "description": "本地运行的Whisper模型，速度快。large-v3-turbo比large-v3更快"
            },
            "OpenAI-Whisper(本地)": {
                "type": recognition.OPENAI_WHISPER,
                "models": ["tiny", "base", "small", "medium", "large-v3"],
                "free": True,
                "local": True,
                "description": "OpenAI原版Whisper模型，精度高"
            },
            "FunASR中文(本地)": {
                "type": recognition.FUNASR_CN,
                "models": ["paraformer-zh", "SenseVoiceSmall"],
                "free": True,
                "local": True,
                "description": "专门针对中文优化的识别模型"
            },
            "Google语音识别(免费)": {
                "type": recognition.GOOGLE_SPEECH,
                "models": ["default"],
                "free": True,
                "local": False,
                "description": "Google免费语音识别API"
            }
        }
        
        # 翻译模型配置（仅免费和本地）
        self.translation_models = {
            "Google翻译(免费)": {
                "type": translator.GOOGLE_INDEX,
                "free": True,
                "local": False,
                "description": "Google免费翻译服务"
            },
            "微软翻译(免费)": {
                "type": translator.MICROSOFT_INDEX,
                "free": True,
                "local": False,
                "description": "微软免费翻译服务"
            },
            "MyMemory API(免费)": {
                "type": translator.MyMemoryAPI_INDEX,
                "free": True,
                "local": False,
                "description": "MyMemory免费翻译API"
            },
            "OTT翻译(本地)": {
                "type": translator.OTT_INDEX,
                "free": True,
                "local": True,
                "description": "本地离线翻译模型"
            },
            "FreeGoogle(免费)": {
                "type": translator.FREEGOOGLE_INDEX,
                "free": True,
                "local": False,
                "description": "免费Google翻译接口"
            },
            "LibreTranslate(本地)": {
                "type": translator.LIBRE_INDEX,
                "free": True,
                "local": True,
                "description": "开源本地翻译服务"
            },
            "GLM-4-flash(免费)": {
                "type": translator.GLM4FLASH_INDEX,
                "free": True,
                "local": False,
                "description": "智谱AI免费模型"
            },
            "Qwen2.5-7b(免费)": {
                "type": translator.QWEN257B_INDEX,
                "free": True,
                "local": False,
                "description": "阿里千问免费模型"
            }
        }
        
        # TTS模型配置（仅免费和本地）
        self.tts_models = {
            "Edge-TTS(免费)": {
                "type": tts.EDGE_TTS,
                "free": True,
                "local": False,
                "description": "微软Edge免费语音合成",
                "voices": self.get_edge_voices()
            },
            "CosyVoice(本地)": {
                "type": tts.COSYVOICE_TTS,
                "free": True,
                "local": True,
                "description": "本地CosyVoice语音合成",
                "voices": ["default"]
            },
            "ChatTTS(本地)": {
                "type": tts.CHATTTS,
                "free": True,
                "local": True,
                "description": "本地ChatTTS语音合成",
                "voices": ["default"]
            },
            "FishTTS(本地)": {
                "type": tts.FISHTTS,
                "free": True,
                "local": True,
                "description": "本地FishTTS语音合成",
                "voices": ["default"]
            },
            "GPT-SoVITS(本地)": {
                "type": tts.GPTSOVITS_TTS,
                "free": True,
                "local": True,
                "description": "本地GPT-SoVITS语音克隆",
                "voices": ["default"]
            },
            "F5-TTS(本地)": {
                "type": tts.F5_TTS,
                "free": True,
                "local": True,
                "description": "本地F5-TTS语音合成",
                "voices": ["default"]
            },
            "Google TTS(免费)": {
                "type": tts.GOOGLE_TTS,
                "free": True,
                "local": False,
                "description": "Google免费语音合成",
                "voices": ["default"]
            }
        }
    
    def get_edge_voices(self) -> Dict[str, List[str]]:
        """获取Edge-TTS语音角色 - 使用真实的角色列表"""
        try:
            from videotrans.util import tools
            # 尝试获取真实的Edge-TTS角色列表
            edge_roles = tools.get_edge_rolelist()
            if edge_roles and len(edge_roles) > 0:
                # 转换为我们需要的格式
                voice_map = {}
                lang_mapping = {
                    'zh': '中文',
                    'en': '英语', 
                    'ja': '日语',
                    'ko': '韩语',
                    'fr': '法语',
                    'de': '德语',
                    'es': '西班牙语',
                    'it': '意大利语',
                    'ru': '俄语',
                    'pt': '葡萄牙语',
                    'ar': '阿拉伯语'
                }
                
                for lang_code, roles in edge_roles.items():
                    if lang_code in lang_mapping:
                        # 过滤掉"No"选项
                        filtered_roles = [role for role in roles if role != "No"]
                        if filtered_roles:
                            voice_map[lang_mapping[lang_code]] = filtered_roles
                
                if voice_map:
                    return voice_map
        except Exception as e:
            print(f"获取Edge-TTS角色失败: {e}")
        
        # 如果获取失败，使用默认角色列表
        return {
            "中文": ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural", "zh-CN-YunjianNeural", "zh-CN-YunxiaNeural"],
            "英语": ["en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural", "en-GB-SoniaNeural", "en-AU-NatashaNeural"],
            "日语": ["ja-JP-NanamiNeural", "ja-JP-KeitaNeural", "ja-JP-AoiNeural", "ja-JP-ShioriNeural"],
            "韩语": ["ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural"],
            "法语": ["fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-CA-SylvieNeural"],
            "德语": ["de-DE-KatjaNeural", "de-DE-ConradNeural", "de-AT-IngridNeural"],
            "西班牙语": ["es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-MX-DaliaNeural"],
            "意大利语": ["it-IT-ElsaNeural", "it-IT-DiegoNeural", "it-IT-IsabellaNeural"],
            "俄语": ["ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural"],
            "葡萄牙语": ["pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-PT-RaquelNeural"],
            "阿拉伯语": ["ar-SA-ZariyahNeural", "ar-SA-HamedNeural", "ar-EG-SalmaNeural"]
        }
    
    def get_available_models(self, model_type: str) -> List[str]:
        """获取可用模型列表"""
        if model_type == "recognition":
            return list(self.recognition_models.keys())
        elif model_type == "translation":
            return list(self.translation_models.keys())
        elif model_type == "tts":
            return list(self.tts_models.keys())
        return []
    
    def get_model_info(self, model_type: str, model_name: str) -> Dict:
        """获取模型信息"""
        if model_type == "recognition":
            return self.recognition_models.get(model_name, {})
        elif model_type == "translation":
            return self.translation_models.get(model_name, {})
        elif model_type == "tts":
            return self.tts_models.get(model_name, {})
        return {}

    def detect_local_models(self):
        """检测本地可用的模型"""
        try:
            from pathlib import Path
            models_dir = Path("models")
            self.local_models = []
            
            if not models_dir.exists():
                return
            
            # 检查 OpenAI Whisper .pt 文件
            pt_files = {
                "tiny": "tiny.pt",
                "base": "base.pt", 
                "small": "small.pt",
                "medium": "medium.pt",
                "large-v3": "large-v3.pt"
            }
            
            for model_name, pt_file in pt_files.items():
                if (models_dir / pt_file).exists():
                    self.local_models.append(model_name)
                    print(f"✅ 检测到OpenAI Whisper模型: {model_name}")
            
            # 检查 Faster-Whisper 模型目录
            faster_models = {
                "tiny": ["models--systran--faster-whisper-tiny", 
                        "models--Systran--faster-whisper-tiny",
                        "models--mobiuslabsgmbh--faster-whisper-tiny"],
                "base": ["models--Systran--faster-whisper-base",
                        "models--systran--faster-whisper-base"], 
                "small": ["models--Systran--faster-whisper-small",
                         "models--systran--faster-whisper-small"],
                "medium": ["models--Systran--faster-whisper-medium",
                          "models--systran--faster-whisper-medium"],
                "large-v3": ["models--Systran--faster-whisper-large-v3",
                            "models--systran--faster-whisper-large-v3"],
                "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                                  "models--Systran--faster-whisper-large-v3-turbo"]
            }
            
            for model_name, possible_dirs in faster_models.items():
                for dir_name in possible_dirs:
                    model_dir = models_dir / dir_name
                    if model_dir.exists():
                        snapshots_dir = model_dir / "snapshots"
                        if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                            if model_name not in self.local_models:
                                self.local_models.append(model_name)
                                print(f"✅ 检测到Faster-Whisper模型: {model_name}")
                            break
            
            print(f"🎯 总共检测到 {len(self.local_models)} 个本地模型: {self.local_models}")
            
        except Exception as e:
            print(f"⚠️ 检测本地模型时出错: {e}")
            self.local_models = []


class MultiTaskProcessingThread(QThread):
    """多任务处理线程，支持单文件和批量处理"""
    progress_updated = Signal(str)  # 状态文本
    task_finished = Signal(str, bool, str)  # 任务名称, 是否成功, 结果消息
    all_finished = Signal(bool, str)  # 所有任务完成, 是否成功, 总结消息
    
    def __init__(self, tasks: List[Dict], output_dir: str, settings: dict):
        super().__init__()
        self.tasks = tasks  # 任务列表
        self.output_dir = output_dir
        self.settings = settings
        self.should_stop = False
        self.current_processor = None
        self.completed_tasks = 0
        self.failed_tasks = 0
    
    def stop(self):
        self.should_stop = True
        try:
            from videotrans.configure import config
            config.exit_soft = True
            if self.current_processor:
                self.current_processor.hasend = True
        except:
            pass
    
    def run(self):
        """处理所有任务"""
        try:
            from videotrans.configure import config
            from videotrans.task.trans_create import TransCreate
            from videotrans.task.job import start_thread
            from videotrans.util import tools
            from videotrans import recognition, translator, tts
            import uuid
            from pathlib import Path
            
            self.progress_updated.emit(f"🚀 开始处理 {len(self.tasks)} 个任务...")
            
            # 启动后台处理线程
            try:
                start_thread()
                self.progress_updated.emit("✅ 后台处理线程已启动")
            except Exception as e:
                self.progress_updated.emit(f"⚠️ 后台线程启动警告: {str(e)}")
            
            total_tasks = len(self.tasks)
            
            for i, task in enumerate(self.tasks, 1):
                if self.should_stop:
                    self.progress_updated.emit("🛑 用户停止处理")
                    break
                
                task_name = task['name']
                video_path = task['video_path']
                subtitle_path = task.get('subtitle_path')
                
                self.progress_updated.emit(f"📋 [{i}/{total_tasks}] 开始处理: {task_name}")
                
                try:
                    # 创建任务专用输出目录
                    task_output_path = Path(self.output_dir) / task_name
                    task_output_path.mkdir(parents=True, exist_ok=True)
                    
                    # 重置处理状态
                    config.exit_soft = False
                    config.current_status = 'ing'
                    
                    # 创建处理配置
                    cfg = self._create_task_config(video_path, subtitle_path, task_output_path)
                    
                    # 创建视频对象
                    video_obj = self._create_video_object(video_path, task_output_path)
                    
                    # 创建处理实例
                    self.current_processor = TransCreate(cfg, video_obj)
                    
                    # 添加到处理队列
                    config.prepare_queue.append(self.current_processor)
                    
                    # 监控单个任务处理
                    success = self._monitor_task_processing(task_name)
                    
                    if success:
                        self.completed_tasks += 1
                        result_msg = f"任务完成: {task_name}"
                        self.task_finished.emit(task_name, True, result_msg)
                        self.progress_updated.emit(f"✅ [{i}/{total_tasks}] {task_name} 处理完成")
                    else:
                        self.failed_tasks += 1
                        result_msg = f"任务失败: {task_name}"
                        self.task_finished.emit(task_name, False, result_msg)
                        self.progress_updated.emit(f"❌ [{i}/{total_tasks}] {task_name} 处理失败")
                        
                except Exception as e:
                    self.failed_tasks += 1
                    error_msg = f"任务 {task_name} 异常: {str(e)}"
                    self.task_finished.emit(task_name, False, error_msg)
                    self.progress_updated.emit(f"❌ [{i}/{total_tasks}] {error_msg}")
            
            # 生成总结报告
            if not self.should_stop:
                total_processed = self.completed_tasks + self.failed_tasks
                summary = f"批量处理完成！\n"
                summary += f"总任务数: {total_tasks}\n"
                summary += f"成功: {self.completed_tasks}\n"
                summary += f"失败: {self.failed_tasks}\n"
                summary += f"输出目录: {self.output_dir}"
                
                success = self.failed_tasks == 0
                self.all_finished.emit(success, summary)
            
        except Exception as e:
            import traceback
            error_msg = f"批量处理失败: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.all_finished.emit(False, error_msg)
    
    def _monitor_task_processing(self, task_name: str) -> bool:
        """监控单个任务处理"""
        try:
            from videotrans.configure import config
            import time
            
            max_wait_time = 1800  # 每个任务最多等待30分钟
            wait_time = 0
            
            while wait_time < max_wait_time:
                if self.should_stop or config.exit_soft:
                    return False
                
                if self.current_processor:
                    current_status = getattr(self.current_processor, 'status_text', '处理中...')
                    current_precent = getattr(self.current_processor, 'precent', 0)
                    has_ended = getattr(self.current_processor, 'hasend', False)
                    
                    # 更新进度
                    progress_text = f"[{task_name}] {current_status} ({current_precent}%)"
                    self.progress_updated.emit(progress_text)
                    
                    if has_ended:
                        return current_precent >= 100
                
                time.sleep(2)
                wait_time += 2
            
            # 超时
            self.progress_updated.emit(f"⏰ 任务 {task_name} 处理超时")
            return False
            
        except Exception as e:
            self.progress_updated.emit(f"❌ 监控任务 {task_name} 时出错: {str(e)}")
            return False
    
    def _create_task_config(self, video_path: str, subtitle_path: str, output_path: Path) -> dict:
        """为单个任务创建配置"""
        # 语言映射
        lang_map = {
            "中文简": "zh-cn", "英语": "en", "日语": "ja", "韩语": "ko",
            "法语": "fr", "德语": "de", "西班牙语": "es", "意大利语": "it",
            "俄语": "ru", "葡萄牙语": "pt", "阿拉伯语": "ar", "自动检测": "auto"
        }
        
        return {
            'source_language': self.settings.get('source_language', '中文简'),
            'target_language': self.settings.get('target_language', '英语'),
            'source_language_code': lang_map.get(self.settings.get('source_language', '中文简'), 'zh-cn'),
            'target_language_code': lang_map.get(self.settings.get('target_language', '英语'), 'en'),
            'model_name': self.settings.get('recognition_submodel', 'tiny'),
            'recogn_type': self._get_recognition_type(),
            'translate_type': self._get_translation_type(),
            'tts_type': self._get_tts_type(),
            'voice_role': self.settings.get('voice_role', 'en-US-AriaNeural'),
            'voice_rate': '+0%',
            'pitch': '+0Hz',
            'volume': '+0%',
            'voice_autorate': True,
            'video_autorate': True,
            'auto_align': True,
            'preserve_breath': self.settings.get('preserve_breath', True),
            'target_dir': str(output_path),
            'subtitle_file': subtitle_path,  # 传递字幕文件路径
            'clear_cache': self.settings.get('clear_cache', True),
            'only_video': self.settings.get('only_video', False),
            'is_separate': False,
            'back_audio': '',
            'subtitle_type': 0,
            'remove_noise': False,
            'cuda': False,
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'subtitles': '',
            'app_mode': 'biaozhun'
        }
    
    def _get_recognition_type(self):
        from videotrans import recognition
        model = self.settings.get('recognition_model', 'Faster-Whisper(本地)')
        if "OpenAI-Whisper" in model:
            return recognition.OPENAI_WHISPER
        elif "FunASR" in model:
            return recognition.FUNASR_CN
        elif "Google" in model:
            return recognition.GOOGLE_SPEECH
        return recognition.FASTER_WHISPER
    
    def _get_translation_type(self):
        from videotrans import translator
        model = self.settings.get('translation_model', 'Google翻译(免费)')
        if "微软" in model:
            return translator.MICROSOFT_INDEX
        elif "MyMemory" in model:
            return translator.MyMemoryAPI_INDEX
        elif "OTT" in model:
            return translator.OTT_INDEX
        elif "FreeGoogle" in model:
            return translator.FREEGOOGLE_INDEX
        elif "LibreTranslate" in model:
            return translator.LIBRE_INDEX
        elif "GLM-4" in model:
            return translator.GLM4FLASH_INDEX
        elif "Qwen" in model:
            return translator.QWEN257B_INDEX
        return translator.GOOGLE_INDEX
    
    def _get_tts_type(self):
        from videotrans import tts
        model = self.settings.get('tts_model', 'Edge-TTS(免费)')
        if "CosyVoice" in model:
            return tts.COSYVOICE_TTS
        elif "ChatTTS" in model:
            return tts.CHATTTS
        elif "FishTTS" in model:
            return tts.FISHTTS
        elif "GPT-SoVITS" in model:
            return tts.GPTSOVITS_TTS
        elif "F5-TTS" in model:
            return tts.F5_TTS
        elif "Google TTS" in model:
            return tts.GOOGLE_TTS
        return tts.EDGE_TTS
    
    def _create_video_object(self, video_path: str, output_path: Path) -> dict:
        """创建视频对象"""
        video_path_obj = Path(video_path)
        import hashlib
        uuid_str = hashlib.md5(str(video_path_obj).encode()).hexdigest()[:10]
        
        return {
            'name': str(video_path_obj),
            'dirname': str(video_path_obj.parent),
            'basename': video_path_obj.name,
            'noextname': video_path_obj.stem,
            'ext': video_path_obj.suffix[1:],
            'target_dir': str(output_path),
            'uuid': uuid_str
        }


class RealProcessingThread(QThread):
    """真实的处理线程，使用原始项目的队列系统"""
    progress_updated = Signal(str)  # 状态文本
    finished = Signal(bool, str)  # 是否成功，结果消息
    
    def __init__(self, video_path: str, output_dir: str, settings: dict):
        super().__init__()
        self.video_path = video_path
        self.output_dir = output_dir
        self.settings = settings
        self.should_stop = False
        self.processor = None
    
    def stop(self):
        self.should_stop = True
        try:
            from videotrans.configure import config
            config.exit_soft = True
            if self.processor:
                self.processor.hasend = True
        except:
            pass
    
    def run(self):
        """真实的处理流程，使用原始项目的队列系统"""
        try:
            # 导入必要的模块
            try:
                from videotrans.configure import config
                from videotrans.task.trans_create import TransCreate
                from videotrans.task.job import start_thread
                from videotrans.util import tools
                from videotrans import recognition, translator, tts
            except ImportError as e:
                self.finished.emit(False, f"导入模块失败: {str(e)}")
                return
            
            self.progress_updated.emit("🚀 初始化处理系统...")
            
            # 检查视频文件
            if not os.path.exists(self.video_path):
                self.finished.emit(False, "视频文件不存在")
                return
            
            # 创建输出目录
            video_name = Path(self.video_path).stem
            output_path = Path(self.output_dir) / video_name
            output_path.mkdir(parents=True, exist_ok=True)
            
            self.progress_updated.emit(f"📁 输出目录: {output_path}")
            
            # 重置退出标志和状态
            config.exit_soft = False
            config.current_status = 'ing'
            
            # 启动后台处理线程（如果还没启动）
            self.progress_updated.emit("🔧 启动后台处理线程...")
            try:
                start_thread()
                self.progress_updated.emit("✅ 后台处理线程已启动")
            except Exception as e:
                self.progress_updated.emit(f"⚠️ 后台线程启动警告: {str(e)}")
            
            # 创建处理配置
            cfg = self._create_real_config(output_path)
            
            # 创建视频对象
            video_obj = self._create_video_object(output_path)
            
            self.progress_updated.emit("🎬 创建处理实例...")
            
            # 创建TransCreate处理实例
            self.processor = TransCreate(cfg, video_obj)
            
            # 将任务添加到准备队列，让原始系统处理
            self.progress_updated.emit("📋 将任务加入处理队列...")
            config.prepare_queue.append(self.processor)
            
            # 监控处理进度
            self.progress_updated.emit("👀 监控处理进度...")
            self._monitor_processing()
            
        except Exception as e:
            import traceback
            error_msg = f"处理失败: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.finished.emit(False, error_msg)
    
    def _monitor_processing(self):
        """监控处理进度"""
        try:
            from videotrans.configure import config
            
            # 等待处理完成
            max_wait_time = 3600  # 最大等待1小时
            wait_time = 0
            last_status = ""
            
            while wait_time < max_wait_time:
                if self.should_stop or config.exit_soft:
                    self.finished.emit(False, "用户取消处理")
                    return
                
                # 检查处理器状态
                if self.processor:
                    current_status = getattr(self.processor, 'status_text', '处理中...')
                    current_precent = getattr(self.processor, 'precent', 0)
                    has_ended = getattr(self.processor, 'hasend', False)
                    
                    # 更新进度信息
                    if current_status != last_status:
                        progress_text = f"[{current_precent}%] {current_status}"
                        self.progress_updated.emit(progress_text)
                        last_status = current_status
                    
                    # 检查是否完成
                    if has_ended:
                        if current_precent >= 100:
                            # 查找输出文件
                            output_files = list(Path(self.processor.cfg['target_dir']).glob("*.mp4"))
                            if output_files:
                                output_file = output_files[0]
                                self.finished.emit(True, f"视频处理完成！\n输出文件: {output_file}")
                            else:
                                self.finished.emit(True, f"处理完成！\n输出目录: {self.processor.cfg['target_dir']}")
                        else:
                            self.finished.emit(False, "处理未正常完成")
                        return
                
                # 等待一段时间再检查
                time.sleep(2)
                wait_time += 2
            
            # 超时
            self.finished.emit(False, "处理超时")
            
        except Exception as e:
            self.finished.emit(False, f"监控处理进度时出错: {str(e)}")
    
    def _create_real_config(self, output_path: Path) -> dict:
        """创建真实的处理配置"""
        # 语言映射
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
        
        # 获取模型类型
        recognition_model = self.settings.get('recognition_model', 'Faster-Whisper(本地)')
        translation_model = self.settings.get('translation_model', 'Google翻译(免费)')
        tts_model = self.settings.get('tts_model', 'Edge-TTS(免费)')
        
        # 映射识别类型
        recogn_type = recognition.FASTER_WHISPER
        if "OpenAI-Whisper" in recognition_model:
            recogn_type = recognition.OPENAI_WHISPER
        elif "FunASR" in recognition_model:
            recogn_type = recognition.FUNASR_CN
        elif "Google" in recognition_model:
            recogn_type = recognition.GOOGLE_SPEECH
        
        # 映射翻译类型
        translate_type = translator.GOOGLE_INDEX
        if "微软" in translation_model:
            translate_type = translator.MICROSOFT_INDEX
        elif "MyMemory" in translation_model:
            translate_type = translator.MyMemoryAPI_INDEX
        elif "OTT" in translation_model:
            translate_type = translator.OTT_INDEX
        elif "FreeGoogle" in translation_model:
            translate_type = translator.FREEGOOGLE_INDEX
        elif "LibreTranslate" in translation_model:
            translate_type = translator.LIBRE_INDEX
        elif "GLM-4" in translation_model:
            translate_type = translator.GLM4FLASH_INDEX
        elif "Qwen" in translation_model:
            translate_type = translator.QWEN257B_INDEX
        
        # 映射TTS类型
        tts_type = tts.EDGE_TTS
        if "CosyVoice" in tts_model:
            tts_type = tts.COSYVOICE_TTS
        elif "ChatTTS" in tts_model:
            tts_type = tts.CHATTTS
        elif "FishTTS" in tts_model:
            tts_type = tts.FISHTTS
        elif "GPT-SoVITS" in tts_model:
            tts_type = tts.GPTSOVITS_TTS
        elif "F5-TTS" in tts_model:
            tts_type = tts.F5_TTS
        elif "Google TTS" in tts_model:
            tts_type = tts.GOOGLE_TTS
        
        # 获取语言代码
        source_lang_code = lang_map.get(self.settings.get('source_language', '中文简'), 'zh-cn')
        target_lang_code = lang_map.get(self.settings.get('target_language', '英语'), 'en')
        
        return {
            'source_language': self.settings.get('source_language', '中文简'),
            'target_language': self.settings.get('target_language', '英语'),
            'source_language_code': source_lang_code,
            'target_language_code': target_lang_code,
            'model_name': self.settings.get('recognition_submodel', 'tiny'),
            'recogn_type': recogn_type,
            'translate_type': translate_type,
            'tts_type': tts_type,
            'voice_role': self.settings.get('voice_role', 'en-US-AriaNeural'),
            'voice_rate': '+0%',
            'pitch': '+0Hz', 
            'volume': '+0%',
            'voice_autorate': True,  # 智能调速总是启用
            'video_autorate': True,  # 视频调速总是启用
            'auto_align': True,  # AI对齐总是启用
            'preserve_breath': self.settings.get('preserve_breath', True),  # 新的气口模式设置
            'target_dir': str(output_path),
            'clear_cache': self.settings.get('clear_cache', True),
            'only_video': self.settings.get('only_video', False),
            'is_separate': False,
            'back_audio': '',
            'subtitle_type': 0,
            'remove_noise': False,
            'cuda': False,
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'subtitles': '',
            'app_mode': 'biaozhun'
        }
    
    def _create_video_object(self, output_path: Path) -> dict:
        """创建视频对象"""
        video_path = Path(self.video_path)
        
        # 生成UUID，避免tools依赖
        import hashlib
        uuid_str = hashlib.md5(str(video_path).encode()).hexdigest()[:10]
        
        return {
            'name': str(video_path),
            'dirname': str(video_path.parent),
            'basename': video_path.name,
            'noextname': video_path.stem,
            'ext': video_path.suffix[1:],
            'target_dir': str(output_path),
            'uuid': uuid_str
        }


class EnhancedMainWindow(QMainWindow):
    """增强版主窗口，包含三个模型选择"""
    
    def __init__(self):
        super().__init__()
        self.processing_thread: Optional[RealProcessingThread] = None
        self.current_video_path: Optional[str] = None
        self.current_subtitle_path: Optional[str] = None
        self.current_folder_path: Optional[str] = None
        self.current_output_dir: Optional[str] = None
        self.batch_tasks: List[Dict] = []  # 批量处理任务列表
        self.model_manager = ModelManager()
        
        self.init_ui()
        
    def init_ui(self):
        """初始化界面 - 美化版，自适应各种分辨率"""
        self.setWindowTitle("VideoTrans - 智能视频翻译配音工具 v2.0")
        
        # 智能自适应窗口大小
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        # 根据屏幕分辨率智能调整窗口大小
        if screen_width >= 1920:  # 高分辨率屏幕
            window_width = min(1400, int(screen_width * 0.7))
            window_height = min(900, int(screen_height * 0.8))
        elif screen_width >= 1366:  # 标准分辨率
            window_width = min(1200, int(screen_width * 0.8))
            window_height = min(800, int(screen_height * 0.8))
        else:  # 小屏幕
            window_width = min(1000, int(screen_width * 0.9))
            window_height = min(700, int(screen_height * 0.85))
        
        # 设置最小尺寸确保界面不会太小
        min_width = max(900, int(screen_width * 0.6))
        min_height = max(650, int(screen_height * 0.6))
        self.setMinimumSize(min_width, min_height)
        self.resize(window_width, window_height)
        
        # 居中显示
        self.move((screen_width - window_width) // 2, (screen_height - window_height) // 2)
        
        # 设置窗口图标
        try:
            icon_ico = QIcon("./videotrans/styles/icon.ico")
            if not icon_ico.isNull():
                self.setWindowIcon(icon_ico)
            else:
                icon_png = QIcon("./videotrans/styles/icon.png")
                if not icon_png.isNull():
                    self.setWindowIcon(icon_png)
        except Exception as e:
            print(f"图标加载失败: {e}")
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主界面 - 单一面板设计
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # 创建统一的处理面板
        main_panel = self.create_unified_panel()
        main_layout.addWidget(main_panel)
        
        # 初始化模型检测
        self.model_manager.detect_local_models()
        
        # 触发初始化事件
        self.on_recognition_model_changed()
        self.update_voice_options()
        self.update_model_info()
        self.update_settings_summary()

    def create_unified_panel(self) -> QWidget:
        """创建统一的处理面板 - 包含所有功能，无重复"""
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                            stop: 0 #2b2b2b, stop: 0.5 #323232, stop: 1 #2b2b2b);
                color: #ffffff;
                border-radius: 12px;
                padding: 12px;
            }
            QLabel {
                color: #ffffff;
                font-weight: bold;
                background-color: transparent;
            }
            QPushButton {
                background-color: #4a4a4a;
                color: #ffffff;
                border: 2px solid #666666;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: #5a5a5a;
                border-color: #888888;
            }
            QPushButton:pressed {
                background-color: #3a3a3a;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #888888;
                border-color: #444444;
            }
            QProgressBar {
                border: 2px solid #444444;
                border-radius: 8px;
                text-align: center;
                background-color: #1a1a1a;
                color: #ffffff;
                font-weight: bold;
                font-size: 14px;
                min-height: 25px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                            stop: 0 #4CAF50, stop: 0.5 #45a049, stop: 1 #4CAF50);
                border-radius: 6px;
            }
            QTextEdit {
                background-color: #1a1a1a;
                color: #ffffff;
                border: 2px solid #444444;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
            QComboBox {
                min-height: 30px;
                padding: 4px 8px;
                border: 2px solid #444444;
                border-radius: 4px;
                background-color: #3a3a3a;
                color: #ffffff;
            }
            QComboBox:focus {
                border-color: #4CAF50;
            }
            QComboBox::drop-down {
                border: none;
                background-color: #4a4a4a;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-style: solid;
                border-width: 4px 4px 0px 4px;
                border-color: #ffffff transparent transparent transparent;
            }
            QCheckBox {
                color: #ffffff;
                spacing: 8px;
                font-size: 12px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #666666;
                border-radius: 3px;
                background-color: #3a3a3a;
            }
            QCheckBox::indicator:checked {
                background-color: #4CAF50;
                border: 2px solid #4CAF50;
            }
            QRadioButton {
                color: #ffffff;
                spacing: 8px;
                font-size: 12px;
                padding: 4px;
            }
            QRadioButton::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #666666;
                border-radius: 9px;
                background-color: #3a3a3a;
            }
            QRadioButton::indicator:checked {
                background-color: #4CAF50;
                border: 2px solid #4CAF50;
            }
            QGroupBox {
                font-size: 16px;
                font-weight: bold;
                color: #ffffff;
                border: 2px solid #555555;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: #333333;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 8px 0 8px;
                color: #ffffff;
                background-color: #333333;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        
        # 1. 文件选择区域
        file_group = QGroupBox("📁 智能文件选择")
        file_layout = QVBoxLayout(file_group)
        
        # 处理模式选择
        mode_layout = QHBoxLayout()
        mode_info = QLabel("🎯 选择处理模式:")
        mode_info.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px; background-color: transparent;")
        mode_layout.addWidget(mode_info)
        
        self.mode_group = QButtonGroup()
        self.single_mode_radio = QRadioButton("单文件处理")
        self.single_mode_radio.setChecked(True)
        self.single_mode_radio.setToolTip("处理单个视频文件，可选择对应字幕文件")
        self.single_mode_radio.toggled.connect(self.on_mode_changed)
        
        self.batch_mode_radio = QRadioButton("批量处理")
        self.batch_mode_radio.setToolTip("批量处理文件夹中的视频和字幕文件（文件名需对应）")
        self.batch_mode_radio.toggled.connect(self.on_mode_changed)
        
        self.mode_group.addButton(self.single_mode_radio)
        self.mode_group.addButton(self.batch_mode_radio)
        
        mode_layout.addWidget(self.single_mode_radio)
        mode_layout.addWidget(self.batch_mode_radio)
        mode_layout.addStretch()
        file_layout.addLayout(mode_layout)
        
        # 单文件模式布局
        self.single_file_widget = QWidget()
        single_layout = QVBoxLayout(self.single_file_widget)
        single_layout.setContentsMargins(0, 0, 0, 0)
        
        # 视频文件选择
        video_layout = QHBoxLayout()
        self.video_label = QLabel("📹 视频文件: 未选择")
        self.video_label.setStyleSheet("color: #ffffff; font-size: 14px; background-color: transparent;")
        self.select_video_btn = QPushButton("选择视频")
        self.select_video_btn.clicked.connect(self.select_video)
        video_layout.addWidget(self.video_label, 3)
        video_layout.addWidget(self.select_video_btn, 1)
        single_layout.addLayout(video_layout)
        
        # 字幕文件选择（可选）
        subtitle_layout = QHBoxLayout()
        self.subtitle_label = QLabel("📝 字幕文件: 可选择（用于精确分段处理）")
        self.subtitle_label.setStyleSheet("color: #FFA726; font-size: 13px; background-color: transparent;")
        self.select_subtitle_btn = QPushButton("选择字幕")
        self.select_subtitle_btn.clicked.connect(self.select_subtitle)
        self.clear_subtitle_btn = QPushButton("清除")
        self.clear_subtitle_btn.clicked.connect(self.clear_subtitle)
        subtitle_layout.addWidget(self.subtitle_label, 3)
        subtitle_layout.addWidget(self.select_subtitle_btn)
        subtitle_layout.addWidget(self.clear_subtitle_btn)
        single_layout.addLayout(subtitle_layout)
        
        # 字幕说明
        subtitle_info = QLabel("💡 提示: 提供字幕文件可实现按时间轴精确分段处理，获得更好的音画同步效果")
        subtitle_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic;")
        subtitle_info.setWordWrap(True)
        single_layout.addWidget(subtitle_info)
        
        file_layout.addWidget(self.single_file_widget)
        
        # 批量处理模式布局
        self.batch_file_widget = QWidget()
        batch_layout = QVBoxLayout(self.batch_file_widget)
        batch_layout.setContentsMargins(0, 0, 0, 0)
        
        # 文件夹选择
        folder_layout = QHBoxLayout()
        self.folder_label = QLabel("📁 源文件夹: 未选择")
        self.folder_label.setStyleSheet("color: #ffffff; font-size: 14px; background-color: transparent;")
        self.select_folder_btn = QPushButton("选择文件夹")
        self.select_folder_btn.clicked.connect(self.select_folder)
        folder_layout.addWidget(self.folder_label, 3)
        folder_layout.addWidget(self.select_folder_btn, 1)
        batch_layout.addLayout(folder_layout)
        
        # 批量处理说明
        batch_info = QLabel("📋 批量处理要求:\n"
                           "• 文件夹内视频和字幕文件名必须相同（如：video1.mp4 + video1.srt）\n"
                           "• 每个名称最多只能有2个文件（1个视频+1个字幕）\n"
                           "• 支持格式：.mp4/.avi/.mov/.mkv + .srt/.ass/.vtt")
        batch_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; border-left: 3px solid #4CAF50; padding-left: 8px;")
        batch_info.setWordWrap(True)
        batch_layout.addWidget(batch_info)
        
        # 任务列表
        self.task_list_label = QLabel("📊 检测到的任务: 0 个")
        self.task_list_label.setStyleSheet("color: #FFA726; font-size: 12px; background-color: transparent; font-weight: bold;")
        batch_layout.addWidget(self.task_list_label)
        
        self.batch_file_widget.setVisible(False)
        file_layout.addWidget(self.batch_file_widget)
        
        # 输出目录选择
        output_layout = QHBoxLayout()
        self.output_label = QLabel("📂 输出目录: 未选择")
        self.output_label.setStyleSheet("color: #ffffff; font-size: 14px; background-color: transparent;")
        self.select_output_btn = QPushButton("选择目录")
        self.select_output_btn.clicked.connect(self.select_output_dir)
        output_layout.addWidget(self.output_label, 3)
        output_layout.addWidget(self.select_output_btn, 1)
        file_layout.addLayout(output_layout)
        
        layout.addWidget(file_group)
        
        # 2. 模型设置区域
        model_group = QGroupBox("🤖 模型设置")
        model_layout = QGridLayout(model_group)
        model_layout.setSpacing(8)
        
        # 识别模型
        model_layout.addWidget(QLabel("语音识别:"), 0, 0)
        self.recognition_combo = QComboBox()
        self.recognition_combo.addItems(self.model_manager.get_available_models("recognition"))
        self.recognition_combo.currentTextChanged.connect(self.on_recognition_model_changed)
        model_layout.addWidget(self.recognition_combo, 0, 1)
        
        # 识别子模型
        model_layout.addWidget(QLabel("识别模型:"), 0, 2)
        self.recognition_submodel_combo = QComboBox()
        model_layout.addWidget(self.recognition_submodel_combo, 0, 3)
        
        # 翻译模型
        model_layout.addWidget(QLabel("翻译模型:"), 1, 0)
        self.translation_combo = QComboBox()
        self.translation_combo.addItems(self.model_manager.get_available_models("translation"))
        self.translation_combo.currentTextChanged.connect(self.on_translation_model_changed)
        model_layout.addWidget(self.translation_combo, 1, 1)
        
        # 配音模型
        model_layout.addWidget(QLabel("配音模型:"), 1, 2)
        self.tts_combo = QComboBox()
        self.tts_combo.addItems(self.model_manager.get_available_models("tts"))
        self.tts_combo.currentTextChanged.connect(self.on_tts_model_changed)
        model_layout.addWidget(self.tts_combo, 1, 3)
        
        layout.addWidget(model_group)
        
        # 3. 语言设置区域
        lang_group = QGroupBox("🌐 语言设置")
        lang_layout = QGridLayout(lang_group)
        lang_layout.setSpacing(8)
        
        # 源语言
        lang_layout.addWidget(QLabel("源语言:"), 0, 0)
        self.source_lang_combo = QComboBox()
        self.source_lang_combo.addItems([
            "中文简", "英语", "日语", "韩语", "法语", "德语", "西班牙语", 
            "意大利语", "俄语", "葡萄牙语", "阿拉伯语", "自动检测"
        ])
        self.source_lang_combo.setCurrentText("中文简")
        self.source_lang_combo.currentTextChanged.connect(self.on_source_language_changed)
        lang_layout.addWidget(self.source_lang_combo, 0, 1)
        
        # 目标语言
        lang_layout.addWidget(QLabel("目标语言:"), 0, 2)
        self.target_lang_combo = QComboBox()
        self.target_lang_combo.addItems([
            "英语", "日语", "韩语", "法语", "德语", "西班牙语", 
            "意大利语", "俄语", "葡萄牙语", "阿拉伯语"
        ])
        self.target_lang_combo.currentTextChanged.connect(self.on_target_language_changed)
        lang_layout.addWidget(self.target_lang_combo, 0, 3)
        
        # 配音角色
        lang_layout.addWidget(QLabel("配音角色:"), 1, 0)
        self.voice_combo = QComboBox()
        lang_layout.addWidget(self.voice_combo, 1, 1)
        
        # 试听按钮
        self.voice_test_btn = QPushButton("🔊 试听")
        self.voice_test_btn.clicked.connect(self.test_voice)
        lang_layout.addWidget(self.voice_test_btn, 1, 2)
        
        layout.addWidget(lang_group)
        
        # 4. 高级设置区域
        advanced_group = QGroupBox("⚙️ 高级设置")
        advanced_layout = QHBoxLayout(advanced_group)
        
        # 气口模式选择 - 简化为两个选项
        breath_group = QGroupBox("🫁 配音效果")
        breath_layout = QVBoxLayout(breath_group)
        
        self.breath_mode_group = QButtonGroup()
        
        self.breath_with_radio = QRadioButton("有气口 - 保留自然停顿和呼吸声")
        self.breath_with_radio.setChecked(True)  # 默认选择有气口
        self.breath_with_radio.setToolTip("每段配音间保留0.1秒自然呼吸声，效果更自然")
        breath_layout.addWidget(self.breath_with_radio)
        self.breath_mode_group.addButton(self.breath_with_radio)
        
        self.breath_without_radio = QRadioButton("无气口 - 连续流畅配音")
        self.breath_without_radio.setToolTip("配音段落间无停顿，适合快节奏内容")
        breath_layout.addWidget(self.breath_without_radio)
        self.breath_mode_group.addButton(self.breath_without_radio)
        
        advanced_layout.addWidget(breath_group)
        
        # 其他设置
        other_settings_group = QGroupBox("📁 输出设置")
        other_layout = QVBoxLayout(other_settings_group)
        
        # 仅保存视频
        self.only_video_checkbox = QCheckBox("仅保存视频文件")
        self.only_video_checkbox.setChecked(False)
        other_layout.addWidget(self.only_video_checkbox)
        
        # 清理缓存
        self.clear_cache_checkbox = QCheckBox("清理缓存文件")
        self.clear_cache_checkbox.setChecked(True)
        other_layout.addWidget(self.clear_cache_checkbox)
        
        advanced_layout.addWidget(other_settings_group)
        
        # 添加说明标签
        info_label = QLabel("💡 智能调速和AI音画对齐已内置，无需手动配置")
        info_label.setStyleSheet("color: #888888; font-size: 12px;")
        info_label.setWordWrap(True)
        advanced_layout.addWidget(info_label)
        
        layout.addWidget(advanced_group)
        
        # 5. 进度显示区域 - 简化版，只保留日志
        progress_group = QGroupBox("🚀 处理进度")
        progress_layout = QVBoxLayout(progress_group)
        
        # 进度条 - 可点击打开文件夹
        self.progress_bar = QProgressBar()
        self.progress_bar.setFormat("点击我打开输出文件夹")
        self.progress_bar.setValue(0)
        self.progress_bar.mousePressEvent = self.open_output_folder
        self.progress_bar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.progress_bar.setToolTip("点击打开输出文件夹")
        progress_layout.addWidget(self.progress_bar)
        
        # 处理日志 - 统一显示所有信息
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(300)  # 增加高度，因为这是唯一的信息显示区域
        self.log_text.setPlainText("🎯 VideoTrans 增强版处理系统\n📝 等待开始处理...")
        progress_layout.addWidget(self.log_text)
        
        layout.addWidget(progress_group)
        
        # 6. 控制按钮区域
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("🚀 开始处理")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #888888;
            }
        """)
        self.start_btn.clicked.connect(self.start_processing)
        
        self.stop_btn = QPushButton("⏹️ 停止处理")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:pressed {
                background-color: #c2190b;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #888888;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_processing)
        self.stop_btn.setEnabled(False)
        
        self.clear_btn = QPushButton("🗑️ 清理输出")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
            QPushButton:pressed {
                background-color: #cc7900;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_output_directory)
        
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.stop_btn)
        button_layout.addWidget(self.clear_btn)
        
        layout.addLayout(button_layout)
        
        return panel

    def open_output_folder(self, event):
        """点击进度条打开输出文件夹"""
        if self.current_output_dir and os.path.exists(self.current_output_dir):
            try:
                import subprocess
                import platform
                
                if platform.system() == "Windows":
                    subprocess.run(["explorer", self.current_output_dir])
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", self.current_output_dir])
                elif platform.system() == "Linux":
                    subprocess.run(["xdg-open", self.current_output_dir])
                
                self.log("📂 已打开输出文件夹")
            except Exception as e:
                self.log(f"❌ 打开文件夹失败: {e}")
        else:
            self.log("⚠️ 输出目录未设置或不存在")

    def get_real_model_name(self, display_name: str) -> str:
        """从显示名称中提取真正的模型名称"""
        if " (" in display_name:
            # 提取模型名称，去除状态标识
            return display_name.split(" (")[0].replace("⚡ ", "").replace("🎯 ", "").replace("✅ ", "").replace("📥 ", "")
        return display_name
    
    def update_settings_summary(self):
        """更新设置摘要显示，在日志中记录配置信息"""
        try:
            # 获取当前设置
            recognition_model = self.recognition_combo.currentText()
            recognition_submodel_display = self.recognition_submodel_combo.currentText()
            recognition_submodel = self.get_real_model_name(recognition_submodel_display)
            translation_model = self.translation_combo.currentText()
            tts_model = self.tts_combo.currentText()
            source_lang = getattr(self, 'source_lang_combo', None)
            target_lang = getattr(self, 'target_lang_combo', None)
            source_lang_text = source_lang.currentText() if source_lang else "中文简"
            target_lang_text = target_lang.currentText() if target_lang else "英语"
            voice_role = self.voice_combo.currentText() if hasattr(self, 'voice_combo') else "默认"
            
            # 获取高级设置
            breath_mode = "有气口" if self.breath_with_radio.isChecked() else "无气口"
            only_video = self.only_video_checkbox.isChecked()
            clear_cache = self.clear_cache_checkbox.isChecked()
            
            # 在日志中记录配置更新
            self.log(f"配置更新 - 识别: {recognition_model}({recognition_submodel})")
            self.log(f"配置更新 - 翻译: {source_lang_text}→{target_lang_text}({translation_model})")
            self.log(f"配置更新 - 配音: {tts_model}({voice_role})")
            self.log(f"配置更新 - 效果:{breath_mode} | 输出:{'仅视频' if only_video else '完整'} | 缓存:{'清理' if clear_cache else '保留'}")
                
        except Exception as e:
            self.log(f"配置更新失败: {e}")

    def on_recognition_model_changed(self):
        """识别模型改变时的处理"""
        selected_model = self.recognition_combo.currentText()
        model_info = self.model_manager.get_model_info("recognition", selected_model)
        
        # 更新子模型选择器
        self.recognition_submodel_combo.clear()
        if "models" in model_info:
            # 检测本地可用模型并动态排序
            self.model_manager.detect_local_models()
            local_models = getattr(self.model_manager, 'local_models', [])
            
            # 为模型添加状态标识
            model_options = []
            for model in model_info["models"]:
                if model in local_models:
                    if model == "large-v3-turbo":
                        model_options.append(f"⚡ {model} (本地-最快)")
                    elif model == "large-v3":
                        model_options.append(f"🎯 {model} (本地-精确)")
                    else:
                        model_options.append(f"✅ {model} (本地)")
                else:
                    model_options.append(f"📥 {model} (需下载)")
            
            self.recognition_submodel_combo.addItems(model_options)
            
            # 优先选择最佳本地模型
            if "large-v3-turbo" in local_models:
                for i, option in enumerate(model_options):
                    if "large-v3-turbo" in option and "本地" in option:
                        self.recognition_submodel_combo.setCurrentIndex(i)
                        break
        
        self.update_model_info()
        self.update_settings_summary()

    def update_status(self, text: str):
        """更新状态显示 - 只在日志中显示"""
        # 提取进度百分比并更新进度条
        progress_value = 0
        if "[" in text and "%]" in text:
            try:
                start = text.find("[") + 1
                end = text.find("%]")
                if start > 0 and end > start:
                    progress_value = int(text[start:end])
                    self.progress_bar.setValue(progress_value)
            except:
                pass
        
        # 直接记录到日志，不重复显示
        self.log(f"🔄 {text}")
        
        # 根据状态更新进度条样式
        if "完成" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #4CAF50, stop: 1 #45a049);
                }
            """)
            self.progress_bar.setFormat("✅ 完成! 点击打开输出文件夹")
        elif "错误" in text or "失败" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #f44336, stop: 1 #da190b);
                }
            """)
            self.progress_bar.setFormat("❌ 处理失败")
        elif "处理中" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #2196F3, stop: 1 #1976D2);
                }
            """)
            self.progress_bar.setFormat(f"⚙️ 处理中... {progress_value}%")

    def processing_finished(self, success: bool, message: str):
        """处理完成回调 - 支持单文件和多任务"""
        mode_text = "单文件处理" if self.single_mode_radio.isChecked() else "批量处理"
        self.log(f"📊 {mode_text}完成: {'✅ 全部成功' if success else '❌ 存在失败'}")
        
        # 更新UI状态
        if success:
            self.progress_bar.setValue(100)
            self.update_status(f"✅ {mode_text}完成")
            self.progress_bar.setFormat("✅ 完成! 点击打开输出文件夹")
        else:
            self.progress_bar.setValue(0) if not self.batch_mode_radio.isChecked() else self.progress_bar.setValue(50)
            self.update_status(f"❌ {mode_text}{'失败' if not self.batch_mode_radio.isChecked() else '部分失败'}")
            self.progress_bar.setFormat("处理完成(存在失败)")
        
        # 分析结果
        analysis = self.analyze_processing_results(message)
        self.log(analysis)
        
        # 显示结果对话框
        title = f"{mode_text}完成"
        if success:
            QMessageBox.information(self, title, f"✅ {mode_text}成功完成！\n\n{analysis}")
        else:
            if self.batch_mode_radio.isChecked():
                # 批量处理部分失败
                QMessageBox.warning(self, title, f"⚠️ {mode_text}部分失败\n\n{analysis}")
            else:
                # 单文件处理失败
                QMessageBox.critical(self, title, f"❌ {mode_text}失败\n\n{analysis}")
        
        self.reset_ui()

    def analyze_processing_results(self, message: str) -> str:
        """分析处理结果，提供设置效果对比 - 支持单文件和批量处理"""
        try:
            # 获取当前设置
            breath_with_enabled = self.breath_with_radio.isChecked()
            only_video_enabled = self.only_video_checkbox.isChecked()
            
            if self.single_mode_radio.isChecked():
                # 单文件处理结果分析
                if "输出文件:" in message:
                    output_file = message.split("输出文件:")[-1].strip()
                    if os.path.exists(output_file):
                        file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
                        
                        result_analysis = f"""📊 单文件处理结果:
📁 输出文件: {Path(output_file).name}
📦 文件大小: {file_size:.1f} MB
⚙️ 应用的设置效果:
   🫁 配音效果: {'有气口模式 - 保留自然停顿和呼吸声' if breath_with_enabled else '无气口模式 - 连续流畅配音'}
   🚀 智能调速: 已应用 - 底层自动音视频同步优化
   📐 AI对齐: 已应用 - 按字幕时间轴精确分段对齐
   📁 输出格式: {'仅输出视频文件' if only_video_enabled else '输出完整文件(视频+字幕+音频)'}"""
                        
                        return result_analysis
                        
                return "📊 单文件处理完成，具体效果请查看输出文件"
            
            else:
                # 批量处理结果分析
                if "总任务数:" in message:
                    lines = message.split('\n')
                    total_tasks = 0
                    completed_tasks = 0
                    failed_tasks = 0
                    
                    for line in lines:
                        if "总任务数:" in line:
                            total_tasks = int(line.split(":")[1].strip())
                        elif "成功:" in line:
                            completed_tasks = int(line.split(":")[1].strip())
                        elif "失败:" in line:
                            failed_tasks = int(line.split(":")[1].strip())
                    
                    success_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
                    
                    result_analysis = f"""📊 批量处理结果统计:
📋 总任务数: {total_tasks}
✅ 成功任务: {completed_tasks}
❌ 失败任务: {failed_tasks}
📈 成功率: {success_rate:.1f}%
⚙️ 应用的设置效果:
   🫁 配音效果: {'有气口模式 - 保留自然停顿和呼吸声' if breath_with_enabled else '无气口模式 - 连续流畅配音'}
   🚀 智能调速: 已应用 - 所有任务底层自动音视频同步优化
   📐 AI对齐: 已应用 - 所有任务按字幕时间轴精确分段对齐
   📁 输出格式: {'仅输出视频文件' if only_video_enabled else '输出完整文件(视频+字幕+音频)'}
   📂 输出目录: {self.current_output_dir}"""
                    
                    return result_analysis
                
                return f"📊 批量处理完成，共处理 {len(self.batch_tasks)} 个任务"
                    
        except Exception as e:
            print(f"分析处理结果失败: {e}")
        
        # 通用结果
        mode_text = "单文件" if self.single_mode_radio.isChecked() else "批量"
        return f"📊 {mode_text}处理完成，具体效果请查看输出文件"
    
    def on_translation_model_changed(self):
        """翻译模型改变时的处理"""
        model_name = self.translation_combo.currentText()
        self.update_model_info()
        self.log(f"选择翻译模型: {model_name}")
    
    def on_tts_model_changed(self):
        """TTS模型改变时的处理"""
        model_name = self.tts_combo.currentText()
        self.update_model_info()
        self.update_voice_options()
        self.log(f"选择配音模型: {model_name}")
    
    def on_source_language_changed(self):
        """源语言改变时的处理"""
        source_lang = self.source_lang_combo.currentText()
        self.log(f"选择源语言: {source_lang}")
        
        # 如果源语言和目标语言相同，自动切换目标语言
        target_lang = self.target_lang_combo.currentText()
        if source_lang == target_lang and source_lang != "自动检测":
            # 自动选择不同的目标语言
            available_targets = [self.target_lang_combo.itemText(i) for i in range(self.target_lang_combo.count())]
            for lang in available_targets:
                if lang != source_lang:
                    self.target_lang_combo.setCurrentText(lang)
                    break
    
    def on_target_language_changed(self):
        """目标语言改变时的处理"""
        self.update_voice_options()
        target_lang = self.target_lang_combo.currentText()
        self.log(f"选择目标语言: {target_lang}")
    
    def update_voice_options(self):
        """更新配音角色选项"""
        tts_model = self.tts_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        
        self.voice_combo.clear()
        
        # 如果是Edge-TTS，根据目标语言显示对应角色
        if "Edge-TTS" in tts_model:
            model_info = self.model_manager.get_model_info("tts", tts_model)
            voices = model_info.get("voices", {})
            
            # 语言映射
            lang_map = {
                "英语": "英语", "日语": "日语", "韩语": "韩语", "法语": "法语",
                "德语": "德语", "西班牙语": "西班牙语", "意大利语": "意大利语",
                "俄语": "俄语", "葡萄牙语": "葡萄牙语"
            }
            
            mapped_lang = lang_map.get(target_lang, "英语")
            if mapped_lang in voices:
                self.voice_combo.addItems(voices[mapped_lang])
            else:
                self.voice_combo.addItems(["默认角色"])
        else:
            # 其他TTS模型使用默认角色
            self.voice_combo.addItems(["默认角色"])
    
    def update_model_info(self):
        """更新模型信息显示"""
        recognition_model = self.recognition_combo.currentText()
        translation_model = self.translation_combo.currentText()
        tts_model = self.tts_combo.currentText()
        
        recognition_info = self.model_manager.get_model_info("recognition", recognition_model)
        translation_info = self.model_manager.get_model_info("translation", translation_model)
        tts_info = self.model_manager.get_model_info("tts", tts_model)
        
        # 在设置摘要中显示模型信息，不需要单独的label
        self.update_settings_summary()
        
        # 记录到日志
        if hasattr(self, 'log_text'):
            self.log(f"🎙️ 识别模型: {recognition_model} - {recognition_info.get('description', '')}")
            self.log(f"🌐 翻译模型: {translation_model} - {translation_info.get('description', '')}")
            self.log(f"🔊 配音模型: {tts_model} - {tts_info.get('description', '')}")
    
    def on_mode_changed(self):
        """处理模式切换"""
        if self.single_mode_radio.isChecked():
            self.single_file_widget.setVisible(True)
            self.batch_file_widget.setVisible(False)
            self.log("🔄 切换到单文件处理模式")
        else:
            self.single_file_widget.setVisible(False)
            self.batch_file_widget.setVisible(True)
            self.log("🔄 切换到批量处理模式")
    
    def select_video(self):
        """选择视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv);;所有文件 (*)"
        )
        
        if file_path:
            self.current_video_path = file_path
            self.video_label.setText(f"📹 视频文件: {os.path.basename(file_path)}")
            self.log(f"选择视频: {os.path.basename(file_path)}")
            self.update_settings_summary()
    
    def select_subtitle(self):
        """选择字幕文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择字幕文件（可选）",
            "",
            "字幕文件 (*.srt *.ass *.vtt);;所有文件 (*)"
        )
        
        if file_path:
            self.current_subtitle_path = file_path
            filename = os.path.basename(file_path)
            self.subtitle_label.setText(f"📝 字幕文件: {filename}")
            self.log(f"选择字幕: {filename}")
        
    def clear_subtitle(self):
        """清除字幕文件选择"""
        self.current_subtitle_path = None
        self.subtitle_label.setText("📝 字幕文件: 可选择（用于精确分段处理）")
        self.log("清除字幕文件选择")
    
    def select_folder(self):
        """选择文件夹进行批量处理"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择包含视频和字幕文件的文件夹"
        )
        
        if folder_path:
            self.current_folder_path = folder_path
            self.folder_label.setText(f"📁 源文件夹: {os.path.basename(folder_path)}")
            self.log(f"选择文件夹: {folder_path}")
            
            # 扫描文件夹并生成任务列表
            self.scan_folder_for_tasks(folder_path)
    
    def scan_folder_for_tasks(self, folder_path: str):
        """扫描文件夹生成批量处理任务"""
        try:
            from pathlib import Path
            
            folder = Path(folder_path)
            video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv'}
            subtitle_extensions = {'.srt', '.ass', '.vtt'}
            
            # 收集所有文件
            files_by_name = {}
            for file_path in folder.iterdir():
                if file_path.is_file():
                    name = file_path.stem  # 不带扩展名的文件名
                    ext = file_path.suffix.lower()
                    
                    if name not in files_by_name:
                        files_by_name[name] = []
                    files_by_name[name].append((file_path, ext))
            
            # 生成任务
            self.batch_tasks = []
            valid_tasks = 0
            errors = []
            
            for name, files in files_by_name.items():
                if len(files) > 2:
                    errors.append(f"❌ {name}: 同名文件超过2个")
                    continue
                
                video_file = None
                subtitle_file = None
                
                for file_path, ext in files:
                    if ext in video_extensions:
                        if video_file is None:
                            video_file = file_path
                        else:
                            errors.append(f"❌ {name}: 多个视频文件")
                            break
                    elif ext in subtitle_extensions:
                        if subtitle_file is None:
                            subtitle_file = file_path
                        else:
                            errors.append(f"❌ {name}: 多个字幕文件")
                            break
                else:
                    # 只有视频文件才创建任务
                    if video_file:
                        task = {
                            'name': name,
                            'video_path': str(video_file),
                            'subtitle_path': str(subtitle_file) if subtitle_file else None,
                            'status': 'pending'
                        }
                        self.batch_tasks.append(task)
                        valid_tasks += 1
            
            # 更新界面显示
            self.task_list_label.setText(f"📊 检测到的任务: {valid_tasks} 个")
            
            # 显示扫描结果
            if valid_tasks > 0:
                self.log(f"✅ 扫描完成: 发现 {valid_tasks} 个有效任务")
                for i, task in enumerate(self.batch_tasks[:5], 1):  # 显示前5个
                    has_subtitle = "含字幕" if task['subtitle_path'] else "仅视频"
                    self.log(f"  {i}. {task['name']} ({has_subtitle})")
                if len(self.batch_tasks) > 5:
                    self.log(f"  ... 还有 {len(self.batch_tasks) - 5} 个任务")
            else:
                self.log("⚠️ 未找到有效的视频文件")
            
            # 显示错误
            for error in errors:
                self.log(error)
                
        except Exception as e:
            self.log(f"❌ 扫描文件夹失败: {e}")
            self.batch_tasks = []
            self.task_list_label.setText("📊 检测到的任务: 0 个")
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        
        if dir_path:
            self.current_output_dir = dir_path
            self.output_label.setText(f"📂 输出目录: {os.path.basename(dir_path)}")
            self.log(f"输出目录: {dir_path}")
            self.update_settings_summary()
    
    def start_processing(self):
        """开始处理 - 支持单文件和批量处理"""
        try:
            self.log("🔍 开始处理前的详细检查...")
            
            # 检查输出目录
            if not self.current_output_dir:
                self.log("❌ 错误: 未选择输出目录")
                QMessageBox.warning(self, "警告", "请先选择输出目录！")
                return
            
            # 根据模式检查不同的条件
            if self.single_mode_radio.isChecked():
                # 单文件模式检查
                if not self.current_video_path:
                    self.log("❌ 错误: 未选择视频文件")
                    QMessageBox.warning(self, "警告", "请先选择视频文件！")
                    return
                
                if not os.path.exists(self.current_video_path):
                    self.log(f"❌ 错误: 视频文件不存在 - {self.current_video_path}")
                    QMessageBox.critical(self, "错误", "视频文件不存在！")
                    return
                
                # 检查字幕文件（如果选择了）
                if self.current_subtitle_path and not os.path.exists(self.current_subtitle_path):
                    self.log(f"⚠️ 警告: 字幕文件不存在，将忽略字幕文件")
                    self.current_subtitle_path = None
                
                self.log(f"📁 单文件模式 - 视频: {self.current_video_path}")
                if self.current_subtitle_path:
                    self.log(f"📝 字幕文件: {self.current_subtitle_path}")
            
            else:
                # 批量处理模式检查
                if not self.current_folder_path:
                    self.log("❌ 错误: 未选择源文件夹")
                    QMessageBox.warning(self, "警告", "请先选择包含视频文件的文件夹！")
                    return
                
                if not self.batch_tasks:
                    self.log("❌ 错误: 未发现有效任务")
                    QMessageBox.warning(self, "警告", "当前文件夹中没有发现有效的视频文件！")
                    return
                
                self.log(f"📁 批量处理模式 - 文件夹: {self.current_folder_path}")
                self.log(f"📊 待处理任务数: {len(self.batch_tasks)}")
            
            self.log(f"📂 输出目录: {self.current_output_dir}")
            
            # 检查源语言和目标语言
            source_lang = self.source_lang_combo.currentText()
            target_lang = self.target_lang_combo.currentText()
            
            self.log(f"🌐 源语言: {source_lang}")
            self.log(f"🌐 目标语言: {target_lang}")
            
            if source_lang == target_lang and source_lang != "自动检测":
                self.log(f"⚠️ 警告: 源语言和目标语言相同 - {source_lang}")
                reply = QMessageBox.question(
                    self, 
                    "确认", 
                    f"源语言和目标语言都是{source_lang}，这将进行同语言配音替换。是否继续？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply != QMessageBox.StandardButton.Yes:
                    self.log("🚫 用户取消处理")
                    return
            
            # 收集设置
            self.log("📋 开始收集处理设置...")
            
            recognition_model = self.recognition_combo.currentText()
            recognition_submodel_display = self.recognition_submodel_combo.currentText()
            recognition_submodel = self.get_real_model_name(recognition_submodel_display)  # 提取真正的模型名称
            translation_model = self.translation_combo.currentText()
            tts_model = self.tts_combo.currentText()
            voice_role = self.voice_combo.currentText()
            
            # 获取新的气口模式设置
            preserve_breath = self.breath_with_radio.isChecked()
            only_video = self.only_video_checkbox.isChecked()
            clear_cache = self.clear_cache_checkbox.isChecked()
            
            self.log(f"🎙️ 识别模型: {recognition_model}")
            self.log(f"🎙️ 识别子模型显示: {recognition_submodel_display}")
            self.log(f"🎙️ 识别子模型实际: {recognition_submodel}")
            self.log(f"🌐 翻译模型: {translation_model}")
            self.log(f"🔊 配音模型: {tts_model}")
            self.log(f"🔊 配音角色: {voice_role}")
            self.log(f"🫁 气口模式: {'有气口 - 自然停顿' if preserve_breath else '无气口 - 连续流畅'}")
            self.log(f"📁 输出设置: {'仅视频' if only_video else '完整文件'}, 缓存{'清理' if clear_cache else '保留'}")
            
            settings = {
                'source_language': source_lang,
                'target_language': target_lang,
                'recognition_model': recognition_model,
                'recognition_submodel': recognition_submodel,  # 使用真正的模型名称
                'translation_model': translation_model,
                'tts_model': tts_model,
                'voice_role': voice_role,
                'preserve_breath': preserve_breath,  # 新的气口模式设置
                'auto_speed': True,  # 智能调速默认启用
                'auto_align': True,  # AI对齐默认启用
                'only_video': only_video,
                'clear_cache': clear_cache
            }
            
            self.log(f"⚙️ 新配置 - 气口模式: {'有气口' if preserve_breath else '无气口'}")
            self.log(f"⚙️ 智能调速: 已启用 (底层自动)")
            self.log(f"⚙️ AI对齐: 已启用 (按字幕分段)")
            self.log(f"⚙️ 仅保存视频: {only_video}")
            self.log(f"⚙️ 清理缓存: {clear_cache}")
            
            # 检查模块导入
            self.log("🔍 检查模块导入...")
            try:
                from videotrans.configure import config
                self.log("✅ config模块导入成功")
            except ImportError as e:
                self.log(f"❌ config模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"config模块导入失败: {e}")
                return
            
            try:
                from videotrans.task.trans_create import TransCreate
                self.log("✅ TransCreate模块导入成功")
            except ImportError as e:
                self.log(f"❌ TransCreate模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"TransCreate模块导入失败: {e}")
                return
            
            try:
                from videotrans.util import tools
                self.log("✅ tools模块导入成功")
            except ImportError as e:
                self.log(f"❌ tools模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"tools模块导入失败: {e}")
                return
            
            try:
                from videotrans import recognition, translator, tts
                self.log("✅ 模型模块导入成功")
            except ImportError as e:
                self.log(f"❌ 模型模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"模型模块导入失败: {e}")
                return
            
            # 创建任务列表
            tasks = []
            if self.single_mode_radio.isChecked():
                # 单文件任务
                video_name = Path(self.current_video_path).stem
                tasks = [{
                    'name': video_name,
                    'video_path': self.current_video_path,
                    'subtitle_path': self.current_subtitle_path,
                    'status': 'pending'
                }]
            else:
                # 批量任务
                tasks = self.batch_tasks.copy()
            
            # 启动处理线程
            self.log("🚀 创建多任务处理线程...")
            try:
                self.processing_thread = MultiTaskProcessingThread(
                    tasks,
                    self.current_output_dir,
                    settings
                )
                self.log("✅ 多任务处理线程创建成功")
            except Exception as e:
                self.log(f"❌ 处理线程创建失败: {e}")
                QMessageBox.critical(self, "错误", f"处理线程创建失败: {e}")
                return
            
            # 连接信号
            self.log("🔗 连接信号槽...")
            self.processing_thread.progress_updated.connect(self.update_status)
            self.processing_thread.task_finished.connect(self.on_task_finished)
            self.processing_thread.all_finished.connect(self.processing_finished)
            
            # 更新UI状态
            self.log("🎨 更新UI状态...")
            self.start_btn.setVisible(False)
            self.stop_btn.setVisible(True)
            self.start_btn.setEnabled(False)
            
            mode_text = "单文件处理" if self.single_mode_radio.isChecked() else f"批量处理 ({len(tasks)} 个任务)"
            self.log(f"🎬 开始{mode_text}...")
            self.log(f"📊 处理配置总结:")
            self.log(f"   源语言: {source_lang} → 目标语言: {target_lang}")
            self.log(f"   识别: {recognition_model} ({recognition_submodel})")
            self.log(f"   翻译: {translation_model}")
            self.log(f"   配音: {tts_model} ({voice_role})")
            
            # 启动线程
            self.log("🚀 启动多任务处理线程...")
            self.processing_thread.start()
            self.log("✅ 处理线程已启动")
            
        except Exception as e:
            import traceback
            error_msg = f"开始处理时发生错误: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.log(f"❌ {error_msg}")
            QMessageBox.critical(self, "处理错误", error_msg)
    
    def on_task_finished(self, task_name: str, success: bool, message: str):
        """单个任务完成回调"""
        if success:
            self.log(f"✅ 任务完成: {task_name}")
        else:
            self.log(f"❌ 任务失败: {task_name} - {message}")
    
    def stop_processing(self):
        """停止处理"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.processing_thread.stop()
            self.log("正在停止处理...")
            
            # 等待线程结束
            QTimer.singleShot(3000, self.reset_ui)
    
    def reset_ui(self):
        """重置UI状态"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("点击我打开输出文件夹")
        
        if self.processing_thread:
            self.processing_thread.quit()
            self.processing_thread.wait()
            self.processing_thread = None
    
    def log(self, message: str):
        """添加日志 - 优化合并显示格式"""
        timestamp = time.strftime("%H:%M:%S")
        
        # 根据消息类型设置不同的图标
        if "错误" in message or "失败" in message or "❌" in message:
            icon = "❌"
        elif "成功" in message or "完成" in message or "✅" in message:
            icon = "✅"
        elif "警告" in message or "⚠️" in message:
            icon = "⚠️"
        elif "开始" in message or "启动" in message:
            icon = "🚀"
        elif "处理" in message:
            icon = "⚙️"
        else:
            icon = "📝"
        
        log_message = f"[{timestamp}] {icon} {message}"
        
        # 如果log_text还未创建，先打印到控制台
        if hasattr(self, 'log_text') and self.log_text:
            self.log_text.append(log_message)
            # 自动滚动到底部
            scrollbar = self.log_text.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
        else:
            print(log_message)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """拖拽放下事件"""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')):
                self.current_video_path = file_path
                self.video_label.setText(f"📹 视频文件: {os.path.basename(file_path)}")
                self.log(f"拖拽选择: {os.path.basename(file_path)}")
                self.update_settings_summary()
            else:
                QMessageBox.warning(self, "警告", "请拖拽视频文件！")
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.processing_thread and self.processing_thread.isRunning():
            reply = QMessageBox.question(
                self, 
                "确认退出", 
                "正在处理视频，确定要退出吗？",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.processing_thread.stop()
                self.processing_thread.quit()
                self.processing_thread.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def test_voice(self):
        """试听配音"""
        try:
            voice_role = self.voice_combo.currentText()
            if not voice_role or voice_role == "默认角色":
                QMessageBox.information(self, "提示", "请先选择一个配音角色")
                return
            
            # 测试文本
            test_text = "你好，这是语音试听测试。Hello, this is a voice test."
            target_lang = self.target_lang_combo.currentText()
            
            # 根据目标语言选择测试文本
            test_texts = {
                "英语": "Hello, this is a voice test.",
                "日语": "こんにちは、これは音声テストです。",
                "韩语": "안녕하세요, 이것은 음성 테스트입니다.",
                "法语": "Bonjour, ceci est un test vocal.",
                "德语": "Hallo, das ist ein Sprachtest.",
                "西班牙语": "Hola, esta es una prueba de voz.",
                "意大利语": "Ciao, questo è un test vocale.",
                "俄语": "Привет, это голосовой тест.",
                "葡萄牙语": "Olá, este é um teste de voz.",
                "阿拉伯语": "مرحبا، هذا اختبار صوتي."
            }
            
            test_text = test_texts.get(target_lang, "Hello, this is a voice test.")
            
            self.log(f"试听配音角色: {voice_role}")
            self.log(f"测试文本: {test_text}")
            
            # 这里可以实现真实的试听功能
            # 暂时显示信息
            QMessageBox.information(
                self, 
                "试听功能", 
                f"配音角色: {voice_role}\n测试文本: {test_text}\n\n注意：完整的试听功能需要调用TTS服务"
            )
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"试听失败: {str(e)}")
    
    def clear_output_directory(self):
        """清理输出目录"""
        try:
            if not self.current_output_dir:
                QMessageBox.warning(self, "警告", "请先选择输出目录")
                return
            
            reply = QMessageBox.question(
                self, 
                "确认清理", 
                f"确定要清理输出目录中的所有文件吗？\n\n目录: {self.current_output_dir}\n\n此操作不可恢复！",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                import shutil
                from pathlib import Path
                
                output_path = Path(self.current_output_dir)
                if output_path.exists():
                    # 清理目录中的所有内容
                    for item in output_path.iterdir():
                        try:
                            if item.is_file():
                                item.unlink()
                            elif item.is_dir():
                                shutil.rmtree(item)
                        except Exception as e:
                            self.log(f"清理失败: {item.name} - {str(e)}")
                    
                    self.log("✅ 输出目录清理完成")
                    QMessageBox.information(self, "成功", "输出目录已清理完成")
                else:
                    QMessageBox.warning(self, "警告", "输出目录不存在")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"清理失败: {str(e)}")

def test_windows_compatibility():
    """测试Windows兼容性的快速函数"""
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtGui import QGuiApplication
        
        print("🔍 测试Windows兼容性...")
        
        # 检测屏幕信息
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
            
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        print(f"📱 屏幕分辨率: {screen_geometry.width()}x{screen_geometry.height()}")
        
        # 测试动态窗口尺寸计算
        window_width = min(1400, int(screen_geometry.width() * 0.8))
        window_height = min(900, int(screen_geometry.height() * 0.8))
        print(f"🖥️ 计算窗口尺寸: {window_width}x{window_height}")
        
        # 测试字体
        from PySide6.QtGui import QFont
        font = QFont()
        font.setPointSize(16)
        print(f"🔤 字体测试: {font.family()}, 大小: {font.pointSize()}")
        
        # 测试图片加载
        from PySide6.QtGui import QPixmap
        logo_pixmap = QPixmap("./videotrans/styles/logo.png")
        if not logo_pixmap.isNull():
            print(f"🖼️ Logo加载成功: {logo_pixmap.width()}x{logo_pixmap.height()}")
        else:
            print("❌ Logo加载失败")
            
        icon_pixmap = QPixmap("./videotrans/styles/icon.ico")
        if not icon_pixmap.isNull():
            print(f"🎯 Icon加载成功: {icon_pixmap.width()}x{icon_pixmap.height()}")
        else:
            print("❌ Icon加载失败")
        
        print("✅ Windows兼容性测试完成")
        return True
        
    except Exception as e:
        print(f"❌ Windows兼容性测试失败: {e}")
        return False

if __name__ == "__main__":
    # 如果直接运行此文件，执行兼容性测试
    test_windows_compatibility() 