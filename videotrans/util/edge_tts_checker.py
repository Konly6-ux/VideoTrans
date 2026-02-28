#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 检测器（用户端）
只检测 edge-tts 是否可用，不进行自动更新
"""

import os
import sys
import asyncio
import tempfile
from typing import Tuple

class EdgeTTSChecker:
    """Edge TTS 检测器"""
    
    @staticmethod
    async def test_edge_tts_async(timeout: int = 10) -> Tuple[bool, str]:
        """异步测试 Edge TTS 是否可用"""
        try:
            # 清除代理
            for k in ['HTTP_PROXY','HTTPS_PROXY','http_proxy','https_proxy','ALL_PROXY','all_proxy']:
                os.environ.pop(k, None)
            os.environ['NO_PROXY'] = '*'
            os.environ['no_proxy'] = '*'
            
            # 导入 edge_tts
            import edge_tts
            
            # 获取版本信息
            try:
                version = edge_tts.__version__
            except AttributeError:
                try:
                    from importlib.metadata import version as get_version
                    version = get_version('edge-tts')
                except Exception:
                    version = "Unknown"
            
            # 测试语音合成
            communicate = edge_tts.Communicate("test", voice="en-US-AriaNeural")
            
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            
            try:
                await asyncio.wait_for(communicate.save(temp_file), timeout=timeout)
                
                if os.path.exists(temp_file) and os.path.getsize(temp_file) > 100:
                    return True, f"Edge TTS 可用 (版本: {version})"
                else:
                    return False, "生成的音频文件无效"
            finally:
                if os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
        
        except ImportError as e:
            return False, f"Edge TTS 模块未安装: {str(e)}"
        except Exception as e:
            error_msg = str(e)
            
            # 分析错误类型
            if "403" in error_msg or "Forbidden" in error_msg:
                return False, "Edge TTS 服务不可用（403 错误）\n\n可能原因：\n1. Microsoft 服务端限制\n2. 网络连接问题\n3. 需要更新 Edge TTS 版本\n\n建议：\n1. 切换到其他 TTS 服务\n2. 联系开发者获取更新"
            elif "503" in error_msg or "Service Unavailable" in error_msg:
                return False, "Edge TTS 服务暂时不可用（503 错误）\n\n建议：\n1. 等待 10-30 分钟后重试\n2. 切换到其他 TTS 服务"
            elif "timeout" in error_msg.lower():
                return False, "Edge TTS 连接超时\n\n可能原因：\n1. 网络连接不稳定\n2. 防火墙阻止\n\n建议：\n1. 检查网络连接\n2. 检查防火墙设置"
            else:
                return False, f"Edge TTS 测试失败: {error_msg[:200]}"
    
    @staticmethod
    def test_edge_tts(timeout: int = 10) -> Tuple[bool, str]:
        """同步测试 Edge TTS 是否可用"""
        try:
            return asyncio.run(EdgeTTSChecker.test_edge_tts_async(timeout))
        except Exception as e:
            return False, f"Edge TTS 测试异常: {str(e)}"
    
    @staticmethod
    def get_version() -> str:
        """获取 Edge TTS 版本"""
        try:
            import edge_tts
            try:
                return edge_tts.__version__
            except AttributeError:
                try:
                    from importlib.metadata import version
                    return version('edge-tts')
                except Exception:
                    return "Unknown"
        except ImportError:
            return "Not Installed"


# 便捷函数
def check_edge_tts_available(timeout: int = 10) -> Tuple[bool, str]:
    """检查 Edge TTS 是否可用（便捷函数）"""
    return EdgeTTSChecker.test_edge_tts(timeout)


def get_edge_tts_version() -> str:
    """获取 Edge TTS 版本（便捷函数）"""
    return EdgeTTSChecker.get_version()


if __name__ == "__main__":
    print("=" * 70)
    print("Edge TTS 检测器")
    print("=" * 70)
    print()
    
    print("🔍 检测 Edge TTS 版本...")
    version = get_edge_tts_version()
    print(f"   版本: {version}")
    print()
    
    print("🔍 测试 Edge TTS 可用性...")
    is_available, message = check_edge_tts_available(timeout=10)
    
    if is_available:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    
    print()
    print("=" * 70)
    input("按回车键退出...")
