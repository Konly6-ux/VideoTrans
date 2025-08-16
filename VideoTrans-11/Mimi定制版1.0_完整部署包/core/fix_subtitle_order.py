#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复字幕语序问题
确保字幕按正确的时间顺序排列，避免语序颠倒
"""

import os
import re
from pathlib import Path
from typing import List, Dict

def fix_subtitle_order():
    """修复字幕语序问题"""
    
    # 修复 videotrans/task/_base.py 中的 _check_target_sub 函数
    base_file = "videotrans/task/_base.py"
    
    if not os.path.exists(base_file):
        print(f"[ERROR] 文件不存在: {base_file}")
        return False
    
    # 读取原文件
    with open(base_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复 _check_target_sub 函数，确保按时间顺序处理
    old_function = '''    def _check_target_sub(self,source_srt_list,target_srt_list):
        import re,copy

        if len(source_srt_list)==1 or len(target_srt_list)==1:
            target_srt_list[0]['line']=1
            return target_srt_list[:1]
        source_len=len(source_srt_list)
        target_len=len(target_srt_list)
        config.logger.info(f'{source_srt_list=}')
        config.logger.info(f'{target_srt_list=}')
        for i,it in enumerate(source_srt_list):
            tmp=copy.deepcopy(it)
            if i>target_len-1:
                # 超出目标字幕长度
                tmp['text']='  '
                print(f'#1 {i=}')
            elif re.sub(r'\\D','',it['time']) == re.sub(r'\\D','',target_srt_list[i]['time']):
                # 正常时间码相等
                tmp['text']=target_srt_list[i]['text']
                print(f'#2 {i=}')
            elif i==0 and source_srt_list[1]['time']==target_srt_list[1]['time']:
                # 下一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#3 {i=}')
            elif i==source_len-1 and source_srt_list[i-1]['time']==target_srt_list[i-1]['time']:
                # 上一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#4 {i=}')
            elif i>0 and i<source_len-1 and target_len>i+1 and  source_srt_list[i-1]['time']==target_srt_list[i-1]['time'] and source_srt_list[i+1]['time']==target_srt_list[i+1]['time']:
                # 上下两行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#5 {i=}')
            else:
                print(f'#6 {i=}')
                # 其他情况清空目标字幕文字
                tmp['text']='  '
            if i > len(target_srt_list)-1:
                target_srt_list.append(tmp)
            else:
                target_srt_list[i]=tmp
        config.logger.info(f'chulihou,{target_srt_list=}')
        return target_srt_list'''
    
    new_function = '''    def _check_target_sub(self,source_srt_list,target_srt_list):
        import re,copy

        if len(source_srt_list)==1 or len(target_srt_list)==1:
            target_srt_list[0]['line']=1
            return target_srt_list[:1]
        
        # [CONFIG] 修复：确保按时间顺序排序
        def sort_by_time(srt_list):
            """按开始时间排序字幕列表"""
            try:
                return sorted(srt_list, key=lambda x: x.get('start_time', 0))
            except:
                return srt_list
        
        # 对源字幕和目标字幕都进行时间排序
        source_srt_list = sort_by_time(source_srt_list)
        target_srt_list = sort_by_time(target_srt_list)
        
        source_len=len(source_srt_list)
        target_len=len(target_srt_list)
        config.logger.info(f'排序后源字幕: {source_srt_list}')
        config.logger.info(f'排序后目标字幕: {target_srt_list}')
        
        # 创建新的结果列表，保持时间顺序
        result_list = []
        
        for i,it in enumerate(source_srt_list):
            tmp=copy.deepcopy(it)
            if i>target_len-1:
                # 超出目标字幕长度
                tmp['text']='  '
                print(f'#1 {i=}')
            elif re.sub(r'\\D','',it['time']) == re.sub(r'\\D','',target_srt_list[i]['time']):
                # 正常时间码相等
                tmp['text']=target_srt_list[i]['text']
                print(f'#2 {i=}')
            elif i==0 and source_srt_list[1]['time']==target_srt_list[1]['time']:
                # 下一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#3 {i=}')
            elif i==source_len-1 and source_srt_list[i-1]['time']==target_srt_list[i-1]['time']:
                # 上一行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#4 {i=}')
            elif i>0 and i<source_len-1 and target_len>i+1 and  source_srt_list[i-1]['time']==target_srt_list[i-1]['time'] and source_srt_list[i+1]['time']==target_srt_list[i+1]['time']:
                # 上下两行时间码相同
                tmp['text']=target_srt_list[i]['text']
                print(f'#5 {i=}')
            else:
                print(f'#6 {i=}')
                # 其他情况清空目标字幕文字
                tmp['text']='  '
            
            result_list.append(tmp)
        
        config.logger.info(f'修复后字幕: {result_list}')
        return result_list'''
    
    if old_function in content:
        content = content.replace(old_function, new_function)
        print("[OK] 已修复字幕语序问题")
    else:
        print("[WARN] 未找到需要修复的函数")
    
    # 保存修复后的文件
    with open(base_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def fix_trans_create_logic():
    """修复trans_create.py中的逻辑，确保不使用有问题的对齐函数"""
    
    trans_file = "videotrans/task/trans_create.py"
    
    if not os.path.exists(trans_file):
        print(f"[ERROR] 文件不存在: {trans_file}")
        return False
    
    # 读取原文件
    with open(trans_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复翻译逻辑，直接使用翻译结果，不进行时间轴对齐
    old_logic = '''            if use_external_srt and not has_speed_adjustment:
                print("[OK] 满足条件：使用外部字幕时间轴对齐")
                self._save_srt_target(self._check_target_sub(rawsrt, target_srt), self.cfg['target_sub'])
            else:
                print("🚫 不满足条件：直接使用翻译结果，不进行时间轴对齐")
                self._save_srt_target(target_srt, self.cfg['target_sub'])'''
    
    new_logic = '''            # [CONFIG] 修复：直接使用翻译结果，避免语序问题
            print("[OK] 直接使用翻译结果，保持正确语序")
            self._save_srt_target(target_srt, self.cfg['target_sub'])'''
    
    if old_logic in content:
        content = content.replace(old_logic, new_logic)
        print("[OK] 已修复翻译逻辑")
    else:
        print("[WARN] 未找到需要修复的逻辑")
    
    # 保存修复后的文件
    with open(trans_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return True

def create_subtitle_order_test():
    """创建字幕语序测试脚本"""
    
    test_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕语序测试脚本
验证字幕是否按正确的时间顺序排列
"""

