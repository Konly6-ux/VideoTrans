# Mimi定制版 - 客户端集成指南

## 📋 集成概述

本指南详细说明如何将卡密验证系统集成到Mimi定制版软件中，实现商业级的授权保护。

## [AIM] 集成目标

- [OK] 在软件启动时进行卡密验证
- [OK] 实现硬件绑定保护
- [OK] 支持离线验证
- [OK] 提供友好的用户界面
- [OK] 自动检查软件更新

## 📂 文件结构

将以下文件添加到Mimi定制版项目中：

```
videotrans/
├── license/                    # 新增：授权验证模块
│   ├── __init__.py
│   ├── license_manager.py      # 卡密管理器
│   ├── license_dialog.py       # 验证对话框
│   └── update_manager.py       # 更新管理器
├── sp.py                      # 修改：主程序文件
└── requirements.txt           # 修改：添加新依赖
```

## [CONFIG] 步骤1：添加依赖包

修改 `requirements.txt`，添加以下依赖：

```txt
# 现有依赖保持不变...

# 新增：授权验证相关依赖
cryptography>=41.0.0
requests>=2.31.0
```

安装新依赖：
```bash
pip install cryptography requests
```

## [NOTE] 步骤2：创建授权验证模块

### 创建 `videotrans/license/__init__.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 授权验证模块
"""

from .license_manager import LicenseManager
from .license_dialog import show_license_dialog

__all__ = ['LicenseManager', 'show_license_dialog']
```

### 复制核心文件：

1. 将 `deployment/client/license_manager.py` 复制到 `videotrans/license/`
2. 将 `deployment/client/license_dialog.py` 复制到 `videotrans/license/`

## [DESIGN] 步骤3：修改主程序

### 在 `sp.py` 开头添加导入：

```python
# 在现有导入之后添加
try:
    from videotrans.license import show_license_dialog, LicenseManager
    LICENSE_ENABLED = True
except ImportError:
    LICENSE_ENABLED = False
    print("[WARN] 授权验证模块未安装")
```

### 在主程序启动处添加验证：

```python
def main():
    """主函数"""
    
    # 授权验证（在GUI初始化之前）
    if LICENSE_ENABLED:
        try:
            print("[SECURE] 正在进行授权验证...")
            if not verify_license():
                print("[ERROR] 授权验证失败，程序退出")
                sys.exit(1)
            print("[OK] 授权验证通过")
        except Exception as e:
            print(f"[ERROR] 授权验证异常: {e}")
            sys.exit(1)
    
    # 原有的程序初始化代码...
    app = QApplication(sys.argv)
    
    # 检查更新（可选）
    if LICENSE_ENABLED:
        check_update_background()
    
    # 创建主窗口
    window = EnhancedMainWindow()
    window.show()
    
    sys.exit(app.exec_())

def verify_license():
    """验证授权"""
    try:
        # 创建QApplication实例（用于显示对话框）
        if not QApplication.instance():
            app = QApplication(sys.argv)
        
        # 显示授权验证对话框
        return show_license_dialog(
            software_name="Mimi定制版",
            version="1.0"
        )
    except Exception as e:
        print(f"授权验证失败: {e}")
        return False

def check_update_background():
    """后台检查更新"""
    try:
        license_manager = LicenseManager()
        update_info = license_manager.check_update()
        
        if update_info.get('has_update'):
            # 这里可以显示更新提示
            print(f"[REFRESH] 发现新版本: {update_info.get('latest_version')}")
            
            if update_info.get('is_force_update'):
                # 强制更新逻辑
                show_force_update_dialog(update_info)
    except:
        pass  # 更新检查失败不影响主程序

if __name__ == "__main__":
    main()
```

## [AIM] 步骤4：集成到现有EnhancedMainWindow

在 `EnhancedMainWindow` 类中添加授权信息显示：

```python
class EnhancedMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 授权验证已通过，显示授权信息
        if LICENSE_ENABLED:
            self.init_license_info()
        
        # 原有初始化代码...
        self.init_ui()
    
    def init_license_info(self):
        """初始化授权信息显示"""
        try:
            license_manager = LicenseManager()
            cache_info = license_manager.get_cached_license_info()
            
            if cache_info:
                expires_at = cache_info.get('expires_at', '')
                days_remaining = cache_info.get('days_remaining', 0)
                
                # 在状态栏显示授权信息
                if hasattr(self, 'statusbar'):
                    license_text = f"[SECURE] 已授权 | 剩余{days_remaining}天"
                    if days_remaining <= 7:
                        license_text += " [WARN]"
                    
                    license_label = QLabel(license_text)
                    self.statusbar.addPermanentWidget(license_label)
        except:
            pass
    
    def show_license_info(self):
        """显示详细授权信息"""
        if not LICENSE_ENABLED:
            return
        
        try:
            license_manager = LicenseManager()
            cache_info = license_manager.get_cached_license_info()
            
            if cache_info:
                QMessageBox.information(
                    self,
                    "授权信息",
                    f"卡密: {cache_info.get('license_key', 'N/A')}\n"
                    f"过期时间: {cache_info.get('expires_at', 'N/A')}\n"
                    f"剩余天数: {cache_info.get('days_remaining', 0)}天"
                )
        except Exception as e:
            QMessageBox.warning(self, "错误", f"获取授权信息失败: {e}")
```

## [REFRESH] 步骤5：添加菜单选项

在主窗口菜单中添加授权相关选项：

```python
def create_menu_bar(self):
    """创建菜单栏"""
    menubar = self.menuBar()
    
    # 现有菜单...
    
    # 授权菜单
    if LICENSE_ENABLED:
        license_menu = menubar.addMenu('授权')
        
        # 查看授权信息
        license_info_action = QAction('授权信息', self)
        license_info_action.triggered.connect(self.show_license_info)
        license_menu.addAction(license_info_action)
        
        # 重新验证
        revalidate_action = QAction('重新验证', self)
        revalidate_action.triggered.connect(self.revalidate_license)
        license_menu.addAction(revalidate_action)
        
        license_menu.addSeparator()
        
        # 检查更新
        check_update_action = QAction('检查更新', self)
        check_update_action.triggered.connect(self.check_update_manual)
        license_menu.addAction(check_update_action)

def revalidate_license(self):
    """重新验证授权"""
    if not LICENSE_ENABLED:
        return
    
    try:
        if show_license_dialog(software_name="Mimi定制版", version="1.0"):
            QMessageBox.information(self, "成功", "授权验证成功！")
            # 刷新授权信息显示
            self.init_license_info()
        else:
            QMessageBox.warning(self, "失败", "授权验证失败！")
    except Exception as e:
        QMessageBox.critical(self, "错误", f"重新验证失败: {e}")

def check_update_manual(self):
    """手动检查更新"""
    if not LICENSE_ENABLED:
        return
    
    try:
        license_manager = LicenseManager()
        update_info = license_manager.check_update()
        
        if update_info.get('has_update'):
            msg = QMessageBox()
            msg.setWindowTitle("发现更新")
            msg.setText(f"发现新版本: {update_info.get('latest_version')}")
            msg.setDetailedText(update_info.get('update_description', ''))
            msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            msg.setDefaultButton(QMessageBox.Yes)
            msg.button(QMessageBox.Yes).setText("立即下载")
            msg.button(QMessageBox.No).setText("稍后提醒")
            
            if msg.exec_() == QMessageBox.Yes:
                webbrowser.open(update_info.get('download_url', ''))
        else:
            QMessageBox.information(self, "检查更新", "当前已是最新版本！")
            
    except Exception as e:
        QMessageBox.warning(self, "错误", f"检查更新失败: {e}")
```

## [MOBILE] 步骤6：测试集成

### 基本测试：

1. **启动测试**：运行程序，确保授权对话框正常显示
2. **验证测试**：输入测试卡密，确保验证流程正常
3. **离线测试**：断网后重启程序，确保离线验证正常
4. **过期测试**：使用过期卡密，确保提示正确

### 测试卡密：

```
# 30天测试卡密
Kun-TEST-0001-DEMO

# 7天测试卡密
Kun-TEST-0002-DEMO

# 90天测试卡密
Kun-TEST-0003-DEMO

# 365天测试卡密
Kun-TEST-0004-DEMO
```

## [START] 步骤7：构建发布版本

### 修改构建脚本：

如果使用PyInstaller，修改spec文件：

```python
# 在spec文件中添加
hiddenimports=[
    'cryptography',
    'videotrans.license',
    'videotrans.license.license_manager',
    'videotrans.license.license_dialog',
]

# 确保license模块被包含
datas=[
    ('videotrans/license', 'videotrans/license'),
]
```

### 打包命令：

```bash
pyinstaller --clean --noconfirm your_spec_file.spec
```

## 🛡️ 安全建议

1. **代码混淆**：使用PyArmor等工具对关键代码进行混淆
2. **文件完整性**：添加文件校验机制，防止篡改
3. **网络加密**：所有API通信使用HTTPS
4. **错误处理**：不要在错误信息中暴露敏感信息

## [CONFIG] 常见问题

### Q1: 导入模块失败
**A**: 确保已安装所有依赖包，特别是 `cryptography` 和 `requests`

### Q2: 硬件指纹变化
**A**: 虚拟机、更换硬件等会导致硬件指纹变化，需要重新验证

### Q3: 网络连接失败
**A**: 检查防火墙设置，确保可以访问服务器端口

### Q4: 数据库连接错误
**A**: 检查RDS白名单设置，确保服务器IP已添加

## 📞 技术支持

如果在集成过程中遇到问题，请提供以下信息：

1. 错误日志信息
2. 操作系统版本
3. Python版本
4. 具体的错误复现步骤

---

**注意**: 这是基础集成指南，生产环境中建议根据实际需求进行优化和定制。 