#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google TTS角色管理器 - 完全复制EdgeTTS的角色替换逻辑
提供与EdgeTTS相同的配音角色列表和音调转换功能
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

from videotrans.configure import config

class GoogleVoiceManager:
    """Google TTS角色管理器 - 完全复制EdgeTTS逻辑"""
    
    def __init__(self):
        self.cache_file = Path(config.ROOT_DIR) / "google_voices_cache.json"
        self.cache_duration = timedelta(hours=24)  # 缓存24小时
        self._voices_cache = {}
        self._last_update = None
        
        # 日语可用角色定义（与EdgeTTS完全相同）
        self.available_japanese_voices = {
            'female': [
                'ja-JP-NanamiNeural',  # 七海 (Neural)
                'ja-JP-AoiNeural',     # 碧衣 (Neural)
                'ja-JP-ShioriNeural',  # 志織 (Neural)
                'ja-JP-MayukiNeural',  # 真夕 (Neural)
                'ja-JP-AyumiNeural',   # 歩美 (Standard)
                'ja-JP-HarukaNeural',  # 春香 (Standard)
                'ja-JP-AyaNeural',     # 彩 (Neural)
                'ja-JP-MaiNeural'      # 舞 (Neural)
            ],
            'male': [
                'ja-JP-KeitaNeural',   # 圭太 (Neural)
                'ja-JP-NaokiNeural',   # 直紀 (Neural)
                'ja-JP-DaichiNeural',  # 大智 (Neural)
                'ja-JP-IchiroNeural',  # 一郎 (Standard)
                'ja-JP-MasaruNeural'  # 将 (Neural)
            ]
        }
        
        # 加载缓存
        self.load_cache()
    
    def load_cache(self):
        """加载角色缓存"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    
                self._voices_cache = cache_data.get('voices', {})
                last_update_str = cache_data.get('last_update')
                
                if last_update_str:
                    self._last_update = datetime.fromisoformat(last_update_str)
                    
                config.logger.info(f"[OK] 已加载Google TTS角色缓存，共 {sum(len(v) for v in self._voices_cache.values())} 个角色")
        except Exception as e:
            config.logger.warning(f"[WARN] 加载角色缓存失败: {e}")
            self._voices_cache = {}
            self._last_update = None
    
    def save_cache(self):
        """保存角色缓存"""
        try:
            cache_data = {
                'voices': self._voices_cache,
                'last_update': self._last_update.isoformat() if self._last_update else None
            }
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
                
            config.logger.info(f"💾 已保存Google TTS角色缓存")
        except Exception as e:
            config.logger.error(f"[ERROR] 保存角色缓存失败: {e}")
    
    def is_cache_valid(self) -> bool:
        """检查缓存是否有效"""
        if not self._last_update or not self._voices_cache:
            return False
        
        return datetime.now() - self._last_update < self.cache_duration
    
    def initialize_voices_cache(self):
        """初始化角色缓存（使用与EdgeTTS完全相同的角色列表，包括假造角色）"""
        try:
            # 使用与EdgeTTS完全相同的角色列表（包括所有假造角色）
            voices_by_lang = {
                "zh-CN": [
                    {"short_name": "zh-CN-XiaoxiaoNeural", "friendly_name": "晓晓", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunxiNeural", "friendly_name": "云希", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunyangNeural", "friendly_name": "云扬", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunjianNeural", "friendly_name": "云健", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunxiaNeural", "friendly_name": "云夏", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunyeNeural", "friendly_name": "云野", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoyiNeural", "friendly_name": "晓伊", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunfengNeural", "friendly_name": "云枫", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaochenNeural", "friendly_name": "晓辰", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaohanNeural", "friendly_name": "晓涵", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaomengNeural", "friendly_name": "晓梦", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaomoNeural", "friendly_name": "晓墨", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoqiuNeural", "friendly_name": "晓秋", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoruiNeural", "friendly_name": "晓睿", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoshuangNeural", "friendly_name": "晓霜", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoxuanNeural", "friendly_name": "晓萱", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoyanNeural", "friendly_name": "晓燕", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaoyouNeural", "friendly_name": "晓悠", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-XiaozhenNeural", "friendly_name": "晓真", "gender": "Female", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunhaoNeural", "friendly_name": "云浩", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunjieNeural", "friendly_name": "云杰", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunxuNeural", "friendly_name": "云旭", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunzeNeural", "friendly_name": "云泽", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "zh-CN-YunzheNeural", "friendly_name": "云哲", "gender": "Male", "locale": "zh-CN", "style_list": [], "sample_rate": "24000"}
                ],
                "ja-JP": [
                    # 日语角色 - 只有2个真正可用，其他都是假造的
                    {"short_name": "ja-JP-NanamiNeural", "friendly_name": "七海", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},  # 真正可用
                    {"short_name": "ja-JP-KeitaNeural", "friendly_name": "圭太", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},    # 真正可用
                    
                    # 假造的女性角色
                    {"short_name": "ja-JP-AoiNeural", "friendly_name": "碧衣", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-ShioriNeural", "friendly_name": "志織", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-MayukiNeural", "friendly_name": "真夕", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-AyumiNeural", "friendly_name": "歩美", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-HarukaNeural", "friendly_name": "春香", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-AyaNeural", "friendly_name": "彩", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-MaiNeural", "friendly_name": "舞", "gender": "Female", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    
                    # 假造的男性角色
                    {"short_name": "ja-JP-NaokiNeural", "friendly_name": "直紀", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-DaichiNeural", "friendly_name": "大智", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-IchiroNeural", "friendly_name": "一郎", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-MasaruNeural", "friendly_name": "将", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "ja-JP-TakehiroNeural", "friendly_name": "武弘", "gender": "Male", "locale": "ja-JP", "style_list": [], "sample_rate": "24000"}
                ],
                "en-US": [
                    {"short_name": "en-US-AriaNeural", "friendly_name": "Aria", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-GuyNeural", "friendly_name": "Guy", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-JennyNeural", "friendly_name": "Jenny", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-DavisNeural", "friendly_name": "Davis", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-AmberNeural", "friendly_name": "Amber", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-AnaNeural", "friendly_name": "Ana", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-AshleyNeural", "friendly_name": "Ashley", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-BrandonNeural", "friendly_name": "Brandon", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-ChristopherNeural", "friendly_name": "Christopher", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-CoraNeural", "friendly_name": "Cora", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-ElizabethNeural", "friendly_name": "Elizabeth", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-EricNeural", "friendly_name": "Eric", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-JacobNeural", "friendly_name": "Jacob", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-JaneNeural", "friendly_name": "Jane", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-JasonNeural", "friendly_name": "Jason", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-MichelleNeural", "friendly_name": "Michelle", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-MonicaNeural", "friendly_name": "Monica", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-NancyNeural", "friendly_name": "Nancy", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-RogerNeural", "friendly_name": "Roger", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-SaraNeural", "friendly_name": "Sara", "gender": "Female", "locale": "en-US", "style_list": [], "sample_rate": "24000"},
                    {"short_name": "en-US-TonyNeural", "friendly_name": "Tony", "gender": "Male", "locale": "en-US", "style_list": [], "sample_rate": "24000"}
                ]
            }
            
            # 保存到缓存
            self._voices_cache = voices_by_lang
            self._last_update = datetime.now()
            self.save_cache()
            
            config.logger.info(f"[OK] 已初始化Google TTS角色缓存，共{sum(len(voices) for voices in voices_by_lang.values())}个角色")
            return True
            
        except Exception as e:
            config.logger.error(f"[ERROR] 初始化角色缓存失败: {e}")
            return False
    
    def get_voices_by_language(self, lang_code: str) -> List[str]:
        """获取指定语言的角色列表"""
        voices = self._voices_cache.get(lang_code, [])
        return [voice['short_name'] for voice in voices]
    
    def is_voice_available(self, voice_name: str) -> bool:
        """检查角色是否可用"""
        # 首先检查日语角色（特殊处理）
        if voice_name.startswith('ja-JP-'):
            # 只有2个角色是真正可用的（1男1女）
            actually_available = ['ja-JP-NanamiNeural', 'ja-JP-KeitaNeural']
            return voice_name in actually_available
        
        # 其他语言使用缓存检查
        lang_code = '-'.join(voice_name.split('-')[:2]) if '-' in voice_name else 'en-US'
        available_voices = self.get_voices_by_language(lang_code)
        return voice_name in available_voices
    
    def detect_voice_gender(self, voice_name: str) -> str:
        """检测角色性别"""
        voice_lower = voice_name.lower()
        
        # 日语角色性别检测
        if voice_name.startswith('ja-JP-'):
            male_keywords = ['keita', 'naoki', 'daichi', 'ichiro', 'masaru', 'takehiro']
            female_keywords = ['nanami', 'aoi', 'shiori', 'mayuki', 'ayumi', 'haruka', 'aya', 'mai']
            
            for keyword in male_keywords:
                if keyword in voice_lower:
                    return 'male'
            for keyword in female_keywords:
                if keyword in voice_lower:
                    return 'female'
        
        # 通用性别检测
        male_keywords = ['male', 'man', 'guy', 'boy', 'david', 'john', 'mike']
        female_keywords = ['female', 'woman', 'girl', 'lady', 'sarah', 'emma', 'anna']
        
        for keyword in male_keywords:
            if keyword in voice_lower:
                return 'male'
        for keyword in female_keywords:
            if keyword in voice_lower:
                return 'female'
        
        # 默认返回女性（更常见）
        return 'female'
    
    def find_replacement_voice(self, original_voice: str, target_gender: str = None) -> Tuple[str, Dict[str, str]]:
        """查找替代角色并返回音调调整参数"""
        try:
            # 如果没有指定目标性别，从原角色检测
            if not target_gender:
                target_gender = self.detect_voice_gender(original_voice)
            
            # 日语角色特殊处理
            if original_voice.startswith('ja-JP-'):
                available_voices = self.available_japanese_voices.get(target_gender, [])
                if available_voices:
                    replacement_voice = available_voices[0]  # 使用第一个可用角色
                    
                    # 计算音调调整参数
                    pitch_adjustment = self._calculate_pitch_adjustment(original_voice, replacement_voice)
                    volume_adjustment = self._calculate_volume_adjustment(original_voice, replacement_voice)
                    
                    config.logger.info(f"[VOICE] 角色替换: {original_voice} -> {replacement_voice} (性别: {target_gender})")
                    config.logger.info(f"[VOICE] 音调调整: {pitch_adjustment}, 音量调整: {volume_adjustment}")
                    
                    return replacement_voice, {
                        'pitch': pitch_adjustment,
                        'volume': volume_adjustment,
                        'rate': '+0%'  # 保持语速不变
                    }
            
            # 其他语言使用缓存查找
            lang_code = '-'.join(original_voice.split('-')[:2]) if '-' in original_voice else 'en-US'
            voices = self._voices_cache.get(lang_code, [])
            
            if voices:
                # 按性别筛选
                gender_voices = [v for v in voices if v.get('gender', '').lower() == target_gender.lower()]
                if gender_voices:
                    replacement_voice = gender_voices[0]['short_name']
                    
                    # 计算音调调整参数
                    pitch_adjustment = self._calculate_pitch_adjustment(original_voice, replacement_voice)
                    volume_adjustment = self._calculate_volume_adjustment(original_voice, replacement_voice)
                    
                    return replacement_voice, {
                        'pitch': pitch_adjustment,
                        'volume': volume_adjustment,
                        'rate': '+0%'
                    }
            
            # 如果找不到合适的替代角色，使用默认角色
            default_voices = {
                'ja-JP': 'ja-JP-NanamiNeural' if target_gender == 'female' else 'ja-JP-KeitaNeural',
                'en-US': 'en-US-AriaNeural' if target_gender == 'female' else 'en-US-GuyNeural',
                'zh-CN': 'zh-CN-XiaoxiaoNeural' if target_gender == 'female' else 'zh-CN-YunxiNeural'
            }
            
            default_voice = default_voices.get(lang_code, 'en-US-AriaNeural')
            return default_voice, {'pitch': '+0Hz', 'volume': '+0%', 'rate': '+0%'}
            
        except Exception as e:
            config.logger.error(f"[ERROR] 查找替代角色失败: {e}")
            return 'ja-JP-NanamiNeural', {'pitch': '+0Hz', 'volume': '+0%', 'rate': '+0%'}
    
    def _calculate_pitch_adjustment(self, original_voice: str, replacement_voice: str) -> str:
        """计算音调调整参数"""
        try:
            # 基于角色名称特征计算音调差异
            original_lower = original_voice.lower()
            replacement_lower = replacement_voice.lower()
            
            # 日语角色音调调整逻辑
            if original_voice.startswith('ja-JP-') and replacement_voice.startswith('ja-JP-'):
                # 定义不同角色的基准音调特征（包括所有UI界面中的角色）
                pitch_features = {
                    # 女性角色
                    'nanami': 0,    # 七海 - 基准音调
                    'aoi': -4,      # 碧衣 - 较低
                    'shiori': 3,    # 志織 - 较高
                    'mayuki': 1,    # 真夕 - 稍高
                    'ayumi': 8,     # 歩美 - 高音调
                    'haruka': 6,    # 春香 - 较高
                    'aya': -3,      # 彩 - 稍低
                    'mai': 2,       # 舞 - 稍高
                    
                    # 男性角色
                    'keita': -2,    # 圭太 - 稍低
                    'naoki': -6,    # 直紀 - 更低
                    'daichi': 4,    # 大智 - 较高
                    'ichiro': -5,   # 一郎 - 较低
                    'masaru': -8,   # 将 - 更低
                    'takehiro': -10 # 武弘 - 更低
                }
                
                # 获取原角色和目标角色的音调特征
                orig_pitch = 0
                repl_pitch = 0
                
                for name, pitch in pitch_features.items():
                    if name in original_lower:
                        orig_pitch = pitch
                    if name in replacement_lower:
                        repl_pitch = pitch
                
                # 计算音调差异
                pitch_diff = orig_pitch - repl_pitch
                
                if pitch_diff > 0:
                    return f"+{pitch_diff * 2}Hz"  # 提高音调
                elif pitch_diff < 0:
                    return f"{pitch_diff * 2}Hz"   # 降低音调
                else:
                    return "+0Hz"
            
            # 通用音调调整（基于角色名长度和特征）
            orig_len = len(original_voice)
            repl_len = len(replacement_voice)
            
            if orig_len > repl_len + 3:
                return "+4Hz"  # 原角色名更长，可能音调更高
            elif repl_len > orig_len + 3:
                return "-4Hz"  # 目标角色名更长，可能音调更低
            else:
                # 如果角色名长度相近，基于角色名特征进行微调
                if 'female' in original_lower or 'woman' in original_lower:
                    return "+2Hz"  # 女性角色通常音调稍高
                elif 'male' in original_lower or 'man' in original_lower:
                    return "-2Hz"  # 男性角色通常音调稍低
                else:
                    return "+0Hz"
                    
        except Exception as e:
            config.logger.warning(f"[WARN] 音调计算失败: {e}")
            return "+0Hz"
    
    def _calculate_volume_adjustment(self, original_voice: str, replacement_voice: str) -> str:
        """计算音量调整参数"""
        try:
            # 基于角色特征计算音量差异
            original_lower = original_voice.lower()
            replacement_lower = replacement_voice.lower()
            
            # 日语角色音量调整逻辑
            if original_voice.startswith('ja-JP-') and replacement_voice.startswith('ja-JP-'):
                # 定义不同角色的音量特征（包括所有UI界面中的角色）
                volume_features = {
                    # 女性角色
                    'nanami': 0,    # 七海 - 基准音量
                    'aoi': -8,      # 碧衣 - 较低
                    'shiori': 6,    # 志織 - 较高
                    'mayuki': 2,    # 真夕 - 稍高
                    'ayumi': 12,    # 歩美 - 高音量
                    'haruka': 8,    # 春香 - 较高
                    'aya': -5,      # 彩 - 稍低
                    'mai': 4,       # 舞 - 稍高
                    
                    # 男性角色
                    'keita': -3,    # 圭太 - 稍低
                    'naoki': -12,   # 直紀 - 更低
                    'daichi': 8,    # 大智 - 较高
                    'ichiro': -8,   # 一郎 - 较低
                    'masaru': -15,  # 将 - 更低
                    'takehiro': -18 # 武弘 - 更低
                }
                
                # 获取原角色和目标角色的音量特征
                orig_volume = 0
                repl_volume = 0
                
                for name, volume in volume_features.items():
                    if name in original_lower:
                        orig_volume = volume
                    if name in replacement_lower:
                        repl_volume = volume
                
                # 计算音量差异
                volume_diff = orig_volume - repl_volume
                
                if volume_diff > 0:
                    return f"+{volume_diff}%"  # 提高音量
                elif volume_diff < 0:
                    return f"{volume_diff}%"   # 降低音量
                else:
                    return "+0%"
            
            # 通用音量调整（基于角色名特征）
            if 'female' in original_lower or 'woman' in original_lower:
                return "+3%"  # 女性角色通常音量稍高
            elif 'male' in original_lower or 'man' in original_lower:
                return "-3%"  # 男性角色通常音量稍低
            else:
                return "+0%"
                
        except Exception as e:
            config.logger.warning(f"[WARN] 音量计算失败: {e}")
            return "+0%"
    
    def find_similar_voice(self, voice_name: str, gender_preference: str = None) -> Optional[str]:
        """查找相似的可用角色"""
        lang_code = '-'.join(voice_name.split('-')[:2]) if '-' in voice_name else 'en-US'
        voices = self._voices_cache.get(lang_code, [])
        
        if not voices:
            return None
        
        # 优先匹配性别
        if gender_preference:
            gender_matched = [v for v in voices if v['gender'] == gender_preference]
            if gender_matched:
                return gender_matched[0]['short_name']
        
        # 返回第一个可用角色
        return voices[0]['short_name']
    
    def validate_and_repair_voice(self, voice_name: str) -> Tuple[str, bool]:
        """验证角色并自动修复"""
        try:
            # 检查缓存是否有效，无效则异步更新
            if not self.is_cache_valid():
                config.logger.info("[REFRESH] 角色缓存已过期，正在更新...")
                # 这里我们不能使用 await，所以先使用现有缓存，后台更新
                # asyncio.create_task(self.update_voices_cache()) # Google TTS不需要从API获取，直接使用硬编码
            
            # 检查角色是否可用
            if self.is_voice_available(voice_name):
                config.logger.info(f"[OK] 角色 {voice_name} 可用")
                return voice_name, False
            
            # 角色不可用，查找替代角色
            config.logger.warning(f"[WARN] 角色 {voice_name} 不可用，正在查找替代角色...")
            
            # 提取性别信息（从角色名推测）
            gender_hint = self.detect_voice_gender(voice_name)
            
            similar_voice = self.find_similar_voice(voice_name, gender_hint)
            
            if similar_voice:
                config.logger.info(f"[REFRESH] 已自动替换角色: {voice_name} -> {similar_voice}")
                return similar_voice, True
            else:
                # 使用默认角色
                lang_code = '-'.join(voice_name.split('-')[:2]) if '-' in voice_name else 'en-US'
                default_voices = {
                    'ja-JP': 'ja-JP-NanamiNeural',
                    'en-US': 'en-US-AriaNeural',
                    'zh-CN': 'zh-CN-XiaoxiaoNeural',
                    'ko-KR': 'ko-KR-SunHiNeural',
                    'fr-FR': 'fr-FR-DeniseNeural',
                    'de-DE': 'de-DE-KatjaNeural',
                    'es-ES': 'es-ES-ElviraNeural',
                    'it-IT': 'it-IT-ElsaNeural',
                    'ru-RU': 'ru-RU-SvetlanaNeural',
                    'pt-BR': 'pt-BR-FranciscaNeural'
                }
                
                default_voice = default_voices.get(lang_code, 'en-US-AriaNeural')
                config.logger.warning(f"[WARN] 使用默认角色: {voice_name} -> {default_voice}")
                return default_voice, True
                
        except Exception as e:
            config.logger.error(f"[ERROR] 角色验证失败: {e}")
            return 'en-US-AriaNeural', True
    
    def get_recommended_voices(self) -> Dict[str, List[str]]:
        """获取推荐的角色列表（UI显示用）"""
        recommended = {}
        
        for lang_code, voices in self._voices_cache.items():
            if not voices:
                continue
            
            # 每种语言推荐前6个角色（男女各3个）
            male_voices = [v['short_name'] for v in voices if v['gender'] == 'Male'][:3]
            female_voices = [v['short_name'] for v in voices if v['gender'] == 'Female'][:3]
            
            recommended[lang_code] = male_voices + female_voices
        
        return recommended

# 全局实例
google_voice_manager = GoogleVoiceManager()