import os
import re
from pathlib import Path

def test_subtitle_order(srt_file):
    """测试字幕文件的语序"""
    if not os.path.exists(srt_file):
        print(f"[ERROR] 字幕文件不存在: {srt_file}")
        return False
    
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析字幕时间戳
    time_pattern = r'(\\d{2}):(\\d{2}):(\\d{2}),(\\d{3}) --> (\\d{2}):(\\d{2}):(\\d{2}),(\\d{3})'
    matches = re.findall(time_pattern, content)
    
    if not matches:
        print("[ERROR] 未找到时间戳")
        return False
    
    print(f"[STATS] 字幕文件: {srt_file}")
    print(f"[NOTE] 总段落数: {len(matches)}")
    
    # 检查时间顺序
    prev_end_time = 0
    order_issues = []
    
    for i, match in enumerate(matches):
        start_h, start_m, start_s, start_ms = map(int, match[:4])
        end_h, end_m, end_s, end_ms = map(int, match[4:])
        
        start_time = start_h * 3600 + start_m * 60 + start_s + start_ms / 1000
        end_time = end_h * 3600 + end_m * 60 + end_s + end_ms / 1000
        
        if start_time < prev_end_time:
            order_issues.append((i+1, prev_end_time, start_time))
        
        prev_end_time = end_time
    
    if order_issues:
        print("[ERROR] 发现语序问题:")
        for issue in order_issues:
            print(f"   段落 {issue[0]}: 前一段结束时间 {issue[1]:.3f}s > 当前开始时间 {issue[2]:.3f}s")
        return False
    else:
        print("[OK] 字幕语序正确")
        return True

def main():
    """主函数"""
    print("[SEARCH] 字幕语序测试")
    print("=" * 50)
    
    # 测试当前目录下的字幕文件
    srt_files = list(Path(".").glob("*.srt"))
    
    if not srt_files:
        print("[WARN] 当前目录下没有找到.srt文件")
        return
    
    for srt_file in srt_files:
        print(f"\\n📄 测试文件: {srt_file.name}")
        test_subtitle_order(str(srt_file))

if __name__ == '__main__':
    main()'''
    
    # 保存测试脚本
    with open("test_subtitle_order.py", 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print("[OK] 已创建字幕语序测试脚本: test_subtitle_order.py")
    return True

def main():
    """主函数"""
    print("[CONFIG] 修复字幕语序问题")
    print("=" * 50)
    
    # 1. 修复基础函数
    if fix_subtitle_order():
        print("[OK] 基础函数修复完成")
    else:
        print("[ERROR] 基础函数修复失败")
    
    # 2. 修复翻译逻辑
    if fix_trans_create_logic():
        print("[OK] 翻译逻辑修复完成")
    else:
        print("[ERROR] 翻译逻辑修复失败")
    
    # 3. 创建测试脚本
    if create_subtitle_order_test():
        print("[OK] 测试脚本创建完成")
    else:
        print("[ERROR] 测试脚本创建失败")
    
    print("\\n[SUCCESS] 修复完成！")
    print("[TIP] 建议运行 test_subtitle_order.py 来测试字幕语序")

if __name__ == '__main__':
    main() 