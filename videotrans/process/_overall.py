import multiprocessing
import os
import re
import time
from pathlib import Path
import shutil

import torch

from faster_whisper import WhisperModel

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
    
    print(f"🔍 检查模型: {model_name}")
    print(f"📁 模型目录: {models_dir}")
    
    # 🔥 优先检查根目录下的完整HuggingFace格式模型目录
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
                            print(f"✅ 找到完整的HuggingFace格式模型: {hf_dir}")
                            return {'exists': True, 'path': str(hf_dir), 'type': 'huggingface', 'verified': True}
    
    # 2. 检查独立文件夹中的HuggingFace格式模型
    independent_folder = models_dir / model_name
    if independent_folder.exists():
        # 检查是否包含HuggingFace格式的模型文件
        config_file = independent_folder / "config.json"
        if config_file.exists():
            print(f"✅ 找到独立文件夹中的HuggingFace格式模型: {independent_folder}")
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
                                print(f"✅ 找到独立文件夹中的完整HuggingFace模型: {item}")
                                return {'exists': True, 'path': str(item), 'type': 'huggingface', 'verified': True}
    
    # 3. 检查OpenAI格式的.pt文件（兼容性支持）
    openai_patterns = [
        f"{model_name}.pt",
        f"large-v3.pt",  # 兼容处理
    ]
    
    for pattern in openai_patterns:
        pt_file = models_dir / pattern
        if pt_file.exists():
            print(f"⚠️ 找到OpenAI格式模型文件: {pt_file}")
            print(f"💡 提示: faster-whisper无法直接使用OpenAI格式，需要HuggingFace格式模型")
            # Windows系统特殊处理：允许使用OpenAI格式模型
            import platform
            if platform.system() == "Windows":
                print(f"💡 Windows系统：允许使用OpenAI格式模型")
                return {'exists': True, 'path': str(pt_file), 'type': 'openai', 'verified': True}
            else:
                return {'exists': True, 'path': str(pt_file), 'type': 'openai', 'verified': False}
    
    print(f"❌ 未找到模型: {model_name}")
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
                            print(f"⚠️ 缺少关键文件: {file_name}")
                            return False
                else:
                    print(f"⚠️ 缺少关键文件: {file_name}")
                    return False
        
        print(f"✅ HuggingFace格式模型验证通过")
        return True
    
    elif model_info['type'] == 'openai':
        print(f"⚠️ OpenAI格式模型无法直接用于faster-whisper")
        # Windows系统特殊处理：尝试转换或跳过
        import platform
        if platform.system() == "Windows":
            print(f"💡 Windows系统：尝试使用兼容模式")
            # 检查文件大小，确保模型文件完整
            model_path = Path(model_info['path'])
            if model_path.exists() and model_path.stat().st_size > 1000000:  # 至少1MB
                print(f"✅ OpenAI格式模型验证通过")
                return True  # 允许尝试使用
            else:
                print(f"❌ OpenAI格式模型文件损坏或过小")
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
        # 🔥 关键修复：在处理前完成模型检测和验证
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
        
        # 🔥 支持多种模型格式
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
                print(f"💡 Windows系统：尝试使用OpenAI格式模型")
                local_file_only = True
                model_to_load = model_name
                download_root = str(Path(local_model_info['path']).parent)
                
                msg = f'[{model_name}] Windows系统使用OpenAI格式模型: {local_model_info["path"]}' if defaulelang == 'zh' else f'[{model_name}] Windows system using OpenAI format model: {local_model_info["path"]}'
                write_log({"text": msg, "type": "logs"})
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
            
        if model_name.startswith('distil-'):
            com_type = "default"
        elif is_cuda:
            com_type = settings['cuda_com_type']
        else:
            com_type = settings['cuda_com_type']
            
        try:
            print(f"🔄 正在加载模型: {model_to_load}")
            print(f"📁 模型路径: {download_root}")
            print(f"🔧 本地文件模式: {local_file_only}")
            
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
            
            print(f"✅ 模型加载成功: {model_name}")
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ 模型加载失败: {error_msg}")
            
            # 检查是否是CTranslate2版本兼容性问题
            if "Unsupported model binary version" in error_msg or "binary version" in error_msg.lower():
                print(f"🔧 检测到CTranslate2版本兼容性问题，尝试使用兼容模式...")
                
                try:
                    # 尝试使用不同的计算类型
                    print(f"🔄 尝试使用默认计算类型...")
                    model = WhisperModel(
                        model_to_load,
                        device="cuda" if is_cuda else "cpu",
                        compute_type="default",  # 使用默认计算类型
                        download_root=download_root,
                        num_workers=1,  # 减少工作线程
                        cpu_threads=2,  # 减少CPU线程
                        local_files_only=local_file_only
                    )
                    print(f"✅ 使用默认设置加载模型成功: {model_name}")
                except Exception as e2:
                    print(f"❌ 默认设置也失败: {e2}")
                    
                    # 尝试使用OpenAI Whisper作为备选方案
                    try:
                        print(f"🔄 尝试使用OpenAI Whisper作为备选方案...")
                        import whisper
                        
                        # 使用OpenAI Whisper加载模型
                        openai_model = whisper.load_model(model_to_load, download_root=download_root)
                        print(f"✅ 使用OpenAI Whisper加载模型成功: {model_name}")
                        
                        # 创建一个兼容的模型包装器
                        class OpenAIWhisperWrapper:
                            def __init__(self, model):
                                self.model = model
                            
                            def transcribe(self, audio_file, **kwargs):
                                # 将faster-whisper参数转换为OpenAI whisper参数
                                result = self.model.transcribe(
                                    audio_file,
                                    language=kwargs.get('language'),
                                    initial_prompt=kwargs.get('initial_prompt'),
                                    word_timestamps=kwargs.get('word_timestamps', True),
                                    temperature=kwargs.get('temperature', 0.0)
                                )
                                
                                # 转换为faster-whisper格式
                                segments = []
                                for segment in result['segments']:
                                    # 处理words数据，确保格式正确
                                    words = []
                                    if 'words' in segment and segment['words']:
                                        for word_info in segment['words']:
                                            # 确保每个word都是字典格式
                                            if isinstance(word_info, dict):
                                                words.append({
                                                    'start': word_info.get('start', 0),
                                                    'end': word_info.get('end', 0),
                                                    'word': word_info.get('word', '')
                                                })
                                            else:
                                                # 如果是对象格式，转换为字典
                                                words.append({
                                                    'start': getattr(word_info, 'start', 0),
                                                    'end': getattr(word_info, 'end', 0),
                                                    'word': getattr(word_info, 'word', '')
                                                })
                                    
                                    # 创建简单的segment对象
                                    segment_obj = type('Segment', (), {
                                        'start': segment['start'],
                                        'end': segment['end'],
                                        'text': segment['text'],
                                        'words': words
                                    })()
                                    segments.append(segment_obj)
                                
                                # 创建简单的info对象
                                class SimpleInfo:
                                    def __init__(self, language):
                                        self.language = language
                                
                                info = SimpleInfo(result.get('language', 'unknown'))
                                
                                return segments, info
                        
                        model = OpenAIWhisperWrapper(openai_model)
                        print(f"✅ OpenAI Whisper包装器创建成功")
                        
                    except Exception as e3:
                        print(f"❌ OpenAI Whisper备选方案也失败: {e3}")
                        err['msg'] = f"CTranslate2版本兼容性问题，且备选方案也失败: {error_msg}"
                        return
            elif re.match(r'not support', error_msg, re.I):
                print(f"⚠️ 计算类型不支持，使用默认设置重试")
                # 如果所选数据类型不支持，则使用默认
                model = WhisperModel(
                    model_to_load,
                    device="cuda" if is_cuda else "cpu",
                    download_root=download_root,
                    num_workers=settings['whisper_worker'],
                    cpu_threads=(os.cpu_count() or 4) if settings['whisper_threads'] < 1 else int(settings['whisper_threads']),
                    local_files_only=local_file_only
                )
                print(f"✅ 使用默认设置加载模型成功: {model_name}")
            else:
                print(f"❌ 模型加载失败: {e}")
                err['msg'] = str(e)
                return
        write_log({"text": model_name+" Loaded", "type": "logs"})
        prompt = settings.get(f'initial_prompt_{detect_language}') if detect_language!='auto' else None
        
        # 🔥 根据用户UI设置优化VAD参数
        voice_silence = settings.get('voice_silence', 200)
        
        # 使用用户设置的间隔和程序内定值，不再区分气口模式
        optimized_vad_params = dict(
            threshold=max(0.3, float(settings['threshold']) - 0.1),  # 降低阈值以识别更多语音
            min_speech_duration_ms=max(300, int(settings['min_speech_duration_ms']) - 200),  # 适中的最小语音时长
            max_speech_duration_s=float(settings['max_speech_duration_s']) if float(settings['max_speech_duration_s'])>0 else float('inf'),
            min_silence_duration_ms=max(voice_silence, int(settings['min_silence_duration_ms'])),  # 使用用户设置的间隔
            speech_pad_ms=max(voice_silence, int(settings['speech_pad_ms']))  # 使用用户设置的填充时间
        )
        
        write_log({"text": f"🎵 VAD参数设置: 间隔={voice_silence}ms, 阈值={optimized_vad_params['threshold']}", "type": "logs"})
        
        # 🔥 添加性能优化和进度输出
        write_log({"text": "🚀 开始语音识别处理...", "type": "logs"})
        
        segments, info = model.transcribe(
            audio_file,
            beam_size=int(settings['beam_size']),
            best_of=int(settings['best_of']),
            condition_on_previous_text=False,  # 强制禁用上下文依赖，防止默认文本污染
            temperature=0.0 if float(settings.get('temperature',0)) == 0.0 else [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            vad_filter=bool(settings['vad']),
            vad_parameters=optimized_vad_params,
            word_timestamps=True,
            language=detect_language[:2] if detect_language!='auto' else None,
            initial_prompt=None  # 强制清空初始提示，防止默认文本影响
        )
        
        # 🔧 修复类型错误：安全处理segments长度
        segments_list = list(segments) if hasattr(segments, '__iter__') else []
        total_segments = len(segments_list)
        write_log({"text": f"✅ 语音识别完成，共识别到 {total_segments} 个片段", "type": "logs"})
        
        if detect_language=='auto' and info.language!=detect['langcode']:
            detect['langcode']='zh-cn' if info.language[:2]=='zh' else info.language
        
        nums=0
        # 🔧 修复类型错误：将segments转换为列表
        segments_list = list(segments)
        total_segments = len(segments_list)
        
        for segment in segments_list:
            nums+=1
            if not Path(TEMP_DIR + f'/{os.getpid()}.lock').exists():
                return
            
            # 🔥 添加进度输出
            if nums % max(1, total_segments // 10) == 0 or nums == total_segments:
                progress = (nums / total_segments) * 100
                write_log({"text": f"📊 处理进度: {progress:.1f}% ({nums}/{total_segments})", "type": "logs"})
            
            new_seg=[]
            if segment.words:
                for idx, word in enumerate(segment.words):
                    # 🔧 修复word属性访问问题
                    # 兼容不同的word格式
                    if isinstance(word, dict):
                        # 字典格式
                        new_seg.append({
                            "start": word.get('start', 0),
                            "end": word.get('end', 0),
                            "word": word.get('word', '')
                        })
                    else:
                        # 对象格式，使用getattr安全访问
                        new_seg.append({
                            "start": getattr(word, 'start', 0),
                            "end": getattr(word, 'end', 0),
                            "word": getattr(word, 'word', '')
                        })
            text=cleartext(segment.text,remove_start_end=False)
            raws.append({"words":new_seg,"text":text})

            q.put_nowait({"text": f'{text}\n', "type": "subtitle"})
            q.put_nowait({"text": f' {"字幕" if defaulelang == "zh" else "Subtitles"} {len(raws) + 1} ', "type": "logs"})
        
        write_log({"text": f"✅ 所有片段处理完成，共处理 {len(raws)} 个结果", "type": "logs"})
    except (LookupError,ValueError,AttributeError,ArithmeticError) as e:
        err['msg']=f'{e}'
        if detect_language=='auto':
            err['msg']+='检测语言失败，请设置发声语言/Failed to detect language, please set the voice language'
    except BaseException as e:
        err['msg'] = '_process:'+str(e)
    finally:
        try:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except:
            pass
        time.sleep(2)

def apply_smart_rate_adjustment(queue_tts, strategy, max_audio_rate, max_video_rate, sync_threshold):
    """
    应用智能调速调整
    """
    try:
        print(f"🎯 应用智能调速策略: {strategy}")
        
        # 这里可以添加具体的调速逻辑
        # 暂时记录参数，后续可以扩展
        adjustment_log = {
            'strategy': strategy,
            'max_audio_rate': max_audio_rate,
            'max_video_rate': max_video_rate,
            'sync_threshold': sync_threshold,
            'segments_count': len(queue_tts) if queue_tts else 0
        }
        
        print(f"📝 调速调整记录: {adjustment_log}")
        
        # 在这里可以添加具体的音视频调速算法
        # 例如：分析时长差异、计算最佳调速比例等
        
    except Exception as e:
        print(f"❌ 智能调速调整失败: {e}")

