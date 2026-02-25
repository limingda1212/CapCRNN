import random
import string
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import setting


# 从指定文件夹获取随机字体
def get_random_font(font_dir):
    if not os.path.isdir(font_dir):
        raise RuntimeError(f"字体文件夹不存在: {font_dir}")

    # 获取文件夹中所有ttf和otf字体文件
    font_extensions = ('.ttf', '.otf')
    font_files = [
        f for f in os.listdir(font_dir)
        if f.lower().endswith(font_extensions) and os.path.isfile(os.path.join(font_dir, f))
    ]

    if not font_files:
        raise RuntimeError(f"字体文件夹中未找到字体文件: {font_dir}")

    return os.path.join(font_dir, random.choice(font_files))


# 生成随机验证码文本
def generate_captcha_text(length=4):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


# 生成验证码图片
def generate_captcha_image(text, font_dir, width=160, height=60):
    def random_color(start=64, end=255):
        return (random.randint(start, end), random.randint(start, end), random.randint(start, end))

    # 背景色使用较浅颜色，提高对比度
    image = Image.new('RGB', (width, height), random_color(230, 255))
    draw = ImageDraw.Draw(image)

    # 减少干扰线数量，使验证码更清晰
    for _ in range(5):
        draw.line([
            (random.randint(0, width), random.randint(0, height)),
            (random.randint(0, width), random.randint(0, height))
        ], fill=random_color(100, 200), width=2)

    # 减少噪点数量
    for _ in range(300):
        draw.point((random.randint(0, width), random.randint(0, height)), fill=random_color(150, 200))

    font_path = get_random_font(font_dir)
    font_size = 36

    # 每个字符独立绘制、旋转（减小旋转角度）
    for i, char in enumerate(text):
        font = ImageFont.truetype(font_path, font_size + random.randint(-2, 2))
        char_img = Image.new('RGBA', (40, 60), (0, 0, 0, 0))
        char_draw = ImageDraw.Draw(char_img)
        # 使用更深的颜色，提高与背景对比度
        char_draw.text((5, 10), char, font=font, fill=random_color(30, 100))

        # 减小旋转角度范围，使字符更易识别
        rotated = char_img.rotate(random.randint(-15, 15), expand=1)
        image.paste(rotated, (i * 35 + random.randint(-2, 2), random.randint(0, 10)), rotated)

    # 减弱模糊效果
    image = image.filter(ImageFilter.GaussianBlur(0.3))
    return image


# 生成并保存验证码到指定文件夹
def generate_and_save_captcha(count,font_dir, save_dir):
    # 确保保存目录存在
    os.makedirs(save_dir, exist_ok=True)
    for i in range(count):
        # 生成验证码文本和图片
        captcha_text = generate_captcha_text()
        image = generate_captcha_image(captcha_text, font_dir)

        # 生成文件名
        filename = f"{captcha_text}_3_{i+1}.png"

        # 保存图片
        save_path = os.path.join(save_dir, filename)
        image.save(save_path)

        if (i + 1) % 100 == 0:
            print(f"阶段3.3: 已生成 {i + 1}/{count} 张")


if __name__ == '__main__':
    import dataset
    dataset.clear_folder(setting.PREDICT_DATASET_PATH)
    generate_and_save_captcha(10,setting.NORMAL_FONTS, setting.PREDICT_DATASET_PATH)
