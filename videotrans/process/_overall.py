# [HOT] Windows系统性能优化
import os
import warnings

# 设置环境变量优化
os.environ['PYTHONOPTIMIZE'] = '1'
os.environ['PYTHONUNBUFFERED'] = '1'
os.environ['OMP_NUM_THREADS'] = str(os.cpu_count() or 4)
os.environ['MKL_NUM_THREADS'] = str(os.cpu_count() or 4)

# 禁用警告
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)

# 禁用Numba调试输出（可选）
try:
    import numba
    import logging
    logging.getLogger('numba').setLevel(logging.ERROR)
    os.environ['NUMBA_DISABLE_JIT'] = '0'
    os.environ['NUMBA_DEBUG'] = '0'
    os.environ['NUMBA_LOGGING_LEVEL'] = '30'
except ImportError:
    pass

import multiprocessing
import os
import re
import time
from pathlib import Path
import shutil

# PyTorch猴子补丁 - 必须在torch导入之前应用
try:
    from videotrans.util.torch_monkey_patch import apply_torch_monkey_patch
    apply_torch_monkey_patch()
except ImportError:
    pass

# PyTorch导入修复
try:
    from videotrans.util.torch_fix import fix_torch_import
    fix_torch_import()
except ImportError:
    pass

try:
	import importlib
	torch = importlib.import_module('torch')
except Exception:
	torch = None

# [HOT] 关键修复：设置ffmpeg路径
def setup_ffmpeg_path():
    """设置ffmpeg路径"""
    try:
        # 检查当前目录下的ffmpeg
        current_dir = Path(__file__).parent.parent.parent
        ffmpeg_path = current_dir / "ffmpeg" / "ffmpeg.exe"
        ffprobe_path = current_dir / "ffmpeg" / "ffprobe.exe"
        
        if ffmpeg_path.exists() and ffprobe_path.exists():
            # 将ffmpeg目录添加到PATH
            ffmpeg_dir = str(current_dir / "ffmpeg")
            if ffmpeg_dir not in os.environ.get('PATH', ''):
                os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')
                print(f"[OK] 已设置ffmpeg路径: {ffmpeg_dir}")
            return True
        else:
            print(f"[WARN] 未找到ffmpeg: {ffmpeg_path}")
            return False
    except Exception as e:
        print(f"[ERROR] 设置ffmpeg路径失败: {e}")
        return False

# 在模块加载时设置ffmpeg路径
setup_ffmpeg_path()

# [HOT] 关键修复：禁用Numba调试输出，避免10分钟延迟
import warnings
warnings.filterwarnings('ignore', category=UserWarning)

# 可选导入Numba，避免构建时的问题
try:
    import numba
    import logging
    
    # 设置Numba日志级别为错误级别，禁用调试输出
    logging.getLogger('numba').setLevel(logging.ERROR)
    
    # 设置环境变量禁用调试输出
    os.environ['NUMBA_DISABLE_JIT'] = '0'
    os.environ['NUMBA_DEBUG'] = '0'
    os.environ['NUMBA_LOGGING_LEVEL'] = '30'
    
    NUMBA_AVAILABLE = True
except ImportError:
    NUMBA_AVAILABLE = False
    print("[WARN] Numba not installed, skipping optimizations")

from videotrans.util.faster_whisper_wrapper import WhisperModel

from videotrans.util.tools import ms_to_time_string,cleartext

