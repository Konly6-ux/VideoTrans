#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查锁文件问题
"""

import os
import time
from pathlib import Path

def check_lock_file():
    """检查锁文件"""
    print("[SEARCH] 检查锁文件问题...")
    
    # 检查临时目录
    temp_dir = Path("temp")
    print(f"临时目录: {temp_dir.absolute()}")
    print(f"临时目录存在: {temp_dir.exists()}")
    
    # 检查锁文件
    lock_file = temp_dir / f"{os.getpid()}.lock"
    print(f"锁文件路径: {lock_file}")
    print(f"锁文件存在: {lock_file.exists()}")
    
    # 创建临时目录和锁文件
    temp_dir.mkdir(exist_ok=True)
    lock_file.touch()
    print(f"[OK] 创建锁文件: {lock_file}")
    print(f"锁文件现在存在: {lock_file.exists()}")
    
    # 检查锁文件内容
    if lock_file.exists():
        print(f"锁文件大小: {lock_file.stat().st_size} bytes")
    
    return lock_file

def test_with_lock_file():
    """使用锁文件测试"""
    print("\n[SEARCH] 使用锁文件测试...")
    
    try:
        # 导入主程序模块
        from videotrans.process._overall import run
        from videotrans.configure import config
        import multiprocessing
        
        # 设置参数
        raws = []
        err = {}
        detect = {'langcode': 'en'}
        model_name = "tiny"
        is_cuda = False
        detect_language = "auto"
        audio_file = "test_files/test_speech.wav"
        q = multiprocessing.Queue()
        ROOT_DIR = os.getcwd()
        TEMP_DIR = "temp"
        settings = {
            'whisper_threads': 1,
            'initial_prompt_zh': '',
            'cuda_com_type': 'int8'
        }
        defaulelang = "zh"
        
        # 创建临时目录和锁文件
        Path(TEMP_DIR).mkdir(exist_ok=True)
        lock_file = Path(TEMP_DIR) / f"{os.getpid()}.lock"
        lock_file.touch()
        print(f"[OK] 创建锁文件: {lock_file}")
        
        # 设置配置
        config.current_status = "recognizing"
        config.exit_soft = False
        
        print("[AIM] 开始识别测试...")
        start_time = time.time()
        
        # 调用识别函数
        run(raws, err, detect, 
            model_name=model_name,
            is_cuda=is_cuda,
            detect_language=detect_language,
            audio_file=audio_file,
            q=q,
            ROOT_DIR=ROOT_DIR,
            TEMP_DIR=TEMP_DIR,
            settings=settings,
            defaulelang=defaulelang)
        
        elapsed = time.time() - start_time
        print(f"⏱️ 识别耗时: {elapsed:.2f}秒")
        
        # 检查结果
        if err:
            print(f"[ERROR] 识别错误: {err}")
            return False
        
        print(f"[OK] 识别完成，结果数量: {len(raws)}")
        
        # 分析结果
        for i, raw in enumerate(raws):
            print(f"\n[NOTE] 片段 {i+1}:")
            print(f"   文本: '{raw.get('text', '')}'")
            print(f"   单词数: {len(raw.get('words', []))}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 锁文件测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始锁文件检查")
    print("=" * 80)
    
    # 检查锁文件
    lock_file = check_lock_file()
    
    # 使用锁文件测试
    if not test_with_lock_file():
        print("[ERROR] 锁文件测试失败")
        return
    
    print("=" * 80)
    print("[OK] 锁文件检查完成")
    print("=" * 80)

if __name__ == "__main__":
    main() 