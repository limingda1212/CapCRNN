# -*- coding: UTF-8 -*-

# 简单验证码
# 无干扰线，无扭曲

from PIL import Image, ImageDraw, ImageFont
import random
import os
import glob
import setting

def get_random_font(fonts_dir):
    """从指定目录中随机选择一个字体文件"""
    font_files = glob.glob(os.path.join(fonts_dir, '*.ttf')) + \
                 glob.glob(os.path.join(fonts_dir, '*.otf')) + \
                 glob.glob(os.path.join(fonts_dir, '*.TTF')) + \
                 glob.glob(os.path.join(fonts_dir, '*.OTF'))

    if not font_files:
        raise FileNotFoundError(f"没有字体 : {fonts_dir}")

    return random.choice(font_files)

def generate_captcha(text, font_path, font_size, image_size, bg_color, font_color=(0, 0, 0)):
    """生成验证码图片"""
    image = Image.new('RGB', image_size, bg_color)
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(font_path, font_size)
    draw.text((5, 10), text, font=font, fill=font_color)
    return image


def generate_captcha_dataset(num_images:int, fonts_dir:str, font_size:int, image_size,data:list,min_:int,max_:int):
    """生成指定数量的验证码图片"""
    dataset = []
    for _ in range(num_images):
        k = random.randint(min_, max_)
        text = ''.join(random.choices(data, k=k))  # 生成一个随机字符串
        font_path = get_random_font(fonts_dir)
        if k >= 7:
            font_size = 26
        image = generate_captcha(text, font_path, font_size, image_size,
                                 bg_color=(random.randint(210, 255), random.randint(210, 255), random.randint(210, 255)),
                                 font_color=(random.randint(0, 210), random.randint(0, 210), random.randint(0, 210)))


        dataset.append((image, text))
    return dataset


def save_captcha_dataset(count, dataset, output_dir):
    """保存验证码图片和对应的标签文件"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for i, (image, text) in enumerate(dataset):
        image_path = os.path.join(output_dir, f'{text}_1_2{i+1}.png')
        image.save(image_path)
        if (i + 1) % 100 == 0:
            print(f"阶段1.2:已生成 {i + 1}/{count} 张")


if __name__ == '__main__':
    try:
        count = int(input('生成数量：'))
        LIST_CHAR_SET = []
        for char in setting.ALL_CHAR_SET:
            LIST_CHAR_SET.append(char)

        dataset = generate_captcha_dataset(count, fonts_dir = setting.HANDWRITING_FONTS,font_size = 32, image_size = (160, 60), data=LIST_CHAR_SET, min_=4,
                                           max_=4)
        save_captcha_dataset(count, dataset, setting.EVAL_DATASET_PATH )
    except:
        pass


