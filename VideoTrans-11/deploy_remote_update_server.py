#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 远程更新服务器部署脚本
自动将更新服务器部署到远程服务器
"""

import os
import json
import requests
import subprocess
from pathlib import Path

class RemoteUpdateServerDeployer:
    """远程更新服务器部署器"""
    
    def __init__(self):
        self.server_host = "myklbwnb.icu"
        self.server_port = 8080
        self.server_url = f"https://{self.server_host}:{self.server_port}"
        self.local_update_server_dir = Path(__file__).parent / "remote_update_server"
        
    def create_remote_server_files(self):
        """创建远程服务器文件"""
        print("[CONFIG] 创建远程更新服务器文件...")
        
        # 创建目录
        self.local_update_server_dir.mkdir(exist_ok=True)
        
        # 创建远程更新服务器代码
        server_code = '''
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 远程更新服务器
部署在生产环境的更新服务器
"""

import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_file, abort
from flask_cors import CORS
import logging

app = Flask(__name__)
CORS(app)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 配置
UPDATE_DIR = Path('/var/www/videotrans/updates')  # 更新包存储目录
VERSION_CONFIG_FILE = Path('/var/www/videotrans/version_config.json')  # 版本配置文件
ADMIN_TOKEN = os.environ.get('ADMIN_TOKEN', 'videotrans_admin_2025')  # 管理员令牌

# 确保目录存在
UPDATE_DIR.mkdir(parents=True, exist_ok=True)

