#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PySide6修复验证测试脚本
验证修复后的PySide6是否正常工作
"""

import sys
import os
from pathlib import Path

def test_pyside6_imports():
    """测试PySide6导入"""
    print("🔍 测试PySide6导入...")
    
    try:
        import PySide6
        print(f"✅ PySide6导入成功，版本: {PySide6.__version__}")
        print(f"   安装路径: {PySide6.__file__}")
    except ImportError as e:
        print(f"❌ PySide6导入失败: {e}")
        return False
    
    # 测试核心模块
    core_modules = [
        ("PySide6.QtCore", "QtCore"),
        ("PySide6.QtWidgets", "QtWidgets"), 
        ("PySide6.QtGui", "QtGui")
    ]
    
    for module_name, display_name in core_modules:
        try:
            module = __import__(module_name, fromlist=[''])
            print(f"✅ {display_name} 模块导入成功")
        except ImportError as e:
            print(f"❌ {display_name} 模块导入失败: {e}")
            return False
    
    return True

def test_qt_classes():
    """测试Qt类导入"""
    print("\n🔍 测试Qt类导入...")
    
    try:
        from PySide6.QtCore import QThread, Signal, QObject
        print("✅ QtCore关键类导入成功")
    except ImportError as e:
        print(f"❌ QtCore关键类导入失败: {e}")
        return False
    
    try:
        from PySide6.QtWidgets import QApplication, QWidget, QLabel
        print("✅ QtWidgets关键类导入成功")
    except ImportError as e:
        print(f"❌ QtWidgets关键类导入失败: {e}")
        return False
    
    try:
        from PySide6.QtGui import QIcon, QPixmap, QFont
        print("✅ QtGui关键类导入成功")
    except ImportError as e:
        print(f"❌ QtGui关键类导入失败: {e}")
        return False
    
    return True

def test_qt_application():
    """测试Qt应用程序创建"""
    print("\n🔍 测试Qt应用程序创建...")
    
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import QTimer
        
        # 创建应用程序实例
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        
        print("✅ QApplication创建成功")
        
        # 创建简单窗口
        from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
        from PySide6.QtCore import Qt
        
        window = QWidget()
        window.setWindowTitle("PySide6测试窗口")
        window.setGeometry(100, 100, 400, 300)
        
        layout = QVBoxLayout()
        label = QLabel("🎉 PySide6工作正常！")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 18px; color: green;")
        layout.addWidget(label)
        
        window.setLayout(layout)
        window.show()
        
        print("✅ 测试窗口创建并显示成功")
        
        # 设置定时器关闭窗口
        timer = QTimer()
        timer.timeout.connect(window.close)
        timer.timeout.connect(app.quit)
        timer.start(3000)  # 3秒后关闭
        
        print("⏰ 窗口将在3秒后自动关闭...")
        
        # 运行应用程序
        app.exec()
        
        print("✅ Qt应用程序运行测试完成")
        return True
        
    except Exception as e:
        print(f"❌ Qt应用程序测试失败: {e}")
        return False

def test_videotrans_imports():
    """测试VideoTrans相关导入"""
    print("\n🔍 测试VideoTrans相关导入...")
    
    # 测试PyTorch
    try:
        import torch
        print(f"✅ PyTorch导入成功，版本: {torch.__version__}")
        if torch.cuda.is_available():
            print(f"   CUDA可用，版本: {torch.version.cuda}")
            print(f"   GPU数量: {torch.cuda.device_count()}")
        else:
            print("   CUDA不可用，使用CPU模式")
    except ImportError as e:
        print(f"❌ PyTorch导入失败: {e}")
    
    # 测试其他核心依赖
    dependencies = [
        ("numpy", "NumPy"),
        ("cv2", "OpenCV"),
        ("PIL", "Pillow"),
        ("requests", "Requests")
    ]
    
    for module_name, display_name in dependencies:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', '未知版本')
            print(f"✅ {display_name} 导入成功，版本: {version}")
        except ImportError as e:
            print(f"❌ {display_name} 导入失败: {e}")
    
    return True

def main():
    """主测试函数"""
    print("🚀 PySide6修复验证测试开始")
    print("=" * 50)
    
    # 系统信息
    print(f"Python版本: {sys.version}")
    print(f"系统平台: {sys.platform}")
    print(f"工作目录: {os.getcwd()}")
    print("=" * 50)
    
    test_results = []
    
    # 测试1: PySide6导入
    result1 = test_pyside6_imports()
    test_results.append(("PySide6导入", result1))
    
    # 测试2: Qt类导入
    result2 = test_qt_classes()
    test_results.append(("Qt类导入", result2))
    
    # 测试3: Qt应用程序
    result3 = test_qt_application()
    test_results.append(("Qt应用程序", result3))
    
    # 测试4: VideoTrans依赖
    result4 = test_videotrans_imports()
    test_results.append(("VideoTrans依赖", result4))
    
    # 总结测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果总结")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！PySide6修复成功！")
        print("现在可以正常运行: python sp.py")
    else:
        print(f"\n⚠️ 有 {total - passed} 项测试失败")
        print("请检查失败的项目并重新修复")
    
    print("=" * 50)
    
    # 保存测试报告
    report_file = Path("pyside6_test_report.txt")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("PySide6修复验证测试报告\n")
        f.write("=" * 50 + "\n")
        f.write(f"测试时间: {os.popen('date /t').read().strip()}\n")
        f.write(f"Python版本: {sys.version}\n")
        f.write(f"系统平台: {sys.platform}\n")
        f.write("\n测试结果:\n")
        
        for test_name, result in test_results:
            status = "通过" if result else "失败"
            f.write(f"{test_name}: {status}\n")
        
        f.write(f"\n总计: {passed}/{total} 项测试通过\n")
    
    print(f"📄 测试报告已保存: {report_file}")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
