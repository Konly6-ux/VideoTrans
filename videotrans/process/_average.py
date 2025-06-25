import json
import os
import re
import tempfile
import time
from pathlib import Path

import torch
import zhconv
from faster_whisper import WhisperModel
from pydub import AudioSegment

from videotrans.util.tools import ms_to_time_string,  vail_file, cleartext


def run(raws, err,detect, *, model_name, is_cuda, detect_language, audio_file, q, settings,
        TEMP_DIR, ROOT_DIR, defaulelang,proxy=None):
    os.chdir(ROOT_DIR)

    def write_log(jsondata):
        try:
            q.put_nowait(jsondata)
        except:
            pass

    tmp_path =  Path(tempfile.gettempdir()+f'/recogn_{time.time()}')
    tmp_path.mkdir(parents=True, exist_ok=True)
    tmp_path = tmp_path.as_posix()

    nonslient_file = f'{tmp_path}/detected_voice.json'
    normalized_sound = AudioSegment.from_wav(audio_file)
    if vail_file(nonslient_file):
        nonsilent_data = json.load(open(nonslient_file, 'r'))
    else:
        nonsilent_data = _shorten_voice_old(normalized_sound, settings)
        with open(nonslient_file, 'w') as f:
            f.write(json.dumps(nonsilent_data))

    total_length = len(nonsilent_data)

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
    # 如果不存在 / ，则是本地模型
    local_file_only = False #True if model_name.find('/') == -1 else False
    
    down_root = ROOT_DIR + "/models"
    msg = f'[{model_name}]若不存在将从 hf-mirror.com 下载到 models 目录内' if defaulelang == 'zh' else f'If [{model_name}] not exists, download model from huggingface'
    write_log({"text": msg, "type": "logs"})
    
    
    
    try:
        model = WhisperModel(
            model_name,
            device="cuda" if is_cuda else "cpu",
            compute_type=com_type,
            download_root=down_root,
            local_files_only=local_file_only)
    except Exception as e:
        if re.match(r'not support', str(e), re.I):
            model = WhisperModel(
                model_name,
                device="cuda" if is_cuda else "cpu",
                download_root=down_root,
                local_files_only=local_file_only)
        else:
            err['msg'] = str(e)
            return
    write_log({"text": model_name+" Loaded", "type": "logs"})
    prompt = settings.get(f'initial_prompt_{detect_language}') if detect_language!='auto' else None
    try:
        last_detect=detect_language
        for i, duration in enumerate(nonsilent_data):
            if not Path(TEMP_DIR + f'/{os.getpid()}.lock').exists():
                return
            start_time, end_time, buffered = duration
            chunk_filename = tmp_path + f"/c{i}_{start_time // 1000}_{end_time // 1000}.wav"
            audio_chunk = normalized_sound[start_time:end_time]
            audio_chunk.export(chunk_filename, format="wav")

            text = ""
            segments, info = model.transcribe(chunk_filename,
                                           beam_size=settings['beam_size'],
                                           best_of=settings['best_of'],
                                           condition_on_previous_text=settings[
                                               'condition_on_previous_text'],
                                           temperature=0.0 if settings['temperature'] == 0 else [0.0, 0.2,
                                                                                                 0.4,
                                                                                                 0.6, 0.8,
                                                                                                 1.0],
                                           vad_filter=False,
                                           language=detect_language[:2] if detect_language!='auto' else None,
                                           initial_prompt=prompt if prompt else None
                                           )
            if last_detect=='auto':
                detect['langcode']='zh-cn' if info.language[:2]=='zh' else info.language
                last_detect=detect['langcode']
            for t in segments:
                text += t.text + " "

            text = re.sub(r'&#\d+;', '', text.replace('&#39;', "'")).strip()

            if not text or re.match(r'^[，。、？‘’“”；：（｛｝【】）:;"\'\s \d`!@#$%^&*()_+=.,?/\\-]*$', text):
                continue

            if detect['langcode'][:2] == 'zh' and settings['zh_hant_s']:
                text = zhconv.convert(text, 'zh-hans')

            start = ms_to_time_string(ms=start_time)
            end = ms_to_time_string(ms=end_time)
            text=cleartext(text)
            srt_line = {
                "line": len(raws) + 1,
                "time": f"{start} --> {end}",
                "text": text,
                "start_time":start_time,
                "end_time":end_time,
                "startraw":start,
                "endraw":end
            }
            raws.append(srt_line)
            write_log({"text": f"{srt_line['line']}\n{srt_line['time']}\n{srt_line['text']}\n\n", "type": "subtitle"})
            write_log({"text": f" {srt_line['line']}/{total_length}", "type": "logs"})
    except (LookupError,ValueError,AttributeError,ArithmeticError) as e:
        err['msg']=f'{e}'
        if detect_language=='auto':
            err['msg']+='检测语言失败，请设置发声语言/Failed to detect language, please set the voice language'
    except BaseException as e:
        err['msg'] = str(e)
    finally:
        try:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except:
            pass


# split audio by silence
def _shorten_voice_old(normalized_sound, settings):
    max_interval = int(float(settings.get('interval_split',1))) * 1000
    nonsilent_data = []
    import math
    maxlen=math.ceil(len(normalized_sound)/max_interval)
    for i in range(maxlen):
        if i<maxlen-1:
            end_time=i*max_interval+max_interval
            start_time=i*max_interval
        else:
            end_time=len(normalized_sound)
            start_time=i*max_interval
        nonsilent_data.append((start_time, end_time, False))
    return nonsilent_data
