#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 新图标生成器
生成高质量的程序图标文件
"""

import os
from PIL import Image, ImageDraw, ImageFont
import math

def create_videotrans_icon():
    """创建VideoTrans程序图标"""
    print("[DESIGN] 创建VideoTrans程序图标...")
    
    # 创建不同尺寸的图标
    sizes = [16, 32, 48, 64, 128, 256]
    images = []
    
    for size in sizes:
        # 创建透明背景图像
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 计算尺寸参数
        center = size // 2
        radius = int(size * 0.4)
        
        # 绘制渐变圆形背景
        for r in range(radius, 0, -1):
            # 从深蓝到浅蓝的渐变
            alpha = int(255 * (r / radius))
            blue_intensity = int(100 + 155 * (1 - r / radius))
            color = (30, 144, blue_intensity, alpha)
            
            draw.ellipse(
                [center - r, center - r, center + r, center + r],
                fill=color
            )
        
        # 添加"VT"文字
        try:
            # 尝试使用系统字体
            font_size = max(8, size // 4)
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            # 使用默认字体
            font = ImageFont.load_default()
        
        text = "VT"
        
        # 计算文字位置（居中）
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = (size - text_width) // 2
        text_y = (size - text_height) // 2
        
        # 绘制白色文字
        draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255, 255))
        
        # 添加边框效果
        border_width = max(1, size // 32)
        draw.ellipse(
            [center - radius, center - radius, center + radius, center + radius],
            outline=(255, 255, 255, 180),
            width=border_width
        )
        
        images.append(img)
    
    # 保存为ICO文件
    images[0].save(
        "videotrans_icon.ico", 
        format='ICO', 
        sizes=[(size, size) for size in sizes]
    )
    print("[OK] 已创建 videotrans_icon.ico")
    
    # 也保存为PNG格式（用于其他用途）
    images[-1].save("videotrans_icon.png", format='PNG')
    print("[OK] 已创建 videotrans_icon.png")
    
    return True

def create_admin_icon():
    """创建管理工具图标"""
    print("[CONFIG] 创建管理工具图标...")
    
    # 创建不同尺寸的图标
    sizes = [16, 32, 48, 64, 128, 256]
    images = []
    
    for size in sizes:
        # 创建透明背景图像
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 计算尺寸参数
        center = size // 2
        radius = int(size * 0.4)
        
        # 绘制渐变圆形背景（橙色主题）
        for r in range(radius, 0, -1):
            alpha = int(255 * (r / radius))
            orange_intensity = int(100 + 155 * (1 - r / radius))
            color = (255, orange_intensity, 30, alpha)
            
            draw.ellipse(
                [center - r, center - r, center + r, center + r],
                fill=color
            )
        
        # 添加"AD"文字（Admin的缩写）
        try:
            font_size = max(8, size // 4)
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "AD"
        
        # 计算文字位置（居中）
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = (size - text_width) // 2
        text_y = (size - text_height) // 2
        
        # 绘制白色文字
        draw.text((text_x, text_y), text, font=font, fill=(255, 255, 255, 255))
        
        # 添加边框效果
        border_width = max(1, size // 32)
        draw.ellipse(
            [center - radius, center - radius, center + radius, center + radius],
            outline=(255, 255, 255, 180),
            width=border_width
        )
        
        images.append(img)
    
    # 保存为ICO文件
    images[0].save(
        "admin_tools_icon.ico", 
        format='ICO', 
        sizes=[(size, size) for size in sizes]
    )
    print("[OK] 已创建 admin_tools_icon.ico")
    
    # 也保存为PNG格式
    images[-1].save("admin_tools_icon.png", format='PNG')
    print("[OK] 已创建 admin_tools_icon.png")
    
    return True

def backup_old_icon():
    """备份旧图标文件"""
    if os.path.exists("icon.ico"):
        os.rename("icon.ico", "icon_old.ico")
        print("[PACKAGE] 已备份旧图标为 icon_old.ico")

def main():
    """主函数"""
    print("[START] VideoTrans 图标生成器")
    print("=" * 50)
    
    try:
        # 检查PIL库
        from PIL import Image, ImageDraw, ImageFont
        print("[OK] PIL库已安装")
    except ImportError:
        print("[ERROR] 需要安装PIL库: pip install Pillow")
        return False
    
    # 备份旧图标
    backup_old_icon()
    
    # 创建新图标
    if create_videotrans_icon() and create_admin_icon():
        # 将主程序图标设为默认图标
        if os.path.exists("videotrans_icon.ico"):
            # 复制为默认图标名称
            import shutil
            shutil.copy2("videotrans_icon.ico", "icon.ico")
            print("[OK] 已设置videotrans_icon.ico为默认图标")
        
        print("\n[SUCCESS] 图标创建完成！")
        print("📁 生成的文件:")
        print("  - videotrans_icon.ico (主程序图标)")
        print("  - videotrans_icon.png (主程序图标PNG版本)")
        print("  - admin_tools_icon.ico (管理工具图标)")
        print("  - admin_tools_icon.png (管理工具图标PNG版本)")
        print("  - icon.ico (默认图标，指向主程序图标)")
        
        return True
    else:
        print("[ERROR] 图标创建失败")
        return False

if __name__ == "__main__":
    main()