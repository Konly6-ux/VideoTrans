#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
紧急回滚脚本
如果最新修改导致问题，快速回滚到安全配置
"""

def emergency_rollback():
    """紧急回滚到安全配置"""
    print("🚨 VideoTrans 紧急回滚")
    print("=" * 50)
    
    try:
        # 1. 回滚 _overall.py 的 compute_type 设置
        print("🔄 回滚 _overall.py...")
        with open('videotrans/process/_overall.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 将 float16/int8 回滚为默认设置
        content = content.replace(
            'com_type = "float16"  # GPU上最快的精度类型，相比float32快3-5倍',
            'com_type = "default"  # 安全的默认设置'
        )
        content = content.replace(
            'com_type = "int8"  # CPU上的最佳平衡类型，比float32快且省内存',
            'com_type = "default"  # 安全的默认设置'
        )
        
        with open('videotrans/process/_overall.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ _overall.py 已回滚")
        
        # 2. 回滚 _average.py
        print("🔄 回滚 _average.py...")
        with open('videotrans/process/_average.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = content.replace(
            'com_type = "float16"  # GPU上最快的精度类型，相比float32快3-5倍',
            'com_type = "default"  # 安全的默认设置'
        )
        content = content.replace(
            'com_type = "int8"  # CPU上的最佳平衡类型，比float32快且省内存',
            'com_type = "default"  # 安全的默认设置'
        )
        
        with open('videotrans/process/_average.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print("✅ _average.py 已回滚")
        
        print("\n✅ 回滚完成！")
        print("💡 现在使用默认的安全配置")
        print("🔄 请重新启动VideoTrans测试")
        
    except Exception as e:
        print(f"❌ 回滚失败: {e}")
        print("💡 请手动检查文件或重新下载VideoTrans")

if __name__ == "__main__":
    emergency_rollback() 