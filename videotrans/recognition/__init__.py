from pathlib import Path
from typing import Union, List, Dict

from videotrans import translator
from videotrans.configure import config
from ._overall import FasterAll
from ._openai import OpenaiWhisperRecogn
# 判断各个语音识别模式是否支持所选语言
# 支持返回True，不支持返回错误文字字符串



# 数字代表界面中的现实顺序
FASTER_WHISPER = 0
OPENAI_WHISPER = 1
FUNASR_CN = 2
STT_API = 3
DOUBAO_API = 4
Deepgram = 5
OPENAI_API = 6
CUSTOM_API = 7
GOOGLE_SPEECH = 8
GEMINI_SPEECH = 9
Faster_Whisper_XXL = 10
AI_302 = 11
ElevenLabs = 12
ENHANCED_MOVIE = 13

RECOGN_NAME_LIST = [
    'faster-whisper(本地)' if config.defaulelang == 'zh' else 'Faster-whisper',
    'openai-whisper(本地)' if config.defaulelang == 'zh' else 'OpenAI-whisper',
    "阿里FunASR中文(本地)" if config.defaulelang == 'zh' else "FunASR-Chinese",
    "STT语音识别(本地)" if config.defaulelang == 'zh' else "STT Speech API",
    "字节火山字幕生成" if config.defaulelang == 'zh' else "VolcEngine Subtitle API",
    "Deepgram.com" if config.defaulelang == 'zh' else "Deepgram.com",
    "OpenAI语音识别" if config.defaulelang == 'zh' else "OpenAI Speech to Text",
    "自定义识别API" if config.defaulelang == 'zh' else "Custom API",
    "Google识别API(免费)" if config.defaulelang == 'zh' else "Google Speech to Text",
    "Gemini大模型识别" if config.defaulelang == 'zh' else "Gemini AI",
    "Faster-Whisper-XXL.exe",
    "302.AI",
    "ElevenLabs.io",
    "增强影视识别(本地)" if config.defaulelang == 'zh' else "Enhanced Movie Recognition"
]


def is_allow_lang(langcode: str = None, recogn_type: int = None,model_name=None):
    if langcode=='auto' and recogn_type not in [FASTER_WHISPER,OPENAI_WHISPER,GEMINI_SPEECH,ElevenLabs]:
        return '仅在 faster-whisper/openai-whisper/Gemini模式下允许检测语言' if config.defaulelang=='zh' else 'Recognition language is only supported in faster-whisper or openai-whisper or Gemini  modes.'
    if recogn_type == FUNASR_CN:
        if model_name=='paraformer-zh' and langcode[:2] !='zh':
            return 'FunASR 下 paraformer-zh  模型仅支持中文语音识别' if config.defaulelang == 'zh' else 'paraformer-zh  models only support Chinese speech recognition'
        if model_name =='SenseVoiceSmall' and langcode[:2] not in ['zh','en','ja','ko']:
            return 'FunASR 下  SenseVoiceSmall 模型仅支持中英日韩语音识别' if config.defaulelang == 'zh' else 'SenseVoiceSmall models only support Chinese,Ja,ko,English speech recognition'
        return True

    if recogn_type == DOUBAO_API and langcode[:2] not in ["zh", "en", "ja", "ko", "es", "fr", "ru"]:
        return '豆包语音识别仅支持中英日韩法俄西班牙语言，其他不支持'
    return True

