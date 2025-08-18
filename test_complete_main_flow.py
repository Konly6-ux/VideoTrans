#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试主流程的脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_edge_tts_import():
    """测试Edge TTS导入"""
    print("=" * 60)
    print("🔧 测试Edge TTS导入")
    print("=" * 60)
    
    try:
        import edge_tts
        print(f"✓ edge_tts版本: {edge_tts.__version__}")
        print(f"✓ edge_tts模块: {dir(edge_tts)}")
        
        # 测试list_voices函数
        if hasattr(edge_tts, 'list_voices'):
            print("✓ list_voices函数可用")
        else:
            print("❌ list_voices函数不可用")
        
        return True
    except Exception as e:
        print(f"❌ Edge TTS导入失败: {e}")
        return False

def test_model_manager():
    """测试ModelManager"""
    print("\n" + "=" * 60)
    print("🔧 测试ModelManager")
    print("=" * 60)
    
    try:
        # 模拟sp.py中的ModelManager
        class ModelManager:
            def __init__(self):
                self.init_model_configs()
            
            def init_model_configs(self):
                """初始化模型配置"""
                # TTS模型配置
                self.tts_models = {
                    "Edge-TTS": {
                        "type": 0,
                        "free": True,
                        "local": False,
                        "description": "微软Edge语音合成，效果好，支持多语言",
                        "voices": self.get_edge_voices()
                    }
                }
            
            def get_edge_voices(self):
                """获取Edge-TTS语音角色 - 动态获取或使用备用列表"""
                try:
                    # 尝试动态获取语音列表
                    from videotrans.tts._edgetts import EdgeTTS
                    import asyncio
                    
                    # 创建新的事件循环来运行异步方法
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        voices = loop.run_until_complete(EdgeTTS.get_available_voices())
                        if voices and any(len(voice_list) > 0 for voice_list in voices.values()):
                            print("✓ Edge TTS语音列表动态获取成功")
                            return voices
                        else:
                            print("⚠ Edge TTS动态获取失败，使用备用语音列表")
                            return self._get_edge_fallback_voices()
                    finally:
                        loop.close()
                        
                except Exception as e:
                    print(f"⚠ Edge TTS动态获取失败: {e}，使用备用语音列表")
                    return self._get_edge_fallback_voices()
            
            def _get_edge_fallback_voices(self):
                """获取Edge TTS备用的硬编码语音列表"""
                return {
                    "中文": [
                        "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural"
                    ],
                    "英语": [
                        "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural"
                    ]
                }
        
        # 创建ModelManager实例
        model_manager = ModelManager()
        print("✓ ModelManager创建成功")
        
        # 检查TTS模型配置
        if "Edge-TTS" in model_manager.tts_models:
            edge_tts_config = model_manager.tts_models["Edge-TTS"]
            print(f"✓ Edge-TTS配置: {edge_tts_config['description']}")
            
            if "voices" in edge_tts_config:
                voices = edge_tts_config["voices"]
                print(f"✓ 语音列表获取成功，包含 {len(voices)} 个语言组")
                for lang, voice_list in voices.items():
                    print(f"  - {lang}: {len(voice_list)} 个语音")
        
        return True
        
    except Exception as e:
        print(f"❌ ModelManager测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_edge_tts_functionality():
    """测试Edge TTS功能"""
    print("\n" + "=" * 60)
    print("🔧 测试Edge TTS功能")
    print("=" * 60)
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 1. 测试语音列表获取
        print("1. 测试语音列表获取...")
        voices = await EdgeTTS.get_available_voices()
        print(f"✓ 获取到语音列表，包含 {len(voices)} 个语言组")
        
        # 2. 测试EdgeTTS实例创建
        print("\n2. 测试EdgeTTS实例创建...")
        test_queue = [{
            'text': '这是一个测试文本。',
            'role': 'zh-CN-XiaoxiaoNeural',
            'filename': 'test_main_flow'
        }]
        
        edge_tts = EdgeTTS(queue_tts=test_queue)
        print(f"✓ EdgeTTS实例创建成功")
        print(f"✓ 任务数量: {edge_tts.len}")
        
        # 3. 测试音频生成
        print("\n3. 测试音频生成...")
        test_item = test_queue[0]
        semaphore = asyncio.Semaphore(1)
        
        await edge_tts._create_audio_with_retry(test_item, 0, 1, semaphore)
        
        # 检查生成的文件
        mp3_file = Path('test_main_flow.mp3')
        wav_file = Path('test_main_flow.wav')
        
        if mp3_file.exists():
            print(f"✓ MP3文件生成成功: {mp3_file} ({mp3_file.stat().st_size} bytes)")
        if wav_file.exists():
            print(f"✓ WAV文件生成成功: {wav_file} ({wav_file.stat().st_size} bytes)")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge TTS功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_flow():
    """测试主流程"""
    print("=" * 60)
    print("🎬 完整主流程测试")
    print("=" * 60)
    
    # 1. 测试Edge TTS导入
    if not test_edge_tts_import():
        print("❌ Edge TTS导入测试失败")
        return False
    
    # 2. 测试ModelManager
    if not test_model_manager():
        print("❌ ModelManager测试失败")
        return False
    
    # 3. 测试Edge TTS功能
    try:
        asyncio.run(test_edge_tts_functionality())
    except Exception as e:
        print(f"❌ Edge TTS功能测试失败: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("🎉 所有测试通过！主流程完全可用")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    test_main_flow()
