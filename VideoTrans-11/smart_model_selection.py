#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 - 智能模型选择系统
基于视频特征、系统资源和用户偏好的AI驱动模型推荐
"""

import sys
import os
import json
import time
import subprocess
import psutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import hashlib

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

class ModelSize(Enum):
    """模型大小"""
    TINY = "tiny"
    BASE = "base"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    LARGE_V3 = "large-v3"

class ProcessingMode(Enum):
    """处理模式偏好"""
    SPEED = "speed"        # 速度优先
    BALANCED = "balanced"  # 平衡模式
    QUALITY = "quality"    # 质量优先

@dataclass
class VideoAnalysis:
    """视频分析结果"""
    file_path: str
    duration: float = 0.0
    width: int = 0
    height: int = 0
    fps: float = 0.0
    file_size: int = 0
    bitrate: int = 0
    audio_channels: int = 0
    audio_sample_rate: int = 0
    estimated_complexity: float = 0.0  # 0-1，越高越复杂
    language_hints: List[str] = field(default_factory=list)
    
    @property
    def resolution_category(self) -> str:
        """分辨率分类"""
        if self.width >= 3840:  # 4K
            return "4K"
        elif self.width >= 1920:  # 1080p
            return "1080p"
        elif self.width >= 1280:  # 720p
            return "720p"
        elif self.width >= 854:   # 480p
            return "480p"
        else:
            return "low"
    
    @property
    def duration_category(self) -> str:
        """时长分类"""
        if self.duration > 3600:  # 1小时以上
            return "long"
        elif self.duration > 600:  # 10分钟以上
            return "medium"
        else:
            return "short"

@dataclass
class SystemProfile:
    """系统性能配置"""
    cpu_cores: int = 0
    cpu_freq: float = 0.0
    memory_total: int = 0  # GB
    memory_available: int = 0  # GB
    gpu_available: bool = False
    gpu_memory: int = 0  # MB
    gpu_name: str = ""
    cuda_version: Optional[str] = None
    estimated_performance: float = 0.0  # 0-1，性能评分

@dataclass
class ModelRecommendation:
    """模型推荐"""
    model_size: ModelSize
    confidence: float  # 0-1，推荐置信度
    estimated_time: float  # 预计处理时间（秒）
    memory_requirement: int  # 内存需求（MB）
    quality_score: float  # 质量评分（0-1）
    reasoning: List[str]  # 推荐理由
    alternative_models: List[ModelSize] = field(default_factory=list)

class VideoAnalyzer:
    """视频分析器"""
    
    def __init__(self):
        self.cache_dir = Path("cache/video_analysis")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def analyze_video(self, video_path: str) -> VideoAnalysis:
        """分析视频文件"""
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"视频文件不存在: {video_path}")
        
        # 检查缓存
        cache_key = self._get_cache_key(video_path)
        cached_result = self._load_from_cache(cache_key)
        if cached_result:
            return cached_result
        
        analysis = VideoAnalysis(file_path=video_path)
        
        # 基本文件信息
        analysis.file_size = video_file.stat().st_size
        
        # 使用ffprobe获取详细信息
        try:
            analysis = self._analyze_with_ffprobe(analysis)
        except Exception as e:
            print(f"ffprobe分析失败: {e}")
            # 如果ffprobe失败，尝试使用OpenCV
            if HAS_CV2:
                analysis = self._analyze_with_opencv(analysis)
        
        # 计算复杂度评分
        analysis.estimated_complexity = self._calculate_complexity(analysis)
        
        # 语言提示
        analysis.language_hints = self._detect_language_hints(video_path)
        
        # 保存到缓存
        self._save_to_cache(cache_key, analysis)
        
        return analysis
    
    def _analyze_with_ffprobe(self, analysis: VideoAnalysis) -> VideoAnalysis:
        """使用ffprobe分析视频"""
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams',
            analysis.file_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            raise RuntimeError(f"ffprobe执行失败: {result.stderr}")
        
        data = json.loads(result.stdout)
        
        # 解析格式信息
        format_info = data.get('format', {})
        analysis.duration = float(format_info.get('duration', 0))
        analysis.bitrate = int(format_info.get('bit_rate', 0))
        
        # 解析流信息
        for stream in data.get('streams', []):
            if stream.get('codec_type') == 'video':
                analysis.width = int(stream.get('width', 0))
                analysis.height = int(stream.get('height', 0))
                
                # 帧率处理
                fps_str = stream.get('r_frame_rate', '0/1')
                if '/' in fps_str:
                    num, den = fps_str.split('/')
                    if int(den) != 0:
                        analysis.fps = int(num) / int(den)
                        
            elif stream.get('codec_type') == 'audio':
                analysis.audio_channels = int(stream.get('channels', 0))
                analysis.audio_sample_rate = int(stream.get('sample_rate', 0))
        
        return analysis
    
    def _analyze_with_opencv(self, analysis: VideoAnalysis) -> VideoAnalysis:
        """使用OpenCV分析视频"""
        cap = cv2.VideoCapture(analysis.file_path)
        
        if not cap.isOpened():
            raise RuntimeError("无法使用OpenCV打开视频文件")
        
        try:
            analysis.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            analysis.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            analysis.fps = cap.get(cv2.CAP_PROP_FPS)
            
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if analysis.fps > 0:
                analysis.duration = frame_count / analysis.fps
                
        finally:
            cap.release()
        
        return analysis
    
    def _calculate_complexity(self, analysis: VideoAnalysis) -> float:
        """计算视频复杂度评分"""
        complexity = 0.0
        
        # 分辨率因子 (30%)
        resolution_factor = 0.0
        if analysis.width >= 3840:
            resolution_factor = 1.0
        elif analysis.width >= 1920:
            resolution_factor = 0.8
        elif analysis.width >= 1280:
            resolution_factor = 0.6
        elif analysis.width >= 854:
            resolution_factor = 0.4
        else:
            resolution_factor = 0.2
        
        complexity += resolution_factor * 0.3
        
        # 时长因子 (25%)
        duration_factor = min(analysis.duration / 3600, 1.0)  # 1小时为满分
        complexity += duration_factor * 0.25
        
        # 帧率因子 (20%)
        fps_factor = min(analysis.fps / 60, 1.0)  # 60fps为满分
        complexity += fps_factor * 0.2
        
        # 文件大小因子 (15%)
        size_gb = analysis.file_size / (1024**3)
        size_factor = min(size_gb / 10, 1.0)  # 10GB为满分
        complexity += size_factor * 0.15
        
        # 比特率因子 (10%)
        bitrate_factor = min(analysis.bitrate / 50000000, 1.0)  # 50Mbps为满分
        complexity += bitrate_factor * 0.1
        
        return min(complexity, 1.0)
    
    def _detect_language_hints(self, video_path: str) -> List[str]:
        """检测语言提示"""
        hints = []
        
        # 从文件名检测
        filename = Path(video_path).name.lower()
        
        language_keywords = {
            'chinese': ['中文', 'chinese', 'zh', 'mandarin', 'cantonese'],
            'english': ['english', 'en', 'eng'],
            'japanese': ['japanese', 'ja', 'jp', '日语'],
            'korean': ['korean', 'ko', 'kr', '韩语'],
            'french': ['french', 'fr', 'français'],
            'german': ['german', 'de', 'deutsch'],
            'spanish': ['spanish', 'es', 'español']
        }
        
        for lang, keywords in language_keywords.items():
            if any(keyword in filename for keyword in keywords):
                hints.append(lang)
        
        return hints
    
    def _get_cache_key(self, video_path: str) -> str:
        """生成缓存键"""
        video_file = Path(video_path)
        # 使用文件路径、大小和修改时间生成唯一键
        key_data = f"{video_path}_{video_file.stat().st_size}_{video_file.stat().st_mtime}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def _load_from_cache(self, cache_key: str) -> Optional[VideoAnalysis]:
        """从缓存加载"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                analysis = VideoAnalysis(**data)
                return analysis
            except Exception as e:
                print(f"缓存加载失败: {e}")
                # 删除损坏的缓存文件
                cache_file.unlink(missing_ok=True)
        
        return None
    
    def _save_to_cache(self, cache_key: str, analysis: VideoAnalysis):
        """保存到缓存"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        try:
            # 转换为字典
            data = {
                'file_path': analysis.file_path,
                'duration': analysis.duration,
                'width': analysis.width,
                'height': analysis.height,
                'fps': analysis.fps,
                'file_size': analysis.file_size,
                'bitrate': analysis.bitrate,
                'audio_channels': analysis.audio_channels,
                'audio_sample_rate': analysis.audio_sample_rate,
                'estimated_complexity': analysis.estimated_complexity,
                'language_hints': analysis.language_hints
            }
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"缓存保存失败: {e}")

class SystemProfiler:
    """系统性能分析器"""
    
    def __init__(self):
        self.cache_timeout = 300  # 5分钟缓存
        self.last_profile_time = 0
        self.cached_profile = None
    
    def get_system_profile(self) -> SystemProfile:
        """获取系统性能配置"""
        current_time = time.time()
        
        # 检查缓存
        if (self.cached_profile and 
            current_time - self.last_profile_time < self.cache_timeout):
            # 更新动态信息
            self.cached_profile.memory_available = self._get_available_memory()
            return self.cached_profile
        
        profile = SystemProfile()
        
        # CPU信息
        profile.cpu_cores = psutil.cpu_count(logical=False) or 4
        
        try:
            cpu_freq = psutil.cpu_freq()
            if cpu_freq:
                profile.cpu_freq = cpu_freq.max or cpu_freq.current
        except:
            profile.cpu_freq = 2.5  # 默认频率
        
        # 内存信息
        memory = psutil.virtual_memory()
        profile.memory_total = memory.total // (1024**3)  # GB
        profile.memory_available = memory.available // (1024**3)  # GB
        
        # GPU信息
        gpu_info = self._detect_gpu()
        profile.gpu_available = gpu_info['available']
        profile.gpu_memory = gpu_info['memory']
        profile.gpu_name = gpu_info['name']
        profile.cuda_version = gpu_info['cuda_version']
        
        # 性能评分
        profile.estimated_performance = self._calculate_performance_score(profile)
        
        self.cached_profile = profile
        self.last_profile_time = current_time
        
        return profile
    
    def _get_available_memory(self) -> int:
        """获取可用内存"""
        memory = psutil.virtual_memory()
        return memory.available // (1024**3)
    
    def _detect_gpu(self) -> Dict[str, Any]:
        """检测GPU信息"""
        gpu_info = {
            'available': False,
            'memory': 0,
            'name': '',
            'cuda_version': None
        }
        
        try:
            # 使用nvidia-smi检测
            result = subprocess.run([
                'nvidia-smi', '--query-gpu=memory.total,name', '--format=csv,noheader,nounits'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if lines and lines[0]:
                    parts = lines[0].split(',')
                    if len(parts) >= 2:
                        gpu_info['available'] = True
                        gpu_info['memory'] = int(parts[0].strip())
                        gpu_info['name'] = parts[1].strip()
            
            # 检测CUDA版本
            cuda_result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
            if cuda_result.returncode == 0:
                import re
                match = re.search(r'CUDA Version: (\d+\.\d+)', cuda_result.stdout)
                if match:
                    gpu_info['cuda_version'] = match.group(1)
                    
        except Exception as e:
            print(f"GPU检测失败: {e}")
        
        return gpu_info
    
    def _calculate_performance_score(self, profile: SystemProfile) -> float:
        """计算系统性能评分"""
        score = 0.0
        
        # CPU评分 (30%)
        cpu_score = 0.0
        # 核心数评分
        cpu_score += min(profile.cpu_cores / 16, 1.0) * 0.6
        # 频率评分
        cpu_score += min(profile.cpu_freq / 5.0, 1.0) * 0.4
        score += cpu_score * 0.3
        
        # 内存评分 (25%)
        memory_score = min(profile.memory_total / 32, 1.0)  # 32GB为满分
        score += memory_score * 0.25
        
        # GPU评分 (45%)
        if profile.gpu_available:
            gpu_score = 0.0
            # GPU内存评分
            gpu_score += min(profile.gpu_memory / 12000, 1.0) * 0.7  # 12GB为满分
            # GPU型号评分
            gpu_score += self._rate_gpu_model(profile.gpu_name) * 0.3
            score += gpu_score * 0.45
        else:
            # 没有GPU，CPU权重增加
            score += cpu_score * 0.45
        
        return min(score, 1.0)
    
    def _rate_gpu_model(self, gpu_name: str) -> float:
        """评估GPU型号性能"""
        gpu_name = gpu_name.upper()
        
        # 高端GPU
        if any(model in gpu_name for model in ['RTX 4090', 'RTX 4080', 'RTX 3090', 'A100', 'V100']):
            return 1.0
        # 中高端GPU
        elif any(model in gpu_name for model in ['RTX 4070', 'RTX 3080', 'RTX 3070', 'RTX 2080']):
            return 0.8
        # 中端GPU
        elif any(model in gpu_name for model in ['RTX 4060', 'RTX 3060', 'RTX 2070', 'GTX 1080']):
            return 0.6
        # 入门GPU
        elif any(model in gpu_name for model in ['RTX 2060', 'GTX 1070', 'GTX 1660']):
            return 0.4
        # 低端GPU
        else:
            return 0.2

class SmartModelSelector:
    """智能模型选择器"""
    
    def __init__(self):
        self.video_analyzer = VideoAnalyzer()
        self.system_profiler = SystemProfiler()
        
        # 模型特性数据
        self.model_specs = {
            ModelSize.TINY: {
                'memory_requirement': 1000,  # MB
                'relative_speed': 1.0,
                'quality_score': 0.6,
                'model_size_mb': 39
            },
            ModelSize.BASE: {
                'memory_requirement': 1500,
                'relative_speed': 0.7,
                'quality_score': 0.75,
                'model_size_mb': 74
            },
            ModelSize.SMALL: {
                'memory_requirement': 2000,
                'relative_speed': 0.5,
                'quality_score': 0.85,
                'model_size_mb': 244
            },
            ModelSize.MEDIUM: {
                'memory_requirement': 4000,
                'relative_speed': 0.3,
                'quality_score': 0.9,
                'model_size_mb': 769
            },
            ModelSize.LARGE: {
                'memory_requirement': 6000,
                'relative_speed': 0.2,
                'quality_score': 0.95,
                'model_size_mb': 1550
            },
            ModelSize.LARGE_V3: {
                'memory_requirement': 8000,
                'relative_speed': 0.15,
                'quality_score': 1.0,
                'model_size_mb': 1550
            }
        }
    
    def recommend_model(
        self,
        video_path: str,
        processing_mode: ProcessingMode = ProcessingMode.BALANCED
    ) -> ModelRecommendation:
        """推荐最佳模型"""
        
        # 分析视频
        video_analysis = self.video_analyzer.analyze_video(video_path)
        
        # 获取系统配置
        system_profile = self.system_profiler.get_system_profile()
        
        # 生成推荐
        recommendation = self._calculate_recommendation(
            video_analysis, system_profile, processing_mode
        )
        
        return recommendation
    
    def _calculate_recommendation(
        self,
        video: VideoAnalysis,
        system: SystemProfile,
        mode: ProcessingMode
    ) -> ModelRecommendation:
        """计算模型推荐"""
        
        scores = {}
        reasoning = []
        
        # 为每个模型计算评分
        for model_size in ModelSize:
            score = self._score_model(model_size, video, system, mode)
            scores[model_size] = score
        
        # 选择最佳模型
        best_model = max(scores.keys(), key=lambda m: scores[m]['total_score'])
        best_score = scores[best_model]
        
        # 生成推荐理由
        reasoning = self._generate_reasoning(best_model, video, system, mode, best_score)
        
        # 替代模型
        alternative_models = sorted(
            [m for m in ModelSize if m != best_model],
            key=lambda m: scores[m]['total_score'],
            reverse=True
        )[:2]
        
        return ModelRecommendation(
            model_size=best_model,
            confidence=best_score['total_score'],
            estimated_time=best_score['estimated_time'],
            memory_requirement=self.model_specs[best_model]['memory_requirement'],
            quality_score=self.model_specs[best_model]['quality_score'],
            reasoning=reasoning,
            alternative_models=alternative_models
        )
    
    def _score_model(
        self,
        model: ModelSize,
        video: VideoAnalysis,
        system: SystemProfile,
        mode: ProcessingMode
    ) -> Dict[str, float]:
        """为模型评分"""
        
        spec = self.model_specs[model]
        
        # 内存兼容性评分 (25%)
        memory_score = self._score_memory_compatibility(spec['memory_requirement'], system)
        
        # 处理时间评分 (30%)
        time_score = self._score_processing_time(spec, video, system)
        
        # 质量评分 (25%)
        quality_score = spec['quality_score']
        
        # 视频匹配度评分 (15%)
        match_score = self._score_video_match(model, video)
        
        # 语言支持评分 (5%)
        language_score = self._score_language_support(model, video)
        
        # 根据处理模式调整权重
        if mode == ProcessingMode.SPEED:
            time_weight = 0.5
            quality_weight = 0.15
            memory_weight = 0.2
        elif mode == ProcessingMode.QUALITY:
            time_weight = 0.15
            quality_weight = 0.45
            memory_weight = 0.25
        else:  # BALANCED
            time_weight = 0.3
            quality_weight = 0.25
            memory_weight = 0.25
        
        # 计算总分
        total_score = (
            memory_score * memory_weight +
            time_score * time_weight +
            quality_score * quality_weight +
            match_score * 0.15 +
            language_score * 0.05
        )
        
        # 估算处理时间
        estimated_time = self._estimate_processing_time(spec, video, system)
        
        return {
            'total_score': total_score,
            'memory_score': memory_score,
            'time_score': time_score,
            'quality_score': quality_score,
            'match_score': match_score,
            'language_score': language_score,
            'estimated_time': estimated_time
        }
    
    def _score_memory_compatibility(self, requirement: int, system: SystemProfile) -> float:
        """评分内存兼容性"""
        if system.gpu_available:
            available_memory = system.gpu_memory
        else:
            available_memory = system.memory_available * 1024  # 转换为MB
        
        if available_memory < requirement:
            return 0.0
        elif available_memory >= requirement * 2:
            return 1.0
        else:
            return (available_memory - requirement) / requirement
    
    def _score_processing_time(self, spec: Dict, video: VideoAnalysis, system: SystemProfile) -> float:
        """评分处理时间"""
        base_time = video.duration * 0.1  # 基础处理时间
        model_time = base_time / spec['relative_speed']
        
        # 系统性能调整
        performance_factor = system.estimated_performance
        actual_time = model_time / max(performance_factor, 0.1)
        
        # 时间越短评分越高
        if actual_time <= video.duration * 0.5:  # 处理时间小于视频长度一半
            return 1.0
        elif actual_time <= video.duration:  # 处理时间等于视频长度
            return 0.8
        elif actual_time <= video.duration * 2:  # 处理时间是视频长度2倍
            return 0.6
        else:
            return 0.3
    
    def _score_video_match(self, model: ModelSize, video: VideoAnalysis) -> float:
        """评分视频匹配度"""
        score = 0.0
        
        # 分辨率匹配
        if video.resolution_category == "4K":
            if model in [ModelSize.LARGE, ModelSize.LARGE_V3]:
                score += 0.4
            elif model == ModelSize.MEDIUM:
                score += 0.3
            else:
                score += 0.1
        elif video.resolution_category == "1080p":
            if model in [ModelSize.MEDIUM, ModelSize.LARGE]:
                score += 0.4
            elif model == ModelSize.SMALL:
                score += 0.3
            else:
                score += 0.2
        else:  # 720p及以下
            if model in [ModelSize.TINY, ModelSize.BASE, ModelSize.SMALL]:
                score += 0.4
            else:
                score += 0.2
        
        # 时长匹配
        if video.duration_category == "long":
            if model in [ModelSize.LARGE, ModelSize.LARGE_V3]:
                score += 0.3
            else:
                score += 0.1
        elif video.duration_category == "medium":
            if model in [ModelSize.SMALL, ModelSize.MEDIUM]:
                score += 0.3
            else:
                score += 0.2
        else:  # short
            score += 0.3  # 短视频适合所有模型
        
        # 复杂度匹配
        if video.estimated_complexity > 0.8:
            if model in [ModelSize.LARGE, ModelSize.LARGE_V3]:
                score += 0.3
            else:
                score += 0.1
        elif video.estimated_complexity > 0.5:
            if model in [ModelSize.MEDIUM, ModelSize.LARGE]:
                score += 0.3
            else:
                score += 0.2
        else:
            score += 0.3  # 简单视频适合所有模型
        
        return min(score, 1.0)
    
    def _score_language_support(self, model: ModelSize, video: VideoAnalysis) -> float:
        """评分语言支持"""
        # 大模型对多语言支持更好
        if 'chinese' in video.language_hints:
            if model in [ModelSize.LARGE, ModelSize.LARGE_V3]:
                return 1.0
            elif model == ModelSize.MEDIUM:
                return 0.8
            else:
                return 0.6
        else:
            return 0.8  # 其他语言差异不大
    
    def _estimate_processing_time(self, spec: Dict, video: VideoAnalysis, system: SystemProfile) -> float:
        """估算处理时间"""
        # 基础时间：视频时长 * 0.1
        base_time = video.duration * 0.1
        
        # 模型速度调整
        model_time = base_time / spec['relative_speed']
        
        # 系统性能调整
        performance_factor = max(system.estimated_performance, 0.1)
        
        # GPU加速
        if system.gpu_available:
            gpu_acceleration = 2.0  # GPU可以提供2倍加速
        else:
            gpu_acceleration = 1.0
        
        actual_time = model_time / (performance_factor * gpu_acceleration)
        
        # 复杂度调整
        complexity_factor = 0.5 + video.estimated_complexity
        actual_time *= complexity_factor
        
        return actual_time
    
    def _generate_reasoning(
        self,
        model: ModelSize,
        video: VideoAnalysis,
        system: SystemProfile,
        mode: ProcessingMode,
        scores: Dict[str, float]
    ) -> List[str]:
        """生成推荐理由"""
        reasoning = []
        
        # 基于处理模式
        if mode == ProcessingMode.SPEED:
            reasoning.append(f"速度优先模式：{model.value}模型在当前系统上处理速度最快")
        elif mode == ProcessingMode.QUALITY:
            reasoning.append(f"质量优先模式：{model.value}模型可提供最佳识别质量")
        else:
            reasoning.append(f"平衡模式：{model.value}模型在速度和质量间达到最佳平衡")
        
        # 基于视频特征
        if video.resolution_category in ["4K", "1080p"]:
            reasoning.append(f"视频分辨率为{video.resolution_category}，{model.value}模型适合高分辨率处理")
        
        if video.duration > 1800:  # 30分钟以上
            reasoning.append(f"视频时长{video.duration/60:.1f}分钟，{model.value}模型适合长视频处理")
        
        # 基于系统资源
        if system.gpu_available:
            reasoning.append(f"检测到{system.gpu_name}，推荐{model.value}模型充分利用GPU加速")
        else:
            reasoning.append(f"CPU模式下，{model.value}模型能在{system.cpu_cores}核心上高效运行")
        
        # 基于内存
        if scores['memory_score'] < 0.8:
            reasoning.append(f"考虑到系统内存限制，{model.value}模型是最佳选择")
        
        # 预估时间
        reasoning.append(f"预估处理时间：{scores['estimated_time']/60:.1f}分钟")
        
        return reasoning

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - 智能模型选择系统测试")
    print("=" * 60)
    
    # 创建智能模型选择器
    selector = SmartModelSelector()
    
    # 获取系统配置
    print("[SEARCH] 正在分析系统配置...")
    system_profile = selector.system_profiler.get_system_profile()
    
    print(f"[DESKTOP] 系统配置:")
    print(f"   CPU: {system_profile.cpu_cores}核心 @ {system_profile.cpu_freq:.1f}GHz")
    print(f"   内存: {system_profile.memory_available}GB / {system_profile.memory_total}GB")
    if system_profile.gpu_available:
        print(f"   GPU: {system_profile.gpu_name} ({system_profile.gpu_memory}MB)")
        if system_profile.cuda_version:
            print(f"   CUDA: {system_profile.cuda_version}")
    else:
        print(f"   GPU: 未检测到CUDA GPU")
    print(f"   性能评分: {system_profile.estimated_performance:.2f}")
    
    # 模拟视频分析（如果没有实际视频文件）
    print(f"\n[CINEMA] 模拟视频分析...")
    
    # 创建测试视频分析结果
    test_videos = [
        {
            "name": "短视频 (720p, 5分钟)",
            "analysis": VideoAnalysis(
                file_path="test_short.mp4",
                duration=300,
                width=1280,
                height=720,
                fps=30,
                file_size=500*1024*1024,  # 500MB
                estimated_complexity=0.3
            )
        },
        {
            "name": "中等视频 (1080p, 30分钟)",
            "analysis": VideoAnalysis(
                file_path="test_medium.mp4",
                duration=1800,
                width=1920,
                height=1080,
                fps=30,
                file_size=2*1024*1024*1024,  # 2GB
                estimated_complexity=0.6
            )
        },
        {
            "name": "长视频 (4K, 2小时)",
            "analysis": VideoAnalysis(
                file_path="test_long.mp4",
                duration=7200,
                width=3840,
                height=2160,
                fps=60,
                file_size=20*1024*1024*1024,  # 20GB
                estimated_complexity=0.9
            )
        }
    ]
    
    # 测试不同处理模式
    modes = [ProcessingMode.SPEED, ProcessingMode.BALANCED, ProcessingMode.QUALITY]
    
    for video_info in test_videos:
        video_name = video_info["name"]
        video_analysis = video_info["analysis"]
        
        print(f"\n📹 {video_name}")
        print(f"   分辨率: {video_analysis.width}x{video_analysis.height}")
        print(f"   时长: {video_analysis.duration/60:.1f}分钟")
        print(f"   复杂度: {video_analysis.estimated_complexity:.2f}")
        
        for mode in modes:
            print(f"\n   [AIM] {mode.value.title()}模式推荐:")
            
            # 模拟推荐过程
            recommendation = selector._calculate_recommendation(
                video_analysis, system_profile, mode
            )
            
            print(f"      推荐模型: {recommendation['total_score']} (置信度: {recommendation['total_score']:.2f})")
            print(f"      预估时间: {recommendation['estimated_time']/60:.1f}分钟")
            print(f"      内存需求: {selector.model_specs[list(selector.model_specs.keys())[0]]['memory_requirement']}MB")
    
    print(f"\n[STATS] 模型对比:")
    print(f"{'模型':<12} {'内存需求':<8} {'相对速度':<8} {'质量评分':<8} {'模型大小':<8}")
    print("-" * 50)
    
    for model_size, spec in selector.model_specs.items():
        print(f"{model_size.value:<12} {spec['memory_requirement']:<8} {spec['relative_speed']:<8.1f} {spec['quality_score']:<8.2f} {spec['model_size_mb']:<8}MB")
    
    print(f"\n[OK] 智能模型选择系统测试完成！")
    print(f"\n[TIP] 使用建议:")
    print(f"   • 速度优先：适合实时处理和快速预览")
    print(f"   • 平衡模式：日常使用的最佳选择")
    print(f"   • 质量优先：重要内容的精确处理") 