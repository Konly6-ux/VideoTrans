#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 卡密验证服务端
作者: AI Assistant
版本: 1.0
"""

from flask import Flask, request, jsonify, render_template_string
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime, timedelta
import hashlib
import secrets
import json
import logging
from functools import wraps
import os
from werkzeug.security import generate_password_hash, check_password_hash

# 应用配置
app = Flask(__name__)

# 数据库配置 - 根据部署文档配置
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:m18003918041-@rm-f8z3k8k041qa2u3mc.mysql.rds.aliyuncs.com:3306/mimi'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'MYK_42068654891_SECRET_KEY'
app.config['ADMIN_TOKEN'] = '42068654891'

# 初始化扩展
db = SQLAlchemy(app)
limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('license_server.log'),
        logging.StreamHandler()
    ]
)

# 数据库模型
class License(db.Model):
    """卡密表"""
    __tablename__ = 'licenses'
    
    id = db.Column(db.Integer, primary_key=True)
    license_key = db.Column(db.String(50), unique=True, nullable=False, index=True)
    key_type = db.Column(db.String(20), nullable=False)  # 7d, 30d, 90d, 365d
    status = db.Column(db.String(20), default='unused')  # unused, active, expired, banned
    hardware_id = db.Column(db.String(255), nullable=True)  # 硬件指纹
    activated_at = db.Column(db.DateTime, nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_check = db.Column(db.DateTime, nullable=True)
    user_info = db.Column(db.Text, nullable=True)  # JSON格式的用户信息
    
    def to_dict(self):
        return {
            'id': self.id,
            'license_key': self.license_key,
            'key_type': self.key_type,
            'status': self.status,
            'activated_at': self.activated_at.isoformat() if self.activated_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_at': self.created_at.isoformat(),
            'last_check': self.last_check.isoformat() if self.last_check else None
        }

class User(db.Model):
    """用户表"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    hardware_id = db.Column(db.String(255), unique=True, nullable=False, index=True)
    license_key = db.Column(db.String(50), db.ForeignKey('licenses.license_key'), nullable=False)
    software_version = db.Column(db.String(20), default='1.0')
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    login_count = db.Column(db.Integer, default=0)
    client_info = db.Column(db.Text, nullable=True)  # 客户端信息JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SystemConfig(db.Model):
    """系统配置表"""
    __tablename__ = 'system_config'
    
    id = db.Column(db.Integer, primary_key=True)
    config_key = db.Column(db.String(50), unique=True, nullable=False)
    config_value = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

class UpdateLog(db.Model):
    """更新日志表"""
    __tablename__ = 'update_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.String(20), nullable=False)
    download_url = db.Column(db.String(500), nullable=False)
    update_description = db.Column(db.Text, nullable=True)
    is_force_update = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

# 工具函数
def generate_license_key(key_type='30d'):
    """生成卡密"""
    prefix = 'Kun'
    random_part = secrets.token_hex(8).upper()
    return f"{prefix}-{random_part[:4]}-{random_part[4:8]}-{random_part[8:]}"

def generate_hardware_id(system_info):
    """生成硬件指纹"""
    try:
        # 从系统信息中提取关键硬件信息
        cpu_info = system_info.get('cpu', '')
        motherboard = system_info.get('motherboard', '')
        disk_serial = system_info.get('disk_serial', '')
        
        # 创建唯一硬件指纹
        hardware_string = f"{cpu_info}_{motherboard}_{disk_serial}"
        return hashlib.sha256(hardware_string.encode()).hexdigest()[:32]
    except:
        return None

