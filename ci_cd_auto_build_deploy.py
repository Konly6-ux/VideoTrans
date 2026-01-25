#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CI/CD 自动构建部署系统
自动检测 Edge TTS 更新 -> 自动打包 -> 自动分发给用户

使用场景：
1. 定时任务（每天检查一次）
2. 手动触发
3. Webhook 触发（GitHub Actions / GitLab CI）
"""

import os
import sys
import json
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Tuple, Optional, Dict

class CICDAutoBuildDeploy:
    """CI/CD 自动构建部署系统"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        self.build_log_file = self.project_root / "ci_cd_build_log.json"
        self.build_history = self._load_build_history()
        
    def _load_build_history(self) -> dict:
        """加载构建历史"""
        if self.build_log_file.exists():
            try:
                with open(self.build_log_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        
        return {
            "builds": [],
            "last_edge_tts_version": None,
            "last_build_time": None
        }
    
    def _save_build_history(self):
        """保存构建历史"""
        try:
            with open(self.build_log_file, 'w', encoding='utf-8') as f:
                json.dump(self.build_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[WARN] 保存构建历史失败: {e}")
    
    def get_edge_tts_latest_version(self) -> Optional[str]:
        """获取 Edge TTS 最新版本"""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "index", "versions", "edge-tts"],
                capture_output=True, text=True, timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode == 0:
                import re
                for line in result.stdout.split('\n'):
                    if line.startswith("edge-tts"):
                        match = re.search(r'\(([0-9.]+)\)', line)
                        if match:
                            return match.group(1)
        except Exception as e:
            print(f"[ERROR] 获取最新版本失败: {e}")
        
        return None
    
    def test_edge_tts_version(self, version: str) -> bool:
        """测试指定版本是否可用"""
        try:
            print(f"[TEST] 测试 Edge TTS {version}...")
            
            # 临时安装测试
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", f"edge-tts=={version}",
                 "-i", "https://pypi.tuna.tsinghua.edu.cn/simple", "--quiet"],
                capture_output=True, text=True, timeout=120,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode != 0:
                return False
            
            # 运行测试脚本
            test_script = self.project_root / "test_edge_tts_now.py"
            if test_script.exists():
                result = subprocess.run(
                    [sys.executable, str(test_script)],
                    capture_output=True, text=True, timeout=60,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                return result.returncode == 0 and "SUCCESS" in result.stdout
            
            return True
        
        except Exception as e:
            print(f"[ERROR] 测试失败: {e}")
            return False
    
    def should_build(self) -> Tuple[bool, str]:
        """判断是否需要构建"""
        latest_version = self.get_edge_tts_latest_version()
        
        if not latest_version:
            return False, "无法获取最新版本"
        
        last_version = self.build_history.get("last_edge_tts_version")
        
        if last_version == latest_version:
            return False, f"版本未变化 ({latest_version})"
        
        # 测试新版本是否可用
        if not self.test_edge_tts_version(latest_version):
            return False, f"新版本 {latest_version} 测试失败"
        
        return True, f"检测到新版本 {latest_version}"
    
    def update_requirements(self, version: str) -> bool:
        """更新 requirements.txt"""
        try:
            req_file = self.project_root / "requirements.txt"
            
            if not req_file.exists():
                return False
            
            with open(req_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 替换 edge-tts 版本
            import re
            new_content = re.sub(
                r'edge-tts==[\d.]+',
                f'edge-tts=={version}',
                content
            )
            
            with open(req_file, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"[OK] requirements.txt 已更新到 {version}")
            return True
        
        except Exception as e:
            print(f"[ERROR] 更新 requirements.txt 失败: {e}")
            return False
    
    def run_build(self) -> Tuple[bool, str]:
        """执行构建"""
        try:
            print("[BUILD] 开始构建...")
            
            build_script = self.project_root / "完全自动构建脚本.py"
            
            if not build_script.exists():
                return False, "构建脚本不存在"
            
            result = subprocess.run(
                [sys.executable, str(build_script)],
                capture_output=True, text=True, timeout=3600,  # 1小时超时
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode == 0:
                print("[OK] 构建成功")
                return True, "构建成功"
            else:
                print(f"[ERROR] 构建失败: {result.stderr}")
                return False, f"构建失败: {result.stderr}"
        
        except Exception as e:
            print(f"[ERROR] 构建异常: {e}")
            return False, f"构建异常: {str(e)}"
    
    def create_release_package(self, version: str) -> Optional[Path]:
        """创建发布包"""
        try:
            print("[PACKAGE] 创建发布包...")
            
            if not self.dist_dir.exists():
                return None
            
            # 创建发布目录
            release_dir = self.project_root / "releases"
            release_dir.mkdir(exist_ok=True)
            
            # 创建版本目录
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            version_dir = release_dir / f"v{version}_{timestamp}"
            version_dir.mkdir(exist_ok=True)
            
            # 复制 dist 目录内容
            for item in self.dist_dir.iterdir():
                if item.is_file():
                    shutil.copy2(item, version_dir / item.name)
                elif item.is_dir():
                    shutil.copytree(item, version_dir / item.name, dirs_exist_ok=True)
            
            # 创建版本信息文件
            version_info = {
                "edge_tts_version": version,
                "build_time": datetime.now().isoformat(),
                "build_type": "auto_ci_cd"
            }
            
            with open(version_dir / "version_info.json", 'w', encoding='utf-8') as f:
                json.dump(version_info, f, indent=2, ensure_ascii=False)
            
            # 创建 ZIP 包
            zip_file = release_dir / f"VideoTrans_v{version}_{timestamp}.zip"
            shutil.make_archive(
                str(zip_file.with_suffix('')),
                'zip',
                version_dir
            )
            
            print(f"[OK] 发布包已创建: {zip_file}")
            return zip_file
        
        except Exception as e:
            print(f"[ERROR] 创建发布包失败: {e}")
            return None
    
    def deploy_to_server(self, package_path: Path) -> Tuple[bool, str]:
        """部署到服务器（可选）"""
        # TODO: 实现部署逻辑
        # 可以使用 FTP、SFTP、云存储等方式
        
        print("[DEPLOY] 部署功能待实现")
        print(f"[INFO] 发布包路径: {package_path}")
        
        # 示例：上传到云存储
        # try:
        #     import boto3  # AWS S3
        #     s3 = boto3.client('s3')
        #     s3.upload_file(str(package_path), 'your-bucket', package_path.name)
        #     return True, "部署成功"
        # except Exception as e:
        #     return False, f"部署失败: {e}"
        
        return True, "部署功能待实现"
    
    def notify_users(self, version: str, download_url: Optional[str] = None):
        """通知用户（可选）"""
        # TODO: 实现通知逻辑
        # 可以使用邮件、短信、Webhook等方式
        
        print("[NOTIFY] 通知功能待实现")
        print(f"[INFO] 新版本: {version}")
        if download_url:
            print(f"[INFO] 下载地址: {download_url}")
        
        # 示例：发送邮件通知
        # try:
        #     import smtplib
        #     from email.mime.text import MIMEText
        #     
        #     msg = MIMEText(f"新版本 {version} 已发布\n下载地址: {download_url}")
        #     msg['Subject'] = f'VideoTrans 新版本 {version} 发布'
        #     msg['From'] = 'your-email@example.com'
        #     msg['To'] = 'users@example.com'
        #     
        #     with smtplib.SMTP('smtp.example.com') as server:
        #         server.send_message(msg)
        # except Exception as e:
        #     print(f"[ERROR] 发送通知失败: {e}")
    
    def run_full_pipeline(self) -> Tuple[bool, str]:
        """运行完整的 CI/CD 流程"""
        print("=" * 60)
        print("CI/CD 自动构建部署系统")
        print("=" * 60)
        print()
        
        # 1. 检查是否需要构建
        print("[1/6] 检查是否需要构建...")
        should_build, reason = self.should_build()
        
        if not should_build:
            print(f"[SKIP] {reason}")
            return False, reason
        
        print(f"[OK] {reason}")
        latest_version = self.get_edge_tts_latest_version()
        print()
        
        # 2. 更新 requirements.txt
        print("[2/6] 更新 requirements.txt...")
        if not self.update_requirements(latest_version):
            return False, "更新 requirements.txt 失败"
        print()
        
        # 3. 执行构建
        print("[3/6] 执行构建...")
        build_success, build_message = self.run_build()
        
        if not build_success:
            return False, build_message
        print()
        
        # 4. 创建发布包
        print("[4/6] 创建发布包...")
        package_path = self.create_release_package(latest_version)
        
        if not package_path:
            return False, "创建发布包失败"
        print()
        
        # 5. 部署到服务器（可选）
        print("[5/6] 部署到服务器...")
        deploy_success, deploy_message = self.deploy_to_server(package_path)
        print(f"[INFO] {deploy_message}")
        print()
        
        # 6. 通知用户（可选）
        print("[6/6] 通知用户...")
        self.notify_users(latest_version, str(package_path))
        print()
        
        # 更新构建历史
        self.build_history["last_edge_tts_version"] = latest_version
        self.build_history["last_build_time"] = datetime.now().isoformat()
        self.build_history["builds"].append({
            "version": latest_version,
            "build_time": datetime.now().isoformat(),
            "package_path": str(package_path),
            "success": True
        })
        self._save_build_history()
        
        print("=" * 60)
        print(f"✅ CI/CD 流程完成")
        print(f"   版本: {latest_version}")
        print(f"   发布包: {package_path}")
        print("=" * 60)
        
        return True, f"构建成功: {latest_version}"


def main():
    """主函数"""
    ci_cd = CICDAutoBuildDeploy()
    success, message = ci_cd.run_full_pipeline()
    
    if success:
        print()
        print("🎉 自动构建部署成功！")
        sys.exit(0)
    else:
        print()
        print(f"❌ 自动构建部署失败: {message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
