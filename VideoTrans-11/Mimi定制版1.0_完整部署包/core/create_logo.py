#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建Mimi定制版Logo
生成多种格式的Logo文件
"""

import os
from PIL import Image, ImageDraw, ImageFont
import base64

def create_logo():
    """创建Mimi定制版Logo"""
    print("[DESIGN] 开始创建Mimi定制版Logo...")
    
    # 创建不同尺寸的Logo
    sizes = {
        "icon": (32, 32),
        "small": (64, 64),
        "medium": (128, 128),
        "large": (256, 256),
        "banner": (512, 128)
    }
    
    for name, size in sizes.items():
        create_logo_image(name, size)
    
    # 创建ico文件
    create_ico_file()
    
    # 创建启动画面
    create_splash_screen()
    
    print("[OK] Logo创建完成！")

def create_logo_image(name, size):
    """创建指定尺寸的Logo"""
    width, height = size
    
    # 创建图像
    if name == "banner":
        # 横幅样式
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 渐变背景
        for y in range(height):
            color = int(255 * (1 - y / height))
            draw.rectangle([0, y, width, y+1], fill=(color//3, color//2, color, 255))
        
        # 添加文字
        try:
            font_size = min(width // 8, height // 2)
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "Mimi定制版"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        # 文字阴影
        draw.text((x+2, y+2), text, font=font, fill=(0, 0, 0, 128))
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
        
        # 添加版本号
        version_text = "v1.0"
        try:
            version_font = ImageFont.truetype("arial.ttf", font_size // 3)
        except:
            version_font = ImageFont.load_default()
        
        v_bbox = draw.textbbox((0, 0), version_text, font=version_font)
        v_width = v_bbox[2] - v_bbox[0]
        v_x = width - v_width - 10
        v_y = height - font_size // 2 - 10
        
        draw.text((v_x, v_y), version_text, font=version_font, fill=(255, 255, 0, 255))
        
    else:
        # 图标样式
        img = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 圆形背景
        margin = width // 8
        circle_bbox = [margin, margin, width - margin, height - margin]
        
        # 渐变圆形
        center_x, center_y = width // 2, height // 2
        radius = (width - 2 * margin) // 2
        
        for r in range(radius, 0, -1):
            alpha = int(255 * (r / radius))
            color = (alpha//3, alpha//2, alpha, alpha)
            draw.ellipse([center_x-r, center_y-r, center_x+r, center_y+r], 
                        fill=color, outline=color)
        
        # 添加文字
        try:
            font_size = min(width // 4, height // 4)
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "M"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        # 文字
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
    
    # 保存文件
    filename = f"logo_{name}.png"
    img.save(filename, "PNG")
    print(f"[OK] 已创建 {filename} ({width}x{height})")

def create_ico_file():
    """创建ico文件"""
    print("[AIM] 创建ico文件...")
    
    # 创建不同尺寸的图标
    sizes = [16, 32, 48, 64, 128, 256]
    images = []
    
    for size in sizes:
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 圆形背景
        margin = size // 8
        center_x, center_y = size // 2, size // 2
        radius = (size - 2 * margin) // 2
        
        # 渐变圆形
        for r in range(radius, 0, -1):
            alpha = int(255 * (r / radius))
            color = (alpha//3, alpha//2, alpha, alpha)
            draw.ellipse([center_x-r, center_y-r, center_x+r, center_y+r], 
                        fill=color, outline=color)
        
        # 添加文字
        try:
            font_size = min(size // 4, size // 4)
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        text = "M"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (size - text_width) // 2
        y = (size - text_height) // 2
        
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
        
        images.append(img)
    
    # 保存为ico文件
    images[0].save("icon.ico", format='ICO', sizes=[(size, size) for size in sizes])
    print("[OK] 已创建 icon.ico")

def create_splash_screen():
    """创建启动画面"""
    print("🖼️ 创建启动画面...")
    
    # 创建启动画面
    width, height = 800, 400
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 渐变背景
    for y in range(height):
        color = int(255 * (1 - y / height))
        draw.rectangle([0, y, width, y+1], fill=(color//4, color//3, color//2, 255))
    
    # 添加Logo
    logo_size = 120
    logo_x = 50
    logo_y = (height - logo_size) // 2
    
    # 绘制Logo圆形
    draw.ellipse([logo_x, logo_y, logo_x + logo_size, logo_y + logo_size], 
                fill=(100, 150, 200, 255), outline=(255, 255, 255, 255), width=3)
    
    # Logo文字
    try:
        logo_font = ImageFont.truetype("arial.ttf", logo_size // 2)
    except:
        logo_font = ImageFont.load_default()
    
    logo_text = "M"
    logo_bbox = draw.textbbox((0, 0), logo_text, font=logo_font)
    logo_text_width = logo_bbox[2] - logo_bbox[0]
    logo_text_height = logo_bbox[3] - logo_bbox[1]
    
    logo_text_x = logo_x + (logo_size - logo_text_width) // 2
    logo_text_y = logo_y + (logo_size - logo_text_height) // 2
    
    draw.text((logo_text_x, logo_text_y), logo_text, font=logo_font, fill=(255, 255, 255, 255))
    
    # 主标题
    try:
        title_font = ImageFont.truetype("arial.ttf", 48)
    except:
        title_font = ImageFont.load_default()
    
    title_text = "Mimi定制版"
    title_bbox = draw.textbbox((0, 0), title_text, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_height = title_bbox[3] - title_bbox[1]
    
    title_x = logo_x + logo_size + 50
    title_y = (height - title_height) // 2 - 30
    
    draw.text((title_x, title_y), title_text, font=title_font, fill=(255, 255, 255, 255))
    
    # 副标题
    try:
        subtitle_font = ImageFont.truetype("arial.ttf", 24)
    except:
        subtitle_font = ImageFont.load_default()
    
    subtitle_text = "专业的视频翻译配音软件"
    subtitle_bbox = draw.textbbox((0, 0), subtitle_text, font=subtitle_font)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    
    subtitle_x = title_x
    subtitle_y = title_y + title_height + 20
    
    draw.text((subtitle_x, subtitle_y), subtitle_text, font=subtitle_font, fill=(200, 200, 200, 255))
    
    # 版本号
    version_text = "Version 1.0"
    version_bbox = draw.textbbox((0, 0), version_text, font=subtitle_font)
    version_width = version_bbox[2] - version_bbox[0]
    
    version_x = width - version_width - 50
    version_y = height - 50
    
    draw.text((version_x, version_y), version_text, font=subtitle_font, fill=(150, 150, 150, 255))
    
    # 保存启动画面
    img.save("splash_screen.png", "PNG")
    print("[OK] 已创建 splash_screen.png")

def create_base64_logo():
    """创建Base64编码的Logo（用于嵌入代码）"""
    print("[CONFIG] 创建Base64编码Logo...")
    
    # 读取小图标
    with open("logo_small.png", "rb") as f:
        logo_data = f.read()
    
    # 转换为Base64
    base64_data = base64.b64encode(logo_data).decode('utf-8')
    
    # 创建Python代码
    logo_code = f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版Logo数据
"""

