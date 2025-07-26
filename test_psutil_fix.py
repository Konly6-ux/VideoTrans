#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
专门测试psutil修复的脚本
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "videotrans"))

def test_psutil_import():
    """测试psutil导入修复"""
    print("🔧 测试psutil导入修复...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate, PSUTIL_AVAILABLE
        
        print(f"✅ PreciseSpeedRate导入成功")
        print(f"✅ PSUTIL_AVAILABLE = {PSUTIL_AVAILABLE}")
        
        if PSUTIL_AVAILABLE:
            import psutil
            memory = psutil.virtual_memory()
            print(f"✅ psutil功能正常: 可用内存 {memory.available // (1024**3)}GB")
        else:
            print("⚠️ psutil不可用，但程序可以继续运行")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入失败: {str(e)}")
        return False

def test_rate_processor_init():
    """测试调速处理器初始化"""
    print("🎯 测试调速处理器初始化...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        
        # 创建临时文件
        temp_dir = project_root / "tmp"
        temp_dir.mkdir(exist_ok=True)
        
        # 创建简单的测试视频路径（不需要真实存在）
        test_video = str(temp_dir / "test.mp4")
        test_subtitle = str(temp_dir / "test.srt")
        
        # 创建测试字幕文件
        with open(test_subtitle, 'w', encoding='utf-8') as f:
            f.write("""1
00:00:01,000 --> 00:00:03,000
测试字幕
""")
        
        # 初始化处理器（应该不会因为psutil报错）
        processor = PreciseSpeedRate(
            queue_tts=[],
            uuid="test_123",
            novoice_mp4=test_video,
            source_sub=test_subtitle,
            target_sub=test_subtitle,
            cache_folder=str(temp_dir)
        )
        
        print("✅ 调速处理器初始化成功（psutil错误已修复）")
        
        # 清理测试文件
        if Path(test_subtitle).exists():
            Path(test_subtitle).unlink()
        
        return True
        
    except Exception as e:
        print(f"❌ 初始化失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_dependencies():
    """测试关键依赖"""
    print("📦 测试关键依赖...")
    
    dependencies = [
        'psutil',
        'pydub', 
        'numpy',
        'librosa'
    ]
    
    results = {}
    
    for dep in dependencies:
        try:
            module = __import__(dep)
            version = getattr(module, '__version__', 'unknown')
            results[dep] = f"✅ v{version}"
            print(f"   ✅ {dep}: v{version}")
        except ImportError:
            results[dep] = "❌ 未安装"
            print(f"   ❌ {dep}: 未安装")
    
    return results

def main():
    """主测试函数"""
    print("🔧 psutil修复验证测试")
    print("=" * 40)
    
    # 测试1: psutil导入
    test1 = test_psutil_import()
    
    # 测试2: 依赖检查
    print()
    deps = test_dependencies()
    
    # 测试3: 调速处理器初始化
    print()
    test3 = test_rate_processor_init()
    
    print("\n" + "=" * 40)
    print("🎯 测试结果:")
    print(f"   psutil导入: {'✅' if test1 else '❌'}")
    print(f"   依赖检查: {'✅' if all('✅' in v for v in deps.values()) else '⚠️'}")
    print(f"   调速初始化: {'✅' if test3 else '❌'}")
    
    if test1 and test3:
        print("\n🎉 psutil错误修复成功！")
        print("✅ 调速功能现在可以正常初始化")
        return True
    else:
        print("\n❌ 仍有问题需要解决")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 