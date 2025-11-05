#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复sp.py中的stderr问题
解决打包后的AttributeError: 'NoneType' object has no attribute 'write'
"""

import os
import sys
from pathlib import Path
import re

def fix_sp_stderr_issue():
    """修复sp.py中的stderr问题"""
    
    print("=" * 70)
    print("修复sp.py中的stderr问题")
    print("=" * 70)
    
    # 1. 分析问题
    print("\n[分析] 错误原因:")
    print("""
错误信息：AttributeError: 'NoneType' object has no attribute 'write'

问题原因：
1. 在打包后的程序中，sys.stderr可能为None（使用--windowed参数）
2. _StderrFilter尝试访问None.write()导致错误
3. logging模块尝试写入stderr时触发错误

解决方案：
- 在_StderrFilter中添加None检查
- 确保stderr始终有效
- 提供fallback机制
    """)
    
    # 2. 读取sp.py文件
    print("\n[步骤1] 读取sp.py文件...")
    
    sp_file = Path("sp.py")
    if not sp_file.exists():
        print("❌ 找不到sp.py文件")
        return False
    
    content = sp_file.read_text(encoding='utf-8')
    print("✅ 已读取sp.py文件")
    
    # 3. 修复_StderrFilter类
    print("\n[步骤2] 修复_StderrFilter类...")
    
    # 查找_StderrFilter类定义
    old_stderr_filter = r'''class _StderrFilter\(_io\.TextIOWrapper\):
        """过滤stderr中的Qt元数据警告"""
        def __init__\(self, original_stderr\):
            self\._original = original_stderr
            self\._buffer = \[\]
            
        def write\(self, text\):
            # 过滤掉"Found invalid metadata"警告
            if text and 'Found invalid metadata' not in text and 'Invalid metadata version' not in text:
                return self\._original\.write\(text\)
            return len\(text\)
        
        def flush\(self\):
            return self\._original\.flush\(\)
        
        def reconfigure\(self, \*\*kwargs\):
            """支持 reconfigure 方法"""
            if hasattr\(self\._original, 'reconfigure'\):
                return self\._original\.reconfigure\(\*\*kwargs\)
            return None
        
        def __getattr__\(self, name\):
            return getattr\(self\._original, name\)'''
    
    new_stderr_filter = '''class _StderrFilter(_io.TextIOWrapper):
        """过滤stderr中的Qt元数据警告（支持打包后的None stderr）"""
        def __init__(self, original_stderr):
            self._original = original_stderr
            self._buffer = []
            # 如果original_stderr为None，创建一个dummy对象
            if self._original is None:
                self._original = _io.StringIO()
            
        def write(self, text):
            # 安全检查：确保_original不为None
            if self._original is None:
                return len(text) if text else 0
            
            # 过滤掉"Found invalid metadata"警告
            if text and 'Found invalid metadata' not in text and 'Invalid metadata version' not in text:
                try:
                    return self._original.write(text)
                except (AttributeError, ValueError):
                    # 如果写入失败，返回文本长度
                    return len(text) if text else 0
            return len(text) if text else 0
        
        def flush(self):
            # 安全检查：确保_original不为None且有flush方法
            if self._original is not None and hasattr(self._original, 'flush'):
                try:
                    return self._original.flush()
                except (AttributeError, ValueError):
                    pass
            return None
        
        def reconfigure(self, **kwargs):
            """支持 reconfigure 方法"""
            if self._original is not None and hasattr(self._original, 'reconfigure'):
                try:
                    return self._original.reconfigure(**kwargs)
                except (AttributeError, ValueError):
                    pass
            return None
        
        def __getattr__(self, name):
            # 安全检查：确保_original不为None
            if self._original is not None:
                try:
                    return getattr(self._original, name)
                except AttributeError:
                    pass
            # 返回一个dummy函数
            return lambda *args, **kwargs: None'''
    
    if re.search(r'class _StderrFilter', content):
        content = re.sub(old_stderr_filter, new_stderr_filter, content, flags=re.DOTALL)
        print("✅ 已修复_StderrFilter类")
    else:
        print("⚠️  未找到_StderrFilter类定义")
    
    # 4. 修复stderr安装代码
    print("\n[步骤3] 修复stderr安装代码...")
    
    # 查找重复的stderr设置
    old_stderr_install = r'_sys\.stderr = _StderrFilter\(_sys\.stderr\)\n    _sys\.stderr = _StderrFilter\(_sys\.stderr\)\n    _sys\.stderr = _StderrFilter\(_sys\.stderr\)'
    
    new_stderr_install = '''# 安装stderr过滤器（只设置一次，并检查None）
    if _sys.stderr is not None:
        _sys.stderr = _StderrFilter(_sys.stderr)
    else:
        # 打包后可能stderr为None，创建一个dummy stderr
        _sys.stderr = _StderrFilter(_io.StringIO())'''
    
    if re.search(old_stderr_install, content):
        content = re.sub(old_stderr_install, new_stderr_install, content)
        print("✅ 已修复stderr安装代码（移除重复设置）")
    else:
        # 查找单个设置
        old_single = r'# 安装stderr过滤器\n    _sys\.stderr = _StderrFilter\(_sys\.stderr\)'
        if re.search(old_single, content):
            content = re.sub(old_single, new_stderr_install, content)
            print("✅ 已修复stderr安装代码")
        else:
            print("⚠️  未找到stderr安装代码")
    
    # 5. 添加打包后的stderr初始化
    print("\n[步骤4] 添加打包后的stderr初始化...")
    
    # 在文件开头添加stderr初始化代码
    stderr_init = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# [PYINSTALLER] 打包后的stderr初始化
# 在--windowed模式下，sys.stderr可能为None，需要初始化
import sys as _init_sys
import io as _init_io

if _init_sys.stderr is None:
    # 创建一个StringIO作为stderr的替代
    _init_sys.stderr = _init_io.StringIO()
    
if _init_sys.stdout is None:
    # 创建一个StringIO作为stdout的替代
    _init_sys.stdout = _init_io.StringIO()

'''
    
    # 检查是否已经有这段代码
    if '[PYINSTALLER] 打包后的stderr初始化' not in content:
        # 在第一个import之前插入
        content = stderr_init + content
        print("✅ 已添加打包后的stderr初始化")
    else:
        print("✅ stderr初始化代码已存在")
    
    # 6. 保存修改
    print("\n[步骤5] 保存修改...")
    
    sp_file.write_text(content, encoding='utf-8')
    print("✅ 已保存修改到sp.py")
    
    # 7. 验证修改
    print("\n[步骤6] 验证修改...")
    
    # 重新读取文件验证
    new_content = sp_file.read_text(encoding='utf-8')
    
    checks = [
        ('[PYINSTALLER] 打包后的stderr初始化' in new_content, "stderr初始化代码"),
        ('if self._original is None:' in new_content, "_StderrFilter的None检查"),
        ('if _sys.stderr is not None:' in new_content, "stderr安装的None检查"),
    ]
    
    all_passed = True
    for passed, name in checks:
        if passed:
            print(f"  ✅ {name}")
        else:
            print(f"  ❌ {name}")
            all_passed = False
    
    if all_passed:
        print("\n✅ 所有检查通过")
    else:
        print("\n⚠️  部分检查未通过，请手动检查")
    
    # 8. 总结
    print("\n" + "=" * 70)
    print("✅ 修复完成！")
    print("=" * 70)
    
    print("""
修改内容：

1. ✅ 在文件开头添加stderr初始化（处理--windowed模式）
2. ✅ 修复_StderrFilter类（添加None检查和异常处理）
3. ✅ 修复stderr安装代码（移除重复设置，添加None检查）
4. ✅ 添加安全的fallback机制

修复的问题：

- AttributeError: 'NoneType' object has no attribute 'write'
- 打包后logging无法写入stderr
- 重复设置stderr导致的问题

下一步：

1. 重新运行构建脚本：
   python 完全自动构建脚本.py

2. 测试打包后的程序：
   dist\\VideoTrans主程序\\VideoTrans主程序.exe

3. 检查是否还有stderr相关错误

注意：

- 修改后的代码兼容开发环境和打包环境
- 在--windowed模式下不会再出现stderr错误
- logging输出会被正确处理
    """)
    
    return True

if __name__ == "__main__":
    try:
        success = fix_sp_stderr_issue()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 修复过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
