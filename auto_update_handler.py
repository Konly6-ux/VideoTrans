#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动更新处理器
处理程序更新后的版本信息同步和UI界面刷新
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Optional
from version_manager import VersionManager

class AutoUpdateHandler:
    """自动更新处理器"""
    
    def __init__(self):
        self.version_manager = VersionManager()
        self.update_info_file = Path(__file__).parent / 'update_info.json'
        self.backup_dir = Path(__file__).parent / 'backup'
    
    def check_for_update_completion(self) -> bool:
        """
        检查是否刚完成更新
        
        Returns:
            bool: 是否刚完成更新
        """
        return self.update_info_file.exists()
    
    def get_update_info(self) -> Optional[Dict]:
        """
        获取更新信息
        
        Returns:
            Dict: 更新信息，如果没有则返回None
        """
        try:
            if self.update_info_file.exists():
                with open(self.update_info_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"读取更新信息失败: {e}")
        return None
    
    def save_update_info(self, update_info: Dict) -> bool:
        """
        保存更新信息
        
        Args:
            update_info: 更新信息
            
        Returns:
            bool: 保存是否成功
        """
        try:
            with open(self.update_info_file, 'w', encoding='utf-8') as f:
                json.dump(update_info, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存更新信息失败: {e}")
            return False
    
    def process_update_completion(self) -> bool:
        """
        处理更新完成后的操作
        
        Returns:
            bool: 处理是否成功
        """
        try:
            # 获取更新信息
            update_info = self.get_update_info()
            if not update_info:
                print("未找到更新信息")
                return False
            
            print(f"[REFRESH] 处理更新完成操作...")
            print(f"[PACKAGE] 新版本: {update_info.get('new_version', 'Unknown')}")
            
            # 更新版本信息
            new_version = update_info.get('new_version')
            changes = update_info.get('changes', [])
            
            if new_version:
                success = self.version_manager.update_version(new_version, changes)
                if success:
                    print(f"[OK] 版本信息已更新为: {new_version}")
                else:
                    print("[ERROR] 版本信息更新失败")
                    return False
            
            # 清理更新临时文件
            self._cleanup_update_files()
            
            # 显示更新完成通知
            self._show_update_completion_notification(update_info)
            
            return True
            
        except Exception as e:
            print(f"处理更新完成操作失败: {e}")
            return False
    
    def _cleanup_update_files(self):
        """清理更新临时文件"""
        try:
            # 删除更新信息文件
            if self.update_info_file.exists():
                self.update_info_file.unlink()
                print("🗑️ 已清理更新信息文件")
            
            # 清理备份目录（如果存在且为空）
            if self.backup_dir.exists() and not any(self.backup_dir.iterdir()):
                self.backup_dir.rmdir()
                print("🗑️ 已清理空的备份目录")
            
            # 清理下载的更新包（如果存在）
            update_packages = list(Path(__file__).parent.glob('VideoTrans_v*.exe'))
            for package in update_packages:
                try:
                    package.unlink()
                    print(f"🗑️ 已清理更新包: {package.name}")
                except Exception as e:
                    print(f"清理更新包失败: {e}")
            
        except Exception as e:
            print(f"清理更新文件失败: {e}")
    
    def _show_update_completion_notification(self, update_info: Dict):
        """显示更新完成通知"""
        try:
            print("\n" + "="*50)
            print("[SUCCESS] 软件更新完成！")
            print("="*50)
            print(f"[PACKAGE] 新版本: {update_info.get('new_version', 'Unknown')}")
            print(f"📅 更新日期: {update_info.get('update_date', 'Unknown')}")
            
            changes = update_info.get('changes', [])
            if changes:
                print("\n[NOTE] 更新内容:")
                for i, change in enumerate(changes, 1):
                    print(f"  {i}. {change}")
            
            print("\n✨ 新功能和改进已生效，感谢您的使用！")
            print("="*50 + "\n")
            
        except Exception as e:
            print(f"显示更新完成通知失败: {e}")
    
    def prepare_for_update(self, new_version: str, changes: list = None) -> bool:
        """
        为更新做准备
        
        Args:
            new_version: 新版本号
            changes: 变更内容列表
            
        Returns:
            bool: 准备是否成功
        """
        try:
            # 创建备份目录
            self.backup_dir.mkdir(exist_ok=True)
            
            # 备份当前版本信息
            current_version = self.version_manager.get_current_version()
            backup_info = {
                'old_version': current_version,
                'backup_date': self.version_manager.get_build_date(),
                'backup_time': str(Path(__file__).stat().st_mtime)
            }
            
            backup_file = self.backup_dir / 'version_backup.json'
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_info, f, ensure_ascii=False, indent=4)
            
            # 保存更新信息
            update_info = {
                'new_version': new_version,
                'old_version': current_version,
                'changes': changes or [],
                'update_date': self.version_manager.get_build_date(),
                'prepared_time': str(Path(__file__).stat().st_mtime)
            }
            
            return self.save_update_info(update_info)
            
        except Exception as e:
            print(f"准备更新失败: {e}")
            return False
    
    def rollback_update(self) -> bool:
        """
        回滚更新
        
        Returns:
            bool: 回滚是否成功
        """
        try:
            backup_file = self.backup_dir / 'version_backup.json'
            if not backup_file.exists():
                print("未找到备份信息，无法回滚")
                return False
            
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_info = json.load(f)
            
            old_version = backup_info.get('old_version')
            if old_version:
                success = self.version_manager.update_version(
                    old_version, 
                    ["回滚到之前版本"]
                )
                if success:
                    print(f"[OK] 已回滚到版本: {old_version}")
                    # 清理更新文件
                    self._cleanup_update_files()
                    return True
            
            return False
            
        except Exception as e:
            print(f"回滚更新失败: {e}")
            return False
    
    def get_version_display_info(self) -> Dict:
        """
        获取用于UI显示的版本信息
        
        Returns:
            Dict: 版本显示信息
        """
        version_info = self.version_manager.get_version_info()
        
        # 检查是否刚完成更新
        just_updated = self.check_for_update_completion()
        
        return {
            'version': version_info['version'],
            'build_date': version_info['build_date'],
            'description': version_info['description'],
            'just_updated': just_updated,
            'display_text': f"{version_info['description']} v{version_info['version']}",
            'full_info': f"{version_info['description']} v{version_info['version']} (构建于 {version_info['build_date']})"
        }


