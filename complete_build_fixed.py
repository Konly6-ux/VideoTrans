#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的PyInstaller打包解决方案
确保所有依赖、配置文件和资源都被正确包含
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

def create_complete_spec():
    """创建完整的spec文件"""
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 收集所有需要的数据文件
datas = [
    ('mimi_custom', 'mimi_custom'),
    ('videotrans', 'videotrans'),
    ('ffmpeg', 'ffmpeg'),
    ('docs', 'docs'),
    ('logs', 'logs'),
    ('cache', 'cache'),
    ('output', 'output'),
    ('icon.ico', '.'),
    ('logo_banner.png', '.'),
    ('logo_large.png', '.'),
    ('logo_medium.png', '.'),
    ('logo_small.png', '.'),
    ('logo_icon.png', '.'),
    ('splash_screen.png', '.'),
    ('params.json.example', '.'),
    ('requirements_deployment.txt', '.'),
    ('LICENSE', '.'),
    ('README.md', '.'),
]

# 收集所有需要隐藏导入的模块
hiddenimports = [
    'videotrans',
    'videotrans.recognition',
    'videotrans.translator', 
    'videotrans.tts',
    'videotrans.configure',
    'videotrans.component',
    'videotrans.gui',
    'videotrans.mainwin',
    'videotrans.process',
    'videotrans.prompts',
    'videotrans.separate',
    'videotrans.styles',
    'videotrans.task',
    'videotrans.ui',
    'videotrans.util',
    'videotrans.winform',
    'mimi_custom',
    'mimi_custom.component',
    'mimi_custom.configure',
    'mimi_custom.gui',
    'mimi_custom.language',
    'mimi_custom.mainwin',
    'mimi_custom.process',
    'mimi_custom.prompts',
    'mimi_custom.recognition',
    'mimi_custom.separate',
    'mimi_custom.styles',
    'mimi_custom.task',
    'mimi_custom.translator',
    'mimi_custom.tts',
    'mimi_custom.ui',
    'mimi_custom.util',
    'mimi_custom.winform',
    'PyQt5',
    'PyQt5.QtCore',
    'PyQt5.QtGui',
    'PyQt5.QtWidgets',
    'PyQt5.QtMultimedia',
    'PyQt5.QtMultimediaWidgets',
    'requests',
    'urllib3',
    'certifi',
    'charset_normalizer',
    'idna',
    'whisper',
    'openai',
    'edge_tts',
    'google.cloud',
    'google.cloud.texttospeech',
    'azure.cognitiveservices.speech',
    'pydub',
    'moviepy',
    'ffmpeg',
    'numpy',
    'torch',
    'torchaudio',
    'transformers',
    'sentencepiece',
    'protobuf',
    'tiktoken',
    'tqdm',
    'colorama',
    'psutil',
    'threading',
    'multiprocessing',
    'concurrent.futures',
    'asyncio',
    'aiohttp',
    'websockets',
    'json',
    'yaml',
    'configparser',
    'logging',
    'datetime',
    'time',
    'os',
    'sys',
    'pathlib',
    'shutil',
    'subprocess',
    'tempfile',
    'zipfile',
    'tarfile',
    'gzip',
    'pickle',
    'sqlite3',
    'sqlalchemy',
    'pandas',
    'matplotlib',
    'seaborn',
    'plotly',
    'scipy',
    'scikit-learn',
    'opencv-python',
    'Pillow',
    'imageio',
    'imageio-ffmpeg',
    'librosa',
    'soundfile',
    'pyaudio',
    'webrtcvad',
    'pyannote.audio',
    'torchcrepe',
    'fairseq',
    'espnet',
    'espnet_model_zoo',
    'espnet2',
    'espnet2.bin',
    'espnet2.tasks',
    'espnet2.torch_utils',
    'espnet2.utils',
    'espnet2.utils.build_datamodule',
    'espnet2.utils.build_model',
    'espnet2.utils.build_optimizer',
    'espnet2.utils.build_scheduler',
    'espnet2.utils.build_trainer',
    'espnet2.utils.build_validator',
    'espnet2.utils.build_writer',
    'espnet2.utils.build_utils',
    'espnet2.utils.build_utils.build_datamodule',
    'espnet2.utils.build_utils.build_model',
    'espnet2.utils.build_utils.build_optimizer',
    'espnet2.utils.build_utils.build_scheduler',
    'espnet2.utils.build_utils.build_trainer',
    'espnet2.utils.build_utils.build_validator',
    'espnet2.utils.build_utils.build_writer',
    'espnet2.utils.build_utils.build_utils',
    'espnet2.utils.build_utils.build_utils.build_datamodule',
    'espnet2.utils.build_utils.build_utils.build_model',
    'espnet2.utils.build_utils.build_utils.build_optimizer',
    'espnet2.utils.build_utils.build_utils.build_scheduler',
    'espnet2.utils.build_utils.build_utils.build_trainer',
    'espnet2.utils.build_utils.build_utils.build_validator',
    'espnet2.utils.build_utils.build_utils.build_writer',
    'espnet2.utils.build_utils.build_utils.build_utils',
]

