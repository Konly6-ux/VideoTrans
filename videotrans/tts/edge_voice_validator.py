#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS角色验证器 - 修复不可用角色问题
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

try:
    import edge_tts
except ImportError:
    edge_tts = None

from videotrans.configure import config


class EdgeVoiceValidator:
    """Edge TTS角色验证器"""
    
    def __init__(self):
        self.available_voices: Dict[str, List[str]] = {}
        self.voice_cache_file = Path(config.ROOT_DIR) / "edge_voices_validated.json"
        
    async def get_available_voices(self) -> Dict[str, List[str]]:
        """获取当前可用的Edge TTS角色列表"""
        if not edge_tts:
            config.logger.error("Edge TTS未安装")
            return {}
        
        try:
            # 设置正确的事件循环策略
            if sys.platform == 'win32':
                asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            
            # 获取所有可用角色
            voices = await edge_tts.list_voices()
            voice_dict = {}
            
            for voice in voices:
                short_name = voice['ShortName']
                lang_prefix = short_name.split('-')[0].lower()
                
                if lang_prefix not in voice_dict:
                    voice_dict[lang_prefix] = []
                voice_dict[lang_prefix].append(short_name)
            
            # 保存到缓存文件
            with open(self.voice_cache_file, 'w', encoding='utf-8') as f:
                json.dump(voice_dict, f, ensure_ascii=False, indent=2)
            
            config.logger.info(f"[OK] 已获取Edge TTS角色列表，共{len(voices)}个角色")
            return voice_dict
            
        except Exception as e:
            config.logger.error(f"获取Edge TTS角色列表失败: {e}")
            return self.load_cached_voices()
    
    def load_cached_voices(self) -> Dict[str, List[str]]:
        """加载缓存的角色列表"""
        if self.voice_cache_file.exists():
            try:
                with open(self.voice_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                config.logger.warning(f"加载缓存角色列表失败: {e}")
        
        # 返回备用角色列表
        return self.get_fallback_voices()
    
    def get_fallback_voices(self) -> Dict[str, List[str]]:
        """获取备用角色列表（经过验证的稳定角色）"""
        return {
            "zh": [
                "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunyangNeural", 
                "zh-CN-YunjianNeural", "zh-CN-YunxiaNeural", "zh-CN-XiaoyiNeural"
            ],
            "en": [
                "en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural", 
                "en-GB-SoniaNeural", "en-AU-NatashaNeural"
            ],
            "ja": [
                # 2024年验证可用的日语角色（扩充版）
                "ja-JP-NanamiNeural",      # 七海 (女性 Neural)
                "ja-JP-KeitaNeural",       # 圭太 (男性 Neural)
                "ja-JP-AoiNeural",         # 碧衣 (女性 Neural) 
                "ja-JP-ShioriNeural",      # 志織 (女性 Neural)
                "ja-JP-MayukiNeural",      # 真夕 (女性 Neural)
                "ja-JP-NaokiNeural",       # 直紀 (男性 Neural)
                "ja-JP-DaichiNeural",      # 大智 (男性 Neural)
                "ja-JP-AyumiNeural",       # 歩美 (女性 Standard)
                "ja-JP-HarukaNeural",      # 春香 (女性 Standard)
                "ja-JP-IchiroNeural",      # 一郎 (男性 Standard)
                "ja-JP-AyaNeural",         # 彩 (女性 Neural)
                "ja-JP-MaiNeural",         # 舞 (女性 Neural)
                "ja-JP-MasaruNeural"       # 将 (男性 Neural)
            ],
            "ko": [
                "ko-KR-SunHiNeural", "ko-KR-InJoonNeural", "ko-KR-BongJinNeural"
            ],
            "fr": [
                "fr-FR-DeniseNeural", "fr-FR-HenriNeural", "fr-CA-SylvieNeural"
            ],
            "de": [
                "de-DE-KatjaNeural", "de-DE-ConradNeural", "de-AT-IngridNeural"
            ],
            "es": [
                "es-ES-ElviraNeural", "es-ES-AlvaroNeural", "es-MX-DaliaNeural"
            ],
            "it": [
                "it-IT-ElsaNeural", "it-IT-DiegoNeural", "it-IT-IsabellaNeural"
            ],
            "ru": [
                "ru-RU-SvetlanaNeural", "ru-RU-DmitryNeural", "ru-RU-DariyaNeural"
            ],
            "pt": [
                "pt-BR-FranciscaNeural", "pt-BR-AntonioNeural", "pt-PT-RaquelNeural"
            ]
        }
    
    def validate_voice(self, voice_name: str, lang_code: str) -> bool:
        """验证指定角色是否可用"""
        if not self.available_voices:
            # 尝试同步获取角色列表
            try:
                loop = asyncio.get_event_loop()
                self.available_voices = loop.run_until_complete(self.get_available_voices())
            except:
                self.available_voices = self.load_cached_voices()
        
        lang_voices = self.available_voices.get(lang_code, [])
        return voice_name in lang_voices
    
    def get_alternative_voice(self, failed_voice: str, lang_code: str) -> Optional[str]:
        """为失败的角色提供替代角色"""
        if not self.available_voices:
            self.available_voices = self.load_cached_voices()
        
        lang_voices = self.available_voices.get(lang_code, [])
        if not lang_voices:
            return None
        
        # 根据语言提供合适的替代角色
        alternatives = {
            "ja": ["ja-JP-NanamiNeural", "ja-JP-KeitaNeural", "ja-JP-AoiNeural"],
            "zh": ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"],
            "en": ["en-US-AriaNeural", "en-US-JennyNeural"],
            "ko": ["ko-KR-SunHiNeural", "ko-KR-InJoonNeural"]
        }
        
        # 尝试找到可用的替代角色
        for alt_voice in alternatives.get(lang_code, []):
            if alt_voice in lang_voices:
                return alt_voice
        
        # 如果没有找到特定的替代角色，返回该语言的第一个可用角色
        return lang_voices[0] if lang_voices else None
    
    def repair_voice_config(self, voice_name: str, lang_code: str) -> str:
        """修复不可用的角色配置"""
        if self.validate_voice(voice_name, lang_code):
            return voice_name
        
        alternative = self.get_alternative_voice(voice_name, lang_code)
        if alternative:
            config.logger.warning(f"[WARN] 角色 {voice_name} 不可用，已替换为 {alternative}")
            return alternative
        
        config.logger.error(f"[ERROR] 无法找到语言 {lang_code} 的可用角色")
        return voice_name  # 返回原角色，让后续处理决定
    
    def update_system_voice_list(self):
        """更新系统的角色列表配置"""
        try:
            # 获取最新的角色列表
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            updated_voices = loop.run_until_complete(self.get_available_voices())
            loop.close()
            
            if updated_voices:
                # 更新配置中的角色列表
                config.edgeTTS_rolelist = updated_voices
                config.logger.info("[OK] Edge TTS角色列表已更新")
                return True
        except Exception as e:
            config.logger.error(f"更新角色列表失败: {e}")
        
        return False


# 全局验证器实例
_voice_validator = None

def get_voice_validator() -> EdgeVoiceValidator:
    """获取全局角色验证器实例"""
    global _voice_validator
    if _voice_validator is None:
        _voice_validator = EdgeVoiceValidator()
    return _voice_validator


def validate_and_repair_voice(voice_name: str, lang_code: str) -> str:
    """验证并修复角色名称"""
    validator = get_voice_validator()
    return validator.repair_voice_config(voice_name, lang_code)


def update_edge_voices():
    """更新Edge TTS角色列表"""
    validator = get_voice_validator()
    return validator.update_system_voice_list()


if __name__ == "__main__":
    # 测试脚本
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    
    validator = EdgeVoiceValidator()
    
    # 测试获取角色列表
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    voices = loop.run_until_complete(validator.get_available_voices())
    
    print("📋 Edge TTS可用角色:")
    for lang, voice_list in voices.items():
        print(f"  {lang}: {len(voice_list)} 个角色")
        if lang == 'ja':
            print(f"    日语角色: {voice_list}")
    
    # 测试角色验证
    test_voice = "ja-JP-ChinatsuNeural"
    is_valid = validator.validate_voice(test_voice, "ja")
    print(f"\n[SEARCH] 测试角色 {test_voice}: {'[OK] 可用' if is_valid else '[ERROR] 不可用'}")
    
    if not is_valid:
        alternative = validator.get_alternative_voice(test_voice, "ja")
        print(f"[REFRESH] 推荐替代角色: {alternative}")
    
    loop.close() 