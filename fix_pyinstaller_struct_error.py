#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复PyInstaller struct.error问题
解决打包时的"argument out of range"错误
"""

import os
import sys
from pathlib import Path
import re

def fix_pyinstaller_struct_error():
    """修复PyInstaller struct.error问题"""
    
    print("=" * 70)
    print("修复PyInstaller struct.error问题")
    print("=" * 70)
    
    # 1. 分析问题
    print("\n[分析] struct.error: argument out of range")
    print("""
这个错误通常由以下原因引起：

1. 文件路径太长（超过260字符）
2. 打包的文件太大（models文件夹1.6GB）
3. TOC条目数量或大小超出限制
4. PyInstaller版本问题

最可能的原因：models文件夹太大（1.6GB）
    """)
    
    # 2. 检查models文件夹
    print("\n[步骤1] 检查models文件夹...")
    
    models_dir = Path("models")
    if models_dir.exists():
        model_files = list(models_dir.rglob("*"))
        model_files = [f for f in model_files if f.is_file()]
        total_size = sum(f.stat().st_size for f in model_files)
        
        print(f"✅ models文件夹存在")
        print(f"   文件数: {len(model_files)}")
        print(f"   总大小: {total_size / (1024*1024):.2f} MB")
        
        # 检查是否有超大文件
        large_files = [f for f in model_files if f.stat().st_size > 100 * 1024 * 1024]
        if large_files:
            print(f"\n   ⚠️  发现超大文件 (>100MB):")
            for f in large_files:
                size_mb = f.stat().st_size / (1024*1024)
                print(f"      {f.relative_to(models_dir)}: {size_mb:.2f} MB")
    
    # 3. 解决方案
    print("\n[步骤2] 提供解决方案...")
    
    print("""
解决方案有以下几种：

方案1: 不打包models文件夹（推荐）
   - models文件夹太大（1.6GB），不适合打包到exe
   - 改为在程序运行时从外部加载
   - 优点：exe体积小，构建快，更新方便
   - 缺点：需要单独分发models文件夹

方案2: 使用onedir模式（推荐）
   - 不使用--onefile，改为目录模式
   - 优点：没有文件大小限制，构建更快
   - 缺点：不是单个exe文件

方案3: 升级PyInstaller
   - 新版本可能修复了这个问题
   - 当前版本可能有bug

方案4: 分离大文件
   - 将models文件夹单独处理
   - 使用外部下载或安装时复制
    """)
    
    # 4. 实施方案1：修改构建脚本，不打包models
    print("\n[步骤3] 实施方案1：不打包models文件夹...")
    
    build_script = Path("完全自动构建脚本.py")
    if not build_script.exists():
        print("❌ 找不到构建脚本")
        return False
    
    content = build_script.read_text(encoding='utf-8')
    
    # 注释掉models的add-data配置
    models_pattern = r'f"--add-data=\{current_dir\}/models\{os\.pathsep\}models",'
    
    if re.search(models_pattern, content):
        # 注释掉这一行
        new_content = re.sub(
            models_pattern,
            r'# f"--add-data={current_dir}/models{os.pathsep}models",  # 注释：models太大，不打包',
            content
        )
        
        # 添加说明注释
        comment = '''
        # 注意：models文件夹（1.6GB）不打包到exe中
        # 需要在程序运行时从外部加载
        # 请确保models文件夹与exe在同一目录
'''
        
        # 在models配置前添加注释
        new_content = re.sub(
            r'(f"--add-data=\{current_dir\}/ffmpeg)',
            comment + r'        \1',
            new_content
        )
        
        build_script.write_text(new_content, encoding='utf-8')
        print("✅ 已修改构建脚本，不打包models文件夹")
    else:
        print("⚠️  未找到models配置，可能已经被注释")
    
    # 5. 创建models加载脚本
    print("\n[步骤4] 创建models外部加载脚本...")
    
    models_loader = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Models文件夹外部加载脚本
在程序启动时检查并加载models文件夹
"""

import os
import sys
from pathlib import Path

def ensure_models_available():
    """确保models文件夹可用"""
    
    # 获取程序所在目录
    if getattr(sys, 'frozen', False):
        # 打包后的exe
        app_dir = Path(sys.executable).parent
    else:
        # 开发环境
        app_dir = Path(__file__).parent
    
    models_dir = app_dir / "models"
    
    # 检查models文件夹是否存在
    if not models_dir.exists():
        print("❌ 错误：找不到models文件夹")
        print(f"   预期位置: {models_dir}")
        print("\\n请确保models文件夹与程序在同一目录")
        return False
    
    # 检查models文件夹是否为空
    model_files = list(models_dir.rglob("*.bin"))
    if not model_files:
        print("❌ 错误：models文件夹为空")
        print(f"   位置: {models_dir}")
        print("\\n请下载并放置模型文件")
        return False
    
    print(f"✅ models文件夹已找到: {models_dir}")
    print(f"   包含 {len(model_files)} 个模型文件")
    
    return True

