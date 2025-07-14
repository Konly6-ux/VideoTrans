"""
简化的配置文件，专为新GUI设计
"""
import os
import logging
from pathlib import Path

# 基本路径配置
ROOT_DIR = Path(__file__).parent.parent.parent
MODELS_DIR = ROOT_DIR / "models"
LOGS_DIR = ROOT_DIR / "logs"

# 确保目录存在
MODELS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / 'videotrans.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('VideoTrans')

# 支持的模型列表
WHISPER_MODEL_LIST = ['tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3']

# 语言映射
LANGUAGE_MAP = {
    "中文简": "zh",
    "英语": "en",
    "日语": "ja",
    "韩语": "ko",
    "法语": "fr",
    "德语": "de",
    "西班牙语": "es",
    "意大利语": "it",
    "俄语": "ru",
    "葡萄牙语": "pt",
    "阿拉伯语": "ar"
}

# 全局变量
MAINWIN = None
exit_soft = False
current_status = 'stop'
audio_align_queue = []

# 处理队列
recogn_queue = []
trans_queue = []
dubb_queue = []
align_queue = []
assemb_queue = []

# 默认设置
settings = {
    'countdown_sec': '1',
    'dubbing_wait': '0',
    'dubbing_thread': '1',
    'audio_rate': '1',
    'video_rate': '1'
}

# 默认参数
params = {
    'model_name': 'tiny',
    'voice_autorate': True,
    'video_autorate': True,
    'auto_align': True
}

# 翻译对象（简化版）
transobj = {
    'fanyichucuo': '翻译出错',
    'peiyinchucuo': '配音出错',
    'duiqicaozuo': '对齐操作',
    'jimiaohoufanyi': '秒后翻译',
    'zidonghebingmiaohou': '秒后自动合并'
}

# 默认语言
defaulelang = 'zh' 