#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS代理修复功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_edge_tts_proxy_fix():
    """测试Edge TTS代理修复功能"""
    print("🔍 开始测试Edge TTS代理修复功能...")
    
    # 备份原始配置文件
    original_config = project_root / "edgetts.txt"
    backup_config = project_root / "edgetts.txt.backup"
    
    if original_config.exists():
        shutil.copy2(original_config, backup_config)
        print(f"✅ 已备份原始代理配置文件: {backup_config}")
    
    try:
        # 创建测试数据
        test_queue = [
            {
                'text': '测试文本',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_output.mp3',
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        # 测试1: 无效代理配置
        print("\n📋 测试1: 无效代理配置")
        with open(original_config, 'w', encoding='utf-8') as f:
            f.write("127.0.0.1:8080")  # 无效代理
        
        # 导入并测试EdgeTTS类
        from videotrans.tts._edgetts import EdgeTTS
        
        # 创建测试实例
        test_tts = EdgeTTS(queue_tts=test_queue)
        
        # 测试代理连接测试功能
        print("🔍 测试代理连接测试功能...")
        result = test_tts._test_proxy_connection("http://127.0.0.1:8080")
        print(f"代理连接测试结果: {result}")
        
        if not result:
            print("✅ 代理连接测试正确识别了无效代理")
        else:
            print("❌ 代理连接测试未能识别无效代理")
        
        # 测试2: 空代理配置
        print("\n📋 测试2: 空代理配置")
        with open(original_config, 'w', encoding='utf-8') as f:
            f.write("")  # 空配置
        
        test_tts2 = EdgeTTS(queue_tts=test_queue)
        print("✅ 空代理配置测试完成")
        
        # 测试3: 删除代理配置文件
        print("\n📋 测试3: 删除代理配置文件")
        original_config.unlink()
        
        test_tts3 = EdgeTTS(queue_tts=test_queue)
        print("✅ 无代理配置文件测试完成")
        
        print("\n🎉 所有测试完成！")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 恢复原始配置
        if backup_config.exists():
            shutil.copy2(backup_config, original_config)
            backup_config.unlink()
            print(f"✅ 已恢复原始代理配置文件")
        
        # 清理备份文件
        if backup_config.exists():
            backup_config.unlink()

def test_proxy_connection_method():
    """单独测试代理连接测试方法"""
    print("\n🔍 单独测试代理连接测试方法...")
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 创建测试数据
        test_queue = [
            {
                'text': '测试文本',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_output.mp3',
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        test_tts = EdgeTTS(queue_tts=test_queue)
        
        # 测试无效代理
        invalid_proxy = "http://127.0.0.1:8080"
        result1 = test_tts._test_proxy_connection(invalid_proxy)
        print(f"无效代理测试结果: {result1}")
        
        # 测试有效代理（如果有的话）
        # valid_proxy = "http://your-valid-proxy:port"
        # result2 = test_tts._test_proxy_connection(valid_proxy)
        # print(f"有效代理测试结果: {result2}")
        
        print("✅ 代理连接测试方法测试完成")
        
    except Exception as e:
        print(f"❌ 代理连接测试方法测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Edge TTS代理修复功能测试")
    print("=" * 50)
    
    test_edge_tts_proxy_fix()
    test_proxy_connection_method()
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！") 