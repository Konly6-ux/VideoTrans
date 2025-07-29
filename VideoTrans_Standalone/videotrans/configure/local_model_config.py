
# Mimi定制版 本地模型优化配置
# 此配置优先使用本地已下载的模型，避免重复下载

import os
from pathlib import Path

# 模型检测函数
def get_available_local_models():
    """获取本地可用的模型列表"""
    models_dir = Path("models")
    available_models = []
    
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
            available_models.append(model_name)
    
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
                    if model_name not in available_models:
                        available_models.append(model_name)
                    break
    
    return available_models

# 获取本地可用模型
LOCAL_MODELS = get_available_local_models()

# 推荐的模型顺序（性能从快到慢）
RECOMMENDED_ORDER = [
    "large-v3-turbo",  # 最快的大模型
    "large-v3",        # 精度高的大模型
    "medium",          # 平衡选择
    "small",           # 轻量选择
    "base",            # 基础选择
    "tiny"             # 最小模型
]

# 根据本地可用性重新排序
OPTIMAL_MODEL_LIST = []
for model in RECOMMENDED_ORDER:
    if model in LOCAL_MODELS:
        OPTIMAL_MODEL_LIST.append(model)

# 添加其他可能的模型
for model in LOCAL_MODELS:
    if model not in OPTIMAL_MODEL_LIST:
        OPTIMAL_MODEL_LIST.append(model)

print(f"[AIM] 本地可用模型: {LOCAL_MODELS}")
print(f"[FAST] 推荐使用顺序: {OPTIMAL_MODEL_LIST}")

# 设置默认模型为最优选择
DEFAULT_MODEL = OPTIMAL_MODEL_LIST[0] if OPTIMAL_MODEL_LIST else "large-v3-turbo"
print(f"[START] 默认推荐模型: {DEFAULT_MODEL}")
