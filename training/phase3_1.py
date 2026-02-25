# -*- coding: UTF-8 -*-
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
import os
import setting

# ================================================

def get_random_font(fonts_dir, handwrite_only=True):
    """获取随机字体，优先手写体"""
    font_files = []
    for f in os.listdir(fonts_dir):
        if f.endswith(('.ttf', '.otf')):
            # 优先选择名称包含"hand"或"script"的手写体字体
            if handwrite_only and ('hand' in f.lower() or 'script' in f.lower() or 'write' in f.lower()):
                font_files.append(os.path.join(fonts_dir, f))
            elif not handwrite_only:
                font_files.append(os.path.join(fonts_dir, f))

    if not font_files:
        # 如果没有找到手写体，使用所有字体
        for f in os.listdir(fonts_dir):
            if f.endswith(('.ttf', '.otf')):
                font_files.append(os.path.join(fonts_dir, f))

    if font_files:
        return random.choice(font_files)
    else:
        return None


def random_ink_color():
    """生成随机的墨水颜色"""
    colors = [
        (0, 0, 0),  # 黑色
        (30, 30, 100),  # 深蓝色
        (70, 40, 10),  # 深棕色
        (50, 50, 50),  # 深灰色
        (20, 80, 20),  # 深绿色
        (100, 0, 50)  # 深紫色
    ]
    base_color = random.choice(colors)

    # 添加随机偏移
    return (
        min(255, max(0, base_color[0] + random.randint(-20, 20))),
        min(255, max(0, base_color[1] + random.randint(-20, 20))),
        min(255, max(0, base_color[2] + random.randint(-20, 20)))
    )


def random_paper_color():
    """生成随机的纸张颜色"""
    colors = [
        (245, 240, 230),  # 米白色
        (250, 245, 235),  # 象牙白
        (240, 235, 225),  # 旧纸张色
        (235, 230, 220),  # 浅黄色
        (230, 225, 215),  # 泛黄纸张
        (242, 237, 227)  # 羊皮纸色
    ]
    return random.choice(colors)


