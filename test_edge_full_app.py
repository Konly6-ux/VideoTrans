#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试Edge TTS在应用流程中的工作状态
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_edge_tts_direct():
    """直接测试Edge TTS连接"""
    print("=== 直接Edge TTS连接测试 ===")
    try:
        import edge_tts
        print("✓ edge_tts模块导入成功")
        
        # 测试基本连接
        async def test_connection():
            try:
                com = edge_tts.Communicate("测试连接", "ja-JP-NanamiNeural")
                await com.save("test_output/direct_test.mp3")
                if Path("test_output/direct_test.mp3").exists():
                    print("✓ 直接连接测试成功")
                    return True
                else:
                    print("✗ 直接连接测试失败：文件未生成")
                    return False
            except Exception as e:
                print(f"✗ 直接连接测试失败：{e}")
                return False
        
        result = asyncio.run(test_connection())
        return result
    except ImportError as e:
        print(f"✗ edge_tts模块导入失败：{e}")
        return False

def test_edge_tts_via_app():
    """通过应用流程测试Edge TTS"""
    print("\n=== 应用流程Edge TTS测试 ===")
    try:
        from videotrans.tts.__init__ import run, EDGE_TTS
        from videotrans.configure import config
        print("✓ 应用模块导入成功")
        
        # 准备测试队列
        queue = [
            {
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト音声合成',
                'filename': 'test_output/app_flow_test',
                'tts_type': EDGE_TTS,
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz',
            },
        ]
        
        # 设置应用状态
        config.current_status = 'ing'
        config.box_tts = 'ing'
        config.settings['remove_silence'] = False
        config.settings['dubbing_thread'] = 13  # 使用探测到的最高并发
        
        # 清除代理设置
        for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        os.environ['no_proxy'] = '*'
        
        print("✓ 应用状态配置完成")
        
        # 运行TTS
        run(queue_tts=queue, language='ja', inst=None, uuid='app_flow_test', play=False, is_test=False)
        
        # 检查输出文件
        output_file = Path("test_output/app_flow_test.wav")
        if output_file.exists() and output_file.stat().st_size > 1000:
            print("✓ 应用流程测试成功")
            return True
        else:
            print("✗ 应用流程测试失败：输出文件异常")
            return False
            
    except Exception as e:
        print(f"✗ 应用流程测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_tts_concurrency():
    """测试Edge TTS并发性能"""
    print("\n=== Edge TTS并发性能测试 ===")
    try:
        from videotrans.tts.edge_tts_smoke_test import main as smoke_main
        import sys
        
        # 保存原始参数
        original_argv = sys.argv.copy()
        
        # 设置测试参数
        sys.argv = ['edge_tts_smoke_test', 'smoke', 'ja-JP-NanamiNeural', 'edge_smoke_batch']
        
        # 运行并发测试
        smoke_main()
        
        # 恢复原始参数
        sys.argv = original_argv
        
        print("✓ 并发性能测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 并发性能测试失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始Edge TTS完整测试...")
    
    # 确保输出目录存在
    Path("test_output").mkdir(exist_ok=True)
    
    # 测试1：直接连接
    direct_ok = test_edge_tts_direct()
    
    # 测试2：应用流程
    app_ok = test_edge_tts_via_app()
    
    # 测试3：并发性能
    concurrency_ok = test_edge_tts_concurrency()
    
    # 总结
    print("\n=== 测试总结 ===")
    print(f"直接连接测试: {'✓ 通过' if direct_ok else '✗ 失败'}")
    print(f"应用流程测试: {'✓ 通过' if app_ok else '✗ 失败'}")
    print(f"并发性能测试: {'✓ 通过' if concurrency_ok else '✗ 失败'}")
    
    if all([direct_ok, app_ok, concurrency_ok]):
        print("\n🎉 所有测试通过！Edge TTS完全可用！")
        return True
    else:
        print("\n❌ 部分测试失败，需要进一步排查")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
