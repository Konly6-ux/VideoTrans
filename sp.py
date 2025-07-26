import multiprocessing
import sys, os
import time
import threading
import argparse # 导入参数解析库
from pathlib import Path
from typing import Optional, Dict, List

from PySide6 import QtWidgets
from PySide6.QtCore import Qt, QTimer, QPoint, QSettings, QSize, QThread, Signal
from PySide6.QtGui import QPixmap, QIcon, QGuiApplication, QFont, QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QComboBox, QProgressBar, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QCheckBox, QFrame, QSplitter, QRadioButton, QButtonGroup
)

from videotrans import VERSION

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

# 设置环境变量以优化多线程和避免冲突
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
cpu_count = os.cpu_count() or 4  # 默认4核
os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))  # 避免过度使用CPU

# CUDA相关环境变量 (Windows优化)
if sys.platform == 'win32':
    os.environ["CUDA_LAUNCH_BLOCKING"] = "1"  # 同步CUDA操作，便于调试
    os.environ["TORCH_USE_CUDA_DSA"] = "1"    # 启用CUDA设备端断言

# 解析命令行参数
parser = argparse.ArgumentParser()
parser.add_argument('--lang', type=str, help='Set the application language (e.g., en, zh)')
cli_args, unknown = parser.parse_known_args() # 使用 parse_known_args 以避免与 PySide6 参数冲突

if cli_args.lang:
    os.environ['TEST_LANG'] = cli_args.lang.lower()


def detect_local_models():
    """检测本地可用的模型并显示信息"""
    try:
        models_dir = Path("models")
        local_models = []
        model_info = []
        
        if not models_dir.exists():
            print("⚠️ models目录不存在")
            return [], []
        
        print("🔍 检测本地模型文件...")
        
        # 检查 OpenAI Whisper .pt 文件
        pt_files = {
            "tiny": "tiny.pt",
            "base": "base.pt", 
            "small": "small.pt",
            "medium": "medium.pt",
            "large-v3": "large-v3.pt"
        }
        
        for model_name, pt_file in pt_files.items():
            pt_path = models_dir / pt_file
            if pt_path.exists():
                size_mb = pt_path.stat().st_size / (1024*1024)
                local_models.append(model_name)
                model_info.append(f"   ✅ {model_name} (OpenAI格式, {size_mb:.1f} MB)")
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
                        if model_name not in local_models:
                            local_models.append(model_name)
                            model_info.append(f"   ✅ {model_name} (Faster-Whisper格式)")
                            print(f"✅ 检测到Faster-Whisper模型: {model_name}")
                        break
        
        if local_models:
            print(f"\n📦 本地可用模型总数: {len(local_models)}")
            for info in model_info:
                print(info)
            
            # 推荐最优模型
            if "large-v3-turbo" in local_models:
                recommended = "large-v3-turbo"
                print(f"🚀 推荐使用: {recommended} (速度最快的大模型)")
            elif "large-v3" in local_models:
                recommended = "large-v3" 
                print(f"🎯 推荐使用: {recommended} (精度最高)")
            elif "medium" in local_models:
                recommended = "medium"
                print(f"⚖️ 推荐使用: {recommended} (平衡选择)")
            else:
                recommended = local_models[0]
                print(f"✅ 推荐使用: {recommended}")
            
            print(f"💡 建议在程序中选择 'Faster-Whisper(本地)' 识别方式以使用本地模型")
        else:
            print("⚠️ 没有检测到可用的本地模型")
            
        return local_models, model_info
        
    except Exception as e:
        print(f"❌ 检测本地模型时出错: {e}")
        return [], []


def optimize_model_settings():
    """优化模型设置，确保优先使用本地模型"""
    try:
        # 设置环境变量强制使用本地模型
        os.environ['VIDEOTRANS_USE_LOCAL_MODELS'] = '1'
        
        # 检测和显示本地模型
        local_models, model_info = detect_local_models()
        
        if local_models:
            print("\n🎯 本地模型优化设置:")
            print("   - 已启用本地模型优先模式")
            print("   - 程序将优先使用已下载的模型文件")
            print("   - 建议使用 Faster-Whisper(本地) 识别方式")
            
            if "large-v3-turbo" in local_models:
                print("   - 检测到 large-v3-turbo 模型，推荐使用（速度最快）")
        
        return True
        
    except Exception as e:
        print(f"⚠️ 模型优化设置失败: {e}")
        return False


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
                'free': True,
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
        """获取Edge-TTS语音角色 - 使用稳定的默认列表"""
        # 直接返回稳定的默认角色列表，避免初始化时的复杂依赖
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


