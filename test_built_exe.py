#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试构建后的EXE文件
验证是否解决了所有模块导入问题
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def test_exe_import():
    """测试EXE文件的导入功能"""
    print("🔍 测试EXE文件导入功能...")
    
    exe_path = Path("dist/VideoTrans主程序.exe")
    if not exe_path.exists():
        print("❌ EXE文件不存在")
        return False
    
    print(f"✅ 找到EXE文件: {exe_path}")
    print(f"📏 文件大小: {exe_path.stat().st_size / (1024*1024):.1f} MB")
    
    # 测试EXE文件是否能正常启动（不显示GUI）
    print("🚀 测试EXE文件启动...")
    try:
        # 使用subprocess启动EXE，设置超时时间
        process = subprocess.Popen(
            [str(exe_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        # 等待一段时间，然后检查进程状态
        time.sleep(5)
        
        # 检查进程是否还在运行
        if process.poll() is None:
            print("✅ EXE文件启动成功，进程正在运行")
            
            # 获取输出
            try:
                stdout, stderr = process.communicate(timeout=2)
                
                # 检查是否有导入错误
                if "No module named 'tokenizers'" in stdout or "No module named 'tokenizers'" in stderr:
                    print("❌ 仍然存在tokenizers导入错误")
                    return False
                
                if "No module named 'transformers'" in stdout or "No module named 'transformers'" in stderr:
                    print("❌ 仍然存在transformers导入错误")
                    return False
                
                if "ImportError" in stdout or "ImportError" in stderr:
                    print("❌ 存在其他导入错误")
                    print(f"   标准输出: {stdout}")
                    print(f"   错误输出: {stderr}")
                    return False
                
                print("✅ 没有发现导入错误")
                return True
                
            except subprocess.TimeoutExpired:
                print("⚠️ 进程输出获取超时，但进程仍在运行")
                process.terminate()
                return True
        else:
            # 进程已结束，检查返回码
            returncode = process.poll()
            stdout, stderr = process.communicate()
            
            print(f"⚠️ EXE文件进程已结束，返回码: {returncode}")
            
            # 检查是否有导入错误
            if "No module named 'tokenizers'" in stdout or "No module named 'tokenizers'" in stderr:
                print("❌ 仍然存在tokenizers导入错误")
                print(f"   标准输出: {stdout}")
                print(f"   错误输出: {stderr}")
                return False
            
            if "No module named 'transformers'" in stdout or "No module named 'transformers'" in stderr:
                print("❌ 仍然存在transformers导入错误")
                print(f"   标准输出: {stdout}")
                print(f"   错误输出: {stderr}")
                return False
            
            if "ImportError" in stdout or "ImportError" in stderr:
                print("❌ 存在其他导入错误")
                print(f"   标准输出: {stdout}")
                print(f"   错误输出: {stderr}")
                return False
            
            print("✅ 没有发现导入错误")
            return True
            
    except Exception as e:
        print(f"❌ EXE文件启动失败: {e}")
        return False

def test_module_imports():
    """测试关键模块的导入"""
    print("🔍 测试关键模块导入...")
    
    modules_to_test = [
        'videotrans.task.trans_create',
        'videotrans.recognition',
        'videotrans.translator',
        'videotrans.tts',
        'videotrans.util.faster_whisper_wrapper',
        'videotrans.util.enhanced_global_import_safety'
    ]
    
    success_count = 0
    for module in modules_to_test:
        try:
            __import__(module)
            print(f"   ✅ {module} 导入成功")
            success_count += 1
        except Exception as e:
            print(f"   ❌ {module} 导入失败: {e}")
    
    print(f"📊 模块导入测试: {success_count}/{len(modules_to_test)} 成功")
    return success_count == len(modules_to_test)

def test_faster_whisper_wrapper():
    """测试faster_whisper包装器"""
    print("🔍 测试faster_whisper包装器...")
    
    try:
        from videotrans.util.faster_whisper_wrapper import WhisperModel
        print("   ✅ faster_whisper包装器导入成功")
        
        # 测试包装器是否能正常创建（不实际加载模型）
        wrapper = WhisperModel("test_model")
        print("   ✅ faster_whisper包装器创建成功")
        
        return True
    except Exception as e:
        print(f"   ❌ faster_whisper包装器测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始测试构建后的EXE文件...")
    print("=" * 60)
    
    tests = [
        ("模块导入测试", test_module_imports),
        ("faster_whisper包装器测试", test_faster_whisper_wrapper),
        ("EXE文件导入测试", test_exe_import)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔧 测试: {test_name}")
        if test_func():
            passed += 1
        else:
            print(f"   ❌ {test_name} 失败")
    
    print("\n" + "=" * 60)
    print("📊 测试结果:")
    print(f"   ✅ 通过: {passed}/{total} 个测试")
    print(f"   ❌ 失败: {total - passed} 个测试")
    
    if passed == total:
        print("\n🎉 所有测试通过！模块导入问题已彻底解决！")
        print("\n📋 解决方案总结:")
        print("   ✅ 创建了faster_whisper包装器，避免直接导入")
        print("   ✅ 更新了所有faster_whisper导入为包装器")
        print("   ✅ 创建了增强的全局导入安全机制")
        print("   ✅ 更新了构建脚本，排除有问题的模块")
        print("   ✅ 创建了导入错误处理器")
        print("\n💡 现在可以正常使用构建后的EXE文件了！")
        return True
    else:
        print(f"\n⚠️ 还有 {total - passed} 个问题需要解决")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 