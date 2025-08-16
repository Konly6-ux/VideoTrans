#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理日志分析工具
分析所有处理逻辑，检查是否有重复处理或冲突的处理逻辑
"""

import os
import sys
import re
from pathlib import Path
from typing import List, Dict, Set

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

class ProcessingLogAnalyzer:
    """处理日志分析器"""
    
    def __init__(self):
        self.processing_methods = set()
        self.smart_speed_rate_calls = []
        self.duplicate_logic = []
        self.processing_flow = []
        
    def analyze_trans_create_file(self):
        """分析trans_create.py文件"""
        print("[SEARCH] 分析trans_create.py文件...")
        
        trans_create_path = Path("videotrans/task/trans_create.py")
        if not trans_create_path.exists():
            print(f"[ERROR] trans_create.py文件不存在: {trans_create_path}")
            return False
        
        with open(trans_create_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找所有方法定义
        method_pattern = r'def\s+(\w+)\s*\(self[^)]*\)\s*->\s*[^:]*:'
        methods = re.findall(method_pattern, content)
        
        print(f"📋 找到的方法: {methods}")
        
        # 查找SmartSpeedRate调用
        smart_rate_pattern = r'SmartSpeedRate\s*\([^)]*\)'
        smart_rate_calls = re.findall(smart_rate_pattern, content)
        
        print(f"[AIM] SmartSpeedRate调用次数: {len(smart_rate_calls)}")
        for i, call in enumerate(smart_rate_calls):
            print(f"  调用 {i+1}: {call[:100]}...")
        
        # 查找处理流程相关的方法
        processing_methods = [
            'prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling', 'task_done'
        ]
        
        for method in processing_methods:
            if method in methods:
                self.processing_methods.add(method)
        
        # 分析每个方法的处理逻辑
        self._analyze_method_logic(content, methods)
        
        return True
    
    def _analyze_method_logic(self, content: str, methods: List[str]):
        """分析方法中的处理逻辑"""
        print("\n[SEARCH] 分析方法处理逻辑...")
        
        # 查找可能重复的处理逻辑
        duplicate_patterns = [
            r'SmartSpeedRate\s*\(',  # SmartSpeedRate调用
            r'runffmpeg\s*\(',       # FFmpeg调用
            r'video_autorate',       # 视频自动调速
            r'voice_autorate',       # 音频自动调速
            r'append_video',         # 视频延长
            r'background_audio',     # 背景音频处理
        ]
        
        for pattern in duplicate_patterns:
            matches = re.findall(pattern, content)
            if len(matches) > 1:
                print(f"[WARN] 发现重复逻辑: {pattern} - {len(matches)}次")
                self.duplicate_logic.append(pattern)
        
        # 分析处理流程
        flow_methods = ['prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling']
        for method in flow_methods:
            if method in methods:
                method_start = content.find(f'def {method}(')
                if method_start != -1:
                    # 查找方法中的关键处理逻辑
                    method_content = self._extract_method_content(content, method_start)
                    self._analyze_method_content(method, method_content)
    
    def _extract_method_content(self, content: str, start_pos: int) -> str:
        """提取方法内容"""
        # 简单的提取方法，查找下一个def或文件结尾
        next_def = content.find('def ', start_pos + 1)
        if next_def != -1:
            return content[start_pos:next_def]
        else:
            return content[start_pos:]
    
    def _analyze_method_content(self, method_name: str, content: str):
        """分析方法内容"""
        print(f"\n📋 分析 {method_name} 方法:")
        
        # 查找关键处理逻辑
        key_patterns = {
            'SmartSpeedRate': r'SmartSpeedRate\s*\(',
            'FFmpeg': r'runffmpeg\s*\(',
            '视频处理': r'video_autorate|novoice_mp4',
            '音频处理': r'voice_autorate|target_wav',
            '字幕处理': r'source_sub|target_sub',
            '背景音频': r'background_audio|instrument',
        }
        
        for pattern_name, pattern in key_patterns.items():
            matches = re.findall(pattern, content)
            if matches:
                print(f"  [OK] {pattern_name}: {len(matches)}次")
    
    def analyze_processing_flow(self):
        """分析处理流程"""
        print("\n[REFRESH] 分析处理流程...")
        
        # 标准处理流程
        standard_flow = [
            'prepare',      # 预处理
            'recogn',       # 语音识别
            'trans',        # 翻译
            'dubbing',      # 配音
            'align',        # 对齐
            'assembling',   # 合成
            'task_done'     # 收尾
        ]
        
        print("📋 标准处理流程:")
        for i, step in enumerate(standard_flow):
            status = "[OK]" if step in self.processing_methods else "[ERROR]"
            print(f"  {i+1}. {step} {status}")
        
        # 检查流程顺序
        print("\n[SEARCH] 检查流程顺序...")
        for i in range(len(standard_flow) - 1):
            current = standard_flow[i]
            next_step = standard_flow[i + 1]
            if current in self.processing_methods and next_step in self.processing_methods:
                print(f"  [OK] {current} -> {next_step}")
            else:
                print(f"  [WARN] {current} -> {next_step} (可能缺失)")
    
    def analyze_smart_speed_rate_integration(self):
        """分析SmartSpeedRate集成"""
        print("\n[AIM] 分析SmartSpeedRate集成...")
        
        # 检查SmartSpeedRate的调用位置
        trans_create_path = Path("videotrans/task/trans_create.py")
        with open(trans_create_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 查找SmartSpeedRate调用
        smart_rate_calls = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if 'SmartSpeedRate(' in line:
                # 查找方法名
                method_name = self._find_method_name(lines, i)
                smart_rate_calls.append({
                    'line': i + 1,
                    'method': method_name,
                    'content': line.strip()
                })
        
        print(f"[STATS] SmartSpeedRate调用详情:")
        for call in smart_rate_calls:
            print(f"  行 {call['line']}: {call['method']} - {call['content'][:80]}...")
        
        # 检查是否在正确的位置调用
        correct_methods = ['align']
        for call in smart_rate_calls:
            if call['method'] in correct_methods:
                print(f"  [OK] 正确位置: {call['method']}")
            else:
                print(f"  [WARN] 可能错误位置: {call['method']}")
    
    def _find_method_name(self, lines: List[str], line_index: int) -> str:
        """查找方法名"""
        for i in range(line_index, -1, -1):
            line = lines[i]
            if line.strip().startswith('def '):
                match = re.search(r'def\s+(\w+)', line)
                if match:
                    return match.group(1)
        return "unknown"
    
    def analyze_configuration_consistency(self):
        """分析配置一致性"""
        print("\n⚙️ 分析配置一致性...")
        
        # 检查配置参数
        config_params = [
            'voice_autorate',
            'video_autorate', 
            'source_sub',
            'target_sub',
            'novoice_mp4',
            'cache_folder',
            'background_music',
            'instrument'
        ]
        
        trans_create_path = Path("videotrans/task/trans_create.py")
        with open(trans_create_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("📋 配置参数使用情况:")
        for param in config_params:
            count = content.count(param)
            if count > 0:
                print(f"  [OK] {param}: {count}次使用")
            else:
                print(f"  [WARN] {param}: 未使用")
    
    def generate_report(self):
        """生成分析报告"""
        print("\n" + "=" * 80)
        print("[STATS] 处理日志分析报告")
        print("=" * 80)
        
        print(f"\n[AIM] SmartSpeedRate集成状态:")
        if len(self.smart_speed_rate_calls) == 1:
            print("  [OK] 集成正确 - 只有一次调用")
        else:
            print(f"  [WARN] 集成问题 - {len(self.smart_speed_rate_calls)}次调用")
        
        print(f"\n[REFRESH] 处理流程状态:")
        expected_methods = {'prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling', 'task_done'}
        missing_methods = expected_methods - self.processing_methods
        if missing_methods:
            print(f"  [WARN] 缺失方法: {missing_methods}")
        else:
            print("  [OK] 处理流程完整")
        
        print(f"\n🛡️ 重复逻辑检查:")
        if self.duplicate_logic:
            print(f"  [WARN] 发现重复逻辑: {self.duplicate_logic}")
        else:
            print("  [OK] 无重复逻辑")
        
        print(f"\n📋 处理流程:")
        flow = ['prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling', 'task_done']
        for step in flow:
            status = "[OK]" if step in self.processing_methods else "[ERROR]"
            print(f"  {step}: {status}")
        
        print("\n[AIM] 建议:")
        if len(self.smart_speed_rate_calls) > 1:
            print("  - 检查是否有重复的SmartSpeedRate调用")
        if missing_methods:
            print(f"  - 补充缺失的处理方法: {missing_methods}")
        if self.duplicate_logic:
            print(f"  - 优化重复的处理逻辑: {self.duplicate_logic}")
        
        print("  - 确保处理流程按正确顺序执行")
        print("  - 验证配置参数的一致性")

def main():
    """主函数"""
    print("[START] 开始处理日志分析")
    print("=" * 80)
    
    analyzer = ProcessingLogAnalyzer()
    
    # 分析trans_create.py文件
    if not analyzer.analyze_trans_create_file():
        print("[ERROR] 文件分析失败")
        return False
    
    # 分析处理流程
    analyzer.analyze_processing_flow()
    
    # 分析SmartSpeedRate集成
    analyzer.analyze_smart_speed_rate_integration()
    
    # 分析配置一致性
    analyzer.analyze_configuration_consistency()
    
    # 生成报告
    analyzer.generate_report()
    
    print("\n[OK] 处理日志分析完成")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 