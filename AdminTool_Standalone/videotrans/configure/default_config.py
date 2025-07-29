# -*- coding: utf-8 -*-
"""
默认配置文件
Default Configuration File
"""

# 默认API配置（用户可以在界面中修改）
DEFAULT_API_CONFIG = {
    # 翻译服务配置
    "translate_engine": "baidu",  # 默认使用百度翻译
    
    # 百度翻译配置（可以写死您的API）
    "baidu_appid": "YOUR_BAIDU_APP_ID_HERE",  # 替换为您的百度APP ID
    "baidu_appkey": "YOUR_BAIDU_APP_KEY_HERE",  # 替换为您的百度密钥
    
    # TTS语音合成配置
    "tts_engine": "edgetts",  # 默认使用免费的Edge TTS
    
    # OpenAI配置（如果要使用ChatGPT翻译或OpenAI TTS）
    "openai_api_key": "YOUR_OPENAI_API_KEY_HERE",  # 替换为您的OpenAI密钥
    "openai_base_url": "https://api.openai.com/v1",  # 可以替换为其他兼容接口
    
    # Azure TTS配置（可选，高质量语音合成）
    "azure_tts_key": "YOUR_AZURE_TTS_KEY_HERE",  # 替换为您的Azure密钥
    "azure_tts_region": "eastus",  # Azure服务区域
    
    # 语音识别配置
    "recognition_engine": "faster_whisper",  # 默认使用本地识别
    "whisper_model": "base",  # 默认使用base模型（可选：tiny, small, medium, large）
    
    # 其他配置
    "target_language": "zh",  # 默认目标语言为中文
    "voice_role": "zh-CN-XiaoxiaoNeural",  # 默认中文女声
}

# 可以写死在代码中的配置
BUILTIN_CONFIG = {
    # 免费服务配置
    "free_services": {
        "edge_tts": {
            "enabled": True,
            "name": "微软Edge TTS (免费)",
            "description": "微软提供的免费语音合成服务，质量高，无需API密钥"
        },
        "google_translate_free": {
            "enabled": True,
            "name": "谷歌翻译 (免费版)",
            "description": "免费的谷歌翻译服务，有频率限制"
        }
    },
    
    # 预设的语音角色
    "voice_presets": {
        "zh": [
            "zh-CN-XiaoxiaoNeural",  # 中文女声
            "zh-CN-YunxiNeural",     # 中文男声
            "zh-CN-YunyangNeural",   # 中文男声(年轻)
            "zh-CN-XiaoyiNeural",    # 中文女声(年轻)
        ],
        "en": [
            "en-US-AriaNeural",      # 英语女声
            "en-US-GuyNeural",       # 英语男声
            "en-US-JennyNeural",     # 英语女声(自然)
            "en-GB-SoniaNeural",     # 英国女声
        ],
        "ja": [
            "ja-JP-NanamiNeural",    # 日语女声
            "ja-JP-KeitaNeural",     # 日语男声
        ],
        "ko": [
            "ko-KR-SunHiNeural",     # 韩语女声
            "ko-KR-InJoonNeural",    # 韩语男声
        ]
    },
    
    # 默认质量设置
    "quality_settings": {
        "video_codec": "h264",
        "audio_bitrate": "128k",
        "video_quality": "medium",
        "subtitle_font_size": 16,
        "subtitle_font_family": "Microsoft YaHei",
    },
    
    # 性能设置
    "performance_settings": {
        "max_threads": 4,
        "chunk_size": 1024,
        "enable_gpu": True,
        "memory_limit": "2GB"
    }
}

# 用户指南配置
USER_GUIDE = {
    "quick_start_tips": [
        "[CINEMA] 支持常见视频格式：MP4、AVI、MOV、MKV等",
        "[SOUND] Edge TTS免费可用，无需配置API",
        "[WEB] 建议配置翻译API以获得更好效果",
        "[FAST] 启用CUDA可大幅提升处理速度",
        "[MOBILE] 首次使用会自动下载语音识别模型"
    ],
    
    "api_setup_guide": {
        "baidu": {
            "name": "百度翻译",
            "steps": [
                "1. 访问 https://fanyi-api.baidu.com/",
                "2. 注册百度账号并实名认证",
                "3. 开通翻译服务（每月有免费额度）",
                "4. 获取 APP ID 和密钥",
                "5. 在软件中填入配置"
            ],
            "cost": "免费额度：每月200万字符"
        },
        "openai": {
            "name": "OpenAI ChatGPT",
            "steps": [
                "1. 访问 https://platform.openai.com/",
                "2. 注册OpenAI账号",
                "3. 添加付费方式（需要信用卡）",
                "4. 生成API Key",
                "5. 在软件中填入API Key"
            ],
            "cost": "按使用量付费，约$0.002/1K tokens"
        }
    }
}

def get_default_config():
    """获取默认配置"""
    return DEFAULT_API_CONFIG.copy()

def get_builtin_config():
    """获取内置配置"""
    return BUILTIN_CONFIG.copy()

def get_user_guide():
    """获取用户指南"""
    return USER_GUIDE.copy()

def setup_default_apis():
    """设置默认可用的API服务"""
    default_apis = {
        # 免费服务（无需配置）
        "edge_tts": {
            "enabled": True,
            "type": "tts",
            "name": "Microsoft Edge TTS",
            "requires_api": False,
            "quality": "high",
            "languages": ["zh", "en", "ja", "ko", "fr", "de", "es", "ru"]
        },
        
        # 需要配置的服务
        "baidu_translate": {
            "enabled": False,  # 需要用户配置
            "type": "translate",
            "name": "百度翻译",
            "requires_api": True,
            "api_fields": ["appid", "appkey"],
            "quality": "high"
        },
        
        "openai_gpt": {
            "enabled": False,  # 需要用户配置
            "type": "translate",
            "name": "OpenAI ChatGPT",
            "requires_api": True,
            "api_fields": ["api_key"],
            "quality": "premium"
        }
    }
    
    return default_apis 