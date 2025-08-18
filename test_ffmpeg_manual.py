#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动测试FFmpeg转换
"""

from videotrans.util import tools

def test_manual_convert():
    """手动测试FFmpeg转换"""
    print("=== 手动FFmpeg转换测试 ===")
    
    try:
        # 测试转换应用流程生成的MP3文件
        result = tools.runffmpeg([
            "-y",
            "-i", "test_output/step_test.mp3",
            "-ar", "44100",
            "-ac", "2",
            "-c:a", "pcm_s16le",
            "test_output/step_test_manual.wav"
        ], force_cpu=True)
        
        print(f"转换结果: {result}")
        
        if result:
            print("✓ 转换成功！")
            return True
        else:
            print("✗ 转换失败")
            return False
            
    except Exception as e:
        print(f"✗ 测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    test_manual_convert()
