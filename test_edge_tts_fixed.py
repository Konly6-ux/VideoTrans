#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS修复测试脚本
测试修复后的Edge TTS功能是否正常工作
"""

import asyncio
import os
import sys
import time
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

# 导入配置和TTS模块
from videotrans.configure import config
from videotrans.tts._edgetts import EdgeTTS

def test_edge_tts():
    """
    测试Edge TTS功能
    """
    print("[TEST] 开始测试Edge TTS修复效果...")
    print("="*50)
    
    # 创建测试输出目录
    test_dir = Path("test_output")
    test_dir.mkdir(exist_ok=True)
    
    # 测试文本
    test_text = "你好，这是一个Edge TTS修复测试。"
    output_file = test_dir / "test_edge_tts.wav"
    
    try:
        # 初始化Edge TTS
        print("[STEP 1] 初始化Edge TTS...")
        
        # 构造TTS队列数据
        queue_tts = [{
            'text': test_text,
            'role': 'zh-CN-XiaoxiaoNeural',  # 使用中文女声
            'filename': str(output_file),
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz'
        }]
        
        tts = EdgeTTS(
            queue_tts=queue_tts,
            language="zh-cn",
            is_test=True
        )
        print("[OK] Edge TTS初始化成功")
        
        # 执行TTS合成
        print("[STEP 2] 执行语音合成...")
        start_time = time.time()
        
        # 运行TTS
        tts.run()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 检查输出文件
        if output_file.exists():
            file_size = output_file.stat().st_size
            print(f"[SUCCESS] 语音合成成功！")
            print(f"[INFO] 输出文件: {output_file}")
            print(f"[INFO] 文件大小: {file_size} 字节")
            print(f"[INFO] 合成耗时: {duration:.2f} 秒")
            
            # 验证音频文件
            if file_size > 1000:  # 至少1KB
                print("[OK] 音频文件大小正常")
                return True
            else:
                print("[WARN] 音频文件过小，可能存在问题")
                return False
        else:
            print("[ERROR] 输出文件未生成")
            return False
            
    except Exception as e:
        print(f"[ERROR] Edge TTS测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_builtin_edge_tts():
    """
    测试内置Edge TTS实现
    """
    print("\n[TEST] 测试内置Edge TTS实现...")
    print("="*50)
    
    try:
        from videotrans.tts._edgetts import BuiltinEdgeTTS
        
        # 创建内置TTS实例
        builtin_tts = BuiltinEdgeTTS(
            voice="zh-CN-XiaoxiaoNeural",
            rate="+0%",
            volume="+0%",
            pitch="+0Hz"
        )
        
        test_text = "这是内置Edge TTS实现的测试。"
        output_file = "test_output/test_builtin_tts.wav"
        
        print("[STEP 1] 执行内置TTS合成...")
        start_time = time.time()
        
        # 异步执行
        async def run_builtin_test():
            return await builtin_tts.synthesize(test_text, output_file)
        
        # 运行异步函数
        result = asyncio.run(run_builtin_test())
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result and os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"[SUCCESS] 内置TTS合成成功！")
            print(f"[INFO] 输出文件: {output_file}")
            print(f"[INFO] 文件大小: {file_size} 字节")
            print(f"[INFO] 合成耗时: {duration:.2f} 秒")
            return True
        else:
            print("[ERROR] 内置TTS合成失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] 内置TTS测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """
    主测试函数
    """
    print("Edge TTS修复效果测试")
    print("="*60)
    print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # 测试结果
    results = []
    
    # 测试1: 标准Edge TTS
    try:
        result1 = test_edge_tts()
        results.append(("标准Edge TTS", result1))
    except Exception as e:
        print(f"[ERROR] 标准Edge TTS测试异常: {e}")
        results.append(("标准Edge TTS", False))
    
    # 测试2: 内置Edge TTS
    try:
        result2 = test_builtin_edge_tts()
        results.append(("内置Edge TTS", result2))
    except Exception as e:
        print(f"[ERROR] 内置Edge TTS测试异常: {e}")
        results.append(("内置Edge TTS", False))
    
    # 输出测试结果
    print("\n" + "="*60)
    print("测试结果汇总:")
    print("="*60)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    # 总体评估
    success_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    print(f"\n总体结果: {success_count}/{total_count} 项测试通过")
    
    if success_count > 0:
        print("\n[SUCCESS] Edge TTS修复生效，至少有一种实现可以正常工作！")
        print("[INFO] 您现在可以正常使用Edge TTS功能了")
    else:
        print("\n[ERROR] 所有Edge TTS实现都失败，需要进一步排查")
        print("[SUGGEST] 请检查网络连接和防火墙设置")
    
    print("\n测试完成！")
    return success_count > 0

if __name__ == "__main__":
    main()