#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本管理工具
用于管理软件版本信息，支持动态更新版本号和变更日志
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class VersionManager:
    """版本管理器"""
    
    def __init__(self, version_file_path: Optional[str] = None):
        """
        初始化版本管理器
        
        Args:
            version_file_path: 版本文件路径，默认为当前目录下的version.json
        """
        if version_file_path:
            self.version_file = Path(version_file_path)
        else:
            self.version_file = Path(__file__).parent / 'version.json'
        
        self.version_data = self._load_version_data()
    
    def _load_version_data(self) -> Dict:
        """加载版本数据"""
        try:
            if self.version_file.exists():
                with open(self.version_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # 创建默认版本数据
                return self._create_default_version_data()
        except Exception as e:
            print(f"加载版本数据失败: {e}")
            return self._create_default_version_data()
    
    def _create_default_version_data(self) -> Dict:
        """创建默认版本数据"""
        return {
            "version": "1.0",
            "build_date": datetime.now().strftime("%Y-%m-%d"),
            "description": "VideoTrans Mimi定制版",
            "update_url": "https://myklbwnb.icu:8080",
            "changelog": [
                {
                    "version": "1.0",
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "changes": [
                        "初始版本发布"
                    ]
                }
            ]
        }
    
    def _save_version_data(self) -> bool:
        """保存版本数据"""
        try:
            with open(self.version_file, 'w', encoding='utf-8') as f:
                json.dump(self.version_data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存版本数据失败: {e}")
            return False
    
    def get_current_version(self) -> str:
        """获取当前版本号"""
        return self.version_data.get('version', '1.0')
    
    def get_build_date(self) -> str:
        """获取构建日期"""
        return self.version_data.get('build_date', datetime.now().strftime("%Y-%m-%d"))
    
    def get_description(self) -> str:
        """获取软件描述"""
        return self.version_data.get('description', 'VideoTrans')
    
    def get_update_url(self) -> str:
        """获取更新服务器URL"""
        return self.version_data.get('update_url', 'https://myklbwnb.icu:8080')
    
    def get_changelog(self) -> List[Dict]:
        """获取变更日志"""
        return self.version_data.get('changelog', [])
    
    def update_version(self, new_version: str, changes: List[str] = None) -> bool:
        """
        更新版本号
        
        Args:
            new_version: 新版本号
            changes: 变更内容列表
            
        Returns:
            bool: 更新是否成功
        """
        try:
            # 更新版本号和构建日期
            self.version_data['version'] = new_version
            self.version_data['build_date'] = datetime.now().strftime("%Y-%m-%d")
            
            # 添加变更日志
            if changes:
                changelog_entry = {
                    "version": new_version,
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "changes": changes
                }
                
                # 将新的变更日志添加到列表开头
                if 'changelog' not in self.version_data:
                    self.version_data['changelog'] = []
                
                self.version_data['changelog'].insert(0, changelog_entry)
            
            # 保存到文件
            return self._save_version_data()
            
        except Exception as e:
            print(f"更新版本失败: {e}")
            return False
    
    def set_update_url(self, url: str) -> bool:
        """
        设置更新服务器URL
        
        Args:
            url: 更新服务器URL
            
        Returns:
            bool: 设置是否成功
        """
        try:
            self.version_data['update_url'] = url
            return self._save_version_data()
        except Exception as e:
            print(f"设置更新URL失败: {e}")
            return False
    
    def set_description(self, description: str) -> bool:
        """
        设置软件描述
        
        Args:
            description: 软件描述
            
        Returns:
            bool: 设置是否成功
        """
        try:
            self.version_data['description'] = description
            return self._save_version_data()
        except Exception as e:
            print(f"设置软件描述失败: {e}")
            return False
    
    def get_version_info(self) -> Dict:
        """获取完整的版本信息"""
        return {
            'version': self.get_current_version(),
            'build_date': self.get_build_date(),
            'description': self.get_description(),
            'update_url': self.get_update_url(),
            'changelog': self.get_changelog()
        }
    
    def compare_versions(self, version1: str, version2: str) -> int:
        """
        比较两个版本号
        
        Args:
            version1: 版本号1
            version2: 版本号2
            
        Returns:
            int: -1 表示 version1 < version2
                  0 表示 version1 == version2
                  1 表示 version1 > version2
        """
        try:
            # 简单的版本号比较（支持 x.y.z 格式）
            v1_parts = [int(x) for x in version1.split('.')]
            v2_parts = [int(x) for x in version2.split('.')]
            
            # 补齐长度
            max_len = max(len(v1_parts), len(v2_parts))
            v1_parts.extend([0] * (max_len - len(v1_parts)))
            v2_parts.extend([0] * (max_len - len(v2_parts)))
            
            for i in range(max_len):
                if v1_parts[i] < v2_parts[i]:
                    return -1
                elif v1_parts[i] > v2_parts[i]:
                    return 1
            
            return 0
            
        except Exception as e:
            print(f"版本号比较失败: {e}")
            # 如果比较失败，使用字符串比较
            if version1 < version2:
                return -1
            elif version1 > version2:
                return 1
            else:
                return 0
    
    def is_newer_version(self, new_version: str) -> bool:
        """
        检查是否为更新的版本
        
        Args:
            new_version: 要检查的版本号
            
        Returns:
            bool: 是否为更新的版本
        """
        current_version = self.get_current_version()
        return self.compare_versions(new_version, current_version) > 0


def main():
    """命令行工具主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='版本管理工具')
    parser.add_argument('--version', '-v', help='设置版本号')
    parser.add_argument('--changes', '-c', nargs='+', help='变更内容列表')
    parser.add_argument('--url', '-u', help='设置更新服务器URL')
    parser.add_argument('--description', '-d', help='设置软件描述')
    parser.add_argument('--show', '-s', action='store_true', help='显示当前版本信息')
    parser.add_argument('--file', '-f', help='指定版本文件路径')
    
    args = parser.parse_args()
    
    # 创建版本管理器
    vm = VersionManager(args.file)
    
    if args.show:
        # 显示版本信息
        info = vm.get_version_info()
        print(f"当前版本: {info['version']}")
        print(f"构建日期: {info['build_date']}")
        print(f"软件描述: {info['description']}")
        print(f"更新URL: {info['update_url']}")
        print("\n变更日志:")
        for entry in info['changelog']:
            print(f"  版本 {entry['version']} ({entry['date']}):")
            for change in entry['changes']:
                print(f"    - {change}")
        return
    
    # 更新版本
    if args.version:
        success = vm.update_version(args.version, args.changes or [])
        if success:
            print(f"版本已更新为: {args.version}")
        else:
            print("版本更新失败")
            sys.exit(1)
    
    # 设置更新URL
    if args.url:
        success = vm.set_update_url(args.url)
        if success:
            print(f"更新URL已设置为: {args.url}")
        else:
            print("设置更新URL失败")
            sys.exit(1)
    
    # 设置软件描述
    if args.description:
        success = vm.set_description(args.description)
        if success:
            print(f"软件描述已设置为: {args.description}")
        else:
            print("设置软件描述失败")
            sys.exit(1)


if __name__ == '__main__':
    main()