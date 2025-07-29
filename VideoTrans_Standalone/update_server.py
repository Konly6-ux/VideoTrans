#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 更新服务器
用于托管安装包文件和提供下载服务
"""

import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_file, abort
from werkzeug.utils import secure_filename
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('update_server.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB 最大文件大小

# 配置
UPLOAD_FOLDER = Path('updates')  # 更新包存储目录
UPLOAD_FOLDER.mkdir(exist_ok=True)

VERSION_FILE = 'version_config.json'  # 版本配置文件
ADMIN_TOKEN = '42068654891'  # 管理员令牌

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'.exe', '.msi', '.zip'}

def load_version_config():
    """加载版本配置"""
    if os.path.exists(VERSION_FILE):
        try:
            with open(VERSION_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    
    # 默认配置
    return {
        'current_version': '1.0',
        'latest_version': '1.1',
        'download_url': '',
        'update_description': '新版本更新内容：\n- 修复已知问题\n- 优化用户体验\n- 新增功能模块',
        'is_force_update': False,
        'file_hash': '',
        'file_size': 0,
        'release_date': datetime.now().isoformat()
    }

def save_version_config(config):
    """保存版本配置"""
    try:
        with open(VERSION_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logging.error(f"保存版本配置失败: {e}")
        return False

def calculate_file_hash(file_path):
    """计算文件哈希值"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except:
        return None

def check_admin_token():
    """检查管理员令牌"""
    token = request.headers.get('Authorization')
    if not token:
        token = request.args.get('admin_token')
    if not token:
        token = request.json.get('admin_token') if request.is_json else None
    
    return token == ADMIN_TOKEN

