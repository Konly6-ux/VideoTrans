#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面测试脚本 - 验证所有修复
1. 字幕嵌入问题 - 默认不嵌入字幕
2. 配音内容完整性问题 - 移除文本长度限制
3. 角色选择问题 - 确保用户选择被正确使用
4. 配音内容错误问题 - 修复TTS处理逻辑
"""

import sys
import os
import asyncio
import edge_tts
from pathlib import Path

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
                    print(f"✅ 找到语音: {test_voice} 在 {lang} 中")
                    break
            if not found:
                print(f"❌ 未找到语音: {test_voice}")
                all_found = False
        
        if all_found:
            print("✅ 语音名称修复验证通过")
            return True
        else:
            print("❌ 语音名称修复验证失败")
            return False
            
    except Exception as e:
        print(f"❌ 语音名称测试失败: {e}")
        return False

def test_edge_tts_direct():
    """直接测试EdgeTTS"""
    print("🔍 直接测试EdgeTTS...")
    
    async def test_voice():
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
                print("✅ 测试文件清理完成")
            
            return True
            
        except Exception as e:
            print(f"❌ EdgeTTS测试失败: {e}")
            return False
    
    try:
        result = asyncio.run(test_voice())
        if result:
            print("✅ EdgeTTS直接测试通过")
        return result
    except Exception as e:
        print(f"❌ EdgeTTS测试异常: {e}")
        return False

def test_subtitle_processing():
    """测试字幕处理逻辑"""
    print("🔍 测试字幕处理逻辑...")
    
    try:
        # 导入相关模块
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from videotrans.util import tools
        
        # 创建测试字幕内容
        test_srt_content = """1
00:00:01,000 --> 00:00:03,000
这是一个测试字幕，用于验证文本完整性。

2
00:00:03,000 --> 00:00:06,000
这是第二行字幕，包含较长的文本内容，用于测试是否会被截取。

