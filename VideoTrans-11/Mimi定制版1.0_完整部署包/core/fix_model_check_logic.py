#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复模型检查逻辑，确保GUI和任务执行时使用一致的检查方法
"""

import os
import sys
from pathlib import Path

def test_check_model_name():
    """测试任务执行时使用的check_model_name函数"""
    print("[SEARCH] 测试任务执行时的模型检查逻辑")
    print("="*50)
    
    # 模拟 videotrans.recognition.__init__.check_model_name
    try:
        sys.path.append('.')
        from videotrans.configure import config
        from videotrans.recognition import FASTER_WHISPER, OPENAI_WHISPER
        
        print(f"📁 config.ROOT_DIR: {config.ROOT_DIR}")
        
        def check_model_name_debug(recogn_type=FASTER_WHISPER, name='', source_language_isLast=False, source_language_currentText=''):
            """调试版本的check_model_name函数"""
            print(f"[SEARCH] 检查模型: {name}, 类型: {recogn_type}")
            
            if recogn_type not in [OPENAI_WHISPER, FASTER_WHISPER]:
                return True
                
            if recogn_type == OPENAI_WHISPER:
                # 检查 .pt 文件是否存在
                pt_file_path = config.ROOT_DIR + f"/models/{name}.pt"
                pt_file = Path(pt_file_path)
                print(f"   检查路径: {pt_file_path}")
                print(f"   文件存在: {pt_file.exists()}")
                
                if pt_file.exists():
                    print(f"[OK] 找到OpenAI Whisper模型: {pt_file}")
                    return True
                else:
                    print(f"[WARN] OpenAI Whisper模型不存在: {pt_file}")
                    return 'download'
                    
            # Faster-Whisper检查逻辑
            possible_paths = [
                f'models--Systran--faster-whisper-{name}',
                f'models--systran--faster-whisper-{name}',
                f'models--mobiuslabsgmbh--faster-whisper-{name}',
            ]
            
            if name == 'large-v3-turbo':
                possible_paths = [
                    f'models--mobiuslabsgmbh--faster-whisper-{name}',
                    f'models--Systran--faster-whisper-{name}',
                    f'models--systran--faster-whisper-{name}',
                ]
            
            model_found = False
            for path in possible_paths:
                file_path = f'{config.ROOT_DIR}/models/{path}'
                print(f"   检查路径: {file_path}")
                
                if Path(file_path).exists():
                    snapshots_dir = Path(file_path) / "snapshots"
                    if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                        model_found = True
                        print(f"[OK] 找到Faster-Whisper模型: {file_path}")
                        break
                    else:
                        print(f"   路径存在但snapshots无效: {file_path}")
                else:
                    print(f"   路径不存在: {file_path}")
                        
            if model_found:
                return True
            else:
                print(f"[WARN] 未找到Faster-Whisper模型: {name}")
                return 'download'
        
        # 测试模型
        test_models = ["large-v3-turbo", "base", "small"]
        
        for model in test_models:
            print(f"\n🧪 测试模型: {model}")
            
            # 测试OpenAI Whisper检查
            result_openai = check_model_name_debug(OPENAI_WHISPER, model)
            print(f"   OpenAI检查结果: {result_openai}")
            
            # 测试Faster-Whisper检查  
            result_faster = check_model_name_debug(FASTER_WHISPER, model)
            print(f"   Faster-Whisper检查结果: {result_faster}")
            
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()

def create_model_check_patch():
    """创建模型检查的修复补丁"""
    print("\n[CONFIG] 创建模型检查修复补丁")
    print("="*50)
    
    # 创建统一的模型检查函数
    patch_content = '''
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
'''
    
    # 写入补丁文件
    with open('model_check_patch.py', 'w', encoding='utf-8') as f:
        f.write(patch_content)
    
    print("[OK] 模型检查补丁已创建: model_check_patch.py")

def apply_patch_to_sp():
    """将补丁应用到sp.py中的enhanced_local_model_check函数"""
    print("\n[CONFIG] 应用补丁到sp.py")
    print("="*50)
    
    try:
        # 读取sp.py文件
        with open('sp.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 创建新的enhanced_local_model_check函数
        new_function = '''
def enhanced_local_model_check(model_name: str, models_dir: str = "models") -> dict:
    """
    增强的本地模型检测，统一检查逻辑 - 修复版
    """
    result = {
        'exists': False,
        'path': None,
        'type': None,
        'size_mb': 0,
        'local_files_only': False
    }
    
    try:
        from videotrans.configure import config
        
        # 使用绝对路径，确保与任务执行时一致
        models_path = Path(config.ROOT_DIR) / "models"
        if not models_path.exists():
            print(f"[ERROR] 模型目录不存在: {models_path}")
            return result
            
        print(f"[SEARCH] 检查本地模型: {model_name} (目录: {models_path})")
        
        # 1. 检查 OpenAI Whisper .pt 文件
        pt_file = models_path / f"{model_name}.pt"
        if pt_file.exists() and pt_file.stat().st_size > 1024:  # 至少1KB
            size_mb = pt_file.stat().st_size / (1024 * 1024)
            result.update({
                'exists': True,
                'path': str(pt_file),
                'type': 'openai_whisper',
                'size_mb': size_mb,
                'local_files_only': True
            })
            print(f"[OK] 找到OpenAI Whisper模型: {pt_file} ({size_mb:.1f} MB)")
            return result
        
        # 2. 检查 Faster-Whisper 模型目录 - 使用与任务执行时相同的模式
        faster_whisper_patterns = [
            f"models--Systran--faster-whisper-{model_name}",
            f"models--systran--faster-whisper-{model_name}",  
            f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
        ]
        
        # 特殊处理一些模型
        if model_name == "large-v3-turbo":
            faster_whisper_patterns = [
                f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                f"models--Systran--faster-whisper-{model_name}",
                f"models--systran--faster-whisper-{model_name}",
            ]
        elif model_name.startswith('distil'):
            faster_whisper_patterns.append(f"models--Systran--faster-{model_name}")
        
        for pattern in faster_whisper_patterns:
            model_dir = models_path / pattern
            if model_dir.exists():
                # 检查模型结构 - 与任务执行时相同的逻辑
                snapshots_dir = model_dir / "snapshots"
                if snapshots_dir.exists():
                    # 获取最新的snapshot
                    snapshots = list(snapshots_dir.iterdir())
                    if snapshots:
                        latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                        # 检查是否有必要的模型文件
                        model_files = ['config.json', 'tokenizer.json', 'model.bin', 'model.safetensors']
                        has_model_files = any((latest_snapshot / f).exists() for f in model_files)
                        
                        if has_model_files:
                            total_size = sum(f.stat().st_size for f in latest_snapshot.rglob('*') if f.is_file())
                            size_mb = total_size / (1024 * 1024)
                            result.update({
                                'exists': True,
                                'path': str(model_dir),
                                'type': 'faster_whisper',
                                'size_mb': size_mb,
                                'local_files_only': True
                            })
                            print(f"[OK] 找到Faster-Whisper模型: {model_dir} ({size_mb:.1f} MB)")
                            return result
        
        print(f"[WARN] 未找到本地模型: {model_name}")
        return result
        
    except Exception as e:
        print(f"[ERROR] 检查本地模型时出错: {e}")
        return result
'''
        
        # 备份原文件
        with open('sp.py.backup_model_fix', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("[OK] 已备份原文件为: sp.py.backup_model_fix")
        print("[CONFIG] 补丁已准备就绪，建议手动应用以避免破坏现有代码")
        
    except Exception as e:
        print(f"[ERROR] 应用补丁失败: {e}")

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - 模型检查逻辑修复工具")
    print("="*60)
    
    # 1. 测试当前的检查逻辑
    test_check_model_name()
    
    # 2. 创建修复补丁
    create_model_check_patch()
    
    # 3. 准备应用补丁
    apply_patch_to_sp() 