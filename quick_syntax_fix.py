#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速语法修复脚本
批量修复剩余的语法错误
"""

import os
import re

def fix_separate_files():
    """修复separate目录下的文件"""
    separate_files = [
        'videotrans/separate/lib_v5/layers_123812KB.py',
        'videotrans/separate/lib_v5/layers_123821KB.py',
        'videotrans/separate/lib_v5/layers_33966KB.py',
        'videotrans/separate/lib_v5/layers_537227KB.py',
        'videotrans/separate/lib_v5/layers_537238KB.py',
        'videotrans/separate/lib_v5/layers_new.py',
        'videotrans/separate/lib_v5/nets.py',
        'videotrans/separate/lib_v5/nets_123812KB.py',
        'videotrans/separate/lib_v5/nets_123821KB.py',
        'videotrans/separate/lib_v5/nets_33966KB.py',
        'videotrans/separate/lib_v5/nets_537227KB.py',
        'videotrans/separate/lib_v5/nets_537238KB.py',
        'videotrans/separate/lib_v5/nets_61968KB.py',
        'videotrans/separate/lib_v5/nets_new.py'
    ]
    
    for file_path in separate_files:
        if os.path.exists(file_path):
            print(f"🔧 修复: {file_path}")
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 修复try语句
                content = re.sub(
                    r'try:\s*\n\s*import torch\.nn\.functional as F\s*\ntry:\s*\n\s*from torch import nn',
                    'try:\n    import torch.nn.functional as F\nexcept ImportError:\n    F = None\ntry:\n    from torch import nn\nexcept ImportError:\n    nn = None',
                    content
                )
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"   ✅ 修复完成: {file_path}")
            except Exception as e:
                print(f"   ❌ 修复失败: {file_path} - {e}")

def fix_tts_files():
    """修复TTS文件"""
    tts_files = [
        'videotrans/tts/_edgetts_backup.py'
    ]
    
    for file_path in tts_files:
        if os.path.exists(file_path):
            print(f"🔧 修复: {file_path}")
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 修复缩进错误
                content = re.sub(
                    r'(\s+)return f\'\'\'<speak version="1\.0"',
                    r'    return f\'\'\'<speak version="1.0"',
                    content
                )
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"   ✅ 修复完成: {file_path}")
            except Exception as e:
                print(f"   ❌ 修复失败: {file_path} - {e}")

def fix_test_files():
    """修复测试文件"""
    test_files = [
        'fix_tts_filename_issue.py',
        '修复Edge_TTS稳定性.py'
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"🔧 修复: {file_path}")
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 修复字符串字面量错误
                if 'fix_tts_filename_issue.py' in file_path:
                    content = re.sub(
                        r'old_pattern = r"""await communicate\.save\(item\[\'filename\'\]\+"\.mp3"\)\s+self\.convert_to_wav\(item\[\'filename\'\]\+"\.mp3", item\[\'filename\'\]\+"\.wav"\)\s+# 更新文件名以匹配_base\.py的验证逻辑\s+item\[\'filename\'\] = item\[\'filename\'\]\+"\.wav"""',
                        'old_pattern = r"""await communicate\.save\(item\[\'filename\'\]\+"\.mp3"\)\s+self\.convert_to_wav\(item\[\'filename\'\]\+"\.mp3", item\[\'filename\'\]\+"\.wav"\)\s+# 更新文件名以匹配_base\.py的验证逻辑\s+item\[\'filename\'\] = item\[\'filename\'\]\+"\.wav"""',
                        content
                    )
                
                if '修复Edge_TTS稳定性.py' in file_path:
                    content = re.sub(
                        r'return f\'\'\'<speak version="1\.0"',
                        '    return f\'\'\'<speak version="1.0"',
                        content
                    )
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"   ✅ 修复完成: {file_path}")
            except Exception as e:
                print(f"   ❌ 修复失败: {file_path} - {e}")

def main():
    """主函数"""
    print("🚀 开始快速语法修复...")
    print("=" * 60)
    
    fix_separate_files()
    fix_tts_files()
    fix_test_files()
    
    print("\n" + "=" * 60)
    print("🎉 快速语法修复完成！")
    print("💡 现在可以重新运行语法检查")

if __name__ == "__main__":
    main() 