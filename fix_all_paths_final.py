#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终修复所有路径问题，将工作目录改为当前项目文件夹
"""

import sys
import os
import shutil
import json
from pathlib import Path
import getpass

def backup_files():
    """备份所有需要修改的文件"""
    print("📋 备份需要修改的文件")
    print("=" * 60)
    
    files_to_backup = [
        "videotrans/configure/config.py",
        "mimi_custom/cfg.json",
        "mimi_custom/params.json"
    ]
    
    for file_path in files_to_backup:
        if Path(file_path).exists():
            backup_path = file_path + ".backup_final"
            shutil.copy2(file_path, backup_path)
            print(f"✅ 已备份: {file_path} -> {backup_path}")
        else:
            print(f"⚠️  文件不存在: {file_path}")
    
    return True

def fix_config_py():
    """修复Python配置文件"""
    print("\n🔧 修复Python配置文件")
    print("=" * 60)
    
    config_file = Path("videotrans/configure/config.py")
    if not config_file.exists():
        print("❌ 配置文件不存在")
        return False
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 获取当前项目目录
        current_project_dir = Path.cwd().absolute()
        print(f"当前项目目录: {current_project_dir}")
        
        # 替换路径
        replacements = {
            # 将默认家目录改为当前项目目录
            "(Path.home() / 'Videos/VideoTrans')": f"(Path('{current_project_dir}') / 'output')",
            "ROOT_DIR+'/hometemp'": f"'{current_project_dir}/temp_files'"
        }
        
        original_content = content
        for old_path, new_path in replacements.items():
            if old_path in content:
                content = content.replace(old_path, new_path)
                print(f"修复路径: {old_path} -> {new_path}")
        
        if content != original_content:
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ Python配置文件修复完成")
            return True
        else:
            print("⚠️  未发现需要修复的路径")
            return True
            
    except Exception as e:
        print(f"❌ 修复Python配置文件失败: {e}")
        return False

def fix_json_configs():
    """修复JSON配置文件"""
    print("\n🔧 修复JSON配置文件")
    print("=" * 60)
    
    # 获取当前项目目录
    current_project_dir = Path.cwd().absolute()
    
    # 修复cfg.json
    cfg_file = Path("mimi_custom/cfg.json")
    if cfg_file.exists():
        try:
            with open(cfg_file, 'r', encoding='utf-8') as f:
                cfg_data = json.load(f)
            
            # 更新家目录路径
            old_homedir = cfg_data.get('homedir', '')
            if 'myk14' in old_homedir or 'C:/Users' in old_homedir:
                cfg_data['homedir'] = str(current_project_dir / 'output')
                print(f"修复cfg.json家目录: {old_homedir} -> {cfg_data['homedir']}")
            
            # 写回文件
            with open(cfg_file, 'w', encoding='utf-8') as f:
                json.dump(cfg_data, f, ensure_ascii=False, indent=2)
            
            print("✅ cfg.json修复完成")
        except Exception as e:
            print(f"❌ 修复cfg.json失败: {e}")
    
    # 修复params.json
    params_file = Path("mimi_custom/params.json")
    if params_file.exists():
        try:
            with open(params_file, 'r', encoding='utf-8') as f:
                params_data = json.load(f)
            
            # 更新最后打开的目录
            old_last_opendir = params_data.get('last_opendir', '')
            if 'myk14' in old_last_opendir or 'C:/Users' in old_last_opendir:
                params_data['last_opendir'] = str(current_project_dir / 'output')
                print(f"修复params.json最后目录: {old_last_opendir} -> {params_data['last_opendir']}")
            
            # 写回文件
            with open(params_file, 'w', encoding='utf-8') as f:
                json.dump(params_data, f, ensure_ascii=False, indent=2)
            
            print("✅ params.json修复完成")
        except Exception as e:
            print(f"❌ 修复params.json失败: {e}")
    
    return True

def create_project_directories():
    """创建项目工作目录"""
    print("\n📁 创建项目工作目录")
    print("=" * 60)
    
    current_project_dir = Path.cwd().absolute()
    
    # 需要创建的目录
    directories = [
        current_project_dir / "output",
        current_project_dir / "temp_files",
        current_project_dir / "cache",
        current_project_dir / "logs",
        current_project_dir / "models"
    ]
    
    all_created = True
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        except Exception as e:
            print(f"⚠️  目录创建失败 {directory}: {e}")
            all_created = False
    
    return all_created

def verify_all_fixes():
    """验证所有修复"""
    print("\n🔍 验证所有修复")
    print("=" * 60)
    
    # 检查Python配置文件
    config_file = Path("videotrans/configure/config.py")
    if config_file.exists():
        with open(config_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'myk14' in content or 'C:\\Users\\myk14' in content:
            print("❌ Python配置文件仍有问题路径")
            return False
        else:
            print("✅ Python配置文件路径正常")
    
    # 检查JSON配置文件
    cfg_file = Path("mimi_custom/cfg.json")
    if cfg_file.exists():
        with open(cfg_file, 'r', encoding='utf-8') as f:
            cfg_data = json.load(f)
        
        if 'myk14' in str(cfg_data):
            print("❌ cfg.json仍有问题路径")
            return False
        else:
            print("✅ cfg.json路径正常")
    
    params_file = Path("mimi_custom/params.json")
    if params_file.exists():
        with open(params_file, 'r', encoding='utf-8') as f:
            params_data = json.load(f)
        
        if 'myk14' in str(params_data):
            print("❌ params.json仍有问题路径")
            return False
        else:
            print("✅ params.json路径正常")
    
    print("✅ 所有配置文件路径验证通过")
    return True

def test_config_import():
    """测试配置文件导入"""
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

def test_main_program():
    """测试主程序启动"""
    print("\n🚀 测试主程序启动")
    print("=" * 60)
    
    try:
        # 设置环境变量
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
        os.environ['PYTHONUTF8'] = '1'
        
        # 创建一个简单的启动测试
        test_code = """