a = Analysis(
    ['sp.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Mimi定制版',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'
)
'''
    
    with open('complete_build.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("[OK] 完整spec文件已创建")

def ensure_config_files():
    """确保所有配置文件存在"""
    
    # 确保mimi_custom目录存在
    os.makedirs('mimi_custom', exist_ok=True)
    
    # 确保cfg.json存在
    if not os.path.exists('mimi_custom/cfg.json'):
        default_config = {
            "ai302_models": "gpt-4o-mini,gpt-4o,qwen-max,glm-4,yi-large,deepseek-chat,doubao-pro-128k,gemini-2.0-flash",
            "homedir": "",
            "lang": "",
            "is_queue": False,
            "Faster_Whisper_XXL": "",
            "crf": 25,
            "cuda_qp": False,
            "cuda_decode": False,
            "videoslow_hard": True,
            "preset": "fast",
            "ffmpeg_cmd": "",
            "aisendsrt": False,
            "video_codec": 264,
            "openaitts_model": "tts-1,tts-1-hd,gpt-4o-mini-tts",
            "openairecognapi_model": "whisper-1,gpt-4o-transcribe,gpt-4o-mini-transcribe",
            "chatgpt_model": "gpt-4.1,gpt-4o-mini,gpt-4o,gpt-4,gpt-4-turbo,gpt-4.5,o1,o1-pro,o3-mini,moonshot-v1-8k,deepseek-chat,deepseek-reasoner",
            "claude_model": "claude-3-5-sonnet-latest,claude-3-7-sonnet-latest,claude-3-5-haiku-latest",
            "azure_model": "gpt-4.1,gpt-4o,gpt-4o-mini,gpt-4,gpt-4.5-preview,o3-mini,o1,o1-mini",
            "localllm_model": "qwen:7b,moonshot-v1-8k,deepseek-chat",
            "zijiehuoshan_model": "",
            "model_list": "tiny,tiny.en,base,base.en,small,small.en,medium,medium.en,large-v1,large-v2,large-v3,large-v3-turbo,distil-whisper-small.en,distil-whisper-medium.en,distil-whisper-large-v2,distil-whisper-large-v3,distil-large-v3,whisper-jax-large-v3",
            "audio_rate": 3,
            "video_rate": 1.5,
            "sync_strategy": "intelligent",
            "sync_threshold": 0.5,
            "video_quality_priority": True,
            "audio_quality_priority": True,
            "video_goback": 1,
            "remove_silence": False,
            "remove_srt_silence": False,
            "remove_white_ms": 0,
            "force_edit_srt": True,
            "vad": True,
            "threshold": 0.4,
            "min_speech_duration_ms": 300,
            "max_speech_duration_s": 15,
            "min_silence_duration_ms": 150,
            "speech_pad_ms": 100,
            "overall_maxsecs": 15,
            "voice_silence": 200,
            "interval_split": 10,
            "bgm_split_time": 300,
            "trans_thread": 20,
            "aitrans_thread": 50,
            "retries": 2,
            "translation_wait": 0,
            "dubbing_wait": 0,
            "dubbing_thread": 5,
            "save_segment_audio": False,
            "countdown_sec": 120,
            "backaudio_volume": 0.8,
            "separate_sec": 600,
            "loop_backaudio": True,
            "cuda_com_type": "auto",
            "initial_prompt_zh-cn": "在每行末尾添加标点符号，在每个句子末尾添加标点符号。",
            "initial_prompt_zh-tw": "在每行末尾添加標點符號，在每個句子末尾添加標點符號。",
            "initial_prompt_en": "Add punctuation at the end of each line, and punctuation at the end of each sentence.",
            "initial_prompt_fr": "",
            "initial_prompt_de": "",
            "initial_prompt_ja": "",
            "initial_prompt_ko": "",
            "initial_prompt_ru": "",
            "initial_prompt_es": "",
            "initial_prompt_th": "",
            "initial_prompt_it": "",
            "initial_prompt_pt": "",
            "initial_prompt_vi": "",
            "initial_prompt_ar": "",
            "initial_prompt_tr": "",
            "initial_prompt_hi": "",
            "initial_prompt_hu": "",
            "initial_prompt_uk": "",
            "initial_prompt_id": "",
            "initial_prompt_ms": "",
            "initial_prompt_kk": "",
            "initial_prompt_cs": "",
            "initial_prompt_pl": "",
            "initial_prompt_nl": "",
            "initial_prompt_sv": "",
            "initial_prompt_he": "",
            "initial_prompt_bn": "",
            "initial_prompt_fil": "",
            "initial_prompt_fa": "",
            "whisper_threads": 0,
            "whisper_worker": 1,
            "beam_size": 5,
            "best_of": 5,
            "temperature": 0.0,
            "condition_on_previous_text": False,
            "fontsize": 16,
            "fontname": "黑体",
            "fontcolor": "&hffffff",
            "fontbordercolor": "&h000000",
            "subtitle_position": 2,
            "cjk_len": 20,
            "other_len": 60,
            "gemini_model": "gemini-2.5-flash-preview-04-17,gemini-2.5-flash-preview-05-20,gemini-2.5-pro-preview-05-06,gemini-2.0-flash,gemini-2.0-flash-lite,gemini-1.5-flash,gemini-1.5-pro,gemini-1.5-flash-8b",
            "llm_chunk_size": 3000,
            "zh_hant_s": True,
            "azure_lines": 100,
            "chattts_voice": "11,12,16,2222,4444,6653,7869,9999,5,13,14,1111,3333,4099,5099,5555,8888,6666,7777",
            "google_trans_newadd": "",
            "proxy": "",
            "refine3": False,
            "auto_align": False,
            "movie_mode": False,
            "preserve_timeline": True,
            "enhanced_vad": True,
            "background_music_filter": True,
            "dialogue_detection": True,
            "noise_reduction_level": 0.3,
            "min_dialogue_gap": 500,
            "max_dialogue_length": 30000,
            "smart_punctuation": True,
            "movie_genre": "general",
            "min_duration_ratio": 0.833,
            "max_stretch_ratio": 1.3,
            "max_compression_ratio": 1.5,
            "alignment_quality": "balanced",
            "preserve_audio_quality": True
        }
        
        with open('mimi_custom/cfg.json', 'w', encoding='utf-8') as f:
            json.dump(default_config, f, ensure_ascii=False, indent=2)
        
        print("[OK] 默认配置文件已创建")
    
    # 确保其他必要目录存在
    for dir_name in ['logs', 'cache', 'output', 'models']:
        os.makedirs(dir_name, exist_ok=True)
    
    print("[OK] 所有必要目录已确保存在")

def clean_build_dirs():
    """清理旧的构建目录"""
    for dir_name in ['dist', 'build']:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"[OK] 已清理 {dir_name} 目录")

def run_build():
    """执行打包"""
    try:
        print("[START] 开始执行PyInstaller打包...")
        
        # 使用spec文件打包
        result = subprocess.run([
            'python', '-m', 'PyInstaller', 
            '--noconfirm', 
            '--clean',
            'complete_build.spec'
        ], capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("[OK] 打包成功完成！")
            print(f"📁 输出目录: {os.path.abspath('dist')}")
            
            # 检查生成的文件
            dist_dir = Path('dist')
            if dist_dir.exists():
                exe_files = list(dist_dir.glob('*.exe'))
                if exe_files:
                    print(f"[PACKAGE] 生成的exe文件: {exe_files[0].name}")
                    print(f"📏 文件大小: {exe_files[0].stat().st_size / (1024*1024):.2f} MB")
                else:
                    print("[WARN] 未找到生成的exe文件")
        else:
            print("[ERROR] 打包失败！")
            print("错误输出:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"[ERROR] 打包过程中出现异常: {e}")
        return False
    
    return True

def create_run_script():
    """创建运行脚本"""
    run_script = '''@echo off
echo 正在启动Mimi定制版...
cd /d "%~dp0"
if exist "Mimi定制版.exe" (
    "Mimi定制版.exe"
) else (
    echo 错误：未找到Mimi定制版.exe文件
    pause
)
'''
    
    with open('dist/启动Mimi定制版.bat', 'w', encoding='gbk') as f:
        f.write(run_script)
    
    print("[OK] 运行脚本已创建")

def main():
    """主函数"""
    print("[CONFIG] 开始完整的打包流程...")
    
    # 1. 确保配置文件存在
    ensure_config_files()
    
    # 2. 清理旧的构建目录
    clean_build_dirs()
    
    # 3. 创建完整的spec文件
    create_complete_spec()
    
    # 4. 执行打包
    if run_build():
        # 5. 创建运行脚本
        create_run_script()
        
        print("\n[SUCCESS] 打包流程完成！")
        print("📋 使用说明:")
        print("1. 将models文件夹复制到dist目录下")
        print("2. 双击'启动Mimi定制版.bat'或直接运行exe文件")
        print("3. 程序会自动创建必要的配置文件和目录")
    else:
        print("\n[ERROR] 打包失败，请检查错误信息")

if __name__ == "__main__":
    main() 