LOGO_BASE64 = """{base64_data}"""

def get_logo_data():
    """获取Logo数据"""
    import base64
    return base64.b64decode(LOGO_BASE64)

def save_logo_to_file(filename):
    """保存Logo到文件"""
    with open(filename, 'wb') as f:
        f.write(get_logo_data())
'''
    
    with open("logo_data.py", 'w', encoding='utf-8') as f:
        f.write(logo_code)
    
    print("[OK] 已创建 logo_data.py")

def main():
    """主函数"""
    print("[DESIGN] 开始创建Mimi定制版Logo")
    print("=" * 50)
    
    # 1. 创建不同尺寸的Logo
    create_logo()
    
    # 2. 创建ico文件
    create_ico_file()
    
    # 3. 创建启动画面
    create_splash_screen()
    
    # 4. 创建Base64编码Logo
    create_base64_logo()
    
    print("\n[SUCCESS] Logo创建完成！")
    print("📋 创建的文件：")
    print("   [OK] logo_icon.png (32x32)")
    print("   [OK] logo_small.png (64x64)")
    print("   [OK] logo_medium.png (128x128)")
    print("   [OK] logo_large.png (256x256)")
    print("   [OK] logo_banner.png (512x128)")
    print("   [OK] icon.ico (多尺寸)")
    print("   [OK] splash_screen.png (启动画面)")
    print("   [OK] logo_data.py (Base64编码)")
    print("\n[TIP] 下一步：")
    print("   1. 运行exe打包脚本")
    print("   2. 创建安装程序")
    print("   3. 测试软件功能")

if __name__ == "__main__":
    main() 