# 判断 openai whisper和 faster whisper 模型是否存在
def check_model_name(recogn_type=FASTER_WHISPER, name='',source_language_isLast=False,source_language_currentText=''):
    if recogn_type not in [OPENAI_WHISPER, FASTER_WHISPER,Faster_Whisper_XXL]:
        return True
    # 含 / 的需要下载
    if name.find('/') > 0:
        return True
    if name.endswith('.en') and source_language_isLast:
        return '.en结尾的模型不可用于自动检测' if config.defaulelang == 'zh' else 'Models ending in .en may not be used for automated detection'

    if name.endswith('.en') and translator.get_code(show_text=source_language_currentText) != 'en':
        return config.transobj['enmodelerror']

    if recogn_type == OPENAI_WHISPER:
        if name.startswith('distil'):
            return 'distil 开头的模型只可用于 faster-whisper本地模式' if config.defaulelang=='zh' else 'distil-* only use when faster-whisper'
        # 检查 .pt 文件是否存在
        pt_file = Path(config.ROOT_DIR + f"/models/{name}.pt")
        if pt_file.exists():
            print(f"[OK] 找到OpenAI Whisper模型: {pt_file}")
            return True
        else:
            print(f"[WARN] OpenAI Whisper模型不存在: {pt_file}")
            return 'download'

    # Faster-Whisper模型检测，支持多种命名格式
    # [HOT] 新增：首先检查是否有 .pt 文件（兼容OpenAI Whisper格式）
    pt_file = Path(config.ROOT_DIR + f"/models/{name}.pt")
    if pt_file.exists():
        print(f"[OK] 找到OpenAI Whisper格式模型（兼容Faster-Whisper）: {pt_file}")
        model_found = True
        model_path = str(pt_file)
    else:
        possible_paths = [
            f'models--Systran--faster-whisper-{name}',
            f'models--systran--faster-whisper-{name}',
            f'models--mobiuslabsgmbh--faster-whisper-{name}',
        ]
        
        if name=='large-v3-turbo':
            possible_paths = [
                f'models--mobiuslabsgmbh--faster-whisper-{name}',
                f'models--Systran--faster-whisper-{name}',
                f'models--systran--faster-whisper-{name}',
            ]
        elif name.startswith('distil'):
            possible_paths.append(f'models--Systran--faster-{name}')
        
        # 检查所有可能的路径
        model_found = False
        model_path = None
        for path in possible_paths:
            file_path = f'{config.ROOT_DIR}/models/{path}'
            if Path(file_path).exists():
                # 检查是否有正确的子目录结构
                snapshots_dir = Path(file_path) / "snapshots"
                if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                    model_found = True
                    model_path = file_path
                    print(f"[OK] 找到Faster-Whisper模型: {file_path}")
                    break
    
    if recogn_type==Faster_Whisper_XXL:
        if model_found:
            PATH_DIR=Path(config.settings.get('Faster_Whisper_XXL','')).parent.as_posix()+f'/.cache/hub/{Path(model_path).name}'
            print(PATH_DIR)
            if not Path(PATH_DIR).exists():
                import threading
                threading.Thread(target=move_model_toxxl,args=(model_path,PATH_DIR)).start()
            return True
        else:
            return 'download'
    
    if model_found:
        return True
    else:
        print(f"[WARN] 未找到Faster-Whisper模型: {name}")
        return 'download'



def move_model_toxxl(src,dest):
    import shutil
    config.copying=True
    shutil.copytree(src,dest,dirs_exist_ok=True)
    config.copying=False

# 自定义识别、openai-api识别、zh_recogn识别是否填写了相关信息和sk等
# 正确返回True，失败返回False，并弹窗
def is_input_api(recogn_type: int = None,return_str=False):
    from videotrans.winform import recognapi as recognapi_win,  openairecognapi as openairecognapi_win, doubao as doubao_win,sttapi as sttapi_win,deepgram as deepgram_win, gemini as gemini_win,ai302
    if recogn_type == STT_API and not config.params['stt_url']:
        if return_str:
            return "Please configure the api and key information of the stt channel first."
        sttapi_win.openwin()
        return False
        
    if recogn_type == CUSTOM_API and not config.params['recognapi_url']:
        if return_str:
            return "Please configure the api and key information of the CUSTOM_API channel first."
        recognapi_win.openwin()
        return False

    if recogn_type == OPENAI_API and not config.params['openairecognapi_key']:
        if return_str:
            return "Please configure the api and key information of the OPENAI_API channel first."
        openairecognapi_win.openwin()
        return False
    if recogn_type == DOUBAO_API and not config.params['doubao_appid']:
        if return_str:
            return "Please configure the api and key information of the DOUBAO_API channel first."
        doubao_win.openwin()
        return False
    if recogn_type == Deepgram and not config.params['deepgram_apikey']:
        if return_str:
            return "Please configure the API Key information of the Deepgram channel first."
        deepgram_win.openwin()
        return False
    if recogn_type == GEMINI_SPEECH and not config.params['gemini_key']:
        if return_str:
            return "Please configure the API Key information of the Gemini channel first."
        gemini_win.openwin()
        return False
    if recogn_type == AI_302 and not config.params['ai302_key']:
        if return_str:
            return "Please configure the API Key information of the Gemini channel first."
        ai302.openwin()
        return False
    #ElevenLabs
    if recogn_type == ElevenLabs and not config.params['elevenlabstts_key']:
        if return_str:
            return "Please configure the API Key information of the ElevenLabs channel first."
        from videotrans.winform import elevenlabs as elevenlabs_win
        elevenlabs_win.openwin()
        return False
    return True

