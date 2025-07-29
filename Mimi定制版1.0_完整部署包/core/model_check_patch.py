
def unified_check_model_exists(model_name: str, recogn_type: int) -> bool:
    """
    统一的模型存在检查函数
    确保GUI和任务执行时使用相同的检查逻辑
    """
    from pathlib import Path
    from videotrans.configure import config
    from videotrans.recognition import OPENAI_WHISPER, FASTER_WHISPER
    
    if recogn_type == OPENAI_WHISPER:
        # 检查 .pt 文件
        pt_file = Path(config.ROOT_DIR) / "models" / f"{model_name}.pt"
        if pt_file.exists() and pt_file.stat().st_size > 1024:
            print(f"[OK] 找到OpenAI Whisper模型: {pt_file}")
            return True
        else:
            print(f"[WARN] OpenAI Whisper模型不存在: {pt_file}")
            return False
            
    elif recogn_type == FASTER_WHISPER:
        # 检查 Faster-Whisper 模型目录
        models_dir = Path(config.ROOT_DIR) / "models"
        
        possible_patterns = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        ]
        
        if model_name == 'large-v3-turbo':
            possible_patterns = [
                f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                f"models--Systran--faster-whisper-{model_name}",
                f"models--systran--faster-whisper-{model_name}",
            ]
        
        for pattern in possible_patterns:
            model_dir = models_dir / pattern
            if model_dir.exists():
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                    print(f"[OK] 找到Faster-Whisper模型: {model_dir}")
                    return True
                    
        print(f"[WARN] 未找到Faster-Whisper模型: {model_name}")
        return False
    
    return False