def check_admin_token(f):
    """管理员权限装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization') or request.json.get('admin_token')
        if token != app.config['ADMIN_TOKEN']:
            return jsonify({'error': '管理员权限验证失败'}), 403
        return f(*args, **kwargs)
    return decorated_function

# API路由
@app.route('/')
def index():
    """首页"""
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mimi定制版 - 授权服务</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            h1 { color: #333; text-align: center; }
            .status { background: #e8f5e8; padding: 15px; border-radius: 5px; margin: 20px 0; }
            .info { background: #f0f8ff; padding: 15px; border-radius: 5px; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>[AIM] Mimi定制版授权服务</h1>
            <div class="status">
                <h3>[OK] 服务状态正常</h3>
                <p>授权验证服务已启动，当前时间：{{ current_time }}</p>
            </div>
            <div class="info">
                <h3>📋 API端点</h3>
                <ul>
                    <li><strong>POST /api/v1/license/verify</strong> - 卡密验证</li>
                    <li><strong>POST /api/v1/license/generate</strong> - 生成卡密（管理员）</li>
                    <li><strong>GET /api/v1/update/check</strong> - 检查更新</li>
                    <li><strong>GET /api/v1/stats</strong> - 系统统计（管理员）</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    ''', current_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/api/v1/license/verify', methods=['POST'])
@limiter.limit("10 per minute")
def verify_license():
    """验证卡密"""
    try:
        data = request.get_json()
        license_key = data.get('license_key', '').strip()
        hardware_info = data.get('hardware_info', {})
        software_version = data.get('software_version', '1.0')
        
        if not license_key:
            return jsonify({'error': '卡密不能为空'}), 400
        
        # 查找卡密
        license_obj = License.query.filter_by(license_key=license_key).first()
        if not license_obj:
            logging.warning(f"未找到卡密: {license_key}")
            return jsonify({'error': '卡密不存在'}), 404
        
        # 检查卡密状态
        if license_obj.status == 'banned':
            return jsonify({'error': '卡密已被禁用'}), 403
        
        if license_obj.status == 'expired':
            return jsonify({'error': '卡密已过期'}), 403
        
        # 生成硬件指纹
        hardware_id = generate_hardware_id(hardware_info)
        if not hardware_id:
            return jsonify({'error': '无法生成硬件指纹'}), 400
        
        current_time = datetime.utcnow()
        
        # 如果是首次激活
        if license_obj.status == 'unused':
            # 计算过期时间
            duration_map = {
                '7d': 7,
                '30d': 30,
                '90d': 90,
                '365d': 365
            }
            days = duration_map.get(license_obj.key_type, 30)
            expires_at = current_time + timedelta(days=days)
            
            # 激活卡密
            license_obj.status = 'active'
            license_obj.hardware_id = hardware_id
            license_obj.activated_at = current_time
            license_obj.expires_at = expires_at
            license_obj.last_check = current_time
            license_obj.user_info = json.dumps(hardware_info)
            
            # 创建用户记录
            user = User(
                hardware_id=hardware_id,
                license_key=license_key,
                software_version=software_version,
                client_info=json.dumps(hardware_info)
            )
            db.session.add(user)
            
            db.session.commit()
            
            logging.info(f"卡密激活成功: {license_key} -> {hardware_id}")
            
            return jsonify({
                'success': True,
                'message': '卡密激活成功',
                'expires_at': expires_at.isoformat(),
                'days_remaining': (expires_at - current_time).days
            })
        
        # 如果已经激活，检查硬件绑定
        elif license_obj.status == 'active':
            if license_obj.hardware_id != hardware_id:
                logging.warning(f"硬件指纹不匹配: {license_key} - 预期:{license_obj.hardware_id} 实际:{hardware_id}")
                return jsonify({'error': '此卡密已在其他设备上激活'}), 403
            
            # 检查是否过期
            if license_obj.expires_at <= current_time:
                license_obj.status = 'expired'
                db.session.commit()
                return jsonify({'error': '卡密已过期'}), 403
            
            # 更新最后检查时间
            license_obj.last_check = current_time
            
            # 更新用户登录信息
            user = User.query.filter_by(hardware_id=hardware_id).first()
            if user:
                user.last_login = current_time
                user.login_count += 1
                user.software_version = software_version
            
            db.session.commit()
            
            days_remaining = (license_obj.expires_at - current_time).days
            
            return jsonify({
                'success': True,
                'message': '验证成功',
                'expires_at': license_obj.expires_at.isoformat(),
                'days_remaining': days_remaining
            })
        
    except Exception as e:
        logging.error(f"验证卡密时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.route('/api/v1/license/generate', methods=['POST'])
@check_admin_token
def generate_licenses():
    """生成卡密（管理员）"""
    try:
        data = request.get_json()
        key_type = data.get('key_type', '30d')
        quantity = data.get('quantity', 1)
        
        if quantity > 100:
            return jsonify({'error': '单次生成数量不能超过100个'}), 400
        
        valid_types = ['7d', '30d', '90d', '365d']
        if key_type not in valid_types:
            return jsonify({'error': f'无效的卡密类型，支持: {valid_types}'}), 400
        
        generated_keys = []
        
        for _ in range(quantity):
            license_key = generate_license_key(key_type)
            
            # 确保卡密唯一
            while License.query.filter_by(license_key=license_key).first():
                license_key = generate_license_key(key_type)
            
            license_obj = License(
                license_key=license_key,
                key_type=key_type
            )
            
            db.session.add(license_obj)
            generated_keys.append(license_key)
        
        db.session.commit()
        
        logging.info(f"管理员生成卡密: {quantity}个 {key_type} 卡密")
        
        return jsonify({
            'success': True,
            'message': f'成功生成 {quantity} 个卡密',
            'licenses': generated_keys,
            'key_type': key_type
        })
        
    except Exception as e:
        logging.error(f"生成卡密时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.route('/api/v1/update/check', methods=['GET'])
def check_update():
    """检查软件更新"""
    try:
        current_version = request.args.get('version', '1.0')
        
        # 获取最新版本信息
        latest_update = UpdateLog.query.filter_by(is_active=True).order_by(UpdateLog.created_at.desc()).first()
        
        if not latest_update:
            return jsonify({
                'has_update': False,
                'message': '当前已是最新版本'
            })
        
        # 简单版本比较（实际项目中应该使用语义化版本）
        if latest_update.version > current_version:
            return jsonify({
                'has_update': True,
                'latest_version': latest_update.version,
                'download_url': latest_update.download_url,
                'update_description': latest_update.update_description,
                'is_force_update': latest_update.is_force_update
            })
        else:
            return jsonify({
                'has_update': False,
                'message': '当前已是最新版本'
            })
            
    except Exception as e:
        logging.error(f"检查更新时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.route('/api/v1/stats', methods=['GET'])
@check_admin_token
def get_stats():
    """获取系统统计信息（管理员）"""
    try:
        total_licenses = License.query.count()
        active_licenses = License.query.filter_by(status='active').count()
        expired_licenses = License.query.filter_by(status='expired').count()
        unused_licenses = License.query.filter_by(status='unused').count()
        
        total_users = User.query.count()
        active_users = User.query.filter(User.last_login >= datetime.utcnow() - timedelta(days=7)).count()
        
        return jsonify({
            'license_stats': {
                'total': total_licenses,
                'active': active_licenses,
                'expired': expired_licenses,
                'unused': unused_licenses
            },
            'user_stats': {
                'total': total_users,
                'active_last_7_days': active_users
            },
            'updated_at': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logging.error(f"获取统计信息时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.route('/api/v1/license/list', methods=['GET'])
@check_admin_token
def list_licenses():
    """获取卡密列表（管理员）"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status', '')
        
        query = License.query
        if status:
            query = query.filter_by(status=status)
        
        licenses = query.order_by(License.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'licenses': [license.to_dict() for license in licenses.items],
            'total': licenses.total,
            'pages': licenses.pages,
            'current_page': page
        })
        
    except Exception as e:
        logging.error(f"获取卡密列表时发生错误: {str(e)}")
        return jsonify({'error': '服务器内部错误'}), 500

@app.errorhandler(429)
def rate_limit_handler(e):
    return jsonify({'error': '请求过于频繁，请稍后再试'}), 429

@app.errorhandler(404)
def not_found_handler(e):
    return jsonify({'error': 'API端点不存在'}), 404

@app.errorhandler(500)
def internal_error_handler(e):
    return jsonify({'error': '服务器内部错误'}), 500

# 数据库初始化
def init_db():
    """初始化数据库"""
    with app.app_context():
        db.create_all()
        
        # 添加默认配置
        default_configs = [
            ('software_version', '1.0'),
            ('update_check_interval', '3600'),  # 秒
            ('max_devices_per_license', '1'),
        ]
        
        for key, value in default_configs:
            config = SystemConfig.query.filter_by(config_key=key).first()
            if not config:
                config = SystemConfig(config_key=key, config_value=value)
                db.session.add(config)
        
        db.session.commit()
        print("[OK] 数据库初始化完成")

if __name__ == '__main__':
    init_db()
    # 生产环境建议使用 Gunicorn 运行
    app.run(host='0.0.0.0', port=5000, debug=False) 