class PyTorchInstaller(QThread):
    """PyTorch GPU版本安装线程"""
    progress_updated = Signal(str)  # 进度信息
    installation_finished = Signal(bool, str)  # 是否成功, 结果消息
    
    def __init__(self):
        super().__init__()
    
    def run(self):
        """执行安装"""
        try:
            import subprocess
            import sys
            
            self.progress_updated.emit("📦 准备安装GPU版PyTorch...")
            
            # 检测CUDA版本，选择合适的PyTorch版本
            cuda_version = self.detect_cuda_version()
            
            if cuda_version:
                self.progress_updated.emit(f"🔍 检测到CUDA版本: {cuda_version}")
                
                # 根据CUDA版本选择PyTorch下载链接
                if cuda_version.startswith("12"):
                    torch_url = "https://download.pytorch.org/whl/cu121"
                    self.progress_updated.emit("🎯 选择CUDA 12.x版本的PyTorch")
                elif cuda_version.startswith("11"):
                    torch_url = "https://download.pytorch.org/whl/cu118" 
                    self.progress_updated.emit("🎯 选择CUDA 11.x版本的PyTorch")
                else:
                    torch_url = "https://download.pytorch.org/whl/cu118"  # 默认
                    self.progress_updated.emit("🎯 使用默认CUDA 11.8版本的PyTorch")
            else:
                torch_url = "https://download.pytorch.org/whl/cu118"  # 默认
                self.progress_updated.emit("⚠️ 无法检测CUDA版本，使用默认配置")
            
            self.progress_updated.emit("⏬ 开始下载和安装，请耐心等待...")
            
            # 构建pip安装命令
            cmd = [
                sys.executable, "-m", "pip", "install", 
                "torch", "torchvision", "torchaudio", 
                "--index-url", torch_url,
                "--upgrade", "--force-reinstall"
            ]
            
            # 执行安装
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # 实时读取输出
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    line = output.strip()
                    if line:
                        # 解析安装进度
                        if "Downloading" in line:
                            self.progress_updated.emit(f"⏬ {line}")
                        elif "Installing" in line:
                            self.progress_updated.emit(f"📦 {line}")
                        elif "Successfully installed" in line:
                            self.progress_updated.emit(f"✅ {line}")
            
            # 检查安装结果
            return_code = process.poll()
            
            if return_code == 0:
                self.progress_updated.emit("🔍 验证安装结果...")
                
                # 验证安装是否成功
                try:
                    # 重新导入torch以检查CUDA支持
                    import importlib
                    import torch
                    importlib.reload(torch)
                    
                    if torch.cuda.is_available():
                        self.progress_updated.emit("✅ 验证成功：CUDA加速可用")
                        self.installation_finished.emit(True, "GPU版PyTorch安装成功，CUDA加速已可用")
                    else:
                        self.progress_updated.emit("⚠️ 安装完成，但需重启程序以生效")
                        self.installation_finished.emit(True, "安装完成，请重启程序")
                        
                except Exception as e:
                    self.progress_updated.emit("⚠️ 安装完成，但验证失败")
                    self.installation_finished.emit(True, f"安装完成，验证失败: {str(e)}")
            else:
                # 读取错误信息
                stderr_output = process.stderr.read()
                error_msg = stderr_output if stderr_output else "未知安装错误"
                self.installation_finished.emit(False, f"安装失败: {error_msg}")
                
        except Exception as e:
            self.installation_finished.emit(False, f"安装过程异常: {str(e)}")
    
    def detect_cuda_version(self) -> str:
        """检测CUDA版本"""
        try:
            import subprocess
            
            # 尝试运行nvcc --version
            try:
                result = subprocess.run(['nvcc', '--version'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0 and 'release' in result.stdout:
                    # 解析版本号
                    for line in result.stdout.split('\n'):
                        if 'release' in line.lower():
                            import re
                            version_match = re.search(r'release (\d+\.\d+)', line)
                            if version_match:
                                return version_match.group(1)
            except:
                pass
            
            # 尝试运行nvidia-smi
            try:
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0 and 'CUDA Version' in result.stdout:
                    import re
                    version_match = re.search(r'CUDA Version: (\d+\.\d+)', result.stdout)
                    if version_match:
                        return version_match.group(1)
            except:
                pass
            
            return ""
            
        except Exception:
            return ""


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
            self.progress_updated.emit("🔍 开始模块导入检查...")
            
            # 逐个导入模块并检查
            try:
                from videotrans.configure import config
                self.progress_updated.emit("✅ config模块导入成功")
            except ImportError as e:
                error_msg = f"config模块导入失败: {str(e)}"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.task.trans_create import TransCreate
                self.progress_updated.emit("✅ TransCreate模块导入成功")
            except ImportError as e:
                error_msg = f"TransCreate模块导入失败: {str(e)}"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.task.job import start_thread
                self.progress_updated.emit("✅ job模块导入成功")
            except ImportError as e:
                error_msg = f"job模块导入失败: {str(e)}"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans.util import tools
                self.progress_updated.emit("✅ tools模块导入成功")
            except ImportError as e:
                error_msg = f"tools模块导入失败: {str(e)}"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            try:
                from videotrans import recognition, translator, tts
                self.progress_updated.emit("✅ 模型模块导入成功")
            except ImportError as e:
                error_msg = f"模型模块导入失败: {str(e)}"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            import uuid
            from pathlib import Path
            import os  # 添加os模块导入，用于文件存在性验证
            
            self.progress_updated.emit(f"🚀 开始处理 {len(self.tasks)} 个任务...")
            
            # 启动后台处理线程
            try:
                self.progress_updated.emit("🔧 正在启动后台处理线程...")
                start_thread()
                self.progress_updated.emit("✅ 后台处理线程已启动")
            except Exception as e:
                self.progress_updated.emit(f"⚠️ 后台线程启动警告: {str(e)}")
                # 不要因为这个警告就停止处理，继续执行
            
            # 检查任务列表
            if not self.tasks:
                error_msg = "任务列表为空"
                self.progress_updated.emit(f"❌ {error_msg}")
                self.all_finished.emit(False, error_msg)
                return
            
            total_tasks = len(self.tasks)
            self.progress_updated.emit(f"📊 准备处理 {total_tasks} 个任务")
            
            for i, task in enumerate(self.tasks, 1):
                if self.should_stop:
                    self.progress_updated.emit("🛑 用户停止处理")
                    break
                
                task_name = task.get('name', f'任务{i}')
                video_path = task.get('video_path')
                subtitle_path = task.get('subtitle_path')
                
                self.progress_updated.emit(f"📋 [{i}/{total_tasks}] 开始处理: {task_name}")
                self.progress_updated.emit(f"📹 视频文件: {video_path}")
                if subtitle_path:
                    self.progress_updated.emit(f"📝 字幕文件: {subtitle_path}")
                else:
                    self.progress_updated.emit(f"📝 字幕文件: 无（将进行语音识别）")
                
                # 验证文件存在
                if not video_path or not os.path.exists(video_path):
                    error_msg = f"视频文件不存在: {video_path}"
                    self.progress_updated.emit(f"❌ [{i}/{total_tasks}] {error_msg}")
                    self.failed_tasks += 1
                    self.task_finished.emit(task_name, False, error_msg)
                    continue
                
                if subtitle_path and not os.path.exists(subtitle_path):
                    self.progress_updated.emit(f"⚠️ [{i}/{total_tasks}] 字幕文件不存在，将忽略: {subtitle_path}")
                    task['subtitle_path'] = None
                    subtitle_path = None
                
                # 任务处理带cuBLAS错误重试
                try:
                    success = self._process_task_with_retry(task_name, video_path, subtitle_path, i, total_tasks)
                    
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
                    error_msg = f"任务异常: {task_name} - {str(e)}"
                    self.progress_updated.emit(f"❌ [{i}/{total_tasks}] {error_msg}")
                    self.task_finished.emit(task_name, False, error_msg)
            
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
            self.progress_updated.emit(f"❌ 严重错误: {error_msg}")
            self.all_finished.emit(False, error_msg)
    
    def _process_task_with_retry(self, task_name: str, video_path: str, subtitle_path: str, task_index: int, total_tasks: int) -> bool:
        """带重试机制的任务处理"""
        try:
            self.progress_updated.emit(f"🔧 [{task_index}/{total_tasks}] 开始处理任务: {task_name}")
            
            # 第一次尝试（使用原始设置）
            self.progress_updated.emit(f"📝 [{task_index}/{total_tasks}] 使用原始设置进行处理...")
            success = self._process_single_task(task_name, video_path, subtitle_path, task_index, total_tasks)
            
            if success:
                self.progress_updated.emit(f"✅ [{task_index}/{total_tasks}] 原始设置处理成功")
                return True
            
            # 检查是否是cuBLAS错误并启用了CUDA
            use_cuda = self.settings.get('cuda_settings', {}).get('use_cuda', False)
            if use_cuda:
                self.progress_updated.emit(f"⚠️ [{task_index}/{total_tasks}] GPU处理失败，尝试CPU模式重试...")
                
                # 创建CPU模式的设置
                cpu_settings = self.settings.copy()
                cpu_settings['cuda_settings'] = {
                    'use_cuda': False,
                    'device': 'cpu',
                    'compute_type': 'float32'
                }
                
                # 暂时替换设置进行重试
                original_settings = self.settings
                self.settings = cpu_settings
                
                try:
                    self.progress_updated.emit(f"🔄 [{task_index}/{total_tasks}] 使用CPU模式重试处理...")
                    success = self._process_single_task(task_name, video_path, subtitle_path, task_index, total_tasks, retry=True)
                    if success:
                        self.progress_updated.emit(f"✅ [{task_index}/{total_tasks}] CPU模式重试成功: {task_name}")
                        return True
                    else:
                        self.progress_updated.emit(f"❌ [{task_index}/{total_tasks}] CPU模式重试仍然失败: {task_name}")
                finally:
                    # 恢复原始设置
                    self.settings = original_settings
            else:
                self.progress_updated.emit(f"❌ [{task_index}/{total_tasks}] 处理失败，未启用CUDA，无法尝试CPU重试")
            
            return False
            
        except Exception as e:
            import traceback
            error_msg = f"任务 {task_name} 处理异常: {str(e)}\n{traceback.format_exc()}"
            self.progress_updated.emit(f"❌ [{task_index}/{total_tasks}] {error_msg}")
            return False
    
    def _process_single_task(self, task_name: str, video_path: str, subtitle_path: str, task_index: int, total_tasks: int, retry: bool = False) -> bool:
        """处理单个任务"""
        try:
            from videotrans.configure import config
            from videotrans.task.trans_create import TransCreate
            from pathlib import Path
            
            # 创建任务专用输出目录
            task_output_path = Path(self.output_dir) / task_name
            task_output_path.mkdir(parents=True, exist_ok=True)
            
            # 重置处理状态
            config.exit_soft = False
            config.current_status = 'ing'
            
            # 创建处理配置
            cfg = self._create_task_config(video_path, subtitle_path, task_output_path)
            
            # 将气口模式配置参数传递到VideoTrans的全局配置中
            preserve_breath = cfg.get('preserve_breath', True)
            config.preserve_breath = preserve_breath  # 传递到全局配置
            
            # 🔥 关键修复：确保VideoTrans的全局设置包含正确的调速参数
            if hasattr(config, 'settings'):
                # 根据气口模式设置不同的调速参数
                preserve_breath = cfg.get('preserve_breath', True)
                audio_rate_param = cfg.get('audio_rate_param', 1.0)
                video_rate_param = cfg.get('video_rate_param', 1.2)
                
                # 🔥 强制覆盖：确保气口模式差异真正生效
                config.settings.update({
                    'audio_rate': audio_rate_param,      # 使用气口模式指定的音频倍率
                    'video_rate': video_rate_param,      # 使用气口模式指定的视频倍率
                    'voice_silence': cfg.get('voice_silence', 200),
                    'min_silence_duration_ms': cfg.get('min_silence_duration_ms', 250),
                    'speech_pad_ms': cfg.get('speech_pad_ms', 200),
                    'remove_silence': cfg.get('remove_silence', False),
                    'preserve_breath': preserve_breath
                })
                
                # 🔥 NEW: 强制重写全局配置，确保不被默认值覆盖
                from videotrans.configure import config as global_config
                
                # 直接设置到全局配置对象，优先级最高
                global_config.audio_rate = audio_rate_param
                global_config.video_rate = video_rate_param  
                global_config.preserve_breath = preserve_breath
                
                # 如果存在params字典，也更新它
                if hasattr(global_config, 'params') and isinstance(global_config.params, dict):
                    global_config.params.update({
                        'audio_rate': audio_rate_param,
                        'video_rate': video_rate_param,
                        'preserve_breath': preserve_breath,
                        'voice_silence': cfg.get('voice_silence', 200)
                    })
                
                self.progress_updated.emit(f"⚙️ 气口模式配置已强制传递: {'有气口' if preserve_breath else '无气口'}")
                self.progress_updated.emit(f"🎯 强制音画同步设置: 音频{audio_rate_param}x，视频{video_rate_param}x")
                self.progress_updated.emit(f"🔧 配置优先级: 任务特定 > 全局默认")
                
                # 验证配置是否正确生效
                actual_audio_rate = global_config.settings.get('audio_rate', 'N/A')
                actual_video_rate = global_config.settings.get('video_rate', 'N/A') 
                self.progress_updated.emit(f"✅ 验证配置生效: 音频{actual_audio_rate}x，视频{actual_video_rate}x")
                
                self.progress_updated.emit(f"🎯 音画同步设置: 音频倍率{config.settings['audio_rate']}x，视频倍率{config.settings['video_rate']}x")
                
                # 根据气口模式调整VAD参数（保持原有逻辑）
                if preserve_breath:
                    # 有气口模式：保留更多自然停顿
                    config.settings.update({
                        'threshold': 0.3,                    # 降低阈值，保留轻微呼吸声
                        'min_speech_duration_ms': 800,       # 最小语音时长稍短
                        'max_speech_duration_s': 20,         # 最大语音时长更长，保持完整性
                        'min_silence_duration_ms': cfg.get('min_silence_duration_ms', 300),
                        'speech_pad_ms': cfg.get('speech_pad_ms', 300),
                        'vad': True
                    })
                    self.progress_updated.emit("🫁 VAD设置为有气口模式：保留呼吸声(阈值0.3)，自然停顿(300ms)")
                else:
                    # 无气口模式：去除停顿，紧凑连接
                    config.settings.update({
                        'threshold': 0.6,                    # 提高阈值，过滤轻微呼吸声
                        'min_speech_duration_ms': 500,       # 最小语音时长更短
                        'max_speech_duration_s': 15,         # 最大语音时长适中
                        'min_silence_duration_ms': cfg.get('min_silence_duration_ms', 100),
                        'speech_pad_ms': cfg.get('speech_pad_ms', 100),
                        'vad': True
                    })
                    self.progress_updated.emit("🎵 VAD设置为无气口模式：过滤呼吸声(阈值0.6)，紧凑连接(100ms)")
            else:
                self.progress_updated.emit("⚠️ VideoTrans配置系统未就绪，音画同步可能受影响")
            
            # 创建视频对象
            video_obj = self._create_video_object(video_path, task_output_path)
            
            # 创建处理实例
            self.current_processor = TransCreate(cfg, video_obj)
            
            # 添加到处理队列
            config.prepare_queue.append(self.current_processor)
            
            # 监控单个任务处理
            success = self._monitor_task_processing(task_name)
            
            return success
            
        except Exception as e:
            error_str = str(e)
            # 检查是否是cuBLAS相关错误
            if "cublas" in error_str.lower() and not retry:
                self.progress_updated.emit(f"⚠️ 检测到cuBLAS错误: {task_name}")
                return False  # 返回False触发重试
            else:
                self.progress_updated.emit(f"❌ 任务 {task_name} 异常: {error_str}")
                return False
    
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
        """为单个任务创建配置 - 智能处理字幕文件和语音识别，支持真正的气口模式"""
        # 语言映射
        lang_map = {
            "中文简": "zh-cn", "英语": "en", "日语": "ja", "韩语": "ko",
            "法语": "fr", "德语": "de", "西班牙语": "es", "意大利语": "it",
            "俄语": "ru", "葡萄牙语": "pt", "阿拉伯语": "ar", "自动检测": "auto"
        }
        
        # 获取气口模式设置
        preserve_breath = self.settings.get('preserve_breath', True)
        self.progress_updated.emit(f"🫁 气口模式设置: {'有气口 - 自然停顿' if preserve_breath else '无气口 - 连续流畅'}")
        
        # 获取CUDA设置并验证
        cuda_settings = self.settings.get('cuda_settings', {})
        use_cuda = cuda_settings.get('use_cuda', False)
        device = 'cpu'  # 默认使用CPU
        compute_type = 'float32'  # 默认精度
        
        # 智能CUDA fallback机制
        if use_cuda:
            try:
                import torch
                
                # 验证CUDA环境
                if torch.cuda.is_available():
                    # 测试cuBLAS库
                    test_device = torch.device('cuda:0')
                    test_a = torch.randn(5, 5, device=test_device)
                    test_b = torch.randn(5, 5, device=test_device)
                    test_c = torch.matmul(test_a, test_b)
                    
                    # 如果测试成功，使用CUDA
                    device = 'cuda'
                    compute_type = cuda_settings.get('compute_type', 'float16')
                    
                    # 清理测试张量
                    del test_a, test_b, test_c
                    torch.cuda.empty_cache()
                    
                    self.progress_updated.emit("⚡ CUDA加速验证成功，使用GPU处理")
                else:
                    self.progress_updated.emit("⚠️ CUDA不可用，自动切换到CPU模式")
                    
            except Exception as e:
                # CUDA测试失败，fallback到CPU
                self.progress_updated.emit(f"⚠️ CUDA验证失败({str(e)[:50]}...)，自动切换到CPU模式")
                device = 'cpu'
                compute_type = 'float32'
        
        # 检查是否提供了字幕文件，决定处理模式
        has_subtitle_file = subtitle_path and os.path.exists(subtitle_path)
        
        # 智能语言配置检测
        source_language = self.settings.get('source_language', '中文简')
        target_language = self.settings.get('target_language', '英语')
        
        # 如果有字幕文件，智能检测字幕语言
        if has_subtitle_file:
            try:
                with open(subtitle_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                
                # 简单的语言检测
                detected_lang = self._detect_subtitle_language(content)
                if detected_lang and detected_lang != source_language:
                    self.progress_updated.emit(f"🌐 检测到字幕语言: {detected_lang}，自动调整源语言设置")
                    source_language = detected_lang
                    
            except Exception as e:
                self.progress_updated.emit(f"⚠️ 语言检测失败: {str(e)}")
        
        # 智能语音角色匹配
        voice_role = self.settings.get('voice_role', 'en-US-AriaNeural')
        
        # 根据目标语言智能选择语音角色
        if target_language == "中文简":
            # 中文角色
            if 'zh-CN' not in voice_role:
                voice_role = 'zh-CN-XiaoxiaoNeural'  # 默认中文女声
        elif target_language == "英语":
            # 英文角色
            if 'en-US' not in voice_role:
                voice_role = 'en-US-AriaNeural'  # 默认英文女声
        elif target_language == "日语":
            # 日文角色
            if 'ja-JP' not in voice_role:
                voice_role = 'ja-JP-NanamiNeural'  # 默认日文女声
        elif target_language == "韩语":
            # 韩文角色
            if 'ko-KR' not in voice_role:
                voice_role = 'ko-KR-SunHiNeural'  # 默认韩文女声
        elif target_language == "法语":
            # 法文角色
            if 'fr-FR' not in voice_role:
                voice_role = 'fr-FR-DeniseNeural'  # 默认法文女声
        elif target_language == "德语":
            # 德文角色
            if 'de-DE' not in voice_role:
                voice_role = 'de-DE-KatjaNeural'  # 默认德文女声
        elif target_language == "西班牙语":
            # 西班牙文角色
            if 'es-ES' not in voice_role:
                voice_role = 'es-ES-ElviraNeural'  # 默认西班牙文女声
        elif target_language == "意大利语":
            # 意大利文角色
            if 'it-IT' not in voice_role:
                voice_role = 'it-IT-ElsaNeural'  # 默认意大利文女声
        elif target_language == "俄语":
            # 俄文角色
            if 'ru-RU' not in voice_role:
                voice_role = 'ru-RU-SvetlanaNeural'  # 默认俄文女声
        elif target_language == "葡萄牙语":
            # 葡萄牙文角色
            if 'pt-BR' not in voice_role:
                voice_role = 'pt-BR-FranciscaNeural'  # 默认葡萄牙文女声
        elif target_language == "阿拉伯语":
            # 阿拉伯文角色
            if 'ar-SA' not in voice_role:
                voice_role = 'ar-SA-ZariyahNeural'  # 默认阿拉伯文女声
        
        self.progress_updated.emit(f"🎭 智能语音匹配: {target_language} -> {voice_role}")
        
        # 气口模式的实际配置差异
        if preserve_breath:
            # 有气口模式：保留自然停顿和呼吸声
            # 🔥 大幅优化：减少气口间隔长度，从150ms降为100ms，大幅缩短时长
            voice_silence = 100    # 语音间隔100ms（原150ms），大幅减少总时长增加
            min_silence_duration_ms = 100  # 最小静音时长
            speech_pad_ms = 100    # 语音填充
            voice_rate = '+35%'    # 🔥 大幅优化：提高语速从1.2倍到1.35倍，显著减少配音时长
            tts_style = 'calm'     # 使用更平缓的语音风格
            remove_silence = False # 不移除静音，保留气口
            self.progress_updated.emit("🫁 有气口模式：自然停顿(100ms)，1.35倍语速，大幅优化时长")
        else:
            # 无气口模式：连续流畅配音
            voice_silence = 50     # 语音间隔更短(50ms)，快速连接
            min_silence_duration_ms = 50   # 最小静音时长，几乎无停顿
            speech_pad_ms = 50     # 语音填充最少，紧凑连接
            voice_rate = '+50%'    # 🔥 大幅优化：提高无气口模式语速至1.5倍，极度紧凑
            tts_style = 'energetic' # 使用更有活力的语音风格
            remove_silence = True  # 移除多余静音，保持连续
            self.progress_updated.emit("🎵 无气口模式：紧凑连接(50ms)，1.5倍语速，极简时长")
        
<<<<<<< Updated upstream
        # 🔥 关键修复：根据气口模式设置不同的音视频调速策略
        if preserve_breath:
            # 有气口模式：配音1.6倍速 + 轻微视频调整（大幅优化）
            voice_autorate = True    # 启用音频调速
            video_autorate = True    # 允许视频调整
            audio_rate = 1.6         # 🔥 大幅优化：提高音频倍速至1.6倍（原1.3倍），显著缩短配音时长
            video_rate = 1.25        # 🔥 优化：降低视频拉长上限至1.25倍（原1.5倍），减少过度拉长
            self.progress_updated.emit("🫁 有气口模式：配音1.6倍速，视频轻微拉长，大幅优化时长")
        else:
            # 无气口模式：配音1.8倍速 + 极少视频调整
            voice_autorate = True    # 启用音频调速
            video_autorate = True    # 允许极少视频调整
            audio_rate = 1.8         # 🔥 大幅优化：提高音频倍速至1.8倍（原1.4倍），极度紧凑
            video_rate = 1.1         # 🔥 优化：降低视频拉长上限至1.1倍（原1.2倍），几乎保持原长度
            self.progress_updated.emit("🎵 无气口模式：配音1.8倍速，几乎保持原视频长度")
=======
        self.progress_updated.emit(f"🎭 使用配音角色: {voice_role}")
        self.progress_updated.emit(f"🔊 TTS模型: {tts_model_name}")
        self.progress_updated.emit(f"🔊 TTS类型: {tts_type}")
        
        # 🔥 关键修复：尊重用户选择的配音角色，不再强制覆盖
        # 只有在用户没有选择具体角色时才进行智能匹配
        original_voice_role = voice_role
        
        if tts_type == 0:  # Edge TTS
            # 检查用户是否选择了默认角色或通用角色
            default_roles = ['en-US-AriaNeural', 'zh-CN-XiaoxiaoNeural', '默认角色', 'Default']
            if voice_role in default_roles:
                # 只有用户选择默认角色时才进行语言匹配
                if target_language == "中文简":
                    voice_role = 'zh-CN-XiaoxiaoNeural'
                elif target_language == "英语":
                    voice_role = 'en-US-AriaNeural'
                elif target_language == "日语":
                    voice_role = 'ja-JP-NanamiNeural'
                elif target_language == "韩语":
                    voice_role = 'ko-KR-SunHiNeural'
                elif target_language == "法语":
                    voice_role = 'fr-FR-DeniseNeural'
                elif target_language == "德语":
                    voice_role = 'de-DE-KatjaNeural'
                elif target_language == "西班牙语":
                    voice_role = 'es-ES-ElviraNeural'
                elif target_language == "意大利语":
                    voice_role = 'it-IT-ElsaNeural'
                elif target_language == "俄语":
                    voice_role = 'ru-RU-SvetlanaNeural'
                elif target_language == "葡萄牙语":
                    voice_role = 'pt-BR-FranciscaNeural'
                elif target_language == "阿拉伯语":
                    voice_role = 'ar-SA-ZariyahNeural'
                
                self.progress_updated.emit(f"🎭 Edge TTS智能匹配: {target_language} -> {voice_role}")
            else:
                # 用户选择了具体角色，直接使用
                self.progress_updated.emit(f"🎭 使用用户选择的Edge TTS角色: {voice_role}")
        
        elif tts_type == 3:  # GPT-SoVITS
            # GPT-SoVITS模式：直接使用用户选择的音色，不进行语言匹配
            self.progress_updated.emit(f"🎵 GPT-SoVITS音色: {voice_role}")
            
            # 检测目标语言，为跨语言配音做准备
            detected_target_lang = "zh"  # 默认中文
            
            # 从字幕文件或UI检测目标语言
            if has_subtitle_file:
                try:
                    with open(subtitle_path, 'r', encoding='utf-8') as f:
                        subtitle_content = f.read()
                    
                    import re
                    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', subtitle_content))
                    english_chars = len(re.findall(r'[a-zA-Z]', subtitle_content))
                    japanese_chars = len(re.findall(r'[\u3040-\u309f\u30a0-\u30ff]', subtitle_content))
                    korean_chars = len(re.findall(r'[\uac00-\ud7ff]', subtitle_content))
                    
                    total_chars = chinese_chars + english_chars + japanese_chars + korean_chars
                    
                    if total_chars > 0:
                        if english_chars / total_chars > 0.6:
                            detected_target_lang = "en"
                        elif chinese_chars / total_chars > 0.3:
                            detected_target_lang = "zh"
                        elif japanese_chars / total_chars > 0.3:
                            detected_target_lang = "ja"
                        elif korean_chars / total_chars > 0.3:
                            detected_target_lang = "ko"
                        
                        self.progress_updated.emit(f"🌍 检测字幕语言: {detected_target_lang} (英文:{english_chars}, 中文:{chinese_chars}, 日文:{japanese_chars}, 韩文:{korean_chars})")
                        
                except Exception as e:
                    self.progress_updated.emit(f"⚠️ 字幕语言检测失败: {e}")
            
            # 添加GPT-SoVITS特定的跨语言处理参数
            gptsovits_config = {
                'gptsovits_target_lang': detected_target_lang,
                'gptsovits_crosslang_mode': True,
                'gptsovits_smart_processing': True,
                'gptsovits_fallback_lang': 'zh'  # 当英文处理失败时回退到中文
            }
            
            self.progress_updated.emit(f"🌍 GPT-SoVITS跨语言配置: 目标语言={detected_target_lang}, 音色={voice_role}")
            self.progress_updated.emit("🛡️ 启用智能跨语言处理，支持中文音色配音英文")
        else:
            # 其他TTS类型：直接使用用户选择的角色
            self.progress_updated.emit(f"🎭 使用用户选择的{tts_model_name}角色: {voice_role}")
        

        
        # 🔥 修复：从任务设置中获取用户设置的配音参数
        voice_interval_text = task_settings.get('voice_interval_text', '200毫秒(默认)')
        voice_speed_text = task_settings.get('voice_speed_text', '1.2倍速(推荐默认)')
        
        self.progress_updated.emit(f"🎵 配音间隔设置: {voice_interval_text}")
        self.progress_updated.emit(f"🎵 配音速度设置: {voice_speed_text}")
        
        # 解析配音间隔
        if '0毫秒' in voice_interval_text:
            voice_silence = 0
        elif '100毫秒' in voice_interval_text:
            voice_silence = 100
        elif '200毫秒' in voice_interval_text:
            voice_silence = 200
        elif '300毫秒' in voice_interval_text:
            voice_silence = 300
        elif '500毫秒' in voice_interval_text:
            voice_silence = 500
        else:
            voice_silence = 200  # 默认值
        
        # 解析配音速度
        if '0.8倍速' in voice_speed_text:
            voice_rate = '-20%'  # 0.8倍速 = -20%
        elif '1.0倍速' in voice_speed_text:
            voice_rate = '+0%'   # 1.0倍速 = 0%
        elif '1.2倍速' in voice_speed_text:
            voice_rate = '+20%'  # 1.2倍速 = +20%
        elif '1.5倍速' in voice_speed_text:
            voice_rate = '+50%'  # 1.5倍速 = +50%
        elif '2.0倍速' in voice_speed_text:
            voice_rate = '+100%' # 2.0倍速 = +100%
        else:
            voice_rate = '+20%'   # 🔥 修改：默认1.2倍速
        
        self.progress_updated.emit(f"🎵 配音参数: 间隔={voice_silence}ms, 速度={voice_rate}")
        
        # 🔥 关键修复：处理视频参数
        frame_extract = task_settings.get('frame_extract', '不抽帧')
        video_speed = task_settings.get('video_speed', '1.0倍速(默认)')
        video_sharpen = task_settings.get('video_sharpen', '不锐化')
        
        # 解析视频参数
        if '每2帧抽1帧' in frame_extract:
            frame_extract_rate = 2
        elif '每3帧抽1帧' in frame_extract:
            frame_extract_rate = 3
        elif '每4帧抽1帧' in frame_extract:
            frame_extract_rate = 4
        elif '每5帧抽1帧' in frame_extract:
            frame_extract_rate = 5
        else:
            frame_extract_rate = 1  # 不抽帧
        
        # 解析视频速度
        if '0.5倍速' in video_speed:
            video_speed_rate = 0.5
        elif '0.75倍速' in video_speed:
            video_speed_rate = 0.75
        elif '1.0倍速' in video_speed:
            video_speed_rate = 1.0
        elif '1.25倍速' in video_speed:
            video_speed_rate = 1.25
        elif '1.5倍速' in video_speed:
            video_speed_rate = 1.5
        elif '2.0倍速' in video_speed:
            video_speed_rate = 2.0
        else:
            video_speed_rate = 1.0
        
        # 解析锐化参数
        if '轻度锐化' in video_sharpen:
            sharpen_level = 'light'
        elif '中度锐化' in video_sharpen:
            sharpen_level = 'medium'
        elif '重度锐化' in video_sharpen:
            sharpen_level = 'heavy'
        elif '超级锐化' in video_sharpen:
            sharpen_level = 'extreme'
        else:
            sharpen_level = 'none'
        
        self.progress_updated.emit(f"🎬 视频参数: 抽帧={frame_extract_rate}, 变速={video_speed_rate}, 锐化={sharpen_level}")
        
        # 根据用户设置的配音参数配置TTS
        min_silence_duration_ms = voice_silence
        speech_pad_ms = voice_silence
        tts_style = 'calm'     # 使用平缓的语音风格
        remove_silence = False # 不移除静音，保留自然停顿
        self.progress_updated.emit(f"🎵 TTS配置：间隔={voice_silence}ms，语速{voice_rate}")
        
        # 🎯 启用修复后的智能调速系统作为底层逻辑
        voice_autorate = True    # 总是启用音频调速
        video_autorate = True    # 总是启用视频调速
        audio_rate = 1.2         # 🔥 配音默认1.2倍速（对应+20%）
        video_rate = 1.0         # 🔥 视频保持原速，通过片段调速实现同步
        
        if has_subtitle_file:
            self.progress_updated.emit("🎯 字幕模式：启用修复后的智能调速 + 100ms语句间隔")
            self.progress_updated.emit("🔧 核心功能：TTS路径修复 + 精确视频调速 + 背景音处理")
        else:
            self.progress_updated.emit("🎯 识别模式：启用修复后的智能调速 + 自动断句")
        
        self.progress_updated.emit("🎉 底层逻辑：所有处理都使用修复后的调速系统")
>>>>>>> Stashed changes
        
        # 基础配置
        config = {
            'source_language': source_language,
            'target_language': target_language,
            'source_language_code': lang_map.get(source_language, 'zh-cn'),
            'target_language_code': lang_map.get(target_language, 'en'),
            'model_name': self.settings.get('recognition_submodel', 'large-v3-turbo'),
            'translate_type': self._get_translation_type(),
            'tts_type': self._get_tts_type(),
            'voice_role': voice_role,  # 使用智能匹配的语音角色
            'voice_rate': voice_rate,  # 根据气口模式调整语速
            'pitch': '+0Hz',
            'volume': '+0%',
            
            # 🔥 关键修复：添加缺少的必需配置参数
            'back_audio': '',                    # 背景音乐文件路径，空字符串表示无背景音乐
            'name': video_path,                  # 原始视频文件路径
            'basename': os.path.basename(video_path),  # 视频文件名
            'noextname': os.path.splitext(os.path.basename(video_path))[0],  # 无扩展名的文件名
            'ext': os.path.splitext(video_path)[1],  # 文件扩展名
            'dirname': str(output_path.parent),   # 文件所在目录
            'recogn_type': self._get_recognition_type(),  # 识别类型
            'subtitle_type': 1 if has_subtitle_file else 0,  # 字幕类型（0=无字幕，1=外部字幕）
            
            # 🔥 关键修复：根据气口模式动态设置音画同步策略
            'voice_autorate': voice_autorate,    # 根据气口模式决定是否调速音频
            'video_autorate': video_autorate,    # 根据气口模式决定是否调速视频
            'auto_align': True,                  # 启用AI自动对齐
            
            # 音视频调速参数
            'audio_rate_param': audio_rate,      # 音频调速倍率
            'video_rate_param': video_rate,      # 视频调速倍率
            
            # 气口模式的核心参数传递到VideoTrans配置
            'preserve_breath': preserve_breath,           # 传递气口模式设置
            'voice_silence': voice_silence,               # 语音间隔
            'min_silence_duration_ms': min_silence_duration_ms,  # 最小静音时长
            'speech_pad_ms': speech_pad_ms,               # 语音填充
            'remove_silence': remove_silence,             # 是否移除静音
            'tts_style': tts_style,                       # TTS语音风格
            
            'target_dir': str(output_path),
            'clear_cache': self.settings.get('clear_cache', True),
            'only_video': self.settings.get('only_video', False),
            'remove_noise': False,
            'cuda': device == 'cuda',
            'device': device,
            'compute_type': compute_type,
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'app_mode': 'biaozhun',
            
            # 🔥 修复：添加音视频分离参数
            'is_separate': has_subtitle_file,    # 如果有字幕文件，启用音视频分离以获得更好效果
            
            # 高质量输出设置
            'video_codec': 'libx264',  # 高质量视频编码
            'audio_codec': 'aac',      # 高质量音频编码
            'video_quality': 'original', # 保持原画质
            'audio_quality': 'high',     # 最高音质
            'bitrate_mode': 'auto',      # 自动比特率
            
            # UVR5模型fallback设置
            'uvr5_fallback': True,       # 启用UVR5缺失时的fallback
            'force_split': False,         # 如果UVR5不可用，不强制分离
            
            # 🔥 修复CUDA配置参数错误
            'cuda_decode': device == 'cuda',  # 根据设备类型启用CUDA解码
            'video_codec': 264,              # 使用H.264编码
            'ffmpeg_cmd': '',                # 清空自定义FFmpeg参数，避免冲突
            'video_quality': 23,             # 设置合理的质量参数（CRF=23）
            'video_bitrate': '2000k',        # 设置视频码率，避免CUDA编码问题
        }
        
<<<<<<< Updated upstream
=======
        # 🔧 统一配置：修复后的调速系统作为底层逻辑
        config.update({
            # 视频处理参数
            'sharpen_level': sharpen_level,
            'frame_extract_rate': frame_extract_rate,
            'video_speed_rate': video_speed_rate,
            
            # 🎯 核心调速配置 - 统一应用到所有模式
            'voice_autorate': voice_autorate,
            'video_autorate': video_autorate,
            'voice_rate': '+20%',                    # 🔥 统一使用1.2倍速配音
            'audio_rate_param': audio_rate,
            'video_rate_param': video_rate,
            
            # 🔧 修复后的调速系统配置
            'use_fixed_speed_system': True,          # 🔥 启用修复后的调速系统
            'enable_100ms_intervals': True,          # 🔥 启用100ms语句间隔
            'auto_fix_tts_paths': True,              # 🔥 启用TTS路径自动修复
            'smart_video_speed_adjustment': True,    # 🔥 启用智能视频调速
            'enhanced_background_audio': True,       # 🔥 启用增强背景音处理
            
            # 音频处理配置
            'voice_silence': 0 if has_subtitle_file else voice_silence,  # 字幕模式禁用间隔，由100ms系统接管
            'min_silence_duration_ms': 0 if has_subtitle_file else voice_silence,
            'speech_pad_ms': 0 if has_subtitle_file else voice_silence,
                'tts_style': 'calm',
                'remove_silence': False,
                'auto_align': True,
            
            # 智能调速系统配置
            'use_smart_speed_adjustment': True,      # 🔥 总是启用智能调速
            'fill_empty_segments_with_background': True,
            'dynamic_video_segment_adjustment': True,
            'disable_voice_interval': has_subtitle_file,  # 字幕模式禁用传统间隔
            'smart_speed_enabled': True,
            'empty_segment_handling': 'background',
            'voice_interval_disabled': has_subtitle_file,
            
            # 🎯 模式特定配置
            'processing_mode': 'subtitle_enhanced' if has_subtitle_file else 'recognition_enhanced',
            'enable_sentence_intervals': True,       # 🔥 启用100ms语句间隔功能
            'interval_duration_ms': 100,             # 🔥 固定100ms间隔
            })
        
>>>>>>> Stashed changes
        if has_subtitle_file:
            # 有字幕文件：按字幕分段模式
            try:
                # 验证字幕文件
                with open(subtitle_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    
                # 统计段落数
                if subtitle_path.lower().endswith('.srt'):
                    segments = len([line for line in content.split('\n') if '-->' in line])
                else:
                    segments = content.count('\n\n') + 1  # 粗略估计
                
                self.progress_updated.emit(f"📝 检测到字幕文件: {os.path.basename(subtitle_path)}")
                self.progress_updated.emit(f"📊 字幕包含 {segments} 个分段，将严格按字幕时间轴处理")
                
                # 检查UVR5模型是否存在
                uvr5_model_path = os.path.join(os.path.dirname(__file__), '../uvr5_weights/modelparams/2band_44100_lofi.json')
                has_uvr5 = os.path.exists(uvr5_model_path)
                
                # 字幕模式配置
                config.update({
                    'subtitle_file': subtitle_path,      # 字幕文件路径
                    'subtitles': content,                # 字幕内容
                    'subtitle_type': 1,                  # 使用外部字幕文件
                    'is_separate': has_uvr5,             # 只有UVR5可用时才启用分离
                    'recogn_type': -1,                   # 跳过语音识别，直接使用字幕
                    'source_mp4': video_path,            # 源视频文件
                    'app_mode': 'subtitle_based',        # 基于字幕的处理模式
                    'use_external_srt': True,            # 明确标记使用外部字幕
                    'skip_recognition': True             # 跳过识别阶段
                })
                
                if has_uvr5:
                    self.progress_updated.emit("🎯 配置为字幕分段模式：跳过识别，启用音视频分离，严格按字幕时间轴同步")
                else:
                    self.progress_updated.emit("🎯 配置为字幕分段模式：跳过识别，UVR5模型缺失将使用简化分离")
                    self.progress_updated.emit("💡 提示：安装UVR5模型可获得更好的音视频分离效果")
                
            except Exception as e:
                self.progress_updated.emit(f"⚠️ 字幕文件读取失败: {str(e)}，将切换到语音识别模式")
                has_subtitle_file = False
        
        if not has_subtitle_file:
            # 无字幕文件：语音识别模式，根据气口模式优化断句设置
            if preserve_breath:
                # 有气口模式：保留自然停顿，断句更自然
                voice_silence_threshold = 0.8   # 静音阈值相对宽松
                min_sentence_length = 2.0       # 最小句子长度稍长，避免过短断句
                max_sentence_length = 20.0      # 最大句子长度稍长，保持完整性
                sentence_split_threshold = 3.0  # 强制断句阈值更宽松
                natural_pause_detection = True  # 启用自然停顿检测
                self.progress_updated.emit("🫁 有气口识别模式：宽松断句(0.8s)，保持自然停顿，句长2-20秒")
            else:
                # 无气口模式：快速断句，更紧凑
                voice_silence_threshold = 0.5   # 静音阈值更严格
                min_sentence_length = 1.0       # 最小句子长度更短，快速断句
                max_sentence_length = 12.0      # 最大句子长度更短，保持紧凑
                sentence_split_threshold = 1.5  # 强制断句阈值更严格
                natural_pause_detection = False # 关闭自然停顿检测，快速处理
                self.progress_updated.emit("🎵 无气口识别模式：快速断句(0.5s)，紧凑连接，句长1-12秒")
            
            config.update({
                'subtitle_file': '',                 # 无字幕文件
                'subtitles': '',                     # 无内联字幕
                'subtitle_type': 0,                  # 不使用外部字幕
                'is_separate': False,                # 常规处理模式
                'recogn_type': self._get_recognition_type(),  # 使用选择的识别类型
                'source_mp4': video_path,            # 源视频文件
                'use_external_srt': False,           # 不使用外部字幕
                'skip_recognition': False,           # 进行语音识别
                # 根据气口模式优化的断句设置
                'voice_silence_threshold': voice_silence_threshold,
                'min_sentence_length': min_sentence_length,
                'max_sentence_length': max_sentence_length,
                'sentence_split_threshold': sentence_split_threshold,
                'natural_pause_detection': natural_pause_detection,
                'adaptive_sentence_length': True    # 自适应句子长度
            })
            
            self.progress_updated.emit("🎤 配置为语音识别模式：将进行智能断句识别")
        
        return config
    
    def _detect_subtitle_language(self, content: str) -> str:
        """简单的字幕语言检测"""
        try:
            # 统计中文字符
            chinese_chars = len([c for c in content if '\u4e00' <= c <= '\u9fff'])
            # 统计英文字符  
            english_chars = len([c for c in content if c.isalpha() and ord(c) < 128])
            # 统计日文字符
            japanese_chars = len([c for c in content if '\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff'])
            
            total_chars = chinese_chars + english_chars + japanese_chars
            
            if total_chars == 0:
                return None
                
            # 计算比例
            chinese_ratio = chinese_chars / total_chars
            english_ratio = english_chars / total_chars
            japanese_ratio = japanese_chars / total_chars
            
            # 判断主要语言
            if chinese_ratio > 0.3:
                return "中文简"
            elif english_ratio > 0.5:
                return "英语"
            elif japanese_ratio > 0.3:
                return "日语"
            else:
                return None
                
        except Exception:
            return None
    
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


class EnhancedMainWindow(QMainWindow):
    """增强版主窗口 - 整合到sp.py中"""
    
    def __init__(self):
        super().__init__()
        self.processing_thread: Optional[MultiTaskProcessingThread] = None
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
            window_width = min(1300, int(screen_width * 0.65))
            window_height = min(950, int(screen_height * 0.85))
        elif screen_width >= 1366:  # 标准分辨率
            window_width = min(1150, int(screen_width * 0.75))
            window_height = min(850, int(screen_height * 0.85))
        else:  # 小屏幕
            window_width = min(1000, int(screen_width * 0.85))
            window_height = min(750, int(screen_height * 0.9))
        
        # 设置最小尺寸确保界面不会太小
        min_width = max(1000, int(screen_width * 0.65))
        min_height = max(700, int(screen_height * 0.7))
        self.setMinimumSize(min_width, min_height)
        self.resize(window_width, window_height)
        
        # 居中显示
        self.move((screen_width - window_width) // 2, (screen_height - window_height) // 2)
        
        # 设置拖拽支持
        self.setAcceptDrops(True)
        
        # 确保模型管理器已初始化
        if not hasattr(self, 'model_manager'):
            self.model_manager = ModelManager()
        
        # 创建主界面
        main_panel = self.create_unified_panel()
        self.setCentralWidget(main_panel)
        
        # 重要：先初始化所有组合框的选项，再设置连接
        self.init_all_comboboxes()
        
        # 初始化CUDA检测（如果还没有）
        if not hasattr(self, 'cuda_checkbox'):
            self.cuda_checkbox = QCheckBox()
            self.cuda_checkbox.setChecked(False)
        
        # 检测cuBLAS问题并给出用户友好的解决方案
        self.check_and_warn_cublas()
        
        # 初始化设置
        self.update_settings_summary()
        self.update_model_info()
        
        print("✅ 增强版主界面初始化完成")
    
    def check_and_warn_cublas(self):
        """检测cuBLAS问题并给出用户友好的解决方案"""
        try:
            import torch
            
            # 如果CUDA不可用，直接返回
            if not torch.cuda.is_available():
                return
            
            # 测试cuBLAS库
            if not self.check_cublas_availability():
                self.show_cublas_solution_dialog()
                
        except Exception:
            # 检测失败时静默处理
            pass
    
    def show_cublas_solution_dialog(self):
        """显示cuBLAS问题解决方案对话框"""
        msg = QMessageBox(self)
        msg.setWindowTitle("CUDA加速配置提示")
        msg.setIcon(QMessageBox.Icon.Information)
        
        text = """
🔧 检测到CUDA配置问题

VideoTrans检测到您的系统支持CUDA，但缺少cuBLAS库，这会导致GPU加速失败。

🎯 推荐解决方案：

1️⃣ 自动CPU模式（推荐）
   • 程序会自动使用CPU处理
   • 速度较慢但稳定可靠
   • 无需任何配置

2️⃣ 手动安装cuBLAS
   • 下载CUDA Toolkit完整版
   • 包含所有必要的库文件
   • 需要额外的存储空间

💡 您可以：
   • 点击"继续"使用CPU模式（推荐）
   • 点击"取消"稍后手动配置CUDA

程序会自动处理CUDA错误并切换到CPU模式。
        """
        
        msg.setText(text)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
        msg.button(QMessageBox.StandardButton.Ok).setText("继续使用CPU模式")
        msg.button(QMessageBox.StandardButton.Cancel).setText("取消")
        
        reply = msg.exec()
        
        if reply == QMessageBox.StandardButton.Ok:
            # 禁用CUDA选项
            if hasattr(self, 'cuda_checkbox'):
                self.cuda_checkbox.setChecked(False)
                self.cuda_checkbox.setEnabled(False)
            
            self.log("💡 用户选择使用CPU模式处理")
            self.log("🔄 CUDA选项已禁用，将使用稳定的CPU处理")
        else:
            self.log("⚠️ 检测到cuBLAS问题，建议使用CPU模式")
            # 仍然允许用户尝试CUDA，但在处理时会自动fallback
    
    def create_unified_panel(self) -> QWidget:
        """创建带滚动条的统一面板布局"""
        from PySide6.QtWidgets import QScrollArea
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # 创建实际的内容面板
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                background-color: transparent;
                color: #ffffff;
                font-size: 13px;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QComboBox {
                background-color: #404040;
                color: white;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 6px;
                font-size: 13px;
                min-height: 20px;
            }
            QComboBox:hover {
                border-color: #4CAF50;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left: 1px solid #666666;
            }
            QComboBox::down-arrow {
                image: none;
                border-style: solid;
                border-width: 4px 4px 0 4px;
                border-color: #ffffff transparent transparent transparent;
            }
            QComboBox QAbstractItemView {
                background-color: #404040;
                color: white;
                selection-background-color: #4CAF50;
            }
            QCheckBox {
                color: white;
                font-size: 13px;
                spacing: 8px;
            }
            QRadioButton {
                color: white;
                font-size: 13px;
                spacing: 8px;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #666666;
                border-radius: 6px;
                margin: 10px 0px;
                padding-top: 15px;
                font-size: 14px;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
                color: #4CAF50;
                font-weight: bold;
            }
            QProgressBar {
                border: 1px solid #666666;
                border-radius: 4px;
                text-align: center;
                font-weight: bold;
                font-size: 13px;
                color: white;
                background-color: #404040;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
            QTextEdit {
                background-color: #2b2b2b;
                color: #ffffff;
                border: 1px solid #666666;
                border-radius: 4px;
                padding: 8px;
                font-family: 'Consolas', 'Monaco', monospace;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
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
        
        # 单文件模式布局 - 改为两列显示
        self.single_file_widget = QWidget()
        single_main_layout = QVBoxLayout(self.single_file_widget)
        single_main_layout.setContentsMargins(5, 5, 5, 5)
        single_main_layout.setSpacing(8)
        
        # 创建两列布局
        files_grid = QGridLayout()
        files_grid.setHorizontalSpacing(20)
        files_grid.setVerticalSpacing(10)
        
        # 左列 - 视频文件选择
        video_group = QGroupBox("📹 视频文件 (必选)")
        video_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #4CAF50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        video_group_layout = QVBoxLayout(video_group)
        
        self.video_label = QLabel("未选择视频文件")
        self.video_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.video_label.setWordWrap(True)
        self.select_video_btn = QPushButton("📁 选择视频文件")
        self.select_video_btn.clicked.connect(self.select_video)
        self.select_video_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        video_group_layout.addWidget(self.video_label)
        video_group_layout.addWidget(self.select_video_btn)
        
        # 右列 - 字幕文件选择
        subtitle_group = QGroupBox("📝 字幕文件 (可选)")
        subtitle_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #FFA726;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #FFA726;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        subtitle_group_layout = QVBoxLayout(subtitle_group)
        
        self.subtitle_label = QLabel("可选择字幕文件用于精确分段处理")
        self.subtitle_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.subtitle_label.setWordWrap(True)
        
        # 字幕按钮布局
        subtitle_btn_layout = QHBoxLayout()
        self.select_subtitle_btn = QPushButton("📄 选择字幕")
        self.select_subtitle_btn.clicked.connect(self.select_subtitle)
        self.select_subtitle_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFA726;
                padding: 8px 12px;
                margin: 2px;
            }
        """)
        
        self.clear_subtitle_btn = QPushButton("🗑️ 清除")
        self.clear_subtitle_btn.clicked.connect(self.clear_subtitle)
        self.clear_subtitle_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                padding: 8px 12px;
                margin: 2px;
            }
        """)
        
        subtitle_btn_layout.addWidget(self.select_subtitle_btn)
        subtitle_btn_layout.addWidget(self.clear_subtitle_btn)
        
        subtitle_group_layout.addWidget(self.subtitle_label)
        subtitle_group_layout.addLayout(subtitle_btn_layout)
        
        # 添加到网格布局
        files_grid.addWidget(video_group, 0, 0)
        files_grid.addWidget(subtitle_group, 0, 1)
        
        single_main_layout.addLayout(files_grid)
        
        # 字幕说明
        subtitle_info = QLabel("💡 提示: 字幕文件可实现按时间轴精确分段处理，获得更好的音画同步效果。支持格式：.srt, .ass, .vtt")
        subtitle_info.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic; padding: 5px;")
        subtitle_info.setWordWrap(True)
        single_main_layout.addWidget(subtitle_info)
        
        file_layout.addWidget(self.single_file_widget)
        
        # 批量处理模式布局 - 优化布局
        self.batch_file_widget = QWidget()
        batch_main_layout = QVBoxLayout(self.batch_file_widget)
        batch_main_layout.setContentsMargins(5, 5, 5, 5)
        batch_main_layout.setSpacing(8)
        
        # 文件夹选择组
        folder_group = QGroupBox("📁 批量处理源文件夹")
        folder_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #2196F3;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #2196F3;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        folder_group_layout = QVBoxLayout(folder_group)
        
        self.folder_label = QLabel("未选择源文件夹")
        self.folder_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.folder_label.setWordWrap(True)
        
        self.select_folder_btn = QPushButton("📂 选择源文件夹")
        self.select_folder_btn.clicked.connect(self.select_folder)
        self.select_folder_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        folder_group_layout.addWidget(self.folder_label)
        folder_group_layout.addWidget(self.select_folder_btn)
        
        batch_main_layout.addWidget(folder_group)
        
        # 要求说明和任务统计 - 两列布局
        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(15)
        info_grid.setVerticalSpacing(10)
        
        # 左列 - 处理要求
        requirements_group = QGroupBox("📋 批量处理要求")
        requirements_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #FF9800;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #FF9800;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        requirements_layout = QVBoxLayout(requirements_group)
        
        batch_info = QLabel("• 视频和字幕文件名必须相同\n"
                           "  例如：video1.mp4 + video1.srt\n"
                           "• 每个名称最多2个文件\n"
                           "• 支持格式：\n"
                           "  视频：.mp4/.avi/.mov/.mkv\n"
                           "  字幕：.srt/.ass/.vtt")
        batch_info.setStyleSheet("color: #ffffff; font-size: 11px; background-color: transparent; padding: 5px;")
        batch_info.setWordWrap(True)
        requirements_layout.addWidget(batch_info)
        
        # 右列 - 任务统计
        status_group = QGroupBox("📊 任务统计")
        status_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                margin: 5px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #4CAF50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        status_layout = QVBoxLayout(status_group)
        
        self.task_list_label = QLabel("检测到的任务: 0 个\n\n请选择源文件夹后\n系统将自动扫描并\n显示可处理的任务")
        self.task_list_label.setStyleSheet("color: #ffffff; font-size: 11px; background-color: transparent; padding: 5px;")
        self.task_list_label.setWordWrap(True)
        status_layout.addWidget(self.task_list_label)
        
        # 添加到网格
        info_grid.addWidget(requirements_group, 0, 0)
        info_grid.addWidget(status_group, 0, 1)
        
        batch_main_layout.addLayout(info_grid)
        
        self.batch_file_widget.setVisible(False)
        file_layout.addWidget(self.batch_file_widget)
        
        # 输出目录选择 - 统一样式
        output_group = QGroupBox("📂 输出目录设置")
        output_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #9C27B0;
                border-radius: 6px;
                margin: 10px 0px;
                padding-top: 15px;
                font-size: 13px;
                color: #9C27B0;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 6px 0 6px;
            }
        """)
        output_group_layout = QVBoxLayout(output_group)
        
        self.output_label = QLabel("未选择输出目录（处理完成的文件将保存到此目录）")
        self.output_label.setStyleSheet("color: #ffffff; font-size: 13px; background-color: transparent; padding: 5px;")
        self.output_label.setWordWrap(True)
        
        self.select_output_btn = QPushButton("📁 选择输出目录")
        self.select_output_btn.clicked.connect(self.select_output_dir)
        self.select_output_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                padding: 8px 16px;
                margin: 5px 0px;
            }
        """)
        
        output_group_layout.addWidget(self.output_label)
        output_group_layout.addWidget(self.select_output_btn)
        
        file_layout.addWidget(output_group)
        
        layout.addWidget(file_group)
        
        # 2. 模型配置区域
        model_group = QGroupBox("⚙️ 智能模型配置")
        model_layout = QGridLayout(model_group)
        model_layout.setSpacing(6)
        model_layout.setContentsMargins(10, 10, 10, 10)
        
        # 语言设置
        model_layout.addWidget(QLabel("🌐 源语言:"), 0, 0)
        self.source_lang_combo = QComboBox()
        # 选项将在 init_all_comboboxes 中添加
        model_layout.addWidget(self.source_lang_combo, 0, 1)
        
        model_layout.addWidget(QLabel("🎯 目标语言:"), 0, 2)
        self.target_lang_combo = QComboBox()
        # 选项将在 init_all_comboboxes 中添加
        model_layout.addWidget(self.target_lang_combo, 0, 3)
        
        # 识别模型
        model_layout.addWidget(QLabel("🎙️ 识别模型:"), 1, 0)
        self.recognition_combo = QComboBox()
        # 选项将在 init_all_comboboxes 中添加
        model_layout.addWidget(self.recognition_combo, 1, 1)
        
        model_layout.addWidget(QLabel("📏 识别精度:"), 1, 2)
        self.recognition_submodel_combo = QComboBox()
        model_layout.addWidget(self.recognition_submodel_combo, 1, 3)
        
        # 翻译模型
        model_layout.addWidget(QLabel("🌐 翻译模型:"), 2, 0)
        self.translation_combo = QComboBox()
        # 选项将在 init_all_comboboxes 中添加
        model_layout.addWidget(self.translation_combo, 2, 1)
        
        # 配音模型
        model_layout.addWidget(QLabel("🔊 配音模型:"), 2, 2)
        self.tts_combo = QComboBox()
        # 选项将在 init_all_comboboxes 中添加
        model_layout.addWidget(self.tts_combo, 2, 3)
        
        # 配音角色
        model_layout.addWidget(QLabel("🎭 配音角色:"), 3, 0)
        self.voice_combo = QComboBox()
        model_layout.addWidget(self.voice_combo, 3, 1)
        
        # 试听按钮
        self.test_voice_btn = QPushButton("🔊 试听")
        self.test_voice_btn.clicked.connect(self.test_voice)
        model_layout.addWidget(self.test_voice_btn, 3, 2)
        
        layout.addWidget(model_group)
        
        # 3. 简化的气口模式选择
        breath_group = QGroupBox("🫁 智能配音模式")
        breath_layout = QVBoxLayout(breath_group)
        
        # 模式选择
        breath_mode_layout = QHBoxLayout()
        self.breath_group = QButtonGroup()
        
        self.breath_with_radio = QRadioButton("🫁 有气口 - 保留自然停顿和呼吸声")
        self.breath_with_radio.setChecked(True)
        self.breath_with_radio.setToolTip("适合教学、演讲等正式内容，保留自然的语音节奏")
        
        self.breath_without_radio = QRadioButton("🎵 无气口 - 连续流畅配音")
        self.breath_without_radio.setToolTip("适合快节奏、娱乐内容，连续流畅的配音效果")
        
        self.breath_group.addButton(self.breath_with_radio)
        self.breath_group.addButton(self.breath_without_radio)
        
        breath_mode_layout.addWidget(self.breath_with_radio)
        breath_mode_layout.addWidget(self.breath_without_radio)
        breath_layout.addLayout(breath_mode_layout)
        
        # 说明标签
        breath_info = QLabel("💡 智能调速和AI音画对齐已内置，无需手动配置")
        breath_info.setStyleSheet("color: #81C784; font-size: 12px; background-color: transparent; font-style: italic;")
        breath_layout.addWidget(breath_info)
        
        layout.addWidget(breath_group)
        
        # 4. 其他设置
        other_group = QGroupBox("🔧 其他设置")
        other_layout = QHBoxLayout(other_group)
        other_layout.setContentsMargins(8, 8, 8, 8)
        
        self.only_video_checkbox = QCheckBox("仅保存视频文件")
        self.only_video_checkbox.setToolTip("只输出视频文件，不保存字幕和音频文件")
        
        self.clear_cache_checkbox = QCheckBox("处理完成后清理缓存")
        self.clear_cache_checkbox.setChecked(True)
        self.clear_cache_checkbox.setToolTip("自动清理临时文件，节省磁盘空间")
        
        other_layout.addWidget(self.only_video_checkbox)
        other_layout.addWidget(self.clear_cache_checkbox)
        other_layout.addStretch()
        
        layout.addWidget(other_group)
        
        # 5. 设置摘要和操作按钮
        summary_group = QGroupBox("📋 当前设置摘要")
        summary_layout = QVBoxLayout(summary_group)
        
        self.settings_summary = QLabel("请选择文件和配置参数")
        self.settings_summary.setStyleSheet("color: #BBBBBB; font-size: 12px; background-color: transparent;")
        self.settings_summary.setWordWrap(True)
        summary_layout.addWidget(self.settings_summary)
        
        layout.addWidget(summary_group)
        
        # 6. CUDA加速设置
        cuda_group = QGroupBox("⚡ GPU加速设置")
        cuda_layout = QVBoxLayout(cuda_group)
        cuda_layout.setContentsMargins(10, 10, 10, 10)
        cuda_layout.setSpacing(8)
        
        # CUDA选项
        cuda_option_layout = QHBoxLayout()
        self.cuda_checkbox = QCheckBox("启用CUDA GPU加速")
        self.cuda_checkbox.setStyleSheet("""
            QCheckBox {
                color: #ffffff;
                font-size: 14px;
                spacing: 8px;
                font-weight: bold;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #FFA726;
                border-radius: 4px;
                background-color: #404040;
            }
            QCheckBox::indicator:checked {
                background-color: #FFA726;
                border: 2px solid #FFA726;
            }
            QCheckBox::indicator:hover {
                border-color: #FFB74D;
            }
        """)
        
        # 检测CUDA可用性
        cuda_available, cuda_info_text, needs_gpu_pytorch = self.detect_cuda()
        self.cuda_checkbox.setChecked(cuda_available)
        self.cuda_checkbox.setEnabled(cuda_available)
        self.cuda_checkbox.toggled.connect(self.on_cuda_changed)
        
        # 如果需要安装GPU版PyTorch，显示安装按钮
        self.show_install_button = needs_gpu_pytorch
        
        cuda_option_layout.addWidget(self.cuda_checkbox)
        cuda_option_layout.addStretch()
        cuda_layout.addLayout(cuda_option_layout)
        
        # CUDA状态信息
        self.cuda_status_label = QLabel(cuda_info_text)
        self.cuda_status_label.setStyleSheet("color: #81C784; font-size: 11px; background-color: transparent; font-style: italic; padding: 5px;")
        self.cuda_status_label.setWordWrap(True)
        cuda_layout.addWidget(self.cuda_status_label)
        
        # 一键安装按钮（根据检测结果显示）
        self.install_pytorch_btn = QPushButton("🚀 一键安装GPU版PyTorch")
        self.install_pytorch_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
            QPushButton:pressed {
                background-color: #E65100;
            }
            QPushButton:disabled {
                background-color: #BDBDBD;
                color: #757575;
            }
        """)
        self.install_pytorch_btn.clicked.connect(self.install_pytorch_gpu)
        self.install_pytorch_btn.setVisible(needs_gpu_pytorch)  # 根据检测结果显示
        cuda_layout.addWidget(self.install_pytorch_btn)
        
        layout.addWidget(cuda_group)
        
        # 7. 控制按钮
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("🚀 开始处理")
        self.start_btn.clicked.connect(self.start_processing)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #FF5722, stop: 1 #E64A19);
                font-size: 16px;
                font-weight: bold;
                padding: 15px 30px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #E64A19, stop: 1 #D84315);
            }
        """)
        
        self.stop_btn = QPushButton("⏹️ 停止处理")
        self.stop_btn.clicked.connect(self.stop_processing)
        self.stop_btn.setVisible(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #F44336, stop: 1 #D32F2F);
                font-size: 16px;
                font-weight: bold;
                padding: 15px 30px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                            stop: 0 #D32F2F, stop: 1 #B71C1C);
            }
        """)
        
        self.clear_btn = QPushButton("🗑️ 清理输出目录")
        self.clear_btn.clicked.connect(self.clear_output_directory)
        
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.stop_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.clear_btn)
        
        layout.addLayout(button_layout)
        
        # 8. 进度显示
        progress_group = QGroupBox("📊 处理进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setFormat("点击我打开输出文件夹")
        self.progress_bar.mousePressEvent = self.open_output_folder
        self.progress_bar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.progress_bar.setStyleSheet("""
            QProgressBar:hover {
                border-color: #4CAF50;
                background-color: #454545;
            }
        """)
        
        self.status_label = QLabel("等待开始处理...")
        self.status_label.setStyleSheet("color: #BBBBBB; font-size: 12px; background-color: transparent;")
        
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.status_label)
        
        layout.addWidget(progress_group)
        
        # 9. 日志区域
        log_group = QGroupBox("📝 处理日志")
        log_layout = QVBoxLayout(log_group)
        log_layout.setContentsMargins(8, 8, 8, 8)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)  # 减少高度
        self.log_text.setMinimumHeight(100)
        self.log_text.setReadOnly(True)
        
        log_layout.addWidget(self.log_text)
        layout.addWidget(log_group)
        
        # 设置面板的最小尺寸，允许自适应
        panel.setMinimumWidth(950)  # 最小宽度
        panel.setMinimumHeight(1200)  # 设置最小高度确保内容完整显示
        
        # 将内容面板添加到滚动区域
        scroll_area.setWidget(panel)
        
        # 为滚动区域设置样式
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #2b2b2b;
            }
            QScrollBar:vertical {
                background-color: #404040;
                width: 12px;
                border-radius: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #666666;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #777777;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            QScrollBar:horizontal {
                height: 0px;  /* 隐藏水平滚动条 */
            }
        """)
        
        return scroll_area
    
    def init_all_comboboxes(self):
        """初始化所有组合框的选项"""
        try:
            # 确保语言组合框有选项
            if self.source_lang_combo.count() == 0:
                self.source_lang_combo.addItems(["中文简", "英语", "日语", "韩语", "法语", "德语", "西班牙语", "意大利语", "俄语", "葡萄牙语", "阿拉伯语", "自动检测"])
                self.source_lang_combo.setCurrentText("中文简")
            else:
                self.source_lang_combo.setCurrentText("中文简")
            
            if self.target_lang_combo.count() == 0:
                self.target_lang_combo.addItems(["英语", "中文简", "日语", "韩语", "法语", "德语", "西班牙语", "意大利语", "俄语", "葡萄牙语", "阿拉伯语"])
                self.target_lang_combo.setCurrentText("英语")
            else:
                self.target_lang_combo.setCurrentText("英语")
            
            # 确保模型组合框有选项
            recognition_models = self.model_manager.get_available_models("recognition")
            if self.recognition_combo.count() == 0 and recognition_models:
                self.recognition_combo.addItems(recognition_models)
                self.recognition_combo.setCurrentText(recognition_models[0])
            
            translation_models = self.model_manager.get_available_models("translation")  
            if self.translation_combo.count() == 0 and translation_models:
                self.translation_combo.addItems(translation_models)
                self.translation_combo.setCurrentText(translation_models[0])
            
            tts_models = self.model_manager.get_available_models("tts")
            if self.tts_combo.count() == 0 and tts_models:
                self.tts_combo.addItems(tts_models)
                self.tts_combo.setCurrentText(tts_models[0])
            
            # 初始化识别子模型选项
            self.on_recognition_model_changed()
            
            # 初始化语音选项
            self.update_voice_options()
            
            # 连接信号（确保在选项初始化后连接）
            try:
                # 先断开可能存在的连接，避免重复连接
                self.source_lang_combo.currentTextChanged.disconnect()
                self.target_lang_combo.currentTextChanged.disconnect()
                self.recognition_combo.currentTextChanged.disconnect()
                self.translation_combo.currentTextChanged.disconnect()
                self.tts_combo.currentTextChanged.disconnect()
            except:
                pass  # 如果没有连接则忽略
            
            # 重新连接信号
            self.source_lang_combo.currentTextChanged.connect(self.on_source_language_changed)
            self.target_lang_combo.currentTextChanged.connect(self.on_target_language_changed)
            self.recognition_combo.currentTextChanged.connect(self.on_recognition_model_changed)
            self.translation_combo.currentTextChanged.connect(self.on_translation_model_changed)
            self.tts_combo.currentTextChanged.connect(self.on_tts_model_changed)
            
            print("✅ 所有组合框已初始化")
            print("📋 界面已优化：添加滚动条，支持任意分辨率")
            
            # 显示CUDA状态
            if hasattr(self, 'cuda_checkbox'):
                if self.cuda_checkbox.isEnabled():
                    print("⚡ CUDA GPU加速可用")
                else:
                    print("💻 仅CPU模式（CUDA不可用）")
                    
                # 如果需要显示安装按钮，给出提示
                if hasattr(self, 'install_pytorch_btn') and self.install_pytorch_btn.isVisible():
                    print("🚀 检测到可以安装GPU版PyTorch，请点击界面中的安装按钮")
            
        except Exception as e:
            print(f"❌ 初始化组合框失败: {e}")
    
    def detect_cuda(self):
        """检测CUDA可用性 - 增强版，包含cuBLAS检测"""
        try:
            import torch
            
            # 检查基本CUDA支持
            if not torch.cuda.is_available():
                has_gpu = self.check_nvidia_gpu()
                if has_gpu:
                    # 有GPU但PyTorch不支持CUDA - 需要安装GPU版本
                    return False, "❌ 检测到NVIDIA GPU，但PyTorch不支持CUDA\n💡 可能需要安装GPU版PyTorch", True
                else:
                    return False, "❌ 未检测到NVIDIA GPU或CUDA不可用", False
            
            # 检查CUDA设备
            device_count = torch.cuda.device_count()
            if device_count == 0:
                return False, "❌ 未检测到可用的CUDA设备", False
            
            # 检查cuBLAS库
            cublas_available = self.check_cublas_availability()
            if not cublas_available:
                return False, "⚠️ CUDA可用但缺少cuBLAS库\n💡 可以继续使用，但会自动切换到CPU模式", False
            
            # 收集GPU信息
            pytorch_version = torch.__version__
            total_memory = 0
            gpu_info = []
            
            for i in range(device_count):
                props = torch.cuda.get_device_properties(i)
                gpu_name = props.name
                gpu_memory = props.total_memory // (1024**3)
                total_memory += gpu_memory
                
                gpu_info.append(f"GPU {i}: {gpu_name} ({gpu_memory}GB)")
            
            # 检查内存是否足够（至少需要2GB）
            if total_memory < 2:
                return False, f"⚠️ GPU内存不足：检测到{total_memory}GB，建议至少2GB\n💡 可以继续使用，但会自动切换到CPU模式", False
            
            # 测试CUDA运行
            try:
                test_tensor = torch.cuda.FloatTensor([1.0])
                del test_tensor
                torch.cuda.empty_cache()
            except Exception as e:
                return False, f"❌ CUDA测试失败: {str(e)}\n💡 可以继续使用，但会自动切换到CPU模式", False
            
            # 构建状态信息
            status_text = f"✅ CUDA加速可用 (PyTorch {pytorch_version})\n"
            status_text += f"🔥 检测到 {device_count} 个GPU设备，总内存: {total_memory}GB\n"
            status_text += "\n".join([f"   • {info}" for info in gpu_info])
            status_text += f"\n💡 启用CUDA可显著提升Whisper识别速度"
            
            return True, status_text, False  # CUDA可用，不需要安装
            
        except ImportError:
            return False, "❌ PyTorch未安装，无法使用CUDA加速", False
        except Exception as e:
            return False, f"❌ CUDA检测失败: {str(e)}\n💡 可以继续使用，但会自动切换到CPU模式", False
    
    def check_cublas_availability(self) -> bool:
        """检查cuBLAS库是否可用"""
        try:
            import torch
            
            # 尝试创建一个简单的CUDA张量操作来测试cuBLAS
            if torch.cuda.is_available():
                device = torch.device('cuda:0')
                
                # 测试基本矩阵运算（需要cuBLAS）
                a = torch.randn(10, 10, device=device)
                b = torch.randn(10, 10, device=device)
                c = torch.matmul(a, b)  # 这个操作需要cuBLAS
                
                del a, b, c
                torch.cuda.empty_cache()
                return True
            
            return False
            
        except Exception as e:
            # 如果出现cuBLAS相关错误
            if "cublas" in str(e).lower():
                return False
            # 其他错误也认为cuBLAS不可用
            return False
    
    def get_cuda_fallback_message(self) -> str:
        """获取CUDA fallback提示信息"""
        return """
⚠️ CUDA GPU加速不可用，已自动切换到CPU模式

可能的原因：
• 缺少cuBLAS库 (cublas64_12.dll)
• GPU内存不足
• CUDA驱动版本不兼容

💡 解决方案：
1. 继续使用CPU模式（较慢但稳定）
2. 安装完整的CUDA工具包
3. 升级GPU驱动程序

📋 当前将使用CPU处理，请耐心等待...
"""
    
    def check_nvidia_gpu(self) -> bool:
        """检查系统是否有NVIDIA GPU"""
        try:
            import subprocess
            
            # 尝试运行nvidia-smi命令
            result = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader,nounits'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                return True
            
            # 如果nvidia-smi失败，尝试检查Windows设备管理器
            if sys.platform == 'win32':
                try:
                    result = subprocess.run(['wmic', 'path', 'win32_VideoController', 'get', 'name'], 
                                          capture_output=True, text=True, timeout=10)
                    if 'NVIDIA' in result.stdout:
                        return True
                except:
                    pass
            
            return False
            
        except Exception:
            return False
    
    def install_pytorch_gpu(self):
        """一键安装GPU版PyTorch"""
        try:
            reply = QMessageBox.question(
                self,
                "安装GPU版PyTorch",
                "即将安装GPU版PyTorch，这可能需要几分钟时间。\n\n"
                "安装完成后需要重启程序才能生效。\n\n"
                "是否继续？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
            
            # 禁用按钮，显示安装中状态
            self.install_pytorch_btn.setEnabled(False)
            self.install_pytorch_btn.setText("⏳ 安装中，请稍候...")
            
            # 创建安装线程
            self.pytorch_installer = PyTorchInstaller()
            self.pytorch_installer.progress_updated.connect(self.on_install_progress)
            self.pytorch_installer.installation_finished.connect(self.on_install_finished)
            self.pytorch_installer.start()
            
            self.log("🚀 开始安装GPU版PyTorch...")
            
        except Exception as e:
            self.log(f"❌ 启动安装失败: {e}")
            QMessageBox.critical(self, "安装错误", f"启动安装失败:\n{str(e)}")
    
    def on_install_progress(self, message: str):
        """安装进度更新"""
        self.log(message)
        
    def on_install_finished(self, success: bool, message: str):
        """安装完成回调"""
        self.install_pytorch_btn.setEnabled(True)
        
        if success:
            self.install_pytorch_btn.setText("✅ 安装成功")
            self.log("✅ GPU版PyTorch安装成功！")
            
            # 显示重启提示
            QMessageBox.information(
                self,
                "安装成功",
                "🎉 GPU版PyTorch安装成功！\n\n"
                "⚠️ 请重启VideoTrans程序以使CUDA加速生效。\n\n"
                "重启后您将看到CUDA选项变为可用状态。"
            )
            
            # 重新检测CUDA状态
            QTimer.singleShot(2000, self.refresh_cuda_status)
            
        else:
            self.install_pytorch_btn.setText("❌ 安装失败")
            self.log(f"❌ GPU版PyTorch安装失败: {message}")
            
            QMessageBox.critical(
                self,
                "安装失败", 
                f"安装失败:\n{message}\n\n"
                "建议手动安装:\n"
                "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118"
            )
            
            # 恢复按钮状态
            QTimer.singleShot(3000, lambda: self.install_pytorch_btn.setText("🚀 一键安装GPU版PyTorch"))
    
    def refresh_cuda_status(self):
        """刷新CUDA状态"""
        try:
            cuda_available, cuda_info_text, needs_gpu_pytorch = self.detect_cuda()
            
            # 更新状态标签
            self.cuda_status_label.setText(cuda_info_text)
            
            # 更新复选框状态
            self.cuda_checkbox.setEnabled(cuda_available)
            self.cuda_checkbox.setChecked(cuda_available)
            
            # 更新安装按钮显示
            self.install_pytorch_btn.setVisible(needs_gpu_pytorch)
            
            self.log("🔄 CUDA状态已刷新")
            
        except Exception as e:
            self.log(f"⚠️ 刷新CUDA状态失败: {e}")
    
    def on_cuda_changed(self, checked: bool):
        """CUDA选项改变时的处理"""
        if checked:
            self.log("⚡ 已启用CUDA GPU加速")
            # 重新检测CUDA状态
            cuda_available, cuda_info = self.detect_cuda()
            if not cuda_available:
                self.cuda_checkbox.setChecked(False)
                self.log(f"❌ CUDA启用失败: {cuda_info}")
                QMessageBox.warning(self, "CUDA警告", f"无法启用CUDA加速:\n\n{cuda_info}")
        else:
            self.log("🔄 已禁用CUDA GPU加速，将使用CPU处理")
        
        self.update_settings_summary()
    
    def optimize_cuda_settings(self) -> dict:
        """优化CUDA设置"""
        cuda_settings = {
            'use_cuda': False,
            'device': 'cpu',
            'compute_type': 'float32',
            'optimization_level': 'none'
        }
        
        if not self.cuda_checkbox.isChecked():
            return cuda_settings
        
        try:
            import torch
            
            if torch.cuda.is_available():
                cuda_settings['use_cuda'] = True
                cuda_settings['device'] = 'cuda'
                
                # 根据GPU内存优化设置
                gpu_memory = torch.cuda.get_device_properties(0).total_memory // (1024**3)
                
                if gpu_memory >= 8:
                    # 8GB+: 使用float16精度，最高优化
                    cuda_settings['compute_type'] = 'float16'
                    cuda_settings['optimization_level'] = 'high'
                    cuda_settings['batch_size'] = 16
                elif gpu_memory >= 4:
                    # 4-8GB: 使用float16精度，中等优化
                    cuda_settings['compute_type'] = 'float16'
                    cuda_settings['optimization_level'] = 'medium'
                    cuda_settings['batch_size'] = 8
                else:
                    # 2-4GB: 使用int8精度，基础优化
                    cuda_settings['compute_type'] = 'int8'
                    cuda_settings['optimization_level'] = 'low'
                    cuda_settings['batch_size'] = 4
                
                # 设置CUDA内存管理
                torch.cuda.empty_cache()
                if hasattr(torch.cuda, 'set_memory_fraction'):
                    torch.cuda.set_memory_fraction(0.8)  # 使用80%的GPU内存
                
                self.log(f"🔥 CUDA优化完成: {cuda_settings['compute_type']}精度, {cuda_settings['optimization_level']}级优化")
            
        except Exception as e:
            self.log(f"⚠️ CUDA优化失败: {e}")
            cuda_settings['use_cuda'] = False
            cuda_settings['device'] = 'cpu'
        
        return cuda_settings
    
    def validate_cuda_environment(self) -> dict:
        """验证CUDA环境的完整性"""
        try:
            import torch
            
            # 基础CUDA检查
            if not torch.cuda.is_available():
                return {
                    'valid': False,
                    'error': 'PyTorch检测不到CUDA支持',
                    'info': ''
                }
            
            # GPU设备检查
            device_count = torch.cuda.device_count()
            if device_count == 0:
                return {
                    'valid': False,
                    'error': '未检测到可用的GPU设备',
                    'info': ''
                }
            
            # 内存检查
            total_memory = 0
            gpu_details = []
            
            for i in range(device_count):
                props = torch.cuda.get_device_properties(i)
                gpu_memory = props.total_memory // (1024**3)
                total_memory += gpu_memory
                
                # 检查每个GPU的可用内存
                torch.cuda.set_device(i)
                free_memory = torch.cuda.get_device_properties(i).total_memory - torch.cuda.memory_allocated(i)
                free_gb = free_memory // (1024**3)
                
                gpu_details.append(f"GPU {i}: {props.name} (总计{gpu_memory}GB, 可用{free_gb}GB)")
                
                if free_gb < 1:
                    return {
                        'valid': False,
                        'error': f'GPU {i} 可用内存不足（{free_gb}GB），建议至少1GB',
                        'info': ''
                    }
            
            # CUDA功能测试
            try:
                # 测试基本运算
                device = torch.device('cuda:0')
                test_tensor = torch.randn(100, 100, device=device)
                result = torch.matmul(test_tensor, test_tensor.T)
                
                # 测试内存管理
                del test_tensor, result
                torch.cuda.empty_cache()
                
                # 测试多精度支持
                supports_fp16 = torch.cuda.is_available() and torch.cuda.get_device_capability()[0] >= 7
                supports_bf16 = hasattr(torch.cuda, 'is_bf16_supported') and torch.cuda.is_bf16_supported()
                
            except Exception as e:
                return {
                    'valid': False,
                    'error': f'CUDA功能测试失败: {str(e)}',
                    'info': ''
                }
            
            # 检查CUDA版本兼容性
            cuda_version = torch.version.cuda
            pytorch_version = torch.__version__
            
            info_text = f"PyTorch {pytorch_version}, CUDA {cuda_version}\n"
            info_text += f"检测到 {device_count} 个GPU，总内存 {total_memory}GB\n"
            info_text += "\n".join(gpu_details)
            
            if supports_fp16:
                info_text += "\n✅ 支持FP16精度加速"
            if supports_bf16:
                info_text += "\n✅ 支持BF16精度加速"
            
            return {
                'valid': True,
                'error': '',
                'info': info_text
            }
            
        except ImportError:
            return {
                'valid': False,
                'error': 'PyTorch未正确安装',
                'info': ''
            }
        except Exception as e:
            return {
                'valid': False,
                'error': f'CUDA环境检查失败: {str(e)}',
                'info': ''
            }
    
    def start_cuda_monitoring(self):
        """启动CUDA内存监控"""
        try:
            self.cuda_monitor_timer = QTimer()
            self.cuda_monitor_timer.timeout.connect(self.check_cuda_memory)
            self.cuda_monitor_timer.start(5000)  # 每5秒检查一次
            self.log("🔍 已启动CUDA内存监控")
        except Exception as e:
            self.log(f"⚠️ CUDA监控启动失败: {e}")
    
    def check_cuda_memory(self):
        """检查CUDA内存使用情况"""
        try:
            import torch
            
            if torch.cuda.is_available() and hasattr(self, 'cuda_checkbox') and self.cuda_checkbox.isChecked():
                device_count = torch.cuda.device_count()
                memory_info = []
                
                for i in range(device_count):
                    torch.cuda.set_device(i)
                    allocated = torch.cuda.memory_allocated(i) // (1024**2)  # MB
                    cached = torch.cuda.memory_reserved(i) // (1024**2)  # MB
                    total = torch.cuda.get_device_properties(i).total_memory // (1024**2)  # MB
                    
                    usage_percent = (allocated / total) * 100
                    memory_info.append(f"GPU{i}: {allocated}MB/{total}MB ({usage_percent:.1f}%)")
                
                if memory_info:
                    self.status_label.setText(f"💻 CUDA内存: {' | '.join(memory_info)}")
                
                # 如果内存使用超过90%，发出警告
                for i in range(device_count):
                    torch.cuda.set_device(i)
                    allocated = torch.cuda.memory_allocated(i)
                    total = torch.cuda.get_device_properties(i).total_memory
                    if (allocated / total) > 0.9:
                        self.log(f"⚠️ GPU {i} 内存使用率超过90%，可能影响性能")
                        
        except Exception as e:
            # 静默处理监控错误，避免干扰主程序
            pass
    
    def stop_cuda_monitoring(self):
        """停止CUDA内存监控"""
        try:
            if hasattr(self, 'cuda_monitor_timer') and self.cuda_monitor_timer.isActive():
                self.cuda_monitor_timer.stop()
                self.log("⏹️ 已停止CUDA内存监控")
        except Exception:
            pass
    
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
            filename = os.path.basename(file_path)
            self.video_label.setText(f"已选择: {filename}")
            self.log(f"选择视频: {filename}")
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
            self.subtitle_label.setText(f"已选择: {filename}")
            self.log(f"选择字幕: {filename}")
        
    def clear_subtitle(self):
        """清除字幕文件选择"""
        self.current_subtitle_path = None
        self.subtitle_label.setText("可选择字幕文件用于精确分段处理")
        self.log("清除字幕文件选择")
    
    def select_folder(self):
        """选择文件夹进行批量处理"""
        folder_path = QFileDialog.getExistingDirectory(
            self, 
            "选择包含视频和字幕文件的文件夹"
        )
        
        if folder_path:
            self.current_folder_path = folder_path
            folder_name = os.path.basename(folder_path)
            self.folder_label.setText(f"已选择: {folder_name}")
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
            if valid_tasks > 0:
                self.task_list_label.setText(f"检测到 {valid_tasks} 个有效任务\n\n准备就绪，可以开始\n批量处理")
            else:
                self.task_list_label.setText("未发现有效任务\n\n请检查文件夹内容\n或重新选择文件夹")
            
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
            self.task_list_label.setText("扫描失败\n\n请检查文件夹权限\n或重新选择文件夹")
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        
        if dir_path:
            self.current_output_dir = dir_path
            dir_name = os.path.basename(dir_path)
            self.output_label.setText(f"已选择: {dir_name}\n完整路径: {dir_path}")
            self.log(f"输出目录: {dir_path}")
            self.update_settings_summary()
    
    def open_output_folder(self, event):
        """点击进度条打开输出文件夹"""
        if self.current_output_dir and os.path.exists(self.current_output_dir):
            try:
                if sys.platform == "win32":
                    os.startfile(self.current_output_dir)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", self.current_output_dir])
                else:
                    subprocess.Popen(["xdg-open", self.current_output_dir])
                self.log("📂 已打开输出文件夹")
            except Exception as e:
                self.log(f"❌ 打开文件夹失败: {e}")
        else:
            QMessageBox.information(self, "提示", "请先设置输出目录")
    
    def get_real_model_name(self, display_name: str) -> str:
        """从显示名称提取真正的模型名称"""
        if " (" in display_name and ")" in display_name:
            return display_name.split(" (")[0]
        return display_name
    
    def update_settings_summary(self):
        """更新设置摘要"""
        mode_text = "单文件处理" if self.single_mode_radio.isChecked() else "批量处理"
        
        if self.single_mode_radio.isChecked():
            video_status = "✅ 已选择" if self.current_video_path else "❌ 未选择"
            subtitle_status = "✅ 已选择" if self.current_subtitle_path else "⚪ 可选"
        else:
            folder_status = "✅ 已选择" if self.current_folder_path else "❌ 未选择"
            tasks_count = len(self.batch_tasks) if hasattr(self, 'batch_tasks') else 0
        
        output_status = "✅ 已选择" if self.current_output_dir else "❌ 未选择"
        
        source_lang = self.source_lang_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        recognition_model = self.recognition_combo.currentText()
        
        breath_mode = "有气口" if self.breath_with_radio.isChecked() else "无气口"
        cuda_status = "⚡GPU加速" if hasattr(self, 'cuda_checkbox') and self.cuda_checkbox.isChecked() else "💻CPU处理"
        
        if self.single_mode_radio.isChecked():
            summary = f"📋 {mode_text}: 视频{video_status}, 字幕{subtitle_status}\n"
        else:
            summary = f"📋 {mode_text}: 文件夹{folder_status}, 任务数{tasks_count}个\n"
        
        summary += f"📂 输出{output_status} | 🌐 {source_lang}→{target_lang} | 🎙️ {recognition_model} | 🫁 {breath_mode} | {cuda_status}"
        
        self.settings_summary.setText(summary)
    
    def on_recognition_model_changed(self):
        """识别模型改变时的处理"""
        try:
            model_name = self.recognition_combo.currentText() if self.recognition_combo.currentText() else "Faster-Whisper(本地)"
            model_info = self.model_manager.get_model_info("recognition", model_name)
            models = model_info.get("models", ["tiny"])
            
            self.recognition_submodel_combo.clear()
            
            # 为每个模型添加描述信息
            for model in models:
                if model == "tiny":
                    display_name = f"{model} (最快，精度一般)"
                elif model == "base":
                    display_name = f"{model} (快速，精度较好)"
                elif model == "small":
                    display_name = f"{model} (平衡选择)"
                elif model == "medium":
                    display_name = f"{model} (精度高)"
                elif model == "large-v3":
                    display_name = f"{model} (精度最高)"
                elif model == "large-v3-turbo":
                    display_name = f"{model} (最快大模型)"
                else:
                    display_name = model
                
                self.recognition_submodel_combo.addItem(display_name)
            
            # 默认选择推荐的模型
            if "large-v3-turbo" in models:
                index = models.index("large-v3-turbo")
                self.recognition_submodel_combo.setCurrentIndex(index)
            elif "medium" in models:
                index = models.index("medium")
                self.recognition_submodel_combo.setCurrentIndex(index)
            else:
                # 至少选择第一个
                self.recognition_submodel_combo.setCurrentIndex(0)
            
            self.update_model_info()
            if hasattr(self, 'log'):
                self.log(f"选择识别模型: {model_name}")
                
        except Exception as e:
            print(f"识别模型切换失败: {e}")
            # 出错时设置默认选项
            self.recognition_submodel_combo.clear()
            self.recognition_submodel_combo.addItem("tiny (最快，精度一般)")
            self.recognition_submodel_combo.setCurrentIndex(0)
    
    def update_status(self, text: str):
        """更新状态显示"""
        self.status_label.setText(text)
        
        # 尝试从状态文本中提取进度百分比
        import re
        percentage_match = re.search(r'(\d+)%', text)
        if percentage_match:
            try:
                percentage = int(percentage_match.group(1))
                # 限制进度条值在0-100范围内，避免溢出
                percentage = max(0, min(100, percentage))
                self.progress_bar.setValue(percentage)
            except:
                pass
        
        # 自动滚动日志到底部
        if hasattr(self, 'log_text'):
            scrollbar = self.log_text.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
    
    def on_task_finished(self, task_name: str, success: bool, message: str):
        """单个任务完成回调"""
        if success:
            self.log(f"✅ 任务完成: {task_name}")
        else:
            self.log(f"❌ 任务失败: {task_name} - {message}")
    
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
        try:
            tts_model = self.tts_combo.currentText() if self.tts_combo.currentText() else "Edge-TTS(免费)"
            target_lang = self.target_lang_combo.currentText() if self.target_lang_combo.currentText() else "英语"
            
            self.voice_combo.clear()
            
            # 如果是Edge-TTS，根据目标语言显示对应角色
            if "Edge-TTS" in tts_model:
                model_info = self.model_manager.get_model_info("tts", tts_model)
                voices = model_info.get("voices", {})
                
                # 语言映射
                lang_map = {
                    "中文简": "中文",
                    "英语": "英语", 
                    "日语": "日语", 
                    "韩语": "韩语", 
                    "法语": "法语",
                    "德语": "德语", 
                    "西班牙语": "西班牙语", 
                    "意大利语": "意大利语",
                    "俄语": "俄语", 
                    "葡萄牙语": "葡萄牙语",
                    "阿拉伯语": "阿拉伯语"
                }
                
                mapped_lang = lang_map.get(target_lang, "英语")
                voice_list = voices.get(mapped_lang, [])
                
                if voice_list and len(voice_list) > 0:
                    self.voice_combo.addItems(voice_list)
                    self.voice_combo.setCurrentText(voice_list[0])
                else:
                    # 使用英语作为后备
                    english_voices = voices.get("英语", ["en-US-AriaNeural"])
                    self.voice_combo.addItems(english_voices)
                    self.voice_combo.setCurrentText(english_voices[0])
            else:
                # 其他TTS模型使用默认角色
                self.voice_combo.addItems(["默认角色"])
                self.voice_combo.setCurrentText("默认角色")
                
        except Exception as e:
            print(f"更新语音选项失败: {e}")
            # 出错时使用默认选项
            self.voice_combo.clear()
            self.voice_combo.addItems(["默认角色"])
            self.voice_combo.setCurrentText("默认角色")
    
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
            
            # 获取CUDA优化设置
            cuda_settings = self.optimize_cuda_settings()
            use_cuda = cuda_settings['use_cuda']
            
            self.log(f"🎙️ 识别模型: {recognition_model}")
            self.log(f"🎙️ 识别子模型显示: {recognition_submodel_display}")
            self.log(f"🎙️ 识别子模型实际: {recognition_submodel}")
            self.log(f"🌐 翻译模型: {translation_model}")
            self.log(f"🔊 配音模型: {tts_model}")
            self.log(f"🔊 配音角色: {voice_role}")
            self.log(f"🫁 气口模式: {'有气口 - 自然停顿' if preserve_breath else '无气口 - 连续流畅'}")
            self.log(f"📁 输出设置: {'仅视频' if only_video else '完整文件'}, 缓存{'清理' if clear_cache else '保留'}")
            self.log(f"⚡ GPU加速: {'启用 - ' + cuda_settings['compute_type'] + '精度' if use_cuda else '禁用 - 使用CPU'}")
            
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
                'clear_cache': clear_cache,
                'cuda_settings': cuda_settings  # 添加CUDA设置
            }
            
            self.log(f"⚙️ 新配置 - 气口模式: {'有气口' if preserve_breath else '无气口'}")
            self.log(f"⚙️ 智能调速: 已启用 (底层自动)")
            self.log(f"⚙️ AI对齐: 已启用 (按字幕分段)")
            self.log(f"⚙️ 仅保存视频: {only_video}")
            self.log(f"⚙️ 清理缓存: {clear_cache}")
            
            # 应用CUDA环境变量
            if use_cuda:
                os.environ['VIDEOTRANS_USE_CUDA'] = '1'
                os.environ['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'
                if 'batch_size' in cuda_settings:
                    os.environ['VIDEOTRANS_BATCH_SIZE'] = str(cuda_settings['batch_size'])
                self.log(f"⚡ 已设置CUDA环境变量")
            
            # CUDA环境验证
            if use_cuda:
                self.log("🔍 验证CUDA环境...")
                cuda_validation = self.validate_cuda_environment()
                if not cuda_validation['valid']:
                    self.log(f"❌ CUDA验证失败: {cuda_validation['error']}")
                    reply = QMessageBox.question(
                        self, 
                        "CUDA验证失败", 
                        f"CUDA环境验证失败：\n{cuda_validation['error']}\n\n是否继续使用CPU处理？",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        # 切换到CPU模式
                        self.cuda_checkbox.setChecked(False)
                        cuda_settings = self.optimize_cuda_settings()
                        settings['cuda_settings'] = cuda_settings
                        self.log("🔄 已切换到CPU处理模式")
                    else:
                        self.log("🚫 用户取消处理")
                        return
                else:
                    self.log(f"✅ CUDA环境验证成功: {cuda_validation['info']}")
            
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
            
            # 如果使用CUDA，启动内存监控
            if use_cuda:
                self.start_cuda_monitoring()
            
        except Exception as e:
            import traceback
            error_msg = f"开始处理时发生错误: {str(e)}\n\n详细错误:\n{traceback.format_exc()}"
            self.log(f"❌ {error_msg}")
            QMessageBox.critical(self, "处理错误", error_msg)
    
    def stop_processing(self):
        """停止处理"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.processing_thread.stop()
            self.log("正在停止处理...")
            
            # 停止CUDA监控
            self.stop_cuda_monitoring()
            
            # 等待线程结束
            QTimer.singleShot(3000, self.reset_ui)
    
    def reset_ui(self):
        """重置UI状态"""
        self.start_btn.setVisible(True)
        self.stop_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("点击我打开输出文件夹")
        
        # 停止CUDA监控
        self.stop_cuda_monitoring()
        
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
                filename = os.path.basename(file_path)
                self.video_label.setText(f"已选择: {filename}")
                self.log(f"拖拽选择: {filename}")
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


class StartWindow(QtWidgets.QWidget):
    def __init__(self):
        super(StartWindow, self).__init__()
        
        # 动态获取屏幕尺寸
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        self.screen_width = screen_geometry.width()
        self.screen_height = screen_geometry.height()
        
        # 动态设置启动窗口大小
        window_width = min(600, int(self.screen_width * 0.4))
        window_height = min(400, int(self.screen_height * 0.3))
        self.resize(window_width, window_height)
        
        # 设置窗口属性
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
       
        # 创建主布局
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Logo标签
        self.label = QtWidgets.QLabel(self)
        try:
            self.pixmap = QPixmap("./videotrans/styles/logo.png")
            if not self.pixmap.isNull():
                # 使用高质量缩放以提高清晰度
                scaled_pixmap = self.pixmap.scaled(
                    int(window_width * 0.9), int(window_height * 0.9),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.label.setPixmap(scaled_pixmap)
            else:
                # 如果图片加载失败，显示文字
                self.label.setText("VideoTrans")
                self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.label.setStyleSheet("""
                    QLabel {
                        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                    stop: 0 #667eea, stop: 1 #764ba2);
                        color: white;
                        font-size: 28px;
                        font-weight: bold;
                        border-radius: 12px;
                    }
                """)
        except Exception as e:
            print(f"Logo加载失败: {e}")
            # 创建渐变背景的文字标签
            self.label.setText("VideoTrans")
            self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.label.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                stop: 0 #667eea, stop: 1 #764ba2);
                    color: white;
                    font-size: 28px;
                    font-weight: bold;
                    border-radius: 12px;
                }
            """)
        
        self.label.setScaledContents(False)  # 改为False以保持图片质量
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.label)

        # 设置窗口图标
        try:
            # 优先尝试ICO格式
            icon_ico = QIcon("./videotrans/styles/icon.ico")
            if not icon_ico.isNull():
                self.setWindowIcon(icon_ico)
            else:
                # 如果ICO失败，尝试PNG格式
                icon_png = QIcon("./videotrans/styles/icon.png")
                if not icon_png.isNull():
                    self.setWindowIcon(icon_png)
        except Exception as e:
            print(f"图标加载失败: {e}")
        
        # 状态文字布局
        status_layout = QtWidgets.QVBoxLayout()
        status_layout.addStretch(1)
        
        text_layout = QtWidgets.QHBoxLayout()
        text_layout.addStretch(1)
        
        self.lab = QtWidgets.QLabel()
        self.lab.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: white;
                background-color: rgba(0, 0, 0, 120);
                padding: 10px 20px;
                border-radius: 20px;
                font-weight: bold;
            }
        """)
        self.lab.setText("加载中...")
        text_layout.addWidget(self.lab)
        text_layout.addStretch(1)
        
        status_layout.addLayout(text_layout)
        status_layout.addStretch(0)
        
        # 将状态布局添加到主布局
        main_layout.addLayout(status_layout)
        
        # 显示窗口并居中
        self.show()
        self.center()
        QTimer.singleShot(100, self.run)

    def run(self):
        # 创建并显示新的主窗口
        print(time.time())
        
        # 在启动前优化模型设置
        print("\n🔧 VideoTrans 本地模型优化启动器")
        print("=" * 50)
        optimize_model_settings()
        print("=" * 50)
        
        # 加载样式
        try:
            with open('./videotrans/styles/style.qss', 'r', encoding='utf-8') as f:
                app.setStyleSheet(f.read())
        except:
            pass
        
        # 初始化配置
        from videotrans.configure import config
        
        # 确保必要的队列和变量已初始化
        if not hasattr(config, 'audio_align_queue'):
            config.audio_align_queue = []
        if not hasattr(config, 'exit_soft'):
            config.exit_soft = False
        if not hasattr(config, 'current_status'):
            config.current_status = 'stop'
        
        # 初始化所有必要的队列
        if not hasattr(config, 'prepare_queue'):
            config.prepare_queue = []
        if not hasattr(config, 'regcon_queue'):
            config.regcon_queue = []
        if not hasattr(config, 'trans_queue'):
            config.trans_queue = []
        if not hasattr(config, 'dubb_queue'):
            config.dubb_queue = []
        if not hasattr(config, 'align_queue'):
            config.align_queue = []
        if not hasattr(config, 'assemb_queue'):
            config.assemb_queue = []
        
        try:
            # 使用sp.py中整合的增强版GUI界面
            print("🚀 启动集成增强版GUI界面...")
            
            # 获取屏幕尺寸
            screen = QGuiApplication.primaryScreen()
            screen_resolution = screen.geometry()
            self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
            
            # 创建主窗口 - 直接使用本文件中的EnhancedMainWindow
            config.MAINWIN = EnhancedMainWindow()
            
            # 设置窗口位置和大小
            w, h = int(self.screen_width * 0.85), int(self.screen_height * 0.85)
            config.MAINWIN.resize(w, h)
            config.MAINWIN.move(QPoint(int((self.screen_width - w) / 2), int((self.screen_height - h) / 2)))
            config.MAINWIN.show()
            
            print("✅ 集成增强版GUI界面启动成功")
            print("🎯 新功能包含:")
            print("   • 智能自适应分辨率界面")
            print("   • 单文件/批量处理双模式")
            print("   • 简化的气口模式选择")
            print("   • 字幕文件精确分段处理")
            print("   • 多任务并行处理")
            
        except Exception as e:
            import traceback
            from PySide6.QtWidgets import QMessageBox
            msg = traceback.format_exc()
            print(f"❌ GUI启动失败: {msg}")
            QtWidgets.QMessageBox.critical(startwin, "Error", f"界面启动失败:\n{str(e)}")

        print(time.time())
        QTimer.singleShot(500, lambda: self.close())

    def center(self):
        screen = QGuiApplication.primaryScreen()
        screen_resolution = screen.geometry()
        self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
        self.move(QPoint(int((self.screen_width - 560) / 2), int((self.screen_height - 350) / 2)))

    def _generate_safe_filename(self, name: str) -> str:
        """生成安全的文件名，避免特殊字符"""
        import re
        # 替换特殊字符为下划线
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', name)
        # 移除多余的空格和点
        safe_name = re.sub(r'[\s\.]+$', '', safe_name)
        # 限制长度
        if len(safe_name) > 100:
            safe_name = safe_name[:100]
        return safe_name.strip() or "unnamed"
    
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

if __name__ == "__main__":
    multiprocessing.freeze_support()  # Windows 上需要这个来避免子进程的递归执行问题
    try:
        QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except:
        pass

    app = QtWidgets.QApplication(sys.argv)
    startwin = None
    try:
        startwin = StartWindow()
    except Exception as e:
        import traceback
        msg = traceback.format_exc()
        QtWidgets.QMessageBox.critical(startwin, "Error", msg)
    sys.exit(app.exec())
