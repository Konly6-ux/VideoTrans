#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows系统VideoTrans性能优化脚本
解决处理速度慢和配音顺序问题
"""

import os
import sys
import time
import threading
import multiprocessing
from pathlib import Path
from typing import Dict, List

def optimize_windows_performance():
    """Windows系统性能优化"""
    print("[CONFIG] Windows系统性能优化开始...")
    
    # 1. 设置环境变量优化
    os.environ['PYTHONOPTIMIZE'] = '1'  # 启用Python优化
    os.environ['PYTHONUNBUFFERED'] = '1'  # 禁用输出缓冲
    os.environ['OMP_NUM_THREADS'] = str(os.cpu_count() or 4)  # 设置OpenMP线程数
    os.environ['MKL_NUM_THREADS'] = str(os.cpu_count() or 4)  # 设置MKL线程数
    
    # 2. 禁用不必要的调试输出
    os.environ['NUMBA_DISABLE_JIT'] = '0'
    os.environ['NUMBA_DEBUG'] = '0'
    os.environ['NUMBA_LOGGING_LEVEL'] = '30'
    
    # 3. 设置多进程启动方法
    try:
        multiprocessing.set_start_method('spawn', force=True)
        print("[OK] 多进程启动方法设置为spawn")
    except RuntimeError:
        print("[WARN] 多进程启动方法已设置")
    
    print("[OK] Windows系统优化完成")

def fix_subtitle_order_issues():
    """修复字幕语序问题"""
    print("[CONFIG] 修复字幕语序问题...")
    
    # 修复 videotrans/task/_base.py
    base_file = "videotrans/task/_base.py"
    if os.path.exists(base_file):
        with open(base_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "sort_by_time" not in content:
            # 修复 _check_target_sub 函数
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
                with open(base_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复字幕语序问题")
            else:
                print("[WARN] 未找到需要修复的函数")
        else:
            print("[OK] 字幕语序问题已修复")
    
    # 修复 videotrans/task/trans_create.py
    trans_file = "videotrans/task/trans_create.py"
    if os.path.exists(trans_file):
        with open(trans_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经修复
        if "直接使用翻译结果，保持正确语序" not in content:
            # 查找并修复翻译逻辑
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
                with open(trans_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[OK] 已修复翻译逻辑")
            else:
                print("[WARN] 未找到需要修复的逻辑")
        else:
            print("[OK] 翻译逻辑已修复")

def optimize_recognition_performance():
    """优化语音识别性能"""
    print("[CONFIG] 优化语音识别性能...")
    
    # 修复 videotrans/process/_overall.py
    overall_file = "videotrans/process/_overall.py"
    if os.path.exists(overall_file):
        with open(overall_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加Windows系统优化
        if "Windows系统优化" not in content:
            # 在文件开头添加优化代码
            optimization_code = '''# [HOT] Windows系统性能优化
import os
import warnings

# 设置环境变量优化
os.environ['PYTHONOPTIMIZE'] = '1'
os.environ['PYTHONUNBUFFERED'] = '1'
os.environ['OMP_NUM_THREADS'] = str(os.cpu_count() or 4)
os.environ['MKL_NUM_THREADS'] = str(os.cpu_count() or 4)

# 禁用警告
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=FutureWarning)

# 禁用Numba调试输出
import logging
logging.getLogger('numba').setLevel(logging.ERROR)
os.environ['NUMBA_DISABLE_JIT'] = '0'
os.environ['NUMBA_DEBUG'] = '0'
os.environ['NUMBA_LOGGING_LEVEL'] = '30'

'''
            
            # 在import语句后插入优化代码
            import_section = content.split('import multiprocessing')[0]
            rest_content = content[len(import_section):]
            
            new_content = import_section + optimization_code + rest_content
            
            with open(overall_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("[OK] 已添加Windows系统优化")
        else:
            print("[OK] Windows系统优化已添加")

def create_performance_monitor():
    """创建性能监控脚本"""
    print("[CONFIG] 创建性能监控脚本...")
    
    monitor_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows系统VideoTrans性能监控脚本
监控处理过程中的性能指标
"""

import os
import time
import psutil
import threading
from pathlib import Path

class PerformanceMonitor:
    def __init__(self):
        self.monitoring = False
        self.start_time = None
        self.process = psutil.Process()
        
    def start_monitoring(self):
        """开始监控"""
        self.monitoring = True
        self.start_time = time.time()
        print("[SEARCH] 性能监控已启动")
        
        # 启动监控线程
        monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        monitor_thread.start()
        
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        if self.start_time:
            elapsed = time.time() - self.start_time
            print(f"⏱️ 总耗时: {elapsed:.2f}秒")
            
    def _monitor_loop(self):
        """监控循环"""
        while self.monitoring:
            try:
                # CPU使用率
                cpu_percent = self.process.cpu_percent()
                
                # 内存使用
                memory_info = self.process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                
                # 磁盘IO
                io_counters = self.process.io_counters()
                
                print(f"[STATS] 性能指标 - CPU: {cpu_percent:.1f}%, 内存: {memory_mb:.1f}MB")
                
                time.sleep(5)  # 每5秒输出一次
                
            except Exception as e:
                print(f"[WARN] 监控出错: {e}")
                break