@app.route('/api/v1/update/check', methods=['GET'])
def check_update():
    """检查软件更新"""
    try:
        current_version = request.args.get('version', '1.0')
        config = load_version_config()
        
        # 记录检查请求
        client_ip = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        logging.info(f"更新检查请求 - IP: {client_ip}, 版本: {current_version}, UA: {user_agent}")
        
        # 版本比较（简单字符串比较，实际项目中应使用语义化版本）
        if config['latest_version'] > current_version:
            # 构建下载URL
            if config['download_url']:
                download_url = config['download_url']
            else:
                # 如果没有配置外部URL，使用本地下载接口
                download_url = f"http://{request.host}/api/v1/update/download/{config['latest_version']}"
            
            return jsonify({
                'has_update': True,
                'latest_version': config['latest_version'],
                'current_version': current_version,
                'download_url': download_url,
                'update_description': config['update_description'],
                'is_force_update': config['is_force_update'],
                'file_hash': config.get('file_hash', ''),
                'file_size': config.get('file_size', 0),
                'release_date': config.get('release_date', '')
            })
        else:
            return jsonify({
                'has_update': False,
                'message': '当前已是最新版本',
                'current_version': current_version,
                'latest_version': config['latest_version']
            })
            
    except Exception as e:
        logging.error(f"检查更新时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.route('/api/v1/update/download/<version>', methods=['GET'])
def download_update(version):
    """下载更新包"""
    try:
        # 查找对应版本的文件
        update_file = None
        for ext in ALLOWED_EXTENSIONS:
            file_path = UPLOAD_FOLDER / f"VideoTrans_v{version}{ext}"
            if file_path.exists():
                update_file = file_path
                break
        
        if not update_file:
            logging.warning(f"请求的版本文件不存在: {version}")
            abort(404)
        
        # 记录下载请求
        client_ip = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        logging.info(f"下载请求 - IP: {client_ip}, 版本: {version}, 文件: {update_file.name}, UA: {user_agent}")
        
        # 发送文件
        return send_file(
            update_file,
            as_attachment=True,
            download_name=update_file.name,
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        logging.error(f"下载文件时发生错误: {str(e)}")
        return jsonify({'error': '下载失败'}), 500

@app.route('/api/v1/update/upload', methods=['POST'])
def upload_update():
    """上传更新包（管理员）"""
    if not check_admin_token():
        return jsonify({'error': '需要管理员权限'}), 403
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        # 检查文件扩展名
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            return jsonify({'error': f'不支持的文件类型，支持: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        # 获取版本号
        version = request.form.get('version')
        if not version:
            return jsonify({'error': '需要指定版本号'}), 400
        
        # 保存文件
        filename = f"VideoTrans_v{version}{file_ext}"
        file_path = UPLOAD_FOLDER / filename
        file.save(file_path)
        
        # 计算文件信息
        file_hash = calculate_file_hash(file_path)
        file_size = file_path.stat().st_size
        
        # 更新版本配置
        config = load_version_config()
        config.update({
            'latest_version': version,
            'file_hash': file_hash,
            'file_size': file_size,
            'release_date': datetime.now().isoformat(),
            'download_url': ''  # 使用本地下载
        })
        
        # 获取其他配置
        if 'update_description' in request.form:
            config['update_description'] = request.form['update_description']
        if 'is_force_update' in request.form:
            config['is_force_update'] = request.form.get('is_force_update').lower() == 'true'
        
        save_version_config(config)
        
        logging.info(f"管理员上传更新包: {filename}, 版本: {version}, 大小: {file_size} bytes")
        
        return jsonify({
            'success': True,
            'message': '更新包上传成功',
            'version': version,
            'filename': filename,
            'file_size': file_size,
            'file_hash': file_hash
        })
        
    except Exception as e:
        logging.error(f"上传文件时发生错误: {str(e)}")
        return jsonify({'error': '上传失败'}), 500

@app.route('/api/v1/update/config', methods=['GET', 'POST'])
def manage_config():
    """管理版本配置（管理员）"""
    if not check_admin_token():
        return jsonify({'error': '需要管理员权限'}), 403
    
    if request.method == 'GET':
        # 获取当前配置
        config = load_version_config()
        return jsonify(config)
    
    elif request.method == 'POST':
        # 更新配置
        try:
            data = request.get_json()
            config = load_version_config()
            
            # 更新配置项
            if 'latest_version' in data:
                config['latest_version'] = data['latest_version']
            if 'update_description' in data:
                config['update_description'] = data['update_description']
            if 'is_force_update' in data:
                config['is_force_update'] = data['is_force_update']
            if 'download_url' in data:
                config['download_url'] = data['download_url']
            
            save_version_config(config)
            
            logging.info(f"管理员更新版本配置: {data}")
            
            return jsonify({
                'success': True,
                'message': '配置更新成功',
                'config': config
            })
            
        except Exception as e:
            logging.error(f"更新配置时发生错误: {str(e)}")
            return jsonify({'error': '配置更新失败'}), 500

@app.route('/api/v1/update/files', methods=['GET'])
def list_files():
    """列出所有更新文件（管理员）"""
    if not check_admin_token():
        return jsonify({'error': '需要管理员权限'}), 403
    
    try:
        files = []
        for file_path in UPLOAD_FOLDER.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ALLOWED_EXTENSIONS:
                stat = file_path.stat()
                files.append({
                    'filename': file_path.name,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'hash': calculate_file_hash(file_path)
                })
        
        return jsonify({
            'files': files,
            'total': len(files)
        })
        
    except Exception as e:
        logging.error(f"列出文件时发生错误: {str(e)}")
        return jsonify({'error': '获取文件列表失败'}), 500

@app.route('/api/v1/update/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """删除更新文件（管理员）"""
    if not check_admin_token():
        return jsonify({'error': '需要管理员权限'}), 403
    
    try:
        filename = secure_filename(filename)
        file_path = UPLOAD_FOLDER / filename
        
        if not file_path.exists():
            return jsonify({'error': '文件不存在'}), 404
        
        file_path.unlink()
        
        logging.info(f"管理员删除文件: {filename}")
        
        return jsonify({
            'success': True,
            'message': '文件删除成功'
        })
        
    except Exception as e:
        logging.error(f"删除文件时发生错误: {str(e)}")
        return jsonify({'error': '删除失败'}), 500

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'message': 'VideoTrans更新服务运行正常',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/', methods=['GET'])
def index():
    """首页"""
    config = load_version_config()
    return f"""
<!DOCTYPE html>
<html>
<head>
    <title>VideoTrans 更新服务器</title>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
        .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; text-align: center; }}
        .info {{ background: #e8f4fd; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .version {{ font-size: 18px; font-weight: bold; color: #2980b9; }}
        .api-list {{ background: #f8f9fa; padding: 15px; border-radius: 5px; }}
        .api-item {{ margin: 10px 0; font-family: monospace; }}
        .status {{ color: #27ae60; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>[REFRESH] VideoTrans 更新服务器</h1>
        
        <div class="info">
            <div class="status">[OK] 服务运行正常</div>
            <div class="version">当前最新版本: {config['latest_version']}</div>
            <div>强制更新: {'是' if config['is_force_update'] else '否'}</div>
            <div>发布时间: {config.get('release_date', 'N/A')}</div>
        </div>
        
        <h3>📋 API 接口</h3>
        <div class="api-list">
            <div class="api-item">GET /api/v1/update/check?version=1.0 - 检查更新</div>
            <div class="api-item">GET /api/v1/update/download/&lt;version&gt; - 下载更新包</div>
            <div class="api-item">POST /api/v1/update/upload - 上传更新包（需要管理员权限）</div>
            <div class="api-item">GET/POST /api/v1/update/config - 管理版本配置（需要管理员权限）</div>
            <div class="api-item">GET /api/v1/update/files - 列出文件（需要管理员权限）</div>
            <div class="api-item">DELETE /api/v1/update/delete/&lt;filename&gt; - 删除文件（需要管理员权限）</div>
        </div>
        
        <h3>[NOTE] 更新说明</h3>
        <div class="info">
            <pre>{config['update_description']}</pre>
        </div>
    </div>
</body>
</html>
"""

if __name__ == '__main__':
    print("[START] VideoTrans 更新服务器启动")
    print(f"📁 更新包目录: {UPLOAD_FOLDER.absolute()}")
    print(f"📄 版本配置文件: {VERSION_FILE}")
    print(f"🔑 管理员令牌: {ADMIN_TOKEN}")
    print(f"[WEB] 服务地址: http://localhost:8080")
    print("\n[TIP] 使用说明:")
    print("1. 访问 http://localhost:8080 查看服务状态")
    print("2. 使用 POST /api/v1/update/upload 上传更新包")
    print("3. 使用 POST /api/v1/update/config 配置版本信息")
    print("4. 客户端通过 /api/v1/update/check 检查更新")
    
    app.run(host='0.0.0.0', port=8080, debug=False)