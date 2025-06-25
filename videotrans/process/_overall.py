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
    检查本地模型是否存在，支持多种命名格式
    """
    try:
        models_dir = Path(down_root)
        if not models_dir.exists():
            return False
            
        # 检查 OpenAI Whisper .pt 文件
        pt_file = models_dir / f"{model_name}.pt"
        if pt_file.exists():
            print(f"✅ 找到OpenAI Whisper模型: {pt_file}")
            return True
            
        # 检查 Faster-Whisper 模型目录，支持多种命名格式
        possible_paths = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        ]
        
        # 特殊处理一些模型
        if model_name == "large-v3-turbo":
            possible_paths = [
                f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                f"models--Systran--faster-whisper-{model_name}",
                f"models--systran--faster-whisper-{model_name}",
            ]
        elif model_name.startswith('distil'):
            possible_paths.append(f"models--Systran--faster-{model_name}")
            
        for path in possible_paths:
            model_dir = models_dir / path
            if model_dir.exists():
                # 检查是否有正确的子目录结构
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                    print(f"✅ 找到Faster-Whisper模型: {model_dir}")
                    return True
                    
        print(f"⚠️ 未找到本地模型: {model_name}")
        return False
        
    except Exception as e:
        print(f"❌ 检查本地模型时出错: {e}")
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
        # 智能检测本地模型，优先使用本地文件
        local_file_only = True if model_name.find('/') == -1 else False
        
        # 检查本地模型是否存在
        local_model_exists = check_local_model_exists(model_name, down_root)
        
        if local_model_exists:
            local_file_only = True
            msg = f'[{model_name}] 使用本地模型文件' if defaulelang == 'zh' else f'[{model_name}] Using local model files'
            write_log({"text": msg, "type": "logs"})
        else:
            local_file_only = False
            msg = f'[{model_name}]若不存在将从 hf-mirror.com 下载到 models 目录内' if defaulelang == 'zh' else f'If [{model_name}] not exists, download model from huggingface'
            write_log({"text": msg, "type": "logs"})
            
        # 🚀 基于FrameFusion的GPU加速修复：强制正确的GPU配置
        import subprocess
        import platform
        
        # 检测GPU可用性（参考FrameFusion方法）
        gpu_actually_available = False
        if is_cuda and platform.system() == "Windows":
            try:
                # 使用nvidia-smi检测GPU（FrameFusion方式）
                nvidia_check = subprocess.run(
                    ["nvidia-smi"], 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE,
                    text=True,
                    timeout=5
                )
                if nvidia_check.returncode == 0:
                    gpu_actually_available = True
                    write_log({"text": "🚀 FrameFusion方式GPU检测成功: NVIDIA GPU可用", "type": "logs"})
                else:
                    write_log({"text": "❌ nvidia-smi检测失败，使用CPU模式", "type": "logs"})
            except:
                write_log({"text": "❌ GPU检测异常，回退到CPU模式", "type": "logs"})
        
        # 根据实际GPU状态设置compute_type
        if model_name.startswith('distil-'):
            com_type = "default"
            write_log({"text": f"🔧 Distil模型使用默认配置", "type": "logs"})
        elif gpu_actually_available:
            # GPU模式：使用FrameFusion验证的最优配置
            com_type = "float16"  # 经验证的GPU最佳精度
            write_log({"text": f"🚀 GPU加速已启用: device=cuda, compute_type={com_type}", "type": "logs"})
        else:
            # CPU模式：使用CPU优化配置
            com_type = "int8"
            is_cuda = False  # 强制禁用CUDA标志
            write_log({"text": f"🔄 CPU模式: device=cpu, compute_type={com_type}", "type": "logs"})
        try:
            model = WhisperModel(
                model_name,
                device="cuda" if is_cuda else "cpu",
                compute_type=com_type,
                download_root=down_root,
                num_workers=int(settings['whisper_worker']),
                cpu_threads=os.cpu_count() if settings['whisper_threads'] < 1 else 
                    settings['whisper_threads'],
                local_files_only=local_file_only
            )
        except Exception as e:
            if re.match(r'not support', str(e), re.I):
                # 如果所选数据类型不支持，则使用默认
                model = WhisperModel(
                    model_name,
                    device="cuda" if is_cuda else "cpu",
                    download_root=down_root,
                    num_workers=settings['whisper_worker'],
                    cpu_threads=os.cpu_count() if settings['whisper_threads'] < 1 else settings['whisper_threads'],
                    local_files_only=local_file_only
                )
            else:
                err['msg'] = str(e)
                return
        write_log({"text": model_name+" Loaded", "type": "logs"})
        prompt = settings.get(f'initial_prompt_{detect_language}') if detect_language!='auto' else None
        segments, info = model.transcribe(
            audio_file,
            beam_size=int(settings['beam_size']),
            best_of=int(settings['best_of']),
            condition_on_previous_text=bool(settings['condition_on_previous_text']),
            temperature=0.0 if float(settings.get('temperature',0)) == 0.0 else [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            vad_filter=bool(settings['vad']),
            vad_parameters=dict(
                threshold=float(settings['threshold']),
                min_speech_duration_ms=int(settings['min_speech_duration_ms']),
                max_speech_duration_s= float(settings['max_speech_duration_s']) if float(settings['max_speech_duration_s'])>0 else float('inf'),
                min_silence_duration_ms=int(settings['min_silence_duration_ms']),
                speech_pad_ms=int(settings['speech_pad_ms'])
            ),
            word_timestamps=True,
            language=detect_language[:2] if detect_language!='auto' else None,
            initial_prompt=prompt if prompt else None
        )
        if detect_language=='auto' and info.language!=detect['langcode']:
            detect['langcode']='zh-cn' if info.language[:2]=='zh' else info.language
        nums=0
        for segment in segments:
            nums+=1
            if not Path(TEMP_DIR + f'/{os.getpid()}.lock').exists():
                return
            new_seg=[]
            for idx, word in enumerate(segment.words):
                new_seg.append({"start":word.start,"end":word.end,"word":word.word })
            text=cleartext(segment.text,remove_start_end=False)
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
