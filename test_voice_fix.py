#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试语音名称修复脚本
验证EdgeTTS语音名称是否正确使用原始API名称
"""

import sys
import os
import asyncio
import edge_tts

def test_edge_tts_voices():
    """测试EdgeTTS语音名称是否有效"""
    print("🔍 测试EdgeTTS语音名称...")
    
    # 测试一些常见的语音名称
    test_voices = [
        "ja-JP-NanamiNeural",  # 日语-七海
        "zh-CN-XiaoxiaoNeural",  # 中文-晓晓
        "en-US-AriaNeural",  # 英语-艾莉亚
        "ko-KR-SunHiNeural",  # 韩语-善希
        "fr-FR-DeniseNeural",  # 法语-丹妮丝
    ]
    
    async def test_voice(voice_name):
        """测试单个语音名称"""
        try:
            # 尝试创建Communicate对象
            communicate = edge_tts.Communicate("测试文本", voice_name)
            print(f"✅ {voice_name} - 有效")
            return True
        except Exception as e:
            print(f"❌ {voice_name} - 无效: {e}")
            return False
    
    async def run_tests():
        """运行所有测试"""
        results = []
        for voice in test_voices:
            result = await test_voice(voice)
            results.append(result)
        
        success_count = sum(results)
        total_count = len(results)
        print(f"\n📊 测试结果: {success_count}/{total_count} 个语音名称有效")
        
        if success_count == total_count:
            print("🎉 所有语音名称都有效！修复成功！")
        else:
            print("⚠️ 部分语音名称无效，需要进一步检查")
    
    # 运行测试
    asyncio.run(run_tests())

def test_sp_voice_list():
    """测试sp.py中的语音列表"""
    print("\n🔍 测试sp.py中的语音列表...")
    
    try:
        # 导入sp模块
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from sp import ModelManager
        
        model_manager = ModelManager()
        edge_voices = model_manager.get_edge_voices()
        
        print("📋 获取到的Edge-TTS语音列表:")
        for lang, voices in edge_voices.items():
            print(f"  {lang}: {len(voices)} 个语音")
            # 显示前3个语音作为示例
            for i, voice in enumerate(voices[:3]):
                print(f"    {i+1}. {voice}")
            if len(voices) > 3:
                print(f"    ... 还有 {len(voices)-3} 个语音")
        
        # 检查是否包含原始API名称
        test_voice = "ja-JP-NanamiNeural"
        found = False
        for lang, voices in edge_voices.items():
            if test_voice in voices:
                found = True
                print(f"✅ 找到测试语音 {test_voice} 在 {lang} 语言中")
                break
        
        if not found:
            print(f"❌ 未找到测试语音 {test_voice}")
        
    except Exception as e:
        print(f"❌ 测试sp.py失败: {e}")

def test_enhanced_main_voice_list():
    """测试enhanced_main.py中的语音列表"""
    print("\n🔍 测试enhanced_main.py中的语音列表...")
    
    try:
        # 导入enhanced_main模块
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'videotrans', 'gui'))
        from enhanced_main import ModelManager
        
        model_manager = ModelManager()
        edge_voices = model_manager.get_edge_voices()
        
        print("📋 获取到的Edge-TTS语音列表:")
        for lang, voices in edge_voices.items():
            print(f"  {lang}: {len(voices)} 个语音")
            # 显示前3个语音作为示例
            for i, voice in enumerate(voices[:3]):
                print(f"    {i+1}. {voice}")
            if len(voices) > 3:
                print(f"    ... 还有 {len(voices)-3} 个语音")
        
        # 检查是否包含原始API名称
        test_voice = "ja-JP-NanamiNeural"
        found = False
        for lang, voices in edge_voices.items():
            if test_voice in voices:
                found = True
                print(f"✅ 找到测试语音 {test_voice} 在 {lang} 语言中")
                break
        
        if not found:
            print(f"❌ 未找到测试语音 {test_voice}")
        
    except Exception as e:
        print(f"❌ 测试enhanced_main.py失败: {e}")

def test_tools_edge_rolelist():
    """测试tools.py中的get_edge_rolelist函数"""
    print("\n🔍 测试tools.py中的get_edge_rolelist函数...")
    
    try:
        # 导入tools模块
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'videotrans', 'util'))
        from tools import get_edge_rolelist
        
        edge_roles = get_edge_rolelist()
        
        if edge_roles:
            print("📋 获取到的Edge-TTS角色列表:")
            for lang_code, roles in edge_roles.items():
                print(f"  {lang_code}: {len(roles)} 个角色")
                # 显示前3个角色作为示例
                for i, role in enumerate(roles[:3]):
                    print(f"    {i+1}. {role}")
                if len(roles) > 3:
                    print(f"    ... 还有 {len(roles)-3} 个角色")
            
            # 检查是否包含原始API名称
            test_voice = "ja-JP-NanamiNeural"
            found = False
            for lang_code, roles in edge_roles.items():
                if test_voice in roles:
                    found = True
                    print(f"✅ 找到测试语音 {test_voice} 在 {lang_code} 语言中")
                    break
            
            if not found:
                print(f"❌ 未找到测试语音 {test_voice}")
        else:
            print("❌ 获取Edge-TTS角色列表失败")
        
    except Exception as e:
        print(f"❌ 测试tools.py失败: {e}")

def main():
    """主函数"""
    print("🚀 开始测试语音名称修复...")
    print("=" * 50)
    
    # 测试1: 直接测试EdgeTTS语音名称
    test_edge_tts_voices()
    
    # 测试2: 测试sp.py中的语音列表
    test_sp_voice_list()
    
    # 测试3: 测试enhanced_main.py中的语音列表
    test_enhanced_main_voice_list()
    
    # 测试4: 测试tools.py中的get_edge_rolelist函数
    test_tools_edge_rolelist()
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！")
    print("\n💡 如果所有测试都通过，说明语音名称修复成功。")
    print("💡 如果仍有问题，请检查相关文件中的语音名称配置。")

if __name__ == "__main__":
    main() 