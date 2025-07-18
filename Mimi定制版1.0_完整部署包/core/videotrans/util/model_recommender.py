# -*- coding: utf-8 -*-
"""
语音识别模型推荐器
Speech Recognition Model Recommender
"""

from typing import Dict, List, Tuple
from mimi_custom.configure import config


class ModelRecommender:
    """语音识别模型智能推荐器"""

    def __init__(self):
        self.model_quality = {
            # 模型名称: (质量评分, 速度评分, 资源消耗)
            "tiny": (2, 10, 1),
            "tiny.en": (2, 10, 1),
            "base": (4, 8, 2),
            "base.en": (4, 8, 2),
            "small": (6, 6, 3),
            "small.en": (6, 6, 3),
            "medium": (7, 4, 5),
            "medium.en": (7, 4, 5),
            "large-v1": (8, 2, 8),
            "large-v2": (9, 2, 8),
            "large-v3": (10, 2, 8),
            "large-v3-turbo": (10, 5, 6),
            "distil-large-v3": (9, 7, 4),
            "distil-medium.en": (7, 8, 3),
            "distil-whisper-large-v3": (9, 6, 4),
            "paraformer-zh": (8, 6, 4),
            "SenseVoiceSmall": (8, 7, 3),
        }

        self.language_models = {
            "zh": ["large-v3", "paraformer-zh", "SenseVoiceSmall", "medium", "distil-large-v3"],
            "en": ["large-v3-turbo", "medium.en", "distil-medium.en", "small.en", "base.en"],
            "ja": ["large-v3", "medium", "small", "SenseVoiceSmall"],
            "ko": ["large-v3", "medium", "small", "SenseVoiceSmall"],
            "multi": ["large-v3", "large-v3-turbo", "medium", "small"]
        }

        self.content_type_models = {
            "movie": {
                "high_quality": ["large-v3", "large-v3-turbo", "distil-large-v3"],
                "balanced": ["medium", "medium.en", "distil-medium.en"],
                "fast": ["small", "small.en", "base"]
            },
            "tv_show": {
                "high_quality": ["large-v3", "paraformer-zh", "SenseVoiceSmall"],
                "balanced": ["medium", "medium.en"],
                "fast": ["small", "base"]
            },
            "documentary": {
                "high_quality": ["large-v3", "large-v3-turbo"],
                "balanced": ["medium", "medium.en"],
                "fast": ["small"]
            },
            "news": {
                "high_quality": ["large-v3", "paraformer-zh"],
                "balanced": ["medium", "SenseVoiceSmall"],
                "fast": ["small", "base"]
            },
            "podcast": {
                "high_quality": ["large-v3-turbo", "distil-large-v3"],
                "balanced": ["medium", "distil-medium.en"],
                "fast": ["small", "distil-whisper-small.en"]
            }
        }

    def get_recommended_models(self, 
                             language: str = "zh", 
                             content_type: str = "movie",
                             priority: str = "balanced",
                             hardware_capability: str = "medium") -> List[Dict]:
        """
        获取推荐的模型列表
        
        Args:
            language: 语言代码 (zh, en, ja, ko, multi)
            content_type: 内容类型 (movie, tv_show, documentary, news, podcast)
            priority: 优先级 (high_quality, balanced, fast)
            hardware_capability: 硬件能力 (low, medium, high)
        
        Returns:
            推荐模型列表，包含详细信息
        """
        recommendations = []
        
        # 根据内容类型获取候选模型
        if content_type in self.content_type_models:
            candidate_models = self.content_type_models[content_type].get(priority, [])
        else:
            candidate_models = self.language_models.get(language, self.language_models["multi"])
        
        # 根据语言过滤模型
        if language != "multi":
            lang_models = self.language_models.get(language, [])
            candidate_models = [m for m in candidate_models if m in lang_models or not m.endswith('.en')]
        
        # 根据硬件能力过滤
        hardware_limits = {
            "low": 4,      # 最大资源消耗
            "medium": 6,
            "high": 10
        }
        max_resource = hardware_limits.get(hardware_capability, 6)
        
        for model in candidate_models:
            if model in self.model_quality:
                quality, speed, resource = self.model_quality[model]
                if resource <= max_resource:
                    recommendations.append({
                        "model": model,
                        "quality_score": quality,
                        "speed_score": speed,
                        "resource_usage": resource,
                        "description": self._get_model_description(model, language),
                        "recommended_for": self._get_recommendation_reason(model, content_type, priority)
                    })
        
        # 按综合评分排序
        recommendations.sort(key=lambda x: self._calculate_score(x, priority), reverse=True)
        
        return recommendations[:5]  # 返回前5个推荐

    def _calculate_score(self, model_info: Dict, priority: str) -> float:
        """计算模型综合评分"""
        quality = model_info["quality_score"]
        speed = model_info["speed_score"]
        resource = model_info["resource_usage"]
        
        if priority == "high_quality":
            return quality * 0.7 + speed * 0.2 + (10 - resource) * 0.1
        elif priority == "fast":
            return quality * 0.3 + speed * 0.6 + (10 - resource) * 0.1
        else:  # balanced
            return quality * 0.4 + speed * 0.4 + (10 - resource) * 0.2

    def _get_model_description(self, model: str, language: str) -> str:
        """获取模型描述"""
        descriptions = {
            "zh": {
                "tiny": "最小模型，速度极快，适合快速预览",
                "base": "基础模型，速度较快，质量一般",
                "small": "小型模型，速度与质量平衡",
                "medium": "中型模型，较高质量，中等速度",
                "large-v3": "最高质量模型，识别精度极高",
                "large-v3-turbo": "高质量快速模型，平衡性能最佳",
                "distil-large-v3": "蒸馏大模型，质量高速度快",
                "paraformer-zh": "阿里中文专用模型，中文识别优秀",
                "SenseVoiceSmall": "多语言小模型，支持中英日韩"
            },
            "en": {
                "tiny": "Smallest model, extremely fast, good for quick preview",
                "base": "Basic model, fast speed, average quality",
                "small": "Small model, balanced speed and quality",
                "medium": "Medium model, high quality, moderate speed",
                "large-v3": "Highest quality model, best accuracy",
                "large-v3-turbo": "High quality fast model, best balance",
                "distil-large-v3": "Distilled large model, high quality and fast",
                "paraformer-zh": "Alibaba Chinese specialized model",
                "SenseVoiceSmall": "Multilingual small model, supports Chinese/English/Japanese/Korean"
            }
        }
        
        lang_key = "zh" if config.defaulelang == "zh" else "en"
        return descriptions[lang_key].get(model, "高质量语音识别模型" if lang_key == "zh" else "High quality speech recognition model")

    def _get_recommendation_reason(self, model: str, content_type: str, priority: str) -> str:
        """获取推荐理由"""
        if config.defaulelang == "zh":
            reasons = {
                "movie": {
                    "high_quality": f"适合电影字幕，{model}模型提供最佳识别精度",
                    "balanced": f"电影内容平衡选择，{model}兼顾质量与速度",
                    "fast": f"快速电影处理，{model}提供良好速度"
                },
                "tv_show": {
                    "high_quality": f"电视剧对话识别，{model}确保最佳效果",
                    "balanced": f"电视内容标准选择，{model}性能均衡",
                    "fast": f"快速电视剧处理，{model}速度优先"
                }
            }
        else:
            reasons = {
                "movie": {
                    "high_quality": f"Perfect for movie subtitles, {model} provides best accuracy",
                    "balanced": f"Balanced choice for movies, {model} balances quality and speed",
                    "fast": f"Fast movie processing, {model} prioritizes speed"
                },
                "tv_show": {
                    "high_quality": f"TV dialogue recognition, {model} ensures best results",
                    "balanced": f"Standard choice for TV content, {model} balanced performance",
                    "fast": f"Fast TV processing, {model} speed focused"
                }
            }
        
        return reasons.get(content_type, {}).get(priority, f"推荐使用 {model} 模型" if config.defaulelang == "zh" else f"Recommended {model} model")

    def get_optimized_settings(self, model: str, content_type: str) -> Dict:
        """获取针对特定模型和内容的优化设置"""
        settings = {
            "vad": True,
            "temperature": 0.0,
            "beam_size": 5,
            "best_of": 5,
            "condition_on_previous_text": False
        }
        
        # 针对影视内容的特殊优化
        if content_type in ["movie", "tv_show"]:
            settings.update({
                "movie_mode": True,
                "preserve_timeline": True,
                "enhanced_vad": True,
                "background_music_filter": True,
                "dialogue_detection": True,
                "smart_punctuation": True
            })
            
            # 根据模型调整参数
            if "large" in model:
                settings["beam_size"] = 8
                settings["best_of"] = 8
            elif "small" in model or "tiny" in model:
                settings["beam_size"] = 3
                settings["best_of"] = 3
        
        return settings


# 全局推荐器实例
model_recommender = ModelRecommender() 