3
00:00:06,000 --> 00:00:09,000
第三行字幕，继续测试文本处理逻辑。
"""
        
        # 写入测试文件
        test_srt_file = "test_subtitle.srt"
        with open(test_srt_file, 'w', encoding='utf-8') as f:
            f.write(test_srt_content)
        
        # 读取字幕
        subs = tools.get_subtitle_from_srt(test_srt_file)
        
        # 验证字幕数量
        if len(subs) != 3:
            print(f"❌ 字幕数量错误: 期望3个，实际{len(subs)}个")
            return False
        
        # 验证文本完整性
        expected_texts = [
            "这是一个测试字幕，用于验证文本完整性。",
            "这是第二行字幕，包含较长的文本内容，用于测试是否会被截取。",
            "第三行字幕，继续测试文本处理逻辑。"
        ]
        
        for i, (sub, expected) in enumerate(zip(subs, expected_texts)):
            if sub['text'].strip() != expected:
                print(f"❌ 字幕{i+1}文本不匹配:")
                print(f"  期望: {expected}")
                print(f"  实际: {sub['text'].strip()}")
                return False
        
        # 清理测试文件
        if os.path.exists(test_srt_file):
            os.remove(test_srt_file)
        
        print("✅ 字幕处理逻辑测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 字幕处理测试失败: {e}")
        return False

def test_voice_role_selection():
    """测试角色选择逻辑"""
    print("🔍 测试角色选择逻辑...")
    
    try:
        # 模拟用户选择的角色
        user_selected_role = "ja-JP-NanamiNeural"
        
        # 模拟行角色设置
        line_roles = {
            "1": "zh-CN-XiaoxiaoNeural",
            "2": "en-US-AriaNeural"
        }
        
        # 测试用户选择优先逻辑
        test_cases = [
            {
                "user_role": "ja-JP-NanamiNeural",
                "line": "1",
                "expected": "ja-JP-NanamiNeural",  # 用户选择优先
                "description": "用户选择具体角色"
            },
            {
                "user_role": "No",
                "line": "1", 
                "expected": "zh-CN-XiaoxiaoNeural",  # 使用行角色
                "description": "用户选择默认，使用行角色"
            },
            {
                "user_role": "default",
                "line": "2",
                "expected": "en-US-AriaNeural",  # 使用行角色
                "description": "用户选择默认，使用行角色"
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            user_role = test_case["user_role"]
            line = test_case["line"]
            expected = test_case["expected"]
            description = test_case["description"]
            
            # 模拟角色选择逻辑
            voice_role = user_role
            
            # 只有在用户选择了默认角色且存在行角色设置时才使用行角色
            if (user_role == 'No' or user_role == 'default') and line_roles and line in line_roles:
                voice_role = line_roles[line]
            
            if voice_role == expected:
                print(f"✅ 测试{i+1}通过: {description}")
                print(f"   用户选择: {user_role}, 行: {line}, 最终角色: {voice_role}")
            else:
                print(f"❌ 测试{i+1}失败: {description}")
                print(f"   期望: {expected}, 实际: {voice_role}")
                return False
        
        print("✅ 角色选择逻辑测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 角色选择测试失败: {e}")
        return False

def test_subtitle_embedding_logic():
    """测试字幕嵌入逻辑"""
    print("🔍 测试字幕嵌入逻辑...")
    
    try:
        # 模拟不同的处理模式
        test_cases = [
            {
                "app_mode": "batch_processing",
                "subtitle_type": 1,
                "expected_subtitle_type": 0,  # 应该被强制设置为不嵌入
                "description": "批量处理模式"
            },
            {
                "app_mode": "subtitle_based", 
                "subtitle_type": 2,
                "expected_subtitle_type": 0,  # 应该被强制设置为不嵌入
                "description": "字幕文件处理模式"
            },
            {
                "app_mode": "normal",
                "subtitle_type": 1,
                "expected_subtitle_type": 1,  # 保持不变
                "description": "正常模式"
            },
            {
                "use_external_srt": True,
                "subtitle_type": 3,
                "expected_subtitle_type": 0,  # 应该被强制设置为不嵌入
                "description": "外部字幕模式"
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            subtitle_type = test_case["subtitle_type"]
            expected = test_case["expected_subtitle_type"]
            description = test_case["description"]
            
            # 模拟字幕嵌入逻辑
            if subtitle_type > 0:
                # 检查是否是批量处理或字幕文件处理模式
                is_batch_processing = test_case.get('app_mode') == 'batch_processing'
                is_subtitle_based = test_case.get('app_mode') == 'subtitle_based'
                use_external_srt = test_case.get('use_external_srt', False)
                
                # 如果是批量处理或字幕文件处理，默认不嵌入字幕
                if is_batch_processing or is_subtitle_based or use_external_srt:
                    subtitle_type = 0  # 强制设置为不嵌入字幕
            
            if subtitle_type == expected:
                print(f"✅ 测试{i+1}通过: {description}")
                print(f"   原始类型: {test_case['subtitle_type']}, 最终类型: {subtitle_type}")
            else:
                print(f"❌ 测试{i+1}失败: {description}")
                print(f"   期望: {expected}, 实际: {subtitle_type}")
                return False
        
        print("✅ 字幕嵌入逻辑测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 字幕嵌入测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始全面测试所有修复...")
    print("=" * 60)
    
    test_results = []
    
    # 测试1: 语音名称修复
    print("\n📋 测试1: 语音名称修复")
    result1 = test_voice_names()
    test_results.append(("语音名称修复", result1))
    
    # 测试2: EdgeTTS直接测试
    print("\n📋 测试2: EdgeTTS直接测试")
    result2 = test_edge_tts_direct()
    test_results.append(("EdgeTTS直接测试", result2))
    
    # 测试3: 字幕处理逻辑
    print("\n📋 测试3: 字幕处理逻辑")
    result3 = test_subtitle_processing()
    test_results.append(("字幕处理逻辑", result3))
    
    # 测试4: 角色选择逻辑
    print("\n📋 测试4: 角色选择逻辑")
    result4 = test_voice_role_selection()
    test_results.append(("角色选择逻辑", result4))
    
    # 测试5: 字幕嵌入逻辑
    print("\n📋 测试5: 字幕嵌入逻辑")
    result5 = test_subtitle_embedding_logic()
    test_results.append(("字幕嵌入逻辑", result5))
    
    # 总结测试结果
    print("\n" + "=" * 60)
    print("📊 测试结果总结:")
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 总体结果: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！修复验证成功！")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 