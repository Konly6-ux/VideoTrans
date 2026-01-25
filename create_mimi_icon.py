#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建 Mimi定制版 软件图标
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    """创建软件图标"""
    # 创建多种尺寸
    sizes = [256, 128, 64, 48, 32, 16]
    
    # 创建主图标 (256x256)
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 背景渐变效果 - 使用蓝紫色渐变
    for y in range(size):
        ratio = y / size
        r = int(52 + (155 - 52) * ratio)  # 从 #3498db 到 #9b59b6
        g = int(152 + (89 - 152) * ratio)
        b = int(219 + (182 - 219) * ratio)
        for x in range(size):
            # 圆角矩形区域
            margin = 20
            corner_radius = 50
            if margin <= x < size - margin and margin <= y < size - margin:
                # 检查是否在圆角区域内
                in_corner = False
                corners = [
                    (margin + corner_radius, margin + corner_radius),  # 左上
                    (size - margin - corner_radius, margin + corner_radius),  # 右上
                    (margin + corner_radius, size - margin - corner_radius),  # 左下
                    (size - margin - corner_radius, size - margin - corner_radius),  # 右下
                ]
                
                for cx, cy in corners:
                    dx = abs(x - cx)
                    dy = abs(y - cy)
                    if dx <= corner_radius and dy <= corner_radius:
                        if (x < cx and y < cy) or (x > cx and y < cy) or \
                           (x < cx and y > cy) or (x > cx and y > cy):
                            if dx * dx + dy * dy > corner_radius * corner_radius:
                                in_corner = True
                                break
                
                if not in_corner:
                    img.putpixel((x, y), (r, g, b, 255))
    
    # 绘制 "M" 字母
    try:
        # 尝试使用系统字体
        font = ImageFont.truetype("arial.ttf", 140)
    except:
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 140)
        except:
            font = ImageFont.load_default()
    
    # 绘制白色 "M"
    text = "M"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - 15
    
    # 添加阴影效果
    draw.text((x + 3, y + 3), text, fill=(0, 0, 0, 80), font=font)
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    # 添加小装饰 - 播放按钮三角形
    triangle_size = 30
    triangle_x = size // 2 + 50
    triangle_y = size // 2 + 50
    draw.polygon([
        (triangle_x, triangle_y - triangle_size // 2),
        (triangle_x, triangle_y + triangle_size // 2),
        (triangle_x + triangle_size, triangle_y)
    ], fill=(255, 255, 255, 200))
    
    # 保存为 PNG
    img.save('mimi_icon.png', 'PNG')
    print("[OK] 已创建 mimi_icon.png")
    
    # 创建 ICO 文件（包含多种尺寸）
    icons = []
    for s in sizes:
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)
    
    # 保存为 ICO
    icons[0].save('mimi_icon.ico', format='ICO', sizes=[(s, s) for s in sizes])
    print("[OK] 已创建 mimi_icon.ico")
    
    return True


def create_simple_icon():
    """创建简单的软件图标（不依赖复杂绘图）"""
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 绘制圆角矩形背景
    margin = 15
    radius = 45
    
    # 背景色 - 蓝色
    bg_color = (52, 152, 219, 255)  # #3498db
    
    # 绘制圆角矩形
    draw.rounded_rectangle(
        [margin, margin, size - margin, size - margin],
        radius=radius,
        fill=bg_color
    )
    
    # 绘制 "M" 字母
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 150)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 150)
        except:
            font = ImageFont.load_default()
    
    text = "M"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - 10
    
    # 白色文字
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    # 保存
    img.save('mimi_icon.png', 'PNG')
    print("[OK] 已创建 mimi_icon.png")
    
    # 创建多尺寸 ICO
    sizes = [256, 128, 64, 48, 32, 16]
    icons = [img.resize((s, s), Image.Resampling.LANCZOS) for s in sizes]
    icons[0].save('mimi_icon.ico', format='ICO', sizes=[(s, s) for s in sizes])
    print("[OK] 已创建 mimi_icon.ico")


if __name__ == "__main__":
    try:
        create_simple_icon()
    except Exception as e:
        print(f"[ERROR] 创建图标失败: {e}")
        import traceback
        traceback.print_exc()
