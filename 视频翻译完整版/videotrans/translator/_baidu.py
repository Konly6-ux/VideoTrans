# -*- coding: utf-8 -*-
import hashlib
import time
import json
from typing import Union, List
from PySide6.QtWidgets import QMessageBox, QInputDialog, QApplication, QLineEdit

import requests

from videotrans.configure import config
from videotrans.translator._base import BaseTrans
from videotrans.util import tools


class BaiduAccountManager:
    """百度翻译账号管理器"""
    
    def __init__(self):
        self.current_account_index = 0
        self.accounts = []
        self.failed_accounts = set()  # 记录失败的账号
        self.load_accounts()
    
    def load_accounts(self):
        """加载账号配置"""
        # 主账号
        if config.params.get('baidu_appid') and config.params.get('baidu_miyue'):
            self.accounts.append({
                'appid': config.params['baidu_appid'],
                'secret': config.params['baidu_miyue'],
                'name': '主账号'
            })
        
        # 备用账号列表
        backup_accounts = config.params.get('baidu_backup_accounts', [])
        if isinstance(backup_accounts, str):
            try:
                backup_accounts = json.loads(backup_accounts)
            except:
                backup_accounts = []
        
        for i, account in enumerate(backup_accounts):
            if account.get('appid') and account.get('secret'):
                self.accounts.append({
                    'appid': account['appid'],
                    'secret': account['secret'],
                    'name': f'备用账号{i+1}'
                })
        
        config.logger.info(f"百度翻译：加载了 {len(self.accounts)} 个账号")
    
    def get_current_account(self):
        """获取当前可用账号"""
        if not self.accounts:
            return None
        
        # 跳过已失败的账号
        attempts = 0
        while attempts < len(self.accounts):
            if self.current_account_index not in self.failed_accounts:
                return self.accounts[self.current_account_index]
            
            self.current_account_index = (self.current_account_index + 1) % len(self.accounts)
            attempts += 1
        
        # 所有账号都失败了，重置失败记录并重试
        if attempts >= len(self.accounts):
            config.logger.warning("所有百度翻译账号都失败，重置失败记录")
            self.failed_accounts.clear()
            return self.accounts[0] if self.accounts else None
        
        return None
    
    def switch_to_next_account(self, error_msg=""):
        """切换到下一个账号"""
        if not self.accounts:
            return None
        
        # 标记当前账号为失败
        current_name = self.accounts[self.current_account_index]['name']
        self.failed_accounts.add(self.current_account_index)
        config.logger.warning(f"百度翻译账号 {current_name} 失败：{error_msg}")
        
        # 切换到下一个账号
        self.current_account_index = (self.current_account_index + 1) % len(self.accounts)
        next_account = self.get_current_account()
        
        if next_account:
            config.logger.info(f"自动切换到百度翻译账号：{next_account['name']}")
            return next_account
        
        return None
    
    def add_backup_account(self, appid, secret, name=None):
        """添加备用账号"""
        if not name:
            name = f"备用账号{len(self.accounts)}"
        
        new_account = {
            'appid': appid,
            'secret': secret,
            'name': name
        }
        
        self.accounts.append(new_account)
        
        # 保存到配置
        backup_accounts = [
            {'appid': acc['appid'], 'secret': acc['secret'], 'name': acc['name']}
            for acc in self.accounts[1:]  # 跳过主账号
        ]
        config.params['baidu_backup_accounts'] = json.dumps(backup_accounts, ensure_ascii=False)
        
        config.logger.info(f"添加百度翻译备用账号：{name}")
        return True


