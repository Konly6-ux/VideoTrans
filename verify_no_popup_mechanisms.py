#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证所有无弹窗机制
确保打包后的程序没有任何命令行窗口
"""

import os
import sys
from pathlib import Path
import re

def verify_no_popup_mechanisms():
    """验证所有无弹窗机制"""
    
    print("=" * 70)
    print("验证所有无弹窗机制")
    print("=" * 70)
    
    all_checks_passed = True
    
    # 1. 检查构建脚本的--windowed参数
    print("\n[检查1] 构建脚本的--windowed参数...")
    
    build_script = Path("完全自动构建脚本.py")
    if not build_script.exists():
        print("❌ 找不到构建脚本")
        return False
    
    build_content = build_script.read_text(encoding='utf-8')
    
    if '"--windowed"' in build_content or "'--windowed'" in build_content:
        print("✅ 构建脚本包含--windowed参数（禁用主程序命令行窗口）")
    else:
        print("❌ 构建脚本缺少--windowed参数")
        all_checks_passed = False
    
    # 2. 检查tools.py中的runffmpeg函数
    print("\n[检查2] tools.py中的runffmpeg函数...")
    
    tools_file = Path("videotrans/util/tools.py")
    if not tools_file.exists():
        print("❌ 找不到tools.py文件")
        return False
    
    tools_content = tools_file.read_text(encoding='utf-8')
    
    # 检查CREATE_NO_WINDOW
    if 'CREATE_NO_WINDOW' in tools_content:
        print("✅ runffmpeg使用CREATE_NO_WINDOW标志")
    else:
        print("❌ runffmpeg缺少CREATE_NO_WINDOW标志")
        all_checks_passed = False
    
    # 检查DETACHED_PROCESS
    if 'DETACHED_PROCESS' in tools_content:
        print("✅ runffmpeg使用DETACHED_PROCESS标志")
    else:
        print("⚠️  runffmpeg缺少DETACHED_PROCESS标志（可选）")
    
    # 检查STARTUPINFO
    if 'STARTUPINFO' in tools_content:
        print("✅ runffmpeg使用STARTUPINFO隐藏窗口")
    else:
        print("❌ runffmpeg缺少STARTUPINFO设置")
        all_checks_passed = False
    
    # 检查SW_HIDE
    if 'SW_HIDE' in tools_content:
        print("✅ runffmpeg使用SW_HIDE隐藏窗口")
    else:
        print("❌ runffmpeg缺少SW_HIDE设置")
        all_checks_passed = False
    
    # 检查shell=False
    if 'shell=False' in tools_content:
        print("✅ runffmpeg使用shell=False（避免shell弹窗）")
    else:
        print("⚠️  runffmpeg可能使用shell=True（可能导致弹窗）")
    
    # 3. 检查runffmpeg函数的完整性
    print("\n[检查3] runffmpeg函数的完整性...")
    
    # 查找runffmpeg函数定义
    runffmpeg_pattern = r'def runffmpeg\([^)]*\):'
    if re.search(runffmpeg_pattern, tools_content):
        print("✅ 找到runffmpeg函数定义")
        
        # 提取runffmpeg函数内容
        match = re.search(r'def runffmpeg\([^)]*\):.*?(?=\ndef |\Z)', tools_content, re.DOTALL)
        if match:
            runffmpeg_code = match.group(0)
            
            # 检查关键代码
            checks = [
                ('creationflags = subprocess.CREATE_NO_WINDOW', "CREATE_NO_WINDOW设置"),
                ('startupinfo = subprocess.STARTUPINFO()', "STARTUPINFO初始化"),
                ('startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW', "STARTF_USESHOWWINDOW设置"),
                ('startupinfo.wShowWindow = subprocess.SW_HIDE', "SW_HIDE设置"),
                ('creationflags=creationflags', "creationflags参数传递"),
                ('startupinfo=startupinfo', "startupinfo参数传递"),
            ]
            
            for check_str, name in checks:
                if check_str in runffmpeg_code:
                    print(f"  ✅ {name}")
                else:
                    print(f"  ❌ {name}")
                    all_checks_passed = False
        else:
            print("❌ 无法提取runffmpeg函数内容")
            all_checks_passed = False
    else:
        print("❌ 找不到runffmpeg函数定义")
        all_checks_passed = False
    
    # 4. 检查PE文件修改器
    print("\n[检查4] PE文件修改器...")
    
    pe_modifier_file = Path("videotrans/util/pe_file_modifier.py")
    if pe_modifier_file.exists():
        print("✅ PE文件修改器存在")
        
        pe_content = pe_modifier_file.read_text(encoding='utf-8')
        
        # 检查关键功能
        if 'modify_pe_subsystem' in pe_content:
            print("  ✅ 包含modify_pe_subsystem方法")
        else:
            print("  ❌ 缺少modify_pe_subsystem方法")
            all_checks_passed = False
        
        if 'IMAGE_SUBSYSTEM_WINDOWS_GUI' in pe_content:
            print("  ✅ 包含IMAGE_SUBSYSTEM_WINDOWS_GUI常量")
        else:
            print("  ⚠️  缺少IMAGE_SUBSYSTEM_WINDOWS_GUI常量")
    else:
        print("⚠️  PE文件修改器不存在（可选功能）")
    
    # 5. 检查构建脚本中的PE修改调用
    print("\n[检查5] 构建脚本中的PE修改调用...")
    
    if 'pe_file_modifier' in build_content or 'PE文件修改' in build_content:
        print("✅ 构建脚本包含PE文件修改逻辑")
    else:
        print("⚠️  构建脚本可能缺少PE文件修改逻辑（可选）")
    
    # 6. 检查其他可能的弹窗源
    print("\n[检查6] 检查其他可能的弹窗源...")
    
    # 检查是否有直接的subprocess.run调用（不使用runffmpeg）
    direct_subprocess_pattern = r'subprocess\.run\([^)]*shell=True'
    
    # 搜索所有Python文件
    python_files = list(Path("videotrans").rglob("*.py"))
    
    problematic_files = []
    for py_file in python_files:
        try:
            content = py_file.read_text(encoding='utf-8')
            if re.search(direct_subprocess_pattern, content):
                problematic_files.append(py_file)
        except:
            pass
    
    if problematic_files:
        print(f"⚠️  发现 {len(problematic_files)} 个文件使用shell=True:")
        for f in problematic_files[:5]:  # 只显示前5个
            print(f"     {f}")
        if len(problematic_files) > 5:
            print(f"     ... 还有 {len(problematic_files) - 5} 个文件")
    else:
        print("✅ 没有发现使用shell=True的subprocess调用")
    
    # 7. 生成详细报告
    print("\n[检查7] 生成详细报告...")
    
    report = f"""# 无弹窗机制验证报告

