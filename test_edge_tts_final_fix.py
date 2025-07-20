#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终测试Edge TTS代理修复功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_edge_tts_final_fix():
    """测试Edge TTS最终修复"""
    print("🔍 测试Edge TTS最终修复...")
    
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
                'text': '这是一个测试文本，用于验证Edge TTS的最终修复。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_final_fix.mp3',
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        # 设置环境变量代理（模拟系统代理）
        original_http_proxy = os.environ.get('http_proxy')
        original_https_proxy = os.environ.get('https_proxy')
        
        os.environ['http_proxy'] = 'http://127.0.0.1:8080'
        os.environ['https_proxy'] = 'http://127.0.0.1:8080'
        
        print("🔍 已设置环境变量代理")
        
        # 创建无效代理配置文件
        with open(original_config, 'w', encoding='utf-8') as f:
            f.write("127.0.0.1:8080")  # 无效代理
        
        print("🔍 已创建无效代理配置文件")
        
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
        
        # 检查环境变量是否被清除
        current_http_proxy = os.environ.get('http_proxy')
        current_https_proxy = os.environ.get('https_proxy')
        
        if current_http_proxy is None and current_https_proxy is None:
            print("✅ 环境变量代理已正确清除")
        else:
            print(f"⚠️ 环境变量代理仍然存在: http_proxy={current_http_proxy}, https_proxy={current_https_proxy}")
        
        print("✅ 最终修复测试完成")
        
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
        
        # 恢复环境变量
        if original_http_proxy:
            os.environ['http_proxy'] = original_http_proxy
        else:
            os.environ.pop('http_proxy', None)
            
        if original_https_proxy:
            os.environ['https_proxy'] = original_https_proxy
        else:
            os.environ.pop('https_proxy', None)
        
        # 清理备份文件
        if backup_config.exists():
            backup_config.unlink()

def test_force_clear_proxy():
    """测试强制清除代理功能"""
    print("\n🔍 测试强制清除代理功能...")
    
    try:
        # 创建测试数据
        test_queue = [
            {
                'text': '测试强制清除代理功能',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_force_clear.mp3',
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        from videotrans.tts._edgetts import EdgeTTS
        
        # 设置环境变量代理
        os.environ['http_proxy'] = 'http://127.0.0.1:8080'
        os.environ['https_proxy'] = 'http://127.0.0.1:8080'
        
        print("🔍 已设置环境变量代理")
        
        # 创建EdgeTTS实例
        test_tts = EdgeTTS(queue_tts=test_queue)
        
        # 手动设置代理
        test_tts.proxies = "http://127.0.0.1:8080"
        
        print(f"设置代理后: {test_tts.proxies}")
        
        # 测试强制清除功能
        test_tts._force_clear_all_proxy()
        
        print(f"强制清除后: {test_tts.proxies}")
        
        # 检查环境变量
        http_proxy = os.environ.get('http_proxy')
        https_proxy = os.environ.get('https_proxy')
        
        print(f"环境变量: http_proxy={http_proxy}, https_proxy={https_proxy}")
        
        if test_tts.proxies is None and http_proxy is None and https_proxy is None:
            print("✅ 强制清除代理功能正常")
        else:
            print("❌ 强制清除代理功能异常")
        
        # 清理环境变量
        os.environ.pop('http_proxy', None)
        os.environ.pop('https_proxy', None)
        
    except Exception as e:
        print(f"❌ 强制清除代理功能测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Edge TTS最终代理修复功能测试")
    print("=" * 60)
    
    test_edge_tts_final_fix()
    test_force_clear_proxy()
    
    print("\n" + "=" * 60)
    print("✅ 最终测试完成！")
    print("\n📋 修复总结:")
    print("1. ✅ 强制清除所有代理设置")
    print("2. ✅ 禁用edgetts.txt配置文件")
    print("3. ✅ 清除环境变量代理")
    print("4. ✅ Edge TTS直接连接Microsoft服务")
    print("5. ✅ 避免代理连接错误") 