def load_version_config():
    """加载版本配置"""
    try:
        if VERSION_CONFIG_FILE.exists():
            with open(VERSION_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logging.error(f"加载版本配置失败: {e}")
    
    # 默认配置
    return {
        "latest_version": "1.1",
        "is_force_update": True,
        "update_description": "新版本更新内容：\\n- 集成自动更新系统\\n- 实现强制更新逻辑\\n- 支持实时下载进度\\n- 修复已知问题\\n- 优化用户体验",
        "file_hash": "",
        "file_size": 0,
        "release_date": "2025-07-28"
    }

def save_version_config(config):
    """保存版本配置"""
    try:
        with open(VERSION_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logging.error(f"保存版本配置失败: {e}")
        return False

@app.route('/', methods=['GET'])
def index():
    """服务状态页面"""
    config = load_version_config()
    return jsonify({
        "service": "VideoTrans Update Server",
        "status": "running",
        "latest_version": config.get('latest_version'),
        "update_directory": str(UPDATE_DIR),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/v1/update/check', methods=['GET'])
def check_update():
    """检查更新"""
    current_version = request.args.get('version', '1.0')
    user_agent = request.headers.get('User-Agent', 'Unknown')
    client_ip = request.remote_addr
    
    logging.info(f"更新检查请求 - IP: {client_ip}, 版本: {current_version}, UA: {user_agent}")
    
    config = load_version_config()
    latest_version = config.get('latest_version', '1.1')
    
    # 简单的版本比较
    has_update = current_version != latest_version
    
    response_data = {
        "current_version": current_version,
        "latest_version": latest_version,
        "has_update": has_update,
        "is_force_update": config.get('is_force_update', False),
        "update_description": config.get('update_description', ''),
        "download_url": f"/api/v1/update/download/{latest_version}" if has_update else "",
        "file_hash": config.get('file_hash', ''),
        "file_size": config.get('file_size', 0),
        "release_date": config.get('release_date', '')
    }
    
    return jsonify(response_data)

@app.route('/api/v1/update/download/<version>', methods=['GET'])
def download_update(version):
    """下载更新包"""
    user_agent = request.headers.get('User-Agent', 'Unknown')
    client_ip = request.remote_addr
    
    # 查找版本对应的文件
    update_file = UPDATE_DIR / f"VideoTrans_v{version}.zip"
    
    if not update_file.exists():
        logging.warning(f"请求的版本文件不存在: {version}")
        abort(404)
    
    logging.info(f"下载请求 - IP: {client_ip}, 版本: {version}, 文件: {update_file.name}, UA: {user_agent}")
    
    try:
        return send_file(
            update_file,
            as_attachment=True,
            download_name=f"VideoTrans_Update_{version}.exe",
            mimetype='application/octet-stream'
        )
    except Exception as e:
        logging.error(f"下载文件时发生错误: {e}")
        abort(500)

@app.route('/api/v1/admin/upload', methods=['POST'])
def upload_update():
    """上传更新包（管理员功能）"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if token != ADMIN_TOKEN:
        return jsonify({"error": "未授权访问"}), 401
    
    if 'file' not in request.files:
        return jsonify({"error": "没有文件"}), 400
    
    file = request.files['file']
    version = request.form.get('version')
    
    if not version:
        return jsonify({"error": "缺少版本号"}), 400
    
    try:
        # 保存文件
        filename = f"VideoTrans_v{version}.zip"
        file_path = UPDATE_DIR / filename
        file.save(file_path)
        
        # 计算文件哈希
        file_hash = hashlib.md5(file_path.read_bytes()).hexdigest()
        file_size = file_path.stat().st_size
        
        logging.info(f"更新包上传成功: {filename}, 大小: {file_size}, 哈希: {file_hash}")
        
        return jsonify({
            "success": True,
            "filename": filename,
            "file_hash": file_hash,
            "file_size": file_size
        })
        
    except Exception as e:
        logging.error(f"上传文件失败: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/v1/admin/config', methods=['GET', 'POST'])
def manage_config():
    """管理版本配置（管理员功能）"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if token != ADMIN_TOKEN:
        return jsonify({"error": "未授权访问"}), 401
    
    if request.method == 'GET':
        config = load_version_config()
        return jsonify(config)
    
    elif request.method == 'POST':
        try:
            new_config = request.get_json()
            if save_version_config(new_config):
                logging.info(f"版本配置更新成功: {new_config}")
                return jsonify({"success": True, "message": "配置更新成功"})
            else:
                return jsonify({"error": "保存配置失败"}), 500
        except Exception as e:
            logging.error(f"更新配置失败: {e}")
            return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("[START] VideoTrans 远程更新服务器启动")
    print(f"📁 更新包目录: {UPDATE_DIR}")
    print(f"📄 版本配置文件: {VERSION_CONFIG_FILE}")
    print(f"🔑 管理员令牌: {ADMIN_TOKEN}")
    print(f"[WEB] 服务地址: https://myklbwnb.icu:8080")
    
    app.run(host='0.0.0.0', port=8080, debug=False)
'''
        
        # 保存服务器代码
        server_file = self.local_update_server_dir / "update_server.py"
        with open(server_file, 'w', encoding='utf-8') as f:
            f.write(server_code)
        
        # 创建requirements.txt
        requirements = '''
Flask==2.3.3
Flask-CORS==4.0.0
requests==2.31.0
'''
        
        requirements_file = self.local_update_server_dir / "requirements.txt"
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write(requirements)
        
        # 创建部署脚本
        deploy_script = '''
#!/bin/bash
# VideoTrans 更新服务器部署脚本

echo "[START] 开始部署VideoTrans更新服务器..."

# 创建目录
sudo mkdir -p /var/www/videotrans/updates
sudo mkdir -p /var/log/videotrans

# 复制文件
sudo cp update_server.py /var/www/videotrans/
sudo cp requirements.txt /var/www/videotrans/

# 安装依赖
cd /var/www/videotrans
sudo pip3 install -r requirements.txt

# 设置权限
sudo chown -R www-data:www-data /var/www/videotrans
sudo chmod +x /var/www/videotrans/update_server.py

# 创建systemd服务
sudo tee /etc/systemd/system/videotrans-update.service > /dev/null <<EOF
[Unit]
Description=VideoTrans Update Server
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/videotrans
Environment=ADMIN_TOKEN=videotrans_admin_2025
ExecStart=/usr/bin/python3 /var/www/videotrans/update_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable videotrans-update
sudo systemctl start videotrans-update

echo "[OK] VideoTrans更新服务器部署完成！"
echo "[WEB] 服务地址: https://myklbwnb.icu:8080"
echo "📋 查看状态: sudo systemctl status videotrans-update"
echo "[NOTE] 查看日志: sudo journalctl -u videotrans-update -f"
'''
        
        deploy_script_file = self.local_update_server_dir / "deploy.sh"
        with open(deploy_script_file, 'w', encoding='utf-8') as f:
            f.write(deploy_script)
        
        # 创建初始版本配置
        version_config = {
            "latest_version": "1.1",
            "is_force_update": True,
            "update_description": "新版本更新内容：\n- 集成自动更新系统\n- 实现强制更新逻辑\n- 支持实时下载进度\n- 修复已知问题\n- 优化用户体验",
            "file_hash": "",
            "file_size": 0,
            "release_date": "2025-07-28"
        }
        
        config_file = self.local_update_server_dir / "version_config.json"
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(version_config, f, ensure_ascii=False, indent=2)
        
        print(f"[OK] 远程服务器文件创建完成: {self.local_update_server_dir}")
        return True
    
    def create_deployment_guide(self):
        """创建部署指南"""
        guide = '''
# VideoTrans 远程更新服务器部署指南

## [START] 自动部署步骤

### 1. 准备服务器环境
确保您的服务器 (myklbwnb.icu) 已安装：
- Python 3.8+
- pip3
- systemd

### 2. 上传文件到服务器
将 `remote_update_server` 目录中的所有文件上传到服务器的临时目录：
```bash
scp -r remote_update_server/* root@myklbwnb.icu:/tmp/videotrans-deploy/
```

### 3. 在服务器上执行部署
```bash
ssh root@myklbwnb.icu
cd /tmp/videotrans-deploy
chmod +x deploy.sh
./deploy.sh
```

### 4. 配置SSL证书（可选）
如果需要HTTPS支持，请配置Nginx反向代理：
```nginx
server {
    listen 8080 ssl;
    server_name myklbwnb.icu;
    
    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 5. 验证部署
访问 https://myklbwnb.icu:8080 确认服务正常运行。

## 📋 管理命令

### 查看服务状态
```bash
sudo systemctl status videotrans-update
```

### 查看日志
```bash
sudo journalctl -u videotrans-update -f
```

### 重启服务
```bash
sudo systemctl restart videotrans-update
```

### 停止服务
```bash
sudo systemctl stop videotrans-update
```

## [CONFIG] 管理API

### 上传更新包
```bash
curl -X POST \
  -H "Authorization: Bearer videotrans_admin_2025" \
  -F "file=@VideoTrans_v1.1.zip" \
  -F "version=1.1" \
  https://myklbwnb.icu:8080/api/v1/admin/upload
```

### 更新版本配置
```bash
curl -X POST \
  -H "Authorization: Bearer videotrans_admin_2025" \
  -H "Content-Type: application/json" \
  -d '{
    "latest_version": "1.1",
    "is_force_update": true,
    "update_description": "新版本功能..."
  }' \
  https://myklbwnb.icu:8080/api/v1/admin/config
```

## [AIM] 客户端集成

客户端现在会自动连接到 `https://myklbwnb.icu:8080` 检查更新，无需手动启动本地服务器。

更新流程：
1. 程序启动时自动检查更新
2. 如果有强制更新，显示更新对话框
3. 用户点击更新后自动下载并安装
4. 安装完成后程序退出，用户重启即可使用新版本
'''
        
        guide_file = self.local_update_server_dir / "部署指南.md"
        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(guide)
        
        print(f"[OK] 部署指南创建完成: {guide_file}")
    
    def deploy(self):
        """执行部署"""
        print("[START] 开始部署VideoTrans远程更新服务器...")
        
        # 创建服务器文件
        if not self.create_remote_server_files():
            print("[ERROR] 创建服务器文件失败")
            return False
        
        # 创建部署指南
        self.create_deployment_guide()
        
        print("\n" + "="*60)
        print("[SUCCESS] 远程更新服务器部署包创建完成！")
        print("="*60)
        print(f"📁 部署文件位置: {self.local_update_server_dir}")
        print(f"[WEB] 目标服务器: {self.server_url}")
        print("\n📋 下一步操作：")
        print("1. 将 remote_update_server 目录上传到服务器")
        print("2. 在服务器上执行 deploy.sh 脚本")
        print("3. 验证服务是否正常运行")
        print("4. 客户端将自动连接到远程服务器")
        print("\n[TIP] 详细说明请查看: remote_update_server/部署指南.md")
        
        return True

if __name__ == "__main__":
    deployer = RemoteUpdateServerDeployer()
    deployer.deploy()