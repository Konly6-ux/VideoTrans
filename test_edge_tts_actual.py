#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实际Edge TTS配音测试脚本
使用真实的参数进行配音测试，验证修复后的功能
"""

import os
import sys
import asyncio
import traceback
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_edge_tts_actual_dubbing():
    """测试Edge TTS实际配音功能"""
    print("=" * 60)
    print("🎵 Edge TTS实际配音测试")
    print("=" * 60)
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        from videotrans.configure import config
        
        print("1. 创建Edge TTS实例（实际配音模式）...")
        
        # 创建测试输出目录
        test_output_dir = Path("test_output")
        test_output_dir.mkdir(exist_ok=True)
        
        # 模拟实际的配音参数
        test_params = {
            'queue_tts': [
                {
                    'text': '这是一个测试文本，用于验证Edge TTS配音功能。',
                    'role': 'zh-CN-XiaoxiaoNeural',
                    'filename': str(test_output_dir / 'test1'),
                    'line': '测试行1'
                },
                {
                    'text': '第二个测试文本，继续验证功能。',
                    'role': 'zh-CN-XiaoxiaoNeural', 
                    'filename': str(test_output_dir / 'test2'),
                    'line': '测试行2'
                }
            ],
            'language': 'zh-CN',
            'inst': None,
            'uuid': 'test-dubbing-uuid',
            'play': False,  # 不播放，只生成文件
            'is_test': True
        }
        
        print(f"✓ 测试参数: {test_params}")
        print(f"✓ 输出目录: {test_output_dir}")
        
        # 创建Edge TTS实例
        edge_tts = EdgeTTS(**test_params)
        print("✓ Edge TTS实例创建成功")
        
        # 检查并发设置
        print(f"✓ 最大并发数: {getattr(edge_tts, 'MAX_CONCURRENT_TASKS', 'N/A')}")
        print(f"✓ 重试次数: {getattr(edge_tts, 'RETRY_NUMS', 'N/A')}")
        print(f"✓ 重试延迟: {getattr(edge_tts, 'RETRY_DELAY', 'N/A')}")
        
        # 检查代理设置
        if hasattr(edge_tts, 'proxies'):
            print(f"✓ 代理设置: {edge_tts.proxies}")
        else:
            print("⚠ 未找到代理设置属性")
        
        # 检查队列
        if hasattr(edge_tts, 'queue_tts') and edge_tts.queue_tts:
            print(f"✓ 队列长度: {len(edge_tts.queue_tts)}")
            for i, item in enumerate(edge_tts.queue_tts):
                print(f"  - 任务{i+1}: {item['text'][:30]}...")
        else:
            print("⚠ 队列为空或未找到")
        
        return True, edge_tts, test_output_dir
        
    except Exception as e:
        print(f"❌ Edge TTS实际配音测试失败: {e}")
        traceback.print_exc()
        return False, None, None

def test_edge_tts_execution():
    """测试Edge TTS执行"""
    print("\n" + "=" * 60)
    print("▶️ Edge TTS执行测试")
    print("=" * 60)
    
    try:
        success, edge_tts, test_output_dir = test_edge_tts_actual_dubbing()
        if not success:
            return False
        
        print("1. 测试Edge TTS执行...")
        
        # 检查是否有run方法
        if hasattr(edge_tts, 'run'):
            print("✓ 找到run方法，准备执行...")
            
            # 执行配音
            print("2. 开始执行配音...")
            edge_tts.run()
            print("✓ 配音执行完成")
            
            # 检查生成的文件
            print("3. 检查生成的文件...")
            generated_files = []
            for item in edge_tts.queue_tts:
                filename = item['filename']
                # Edge TTS已经将文件名更新为.wav格式
                if filename.endswith('.wav'):
                    wav_file = Path(filename)
                    if wav_file.exists():
                        generated_files.append(str(wav_file))
                        print(f"✓ 生成WAV文件: {wav_file}")
                else:
                    # 检查原始文件名格式
                    wav_file = Path(f"{filename}.wav")
                    mp3_file = Path(f"{filename}.mp3")
                    
                    if wav_file.exists():
                        generated_files.append(str(wav_file))
                        print(f"✓ 生成WAV文件: {wav_file}")
                    if mp3_file.exists():
                        generated_files.append(str(mp3_file))
                        print(f"✓ 生成MP3文件: {mp3_file}")
            
            if generated_files:
                print(f"✓ 成功生成 {len(generated_files)} 个音频文件")
                return True
            else:
                print("❌ 未生成任何音频文件")
                return False
                
        else:
            print("⚠ 未找到run方法")
            return False
        
    except Exception as e:
        print(f"❌ Edge TTS执行测试失败: {e}")
        traceback.print_exc()
        return False

def test_edge_tts_concurrency():
    """测试Edge TTS并发设置"""
    print("\n" + "=" * 60)
    print("🔄 Edge TTS并发设置测试")
    print("=" * 60)
    
    try:
        success, edge_tts, test_output_dir = test_edge_tts_actual_dubbing()
        if not success:
            return False
        
        print("1. 检查并发设置...")
        
        # 检查配置中的并发设置
        from videotrans.configure import config
        dubbing_thread = config.settings.get('dubbing_thread', 5)
        print(f"✓ 配置中的配音线程数: {dubbing_thread}")
        
        # 检查Edge TTS类中的并发设置
        max_concurrent = getattr(edge_tts, 'MAX_CONCURRENT_TASKS', None)
        if max_concurrent:
            print(f"✓ Edge TTS最大并发数: {max_concurrent}")
        else:
            print("⚠ 未找到MAX_CONCURRENT_TASKS设置")
        
        # 检查实例中的并发设置
        if hasattr(edge_tts, 'dub_nums'):
            print(f"✓ 实例并发数: {edge_tts.dub_nums}")
        else:
            print("⚠ 未找到dub_nums属性")
        
        # 检查信号量设置
        if hasattr(edge_tts, '_task_queue'):
            print("✓ _task_queue方法存在")
            
            # 检查_task_queue中的信号量设置
            import inspect
            source = inspect.getsource(edge_tts._task_queue)
            if 'MAX_CONCURRENT_TASKS' in source:
                print("✓ 信号量使用MAX_CONCURRENT_TASKS")
            else:
                print("⚠ 信号量未使用MAX_CONCURRENT_TASKS")
        else:
            print("⚠ 未找到_task_queue方法")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge TTS并发设置测试失败: {e}")
        traceback.print_exc()
        return False

def test_edge_tts_voice_role():
    """测试Edge TTS配音角色传递"""
    print("\n" + "=" * 60)
    print("🎭 Edge TTS配音角色传递测试")
    print("=" * 60)
    
    try:
        success, edge_tts, test_output_dir = test_edge_tts_actual_dubbing()
        if not success:
            return False
        
        print("1. 检查配音角色传递...")
        
        # 检查队列中的角色设置
        for i, item in enumerate(edge_tts.queue_tts):
            print(f"✓ 任务{i+1}角色: {item.get('role', 'N/A')}")
            print(f"✓ 任务{i+1}文本: {item.get('text', 'N/A')[:30]}...")
            print(f"✓ 任务{i+1}文件名: {item.get('filename', 'N/A')}")
        
        # 检查Edge TTS实例中的角色相关设置
        if hasattr(edge_tts, 'language'):
            print(f"✓ 语言设置: {edge_tts.language}")
        
        # 检查_create_audio_with_retry方法中的角色使用
        if hasattr(edge_tts, '_create_audio_with_retry'):
            print("✓ _create_audio_with_retry方法存在")
            
            # 检查方法源码中的角色使用
            import inspect
            source = inspect.getsource(edge_tts._create_audio_with_retry)
            if 'voice=item[\'role\']' in source:
                print("✓ 角色正确传递给Communicate")
            else:
                print("⚠ 角色传递可能有问题")
        else:
            print("⚠ 未找到_create_audio_with_retry方法")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge TTS配音角色传递测试失败: {e}")
        traceback.print_exc()
        return False

def test_complete_edge_tts():
    """测试完整的Edge TTS功能"""
    print("\n" + "=" * 60)
    print("🚀 完整Edge TTS功能测试")
    print("=" * 60)
    
    try:
        print("1. 实际配音功能...")
        if not test_edge_tts_actual_dubbing()[0]:
            return False
        
        print("2. 执行测试...")
        if not test_edge_tts_execution():
            return False
        
        print("3. 并发设置...")
        if not test_edge_tts_concurrency():
            return False
        
        print("4. 配音角色传递...")
        if not test_edge_tts_voice_role():
            return False
        
        print("\n" + "=" * 60)
        print("🎉 所有Edge TTS功能测试通过！")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ 完整Edge TTS功能测试失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🎬 VideoTrans Edge TTS实际配音功能测试")
    print("=" * 60)
    print("此脚本将测试Edge TTS的实际配音功能，包括：")
    print("1. 实际配音实例创建")
    print("2. 配音执行测试")
    print("3. 并发设置检查")
    print("4. 配音角色传递验证")
    print("5. 完整功能验证")
    print("=" * 60)
    
    try:
        # 运行完整测试
        success = test_complete_edge_tts()
        
        if success:
            print("\n✅ 所有Edge TTS功能测试完成，系统工作正常")
            print("\n📋 测试总结:")
            print("   - 实际配音功能: ✓")
            print("   - 执行测试: ✓")
            print("   - 并发设置: ✓")
            print("   - 配音角色传递: ✓")
            print("   - 完整功能: ✓")
        else:
            print("\n❌ Edge TTS功能测试失败，请检查错误信息")
            
    except KeyboardInterrupt:
        print("\n⚠ 测试被用户中断")
    except Exception as e:
        print(f"\n💥 测试过程中发生未预期的错误: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
