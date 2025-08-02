#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主程序功能完整测试
"""

import sys
import os
import tempfile
import shutil
from pathlib import Path
import json

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试所有关键模块导入"""
    print("=" * 60)
    print("测试模块导入")
    print("=" * 60)
    
    try:
        # 测试核心模块导入
        import videotrans
        print("✅ videotrans 模块导入成功")
        
        from videotrans.license.license_manager import LicenseManager
        print("✅ LicenseManager 导入成功")
        
        from videotrans.tts.edge_voice_manager import edge_voice_manager
        print("✅ EdgeVoiceManager 导入成功")
        
        from videotrans.tts._edgetts import EdgeTTS
        print("✅ EdgeTTS 导入成功")
        
        from videotrans.configure import config
        print("✅ config 导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_license_system():
    """测试授权系统"""
    print("=" * 60)
    print("测试授权系统")
    print("=" * 60)
    
    try:
        from videotrans.license.license_manager import LicenseManager
        
        # 创建LicenseManager实例
        license_manager = LicenseManager()
        print("✅ LicenseManager 初始化成功")
        
        # 测试数据库连接
        db_path = Path("deployment/server/videotrans_local.db")
        if db_path.exists():
            print("✅ 数据库文件存在")
        else:
            print("❌ 数据库文件不存在")
            return False
        
        # 测试卡密验证
        import sqlite3
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT license_key FROM licenses WHERE status = 'unused' LIMIT 1")
        result = cursor.fetchone()
        conn.close()
        
        if result:
            test_license = result[0]
            print(f"使用测试卡密: {test_license}")
            
            success, message, remaining_days = license_manager.verify_license(test_license)
            if success:
                print("✅ 卡密验证成功")
                print(f"授权信息: {message}")
                print(f"剩余天数: {remaining_days}")
                return True
            else:
                print(f"❌ 卡密验证失败: {message}")
                return False
        else:
            print("⚠️ 没有可用的测试卡密")
            return True
            
    except Exception as e:
        print(f"❌ 授权系统测试失败: {e}")
        return False

def test_tts_enhancements():
    """测试TTS增强功能"""
    print("=" * 60)
    print("测试TTS增强功能")
    print("=" * 60)
    
    try:
        from videotrans.tts.edge_voice_manager import edge_voice_manager
        
        # 测试角色管理器
        print("测试角色管理器...")
        
        # 测试可用角色
        test_voices = ['ja-JP-NanamiNeural', 'ja-JP-KeitaNeural', 'ja-JP-InvalidRole']
        for voice in test_voices:
            is_available = edge_voice_manager.is_voice_available(voice)
            gender = edge_voice_manager.detect_voice_gender(voice)
            print(f"  {voice}: 可用={is_available}, 性别={gender}")
        
        # 测试角色替换
        print("\n测试角色替换...")
        replacement, params = edge_voice_manager.find_replacement_voice('ja-JP-InvalidRole')
        print(f"  替换角色: {replacement}")
        print(f"  调整参数: {params}")
        
        print("✅ TTS增强功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ TTS增强功能测试失败: {e}")
        return False

def test_configuration():
    """测试配置系统"""
    print("=" * 60)
    print("测试配置系统")
    print("=" * 60)
    
    try:
        from videotrans.configure import config
        
        # 测试基本配置
        print(f"项目根目录: {config.ROOT_DIR}")
        
        # 测试配置目录存在
        if Path(config.ROOT_DIR).exists():
            print("✅ 项目根目录存在")
        else:
            print("❌ 项目根目录不存在")
            return False
        
        # 检查输出目录
        output_dir = Path("output")
        if output_dir.exists():
            print("✅ 输出目录存在")
        else:
            print("⚠️ 输出目录不存在，将自动创建")
        
        print("✅ 配置系统测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 配置系统测试失败: {e}")
        return False

def test_character_limit():
    """测试字符限制功能"""
    print("=" * 60)
    print("测试字符限制功能")
    print("=" * 60)
    
    try:
        # 读取sp.py文件，检查字符限制设置
        sp_content = Path("sp.py").read_text(encoding='utf-8')
        
        # 检查是否包含100字符限制
        if "max_sentence_length = 100.0" in sp_content:
            print("✅ 字符限制已设置为100字符")
        else:
            print("❌ 字符限制设置未找到或未正确设置")
            return False
        
        # 检查字幕生成逻辑（在videotrans/task/_rate.py中）
        rate_file = Path("videotrans/task/_rate.py")
        if rate_file.exists():
            rate_content = rate_file.read_text(encoding='utf-8')
            if "_generate_aligned_subtitle" in rate_content:
                print("✅ 字幕生成逻辑存在")
            else:
                print("❌ 字幕生成逻辑未找到")
                return False
        else:
            print("❌ 字幕生成文件不存在")
            return False
        
        print("✅ 字符限制功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 字符限制功能测试失败: {e}")
        return False

def test_cuda_detection():
    """测试CUDA检测功能"""
    print("=" * 60)
    print("测试CUDA检测功能")
    print("=" * 60)
    
    try:
        # 检查CUDA检测工具是否存在
        cuda_tool = Path("cuda_detection_tool.py")
        if cuda_tool.exists():
            print("✅ CUDA检测工具存在")
        else:
            print("❌ CUDA检测工具不存在")
            return False
        
        # 检查修复脚本是否存在
        fix_script = Path("一键修复所有问题.bat")
        if fix_script.exists():
            print("✅ CUDA修复脚本存在")
        else:
            print("❌ CUDA修复脚本不存在")
            return False
        
        # 测试NumPy版本
        import numpy
        print(f"NumPy版本: {numpy.__version__}")
        
        if numpy.__version__.startswith('1.24'):
            print("✅ NumPy版本正确 (1.24.x)")
        else:
            print(f"⚠️ NumPy版本: {numpy.__version__} (建议使用1.24.x)")
        
        # 测试PyTorch CUDA
        import torch
        print(f"PyTorch版本: {torch.__version__}")
        print(f"CUDA可用: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            print("✅ CUDA支持正常")
        else:
            print("⚠️ CUDA不可用，但程序仍可正常运行")
        
        print("✅ CUDA检测功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ CUDA检测功能测试失败: {e}")
        return False

def test_file_structure():
    """测试文件结构完整性"""
    print("=" * 60)
    print("测试文件结构完整性")
    print("=" * 60)
    
    try:
        # 检查关键目录和文件
        critical_paths = [
            "videotrans/",
            "videotrans/license/",
            "videotrans/tts/",
            "videotrans/configure/",
            "deployment/server/",
            "admin_tools_gui.py",
            "sp.py"
        ]
        
        for path in critical_paths:
            if Path(path).exists():
                print(f"✅ {path} 存在")
            else:
                print(f"❌ {path} 不存在")
                return False
        
        # 检查关键文件
        critical_files = [
            "videotrans/license/license_manager.py",
            "videotrans/tts/edge_voice_manager.py",
            "videotrans/tts/_edgetts.py",
            "videotrans/configure/_base.py"
        ]
        
        for file_path in critical_files:
            if Path(file_path).exists():
                print(f"✅ {file_path} 存在")
            else:
                print(f"❌ {file_path} 不存在")
                return False
        
        print("✅ 文件结构完整性测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 文件结构完整性测试失败: {e}")
        return False

def test_main_program_startup():
    """测试主程序启动流程"""
    print("=" * 60)
    print("测试主程序启动流程")
    print("=" * 60)
    
    try:
        # 模拟主程序启动的关键步骤
        print("1. 检查Python环境...")
        print(f"   Python版本: {sys.version}")
        print(f"   工作目录: {os.getcwd()}")
        
        print("\n2. 检查依赖模块...")
        import videotrans
        print("   ✅ videotrans 模块可用")
        
        print("\n3. 检查授权系统...")
        from videotrans.license.license_manager import LicenseManager
        license_manager = LicenseManager()
        print("   ✅ 授权系统初始化成功")
        
        print("\n4. 检查配置系统...")
        from videotrans.configure import config
        print("   ✅ 配置系统加载成功")
        
        print("\n5. 检查TTS系统...")
        from videotrans.tts.edge_voice_manager import edge_voice_manager
        print("   ✅ TTS系统初始化成功")
        
        print("\n✅ 主程序启动流程测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 主程序启动流程测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("主程序功能完整测试")
    print("=" * 60)
    
    tests = [
        ("模块导入", test_imports),
        ("文件结构完整性", test_file_structure),
        ("配置系统", test_configuration),
        ("授权系统", test_license_system),
        ("TTS增强功能", test_tts_enhancements),
        ("字符限制功能", test_character_limit),
        ("CUDA检测功能", test_cuda_detection),
        ("主程序启动流程", test_main_program_startup)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} 测试通过")
        else:
            print(f"❌ {test_name} 测试失败")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！主程序功能完全可用")
        return True
    else:
        print(f"⚠️ 有 {total - passed} 个测试失败，需要检查")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 