def apply_paper_texture(image, texture_dir):
    """应用纸张纹理效果"""
    if os.path.exists(texture_dir) and os.listdir(texture_dir):
        # 如果有纹理图片，随机选择一张
        textures = [f for f in os.listdir(texture_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
        if textures:
            texture_path = os.path.join(texture_dir, random.choice(textures))
            texture = Image.open(texture_path).convert('RGBA')
            texture = texture.resize(image.size)

            # 创建混合图像
            blended = Image.blend(image.convert('RGBA'), texture, alpha=0.3)
            return blended.convert('RGB')

    # 如果没有纹理图片，创建简单的纸张纹理
    draw = ImageDraw.Draw(image)
    width, height = image.size

    # 添加微弱的水平线（模拟纸张纹理）
    for y in range(0, height, 4):
        alpha = random.randint(5, 20)
        line_color = (200 + random.randint(-10, 10),
                      200 + random.randint(-10, 10),
                      200 + random.randint(-10, 10))
        draw.line([(0, y), (width, y)], fill=line_color, width=1)

    # 添加随机噪点
    for _ in range(100):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        alpha = random.randint(5, 20)
        color = (200 + random.randint(-30, 30),
                 200 + random.randint(-30, 30),
                 200 + random.randint(-30, 30))
        draw.point((x, y), fill=color)

    return image


def apply_ink_bleed(char_image):
    """应用墨水晕染效果"""
    # 轻微模糊
    char_image = char_image.filter(ImageFilter.GaussianBlur(radius=0.8))

    # 创建边缘扩散效果
    width, height = char_image.size
    pixels = char_image.load()

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 50:  # 如果是非透明区域
                # 随机向下和向右扩散像素
                if y < height - 1 and random.random() > 0.7:
                    pixels[x, y + 1] = (r, g, b, min(255, a + 30))
                if x < width - 1 and random.random() > 0.7:
                    pixels[x + 1, y] = (r, g, b, min(255, a + 30))

    return char_image


def generate_captcha_text(char_set, length=None, min_=4, max_=8):
    """生成随机文本数据"""
    if length is None:
        length = random.randint(min_, max_)
    return ''.join(random.choice(char_set) for _ in range(length))


def generate_handwriting_captcha(img_width, img_height, fonts_dir, texture_dir, data, min_=4, max_=8):
    """生成手写风格验证码图像"""
    # 创建纸张背景
    paper_color = random_paper_color()
    image = Image.new('RGB', (img_width, img_height), paper_color)
    draw = ImageDraw.Draw(image)

    # 应用纸张纹理
    image = apply_paper_texture(image, texture_dir)
    draw = ImageDraw.Draw(image)

    # 生成验证码文本
    captcha_text = generate_captcha_text(data, min_=min_, max_=max_)
    num_chars = len(captcha_text)

    # 获取手写字体
    font_path = get_random_font(fonts_dir)
    if font_path:
        # 根据字符数量调整字体大小
        font_size = int(min(img_height * 0.7, img_width / num_chars * 1.5))
        font_size = max(24, min(font_size, 48))  # 限制在24-48之间
        font = ImageFont.truetype(font_path, font_size)
    else:
        # 使用默认字体（不太可能发生）
        font = ImageFont.load_default()
        font_size = 20

    # 计算字符间距和起始位置
    char_width_total = 0
    char_widths = []
    for char in captcha_text:
        if font_path:
            bbox = font.getbbox(char)
            char_width = bbox[2] - bbox[0]
        else:
            char_width = font_size
        char_widths.append(char_width)
        char_width_total += char_width

    spacing = (img_width - char_width_total) / (num_chars + 1)
    x = spacing

    # 绘制每个字符
    for i, char in enumerate(captcha_text):
        # 随机垂直位置（在中间区域）
        y = img_height // 6 + random.randint(-10, 10)

        # 随机旋转角度（-10到10度）
        angle = random.randint(-10, 10)

        # 创建字符图像
        char_image = Image.new('RGBA', (char_widths[i] + 10, img_height), (0, 0, 0, 0))
        char_draw = ImageDraw.Draw(char_image)

        # 使用随机墨水颜色
        ink_color = random_ink_color()
        char_draw.text((5, y), char, fill=ink_color + (255,), font=font)

        # 应用墨水晕染效果
        char_image = apply_ink_bleed(char_image)

        # 旋转字符
        if angle != 0:
            char_image = char_image.rotate(angle, expand=True, fillcolor=(0, 0, 0, 0))

        # 随机位置偏移
        offset_x = random.randint(-3, 3)
        offset_y = random.randint(-3, 3)

        # 粘贴到主图像
        paste_x = max(0, min(int(x) + offset_x, img_width - char_image.width))
        paste_y = max(0, min(y + offset_y - 10, img_height - char_image.height))
        image.paste(char_image, (paste_x, paste_y), char_image)

        # 移动到下一个字符位置
        x += char_widths[i] + spacing

    # 添加折叠线效果
    if random.random() > 0.7:
        fold_y = random.randint(10, img_height - 10)
        fold_color = (200, 200, 200)
        for i in range(3):
            draw.line([(0, fold_y + i), (img_width, fold_y + i)], fill=fold_color, width=1)

    # 添加轻微高斯模糊使整体更自然
    image = image.filter(ImageFilter.GaussianBlur(radius=0.3))

    return captcha_text, image


def generate_dataset(num_images, output_dir, img_width, img_height, fonts_dir, texture_dir, data, min_=4, max_=8):
    """生成手写风格验证码数据集"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for i in range(num_images):
        text, image = generate_handwriting_captcha(
            img_width=img_width,
            img_height=img_height,
            fonts_dir=fonts_dir,
            texture_dir=texture_dir,
            data=data,
            min_=min_,
            max_=max_
        )
        filename = f"{text}_3_1{i+1}.png"
        image_path = os.path.join(output_dir, filename)
        image.save(image_path)

        # 显示进度
        if (i + 1) % 100 == 0 or (i + 1) == num_images:
            print(f"阶段3.1: 已生成 {i + 1}/{num_images} 张")


if __name__ == '__main__':
    try:
        import dataset

        dataset.clear_folder(setting.EVAL_DATASET_PATH)
        i = int(input('生成数量: '))
        generate_dataset(
            num_images=i,
            output_dir=setting.EVAL_DATASET_PATH,
            img_width=160,
            img_height=60,
            fonts_dir=setting.NORMAL_FONTS,
            texture_dir='textures',
            data=setting.ALL_CHAR_SET,
            min_=4,
            max_=4
        )
    except:
        pass