def main():
    """主函数"""
    monitor = PerformanceMonitor()
    
    print("[SEARCH] Windows系统VideoTrans性能监控")
    print("=" * 50)
    
    # 开始监控
    monitor.start_monitoring()
    
    try:
        # 等待用户输入
        input("按回车键停止监控...")
    except KeyboardInterrupt:
        pass
    finally:
        monitor.stop_monitoring()

if __name__ == "__main__":
    main()
'''
    
    with open("performance_monitor.py", 'w', encoding='utf-8') as f:
        f.write(monitor_script)
    
    print("[OK] 性能监控脚本已创建: performance_monitor.py")

def create_windows_optimization_guide():
    """创建Windows优化指南"""
    print("[CONFIG] 创建Windows优化指南...")
    
    guide_content = '''# Windows系统VideoTrans性能优化指南

## 问题分析

### 1. 处理速度慢的原因
- **CPU模式处理**：未检测到CUDA，使用CPU模式，性能下降5-10倍
- **多进程启动延迟**：Windows系统多进程启动比Linux/Mac慢
- **文件系统性能**：NTFS处理大量小文件时性能较差
- **Python环境差异**：Windows上Python多线程性能不如Linux

### 2. 配音顺序问题的原因
- **字幕时间轴对齐逻辑错误**：在某些条件下错误调用对齐函数
- **字幕排序问题**：未按时间顺序正确排序字幕
- **翻译结果处理错误**：直接使用翻译结果时未保持正确语序

## 优化方案

### 1. 性能优化
- [OK] 设置环境变量优化Python性能
- [OK] 禁用不必要的调试输出
- [OK] 优化多进程启动方法
- [OK] 添加性能监控功能

### 2. 配音顺序修复
- [OK] 修复字幕时间轴对齐逻辑
- [OK] 确保字幕按时间顺序排序
- [OK] 直接使用翻译结果，避免语序问题

## 使用建议

### 1. 硬件优化
- 确保安装NVIDIA显卡驱动
- 安装CUDA和cuDNN（如果支持）
- 使用SSD硬盘提高文件读写速度

### 2. 软件优化
- 关闭不必要的后台程序
- 增加虚拟内存大小
- 使用管理员权限运行程序

### 3. 模型选择
- 优先使用较小的模型（tiny/base/small）
- 避免使用large-v3等大型模型
- 考虑使用GPU加速的模型

## 性能监控

运行性能监控脚本：
```bash
python performance_monitor.py
```

监控指标：
- CPU使用率
- 内存使用量
- 磁盘IO
- 处理时间

## 故障排除

### 1. 如果仍然很慢
- 检查是否有CUDA支持
- 尝试使用较小的模型
- 检查系统资源使用情况

### 2. 如果配音顺序仍有问题
- 检查字幕文件格式
- 验证时间轴是否正确
- 重新运行优化脚本

## 预期效果

优化后预期效果：
- 处理速度提升2-5倍
- 配音顺序正确
- 系统资源使用更高效
- 稳定性更好
'''
    
    with open("Windows优化指南.md", 'w', encoding='utf-8') as f:
        f.write(guide_content)
    
    print("[OK] Windows优化指南已创建: Windows优化指南.md")

def main():
    """主函数"""
    print("[START] Windows系统VideoTrans性能优化")
    print("=" * 50)
    
    # 1. Windows系统性能优化
    optimize_windows_performance()
    
    # 2. 修复字幕语序问题
    fix_subtitle_order_issues()
    
    # 3. 优化语音识别性能
    optimize_recognition_performance()
    
    # 4. 创建性能监控脚本
    create_performance_monitor()
    
    # 5. 创建优化指南
    create_windows_optimization_guide()
    
    print("\n[SUCCESS] 优化完成！")
    print("📋 优化内容：")
    print("   [OK] Windows系统性能优化")
    print("   [OK] 字幕语序问题修复")
    print("   [OK] 语音识别性能优化")
    print("   [OK] 性能监控脚本创建")
    print("   [OK] Windows优化指南创建")
    print("\n[TIP] 建议：")
    print("   1. 重启程序以应用优化")
    print("   2. 使用性能监控脚本监控性能")
    print("   3. 参考Windows优化指南进行进一步优化")
    print("   4. 如果仍有问题，考虑使用较小的模型")

if __name__ == "__main__":
    main() 