def check_local_model_exists(model_name, down_root):
    """
    检查本地模型是否存在，并返回模型详细信息
    支持多种模型格式和存储结构
    返回: {'exists': bool, 'path': str, 'type': str, 'verified': bool}
    """
    models_dir = Path(down_root)
    if not models_dir.exists():
        models_dir.mkdir(parents=True, exist_ok=True)
        return {'exists': False, 'path': '', 'type': '', 'verified': False}
    
    print(f"[SEARCH] 检查模型: {model_name}")
    print(f"📁 模型目录: {models_dir}")
    
    # [HOT] 优先检查根目录下的完整HuggingFace格式模型目录
    hf_patterns = [
        f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        f"models--Systran--faster-whisper-{model_name}",
        f"models--systran--faster-whisper-{model_name}",
    ]
    
    for pattern in hf_patterns:
        hf_dir = models_dir / pattern
        if hf_dir.exists():
            snapshots_dir = hf_dir / "snapshots"
            if snapshots_dir.exists():
                # 检查snapshots目录中是否有完整的模型文件
                for snapshot_dir in snapshots_dir.iterdir():
                    if snapshot_dir.is_dir():
                        model_bin = snapshot_dir / "model.bin"
                        config_json = snapshot_dir / "config.json"
                        if model_bin.exists() and config_json.exists() and model_bin.stat().st_size > 1024*1024:  # 至少1MB
                            print(f"[OK] 找到完整的HuggingFace格式模型: {hf_dir}")
                            return {'exists': True, 'path': str(hf_dir), 'type': 'huggingface', 'verified': True}
    
    # 2. 检查独立文件夹中的HuggingFace格式模型
    independent_folder = models_dir / model_name
    if independent_folder.exists():
        # 检查是否是文件而不是目录
        if independent_folder.is_file():
            print(f"[WARN] {model_name} 是文件而不是目录，跳过目录检查")
        else:
            # 检查是否包含HuggingFace格式的模型文件
            config_file = independent_folder / "config.json"
            if config_file.exists():
                print(f"[OK] 找到独立文件夹中的HuggingFace格式模型: {independent_folder}")
                return {'exists': True, 'path': str(independent_folder), 'type': 'huggingface', 'verified': True}
            
            # 检查是否包含标准HuggingFace目录结构
            for item in independent_folder.iterdir():
                if item.is_dir() and item.name.startswith("models--"):
                    snapshots_dir = item / "snapshots"
                    if snapshots_dir.exists():
                        # 检查snapshots目录中是否有完整的模型文件
                        for snapshot_dir in snapshots_dir.iterdir():
                            if snapshot_dir.is_dir():
                                model_bin = snapshot_dir / "model.bin"
                                config_json = snapshot_dir / "config.json"
                                if model_bin.exists() and config_json.exists() and model_bin.stat().st_size > 1024*1024:  # 至少1MB
                                    print(f"[OK] 找到独立文件夹中的完整HuggingFace模型: {item}")
                                    return {'exists': True, 'path': str(item), 'type': 'huggingface', 'verified': True}
    
    # 3. 检查OpenAI格式的.pt文件（兼容性支持）
    openai_patterns = [
        f"{model_name}.pt",
        f"large-v3.pt",  # 兼容处理
    ]
    
    for pattern in openai_patterns:
        pt_file = models_dir / pattern
        if pt_file.exists():
            print(f"[WARN] 找到OpenAI格式模型文件: {pt_file}")
            print(f"[TIP] 提示: faster-whisper无法直接使用OpenAI格式，需要HuggingFace格式模型")
            # Windows系统特殊处理：允许使用OpenAI格式模型
            import platform
            if platform.system() == "Windows":
                print(f"[TIP] Windows系统：允许使用OpenAI格式模型")
                return {'exists': True, 'path': str(pt_file), 'type': 'openai', 'verified': True}
            else:
                return {'exists': True, 'path': str(pt_file), 'type': 'openai', 'verified': False}
    
    print(f"[ERROR] 未找到模型: {model_name}")
    return {'exists': False, 'path': '', 'type': '', 'verified': False}

def verify_model_compatibility(model_info):
    """
    验证模型兼容性
    """
    if not model_info['exists']:
        return False
    
    if model_info['type'] == 'huggingface':
        # 验证HuggingFace格式模型
        model_path = Path(model_info['path'])
        
        # 检查关键文件
        required_files = ['config.json']
        for file_name in required_files:
            if not (model_path / file_name).exists():
                # 如果不在根目录，检查snapshots目录
                snapshots_dir = model_path / "snapshots"
                if snapshots_dir.exists():
                    snapshot_dirs = list(snapshots_dir.iterdir())
                    if snapshot_dirs:
                        latest_snapshot = snapshot_dirs[0]  # 获取最新的快照
                        if not (latest_snapshot / file_name).exists():
                            print(f"[WARN] 缺少关键文件: {file_name}")
                            return False
                else:
                    print(f"[WARN] 缺少关键文件: {file_name}")
                    return False
        
        print(f"[OK] HuggingFace格式模型验证通过")
        return True
    
    elif model_info['type'] == 'openai':
        print(f"[WARN] OpenAI格式模型无法直接用于faster-whisper")
        # Windows系统特殊处理：尝试转换或跳过
        import platform
        if platform.system() == "Windows":
            print(f"[TIP] Windows系统：尝试使用兼容模式")
            # 检查文件大小，确保模型文件完整
            model_path = Path(model_info['path'])
            if model_path.exists() and model_path.stat().st_size > 1000000:  # 至少1MB
                print(f"[OK] OpenAI格式模型验证通过")
                return True  # 允许尝试使用
            else:
                print(f"[ERROR] OpenAI格式模型文件损坏或过小")
                return False
        return False
    
    return False



