#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最小化Edge TTS应用流程测试
"""

import os
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_minimal_edge_tts():
    """最小化Edge TTS测试"""
    print("=== 最小化Edge TTS测试 ===")
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        from videotrans.configure import config
        
        print("✓ 模块导入成功")
        
        # 准备最小测试队列
        queue = [
            {
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト',
                'filename': 'test_output/minimal_test',
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz',
            },
        ]
        
        # 创建EdgeTTS实例
        tts = EdgeTTS(
            queue_tts=queue,
            language='ja',
            inst=None,
            uuid='minimal_test',
            play=False,
            is_test=False
        )
        
        print("✓ EdgeTTS实例创建成功")
        
        # 设置应用状态
        config.current_status = 'ing'
        config.box_tts = 'ing'
        config.settings['remove_silence'] = False
        config.settings['dubbing_thread'] = 1
        
        print("✓ 应用状态配置完成")
        
        # 清除代理设置
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        print("✓ 代理设置清除完成")
        
        # 运行TTS
        print("开始运行TTS...")
        tts.run()
        
        # 检查输出文件
        mp3_file = Path("test_output/minimal_test.mp3")
        wav_file = Path("test_output/minimal_test.wav")
        
        print(f"MP3文件存在: {mp3_file.exists()}")
        if mp3_file.exists():
            print(f"MP3文件大小: {mp3_file.stat().st_size} bytes")
        
        print(f"WAV文件存在: {wav_file.exists()}")
        if wav_file.exists():
            print(f"WAV文件大小: {wav_file.stat().st_size} bytes")
        
        if wav_file.exists() and wav_file.stat().st_size > 1000:
            print("✓ 测试成功！")
            return True
        else:
            print("✗ 测试失败：输出文件异常")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # 确保输出目录存在
    Path("test_output").mkdir(exist_ok=True)
    
    success = test_minimal_edge_tts()
    if success:
        print("\n🎉 最小化测试通过！")
    else:
        print("\n❌ 最小化测试失败")
    
    sys.exit(0 if success else 1)