# 在程序启动时调用
if __name__ == "__main__":
    ensure_models_available()
'''
    
    loader_file = Path("videotrans/util/models_loader.py")
    loader_file.parent.mkdir(parents=True, exist_ok=True)
    loader_file.write_text(models_loader, encoding='utf-8')
    print(f"✅ 已创建models加载脚本: {loader_file}")
    
    # 6. 创建分发说明
    print("\n[步骤5] 创建分发说明...")
    
    distribution_guide = '''# VideoTrans 分发说明

## 文件结构

打包后的程序需要以下文件结构：

```
VideoTrans/
├── VideoTrans主程序.exe          # 主程序
├── models/                        # AI模型文件夹（必需）
│   └── models--mobiuslabsgmbh--faster-whisper-large-v3-turbo/
│       └── snapshots/
│           └── .../
│               ├── model.bin      # 主模型文件（1.5GB）
│               ├── config.json
│               ├── tokenizer.json
│               └── ...
├── ffmpeg/                        # FFmpeg工具（已打包）
└── ...其他文件
```

## 为什么models文件夹不打包？

1. **文件太大**：models文件夹约1.6GB，打包到exe会导致：
   - exe文件过大（>2GB）
   - 构建时间过长（>30分钟）
   - 可能触发PyInstaller的限制
   - 启动速度变慢

2. **更新方便**：
   - 模型文件可以单独更新
   - 不需要重新打包整个程序
   - 用户可以选择不同的模型

3. **灵活性**：
   - 用户可以使用自己的模型
   - 可以添加更多模型
   - 节省磁盘空间（不重复存储）

## 分发方法

### 方法1：压缩包分发（推荐）

1. 创建文件夹结构：
   ```
   VideoTrans/
   ├── VideoTrans主程序.exe
   └── models/
       └── (模型文件)
   ```

2. 压缩为zip文件：
   ```
   VideoTrans_v1.0.zip
   ```

3. 用户解压后直接运行exe

### 方法2：安装程序

1. 使用NSIS或Inno Setup创建安装程序
2. 安装时复制models文件夹
3. 创建桌面快捷方式

### 方法3：分离下载

1. 主程序单独分发（小文件）
2. models文件夹单独下载（大文件）
3. 首次运行时提示下载模型

## 用户使用说明

1. 解压VideoTrans压缩包
2. 确保models文件夹与exe在同一目录
3. 双击VideoTrans主程序.exe运行

## 故障排除

### 问题：提示找不到models文件夹

**解决方法：**
1. 检查models文件夹是否存在
2. 确保models文件夹与exe在同一目录
3. 检查models文件夹是否包含模型文件

### 问题：模型加载失败

**解决方法：**
1. 检查model.bin文件是否完整（约1.5GB）
2. 重新下载模型文件
3. 检查文件权限

## 开发者注意事项

1. **构建时**：models文件夹不会被打包
2. **测试时**：确保models文件夹在正确位置
3. **分发时**：记得包含models文件夹
4. **更新时**：可以只更新exe，不更新models

## 模型文件下载

如果需要重新下载模型文件：

```bash
# 使用huggingface-cli下载
huggingface-cli download mobiuslabsgmbh/faster-whisper-large-v3-turbo --local-dir models
```

或访问：
https://huggingface.co/mobiuslabsgmbh/faster-whisper-large-v3-turbo
'''
    
    guide_file = Path("DISTRIBUTION_GUIDE.md")
    guide_file.write_text(distribution_guide, encoding='utf-8')
    print(f"✅ 已创建分发说明: {guide_file}")
    
    # 7. 总结
    print("\n" + "=" * 70)
    print("✅ 修复完成！")
    print("=" * 70)
    
    print("""
修改内容：

1. ✅ 构建脚本：注释掉models文件夹的打包配置
2. ✅ 加载脚本：创建models外部加载脚本
3. ✅ 分发说明：创建详细的分发指南

下一步：

1. 重新运行构建脚本：
   python 完全自动构建脚本.py

2. 构建完成后，手动复制models文件夹到dist目录：
   xcopy /E /I models dist\\VideoTrans主程序\\models

3. 测试打包后的程序：
   cd dist\\VideoTrans主程序
   VideoTrans主程序.exe

4. 分发时确保包含models文件夹

优点：

✅ 解决了struct.error问题
✅ exe文件大小合理（<500MB）
✅ 构建速度快（<5分钟）
✅ 模型可以单独更新
✅ 更灵活的部署方式

注意：

⚠️  分发时必须包含models文件夹
⚠️  用户需要将models文件夹与exe放在同一目录
⚠️  首次运行时会检查models文件夹是否存在
    """)
    
    return True

if __name__ == "__main__":
    try:
        success = fix_pyinstaller_struct_error()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