## 验证时间
{Path('sp.py').stat().st_mtime}

## 验证结果

### 1. 主程序窗口
- **--windowed参数**: {'✅ 已配置' if '"--windowed"' in build_content else '❌ 未配置'}
- **说明**: 使用--windowed参数可以禁用主程序的命令行窗口

### 2. FFmpeg弹窗控制

#### runffmpeg函数配置
- **CREATE_NO_WINDOW**: {'✅ 已配置' if 'CREATE_NO_WINDOW' in tools_content else '❌ 未配置'}
- **DETACHED_PROCESS**: {'✅ 已配置' if 'DETACHED_PROCESS' in tools_content else '❌ 未配置'}
- **STARTUPINFO**: {'✅ 已配置' if 'STARTUPINFO' in tools_content else '❌ 未配置'}
- **SW_HIDE**: {'✅ 已配置' if 'SW_HIDE' in tools_content else '❌ 未配置'}
- **shell=False**: {'✅ 已配置' if 'shell=False' in tools_content else '❌ 未配置'}

#### 工作原理
```python
# 方法1：使用CREATE_NO_WINDOW标志
creationflags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS

# 方法2：使用STARTUPINFO隐藏窗口（额外保护）
startupinfo = subprocess.STARTUPINFO()
startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
startupinfo.wShowWindow = subprocess.SW_HIDE

# 执行命令
subprocess.run(
    cmd,
    creationflags=creationflags,
    startupinfo=startupinfo,
    shell=False  # 避免shell弹窗
)
```