class Baidu(BaseTrans):
    """增强的百度翻译类，支持多账号自动切换"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.aisendsrt = False
        self.account_manager = BaiduAccountManager()
        self.max_retries = 3  # 最大重试次数
        self.request_count = 0  # 请求计数

    def _item_task(self, data: Union[List[str], str]) -> str:
        """执行翻译任务"""
        # [HOT] 修复：逐条翻译，保持时间轴不变
        if isinstance(data, list) and len(data) > 1:
            # 如果是字幕列表，逐条翻译
            config.logger.info(f"[百度翻译] 检测到字幕列表，开始逐条翻译，共 {len(data)} 条")
            translated_items = []
            
            for i, item in enumerate(data):
                try:
                    config.logger.info(f"[百度翻译] 翻译字幕 {i+1}: {item[:50]}...")
                    
                    # 单独翻译每条字幕
                    single_result = self._translate_single_item(item)
                    translated_items.append(single_result)
                    
                    config.logger.info(f"[百度翻译] 字幕 {i+1} 翻译完成")
                    
                except Exception as e:
                    config.logger.error(f"[百度翻译] 字幕 {i+1} 翻译失败: {str(e)}")
                    # 翻译失败，保留原文
                    translated_items.append(item)
            
            # 返回逐条翻译的结果
            return "\n".join(translated_items)
        else:
            # 单条字幕，直接翻译
            text = data[0] if isinstance(data, list) else data
            return self._translate_single_item(text)
    
    def _translate_single_item(self, text: str) -> str:
        """翻译单条字幕"""
        if not text.strip():
            return ""
        
        # 检查账号可用性
        if not self.account_manager.accounts:
            self._show_account_config_dialog()
            if not self.account_manager.accounts:
                raise Exception("未配置有效的百度翻译账号")
        
        # 尝试翻译
        for attempt in range(self.max_retries):
            try:
                result = self._translate_with_current_account(text)
                self.request_count += 1
                return result
                
            except Exception as e:
                error_msg = str(e)
                config.logger.error(f"百度翻译单条翻译失败 (尝试 {attempt + 1}/{self.max_retries}): {error_msg}")
                
                # 检查是否是配额耗尽或账号问题
                if self._is_quota_exceeded(error_msg) or self._is_account_error(error_msg):
                    next_account = self.account_manager.switch_to_next_account(error_msg)
                    if next_account:
                        config.logger.info(f"切换到下一个账号继续翻译")
                        continue
                    else:
                        self._handle_all_accounts_failed()
                        raise Exception("所有百度翻译账号都不可用")
                
                # 其他错误，重试
                if attempt == self.max_retries - 1:
                    raise e
                
                time.sleep(1)  # 短暂等待后重试
        
        raise Exception("百度翻译单条翻译失败，已达到最大重试次数")

    def _translate_with_current_account(self, text: str) -> str:
        """使用当前账号进行翻译"""
        account = self.account_manager.get_current_account()
        if not account:
            raise Exception("没有可用的百度翻译账号")
        
        # 生成签名
        salt = int(time.time())
        strtext = f"{account['appid']}{text}{salt}{account['secret']}"
        md5 = hashlib.md5()
        md5.update(strtext.encode('utf-8'))
        sign = md5.hexdigest()
        
        # 处理目标语言代码
        tocode = self._convert_language_code(self.target_code)
        
        # 构建请求
        requrl = f"http://api.fanyi.baidu.com/api/trans/vip/translate"
        params = {
            'q': text,
            'from': 'auto',
            'to': tocode,
            'appid': account['appid'],
            'salt': salt,
            'sign': sign
        }
        
        config.logger.info(f'[百度翻译] 使用账号: {account["name"]}, 请求参数: {params}')
        
        # 发送请求
        response = requests.get(requrl, params=params, proxies={"http": "", "https": ""}, timeout=30)
        
        if response.status_code != 200:
            raise Exception(f'百度翻译 HTTP 错误: {response.status_code} {response.reason}')
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            raise Exception(f'百度翻译响应格式错误: {response.text}')
        
        config.logger.info(f'[百度翻译] 响应: {result}')
        
        # 检查API响应
        if "error_code" in result:
            error_msg = result.get('error_msg', f'错误代码: {result["error_code"]}')
            raise Exception(f'百度翻译API错误: {error_msg}')
        
        if "trans_result" not in result or not result['trans_result']:
            raise Exception('百度翻译返回空结果')
        
        # 提取翻译结果
        translated_texts = [tools.cleartext(item['dst']) for item in result['trans_result']]
        
        if not translated_texts:
            raise Exception('百度翻译结果为空')
        
        return "\n".join(translated_texts)

    def _convert_language_code(self, code: str) -> str:
        """转换语言代码为百度API格式"""
        code_map = {
            'zh-tw': 'cht',
            'zh-cn': 'zh',
            'ja': 'jp',
            'ko': 'kor',
            'th': 'th',
            'vi': 'vie',
            'ms': 'may',
            'id': 'id',
            'hi': 'hi'
        }
        return code_map.get(code.lower(), code.lower())

    def _is_quota_exceeded(self, error_msg: str) -> bool:
        """检查是否是配额耗尽错误"""
        quota_keywords = [
            'quota', 'limit', 'exceeded', '配额', '超限', '超出',
            '54003', '54004', '54005', '58000', '58001'
        ]
        return any(keyword in error_msg.lower() for keyword in quota_keywords)

    def _is_account_error(self, error_msg: str) -> bool:
        """检查是否是账号相关错误"""
        account_keywords = [
            'appid', 'invalid', 'unauthorized', '52001', '52002', '52003',
            '无效', '未授权', '账号', '密钥'
        ]
        return any(keyword in error_msg.lower() for keyword in account_keywords)

    def _show_account_config_dialog(self):
        """显示账号配置对话框"""
        try:
            from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit
            
            dialog = QDialog()
            dialog.setWindowTitle("百度翻译账号配置")
            dialog.setMinimumSize(400, 300)
            
            layout = QVBoxLayout(dialog)
            
            # 说明文字
            info_label = QLabel("当前没有可用的百度翻译账号，请配置：")
            layout.addWidget(info_label)
            
            # AppID输入
            appid_layout = QHBoxLayout()
            appid_layout.addWidget(QLabel("App ID:"))
            appid_input = QLineEdit()
            appid_layout.addWidget(appid_input)
            layout.addLayout(appid_layout)
            
            # Secret输入
            secret_layout = QHBoxLayout()
            secret_layout.addWidget(QLabel("Secret:"))
            secret_input = QLineEdit()
            secret_input.setEchoMode(QLineEdit.EchoMode.Password)
            secret_layout.addWidget(secret_input)
            layout.addLayout(secret_layout)
            
            # 按钮
            button_layout = QHBoxLayout()
            ok_button = QPushButton("确定")
            cancel_button = QPushButton("取消")
            button_layout.addWidget(ok_button)
            button_layout.addWidget(cancel_button)
            layout.addLayout(button_layout)
            
            def on_ok():
                appid = appid_input.text().strip()
                secret = secret_input.text().strip()
                if appid and secret:
                    config.params['baidu_appid'] = appid
                    config.params['baidu_miyue'] = secret
                    self.account_manager.load_accounts()
                    dialog.accept()
                else:
                    QMessageBox.warning(dialog, "警告", "请填写完整的 App ID 和 Secret")
            
            def on_cancel():
                dialog.reject()
            
            ok_button.clicked.connect(on_ok)
            cancel_button.clicked.connect(on_cancel)
            
            dialog.exec()
            
        except Exception as e:
            config.logger.error(f"显示账号配置对话框失败: {e}")

    def _handle_all_accounts_failed(self):
        """处理所有账号都失败的情况"""
        try:
            # 尝试显示对话框让用户添加新账号
            reply = QMessageBox.question(
                None,
                "百度翻译账号问题",
                "所有百度翻译账号都已达到限制或失效。\n\n是否要添加新的备用账号？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self._show_add_account_dialog()
                
        except Exception as e:
            config.logger.error(f"处理账号失败对话框时出错: {e}")

    def _show_add_account_dialog(self):
        """显示添加账号对话框"""
        try:
            appid, ok1 = QInputDialog.getText(None, "添加百度翻译账号", "请输入 App ID:")
            if ok1 and appid.strip():
                secret, ok2 = QInputDialog.getText(None, "添加百度翻译账号", "请输入 Secret:", QLineEdit.EchoMode.Password)
                if ok2 and secret.strip():
                    self.account_manager.add_backup_account(appid.strip(), secret.strip())
                    QMessageBox.information(None, "成功", "备用账号添加成功！")
                    
        except Exception as e:
            config.logger.error(f"添加账号对话框失败: {e}")

    def get_account_status(self) -> dict:
        """获取账号状态信息"""
        return {
            'total_accounts': len(self.account_manager.accounts),
            'current_account': self.account_manager.current_account_index,
            'failed_accounts': len(self.account_manager.failed_accounts),
            'request_count': self.request_count,
            'accounts': [
                {
                    'name': acc['name'],
                    'appid': acc['appid'][:8] + '***',  # 隐藏部分信息
                    'status': 'failed' if i in self.account_manager.failed_accounts else 'active'
                }
                for i, acc in enumerate(self.account_manager.accounts)
            ]
        }