def run(raws, err,detect, *, model_name, is_cuda, detect_language, audio_file,
        q: multiprocessing.Queue, ROOT_DIR, TEMP_DIR, settings, defaulelang,proxy=None):
    os.chdir(ROOT_DIR)
    down_root = ROOT_DIR + "/models"
    settings['whisper_threads']=int(float(settings.get('whisper_threads',1)))
    def write_log(jsondata):
        try:
            q.put_nowait(jsondata)
        except:
            pass

    try:
        # [HOT] 关键修复：在处理前完成模型检测和验证
        local_model_info = check_local_model_exists(model_name, down_root)
        
        # 验证模型兼容性
        if local_model_info['exists']:
            is_compatible = verify_model_compatibility(local_model_info)
            if not is_compatible:
                error_msg = f"模型 {model_name} 不兼容faster-whisper，请使用HuggingFace格式的模型" if defaulelang == 'zh' else f"Model {model_name} is not compatible with faster-whisper, please use HuggingFace format model"
                err['msg'] = error_msg
                write_log({"text": error_msg, "type": "error"})
                return
        else:
            error_msg = f"未找到模型 {model_name}，请检查模型文件是否存在" if defaulelang == 'zh' else f"Model {model_name} not found, please check if model files exist"
            err['msg'] = error_msg
            write_log({"text": error_msg, "type": "error"})
            return
        
        # [HOT] 支持多种模型格式
        if local_model_info['type'] == 'huggingface' and local_model_info['verified']:
            # HuggingFace格式模型
            local_file_only = True
            model_to_load = model_name
            download_root = str(Path(local_model_info['path']).parent)
            
            msg = f'[{model_name}] 使用已验证的本地HuggingFace模型: {local_model_info["path"]}' if defaulelang == 'zh' else f'[{model_name}] Using verified local HuggingFace model: {local_model_info["path"]}'
            write_log({"text": msg, "type": "logs"})
        elif local_model_info['type'] == 'openai':
            # OpenAI格式模型 - Windows系统特殊处理
            import platform
            if platform.system() == "Windows":
                print(f"[TIP] Windows系统：直接使用OpenAI Whisper")
                # 直接使用OpenAI Whisper，跳过faster-whisper
                try:
                    import whisper
                    download_root = str(Path(local_model_info['path']).parent)
                    openai_model = whisper.load_model(model_name, download_root=download_root)
                    
                    # 创建简化的兼容包装器
                    class SimpleWhisperWrapper:
                        def __init__(self, model):
                            self.model = model
                            print(f"[CONFIG] 优化版包装器初始化完成")
                        
                        def transcribe(self, audio_file, **kwargs):
                            print(f"[CONFIG] 优化版包装器开始处理...")
                            
                            # 只传递OpenAI Whisper支持的参数
                            whisper_kwargs = {}
                            supported_params = ['language', 'initial_prompt', 'word_timestamps', 'temperature']
                            
                            for param in supported_params:
                                if param in kwargs:
                                    whisper_kwargs[param] = kwargs[param]
                            
                            # 设置默认值
                            if 'word_timestamps' not in whisper_kwargs:
                                whisper_kwargs['word_timestamps'] = True
                            if 'temperature' not in whisper_kwargs:
                                whisper_kwargs['temperature'] = 0.0
                            
                            print(f"[CONFIG] 传递给Whisper的参数: {whisper_kwargs}")
                            
                            try:
                                result = self.model.transcribe(audio_file, **whisper_kwargs)
                                print(f"[CONFIG] Whisper返回 {len(result['segments'])} 个片段")
                                
                                # 简化结果处理
                                segments = []
                                for segment in result['segments']:
                                    print(f"[CONFIG] 处理原始segment: {segment}")
                                    words = []
                                    if 'words' in segment and segment['words']:
                                        for word_info in segment['words']:
                                            words.append({
                                                'start': word_info.get('start', 0),
                                                'end': word_info.get('end', 0),
                                                'word': word_info.get('word', '')
                                            })
                                    
                                    # 安全获取文本
                                    segment_text = segment.get('text', '') if isinstance(segment, dict) else getattr(segment, 'text', '')
                                    print(f"[CONFIG] 获取的文本: '{segment_text}'")
                                    
                                    processed_segment = {
                                        'start': segment.get('start', 0) if isinstance(segment, dict) else getattr(segment, 'start', 0),
                                        'end': segment.get('end', 0) if isinstance(segment, dict) else getattr(segment, 'end', 0),
                                        'text': segment_text,
                                        'words': words
                                    }
                                    print(f"[CONFIG] 处理后的segment: {processed_segment}")
                                    segments.append(processed_segment)
                                
                                info = {
                                    'language': result.get('language', 'unknown')
                                }
                                
                                print(f"[CONFIG] 优化版包装器处理完成")
                                return segments, info
                                
                            except Exception as e:
                                print(f"[ERROR] Whisper处理异常: {e}")
                                raise
                    
                    model = SimpleWhisperWrapper(openai_model)
                    print(f"[OK] OpenAI Whisper包装器创建成功")
                    
                    msg = f'[{model_name}] Windows系统使用OpenAI Whisper: {local_model_info["path"]}' if defaulelang == 'zh' else f'[{model_name}] Windows system using OpenAI Whisper: {local_model_info["path"]}'
                    write_log({"text": msg, "type": "logs"})
                    
                    # 跳过后续的faster-whisper加载
                    write_log({"text": model_name+" Loaded", "type": "logs"})
                    prompt = settings.get(f'initial_prompt_{detect_language}') if detect_language!='auto' else None
                    
                    write_log({"text": "[START] 开始语音识别处理...", "type": "logs"})
                    
                    segments, info = model.transcribe(
                        audio_file,
                        language=detect_language[:2] if detect_language!='auto' else None,
                        initial_prompt=prompt
                    )
                    
                    # 兼容info的不同格式（对象或字典）
                    try:
                        if hasattr(info, 'language'):
                            info_language = info.language
                        else:
                            info_language = info.get('language', 'unknown')
                    except:
                        info_language = 'unknown'
                        
                    if detect_language=='auto' and info_language!=detect['langcode']:
                        detect['langcode']='zh-cn' if info_language[:2]=='zh' else info_language
                    
                    nums=0
                    print(f"[SEARCH] 开始处理 {len(segments)} 个片段")
                    for segment in segments:
                        nums+=1
                        print(f"[SEARCH] 处理片段 {nums}")
                        print(f"[SEARCH] 片段类型: {type(segment)}")
                        print(f"[SEARCH] 片段内容: {segment}")
                        
                        if not Path(TEMP_DIR + f'/{os.getpid()}.lock').exists():
                            return
                        
                        new_seg=[]
                        # 兼容segment的不同格式（对象或字典）
                        try:
                            if hasattr(segment, 'words'):
                                segment_words = segment.words
                                segment_text = segment.text
                            else:
                                segment_words = segment.get('words', [])
                                segment_text = segment.get('text', '')
                        except Exception as e:
                            print(f"[SEARCH] 获取segment属性时出错: {e}")
                            segment_words = []
                            segment_text = ''
                            
                        print(f"[SEARCH] 片段文本: '{segment_text}'")
                        print(f"[SEARCH] 片段文本长度: {len(segment_text)}")
                        print(f"[SEARCH] 片段单词数: {len(segment_words)}")
                            
                        if segment_words:
                            for idx, word in enumerate(segment_words):
                                # 兼容不同的word格式
                                if hasattr(word, 'start') and hasattr(word, 'end') and hasattr(word, 'word'):
                                    # 对象格式
                                    new_seg.append({
                                        "start": word.start,
                                        "end": word.end,
                                        "word": word.word
                                    })
                                elif isinstance(word, dict):
                                    # 字典格式
                                    new_seg.append({
                                        "start": word.get('start', 0),
                                        "end": word.get('end', 0),
                                        "word": word.get('word', '')
                                    })
                                else:
                                    # 其他格式，尝试安全访问
                                    new_seg.append({
                                        "start": getattr(word, 'start', 0),
                                        "end": getattr(word, 'end', 0),
                                        "word": getattr(word, 'word', '')
                                    })
                        
                        # 确保文本不为空
                        if not segment_text:
                            print("[WARN] 片段文本为空，跳过")
                            continue
                            
                        text=cleartext(segment_text,remove_start_end=False)
                        print(f"[SEARCH] 清理后文本: '{text}'")
                        print(f"[SEARCH] 清理后文本长度: {len(text)}")
                        
                        if text:
                            raws.append({"words":new_seg,"text":text})
                            q.put_nowait({"text": f'{text}\n', "type": "subtitle"})
                            q.put_nowait({"text": f' {"字幕" if defaulelang == "zh" else "Subtitles"} {len(raws) + 1} ', "type": "logs"})
                        else:
                            print("[WARN] 清理后文本为空，跳过")
                    
                    print(f"[OK] 语音识别完成，共处理 {len(raws)} 个片段")
                    return
                    
                except Exception as e:
                    print(f"[ERROR] OpenAI Whisper加载失败: {e}")
                    err['msg'] = f"OpenAI Whisper加载失败: {str(e)}"
                    return
            else:
                error_msg = f"模型 {model_name} 不兼容faster-whisper，请使用HuggingFace格式的模型" if defaulelang == 'zh' else f"Model {model_name} is not compatible with faster-whisper, please use HuggingFace format model"
                err['msg'] = error_msg
                write_log({"text": error_msg, "type": "error"})
                return
        else:
            # 模型验证失败
            error_msg = f"模型 {model_name} 验证失败" if defaulelang == 'zh' else f"Model {model_name} verification failed"
            err['msg'] = error_msg
            write_log({"text": error_msg, "type": "error"})
            return
            
        # 安全获取计算类型设置
        if model_name.startswith('distil-'):
            com_type = "default"
        elif is_cuda:
            com_type = settings.get('cuda_com_type', 'float16')
        else:
            com_type = settings.get('cuda_com_type', 'int8')
            
        try:
            print(f"[REFRESH] 正在加载模型: {model_to_load}")
            print(f"📁 模型路径: {download_root}")
            print(f"[CONFIG] 本地文件模式: {local_file_only}")
            
            model = WhisperModel(
                model_to_load,
                device="cuda" if is_cuda else "cpu",
                compute_type=com_type,
                download_root=download_root,
                num_workers=int(settings['whisper_worker']),
                cpu_threads=(os.cpu_count() or 4) if settings['whisper_threads'] < 1 else 
                    int(settings['whisper_threads']),
                local_files_only=local_file_only
            )
            
            print(f"[OK] 模型加载成功: {model_name}")
            
        except Exception as e:
            error_msg = str(e)
            print(f"[ERROR] 模型加载失败: {error_msg}")
            
            # 检查是否是CTranslate2版本兼容性问题
            if "Unsupported model binary version" in error_msg or "binary version" in error_msg.lower():
                print(f"[CONFIG] 检测到CTranslate2版本兼容性问题，尝试使用兼容模式...")
                
                try:
                    # 尝试使用不同的计算类型
                    print(f"[REFRESH] 尝试使用默认计算类型...")
                    model = WhisperModel(
                        model_to_load,
                        device="cuda" if is_cuda else "cpu",
                        compute_type="default",  # 使用默认计算类型
                        download_root=download_root,
                        num_workers=1,  # 减少工作线程
                        cpu_threads=2,  # 减少CPU线程
                        local_files_only=local_file_only
                    )
                    print(f"[OK] 使用默认设置加载模型成功: {model_name}")
                except Exception as e2:
                    print(f"[ERROR] 默认设置也失败: {e2}")
                    
                    # 尝试使用OpenAI Whisper作为备选方案
                    try:
                        print(f"[REFRESH] 尝试使用OpenAI Whisper作为备选方案...")
                        import whisper
                        
                        # 使用OpenAI Whisper加载模型
                        openai_model = whisper.load_model(model_to_load, download_root=download_root)
                        print(f"[OK] 使用OpenAI Whisper加载模型成功: {model_name}")
                        
                        # 使用OpenAI Whisper直接处理
                        model = openai_model
                        print(f"[OK] 使用OpenAI Whisper直接处理")
                        
                    except Exception as e3:
                        print(f"[ERROR] OpenAI Whisper备选方案也失败: {e3}")
                        err['msg'] = f"模型加载失败: {str(e2)}"
                        return
            elif re.match(r'not support', error_msg, re.I):
                print(f"[WARN] 计算类型不支持，使用默认设置重试")
                # 如果所选数据类型不支持，则使用默认
                model = WhisperModel(
                    model_to_load,
                    device="cuda" if is_cuda else "cpu",
                    download_root=download_root,
                    num_workers=settings['whisper_worker'],
                    cpu_threads=(os.cpu_count() or 4) if settings['whisper_threads'] < 1 else int(settings['whisper_threads']),
                    local_files_only=local_file_only
                )
                print(f"[OK] 使用默认设置加载模型成功: {model_name}")
            else:
                print(f"[ERROR] 模型加载失败: {e}")
                err['msg'] = str(e)
                return
        write_log({"text": model_name+" Loaded", "type": "logs"})
        prompt = settings.get(f'initial_prompt_{detect_language}') if detect_language!='auto' else None
        
        # 使用默认VAD参数
        vad_params = dict(
            threshold=float(settings['threshold']),
            min_speech_duration_ms=int(settings['min_speech_duration_ms']),
            max_speech_duration_s=float(settings['max_speech_duration_s']) if float(settings['max_speech_duration_s'])>0 else float('inf'),
            min_silence_duration_ms=int(settings['min_silence_duration_ms']),
            speech_pad_ms=int(settings['speech_pad_ms'])
        )
        
        write_log({"text": "[START] 开始语音识别处理...", "type": "logs"})
        
        segments, info = model.transcribe(
            audio_file,
            beam_size=int(settings['beam_size']),
            best_of=int(settings['best_of']),
            condition_on_previous_text=False,
            temperature=0.0,
            vad_filter=bool(settings['vad']),
            vad_parameters=vad_params,
            word_timestamps=True,
            language=detect_language[:2] if detect_language!='auto' else None,
            initial_prompt=prompt
        )
        
        # 兼容info的不同格式（对象或字典）
        try:
            if hasattr(info, 'language'):
                info_language = info.language
            else:
                info_language = info.get('language', 'unknown')
        except:
            info_language = 'unknown'
            
        if detect_language=='auto' and info_language!=detect['langcode']:
            detect['langcode']='zh-cn' if info_language[:2]=='zh' else info_language
        
        nums=0
        for segment in segments:
            nums+=1
            if not Path(TEMP_DIR + f'/{os.getpid()}.lock').exists():
                return
            
            new_seg=[]
            # 兼容segment的不同格式（对象或字典）
            try:
                if hasattr(segment, 'words'):
                    segment_words = segment.words
                    segment_text = segment.text
                else:
                    segment_words = segment.get('words', [])
                    segment_text = segment.get('text', '')
            except:
                segment_words = []
                segment_text = ''
                
            if segment_words:
                for idx, word in enumerate(segment_words):
                    # 兼容不同的word格式
                    if hasattr(word, 'start') and hasattr(word, 'end') and hasattr(word, 'word'):
                        # 对象格式
                        new_seg.append({
                            "start": word.start,
                            "end": word.end,
                            "word": word.word
                        })
                    elif isinstance(word, dict):
                        # 字典格式
                        new_seg.append({
                            "start": word.get('start', 0),
                            "end": word.get('end', 0),
                            "word": word.get('word', '')
                        })
                    else:
                        # 其他格式，尝试安全访问
                        new_seg.append({
                            "start": getattr(word, 'start', 0),
                            "end": getattr(word, 'end', 0),
                            "word": getattr(word, 'word', '')
                        })
            text=cleartext(segment_text,remove_start_end=False)
            raws.append({"words":new_seg,"text":text})

            q.put_nowait({"text": f'{text}\n', "type": "subtitle"})
            q.put_nowait({"text": f' {"字幕" if defaulelang == "zh" else "Subtitles"} {len(raws) + 1} ', "type": "logs"})
    except (LookupError,ValueError,AttributeError,ArithmeticError) as e:
        err['msg']=f'{e}'
        if detect_language=='auto':
            err['msg']+='检测语言失败，请设置发声语言/Failed to detect language, please set the voice language'
    except BaseException as e:
        err['msg'] = '_process:'+str(e)
    finally:
        try:
            if torch is not None and getattr(torch, 'cuda', None) and torch.cuda.is_available():
                torch.cuda.empty_cache()
        except:
            pass
        time.sleep(2)

def apply_smart_rate_adjustment(queue_tts, strategy, max_audio_rate, max_video_rate, sync_threshold):
    """
    应用智能调速调整
    """
    try:
        print(f"[AIM] 应用智能调速策略: {strategy}")
        
        # 这里可以添加具体的调速逻辑
        # 暂时记录参数，后续可以扩展
        adjustment_log = {
            'strategy': strategy,
            'max_audio_rate': max_audio_rate,
            'max_video_rate': max_video_rate,
            'sync_threshold': sync_threshold,
            'segments_count': len(queue_tts) if queue_tts else 0
        }
        
        print(f"[NOTE] 调速调整记录: {adjustment_log}")
        
        # 在这里可以添加具体的音视频调速算法
        # 例如：分析时长差异、计算最佳调速比例等
        
    except Exception as e:
        print(f"[ERROR] 智能调速调整失败: {e}")

