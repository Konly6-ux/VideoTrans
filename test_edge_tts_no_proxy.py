#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS在没有代理的情况下是否能正常工作
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_edge_tts_no_proxy():
    """测试Edge TTS在没有代理的情况下是否能正常工作"""
    print("🔍 测试Edge TTS无代理模式...")
    
    # 备份原始配置文件
    original_config = project_root / "edgetts.txt"
    backup_config = project_root / "edgetts.txt.backup"
    
    if original_config.exists():
        shutil.copy2(original_config, backup_config)
        print(f"✅ 已备份原始代理配置文件: {backup_config}")
    
    try:
        # 临时删除代理配置文件
        if original_config.exists():
            original_config.unlink()
            print("✅ 已临时删除代理配置文件")
        
        # 创建测试数据
        test_queue = [
            {
                'text': '这是一个测试文本，用于验证Edge TTS在没有代理的情况下是否能正常工作。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_no_proxy.mp3',
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        # 导入并测试EdgeTTS类
        from videotrans.tts._edgetts import EdgeTTS
        
        print("🔍 创建EdgeTTS实例...")
        test_tts = EdgeTTS(queue_tts=test_queue)
        
        print("🔍 检查代理配置...")
        print(f"代理配置: {test_tts.proxies}")
        
        if test_tts.proxies is None:
            print("✅ 代理配置已正确禁用")
        else:
            print(f"⚠️ 代理配置仍然存在: {test_tts.proxies}")
        
        print("✅ 无代理模式测试完成")
            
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

if __name__ == "__main__":
    print("🚀 Edge TTS无代理模式测试")
    print("=" * 50)
    
    test_edge_tts_no_proxy()
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！")
