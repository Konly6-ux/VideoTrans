import multiprocessing
import sys, os
import time
import argparse # 导入参数解析库
from pathlib import Path

from PySide6 import QtWidgets
from PySide6.QtCore import Qt, QTimer, QPoint, QSettings, QSize
from PySide6.QtGui import QPixmap, QIcon, QGuiApplication

from videotrans import VERSION

# 设置环境变量以优化多线程和避免冲突
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
cpu_count = os.cpu_count() or 4  # 默认4核
os.environ["OMP_NUM_THREADS"] = str(max(1, cpu_count // 2))  # 避免过度使用CPU

# CUDA相关环境变量 (Windows优化)
if sys.platform == 'win32':
    os.environ["CUDA_LAUNCH_BLOCKING"] = "1"  # 同步CUDA操作，便于调试
    os.environ["TORCH_USE_CUDA_DSA"] = "1"    # 启用CUDA设备端断言

# 解析命令行参数
parser = argparse.ArgumentParser()
parser.add_argument('--lang', type=str, help='Set the application language (e.g., en, zh)')
cli_args, unknown = parser.parse_known_args() # 使用 parse_known_args 以避免与 PySide6 参数冲突

if cli_args.lang:
    os.environ['TEST_LANG'] = cli_args.lang.lower()


def detect_local_models():
    """检测本地可用的模型并显示信息"""
    try:
        models_dir = Path("models")
        local_models = []
        model_info = []
        
        if not models_dir.exists():
            print("⚠️ models目录不存在")
            return [], []
        
        print("🔍 检测本地模型文件...")
        
        # 检查 OpenAI Whisper .pt 文件
        pt_files = {
            "tiny": "tiny.pt",
            "base": "base.pt", 
            "small": "small.pt",
            "medium": "medium.pt",
            "large-v3": "large-v3.pt"
        }
        
        for model_name, pt_file in pt_files.items():
            pt_path = models_dir / pt_file
            if pt_path.exists():
                size_mb = pt_path.stat().st_size / (1024*1024)
                local_models.append(model_name)
                model_info.append(f"   ✅ {model_name} (OpenAI格式, {size_mb:.1f} MB)")
                print(f"✅ 检测到OpenAI Whisper模型: {model_name}")
        
        # 检查 Faster-Whisper 模型目录
        faster_models = {
            "tiny": ["models--systran--faster-whisper-tiny", 
                    "models--Systran--faster-whisper-tiny",
                    "models--mobiuslabsgmbh--faster-whisper-tiny"],
            "base": ["models--Systran--faster-whisper-base",
                    "models--systran--faster-whisper-base"], 
            "small": ["models--Systran--faster-whisper-small",
                     "models--systran--faster-whisper-small"],
            "medium": ["models--Systran--faster-whisper-medium",
                      "models--systran--faster-whisper-medium"],
            "large-v3": ["models--Systran--faster-whisper-large-v3",
                        "models--systran--faster-whisper-large-v3"],
            "large-v3-turbo": ["models--mobiuslabsgmbh--faster-whisper-large-v3-turbo",
                              "models--Systran--faster-whisper-large-v3-turbo"]
        }
        
        for model_name, possible_dirs in faster_models.items():
            for dir_name in possible_dirs:
                model_dir = models_dir / dir_name
                if model_dir.exists():
                    snapshots_dir = model_dir / "snapshots"
                    if snapshots_dir.exists() and list(snapshots_dir.iterdir()):
                        if model_name not in local_models:
                            local_models.append(model_name)
                            model_info.append(f"   ✅ {model_name} (Faster-Whisper格式)")
                            print(f"✅ 检测到Faster-Whisper模型: {model_name}")
                        break
        
        if local_models:
            print(f"\n📦 本地可用模型总数: {len(local_models)}")
            for info in model_info:
                print(info)
            
            # 推荐最优模型
            if "large-v3-turbo" in local_models:
                recommended = "large-v3-turbo"
                print(f"🚀 推荐使用: {recommended} (速度最快的大模型)")
            elif "large-v3" in local_models:
                recommended = "large-v3" 
                print(f"🎯 推荐使用: {recommended} (精度最高)")
            elif "medium" in local_models:
                recommended = "medium"
                print(f"⚖️ 推荐使用: {recommended} (平衡选择)")
            else:
                recommended = local_models[0]
                print(f"✅ 推荐使用: {recommended}")
            
            print(f"💡 建议在程序中选择 'Faster-Whisper(本地)' 识别方式以使用本地模型")
        else:
            print("⚠️ 没有检测到可用的本地模型")
            
        return local_models, model_info
        
    except Exception as e:
        print(f"❌ 检测本地模型时出错: {e}")
        return [], []


def optimize_model_settings():
    """优化模型设置，确保优先使用本地模型"""
    try:
        # 设置环境变量强制使用本地模型
        os.environ['VIDEOTRANS_USE_LOCAL_MODELS'] = '1'
        
        # 检测和显示本地模型
        local_models, model_info = detect_local_models()
        
        if local_models:
            print("\n🎯 本地模型优化设置:")
            print("   - 已启用本地模型优先模式")
            print("   - 程序将优先使用已下载的模型文件")
            print("   - 建议使用 Faster-Whisper(本地) 识别方式")
            
            if "large-v3-turbo" in local_models:
                print("   - 检测到 large-v3-turbo 模型，推荐使用（速度最快）")
        
        return True
        
    except Exception as e:
        print(f"⚠️ 模型优化设置失败: {e}")
        return False


class StartWindow(QtWidgets.QWidget):
    def __init__(self):
        super(StartWindow, self).__init__()
        
        # 动态获取屏幕尺寸
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.geometry()
        self.screen_width = screen_geometry.width()
        self.screen_height = screen_geometry.height()
        
        # 动态设置启动窗口大小
        window_width = min(600, int(self.screen_width * 0.4))
        window_height = min(400, int(self.screen_height * 0.3))
        self.resize(window_width, window_height)
        
        # 设置窗口属性
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
       
        # 创建主布局
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Logo标签
        self.label = QtWidgets.QLabel(self)
        try:
            self.pixmap = QPixmap("./videotrans/styles/logo.png")
            if not self.pixmap.isNull():
                # 使用高质量缩放以提高清晰度
                scaled_pixmap = self.pixmap.scaled(
                    int(window_width * 0.9), int(window_height * 0.9),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.label.setPixmap(scaled_pixmap)
            else:
                # 如果图片加载失败，显示文字
                self.label.setText("VideoTrans")
                self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.label.setStyleSheet("""
                    QLabel {
                        background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                    stop: 0 #667eea, stop: 1 #764ba2);
                        color: white;
                        font-size: 28px;
                        font-weight: bold;
                        border-radius: 12px;
                    }
                """)
        except Exception as e:
            print(f"Logo加载失败: {e}")
            # 创建渐变背景的文字标签
            self.label.setText("VideoTrans")
            self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.label.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                                stop: 0 #667eea, stop: 1 #764ba2);
                    color: white;
                    font-size: 28px;
                    font-weight: bold;
                    border-radius: 12px;
                }
            """)
        
        self.label.setScaledContents(False)  # 改为False以保持图片质量
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.label)

        # 设置窗口图标
        try:
            # 优先尝试ICO格式
            icon_ico = QIcon("./videotrans/styles/icon.ico")
            if not icon_ico.isNull():
                self.setWindowIcon(icon_ico)
            else:
                # 如果ICO失败，尝试PNG格式
                icon_png = QIcon("./videotrans/styles/icon.png")
                if not icon_png.isNull():
                    self.setWindowIcon(icon_png)
        except Exception as e:
            print(f"图标加载失败: {e}")
        
        # 状态文字布局
        status_layout = QtWidgets.QVBoxLayout()
        status_layout.addStretch(1)
        
        text_layout = QtWidgets.QHBoxLayout()
        text_layout.addStretch(1)
        
        self.lab = QtWidgets.QLabel()
        self.lab.setStyleSheet("""
            QLabel {
                font-size: 16px;
                color: white;
                background-color: rgba(0, 0, 0, 120);
                padding: 10px 20px;
                border-radius: 20px;
                font-weight: bold;
            }
        """)
        self.lab.setText("加载中...")
        text_layout.addWidget(self.lab)
        text_layout.addStretch(1)
        
        status_layout.addLayout(text_layout)
        status_layout.addStretch(0)
        
        # 将状态布局添加到主布局
        main_layout.addLayout(status_layout)
        
        # 显示窗口并居中
        self.show()
        self.center()
        QTimer.singleShot(100, self.run)

    def run(self):
        # 创建并显示新的主窗口
        print(time.time())
        
        # 在启动前优化模型设置
        print("\n🔧 VideoTrans 本地模型优化启动器")
        print("=" * 50)
        optimize_model_settings()
        print("=" * 50)
        
        # 加载样式
        try:
            with open('./videotrans/styles/style.qss', 'r', encoding='utf-8') as f:
                app.setStyleSheet(f.read())
        except:
            pass
        
        # 初始化配置
        from videotrans.configure import config
        
        # 确保必要的队列和变量已初始化
        if not hasattr(config, 'audio_align_queue'):
            config.audio_align_queue = []
        if not hasattr(config, 'exit_soft'):
            config.exit_soft = False
        if not hasattr(config, 'current_status'):
            config.current_status = 'stop'
        
        # 初始化所有必要的队列
        if not hasattr(config, 'prepare_queue'):
            config.prepare_queue = []
        if not hasattr(config, 'regcon_queue'):
            config.regcon_queue = []
        if not hasattr(config, 'trans_queue'):
            config.trans_queue = []
        if not hasattr(config, 'dubb_queue'):
            config.dubb_queue = []
        if not hasattr(config, 'align_queue'):
            config.align_queue = []
        if not hasattr(config, 'assemb_queue'):
            config.assemb_queue = []
        
        try:
            # 使用增强版GUI界面
            from videotrans.gui.enhanced_main import EnhancedMainWindow
            
            # 获取屏幕尺寸
            screen = QGuiApplication.primaryScreen()
            screen_resolution = screen.geometry()
            self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
            
            # 创建主窗口
            w, h = int(self.screen_width * 0.85), int(self.screen_height * 0.85)
            config.MAINWIN = EnhancedMainWindow()
            config.MAINWIN.resize(w, h)
            config.MAINWIN.move(QPoint(int((self.screen_width - w) / 2), int((self.screen_height - h) / 2)))
            config.MAINWIN.show()
            
            print("✅ 增强版GUI界面启动成功")
            
        except Exception as e:
            import traceback
            from PySide6.QtWidgets import QMessageBox
            msg = traceback.format_exc()
            print(f"❌ GUI启动失败: {msg}")
            QtWidgets.QMessageBox.critical(startwin, "Error", f"界面启动失败:\n{str(e)}")

        print(time.time())
        QTimer.singleShot(500, lambda: self.close())

    def center(self):
        screen = QGuiApplication.primaryScreen()
        screen_resolution = screen.geometry()
        self.screen_width, self.screen_height = screen_resolution.width(), screen_resolution.height()
        self.move(QPoint(int((self.screen_width - 560) / 2), int((self.screen_height - 350) / 2)))

if __name__ == "__main__":
    multiprocessing.freeze_support()  # Windows 上需要这个来避免子进程的递归执行问题
    try:
        QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except:
        pass

    app = QtWidgets.QApplication(sys.argv)
    startwin = None
    try:
        startwin = StartWindow()
    except Exception as e:
        import traceback
        msg = traceback.format_exc()
        QtWidgets.QMessageBox.critical(startwin, "Error", msg)
    sys.exit(app.exec())