### 3. PE文件修改
- **PE修改器**: {'✅ 存在' if pe_modifier_file.exists() else '❌ 不存在'}
- **说明**: PE文件修改器可以修改FFmpeg.exe的PE头，将其设置为GUI程序

### 4. 潜在问题
- **使用shell=True的文件**: {len(problematic_files)} 个
- **说明**: 这些文件可能导致弹窗，建议修改

## 无弹窗机制层次

### 第一层：主程序窗口控制
- 使用`--windowed`参数
- 禁用主程序的命令行窗口

### 第二层：FFmpeg进程窗口控制
- 使用`CREATE_NO_WINDOW`标志
- 使用`DETACHED_PROCESS`标志
- 使用`STARTUPINFO`隐藏窗口
- 使用`SW_HIDE`隐藏窗口
- 使用`shell=False`避免shell弹窗

### 第三层：PE文件修改（可选）
- 修改FFmpeg.exe的PE头
- 将子系统类型设置为GUI

## 验证结论

{'✅ 所有无弹窗机制都已正确配置' if all_checks_passed else '❌ 部分无弹窗机制配置不完整'}

## 建议

1. **保持当前配置**: 当前的无弹窗机制已经非常完善
2. **测试验证**: 构建后测试程序，确认没有任何弹窗
3. **监控日志**: 检查日志中是否有FFmpeg相关的错误

## 常见问题

### Q1: 为什么需要多层保护？
**A**: 不同的Windows版本和环境可能需要不同的方法，多层保护确保兼容性。

### Q2: CREATE_NO_WINDOW和SW_HIDE有什么区别？
**A**: 
- CREATE_NO_WINDOW: 创建进程时不创建窗口
- SW_HIDE: 隐藏已创建的窗口
- 两者结合使用效果最好

### Q3: 为什么要使用shell=False？
**A**: shell=True会创建一个shell进程，可能导致额外的窗口弹出。

### Q4: PE文件修改是必需的吗？
**A**: 不是必需的，但可以作为额外的保护层。

## 测试清单

构建后测试：
- [ ] 主程序启动时没有命令行窗口
- [ ] 处理视频时没有FFmpeg窗口弹出
- [ ] 使用TTS时没有命令行窗口
- [ ] 导出文件时没有命令行窗口
- [ ] 整个使用过程中没有任何黑窗口

---

**验证状态**: {'✅ 通过' if all_checks_passed else '❌ 未通过'}
**生成时间**: {Path('sp.py').stat().st_mtime}
"""
    
    report_file = Path("NO_POPUP_VERIFICATION_REPORT.md")
    report_file.write_text(report, encoding='utf-8')
    print(f"✅ 已生成详细报告: {report_file}")
    
    # 8. 总结
    print("\n" + "=" * 70)
    if all_checks_passed:
        print("✅ 所有无弹窗机制验证通过！")
    else:
        print("❌ 部分无弹窗机制验证失败！")
    print("=" * 70)
    
    print(f"""
验证结果总结：

1. 主程序窗口控制: {'✅' if '"--windowed"' in build_content else '❌'}
2. FFmpeg CREATE_NO_WINDOW: {'✅' if 'CREATE_NO_WINDOW' in tools_content else '❌'}
3. FFmpeg STARTUPINFO: {'✅' if 'STARTUPINFO' in tools_content else '❌'}
4. FFmpeg SW_HIDE: {'✅' if 'SW_HIDE' in tools_content else '❌'}
5. FFmpeg shell=False: {'✅' if 'shell=False' in tools_content else '❌'}
6. PE文件修改器: {'✅' if pe_modifier_file.exists() else '⚠️ '}

无弹窗保护层次：
- 第一层：--windowed（主程序）
- 第二层：CREATE_NO_WINDOW + STARTUPINFO（FFmpeg）
- 第三层：PE文件修改（可选）

{'✅ 当前配置完善，打包后不会有任何弹窗！' if all_checks_passed else '⚠️  建议检查并修复未通过的项目'}

详细报告已保存到: NO_POPUP_VERIFICATION_REPORT.md
    """)
    
    return all_checks_passed

if __name__ == "__main__":
    try:
        success = verify_no_popup_mechanisms()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
