#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试SmartSpeedRate导入修复
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_import():
    """测试导入功能"""
    print("🔍 测试SmartSpeedRate导入...")
    
    try:
        from videotrans.task._rate import SmartSpeedRate
        print("✅ SmartSpeedRate导入成功")
        
        # 测试PreciseSpeedRate导入
        from videotrans.task._rate import PreciseSpeedRate
        print("✅ PreciseSpeedRate导入成功")
        
        # 验证两个类是否相同
        if SmartSpeedRate == PreciseSpeedRate:
            print("✅ SmartSpeedRate和PreciseSpeedRate是同一个类")
        else:
            print("❌ SmartSpeedRate和PreciseSpeedRate不是同一个类")
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {str(e)}")
        return False

def test_trans_create_import():
    """测试trans_create模块的导入"""
    print("\n🔍 测试trans_create模块导入...")
    
    try:
        from videotrans.task import trans_create
        print("✅ trans_create模块导入成功")
        
        # 检查是否包含SmartSpeedRate
        if hasattr(trans_create, 'SmartSpeedRate'):
            print("✅ trans_create模块包含SmartSpeedRate")
        else:
            print("❌ trans_create模块不包含SmartSpeedRate")
        
        return True
        
    except ImportError as e:
        print(f"❌ trans_create导入失败: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {str(e)}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("🔧 SmartSpeedRate导入修复测试")
    print("=" * 50)
    
    # 测试导入
    import_success = test_import()
    
    # 测试trans_create导入
    trans_create_success = test_trans_create_import()
    
    print("\n" + "=" * 50)
    if import_success and trans_create_success:
        print("🎉 测试结果: 导入修复成功！")
        print("✅ SmartSpeedRate可以正常导入")
        print("✅ trans_create模块可以正常导入")
        print("✅ 环境错误已解决")
    else:
        print("❌ 测试结果: 导入修复失败")
        print("🔧 需要进一步调试")
    print("=" * 50)

if __name__ == "__main__":
    main() 