# Windows系统funasr配置
# 由于funasr在Windows系统上安装困难，已跳过相关检查

import platform

def should_skip_funasr():
    """判断是否应该跳过funasr检查"""
    return platform.system() == "Windows"

def get_funasr_status():
    """获取funasr状态"""
    if should_skip_funasr():
        return {
            'available': False,
            'reason': 'Windows系统兼容性问题',
            'skip_check': True
        }
    
    try:
        import funasr
        return {
            'available': True,
            'reason': '已安装',
            'skip_check': False
        }
    except ImportError:
        return {
            'available': False,
            'reason': '未安装',
            'skip_check': False
        }
