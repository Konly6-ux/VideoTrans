#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证models文件夹打包配置
确保models文件夹被正确包含在构建中
"""

import os
import sys
from pathlib import Path
import re

def verify_models_packaging():
    """验证models文件夹打包配置"""
    
    print("=" * 70)
    print("验证models文件夹打包配置")
    print("=" * 70)
    
    # 1. 检查models文件夹是否存在
    print("\n[步骤1] 检查models文件夹...")
    
    models_dir = Path("models")
    if not models_dir.exists():
        print("❌ models文件夹不存在！")
        return False
    
    print(f"✅ models文件夹存在: {models_dir.absolute()}")
    
    # 统计文件
    model_files = list(models_dir.rglob("*"))
    model_files = [f for f in model_files if f.is_file()]
    
    total_size = sum(f.stat().st_size for f in model_files)
    
    print(f"📁 包含 {len(model_files)} 个文件")
    print(f"📊 总大小: {total_size / (1024*1024):.2f} MB")
    
    # 显示文件列表
    print("\n文件列表:")
    for i, file in enumerate(model_files, 1):
        rel_path = file.relative_to(models_dir)
        size_mb = file.stat().st_size / (1024*1024)
        print(f"  {i}. {rel_path} ({size_mb:.2f} MB)")
    
    # 2. 检查构建脚本配置
    print("\n[步骤2] 检查构建脚本配置...")
    
    build_script = Path("完全自动构建脚本.py")
    if not build_script.exists():
        print("❌ 构建脚本不存在！")
        return False
    
    content = build_script.read_text(encoding='utf-8')
    
    # 查找models相关的add-data配置
    models_pattern = r'f"--add-data=\{current_dir\}/models\{os\.pathsep\}models"'
    
    if re.search(models_pattern, content):
        print("✅ 找到models的add-data配置")
    else:
        print("❌ 未找到models的add-data配置！")
        
        # 尝试查找其他形式的配置
        alt_patterns = [
            r'"--add-data=.*models.*"',
            r'models',
        ]
        
        for pattern in alt_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                print(f"  找到可能的配置: {matches}")
    
    # 3. 检查是否有排除models的配置
    print("\n[步骤3] 检查排除配置...")
    
    exclude_patterns = [
        r'--exclude.*models',
        r'excludes.*models',
    ]
    
    found_exclude = False
    for pattern in exclude_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            print(f"⚠️ 发现排除models的配置: {pattern}")
            found_exclude = True
    
    if not found_exclude:
        print("✅ 没有发现排除models的配置")
    
    # 4. 验证路径格式
    print("\n[步骤4] 验证路径格式...")
    
    current_dir = Path.cwd()
    expected_path = f'f"--add-data={{current_dir}}/models{{os.pathsep}}models"'
    
    print(f"当前目录: {current_dir}")
    print(f"预期配置: {expected_path}")
    
    # 检查实际配置
    add_data_pattern = r'f"--add-data=\{current_dir\}/([^{]+)\{os\.pathsep\}([^"]+)"'
    matches = re.findall(add_data_pattern, content)
    
    print("\n所有add-data配置:")
    models_found = False
    for source, dest in matches:
        status = "✅" if Path(source).exists() else "❌"
        print(f"  {status} {source} → {dest}")
        if 'models' in source.lower():
            models_found = True
    
    if not models_found:
        print("\n⚠️ 警告: 在add-data配置中未找到models！")
        print("这可能导致models文件夹不会被打包")
    
    # 5. 提供修复建议
    print("\n[步骤5] 修复建议...")
    
    if models_found:
        print("✅ models配置看起来正确")
        print("\n如果构建后仍然缺少models文件夹，可能的原因:")
        print("  1. PyInstaller在处理大文件时可能会超时或失败")
        print("  2. 磁盘空间不足（需要约3.2GB: 1.6GB源文件 + 1.6GB打包文件）")
        print("  3. 构建过程被中断")
        print("  4. 杀毒软件阻止了文件复制")
        
        print("\n建议的解决方案:")
        print("  1. 确保有足够的磁盘空间（至少5GB空闲）")
        print("  2. 临时禁用杀毒软件")
        print("  3. 使用管理员权限运行构建脚本")
        print("  4. 检查构建日志中是否有关于models的错误信息")
        print("  5. 构建完成后，手动验证dist目录中是否有models文件夹")
    else:
        print("❌ models配置缺失或不正确")
        print("\n需要在构建脚本中添加:")
        print('  f"--add-data={current_dir}/models{os.pathsep}models",')
    
    # 6. 创建验证脚本
    print("\n[步骤6] 创建构建后验证脚本...")
    
    verify_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证打包后的models文件夹
"""

import os
from pathlib import Path

def verify_packaged_models():
    """验证打包后的models文件夹"""
    
    print("=" * 50)
    print("验证打包后的models文件夹")
    print("=" * 50)
    
    # 检查dist目录
    dist_dir = Path("dist")
    if not dist_dir.exists():
        print("❌ dist目录不存在，请先运行构建脚本")
        return False
    
    # 查找VideoTrans主程序目录
    main_dirs = list(dist_dir.glob("VideoTrans主程序*"))
    
    if not main_dirs:
        print("❌ 未找到VideoTrans主程序目录")
        return False
    
    main_dir = main_dirs[0]
    print(f"✅ 找到主程序目录: {main_dir}")
    
    # 检查models文件夹
    models_dir = main_dir / "models"
    
    if not models_dir.exists():
        print("❌ models文件夹不存在！")
        print(f"   预期位置: {models_dir}")
        return False
    
    print(f"✅ models文件夹存在: {models_dir}")
    
    # 统计文件
    model_files = list(models_dir.rglob("*"))
    model_files = [f for f in model_files if f.is_file()]
    
    if not model_files:
        print("❌ models文件夹为空！")
        return False
    
    total_size = sum(f.stat().st_size for f in model_files)
    
    print(f"📁 包含 {len(model_files)} 个文件")
    print(f"📊 总大小: {total_size / (1024*1024):.2f} MB")
    
    # 显示文件列表
    print("\\n文件列表:")
    for i, file in enumerate(model_files, 1):
        rel_path = file.relative_to(models_dir)
        size_mb = file.stat().st_size / (1024*1024)
        print(f"  {i}. {rel_path} ({size_mb:.2f} MB)")
    
    print("\\n✅ models文件夹验证通过！")
    return True

if __name__ == "__main__":
    import sys
    success = verify_packaged_models()
    sys.exit(0 if success else 1)
'''
    
    verify_file = Path("verify_packaged_models.py")
    verify_file.write_text(verify_script, encoding='utf-8')
    print(f"✅ 已创建验证脚本: {verify_file}")
    
    print("\n" + "=" * 70)
    print("✅ 验证完成！")
    print("=" * 70)
    
    print("\n使用说明:")
    print("1. 运行构建脚本: python 完全自动构建脚本.py")
    print("2. 构建完成后运行: python verify_packaged_models.py")
    print("3. 检查验证结果，确认models文件夹被正确打包")
    
    return True

if __name__ == "__main__":
    try:
        success = verify_models_packaging()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