def main():
    """命令行工具主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='自动更新处理器')
    parser.add_argument('--check', action='store_true', help='检查是否有待处理的更新')
    parser.add_argument('--process', action='store_true', help='处理更新完成操作')
    parser.add_argument('--prepare', help='准备更新（指定新版本号）')
    parser.add_argument('--changes', nargs='+', help='更新变更内容')
    parser.add_argument('--rollback', action='store_true', help='回滚更新')
    parser.add_argument('--info', action='store_true', help='显示版本显示信息')
    
    args = parser.parse_args()
    
    handler = AutoUpdateHandler()
    
    if args.check:
        has_update = handler.check_for_update_completion()
        print(f"待处理更新: {'是' if has_update else '否'}")
        if has_update:
            update_info = handler.get_update_info()
            if update_info:
                print(f"新版本: {update_info.get('new_version', 'Unknown')}")
    
    elif args.process:
        success = handler.process_update_completion()
        if success:
            print("[OK] 更新处理完成")
        else:
            print("[ERROR] 更新处理失败")
            sys.exit(1)
    
    elif args.prepare:
        success = handler.prepare_for_update(args.prepare, args.changes)
        if success:
            print(f"[OK] 已准备更新到版本: {args.prepare}")
        else:
            print("[ERROR] 准备更新失败")
            sys.exit(1)
    
    elif args.rollback:
        success = handler.rollback_update()
        if not success:
            sys.exit(1)
    
    elif args.info:
        info = handler.get_version_display_info()
        print(f"版本: {info['version']}")
        print(f"构建日期: {info['build_date']}")
        print(f"描述: {info['description']}")
        print(f"刚更新: {'是' if info['just_updated'] else '否'}")
        print(f"显示文本: {info['display_text']}")
        print(f"完整信息: {info['full_info']}")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()