# 统一入口
def run(*,
        split_type="all",
        detect_language=None,
        audio_file=None,
        cache_folder=None,
        model_name=None,
        inst=None,
        uuid=None,
        recogn_type: int = 0,
        is_cuda=None,
        target_code=None,
        subtitle_type=0
        ) -> Union[List[Dict], None]:
    if config.exit_soft or (config.current_status != 'ing' and config.box_recogn != 'ing'):
        return
    if model_name and model_name.startswith('distil-'):
        model_name = model_name.replace('-whisper', '')
    kwargs = {
        "detect_language": detect_language,
        "audio_file": audio_file,
        "cache_folder": cache_folder,
        "model_name": model_name,
        "uuid": uuid,
        "inst": inst,
        "is_cuda": is_cuda,
        "subtitle_type":subtitle_type,
        "target_code":target_code
    }
    if recogn_type == OPENAI_WHISPER:
        from ._openai import OpenaiWhisperRecogn
        return OpenaiWhisperRecogn(**kwargs).run()
    if recogn_type == GOOGLE_SPEECH:
        from ._google import GoogleRecogn
        return GoogleRecogn(**kwargs).run()

    if recogn_type == DOUBAO_API:
        from ._doubao import DoubaoRecogn
        return DoubaoRecogn(**kwargs).run()
    if recogn_type == CUSTOM_API:
        from ._recognapi import APIRecogn
        return APIRecogn(**kwargs).run()
    if recogn_type == STT_API:
        from ._stt import SttAPIRecogn
        return SttAPIRecogn(**kwargs).run()
        
    if recogn_type == OPENAI_API:
        from ._openairecognapi import OpenaiAPIRecogn
        return OpenaiAPIRecogn(**kwargs).run()
    if recogn_type==FUNASR_CN:
        from ._funasr import FunasrRecogn
        return FunasrRecogn(**kwargs).run()
    if recogn_type==Deepgram:
        from ._deepgram import DeepgramRecogn
        return DeepgramRecogn(**kwargs).run()
    if recogn_type==GEMINI_SPEECH:
        from ._gemini import GeminiRecogn
        return GeminiRecogn(**kwargs).run()
    if recogn_type==AI_302:
        from ._ai302 import AI302Recogn
        return AI302Recogn(**kwargs).run()

    if recogn_type==ElevenLabs:
        from ._elevenlabs import ElevenLabsRecogn
        return ElevenLabsRecogn(**kwargs).run()
    
    if recogn_type==ENHANCED_MOVIE:
        from ._enhanced import EnhancedMovieRecogn
        return EnhancedMovieRecogn(**kwargs).run()

    if split_type == 'avg':
        from ._average import FasterAvg
        return FasterAvg(**kwargs).run()

    from ._overall import FasterAll
    return FasterAll(**kwargs).run()

