#!/usr/bin/env python3
"""
测试start_processing方法的关键检查点
模拟点击开始处理按钮的行为，找出失败原因
"""

import os
import sys
import traceback
from pathlib import Path

def test_basic_requirements():
    """测试基本环境要求"""
    print("🔍 测试基本环境要求...")
    
    # 1. 检查当前目录
    print(f"📁 当前工作目录: {os.getcwd()}")
    
    # 2. 检查Python版本
    print(f"🐍 Python版本: {sys.version}")
    
    # 3. 检查关键模块导入
    modules_to_check = [
        'PySide6.QtCore',
        'PySide6.QtWidgets', 
        'PySide6.QtGui',
        'videotrans.configure',
        'videotrans.task.trans_create',
        'videotrans.util.tools',
        'videotrans.recognition',
        'videotrans.translator',
        'videotrans.tts'
    ]
    
    failed_imports = []
    for module in modules_to_check:
        try:
            __import__(module)
            print(f"✅ {module} 导入成功")
        except ImportError as e:
            print(f"❌ {module} 导入失败: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"🚨 {len(failed_imports)} 个模块导入失败")
        return False
    
    print("✅ 所有模块导入成功")
    return True

def test_file_structure():
    """测试文件结构"""
    print("\n🔍 测试文件结构...")
    
    required_files = [
        'sp.py',
        'videotrans/__init__.py',
        'videotrans/configure/__init__.py',
        'videotrans/task/__init__.py',
        'videotrans/util/__init__.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path} 存在")
        else:
            print(f"❌ {file_path} 不存在")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"🚨 {len(missing_files)} 个必要文件缺失")
        return False
    
    print("✅ 所有必要文件存在")
    return True

def test_model_manager():
    """测试模型管理器"""
    print("\n🔍 测试模型管理器...")
    
    try:
        # 尝试导入和初始化模型管理器
        sys.path.insert(0, '.')
        from sp import ModelManager
        
        print("✅ ModelManager类导入成功")
        
        # 尝试创建实例
        model_manager = ModelManager()
        print("✅ ModelManager实例创建成功")
        
        # 测试模型配置
        if hasattr(model_manager, 'model_configs'):
            print(f"✅ 模型配置存在，包含 {len(model_manager.model_configs)} 个配置")
        else:
            print("❌ 模型配置不存在")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 模型管理器测试失败: {e}")
        traceback.print_exc()
        return False

def test_multitask_thread():
    """测试多任务处理线程"""
    print("\n🔍 测试多任务处理线程...")
    
    try:
        sys.path.insert(0, '.')
        from sp import MultiTaskProcessingThread
        
        print("✅ MultiTaskProcessingThread类导入成功")
        
        # 测试线程创建
        test_tasks = [{'name': 'test', 'video_path': 'test.mp4', 'subtitle_path': None, 'status': 'pending'}]
        test_output_dir = '/tmp/test_output'
        test_settings = {
            'source_language': '自动检测',
            'target_language': '中文',
            'recognition_model': 'Faster-Whisper(本地)',
            'recognition_submodel': 'medium',
            'translation_model': 'FreeGoogle',
            'tts_model': 'Edge-TTS',
            'voice_role': 'zh-CN-XiaoxiaoNeural',
            'preserve_breath': True,
            'auto_speed': True,
            'auto_align': True,
            'only_video': False,
            'clear_cache': False,
            'cuda_settings': {'use_cuda': False}
        }
        
        # 创建测试输出目录
        Path(test_output_dir).mkdir(parents=True, exist_ok=True)
        
        # 尝试创建线程实例
        thread = MultiTaskProcessingThread(test_tasks, test_output_dir, test_settings)
        print("✅ MultiTaskProcessingThread实例创建成功")
        
        # 检查线程属性
        print(f"✅ 线程任务数: {len(thread.tasks)}")
        print(f"✅ 线程输出目录: {thread.output_dir}")
        print(f"✅ 线程设置: {len(thread.settings)} 个配置项")
        
        return True
        
    except Exception as e:
        print(f"❌ 多任务处理线程测试失败: {e}")
        traceback.print_exc()
        return False

def test_gptsovits_verification():
    """测试GPT-SoVITS验证"""
    print("\n🔍 测试GPT-SoVITS验证...")
    
    try:
        # 检查音色配置文件
        config_file = Path("voice_clone_config.json")
        if config_file.exists():
            print("✅ 音色配置文件存在")
            
            import json
            with open(config_file, 'r', encoding='utf-8') as f:
                voice_configs = json.load(f)
            
            print(f"✅ 音色配置加载成功，包含 {len(voice_configs)} 个配置")
            
            # 检查配置有效性
            valid_configs = 0
            for name, config in voice_configs.items():
                audio_path = config.get("ref_audio_path") or config.get("audio_path")
                if audio_path and Path(audio_path).exists():
                    valid_configs += 1
                    print(f"✅ 音色 '{name}' 配置有效")
                else:
                    print(f"❌ 音色 '{name}' 音频文件不存在: {audio_path}")
            
            print(f"✅ 有效音色配置数: {valid_configs}/{len(voice_configs)}")
            
        else:
            print("ℹ️ 音色配置文件不存在（如果不使用GPT-SoVITS则正常）")
        
        return True
        
    except Exception as e:
        print(f"❌ GPT-SoVITS验证测试失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试start_processing关键检查点...")
    print("=" * 60)
    
    tests = [
        ("基本环境要求", test_basic_requirements),
        ("文件结构", test_file_structure),
        ("模型管理器", test_model_manager),
        ("多任务处理线程", test_multitask_thread),
        ("GPT-SoVITS验证", test_gptsovits_verification)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                failed += 1
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            failed += 1
            print(f"❌ {test_name} 测试异常: {e}")
        
        print("-" * 40)
    
    print(f"\n📊 测试结果: {passed} 通过, {failed} 失败")
    
    if failed > 0:
        print("\n🔧 建议修复以下问题:")
        print("1. 确保所有必要模块都能正常导入")
        print("2. 检查videotrans模块的完整性")
        print("3. 验证模型管理器配置")
        print("4. 确保多任务处理线程能够正常创建")
        print("5. 如果使用GPT-SoVITS，检查音色配置文件")
    else:
        print("\n✅ 所有测试通过！start_processing应该能够正常工作")

if __name__ == "__main__":
    main() 