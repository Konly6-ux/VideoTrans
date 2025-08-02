#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
并发配置管理
支持智能回退机制
"""

import os
import json
from pathlib import Path
import time

class ConcurrencyConfig:
    """并发配置管理器"""
    
    def __init__(self, config_file="concurrency_config.json"):
        self.config_file = Path(config_file)
        self.default_config = {
            "current_concurrency": 5,
            "max_concurrency": 10,
            "min_concurrency": 3,
            "error_threshold": 0.3,  # 30%错误率阈值
            "success_threshold": 0.8,  # 80%成功率阈值
            "auto_fallback": True,
            "performance_history": [],
            "last_error_rate": 0.0,
            "last_success_rate": 1.0
        }
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return self.default_config.copy()
        else:
            return self.default_config.copy()
    
    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置失败: {e}")
    
    def get_concurrency(self):
        """获取当前并发数"""
        return self.config["current_concurrency"]
    
    def set_concurrency(self, value):
        """设置并发数"""
        if self.config["min_concurrency"] <= value <= self.config["max_concurrency"]:
            self.config["current_concurrency"] = value
            self.save_config()
            return True
        return False
    
    def record_performance(self, success_count, total_count, processing_time):
        """记录性能数据"""
        if total_count > 0:
            success_rate = success_count / total_count
            error_rate = 1 - success_rate
            
            performance_data = {
                "timestamp": time.time(),
                "concurrency": self.config["current_concurrency"],
                "success_rate": success_rate,
                "error_rate": error_rate,
                "processing_time": processing_time,
                "total_count": total_count
            }
            
            self.config["performance_history"].append(performance_data)
            self.config["last_error_rate"] = error_rate
            self.config["last_success_rate"] = success_rate
            
            # 保持历史记录在合理范围内
            if len(self.config["performance_history"]) > 100:
                self.config["performance_history"] = self.config["performance_history"][-50:]
            
            self.save_config()
            
            # 检查是否需要自动回退
            if self.config["auto_fallback"]:
                self.check_auto_fallback()
    
    def check_auto_fallback(self):
        """检查是否需要自动回退"""
        current_concurrency = self.config["current_concurrency"]
        error_rate = self.config["last_error_rate"]
        success_rate = self.config["last_success_rate"]
        
        # 如果错误率过高，降低并发数
        if error_rate > self.config["error_threshold"]:
            if current_concurrency > self.config["min_concurrency"]:
                new_concurrency = max(self.config["min_concurrency"], current_concurrency - 1)
                self.set_concurrency(new_concurrency)
                print(f"⚠️  错误率过高({error_rate:.1%})，自动降低并发数到{new_concurrency}")
                return True
        
        # 如果成功率很高且当前并发数较低，可以尝试提高并发数
        elif success_rate > self.config["success_threshold"] and current_concurrency < self.config["max_concurrency"]:
            new_concurrency = min(self.config["max_concurrency"], current_concurrency + 1)
            self.set_concurrency(new_concurrency)
            print(f"✅ 成功率良好({success_rate:.1%})，自动提高并发数到{new_concurrency}")
            return True
        
        return False
    
    def get_recommended_concurrency(self):
        """获取推荐的并发数"""
        # 基于历史数据推荐
        if not self.config["performance_history"]:
            return 5  # 默认推荐
        
        # 分析历史数据
        recent_data = self.config["performance_history"][-10:]  # 最近10次
        if not recent_data:
            return 5
        
        # 找到最佳性能的并发数
        best_concurrency = 5
        best_score = 0
        
        for data in recent_data:
            # 计算综合得分（成功率 * 速度）
            score = data["success_rate"] * (1 / data["processing_time"])
            if score > best_score:
                best_score = score
                best_concurrency = data["concurrency"]
        
        return best_concurrency
    
    def reset_to_default(self):
        """重置到默认设置"""
        self.config = self.default_config.copy()
        self.save_config()
        print("✅ 已重置到默认设置")

# 全局配置实例
concurrency_config = ConcurrencyConfig()

def get_optimal_concurrency():
    """获取最优并发数"""
    return concurrency_config.get_recommended_concurrency()

def record_tts_performance(success_count, total_count, processing_time):
    """记录TTS性能数据"""
    concurrency_config.record_performance(success_count, total_count, processing_time)

if __name__ == "__main__":
    print("🔧 并发配置管理工具")
    print("=" * 30)
    
    print(f"当前并发数: {concurrency_config.get_concurrency()}")
    print(f"推荐并发数: {concurrency_config.get_recommended_concurrency()}")
    print(f"自动回退: {'启用' if concurrency_config.config['auto_fallback'] else '禁用'}")
    
    print(f"\n📊 性能历史:")
    for data in concurrency_config.config["performance_history"][-5:]:
        print(f"  并发{data['concurrency']}: 成功率{data['success_rate']:.1%}, 耗时{data['processing_time']:.1f}s") 