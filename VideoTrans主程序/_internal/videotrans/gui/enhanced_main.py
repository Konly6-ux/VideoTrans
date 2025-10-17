"""
增强版Mimi定制版主窗口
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
    QMessageBox, QGroupBox, QCheckBox, QFrame, QSplitter, QLineEdit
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
                "models": ["tiny", "base", "small", "medium", "large-v3", "large-v3-turbo"],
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
            "日语": [
            # 女性角色
            "ja-JP-NanamiNeural",      # 七海 (Neural)
            "ja-JP-AoiNeural",         # 碧衣 (Neural) 
            "ja-JP-ShioriNeural",      # 志織 (Neural)
            "ja-JP-MayukiNeural",      # 真夕 (Neural)
            "ja-JP-AyumiNeural",       # 歩美 (Standard)
            "ja-JP-HarukaNeural",      # 春香 (Standard)
            "ja-JP-AyaNeural",         # 彩 (Neural)
            "ja-JP-MaiNeural",         # 舞 (Neural)
            # 男性角色
            "ja-JP-KeitaNeural",       # 圭太 (Neural)
            "ja-JP-NaokiNeural",       # 直紀 (Neural)
            "ja-JP-DaichiNeural",      # 大智 (Neural)
            "ja-JP-IchiroNeural",      # 一郎 (Standard)
            "ja-JP-MasaruNeural"       # 将 (Neural)
        ],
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
                "large-v3": "large-v3.pt",
                "large-v3-turbo": "large-v3-turbo.pt"
            }
            
            for model_name, pt_file in pt_files.items():
                pt_path = models_dir / pt_file
                if pt_path.exists() and pt_path.stat().st_size > 1024 * 100:  # 至少100KB
                    self.local_models.append(model_name)
                    print(f"[OK] 检测到OpenAI Whisper模型: {model_name}")
            
            # 检查 Faster-Whisper 模型目录 - 更全面的检测
            faster_models = {
                "tiny": ["models--systran--faster-whisper-tiny", 
                        "models--Systran--faster-whisper-tiny",
                        "models--mobiuslabsgmbh--faster-whisper-tiny"],
                "base": ["models--Systran--faster-whisper-base",
                        "models--systran--faster-whisper-base",
                        "models--mobiuslabsgmbh--faster-whisper-base"], 
                "small": ["models--Systran--faster-whisper-small",
                         "models--systran--faster-whisper-small",
                         "models--mobiuslabsgmbh--faster-whisper-small"],
                "medium": ["models--Systran--faster-whisper-medium",
                          "models--systran--faster-whisper-medium",
                          "models--mobiuslabsgmbh--faster-whisper-medium"],
                "large-v3": ["models--Systran--faster-whisper-large-v3",
                            "models--systran--faster-whisper-large-v3",
                            "models--mobiuslabsgmbh--faster-whisper-large-v3"],
                "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                                  "models--Systran--faster-whisper-large-v3-turbo",
                                  "models--systran--faster-whisper-large-v3-turbo"]
            }
            
            # 检查多个可能的路径
            search_paths = [
                models_dir,  # 直接在models目录
                models_dir / "large-v3-turbo",  # 在子目录中
                models_dir / ".locks",  # 在.locks目录中
            ]
            
            for model_name, possible_dirs in faster_models.items():
                for search_path in search_paths:
                    if not search_path.exists():
                        continue
                    
                    for dir_name in possible_dirs:
                        model_dir = search_path / dir_name
                        if model_dir.exists():
                            snapshots_dir = model_dir / "snapshots"
                            if snapshots_dir.exists():
                                # 检查snapshots目录是否有内容
                                snapshots = list(snapshots_dir.iterdir())
                                if snapshots:
                                    # 检查最新的snapshot是否有必要的模型文件
                                    latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                                    required_files = ['config.json', 'tokenizer.json']
                                    has_required = all((latest_snapshot / f).exists() for f in required_files)
                                    
                                    if has_required:
                                        if model_name not in self.local_models:
                                            self.local_models.append(model_name)
                                            print(f"[OK] 检测到Faster-Whisper模型: {model_name}")
                                        break
                    else:
                        continue
                    break
            
            print(f"[AIM] 总共检测到 {len(self.local_models)} 个本地模型: {self.local_models}")
            
        except Exception as e:
            print(f"[WARN] 检测本地模型时出错: {e}")
            self.local_models = []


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
            
            self.progress_updated.emit("[START] 初始化处理系统...")
            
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
            self.progress_updated.emit("[CONFIG] 启动后台处理线程...")
            try:
                start_thread()
                self.progress_updated.emit("[OK] 后台处理线程已启动")
            except Exception as e:
                self.progress_updated.emit(f"[WARN] 后台线程启动警告: {str(e)}")
            
            # 创建处理配置
            cfg = self._create_real_config(output_path)
            
            # 创建视频对象
            video_obj = self._create_video_object(output_path)
            
            self.progress_updated.emit("[CINEMA] 创建处理实例...")
            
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
            'voice_autorate': self.settings.get('auto_speed', True),
            'video_autorate': self.settings.get('auto_speed', True),
            'auto_align': self.settings.get('auto_align', True),
            'target_dir': str(output_path),
            # [FIX] 添加用户选择的输出目录，确保最终文件输出到正确位置
            'user_output_dir': str(self.current_output_dir),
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
        self.current_output_dir: Optional[str] = None
        self.model_manager = ModelManager()
        
        self.init_ui()
        
    def init_ui(self):
        """初始化界面 - 简化版，去除重复功能"""
        self.setWindowTitle("Mimi定制版 - 增强版视频翻译配音工具")
        
        # 动态设置窗口大小
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        
        window_width = min(1200, int(screen_width * 0.75))
        window_height = min(800, int(screen_height * 0.75))
        
        self.setMinimumSize(800, 600)
        self.resize(window_width, window_height)
        self.move((screen_width - window_width) // 2, (screen_height - window_height) // 2)
        
        # 设置窗口图标
        try:
            icon_ico = QIcon("./mimi_custom/styles/icon.ico")
            if not icon_ico.isNull():
                self.setWindowIcon(icon_ico)
            else:
                icon_png = QIcon("./mimi_custom/styles/icon.png")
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
                background-color: #2b2b2b;
                color: #ffffff;
                border-radius: 8px;
                padding: 10px;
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
        file_group = QGroupBox("📁 文件选择")
        file_layout = QVBoxLayout(file_group)
        
        # 视频文件选择
        video_layout = QHBoxLayout()
        self.video_label = QLabel("📹 视频文件: 未选择")
        self.video_label.setStyleSheet("color: #ffffff; font-size: 14px; background-color: transparent;")
        self.select_video_btn = QPushButton("选择视频")
        self.select_video_btn.clicked.connect(self.select_video)
        video_layout.addWidget(self.video_label, 3)
        video_layout.addWidget(self.select_video_btn, 1)
        file_layout.addLayout(video_layout)
        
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
        lang_group = QGroupBox("[WEB] 语言设置")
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
        self.voice_test_btn = QPushButton("[SOUND] 试听")
        self.voice_test_btn.clicked.connect(self.test_voice)
        lang_layout.addWidget(self.voice_test_btn, 1, 2)
        
        layout.addWidget(lang_group)
        
        # 4. 高级设置区域
        advanced_group = QGroupBox("⚙️ 高级设置")
        advanced_layout = QHBoxLayout(advanced_group)
        
        # 保留气口
        self.breathing_checkbox = QCheckBox("保留自然气口")
        self.breathing_checkbox.setChecked(True)
        advanced_layout.addWidget(self.breathing_checkbox)
        
        # 智能调速
        self.auto_speed_checkbox = QCheckBox("启用智能调速")
        self.auto_speed_checkbox.setChecked(True)
        advanced_layout.addWidget(self.auto_speed_checkbox)
        
        # AI自动对齐
        self.auto_align_checkbox = QCheckBox("AI自动对齐")
        self.auto_align_checkbox.setChecked(True)
        advanced_layout.addWidget(self.auto_align_checkbox)
        
        # 仅保存视频
        self.only_video_checkbox = QCheckBox("仅保存视频文件")
        self.only_video_checkbox.setChecked(False)
        advanced_layout.addWidget(self.only_video_checkbox)
        
        # 清理缓存
        self.clear_cache_checkbox = QCheckBox("清理缓存文件")
        self.clear_cache_checkbox.setChecked(True)
        advanced_layout.addWidget(self.clear_cache_checkbox)
        
        # 代理设置
        proxy_label = QLabel("网络代理:")
        proxy_label.setToolTip("点击查看网络代理填写教程")
        proxy_label.setCursor(Qt.PointingHandCursor)
        proxy_label.mousePressEvent = lambda e: self.open_proxy_tutorial()
        advanced_layout.addWidget(proxy_label)
        
        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("127.0.0.1:端口号")
        self.proxy_input.setToolTip("填写代理地址，格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
        self.proxy_input.setMaximumWidth(200)
        self.proxy_input.textChanged.connect(self.on_proxy_changed)
        advanced_layout.addWidget(self.proxy_input)
        
        # 从配置加载代理设置
        try:
            from videotrans.configure import config
            if hasattr(config, 'proxy') and config.proxy:
                self.proxy_input.setText(config.proxy)
        except:
            pass
        
        layout.addWidget(advanced_group)
        
        # 5. 进度显示区域 - 简化版，只保留日志
        progress_group = QGroupBox("[START] 处理进度")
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
        self.log_text.setPlainText("[AIM] Mimi定制版 增强版处理系统\n[NOTE] 等待开始处理...")
        progress_layout.addWidget(self.log_text)
        
        layout.addWidget(progress_group)
        
        # 6. 控制按钮区域
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("[START] 开始处理")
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
        
        # 7. GPU加速控制区域 - 独立显示
        gpu_group = QGroupBox("🚀 GPU加速控制")
        gpu_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #9C27B0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #9C27B0;
            }
        """)
        
        gpu_layout = QHBoxLayout()
        
        # GPU加速状态显示
        self.gpu_status_label = QLabel("状态: CPU模式")
        self.gpu_status_label.setStyleSheet("""
            QLabel {
                color: #666;
                font-size: 14px;
                padding: 8px;
                background-color: #f5f5f5;
                border-radius: 4px;
                border: 1px solid #ddd;
            }
        """)
        
        # GPU加速按钮
        self.gpu_accel_btn = QPushButton("🚀 启用GPU加速")
        self.gpu_accel_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
            QPushButton:pressed {
                background-color: #6A1B9A;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #888888;
            }
        """)
        self.gpu_accel_btn.clicked.connect(self.toggle_gpu_acceleration)
        
        # GPU信息按钮
        self.gpu_info_btn = QPushButton("ℹ️ GPU信息")
        self.gpu_info_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        self.gpu_info_btn.clicked.connect(self.show_gpu_info)
        
        gpu_layout.addWidget(self.gpu_status_label)
        gpu_layout.addWidget(self.gpu_accel_btn)
        gpu_layout.addWidget(self.gpu_info_btn)
        
        gpu_group.setLayout(gpu_layout)
        layout.addWidget(gpu_group)
        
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
                self.log(f"[ERROR] 打开文件夹失败: {e}")
        else:
            self.log("[WARN] 输出目录未设置或不存在")

    def get_real_model_name(self, display_name: str) -> str:
        """从显示名称中提取真正的模型名称"""
        if " (" in display_name:
            # 提取模型名称，去除状态标识
            return display_name.split(" (")[0].replace("[FAST] ", "").replace("[AIM] ", "").replace("[OK] ", "").replace("[DOWNLOAD] ", "")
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
            auto_speed = getattr(self, 'auto_speed_checkbox', None)
            auto_align = getattr(self, 'auto_align_checkbox', None)
            keep_breath = getattr(self, 'breathing_checkbox', None)
            
            auto_speed_text = "启用" if auto_speed and auto_speed.isChecked() else "禁用"
            auto_align_text = "启用" if auto_align and auto_align.isChecked() else "禁用"
            keep_breath_text = "启用" if keep_breath and keep_breath.isChecked() else "禁用"
            
            # 在日志中记录配置更新
            self.log(f"配置更新 - 识别: {recognition_model}({recognition_submodel})")
            self.log(f"配置更新 - 翻译: {source_lang_text}→{target_lang_text}({translation_model})")
            self.log(f"配置更新 - 配音: {tts_model}({voice_role})")
            self.log(f"配置更新 - 智能调速:{auto_speed_text} | 对齐:{auto_align_text} | 气口:{keep_breath_text}")
                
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
                        model_options.append(f"[FAST] {model} (本地-最快)")
                    elif model == "large-v3":
                        model_options.append(f"[AIM] {model} (本地-精确)")
                    else:
                        model_options.append(f"[OK] {model} (本地)")
                else:
                    model_options.append(f"[DOWNLOAD] {model} (需下载)")
            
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
        self.log(f"[REFRESH] {text}")
        
        # 根据状态更新进度条样式
        if "完成" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #4CAF50, stop: 1 #45a049);
                }
            """)
            self.progress_bar.setFormat("[OK] 完成! 点击打开输出文件夹")
        elif "错误" in text or "失败" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #f44336, stop: 1 #da190b);
                }
            """)
            self.progress_bar.setFormat("[ERROR] 处理失败")
        elif "处理中" in text:
            self.progress_bar.setStyleSheet("""
                QProgressBar::chunk {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                                stop: 0 #2196F3, stop: 1 #1976D2);
                }
            """)
            self.progress_bar.setFormat(f"⚙️ 处理中... {progress_value}%")

    def processing_finished(self, success: bool, message: str):
        """处理完成时的回调 - 增强版反馈"""
        if success:
            self.progress_bar.setValue(100)
            self.update_status("[OK] 处理完成")
            
            # 分析处理结果，提供设置对比信息
            result_info = self.analyze_processing_results(message)
            self.log(f"[SUCCESS] 处理成功完成！\n{result_info}")
            
            # 更新进度条提示
            self.progress_bar.setFormat("[OK] 完成! 点击打开输出文件夹")
            
            # 显示成功通知
            QMessageBox.information(self, "处理完成", f"视频处理成功完成！\n\n{result_info}")
        else:
            self.progress_bar.setValue(0)
            self.update_status("[ERROR] 处理失败")
            self.log(f"[ERROR] 处理失败: {message}")
            
            # 显示错误详情
            QMessageBox.critical(self, "处理失败", f"处理过程中发生错误:\n\n{message}")
        
        self.reset_ui()

    def analyze_processing_results(self, message: str) -> str:
        """分析处理结果，提供设置效果对比"""
        try:
            # 提取输出文件信息
            if "输出文件:" in message:
                output_file = message.split("输出文件:")[-1].strip()
                if os.path.exists(output_file):
                    file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
                    
                    # 获取当前设置
                    auto_speed = getattr(self, 'auto_speed_checkbox', None)
                    auto_align = getattr(self, 'auto_align_checkbox', None)
                    keep_breath = getattr(self, 'breathing_checkbox', None)
                    
                    auto_speed_enabled = auto_speed and auto_speed.isChecked()
                    auto_align_enabled = auto_align and auto_align.isChecked()
                    keep_breath_enabled = keep_breath and keep_breath.isChecked()
                    
                    result_analysis = f"""[STATS] 处理结果分析:
📁 输出文件: {Path(output_file).name}
[PACKAGE] 文件大小: {file_size:.1f} MB
⚙️ 应用的设置效果:
   [START] 智能调速: {'已应用 - 音视频同步优化' if auto_speed_enabled else '未应用 - 使用原始速度'}
   📐 音频对齐: {'已应用 - 精确时间对齐' if auto_align_enabled else '未应用 - 基础对齐'}
   🫁 保留气口: {'已应用 - 保持自然停顿' if keep_breath_enabled else '未应用 - 移除停顿'}"""
                    
                    return result_analysis
                    
        except Exception as e:
            print(f"分析处理结果失败: {e}")
        
        return "[STATS] 处理完成，具体效果请查看输出文件"
    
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
            self.log(f"[WEB] 翻译模型: {translation_model} - {translation_info.get('description', '')}")
            self.log(f"[SOUND] 配音模型: {tts_model} - {tts_info.get('description', '')}")
    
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
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        
        if dir_path:
            self.current_output_dir = dir_path
            self.output_label.setText(f"📂 输出目录: {os.path.basename(dir_path)}")
            self.log(f"输出目录: {dir_path}")
            self.update_settings_summary()
    
    def start_processing(self):
        """开始处理"""
        try:
            self.log("[SEARCH] 开始处理前的详细检查...")
            
            # 检查必要条件
            self.log(f"📁 当前视频路径: {self.current_video_path}")
            self.log(f"📁 当前输出目录: {self.current_output_dir}")
            
            if not self.current_video_path:
                self.log("[ERROR] 错误: 未选择视频文件")
                QMessageBox.warning(self, "警告", "请先选择视频文件！")
                return
            
            if not self.current_output_dir:
                self.log("[ERROR] 错误: 未选择输出目录")
                QMessageBox.warning(self, "警告", "请先选择输出目录！")
                return
            
            if not os.path.exists(self.current_video_path):
                self.log(f"[ERROR] 错误: 视频文件不存在 - {self.current_video_path}")
                QMessageBox.critical(self, "错误", "视频文件不存在！")
                return
            
            # 检查代理设置
            self.log("[PROXY] 检查代理设置...")
            if not self.check_proxy_before_processing():
                self.log("🚫 代理设置检查失败，用户取消处理")
                return
            
            proxy_setting = self.get_proxy_setting()
            if proxy_setting:
                self.log(f"[PROXY] 将使用代理: {proxy_setting}")
            else:
                self.log("[PROXY] 无代理设置，将直接连接")
            
            # 检查源语言和目标语言
            source_lang = self.source_lang_combo.currentText()
            target_lang = self.target_lang_combo.currentText()
            
            self.log(f"[WEB] 源语言: {source_lang}")
            self.log(f"[WEB] 目标语言: {target_lang}")
            
            if source_lang == target_lang and source_lang != "自动检测":
                self.log(f"[WARN] 警告: 源语言和目标语言相同 - {source_lang}")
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
            
            self.log(f"🎙️ 识别模型: {recognition_model}")
            self.log(f"🎙️ 识别子模型显示: {recognition_submodel_display}")
            self.log(f"🎙️ 识别子模型实际: {recognition_submodel}")
            self.log(f"[WEB] 翻译模型: {translation_model}")
            self.log(f"[SOUND] 配音模型: {tts_model}")
            self.log(f"[SOUND] 配音角色: {voice_role}")
            
            settings = {
                'source_language': source_lang,
                'target_language': target_lang,
                'recognition_model': recognition_model,
                'recognition_submodel': recognition_submodel,  # 使用真正的模型名称
                'translation_model': translation_model,
                'tts_model': tts_model,
                'voice_role': voice_role,
                'breathing_pause': self.breathing_checkbox.isChecked(),
                'auto_speed': self.auto_speed_checkbox.isChecked(),
                'auto_align': self.auto_align_checkbox.isChecked(),
                'only_video': self.only_video_checkbox.isChecked(),
                'clear_cache': self.clear_cache_checkbox.isChecked()
            }
            
            self.log(f"⚙️ 气口设置: {settings['breathing_pause']}")
            self.log(f"⚙️ 智能调速: {settings['auto_speed']}")
            self.log(f"⚙️ 自动对齐: {settings['auto_align']}")
            self.log(f"⚙️ 仅保存视频: {settings['only_video']}")
            self.log(f"⚙️ 清理缓存: {settings['clear_cache']}")
            
            # 检查模块导入
            self.log("[SEARCH] 检查模块导入...")
            try:
                from videotrans.configure import config
                self.log("[OK] config模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] config模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"config模块导入失败: {e}")
                return
            
            try:
                from videotrans.task.trans_create import TransCreate
                self.log("[OK] TransCreate模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] TransCreate模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"TransCreate模块导入失败: {e}")
                return
            
            try:
                from videotrans.util import tools
                self.log("[OK] tools模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] tools模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"tools模块导入失败: {e}")
                return
            
            try:
                from videotrans import recognition, translator, tts
                self.log("[OK] 模型模块导入成功")
            except ImportError as e:
                self.log(f"[ERROR] 模型模块导入失败: {e}")
                QMessageBox.critical(self, "错误", f"模型模块导入失败: {e}")
                return
            
            # 启动处理线程
            self.log("[START] 创建处理线程...")
            try:
                self.processing_thread = RealProcessingThread(
                    self.current_video_path,
                    self.current_output_dir,
                    settings
                )
                self.log("[OK] 处理线程创建成功")
            except Exception as e:
                self.log(f"[ERROR] 处理线程创建失败: {e}")
                QMessageBox.critical(self, "错误", f"处理线程创建失败: {e}")
                return
            
            # 连接信号
            self.log("🔗 连接信号槽...")
            self.processing_thread.progress_updated.connect(self.update_status)
            self.processing_thread.finished.connect(self.processing_finished)
            
            # 更新UI状态
            self.log("[DESIGN] 更新UI状态...")
            self.start_btn.setVisible(False)
            self.stop_btn.setVisible(True)
            self.start_btn.setEnabled(False)
            
            self.log("[CINEMA] 开始处理视频...")
            self.log(f"[STATS] 处理配置总结:")
            self.log(f"   源语言: {source_lang} → 目标语言: {target_lang}")
            self.log(f"   识别: {recognition_model} ({recognition_submodel})")
            self.log(f"   翻译: {translation_model}")
            self.log(f"   配音: {tts_model} ({voice_role})")
            
            # 启动线程
            self.log("[START] 启动处理线程...")
            self.processing_thread.start()
            self.log("[OK] 处理线程已启动")
            
        except Exception as e:
            import traceback
            error_msg = f"开始处理时发生错误: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.log(f"[ERROR] {error_msg}")
            QMessageBox.critical(self, "处理错误", error_msg)
    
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
        if "错误" in message or "失败" in message or "[ERROR]" in message:
            icon = "[ERROR]"
        elif "成功" in message or "完成" in message or "[OK]" in message:
            icon = "[OK]"
        elif "警告" in message or "[WARN]" in message:
            icon = "[WARN]"
        elif "开始" in message or "启动" in message:
            icon = "[START]"
        elif "处理" in message:
            icon = "⚙️"
        else:
            icon = "[NOTE]"
        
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
                    
                    self.log("[OK] 输出目录清理完成")
                    QMessageBox.information(self, "成功", "输出目录已清理完成")
                else:
                    QMessageBox.warning(self, "警告", "输出目录不存在")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"清理失败: {str(e)}")
    
    def toggle_gpu_acceleration(self):
        """切换GPU加速状态"""
        try:
            # 检查当前GPU加速状态
            if not hasattr(self, 'gpu_acceleration_enabled'):
                self.gpu_acceleration_enabled = False
            
            # 切换状态
            self.gpu_acceleration_enabled = not self.gpu_acceleration_enabled
            
            if self.gpu_acceleration_enabled:
                # 启用GPU加速
                self.gpu_accel_btn.setText("🚀 禁用GPU加速")
                self.gpu_accel_btn.setStyleSheet("""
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
                """)
                
                self.gpu_status_label.setText("状态: GPU加速模式")
                self.gpu_status_label.setStyleSheet("""
                    QLabel {
                        color: #4CAF50;
                        font-size: 14px;
                        padding: 8px;
                        background-color: #E8F5E8;
                        border-radius: 4px;
                        border: 1px solid #4CAF50;
                        font-weight: bold;
                    }
                """)
                
                # 一键GPU加速：检查并自动配置CUDA环境
                self.auto_setup_gpu_acceleration()
                
                self.log("✅ GPU加速已启用")
                QMessageBox.information(self, "GPU加速", "GPU加速已启用！\n\n注意：需要确保已安装CUDA环境和GPU版本的PyTorch")
            else:
                # 禁用GPU加速
                self.gpu_accel_btn.setText("🚀 启用GPU加速")
                self.gpu_accel_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #9C27B0;
                        color: white;
                        border: none;
                        border-radius: 8px;
                        padding: 12px 24px;
                        font-size: 16px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #7B1FA2;
                    }
                    QPushButton:pressed {
                        background-color: #6A1B9A;
                    }
                """)
                
                self.gpu_status_label.setText("状态: CPU模式")
                self.gpu_status_label.setStyleSheet("""
                    QLabel {
                        color: #666;
                        font-size: 14px;
                        padding: 8px;
                        background-color: #f5f5f5;
                        border-radius: 4px;
                        border: 1px solid #ddd;
                    }
                """)
                
                self.log("⚠️ GPU加速已禁用，将使用CPU模式")
                QMessageBox.information(self, "GPU加速", "GPU加速已禁用\n\n将使用CPU模式进行处理")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"切换GPU加速失败: {str(e)}")
    
    def auto_setup_gpu_acceleration(self):
        """一键自动配置GPU加速环境"""
        try:
            self.log("🚀 开始自动配置GPU加速环境...")
            
            # 方案1：检查是否已有预打包的CUDA文件
            if self.check_prepackaged_cuda():
                self.log("✅ 检测到预打包的CUDA环境，直接启用")
                return True
            
            # 方案2：检查系统CUDA环境
            if self.check_system_cuda():
                self.log("✅ 检测到系统CUDA环境，直接启用")
                return True
            
            # 方案3：自动下载并安装CUDA环境
            if self.auto_download_cuda():
                self.log("✅ 自动下载CUDA环境成功")
                return True
            
            # 方案4：回退到CPU模式
            self.log("⚠️ 无法配置GPU加速，回退到CPU模式")
            self.gpu_acceleration_enabled = False
            self.gpu_accel_btn.setText("🚀 启用GPU加速")
            self.gpu_status_label.setText("状态: CPU模式 (GPU不可用)")
            
            return False
            
        except Exception as e:
            self.log(f"❌ 自动配置GPU加速失败: {str(e)}")
            return False
    
    def check_prepackaged_cuda(self):
        """检查预打包的CUDA环境"""
        try:
            # 检查dist目录中是否有预打包的CUDA文件
            cuda_files = [
                "cuda_runtime.dll",
                "cublas64_12.dll", 
                "cudnn64_8.dll",
                "torch_cuda.dll"
            ]
            
            # 检查当前目录和dist目录
            search_paths = [".", "dist", "cuda", "lib"]
            
            for path in search_paths:
                if os.path.exists(path):
                    for cuda_file in cuda_files:
                        if os.path.exists(os.path.join(path, cuda_file)):
                            self.log(f"✅ 检测到预打包CUDA文件: {path}/{cuda_file}")
                            return True
            
            return False
            
        except Exception as e:
            self.log(f"⚠️ 检查预打包CUDA失败: {str(e)}")
            return False
    
    def check_system_cuda(self):
        """检查系统CUDA环境"""
        try:
            import torch
            
            if torch.cuda.is_available():
                cuda_version = torch.version.cuda
                self.log(f"✅ 系统CUDA环境可用，版本: {cuda_version}")
                return True
            else:
                self.log("❌ 系统CUDA环境不可用")
                return False
                
        except ImportError:
            self.log("❌ PyTorch未安装")
            return False
        except Exception as e:
            self.log(f"⚠️ 检查系统CUDA失败: {str(e)}")
            return False
    
    def auto_download_cuda(self):
        """自动下载并安装CUDA环境"""
        try:
            self.log("📥 开始自动下载CUDA环境...")
            
            # 这里可以实现自动下载逻辑
            # 由于网络和权限限制，建议用户手动安装
            
            reply = QMessageBox.question(
                self, 
                "自动下载CUDA", 
                "是否要自动下载并安装CUDA环境？\n\n注意：这需要网络连接和系统权限，可能需要较长时间。\n\n建议：手动安装CUDA Toolkit 12.1和GPU版本PyTorch",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.log("📥 用户选择自动下载，开始执行...")
                # 这里可以添加实际的下载逻辑
                return self.download_cuda_files()
            else:
                self.log("ℹ️ 用户选择手动安装")
                self.show_cuda_manual_install_guide()
                return False
                
        except Exception as e:
            self.log(f"❌ 自动下载CUDA失败: {str(e)}")
            return False
    
    def download_cuda_files(self):
        """下载CUDA文件"""
        try:
            self.log("📥 开始下载CUDA文件...")
            
            # 这里可以实现实际的下载逻辑
            # 由于复杂性和网络限制，建议提供手动安装指南
            
            QMessageBox.information(
                self, 
                "下载提示", 
                "自动下载功能正在开发中...\n\n请按照以下步骤手动安装：\n\n1. 下载CUDA Toolkit 12.1\n2. 安装GPU版本PyTorch\n3. 重启程序"
            )
            
            return False
            
        except Exception as e:
            self.log(f"❌ 下载CUDA文件失败: {str(e)}")
            return False
    
    def show_cuda_manual_install_guide(self):
        """显示CUDA手动安装指南"""
        guide_text = """🚀 CUDA手动安装指南

1. 下载CUDA Toolkit 12.1
   - 访问: https://developer.nvidia.com/cuda-12-1-0-download-archive
   - 选择Windows版本，下载并安装

2. 安装GPU版本PyTorch
   ```bash
   pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
   ```

3. 验证安装
   ```python
   import torch
   print(torch.cuda.is_available())
   ```

4. 重启程序，重新启用GPU加速

💡 提示：安装完成后，程序会自动检测CUDA环境"""
        
        QMessageBox.information(self, "CUDA安装指南", guide_text)
    
    def check_cuda_environment(self):
        """检查CUDA环境"""
        try:
            import torch
            
            # 检查PyTorch版本
            pytorch_version = torch.__version__
            self.log(f"📊 PyTorch版本: {pytorch_version}")
            
            # 检查CUDA可用性
            if torch.cuda.is_available():
                cuda_device_count = torch.cuda.device_count()
                self.log(f"🎮 CUDA可用，GPU设备数量: {cuda_device_count}")
                
                for i in range(cuda_device_count):
                    gpu_name = torch.cuda.get_device_name(i)
                    gpu_memory = torch.cuda.get_device_properties(i).total_memory / (1024**3)
                    self.log(f"   GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
                
                # 设置默认CUDA设备
                torch.cuda.set_device(0)
                current_device = torch.cuda.current_device()
                self.log(f"🎯 当前CUDA设备: {current_device}")
                
            else:
                self.log("❌ CUDA不可用")
                
                # 检查是否是CPU版本
                if '+cu' not in pytorch_version:
                    self.log("⚠️ 检测到CPU版本的PyTorch")
                    self.log("💡 建议安装GPU版本: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
                else:
                    self.log("⚠️ PyTorch版本支持CUDA，但CUDA环境不可用")
                    self.log("💡 请检查NVIDIA驱动和CUDA安装")
                    
        except ImportError:
            self.log("❌ PyTorch未安装")
            self.log("💡 请先安装PyTorch: pip install torch torchvision torchaudio")
        except Exception as e:
            self.log(f"❌ CUDA环境检查失败: {str(e)}")
    
    def get_processing_config(self):
        """获取处理配置，包括GPU加速设置"""
        config = {}
        
        # 基本配置
        config['gpu_acceleration'] = getattr(self, 'gpu_acceleration_enabled', False)
        config['force_cpu'] = not config['gpu_acceleration']
        
        # 根据GPU加速状态设置模型参数
        if config['gpu_acceleration']:
            config['device'] = 'cuda'
            config['model_precision'] = 'float16'  # GPU模式下使用半精度
            config['batch_size'] = 4  # GPU模式下可以增加批处理大小
        else:
            config['device'] = 'cpu'
            config['model_precision'] = 'float32'  # CPU模式下使用全精度
            config['batch_size'] = 1  # CPU模式下减少批处理大小
        
        self.log(f"🔧 处理配置: GPU加速={config['gpu_acceleration']}, 设备={config['device']}, 精度={config['model_precision']}")
        
        return config

    def show_gpu_info(self):
        """显示GPU信息"""
        try:
            info_text = "🚀 GPU加速信息\n\n"
            
            try:
                import torch
                info_text += f"📊 PyTorch版本: {torch.__version__}\n"
                
                if torch.cuda.is_available():
                    cuda_device_count = torch.cuda.device_count()
                    info_text += f"🎮 CUDA可用，GPU设备数量: {cuda_device_count}\n\n"
                    
                    for i in range(cuda_device_count):
                        gpu_name = torch.cuda.get_device_name(i)
                        gpu_memory = torch.cuda.get_device_properties(i).total_memory / (1024**3)
                        info_text += f"GPU {i}: {gpu_name}\n"
                        info_text += f"  显存: {gpu_memory:.1f} GB\n"
                        info_text += f"  CUDA能力: {torch.cuda.get_device_capability(i)}\n\n"
                    
                    current_device = torch.cuda.current_device()
                    info_text += f"🎯 当前CUDA设备: {current_device}\n"
                    
                else:
                    info_text += "❌ CUDA不可用\n"
                    if '+cu' not in torch.__version__:
                        info_text += "⚠️ 检测到CPU版本的PyTorch\n"
                        info_text += "💡 建议安装GPU版本以获得最佳性能\n"
                    else:
                        info_text += "⚠️ PyTorch版本支持CUDA，但CUDA环境不可用\n"
                        info_text += "💡 请检查NVIDIA驱动和CUDA安装\n"
                        
            except ImportError:
                info_text += "❌ PyTorch未安装\n"
                info_text += "💡 请先安装PyTorch\n"
            except Exception as e:
                info_text += f"❌ 获取GPU信息失败: {str(e)}\n"
            
            # 显示GPU加速状态
            if hasattr(self, 'gpu_acceleration_enabled'):
                status = "已启用" if self.gpu_acceleration_enabled else "已禁用"
                info_text += f"\n🔧 GPU加速状态: {status}"
            
            QMessageBox.information(self, "GPU信息", info_text)
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"显示GPU信息失败: {str(e)}")

    def open_proxy_tutorial(self):
        """打开代理设置教程"""
        QMessageBox.information(self, "代理设置教程", 
            "网络代理设置说明：\n\n"
            "1. 代理格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号\n"
            "2. 如果代理框为空：完全无代理\n"
            "3. 如果代理框有值：使用指定代理\n"
            "4. 系统会自动从Windows注册表读取系统代理\n\n"
            "注意事项：\n"
            "- 请确保代理地址正确\n"
            "- 代理仅用于网络请求，不影响本地功能\n"
            "- 如果不需要代理，请清空代理框")

    def on_proxy_changed(self):
        """代理设置改变时的处理"""
        proxy_text = self.proxy_input.text().strip()
        
        try:
            from videotrans.configure import config
            from videotrans.util import tools
            
            if not proxy_text:
                # 删除代理
                tools.set_proxy('del')
                config.proxy = None
                self.log("[PROXY] 已清除代理设置")
            else:
                # 设置代理
                # 检查代理格式
                import re
                if not re.match(r'^(http|sock)', proxy_text, re.I):
                    proxy_text = f'http://{proxy_text}'
                
                if re.match(r'^(http|sock)(s|5)?://(\d+\.){3}\d+:\d+', proxy_text, re.I):
                    tools.set_proxy(proxy_text)
                    config.proxy = proxy_text
                    self.log(f"[PROXY] 已设置代理: {proxy_text}")
                else:
                    QMessageBox.warning(self, "代理格式错误", 
                        f"代理地址格式不正确：{proxy_text}\n\n"
                        "正确格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
                    self.proxy_input.setText("")
                    return
                    
        except Exception as e:
            self.log(f"[PROXY] 代理设置失败: {str(e)}")
            QMessageBox.warning(self, "代理设置失败", f"设置代理时发生错误：{str(e)}")
    
    def get_proxy_setting(self):
        """获取当前代理设置"""
        return self.proxy_input.text().strip()
    
    def check_proxy_before_processing(self):
        """开始处理前检查代理设置"""
        proxy_text = self.get_proxy_setting()
        
        if proxy_text:
            # 验证代理格式
            import re
            if not re.match(r'^(http|sock)(s|5)?://(\d+\.){3}\d+:\d+', proxy_text, re.I):
                QMessageBox.warning(self, "代理格式错误", 
                    f"代理地址格式不正确：{proxy_text}\n\n"
                    "正确格式：127.0.0.1:端口号 或 http://127.0.0.1:端口号")
                return False
            
            # 确认代理设置
            reply = QMessageBox.question(self, "确认代理设置", 
                f"将使用代理：{proxy_text}\n\n"
                "确认继续处理吗？",
                QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.No:
                return False
        
        return True

def test_windows_compatibility():
    """测试Windows兼容性的快速函数"""
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtGui import QGuiApplication
        
        print("[SEARCH] 测试Windows兼容性...")
        
        # 检测屏幕信息
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
            
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        print(f"[MOBILE] 屏幕分辨率: {screen_geometry.width()}x{screen_geometry.height()}")
        
        # 测试动态窗口尺寸计算
        window_width = min(1400, int(screen_geometry.width() * 0.8))
        window_height = min(900, int(screen_geometry.height() * 0.8))
        print(f"[GUI] 计算窗口尺寸: {window_width}x{window_height}")
        
        # 测试字体
        from PySide6.QtGui import QFont
        font = QFont()
        font.setPointSize(16)
        print(f"🔤 字体测试: {font.family()}, 大小: {font.pointSize()}")
        
        # 测试图片加载
        from PySide6.QtGui import QPixmap
        logo_pixmap = QPixmap("./mimi_custom/styles/logo.png")
        if not logo_pixmap.isNull():
            print(f"🖼️ Logo加载成功: {logo_pixmap.width()}x{logo_pixmap.height()}")
        else:
            print("[ERROR] Logo加载失败")
            
        icon_pixmap = QPixmap("./mimi_custom/styles/icon.ico")
        if not icon_pixmap.isNull():
            print(f"[AIM] Icon加载成功: {icon_pixmap.width()}x{icon_pixmap.height()}")
        else:
            print("[ERROR] Icon加载失败")
        
        print("[OK] Windows兼容性测试完成")
        return True
        
    except Exception as e:
        print(f"[ERROR] Windows兼容性测试失败: {e}")
        return False

if __name__ == "__main__":
    # 如果直接运行此文件，执行兼容性测试
    test_windows_compatibility() 