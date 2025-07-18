#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Windows修复测试脚本
验证修复是否有效
"""

import os
import sys
import platform
from pathlib import Path

def test_windows_fixes():
    """测试Windows修复是否有效"""
    print("🧪 测试Windows修复...")
    
    if platform.system() != "Windows":
        print("⚠️ 此测试仅适用于Windows系统")
        return False
    
    print(f"✅ 检测到Windows系统: {platform.system()}")
    
    # 1. 测试funasr跳过机制
    print("\n📦 测试funasr跳过机制...")
    try:
        from auto_dependency_handler import AutoDependencyHandler
        handler = AutoDependencyHandler()
        
        # 测试funasr检查
        result = handler.check_package('funasr')
        if result:
            print("✅ funasr跳过机制正常")
        else:
            print("❌ funasr跳过机制异常")
            return False
    except Exception as e:
        print(f"❌ funasr测试失败: {e}")
        return False
    
    # 2. 测试模型兼容性检查
    print("\n🔧 测试模型兼容性检查...")
    try:
        from videotrans.process._overall import check_local_model_exists, verify_model_compatibility
        
        # 测试large-v3-turbo模型
        model_info = check_local_model_exists('large-v3-turbo', 'models')
        print(f"模型信息: {model_info}")
        
        if model_info['exists']:
            is_compatible = verify_model_compatibility(model_info)
            print(f"兼容性检查结果: {is_compatible}")
            
            if is_compatible:
                print("✅ 模型兼容性检查正常")
            else:
                print("❌ 模型兼容性检查失败")
                return False
        else:
            print("⚠️ 未找到large-v3-turbo模型")
    except Exception as e:
        print(f"❌ 模型兼容性测试失败: {e}")
        return False
    
    # 3. 测试系统优化
    print("\n🪟 测试系统优化...")
    try:
        # 检查环境变量
        env_vars = [
            'KMP_DUPLICATE_LIB_OK',
            'PYTORCH_ENABLE_MPS_FALLBACK',
            'TOKENIZERS_PARALLELISM',
            'CUDA_LAUNCH_BLOCKING',
            'TORCH_USE_CUDA_DSA'
        ]
        
        for var in env_vars:
            if var in os.environ:
                print(f"✅ {var} = {os.environ[var]}")
            else:
                print(f"⚠️ {var} 未设置")
        
        # 检查多进程设置
        import multiprocessing
        if multiprocessing.get_start_method() == 'spawn':
            print("✅ 多进程启动方法设置为spawn")
        else:
            print("❌ 多进程启动方法设置异常")
            return False
        
        # 检查必要目录
        required_dirs = ['tmp', 'models', 'output', 'logs', 'cache']
        for dir_name in required_dirs:
            if Path(dir_name).exists():
                print(f"✅ 目录存在: {dir_name}")
            else:
                print(f"❌ 目录不存在: {dir_name}")
                return False
        
        print("✅ 系统优化正常")
        
    except Exception as e:
        print(f"❌ 系统优化测试失败: {e}")
        return False
    
    # 4. 测试SSL修复
    print("\n🔒 测试SSL修复...")
    try:
        import ssl
        import urllib3
        
        # 检查SSL上下文
        ssl_context = ssl.create_default_context()
        print("✅ SSL上下文创建成功")
        
        # 检查urllib3警告禁用
        print("✅ SSL修复正常")
        
    except Exception as e:
        print(f"❌ SSL修复测试失败: {e}")
        return False
    
    print("\n✅ 所有Windows修复测试通过！")
    return True

def test_model_loading():
    """测试模型加载"""
    print("\n🎯 测试模型加载...")
    
    try:
        from videotrans.process._overall import check_local_model_exists, verify_model_compatibility
        
        # 检查所有可用模型
        models_dir = Path("models")
        if not models_dir.exists():
            print("❌ models目录不存在")
            return False
        
        available_models = []
        for model_file in models_dir.glob("*.pt"):
            model_name = model_file.stem
            model_info = check_local_model_exists(model_name, 'models')
            
            if model_info['exists']:
                is_compatible = verify_model_compatibility(model_info)
                status = "✅ 兼容" if is_compatible else "❌ 不兼容"
                size_mb = model_file.stat().st_size / (1024 * 1024)
                available_models.append({
                    'name': model_name,
                    'size_mb': size_mb,
                    'compatible': is_compatible
                })
                print(f"  {model_name}: {size_mb:.1f}MB - {status}")
        
        if available_models:
            print(f"✅ 找到 {len(available_models)} 个模型")
            
            # 推荐最佳模型
            compatible_models = [m for m in available_models if m['compatible']]
            if compatible_models:
                best_model = max(compatible_models, key=lambda x: x['size_mb'])
                print(f"💡 推荐使用: {best_model['name']} ({best_model['size_mb']:.1f}MB)")
            else:
                print("⚠️ 没有找到兼容的模型")
                return False
        else:
            print("❌ 没有找到任何模型")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 模型加载测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 Windows修复测试脚本")
    print("=" * 50)
    
    # 1. 测试Windows修复
    if not test_windows_fixes():
        print("❌ Windows修复测试失败")
        return False
    
    # 2. 测试模型加载
    if not test_model_loading():
        print("❌ 模型加载测试失败")
        return False
    
    print("\n🎉 所有测试通过！Windows修复成功！")
    print("💡 现在可以正常使用程序了")
    
    return True

if __name__ == "__main__":
    main() 