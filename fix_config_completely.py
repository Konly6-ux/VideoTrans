#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
彻底修复videotrans配置文件中的所有路径问题
"""

import os
import shutil
from pathlib import Path
import getpass

def backup_config_file():
    """备份配置文件"""
    config_file = Path("videotrans/configure/config.py")
    if config_file.exists():
        backup_file = config_file.with_suffix('.py.backup_fixed')
        shutil.copy2(config_file, backup_file)
        print(f"✅ 配置文件已备份到: {backup_file}")
        return True
    else:
        print("❌ 配置文件不存在")
        return False

def fix_config_paths():
    """修复配置文件中的所有路径问题"""
    print("🔧 修复配置文件中的所有路径问题")
    print("=" * 60)
    
    config_file = Path("videotrans/configure/config.py")
    if not config_file.exists():
        print("❌ 配置文件不存在")
        return False
    
    try:
        # 读取配置文件
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 获取当前用户
        current_user = getpass.getuser()
        print(f"当前用户: {current_user}")
        
        # 需要修复的路径映射
        path_replacements = {
            # 硬编码的用户路径
            "C:\\Users\\myk14\\Videos\\VideoTrans": f"C:\\Users\\{current_user}\\Videos\\VideoTrans",
            "C:\\Users\\myk14\\Videos": f"C:\\Users\\{current_user}\\Videos",
            "C:\\Users\\myk14": f"C:\\Users\\{current_user}",
            
            # 中文路径问题
            "'Videos/初版测试'": f"'Videos/VideoTrans'",
            "Videos/初版测试": "Videos/VideoTrans",
            
            # 其他可能的硬编码路径
            "myk14": current_user,
        }
        
        # 执行替换
        original_content = content
        for old_path, new_path in path_replacements.items():
            if old_path in content:
                content = content.replace(old_path, new_path)
                print(f"修复路径: {old_path} -> {new_path}")
        
        # 检查是否有变化
        if content != original_content:
            # 写回文件
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ 配置文件路径修复完成")
            return True
        else:
            print("⚠️  未发现需要修复的路径")
            return True
            
    except Exception as e:
        print(f"❌ 修复配置文件失败: {e}")
        return False

def create_required_directories():
    """创建所有必要的目录"""
    print("\n📁 创建必要的目录")
    print("=" * 60)
    
    current_user = getpass.getuser()
    
    # 需要创建的目录
    directories = [
        f"C:\\Users\\{current_user}\\Videos",
        f"C:\\Users\\{current_user}\\Videos\\VideoTrans",
        "temp_files",
        "cache", 
        "logs",
        "output",
        "hometemp"  # 配置文件中的备用目录
    ]
    
    all_created = True
    for directory in directories:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        except Exception as e:
            print(f"⚠️  目录创建失败 {directory}: {e}")
            all_created = False
    
    return all_created

def verify_config_fix():
    """验证配置文件修复是否成功"""
    print("\n🔍 验证配置文件修复")
    print("=" * 60)
    
    config_file = Path("videotrans/configure/config.py")
    if not config_file.exists():
        print("❌ 配置文件不存在")
        return False
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        current_user = getpass.getuser()
        
        # 检查是否还有问题路径
        problematic_paths = [
            "myk14",
            "初版测试",
            "C:\\Users\\myk14"
        ]
        
        issues_found = []
        for path in problematic_paths:
            if path in content:
                issues_found.append(path)
        
        if not issues_found:
            print("✅ 配置文件路径验证通过")
            return True
        else:
            print("❌ 仍发现问题路径:")
            for issue in issues_found:
                print(f"  - {issue}")
            return False
            
    except Exception as e:
        print(f"❌ 验证配置文件失败: {e}")
        return False

def test_config_import():
    """测试配置文件是否可以正常导入"""
    print("\n🧪 测试配置文件导入")
    print("=" * 60)
    
    try:
        # 设置环境变量
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
        os.environ['PYTHONUTF8'] = '1'
        
        # 尝试导入配置
        test_code = """
import sys
import os
os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
os.environ['PYTHONUTF8'] = '1'

try:
    from videotrans.configure import config
    print("✅ 配置文件导入成功")
    print(f"家目录: {config.HOME_DIR}")
    print(f"临时目录: {config.TEMP_HOME}")
except Exception as e:
    print(f"❌ 配置文件导入失败: {e}")
    import traceback
    traceback.print_exc()
"""
        
        import subprocess
        result = subprocess.run([sys.executable, "-c", test_code], 
                              capture_output=True, text=True, encoding='utf-8', timeout=30)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ 测试配置文件导入失败: {e}")
        return False

def main():
    """主函数"""
    print("🔧 VideoTrans配置文件彻底修复工具")
    print("=" * 80)
    
    # 1. 备份配置文件
    if not backup_config_file():
        return
    
    # 2. 修复配置文件路径
    if not fix_config_paths():
        print("❌ 配置文件修复失败")
        return
    
    # 3. 创建必要目录
    if not create_required_directories():
        print("⚠️  部分目录创建失败")
    
    # 4. 验证修复
    if not verify_config_fix():
        print("❌ 配置文件修复验证失败")
        return
    
    # 5. 测试配置文件导入
    if test_config_import():
        print("\n🎉 配置文件修复完成！")
        print("\n💡 现在可以尝试运行主程序:")
        print("   python sp.py")
    else:
        print("\n⚠️  配置文件仍有问题")

if __name__ == "__main__":
    main()
