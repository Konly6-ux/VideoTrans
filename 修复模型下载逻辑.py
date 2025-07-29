#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复模型下载逻辑
解决字幕文件处理模式下仍然触发模型下载的问题
"""

import os
import sys
import shutil
import time
from pathlib import Path

def backup_original_file():
    """备份原始文件"""
    original_file = "sp.py"
    backup_file = f"sp.py.backup_model_fix_{int(time.time())}"
    
    if os.path.exists(original_file):
        shutil.copy2(original_file, backup_file)
        print(f"✅ 已备份原始文件: {backup_file}")
        return backup_file
    return None

def create_fixed_optimize_model_settings():
    """创建修复后的optimize_model_settings函数"""
    
    fixed_code = '''def optimize_model_settings():
    """优化模型设置，确保优先使用本地模型 - 修复版"""
    try:
        # [HOT] 新增：强制启用本地模型优先模式
        force_local_model_usage()
        
        # 设置环境变量强制使用本地模型
        os.environ['mimi_custom_USE_LOCAL_MODELS'] = '1'
        
        # [FIX] 修复：只在需要时才检测和显示本地模型
        # 不主动触发模型下载，让用户选择处理模式后再决定
        print("\\n[AIM] 本地模型优化设置:")
        print("   - 已启用本地模型优先模式")
        print("   - 程序将优先使用已下载的模型文件")
        print("   - 建议使用 Faster-Whisper(本地) 识别方式")
        print("   - [FIX] 模型检测将在用户选择处理模式后进行")
        
        return True
        
    except Exception as e:
        print(f"[WARN] 模型优化设置失败: {e}")
        return False
'''
    
    return fixed_code

def create_fixed_detect_local_models():
    """创建修复后的detect_local_models函数"""
    
    fixed_code = '''def detect_local_models():
    """检测本地可用的模型并显示信息 - 修复版"""
    try:
        models_dir = Path("models")
        local_models = []
        model_info = []
        
        if not models_dir.exists():
            print("[WARN] models目录不存在")
            return [], []
        
        print("[SEARCH] 检测本地模型文件...")
        
        # 检查 OpenAI Whisper .pt 文件
        pt_files = {
            "tiny": "tiny.pt",
            "base": "base.pt", 
            "small": "small.pt",
            "medium": "medium.pt",
            "large-v3": "large-v3.pt",
            "large-v3-turbo": "large-v3-turbo.pt"
        }
        
        for model_name, pt_file in pt_files.items():
            pt_path = models_dir / pt_file
            if pt_path.exists() and pt_path.stat().st_size > 1024 * 100:  # 至少100KB
                size_mb = pt_path.stat().st_size / (1024*1024)
                local_models.append(model_name)
                model_info.append(f"   [OK] {model_name} (OpenAI格式, {size_mb:.1f} MB)")
                print(f"[OK] 检测到OpenAI Whisper模型: {model_name}")
        
        # 检查 Faster-Whisper 模型目录 - 更全面的检测
        faster_models = {
            "tiny": ["models--systran--faster-whisper-tiny", 
                    "models--Systran--faster-whisper-tiny",
                    "models--mobiuslabsgmbh--faster-whisper-tiny"],
            "base": ["models--Systran--faster-whisper-base",
                    "models--systran--faster-whisper-base",
                    "models--mobiuslabsgmbh--faster-whisper-base"], 
            "small": ["models--Systran--faster-whisper-small",
                     "models--systran--faster-whisper-small",
                     "models--mobiuslabsgmbh--faster-whisper-small"],
            "medium": ["models--Systran--faster-whisper-medium",
                      "models--systran--faster-whisper-medium",
                      "models--mobiuslabsgmbh--faster-whisper-medium"],
            "large-v3": ["models--Systran--faster-whisper-large-v3",
                        "models--systran--faster-whisper-large-v3",
                        "models--mobiuslabsgmbh--faster-whisper-large-v3"],
            "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                              "models--Systran--faster-whisper-large-v3-turbo",
                              "models--systran--faster-whisper-large-v3-turbo"]
        }
        
        # 检查多个可能的路径
        search_paths = [
            models_dir,  # 直接在models目录
            models_dir / "large-v3-turbo",  # 在子目录中
            models_dir / ".locks",  # 在.locks目录中
        ]
        
        for model_name, possible_dirs in faster_models.items():
            for search_path in search_paths:
                if not search_path.exists():
                    continue
                
                for dir_name in possible_dirs:
                    model_dir = search_path / dir_name
                    if model_dir.exists():
                        snapshots_dir = model_dir / "snapshots"
                        if snapshots_dir.exists():
                            # 检查snapshots目录是否有内容
                            snapshots = list(snapshots_dir.iterdir())
                            if snapshots:
                                # 检查最新的snapshot是否有必要的模型文件
                                latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                                required_files = ['config.json', 'tokenizer.json']
                                has_required = all((latest_snapshot / f).exists() for f in required_files)
                                
                                if has_required:
                                    if model_name not in local_models:
                                        # 计算模型大小
                                        total_size = sum(f.stat().st_size for f in latest_snapshot.rglob('*') if f.is_file())
                                        size_mb = total_size / (1024 * 1024)
                                        
                                        local_models.append(model_name)
                                        model_info.append(f"   [FAST] {model_name} (Faster-Whisper格式, {size_mb:.1f} MB)")
                                        print(f"[OK] 检测到Faster-Whisper模型: {model_name}")
                                    break
                else:
                    continue
                break
        
        if local_models:
            print(f"[PACKAGE] 本地可用模型总数: {len(local_models)}")
            for info in model_info:
                print(info)
            
            # 推荐使用顺序
            if "large-v3-turbo" in local_models:
                print("[AIM] 推荐使用: large-v3-turbo (精度高且速度快)")
            elif "large-v3" in local_models:
                print("[AIM] 推荐使用: large-v3 (精度最高)")
            elif "medium" in local_models:
                print("[AIM] 推荐使用: medium (平衡选择)")
            elif "small" in local_models:
                print("[AIM] 推荐使用: small (速度优先)")
            elif "base" in local_models:
                print("[AIM] 推荐使用: base (基础功能)")
            elif "tiny" in local_models:
                print("[AIM] 推荐使用: tiny (最快速度)")
            
            print("\\n[TIP] 建议在程序中选择对应的识别方式:")
            print("   - OpenAI格式模型 → 选择 'OpenAI-Whisper(本地)'")
            print("   - Faster-Whisper 格式模型 → 选择 'Faster-Whisper(本地)'")
        else:
            print("[WARN] 未检测到本地模型文件")
            print("[TIP] 字幕文件处理模式不需要语音识别模型")
        
        return local_models, model_info
        
    except Exception as e:
        print(f"[ERROR] 检测本地模型失败: {e}")
        return [], []
'''
    
    return fixed_code

def create_fixed_environment_check():
    """创建修复后的环境检查逻辑"""
    
    fixed_code = '''    def check_environment_before_processing(self):
        """检查处理环境 - 修复版，根据处理模式决定是否检查模型"""
        try:
            errors = []
            
            # [FIX] 首先检查用户选择的处理模式
            processing_mode = self.get_processing_mode()
            
            if processing_mode == "subtitle_mode":
                # 字幕文件处理模式 - 不需要语音识别模型
                self.log("[INFO] 字幕文件处理模式，跳过语音识别模型检查")
                
                # 只检查基本环境
                ffmpeg_ok = self.check_ffmpeg_available()
                if not ffmpeg_ok:
                    self.log("[WARN] FFmpeg未找到，尝试自动配置...")
                    if self.auto_setup_ffmpeg():
                        self.log("[OK] FFmpeg配置成功")
                    else:
                        errors.append("FFmpeg配置失败，请手动安装")
                
                # 检查输出目录
                if hasattr(self, 'current_output_dir') and self.current_output_dir:
                    output_dir = Path(self.current_output_dir)
                    if not output_dir.exists():
                        output_dir.mkdir(parents=True, exist_ok=True)
                        self.log(f"📁 创建输出目录: {output_dir}")
                else:
                    self.log("[WARN] 未设置输出目录")
                
                return len(errors) == 0, errors
                
            else:
                # 视频/音频处理模式 - 需要检查语音识别模型
                self.log("[INFO] 视频/音频处理模式，检查语音识别模型...")
                
                # 1. 检查语音识别模型
                recognition_model = self.recognition_combo.currentText() if hasattr(self, 'recognition_combo') else ''
                if 'Faster-Whisper' in recognition_model or 'OpenAI-Whisper' in recognition_model:
                    # 从界面获取当前选择的模型
                    if hasattr(self, 'recognition_submodel_combo') and self.recognition_submodel_combo.currentText():
                        model_display_name = self.recognition_submodel_combo.currentText()
                        model_name = self.get_real_model_name(model_display_name)
                        self.log(f"[AIM] 从界面获取模型: {model_display_name} -> {model_name}")
                    else:
                        # 回退到默认模型
                        model_name = 'large-v3-turbo'
                        self.log(f"[WARN] 界面未选择模型，使用默认模型: {model_name}")
                        
                    models_dir = Path("models")
                    
                    # 检查Faster-Whisper模型（HuggingFace格式）
                    faster_whisper_patterns = [
                        f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                        f"models--Systran--faster-whisper-{model_name}",
                        f"models--systran--faster-whisper-{model_name}"
                    ]
                    
                    model_found = False
                    for pattern in faster_whisper_patterns:
                        if (models_dir / pattern).exists():
                            self.log(f"[OK] 发现Faster-Whisper模型: {pattern}")
                            model_found = True
                            break
                    
                    # 如果Faster-Whisper模型不存在，检查OpenAI Whisper .pt文件
                    if not model_found:
                        model_file = models_dir / f"{model_name}.pt"
                        if model_file.exists():
                            self.log(f"[OK] 发现OpenAI Whisper模型: {model_name}.pt")
                            model_found = True
                    
                    if not models_dir.exists():
                        models_dir.mkdir(exist_ok=True)
                        self.log("📁 创建models目录")
                    
                    if not model_found:
                        # 自动下载模型
                        self.log(f"[WARN] 模型文件 {model_name} 不存在，开始自动下载...")
                        if self.auto_download_model(model_name):
                            self.log(f"[OK] 模型 {model_name} 下载成功")
                        else:
                            errors.append(f"模型 {model_name} 下载失败")
                
                # 2. 检查FFmpeg
                ffmpeg_ok = self.check_ffmpeg_available()
                if not ffmpeg_ok:
                    self.log("[WARN] FFmpeg未找到，尝试自动配置...")
                    if self.auto_setup_ffmpeg():
                        self.log("[OK] FFmpeg配置成功")
                    else:
                        errors.append("FFmpeg配置失败，请手动安装")
                
                # 3. 检查输出目录
                if hasattr(self, 'current_output_dir') and self.current_output_dir:
                    output_dir = Path(self.current_output_dir)
                    if not output_dir.exists():
                        output_dir.mkdir(parents=True, exist_ok=True)
                        self.log(f"📁 创建输出目录: {output_dir}")
                else:
                    self.log("[WARN] 未设置输出目录")
                
                return len(errors) == 0, errors
                
        except Exception as e:
            self.log(f"[ERROR] 环境检查失败: {e}")
            return False, [str(e)]
    
    def get_processing_mode(self):
        """获取当前处理模式"""
        try:
            # 检查是否有字幕文件输入
            if hasattr(self, 'source_edit') and self.source_edit.toPlainText().strip():
                # 检查输入内容是否包含字幕文件路径
                source_text = self.source_edit.toPlainText().strip()
                subtitle_extensions = ['.srt', '.ass', '.ssa', '.vtt', '.txt']
                
                for line in source_text.split('\\n'):
                    line = line.strip()
                    if line and any(line.lower().endswith(ext) for ext in subtitle_extensions):
                        return "subtitle_mode"
            
            # 检查是否有视频/音频文件输入
            if hasattr(self, 'source_edit') and self.source_edit.toPlainText().strip():
                source_text = self.source_edit.toPlainText().strip()
                media_extensions = ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', 
                                  '.mp3', '.wav', '.flac', '.aac', '.m4a', '.ogg']
                
                for line in source_text.split('\\n'):
                    line = line.strip()
                    if line and any(line.lower().endswith(ext) for ext in media_extensions):
                        return "media_mode"
            
            # 默认模式
            return "unknown_mode"
            
        except Exception as e:
            self.log(f"[WARN] 获取处理模式失败: {e}")
            return "unknown_mode"'''
    
    return fixed_code

def apply_model_download_fix():
    """应用模型下载逻辑修复"""
    print("🔧 开始修复模型下载逻辑...")
    
    # 备份原始文件
    backup_file = backup_original_file()
    
    # 读取原始文件
    with open("sp.py", 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换optimize_model_settings函数
    old_optimize = '''def optimize_model_settings():
    """优化模型设置，确保优先使用本地模型"""
    try:
        # [HOT] 新增：强制启用本地模型优先模式
        force_local_model_usage()
        
        # 设置环境变量强制使用本地模型
        os.environ['mimi_custom_USE_LOCAL_MODELS'] = '1'
        
        # 检测和显示本地模型
        local_models, model_info = detect_local_models()
        
        if local_models:
            print("\\n[AIM] 本地模型优化设置:")
            print("   - 已启用本地模型优先模式")
            print("   - 程序将优先使用已下载的模型文件")
            print("   - 建议使用 Faster-Whisper(本地) 识别方式")
            
            if "large-v3-turbo" in local_models:
                print("   - 检测到 large-v3-turbo 模型，推荐使用（速度最快）")
        
        return True
        
    except Exception as e:
        print(f"[WARN] 模型优化设置失败: {e}")
        return False'''
    
    new_optimize = create_fixed_optimize_model_settings()
    
    if old_optimize in content:
        content = content.replace(old_optimize, new_optimize)
        print("✅ 已修复 optimize_model_settings 函数")
    else:
        print("⚠️ 未找到 optimize_model_settings 函数，跳过")
    
    # 替换detect_local_models函数
    old_detect = '''def detect_local_models():
    """检测本地可用的模型并显示信息"""
    try:
        models_dir = Path("models")
        local_models = []
        model_info = []
        
        if not models_dir.exists():
            print("[WARN] models目录不存在")
            return [], []
        
        print("[SEARCH] 检测本地模型文件...")
        
        # 检查 OpenAI Whisper .pt 文件
        pt_files = {
            "tiny": "tiny.pt",
            "base": "base.pt", 
            "small": "small.pt",
            "medium": "medium.pt",
            "large-v3": "large-v3.pt",
            "large-v3-turbo": "large-v3-turbo.pt"
        }
        
        for model_name, pt_file in pt_files.items():
            pt_path = models_dir / pt_file
            if pt_path.exists() and pt_path.stat().st_size > 1024 * 100:  # 至少100KB
                size_mb = pt_path.stat().st_size / (1024*1024)
                local_models.append(model_name)
                model_info.append(f"   [OK] {model_name} (OpenAI格式, {size_mb:.1f} MB)")
                print(f"[OK] 检测到OpenAI Whisper模型: {model_name}")
        
        # 检查 Faster-Whisper 模型目录 - 更全面的检测
        faster_models = {
            "tiny": ["models--systran--faster-whisper-tiny", 
                    "models--Systran--faster-whisper-tiny",
                    "models--mobiuslabsgmbh--faster-whisper-tiny"],
            "base": ["models--Systran--faster-whisper-base",
                    "models--systran--faster-whisper-base",
                    "models--mobiuslabsgmbh--faster-whisper-base"], 
            "small": ["models--Systran--faster-whisper-small",
                     "models--systran--faster-whisper-small",
                     "models--mobiuslabsgmbh--faster-whisper-small"],
            "medium": ["models--Systran--faster-whisper-medium",
                      "models--systran--faster-whisper-medium",
                      "models--mobiuslabsgmbh--faster-whisper-medium"],
            "large-v3": ["models--Systran--faster-whisper-large-v3",
                        "models--systran--faster-whisper-large-v3",
                        "models--mobiuslabsgmbh--faster-whisper-large-v3"],
            "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                              "models--Systran--faster-whisper-large-v3-turbo",
                              "models--systran--faster-whisper-large-v3-turbo"]
        }
        
        # 检查多个可能的路径
        search_paths = [
            models_dir,  # 直接在models目录
            models_dir / "large-v3-turbo",  # 在子目录中
            models_dir / ".locks",  # 在.locks目录中
        ]
        
        for model_name, possible_dirs in faster_models.items():
            for search_path in search_paths:
                if not search_path.exists():
                    continue
                
                for dir_name in possible_dirs:
                    model_dir = search_path / dir_name
                    if model_dir.exists():
                        snapshots_dir = model_dir / "snapshots"
                        if snapshots_dir.exists():
                            # 检查snapshots目录是否有内容
                            snapshots = list(snapshots_dir.iterdir())
                            if snapshots:
                                # 检查最新的snapshot是否有必要的模型文件
                                latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
                                required_files = ['config.json', 'tokenizer.json']
                                has_required = all((latest_snapshot / f).exists() for f in required_files)
                                
                                if has_required:
                                    if model_name not in local_models:
                                        # 计算模型大小
                                        total_size = sum(f.stat().st_size for f in latest_snapshot.rglob('*') if f.is_file())
                                        size_mb = total_size / (1024 * 1024)
                                        
                                        local_models.append(model_name)
                                        model_info.append(f"   [FAST] {model_name} (Faster-Whisper格式, {size_mb:.1f} MB)")
                                        print(f"[OK] 检测到Faster-Whisper模型: {model_name}")
                                    break
                else:
                    continue
                break
        
        if local_models:
            print(f"[PACKAGE] 本地可用模型总数: {len(local_models)}")
            for info in model_info:
                print(info)
            
            # 推荐使用顺序
            if "large-v3-turbo" in local_models:
                print("[AIM] 推荐使用: large-v3-turbo (精度高且速度快)")
            elif "large-v3" in local_models:
                print("[AIM] 推荐使用: large-v3 (精度最高)")
            elif "medium" in local_models:
                print("[AIM] 推荐使用: medium (平衡选择)")
            elif "small" in local_models:
                print("[AIM] 推荐使用: small (速度优先)")
            elif "base" in local_models:
                print("[AIM] 推荐使用: base (基础功能)")
            elif "tiny" in local_models:
                print("[AIM] 推荐使用: tiny (最快速度)")
            
            print("\\n[TIP] 建议在程序中选择对应的识别方式:")
            print("   - OpenAI格式模型 → 选择 'OpenAI-Whisper(本地)'")
            print("   - Faster-Whisper 格式模型 → 选择 'Faster-Whisper(本地)'")
        else:
            print("[WARN] 未检测到本地模型文件")
        
        return local_models, model_info
        
    except Exception as e:
        print(f"[ERROR] 检测本地模型失败: {e}")
        return [], []'''
    
    new_detect = create_fixed_detect_local_models()
    
    if old_detect in content:
        content = content.replace(old_detect, new_detect)
        print("✅ 已修复 detect_local_models 函数")
    else:
        print("⚠️ 未找到 detect_local_models 函数，跳过")
    
    # 查找并替换环境检查逻辑
    old_check = '''    def check_environment_before_processing(self):
        """检查处理环境"""
        try:
            errors = []
            
            # 1. 检查语音识别模型
            recognition_model = self.recognition_combo.currentText() if hasattr(self, 'recognition_combo') else ''
            if 'Faster-Whisper' in recognition_model:
                # 从界面获取当前选择的模型
                if hasattr(self, 'recognition_submodel_combo') and self.recognition_submodel_combo.currentText():
                    model_display_name = self.recognition_submodel_combo.currentText()
                    model_name = self.get_real_model_name(model_display_name)
                    self.log(f"[AIM] 从界面获取模型: {model_display_name} -> {model_name}")
                else:
                    # 回退到默认模型
                    model_name = 'large-v3-turbo'
                    self.log(f"[WARN] 界面未选择模型，使用默认模型: {model_name}")
                    
                models_dir = Path("models")
                
                # 检查Faster-Whisper模型（HuggingFace格式）
                faster_whisper_patterns = [
                    f"models--mobiuslabsgmbh--faster-whisper-{model_name}",
                    f"models--Systran--faster-whisper-{model_name}",
                    f"models--systran--faster-whisper-{model_name}"
                ]
                
                model_found = False
                for pattern in faster_whisper_patterns:
                    if (models_dir / pattern).exists():
                        self.log(f"[OK] 发现Faster-Whisper模型: {pattern}")
                        model_found = True
                        break
                
                # 如果Faster-Whisper模型不存在，检查OpenAI Whisper .pt文件
                if not model_found:
                    model_file = models_dir / f"{model_name}.pt"
                    if model_file.exists():
                        self.log(f"[OK] 发现OpenAI Whisper模型: {model_name}.pt")
                        model_found = True
                
                if not models_dir.exists():
                    models_dir.mkdir(exist_ok=True)
                    self.log("📁 创建models目录")
                
                if not model_found:
                    # 自动下载模型
                    self.log(f"[WARN] 模型文件 {model_name} 不存在，开始自动下载...")
                    if self.auto_download_model(model_name):
                        self.log(f"[OK] 模型 {model_name} 下载成功")
                    else:
                        errors.append(f"模型 {model_name} 下载失败")
            
            # 2. 检查FFmpeg
            ffmpeg_ok = self.check_ffmpeg_available()
            if not ffmpeg_ok:
                self.log("[WARN] FFmpeg未找到，尝试自动配置...")
                if self.auto_setup_ffmpeg():
                    self.log("[OK] FFmpeg配置成功")
                else:
                    errors.append("FFmpeg配置失败，请手动安装")
            
            # 3. 检查输出目录
            if hasattr(self, 'current_output_dir') and self.current_output_dir:
                output_dir = Path(self.current_output_dir)
                if not output_dir.exists():
                    output_dir.mkdir(parents=True, exist_ok=True)
                    self.log(f"📁 创建输出目录: {output_dir}")
            else:
                self.log("[WARN] 未设置输出目录")
            
            return len(errors) == 0, errors
            
        except Exception as e:
            self.log(f"[ERROR] 环境检查失败: {e}")
            return False, [str(e)]'''
    
    new_check = create_fixed_environment_check()
    
    if old_check in content:
        content = content.replace(old_check, new_check)
        print("✅ 已修复环境检查逻辑")
    else:
        print("⚠️ 未找到环境检查函数，跳过")
    
    # 写入修复后的文件
    with open("sp.py", 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ 模型下载逻辑修复完成！")
    print(f"📁 原始文件备份: {backup_file}")
    print(f"📁 修复文件: sp.py")
    
    print("\n🔧 主要修复内容:")
    print("1. 修复启动时的模型检测逻辑，不再主动触发下载")
    print("2. 添加处理模式检测，字幕模式跳过模型检查")
    print("3. 优化环境检查逻辑，根据处理模式决定检查内容")
    print("4. 改进用户提示信息，更清晰地说明处理模式")
    
    print("\n🎯 预期效果:")
    print("1. 字幕文件处理模式不再触发模型下载")
    print("2. 视频/音频处理模式正常检查模型")
    print("3. 减少不必要的网络请求和下载")
    print("4. 提高程序启动速度")
    
    return True

if __name__ == "__main__":
    try:
        apply_model_download_fix()
        print("\n🎉 修复完成！现在字幕文件处理模式不会触发模型下载。")
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc() 