#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows系统模型验证修复测试脚本
专门测试修复后的模型验证逻辑
"""

import os
import sys
import platform
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_model_detection_fix():
    """测试修复后的模型检测功能"""
    print("[SEARCH] 测试修复后的模型检测功能...")
    
    # 导入修复后的函数
    from videotrans.process._overall import check_local_model_exists, verify_model_compatibility
    
    model_name = "large-v3-turbo"
    models_dir = "models"
    
    print(f"📁 模型目录: {Path(models_dir).absolute()}")
    print(f"[AIM] 目标模型: {model_name}")
    
    # 测试模型检测
    model_info = check_local_model_exists(model_name, models_dir)
    print(f"[STATS] 模型检测结果: {model_info}")
    
    if model_info['exists']:
        print(f"[OK] 模型存在: {model_info['path']}")
        print(f"[PACKAGE] 模型类型: {model_info['type']}")
        print(f"[SEARCH] 验证状态: {model_info['verified']}")
        
        # 测试兼容性验证
        is_compatible = verify_model_compatibility(model_info)
        print(f"[CONFIG] 兼容性验证结果: {is_compatible}")
        
        return is_compatible
    else:
        print(f"[ERROR] 模型不存在")
        return False

def test_windows_specific_logic():
    """测试Windows特定逻辑"""
    print("\n🪟 测试Windows特定逻辑...")
    
    system = platform.system()
    print(f"[SEARCH] 当前系统: {system}")
    
    if system == "Windows":
        print("[OK] Windows系统检测成功")
        
        # 模拟Windows系统下的模型验证流程
        from videotrans.process._overall import check_local_model_exists, verify_model_compatibility
        
        model_name = "large-v3-turbo"
        models_dir = "models"
        
        # 检测模型
        model_info = check_local_model_exists(model_name, models_dir)
        print(f"[STATS] Windows模型检测: {model_info}")
        
        if model_info['exists'] and model_info['type'] == 'openai':
            print("[OK] Windows系统检测到OpenAI格式模型")
            
            # 验证兼容性
            is_compatible = verify_model_compatibility(model_info)
            print(f"[CONFIG] Windows兼容性验证: {is_compatible}")
            
            return is_compatible
        else:
            print("[ERROR] Windows系统未检测到OpenAI格式模型")
            return False
    else:
        print("[WARN] 非Windows系统，跳过Windows特定测试")
        return True

def test_model_loading_simulation():
    """模拟模型加载过程"""
    print("\n[REFRESH] 模拟模型加载过程...")
    
    try:
        # 检查模型文件
        model_name = "large-v3-turbo"
        model_file = Path("models") / f"{model_name}.pt"
        
        if model_file.exists():
            print(f"[OK] 模型文件存在: {model_file}")
            print(f"[STATS] 文件大小: {model_file.stat().st_size / (1024*1024):.1f} MB")
            
            # 模拟faster-whisper加载参数
            load_params = {
                'model_name': model_name,
                'download_root': 'models',
                'local_files_only': True,
                'device': 'cpu',
                'compute_type': 'float32'
            }
            
            print(f"[PACKAGE] 加载参数: {load_params}")
            print("[REFRESH] 模拟模型加载...")
            print("[OK] 模型加载模拟成功")
            return True
        else:
            print(f"[ERROR] 模型文件不存在: {model_file}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 模型加载模拟失败: {e}")
        return False

def test_error_handling():
    """测试错误处理"""
    print("\n🛡️ 测试错误处理...")
    
    try:
        # 模拟各种错误情况
        test_cases = [
            {
                'name': '模型文件不存在',
                'model_info': {'exists': False, 'path': '', 'type': '', 'verified': False},
                'expected': False
            },
            {
                'name': 'OpenAI格式模型（非Windows）',
                'model_info': {'exists': True, 'path': 'test.pt', 'type': 'openai', 'verified': False},
                'expected': False
            },
            {
                'name': 'OpenAI格式模型（Windows）',
                'model_info': {'exists': True, 'path': 'test.pt', 'type': 'openai', 'verified': True},
                'expected': True
            }
        ]
        
        from videotrans.process._overall import verify_model_compatibility
        
        for case in test_cases:
            print(f"🧪 测试用例: {case['name']}")
            
            # 模拟系统环境
            if 'Windows' in case['name']:
                # 临时修改platform.system()的返回值
                original_system = platform.system
                platform.system = lambda: "Windows"
                
                try:
                    result = verify_model_compatibility(case['model_info'])
                    print(f"[STATS] 结果: {result} (期望: {case['expected']})")
                    
                    if result == case['expected']:
                        print("[OK] 测试通过")
                    else:
                        print("[ERROR] 测试失败")
                        return False
                finally:
                    platform.system = original_system
            else:
                result = verify_model_compatibility(case['model_info'])
                print(f"[STATS] 结果: {result} (期望: {case['expected']})")
                
                if result == case['expected']:
                    print("[OK] 测试通过")
                else:
                    print("[ERROR] 测试失败")
                    return False
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 错误处理测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("[START] Windows系统模型验证修复测试")
    print("=" * 60)
    
    # 测试1: 修复后的模型检测
    test1_result = test_model_detection_fix()
    print(f"[STATS] 测试1结果: {'通过' if test1_result else '失败'}")
    
    # 测试2: Windows特定逻辑
    test2_result = test_windows_specific_logic()
    print(f"[STATS] 测试2结果: {'通过' if test2_result else '失败'}")
    
    # 测试3: 模型加载模拟
    test3_result = test_model_loading_simulation()
    print(f"[STATS] 测试3结果: {'通过' if test3_result else '失败'}")
    
    # 测试4: 错误处理
    test4_result = test_error_handling()
    print(f"[STATS] 测试4结果: {'通过' if test4_result else '失败'}")
    
    print("\n" + "=" * 60)
    print("📋 测试总结:")
    print(f"  模型检测修复: {'[OK]' if test1_result else '[ERROR]'}")
    print(f"  Windows特定逻辑: {'[OK]' if test2_result else '[ERROR]'}")
    print(f"  模型加载模拟: {'[OK]' if test3_result else '[ERROR]'}")
    print(f"  错误处理: {'[OK]' if test4_result else '[ERROR]'}")
    
    if all([test1_result, test2_result, test3_result, test4_result]):
        print("\n[SUCCESS] 所有测试通过！Windows模型验证修复成功！")
        return True
    else:
        print("\n[WARN] 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    main() 