#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版版本信息
"""

SOFTWARE_NAME = "Mimi定制版"
VERSION = "1.0"
BUILD_DATE = "2025-01-18"
DESCRIPTION = "专业的视频翻译配音软件"

def get_version_info():
    """获取版本信息"""
    return {
        "software_name": SOFTWARE_NAME,
        "version": VERSION,
        "build_date": BUILD_DATE,
        "description": DESCRIPTION
    }

def get_full_version():
    """获取完整版本号"""
    return f"{SOFTWARE_NAME} {VERSION}"

if __name__ == "__main__":
    print(f"软件名称: {SOFTWARE_NAME}")
    print(f"版本号: {VERSION}")
    print(f"构建日期: {BUILD_DATE}")
    print(f"描述: {DESCRIPTION}")
