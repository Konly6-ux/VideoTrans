#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复视频延长错误
1. 删除重复的_extend_video_by_duration函数定义
2. 添加详细的错误日志
"""

from pathlib import Path

def fix_video_extend():
    """修复视频延长函数"""
    file_path = Path("videotrans/task/_rate.py")
    
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    print(f"📖 读取文件: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    print(f"📊 总行数: {len(lines)}")
    
    # 找到两个_extend_video_by_duration函数的位置
    func_positions = []
    for i, line in enumerate(lines):
        if 'def _extend_video_by_duration(' in line:
            func_positions.append(i)
            print(f"🔍 找到函数定义: 行 {i+1}")
    
    if len(func_positions) != 2:
        print(f"⚠️ 找到 {len(func_positions)} 个函数定义，预期2个")
        return False
    
    # 找到第二个函数的结束位置
    second_func_start = func_positions[1]
    second_func_end = second_func_start
    
    # 查找函数结束（下一个同级def或类结束）
    indent_level = len(lines[second_func_start]) - len(lines[second_func_start].lstrip())
    for i in range(second_func_start + 1, len(lines)):
        line = lines[i]
        if line.strip() and not line.strip().startswith('#'):
            current_indent = len(line) - len(line.lstrip())
            if current_indent <= indent_level and (line.strip().startswith('def ') or line.strip().startswith('class ')):
                second_func_end = i
                break
    else:
        second_func_end = len(lines)
    
    print(f"📍 第二个函数: 行 {second_func_start+1} 到 {second_func_end}")
    
    # 删除第二个函数
    print(f"🗑️ 删除重复的函数定义...")
    new_lines = lines[:second_func_start] + lines[second_func_end:]
    
    print(f"📊 新文件行数: {len(new_lines)}")
    
    # 现在修复第一个函数，添加详细的错误日志
    print(f"🔧 添加详细的错误日志...")
    
    # 找到第一个函数中的 "result = run_ffmpeg_command(cmd)" 行
    first_func_start = func_positions[0]
    for i in range(first_func_start, min(first_func_start + 200, len(new_lines))):
        if 'result = run_ffmpeg_command(cmd)' in new_lines[i]:
            print(f"🔍 找到run_ffmpeg_command调用: 行 {i+1}")
            
            # 在下一行插入错误处理代码
            indent = '            '  # 12个空格
            error_handling = f'''{indent}
{indent}# [FIX] 添加详细的错误日志
{indent}if result.returncode != 0:
{indent}    config.logger.error(f"[ERROR] FFmpeg视频延长命令失败")
{indent}    config.logger.error(f"[ERROR] 返回码: {{result.returncode}}")
{indent}    if hasattr(result, 'stderr') and result.stderr:
{indent}        # 只记录关键错误信息，避免日志过长
{indent}        stderr_lines = result.stderr.split('\\n')
{indent}        error_lines = [line for line in stderr_lines if 'error' in line.lower() or 'failed' in line.lower()]
{indent}        if error_lines:
{indent}            config.logger.error(f"[ERROR] 错误信息: {{error_lines[-1]}}")
{indent}        else:
{indent}            # 如果没有明确的错误行，记录最后几行
{indent}            last_lines = [l for l in stderr_lines[-5:] if l.strip()]
{indent}            if last_lines:
{indent}                config.logger.error(f"[ERROR] 输出: {{last_lines}}")
{indent}    return False
{indent}
{indent}if not Path(output_video).exists():
{indent}    config.logger.error(f"[ERROR] 输出文件不存在: {{output_video}}")
{indent}    return False
{indent}
'''
            
            # 找到下一行的 "if result.returncode == 0"
            next_line_idx = i + 1
            if next_line_idx < len(new_lines) and 'if result.returncode == 0' in new_lines[next_line_idx]:
                # 替换这一行
                new_lines[next_line_idx] = error_handling
                print(f"✅ 已添加错误处理代码")
                break
    
    # 保存文件
    print(f"💾 保存文件...")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print(f"✅ 修复完成！")
    print(f"📊 删除了 {len(lines) - len(new_lines)} 行重复代码")
    
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("   修复视频延长错误")
    print("=" * 60)
    print()
    
    success = fix_video_extend()
    
    print()
    print("=" * 60)
    if success:
        print("   ✅ 修复成功！")
        print()
        print("下一步:")
        print("1. 重新构建EXE: 一键构建.bat")
        print("2. 测试视频延长功能")
    else:
        print("   ❌ 修复失败")
    print("=" * 60)
    print()
    
    input("按回车键退出...")