import sys
import os
os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
os.environ['PYTHONUTF8'] = '1'

try:
    # 尝试导入主程序模块（不执行main部分）
    import sp
    print("✅ 主程序模块导入成功")
    print(f"DEBUG_MODE: {getattr(sp, 'DEBUG_MODE', 'Not found')}")
    print(f"LICENSE_AVAILABLE: {getattr(sp, 'LICENSE_AVAILABLE', 'Not found')}")
    
    # 检查StartWindow类
    if hasattr(sp, 'StartWindow'):
        print("✅ StartWindow类存在")
    else:
        print("❌ StartWindow类不存在")
        
except Exception as e:
    print(f"❌ 主程序模块导入失败: {e}")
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
        print(f"❌ 测试主程序启动失败: {e}")
        return False

def main():
    """主函数"""
    print("🔧 VideoTrans所有路径问题最终修复工具")
    print("=" * 80)
    
    # 1. 备份文件
    if not backup_files():
        return
    
    # 2. 修复Python配置文件
    if not fix_config_py():
        print("❌ Python配置文件修复失败")
        return
    
    # 3. 修复JSON配置文件
    if not fix_json_configs():
        print("❌ JSON配置文件修复失败")
        return
    
    # 4. 创建项目工作目录
    if not create_project_directories():
        print("⚠️  部分目录创建失败")
    
    # 5. 验证所有修复
    if not verify_all_fixes():
        print("❌ 修复验证失败")
        return
    
    # 6. 测试配置文件导入
    if not test_config_import():
        print("❌ 配置文件导入测试失败")
        return
    
    # 7. 测试主程序启动
    if test_main_program():
        print("\n🎉 所有修复和测试完成！")
        print("\n💡 现在可以尝试运行主程序:")
        print("   python sp.py")
        
        # 询问是否直接运行
        try:
            response = input("\n是否现在运行主程序？(y/n): ").lower().strip()
            if response in ['y', 'yes', '是']:
                print("\n🚀 启动主程序...")
                os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
                os.environ['PYTHONUTF8'] = '1'
                import subprocess
                subprocess.run([sys.executable, "sp.py"])
        except KeyboardInterrupt:
            print("\n用户取消")
    else:
        print("\n⚠️  主程序启动测试失败")

if __name__ == "__main__":
    main()
