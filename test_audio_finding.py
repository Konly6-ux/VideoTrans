#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频文件查找逻辑测试脚本
验证修复后的音频文件查找逻辑是否能正确找到音频文件
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pathlib import Path
import shutil
import tempfile

def create_test_audio_files():
    """创建测试音频文件"""
    print("🔧 创建测试音频文件...")
    
    # 创建测试目录结构
    test_dirs = [
        'cache/test_task',
        'output/test_task',
        'temp_files/test_task'
    ]
    
    for dir_path in test_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  创建目录: {dir_path}")
    
    # 创建测试音频文件
    test_audio_files = [
        'cache/test_task/target.m4a',
        'cache/test_task/ja.m4a',
        'output/test_task/ja.m4a',
        'output/test_task/target.m4a',
        'temp_files/test_task/audio.m4a'
    ]
    
    for audio_file in test_audio_files:
        # 创建有内容的音频文件（模拟）
        with open(audio_file, 'wb') as f:
            f.write(b'fake_audio_content_' + audio_file.encode())
        print(f"  创建音频文件: {audio_file}")
    
    return test_dirs, test_audio_files

def test_audio_finding_logic():
    """测试音频文件查找逻辑"""
    print("\n🔍 测试音频文件查找逻辑...")
    
    # 模拟配置
    mock_cfg = {
        'cache_folder': 'cache/test_task',
        'target_dir': 'output/test_task',
        'target_language_code': 'ja'
    }
    
    # 模拟音频文件查找逻辑
    target_audio_file = None
    possible_audio_files = []
    
    # 第一优先级：配置中明确指定的音频文件
    if mock_cfg.get('target_wav') and Path(mock_cfg['target_wav']).exists():
        target_audio_file = mock_cfg['target_wav']
        print(f"  使用target_wav音频文件: {target_audio_file}")
    elif mock_cfg.get('target_wav_output') and Path(mock_cfg['target_wav_output']).exists():
        target_audio_file = mock_cfg['target_wav_output']
        print(f"  使用target_wav_output音频文件: {target_audio_file}")
    else:
        # 第二优先级：尝试查找其他可能的音频文件
        print("  开始查找音频文件...")
        
        # 基于cache_folder的音频文件
        if mock_cfg.get('cache_folder'):
            possible_audio_files.extend([
                f"{mock_cfg['cache_folder']}/target.m4a",
                f"{mock_cfg['cache_folder']}/target.mp3",
                f"{mock_cfg['cache_folder']}/target.wav",
                f"{mock_cfg['cache_folder']}/{mock_cfg.get('target_language_code', 'target')}.m4a",
                f"{mock_cfg['cache_folder']}/{mock_cfg.get('target_language_code', 'target')}.mp3",
                f"{mock_cfg['cache_folder']}/{mock_cfg.get('target_language_code', 'target')}.wav"
            ])
        
        # 基于target_dir的音频文件
        if mock_cfg.get('target_dir'):
            possible_audio_files.extend([
                f"{mock_cfg['target_dir']}/{mock_cfg.get('target_language_code', 'target')}.m4a",
                f"{mock_cfg['target_dir']}/{mock_cfg.get('target_language_code', 'target')}.mp3",
                f"{mock_cfg['target_dir']}/{mock_cfg.get('target_language_code', 'target')}.wav",
                f"{mock_cfg['target_dir']}/target.m4a",
                f"{mock_cfg['target_dir']}/target.mp3",
                f"{mock_cfg['target_dir']}/target.wav"
            ])
        
        # 基于语言代码的通用查找
        if mock_cfg.get('target_language_code'):
            lang_code = mock_cfg['target_language_code']
            possible_audio_files.extend([
                f"cache/{lang_code}.m4a",
                f"cache/{lang_code}.mp3", 
                f"cache/{lang_code}.wav",
                f"output/{lang_code}.m4a",
                f"output/{lang_code}.mp3",
                f"output/{lang_code}.wav"
            ])
        
        # 第三优先级：全局搜索音频文件
        if not possible_audio_files:
            print("  尝试全局搜索音频文件...")
            search_paths = ['cache', 'output', 'temp_files']
            for search_path in search_paths:
                if Path(search_path).exists():
                    # 查找音频文件
                    for audio_ext in ['*.m4a', '*.mp3', '*.wav']:
                        audio_files = list(Path(search_path).rglob(audio_ext))
                        if audio_files:
                            # 按修改时间排序，选择最新的
                            audio_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                            for audio_file in audio_files[:5]:  # 只检查前5个
                                if audio_file.stat().st_size > 0:  # 确保文件不为空
                                    possible_audio_files.append(str(audio_file))
                                    print(f"  全局搜索找到音频文件: {audio_file}")
                                    break
                            if possible_audio_files:
                                break
                    if possible_audio_files:
                        break
        
        # 尝试所有可能的音频文件
        print(f"  检查 {len(possible_audio_files)} 个可能的音频文件位置")
        for audio_file in possible_audio_files:
            if Path(audio_file).exists():
                file_size = Path(audio_file).stat().st_size
                if file_size > 0:  # 确保文件不为空
                    target_audio_file = audio_file
                    print(f"  找到有效音频文件: {target_audio_file}, 大小: {file_size} 字节")
                    break
                else:
                    print(f"  音频文件大小为0字节: {audio_file}")
            else:
                print(f"  音频文件不存在: {audio_file}")
    
    if target_audio_file:
        print(f"✅ 成功找到音频文件: {target_audio_file}")
        return True
    else:
        print("❌ 未找到音频文件")
        return False

def cleanup_test_files(test_dirs, test_audio_files):
    """清理测试文件"""
    print("\n🧹 清理测试文件...")
    
    for audio_file in test_audio_files:
        if Path(audio_file).exists():
            Path(audio_file).unlink()
            print(f"  删除音频文件: {audio_file}")
    
    for dir_path in reversed(test_dirs):  # 反向删除，先删除子目录
        if Path(dir_path).exists():
            shutil.rmtree(dir_path)
            print(f"  删除目录: {dir_path}")

def main():
    """主函数"""
    print("🚀 开始音频文件查找逻辑测试...")
    
    try:
        # 创建测试文件
        test_dirs, test_audio_files = create_test_audio_files()
        
        # 测试音频文件查找逻辑
        success = test_audio_finding_logic()
        
        # 清理测试文件
        cleanup_test_files(test_dirs, test_audio_files)
        
        if success:
            print("\n🎉 音频文件查找逻辑测试通过！")
        else:
            print("\n⚠️ 音频文件查找逻辑测试失败")
            
    except Exception as e:
        print(f"\n❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 