def run_recogn(*, recogn_type=0, split_type="all", uuid=None, model_name="large-v3", audio_file="", detect_language="auto", cache_folder="", is_cuda=None, subtitle_type=0, inst=None, target_code=None):
    """
    执行语音识别，带有Mac系统兼容性优化
    """
    import sys
    import platform
    
    # Mac系统特殊处理
    if platform.system() == 'Darwin':
        print("[MACOS] 检测到Mac系统，启用兼容性优化...")
        
        # 强制使用较小模型以避免兼容性问题
        if model_name in ['large-v3', 'large-v2', 'large']:
            print(f"[WARN] Mac系统建议使用较小模型，当前: {model_name}")
            # 不强制更改，但给出警告
            
        # 设置Mac系统的特殊参数
        import os
        try:
            os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
        except:
            pass
        try:
            os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        except:
            pass
        
        # 检查是否安装了必要的依赖
        try:
            import soundfile
            print("[OK] soundfile 库已安装")
        except ImportError:
            print("[WARN] 建议安装 soundfile 库: pip install soundfile")
            
        try:
            import librosa
            print("[OK] librosa 库已安装")
        except ImportError:
            print("[WARN] 建议安装 librosa 库: pip install librosa")

    # 检查音频文件
    if not os.path.exists(audio_file):
        raise Exception(f"音频文件不存在: {audio_file}")
    
    # 检查音频文件大小
    file_size = os.path.getsize(audio_file)
    if file_size < 1024:  # 小于1KB
        raise Exception(f"音频文件太小或损坏: {audio_file} ({file_size} bytes)")
    
    print(f"[MELODY] 音频文件检查通过: {audio_file} ({file_size} bytes)")
    
    # 音频预处理 - Mac系统特殊处理
    if platform.system() == 'Darwin':
        processed_audio = preprocess_audio_for_mac(audio_file, cache_folder)
        if processed_audio and processed_audio != audio_file:
            audio_file = processed_audio
            print(f"[CONFIG] Mac系统音频预处理完成: {audio_file}")
    
    # 根据识别类型选择不同的识别器
    try:
        if recogn_type == FASTER_WHISPER:
            print("[START] 使用 Faster Whisper 识别")
            return FasterAll(
                recogn_type=recogn_type,
                split_type=split_type,
                uuid=uuid,
                model_name=model_name,
                audio_file=audio_file,
                detect_language=detect_language,
                cache_folder=cache_folder,
                is_cuda=is_cuda,
                subtitle_type=subtitle_type,
                inst=inst
            ).run()
        elif recogn_type == OPENAI_WHISPER:
            print("[SOUND] 使用 OpenAI Whisper 识别")
            return OpenaiWhisperRecogn(
                recogn_type=recogn_type,
                split_type=split_type,
                uuid=uuid,
                model_name=model_name,
                audio_file=audio_file,
                detect_language=detect_language,
                cache_folder=cache_folder,
                is_cuda=is_cuda,
                subtitle_type=subtitle_type,
                inst=inst
            ).run()
        else:
            # 默认使用 Faster Whisper
            print("[REFRESH] 使用默认 Faster Whisper 识别")
            return FasterAll(
                recogn_type=recogn_type,
                split_type=split_type,
                uuid=uuid,
                model_name=model_name,
                audio_file=audio_file,
                detect_language=detect_language,
                cache_folder=cache_folder,
                is_cuda=is_cuda,
                subtitle_type=subtitle_type,
                inst=inst
            ).run()
    except Exception as e:
        print(f"[ERROR] 识别失败: {e}")
        
        # Mac系统的回退策略
        if platform.system() == 'Darwin':
            print("[MACOS] Mac系统回退策略: 尝试使用tiny模型...")
            try:
                return FasterAll(
                    recogn_type=FASTER_WHISPER,
                    split_type=split_type,
                    uuid=uuid,
                    model_name="tiny",  # 强制使用tiny模型
                    audio_file=audio_file,
                    detect_language=detect_language,
                    cache_folder=cache_folder,
                    is_cuda=False,  # 禁用CUDA
                    subtitle_type=subtitle_type,
                    inst=inst
                ).run()
            except Exception as e2:
                print(f"[ERROR] 回退策略也失败: {e2}")
                raise e2
        else:
            raise e

def preprocess_audio_for_mac(audio_file, cache_folder):
    """
    Mac系统音频预处理
    """
    try:
        import subprocess
        import tempfile
        from pathlib import Path
        
        # 创建临时处理文件
        temp_audio = Path(cache_folder) / f"mac_processed_{Path(audio_file).name}"
        
        # 使用ffmpeg进行音频预处理，针对Mac系统优化
        cmd = [
            'ffmpeg', '-y', '-i', audio_file,
            '-ar', '16000',  # 统一采样率
            '-ac', '1',      # 单声道
            '-c:a', 'pcm_s16le',  # 16位PCM编码
            '-af', 'volume=2.0,highpass=f=80,lowpass=f=8000',  # 音频滤镜：增强音量，过滤噪音
            str(temp_audio)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0 and temp_audio.exists():
            file_size = temp_audio.stat().st_size
            if file_size > 1024:  # 确保处理后的文件有效
                print(f"[OK] Mac音频预处理成功: {temp_audio} ({file_size} bytes)")
                return str(temp_audio)
            else:
                print(f"[WARN] 预处理后文件太小: {file_size} bytes")
        else:
            print(f"[WARN] 音频预处理失败: {result.stderr}")
            
    except Exception as e:
        print(f"[WARN] 音频预处理出错: {e}")
    
    # 预处理失败，返回原文件
    return audio_file
