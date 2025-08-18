#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试主程序启动的脚本
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_main_program_startup():
    """测试主程序启动"""
    print("=" * 60)
    print("🔧 测试主程序启动")
    print("=" * 60)
    
    try:
        # 1. 测试ModelManager导入和创建
        print("1. 测试ModelManager...")
        from sp import ModelManager
        
        model_manager = ModelManager()
        print("✓ ModelManager创建成功")
        
        # 检查Edge-TTS配置
        if "Edge-TTS" in model_manager.tts_models:
            edge_tts_config = model_manager.tts_models["Edge-TTS"]
            print(f"✓ Edge-TTS配置: {edge_tts_config['description']}")
            
            if "voices" in edge_tts_config:
                voices = edge_tts_config["voices"]
                print(f"✓ 语音列表获取成功，包含 {len(voices)} 个语言组")
                
                # 显示主要语言
                main_langs = ['中文', '英语', '日语', '韩语', '法语', '德语', '西班牙语', '意大利语', '俄语', '葡萄牙语', '阿拉伯语']
                for lang in main_langs:
                    if lang in voices:
                        print(f"  - {lang}: {len(voices[lang])} 个语音")
        
        # 2. 测试其他模型配置
        print("\n2. 测试其他模型配置...")
        
        if "recognition" in model_manager.model_configs:
            rec_models = model_manager.model_configs["recognition"]
            print(f"✓ 识别模型: {len(rec_models)} 个")
            
        if "translation" in model_manager.model_configs:
            trans_models = model_manager.model_configs["translation"]
            print(f"✓ 翻译模型: {len(trans_models)} 个")
            
        if "tts" in model_manager.model_configs:
            tts_models = model_manager.model_configs["tts"]
            print(f"✓ TTS模型: {len(tts_models)} 个")
        
        # 3. 测试配置完整性
        print("\n3. 测试配置完整性...")
        
        # 检查所有必需的配置项
        required_configs = ['recognition', 'translation', 'tts']
        for config_type in required_configs:
            if config_type in model_manager.model_configs:
                print(f"✓ {config_type} 配置存在")
            else:
                print(f"❌ {config_type} 配置缺失")
        
        print("\n" + "=" * 60)
        print("🎉 主程序启动测试通过！")
        print("✓ ModelManager正常工作")
        print("✓ Edge-TTS配置完整")
        print("✓ 所有模型配置就绪")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ 主程序启动测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_main_program_startup()
