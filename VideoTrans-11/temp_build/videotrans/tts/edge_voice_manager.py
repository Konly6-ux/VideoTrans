#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS角色管理器 - 提供实时角色验证和修复
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

try:
    import edge_tts
except ImportError:
    edge_tts = None

from videotrans.configure import config

class EdgeVoiceManager:
    """Edge TTS角色管理器"""
    
    def __init__(self):
        self.cache_file = Path(config.ROOT_DIR) / "edge_voices_cache.json"
        self.cache_duration = timedelta(hours=24)  # 缓存24小时
        self._voices_cache = {}
        self._last_update = None
        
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
                    
                config.logger.info(f"[OK] 已加载Edge TTS角色缓存，共 {sum(len(v) for v in self._voices_cache.values())} 个角色")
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
                
            config.logger.info(f"💾 已保存Edge TTS角色缓存")
        except Exception as e:
            config.logger.error(f"[ERROR] 保存角色缓存失败: {e}")
    
    def is_cache_valid(self) -> bool:
        """检查缓存是否有效"""
        if not self._last_update or not self._voices_cache:
            return False
        
        return datetime.now() - self._last_update < self.cache_duration
    
    async def fetch_voices_from_edge(self) -> Dict[str, List[Dict]]:
        """从Edge TTS获取最新角色列表"""
        if not edge_tts:
            config.logger.error("[ERROR] Edge TTS未安装")
            return {}
        
        try:
            # 设置事件循环策略（Windows兼容）
            if sys.platform == 'win32':
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            
            config.logger.info("[SEARCH] 正在从Edge TTS获取最新角色列表...")
            voices = await edge_tts.list_voices()
            
            # 按语言分组
            voices_by_lang = {}
            
            for voice in voices:
                short_name = voice['ShortName']
                lang_code = '-'.join(short_name.split('-')[:2])  # 如 ja-JP
                
                if lang_code not in voices_by_lang:
                    voices_by_lang[lang_code] = []
                
                voices_by_lang[lang_code].append({
                    'short_name': short_name,
                    'friendly_name': voice.get('FriendlyName', short_name),
                    'gender': voice.get('Gender', 'Unknown'),
                    'locale': voice.get('Locale', lang_code)
                })
            
            config.logger.info(f"[OK] 成功获取 {sum(len(v) for v in voices_by_lang.values())} 个Edge TTS角色")
            return voices_by_lang
            
        except Exception as e:
            config.logger.error(f"[ERROR] 获取Edge TTS角色列表失败: {e}")
            return {}
    
    async def update_voices_cache(self) -> bool:
        """更新角色缓存"""
        try:
            voices_by_lang = await self.fetch_voices_from_edge()
            
            if voices_by_lang:
                self._voices_cache = voices_by_lang
                self._last_update = datetime.now()
                self.save_cache()
                return True
            
            return False
            
        except Exception as e:
            config.logger.error(f"[ERROR] 更新角色缓存失败: {e}")
            return False
    
    def get_voices_by_language(self, lang_code: str) -> List[str]:
        """获取指定语言的角色列表"""
        voices = self._voices_cache.get(lang_code, [])
        return [voice['short_name'] for voice in voices]
    
    def is_voice_available(self, voice_name: str) -> bool:
        """检查角色是否可用"""
        lang_code = '-'.join(voice_name.split('-')[:2]) if '-' in voice_name else 'en-US'
        available_voices = self.get_voices_by_language(lang_code)
        return voice_name in available_voices
    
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
                asyncio.create_task(self.update_voices_cache())
            
            # 检查角色是否可用
            if self.is_voice_available(voice_name):
                config.logger.info(f"[OK] 角色 {voice_name} 可用")
                return voice_name, False
            
            # 角色不可用，查找替代角色
            config.logger.warning(f"[WARN] 角色 {voice_name} 不可用，正在查找替代角色...")
            
            # 提取性别信息（从角色名推测）
            gender_hint = 'Male' if any(keyword in voice_name.lower() for keyword in ['male', 'man', 'guy', 'daichi', 'keita', 'naoki']) else 'Female'
            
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
edge_voice_manager = EdgeVoiceManager() 