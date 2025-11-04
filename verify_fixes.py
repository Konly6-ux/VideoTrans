#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证修复是否正确应用
"""

import sys
from pathlib import Path

def verify_fixes():
    """验证所有修复"""
    
    print("="*60)
    print("验证修复应用情况")
    print("="*60)
    
    all_ok = True
    
    # 1. 检查模型
    print("\n[检查1] 验证模型文件...")
    model_path = Path("models/models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/snapshots/0c94664816ec82be77b20e824c8e8675995b0029")
    
    if model_path.exists():
        required_files = ["model.bin", "config.json", "vocabulary.json"]
        missing = [f for f in required_files if not (model_path / f).exists()]
        
        if not missing:
            print("✅ 模型文件完整")
        else:
            print(f"❌ 缺少文件: {missing}")
            all_ok = False
    else:
        print(f"❌ 模型目录不存在: {model_path}")
        all_ok = False
    
    # 2. 检查字幕重新识别功能
    print("\n[检查2] 验证字幕重新识别功能...")
    rate_py = Path("videotrans/task/_rate.py")
    
    if rate_py.exists():
        with open(rate_py, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if "def _regenerate_subtitles_from_final_audio" in content:
            print("✅ 字幕重新识别功能已添加")
        else:
            print("❌ 字幕重新识别功能未找到")
            all_ok = False
    else:
        print(f"❌ 文件不存在: {rate_py}")
        all_ok = False
    
    # 3. 检查处理流程修改
    print("\n[检查3] 验证处理流程修改...")
    
    if rate_py.exists():
        with open(rate_py, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if "# 7. 重新识别字幕（从最终音频）" in content:
            print("✅ 处理流程已修改")
        else:
            print("❌ 处理流程未修改")
            all_ok = False
    
    # 4. 检查TTS验证功能
    print("\n[检查4] 验证TTS验证功能...")
    
    if rate_py.exists():
        with open(rate_py, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if "def _verify_tts_audio_with_retry" in content:
            print("✅ TTS验证功能已添加")
        else:
            print("❌ TTS验证功能未找到")
            all_ok = False
    
    # 5. 检查 sp.py 的 emoji 修复
    print("\n[检查5] 验证 emoji 修复...")
    sp_py = Path("sp.py")
    
    if sp_py.exists():
        with open(sp_py, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否还有 emoji
        emoji_patterns = ['🔧', '🚨', '📋', '✅', '❌', '⚠️', '🗄️', '📡', '🕐', '🌍', '📁', '🆔', '🏷️', '🪟']
        found_emojis = [e for e in emoji_patterns if e in content]
        
        if not found_emojis:
            print("✅ emoji 已全部移除")
        else:
            print(f"⚠️  仍有 emoji 存在: {found_emojis[:5]}...")
            # 这不是致命错误，只是警告
    
    # 总结
    print("\n" + "="*60)
    if all_ok:
        print("✅ 所有修复验证通过！")
        print("\n可以开始测试：")
        print("1. 运行程序: python sp.py")
        print("2. 处理一个视频")
        print("3. 检查字幕是否与音频对齐")
        print("4. 检查是否有TTS声音缺失")
    else:
        print("❌ 部分修复验证失败")
        print("\n请检查上述错误并重新运行修复脚本")
    print("="*60)
    
    return all_ok


if __name__ == "__main__":
    success = verify_fixes()
    sys.exit(0 if success else 1)
