# 模型配置文件
# 强制使用本地模型，避免下载

import os
from pathlib import Path

def setup_local_model_config():
    """设置本地模型配置"""
    # 设置离线模式
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['HF_DATASETS_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    
    # 设置模型路径
    models_dir = Path("models")
    if models_dir.exists():
        os.environ['WHISPER_MODEL_PATH'] = str(models_dir)
        print(f"[OK] 模型路径已设置: {models_dir}")
    
    return True

# 自动执行配置
setup_local_model_config()
