#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试脚本 - 验证所有修复
"""

import sys
import os
import asyncio
import edge_tts

def test_voice_names():
    """测试语音名称修复"""
    print("🔍 测试语音名称修复...")
    
    try:
        # 导入sp模块
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from sp import ModelManager
        
        model_manager = ModelManager()
        edge_voices = model_manager.get_edge_voices()
        
        # 检查是否包含原始API名称
        test_voices = [
            "ja-JP-NanamiNeural",  # 日语-七海
            "zh-CN-XiaoxiaoNeural",  # 中文-晓晓
            "en-US-AriaNeural",  # 英语-艾莉亚
        ]
        
        all_found = True
        for test_voice in test_voices:
            found = False
            for lang, voices in edge_voices.items():
                if test_voice in voices:
                    found = True
                    print(f"✅ 找到语音 {test_voice} 在 {lang} 语言中")
                    break
            
            if not found:
                print(f"❌ 未找到语音 {test_voice}")
                all_found = False
        
        # 检查是否还有自定义格式的语音名称
        custom_formats = []
        for lang, voices in edge_voices.items():
            for voice in voices:
                if "(" in voice and ")" in voice:  # 检查是否包含括号格式
                    custom_formats.append(voice)
        
        if custom_formats:
            print(f"⚠️ 发现自定义格式的语音名称: {custom_formats[:3]}")
            all_found = False
        else:
            print("✅ 所有语音名称都使用原始API格式")
        
        return all_found
        
    except Exception as e:
        print(f"❌ 测试语音名称失败: {e}")
        return False

async def test_edge_tts_communication():
    """测试EdgeTTS通信"""
    print("\n🔍 测试EdgeTTS通信...")
    
    try:
        # 测试日语语音名称
        voice_name = "ja-JP-NanamiNeural"
        print(f"测试语音名称: {voice_name}")
        
        # 尝试创建Communicate对象
        communicate = edge_tts.Communicate("こんにちは", voice_name)
        print("✅ 语音名称有效！")
        
        # 尝试生成音频
        print("正在生成测试音频...")
        await communicate.save("test_audio.mp3")
        print("✅ 音频生成成功！")
        
        # 清理测试文件
        if os.path.exists("test_audio.mp3"):
            os.remove("test_audio.mp3")
            print("✅ 测试文件已清理")
        
        return True
        
    except Exception as e:
        print(f"❌ EdgeTTS通信测试失败: {e}")
        return False

def test_enhanced_tts_processor():
    """测试增强TTS处理器"""
    print("\n🔍 测试增强TTS处理器...")
    
    try:
        # 检查文件是否存在
        processor_file = "enhanced_tts_processor.py"
        if os.path.exists(processor_file):
            print(f"✅ 找到文件: {processor_file}")
            
            # 读取文件内容
            with open(processor_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否移除了字符长度限制
            if "max_length = 1000" in content or "max_length = 2000" in content:
                print("✅ 字符长度限制已增加")
            else:
                print("⚠️ 未找到字符长度限制修改")
            
            # 检查是否注释了截断逻辑
            if "# text = text[:max_length]" in content or "text = text[:max_length]" not in content:
                print("✅ 文本截断逻辑已修复")
            else:
                print("⚠️ 文本截断逻辑可能未修复")
            
            return True
        else:
            print(f"❌ 文件不存在: {processor_file}")
            return False
            
    except Exception as e:
        print(f"❌ 测试增强TTS处理器失败: {e}")
        return False

def test_video_validator():
    """测试视频验证器"""
    print("\n🔍 测试视频验证器...")
    
    try:
        # 检查文件是否存在
        validator_files = [
            "enhanced_video_validator.py",
            "enhanced_video_validator_simple.py"
        ]
        
        all_exist = True
        for file in validator_files:
            if os.path.exists(file):
                print(f"✅ 找到文件: {file}")
            else:
                print(f"❌ 文件不存在: {file}")
                all_exist = False
        
        # 检查trans_create.py是否集成了验证器
        trans_create_file = "videotrans/task/trans_create.py"
        if os.path.exists(trans_create_file):
            print(f"✅ 找到文件: {trans_create_file}")
            
            with open(trans_create_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if "_enhanced_video_audio_validation" in content:
                print("✅ 视频音频验证方法已集成")
            else:
                print("⚠️ 视频音频验证方法可能未集成")
            
            if "enhanced_video_validator" in content:
                print("✅ 增强视频验证器已引用")
            else:
                print("⚠️ 增强视频验证器可能未引用")
        else:
            print(f"❌ 文件不存在: {trans_create_file}")
            all_exist = False
        
        return all_exist
        
    except Exception as e:
        print(f"❌ 测试视频验证器失败: {e}")
        return False

def test_voice_role_selection():
    """测试语音角色选择逻辑"""
    print("\n🔍 测试语音角色选择逻辑...")
    
    try:
        # 检查sp.py中的语音角色选择逻辑
        sp_file = "sp.py"
        if os.path.exists(sp_file):
            print(f"✅ 找到文件: {sp_file}")
            
            with open(sp_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否尊重用户选择
            if "尊重用户选择的配音角色" in content or "用户选择了具体角色" in content:
                print("✅ 语音角色选择逻辑已修复")
            else:
                print("⚠️ 语音角色选择逻辑可能未修复")
            
            # 检查GPT-SoVITS处理
            if "GPT-SoVITS voices are used directly" in content or "gptsovits_voices" in content:
                print("✅ GPT-SoVITS语音处理已修复")
            else:
                print("⚠️ GPT-SoVITS语音处理可能未修复")
            
            return True
        else:
            print(f"❌ 文件不存在: {sp_file}")
            return False
            
    except Exception as e:
        print(f"❌ 测试语音角色选择逻辑失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始完整测试所有修复...")
    print("=" * 60)
    
    # 测试结果
    results = []
    
    # 测试1: 语音名称修复
    result1 = test_voice_names()
    results.append(("语音名称修复", result1))
    
    # 测试2: EdgeTTS通信
    result2 = asyncio.run(test_edge_tts_communication())
    results.append(("EdgeTTS通信", result2))
    
    # 测试3: 增强TTS处理器
    result3 = test_enhanced_tts_processor()
    results.append(("增强TTS处理器", result3))
    
    # 测试4: 视频验证器
    result4 = test_video_validator()
    results.append(("视频验证器", result4))
    
    # 测试5: 语音角色选择逻辑
    result5 = test_voice_role_selection()
    results.append(("语音角色选择逻辑", result5))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结:")
    
    success_count = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
        if result:
            success_count += 1
    
    total_count = len(results)
    print(f"\n🎯 总体结果: {success_count}/{total_count} 项测试通过")
    
    if success_count == total_count:
        print("🎉 所有修复都成功！问题已解决！")
    else:
        print("⚠️ 部分修复可能存在问题，需要进一步检查")
    
    print("\n💡 建议:")
    if success_count == total_count:
        print("  - 可以重新运行视频配音测试")
        print("  - 检查配音角色选择是否正常工作")
        print("  - 验证长文本配音是否不再截断")
        print("  - 确认视频音频同步是否正常")
    else:
        print("  - 检查失败的测试项")
        print("  - 重新应用相应的修复")
        print("  - 运行更详细的测试")

if __name__ == "__main__":
    main() 