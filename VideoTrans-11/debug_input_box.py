#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细诊断输入框问题
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def debug_login_dialog():
    """详细诊断登录对话框"""
    print("🔍 详细诊断登录对话框输入框")
    print("=" * 60)
    
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        from PySide6.QtCore import Qt
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("✅ QApplication创建成功")
        
        # 创建登录对话框
        login_dialog = LoginDialog()
        print("✅ LoginDialog创建成功")
        
        # 获取输入框
        password_input = login_dialog.password_input
        
        print("\n📋 输入框详细信息:")
        print(f"   对象ID: {id(password_input)}")
        print(f"   对象类型: {type(password_input)}")
        print(f"   对象名称: {password_input.objectName()}")
        print(f"   窗口标题: {login_dialog.windowTitle()}")
        print(f"   对话框大小: {login_dialog.size()}")
        print(f"   对话框位置: {login_dialog.pos()}")
        
        print("\n🔧 输入框状态:")
        print(f"   是否启用: {password_input.isEnabled()}")
        print(f"   是否可见: {password_input.isVisible()}")
        print(f"   是否可编辑: {not password_input.isReadOnly()}")
        print(f"   是否接受焦点: {password_input.focusPolicy()}")
        print(f"   是否有焦点: {password_input.hasFocus()}")
        print(f"   是否在窗口中: {password_input.isWindow()}")
        print(f"   是否在对话框中: {password_input.isModal()}")
        
        print("\n📝 输入框属性:")
        print(f"   占位符文本: {password_input.placeholderText()}")
        print(f"   当前文本: '{password_input.text()}'")
        print(f"   文本长度: {len(password_input.text())}")
        print(f"   最大长度: {password_input.maxLength()}")
        print(f"   回显模式: {password_input.echoMode()}")
        print(f"   是否有清除按钮: {password_input.isClearButtonEnabled()}")
        
        print("\n🎨 输入框样式:")
        print(f"   样式表: {password_input.styleSheet()}")
        print(f"   字体: {password_input.font()}")
        print(f"   调色板: {password_input.palette()}")
        
        print("\n📍 输入框几何信息:")
        print(f"   位置: {password_input.pos()}")
        print(f"   大小: {password_input.size()}")
        print(f"   几何: {password_input.geometry()}")
        print(f"   矩形: {password_input.rect()}")
        
        print("\n🔍 父级信息:")
        parent = password_input.parent()
        if parent:
            print(f"   父级对象: {parent}")
            print(f"   父级类型: {type(parent)}")
            print(f"   父级是否可见: {parent.isVisible()}")
            print(f"   父级是否启用: {parent.isEnabled()}")
        else:
            print("   ❌ 没有父级对象")
        
        print("\n🔍 窗口信息:")
        window = password_input.window()
        if window:
            print(f"   窗口对象: {window}")
            print(f"   窗口类型: {type(window)}")
            print(f"   窗口是否可见: {window.isVisible()}")
            print(f"   窗口是否启用: {window.isEnabled()}")
            print(f"   窗口标志: {window.windowFlags()}")
        else:
            print("   ❌ 没有窗口对象")
        
        print("\n🧪 测试输入框功能:")
        
        # 测试1: 设置文本
        try:
            password_input.setText("test_input")
            text = password_input.text()
            print(f"   ✅ 设置文本测试: '{text}'")
        except Exception as e:
            print(f"   ❌ 设置文本失败: {e}")
        
        # 测试2: 设置焦点
        try:
            password_input.setFocus()
            has_focus = password_input.hasFocus()
            print(f"   ✅ 设置焦点测试: {has_focus}")
        except Exception as e:
            print(f"   ❌ 设置焦点失败: {e}")
        
        # 测试3: 选择文本
        try:
            password_input.selectAll()
            print(f"   ✅ 选择文本测试: 完成")
        except Exception as e:
            print(f"   ❌ 选择文本失败: {e}")
        
        # 测试4: 清除文本
        try:
            password_input.clear()
            text = password_input.text()
            print(f"   ✅ 清除文本测试: 长度={len(text)}")
        except Exception as e:
            print(f"   ❌ 清除文本失败: {e}")
        
        print("\n🔧 尝试修复输入框:")
        
        # 修复1: 重新设置焦点策略
        try:
            password_input.setFocusPolicy(Qt.StrongFocus)
            print(f"   ✅ 重新设置焦点策略: {password_input.focusPolicy()}")
        except Exception as e:
            print(f"   ❌ 设置焦点策略失败: {e}")
        
        # 修复2: 确保输入框启用
        try:
            password_input.setEnabled(True)
            print(f"   ✅ 确保输入框启用: {password_input.isEnabled()}")
        except Exception as e:
            print(f"   ❌ 启用输入框失败: {e}")
        
        # 修复3: 确保输入框可见
        try:
            password_input.setVisible(True)
            print(f"   ✅ 确保输入框可见: {password_input.isVisible()}")
        except Exception as e:
            print(f"   ❌ 设置输入框可见失败: {e}")
        
        # 修复4: 强制设置焦点
        try:
            password_input.setFocus()
            QApplication.processEvents()  # 处理事件
            has_focus = password_input.hasFocus()
            print(f"   ✅ 强制设置焦点: {has_focus}")
        except Exception as e:
            print(f"   ❌ 强制设置焦点失败: {e}")
        
        print("\n🎯 显示对话框进行手动测试:")
        print("💡 请尝试点击输入框并输入密码")
        print("💡 测试密码: 42068654891")
        
        # 显示对话框
        login_dialog.show()
        
        # 再次检查焦点
        QApplication.processEvents()
        has_focus = password_input.hasFocus()
        print(f"   📍 显示后焦点状态: {has_focus}")
        
        # 运行对话框
        result = login_dialog.exec()
        
        if result == LoginDialog.Accepted:
            print("✅ 登录成功！")
        else:
            print("❌ 登录取消或失败")
        
        return True
        
    except Exception as e:
        print(f"❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def debug_qt_environment():
    """诊断Qt环境"""
    print("\n🔍 诊断Qt环境")
    print("=" * 40)
    
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        
        print(f"✅ PySide6版本: {Qt.__version__}")
        print(f"✅ Qt版本: {Qt.qVersion()}")
        
        app = QApplication.instance()
        if app:
            print(f"✅ QApplication实例存在: {app}")
            print(f"✅ 应用程序名称: {app.applicationName()}")
            print(f"✅ 应用程序版本: {app.applicationVersion()}")
        else:
            print("❌ QApplication实例不存在")
        
        return True
        
    except Exception as e:
        print(f"❌ Qt环境诊断失败: {e}")
        return False

def main():
    """主诊断函数"""
    print("🎯 输入框问题详细诊断")
    print("=" * 60)
    
    # 诊断1: Qt环境
    qt_ok = debug_qt_environment()
    
    # 诊断2: 登录对话框
    dialog_ok = debug_login_dialog()
    
    # 输出诊断结果
    print("\n" + "=" * 60)
    print("📊 诊断结果:")
    print(f"   Qt环境: {'✅ 正常' if qt_ok else '❌ 异常'}")
    print(f"   登录对话框: {'✅ 正常' if dialog_ok else '❌ 异常'}")
    
    if all([qt_ok, dialog_ok]):
        print("\n🎉 诊断完成！")
        print("💡 如果输入框仍然无法使用，请检查:")
        print("   1. 系统输入法设置")
        print("   2. 键盘布局")
        print("   3. 窗口管理器设置")
    else:
        print("\n❌ 发现问题，需要修复")
    
    print("\n诊断完成！")

if __name__ == "__main__":
    main() 