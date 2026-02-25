# -*- coding: UTF-8 -*-
from captcha.image import ImageCaptcha
from PIL import Image, ImageDraw, ImageFont
import random
import os
import time

import setting

# ================================================
def clear_folder(path):
    """清空文件夹但不删除文件夹本身"""
    for filename in os.listdir(path):
        file_path = os.path.join(path, filename)
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                clear_folder(file_path)
                os.rmdir(file_path)
        except Exception as e:
            print(f"删除错误 {file_path}: {e}")


def generate_images(count:int, path, data:list, img_width:int,img_height:int,fonts_dir:str,min_:int,max_:int):
    """生成指定数量的验证码图像到指定路径"""
    if not os.path.exists(path):
        os.makedirs(path)

    # print(f"正在生成 {count} 张图像到 {path}")
    for i in range(count):
        now = str(int(time.time()))
        text, image = generate_captcha_text_and_image(data_=data,img_width=img_width,img_height=img_height,fonts_dir=fonts_dir,min_=min_,max_=max_)
        filename = f"{text}_4_1{i+1}.png"
        image.save(os.path.join(path, filename))
        if (i + 1) % 100 == 0:
            print(f'阶段4.1: 已生成 {i + 1}/{count} 张')

def generate_captcha_text(data,min_:int,max_:int):
    """生成随机文本数据"""
    return ''.join(random.choice(data) for _ in range(random.randint(min_,max_)))
    # return ''.join(random.choice(CONFUSION_MAP) for _ in range(MAX_CAPTCHA))

def generate_captcha_text_and_image(data_,img_width:int,img_height:int,fonts_dir:str,min_:int,max_:int):
    """进阶版生成"""
    # 获取所有可用字体文件
    font_files = [f for f in os.listdir(fonts_dir) if f.endswith(('.ttf', '.otf'))]
    if not font_files:
        # 如果没有字体文件，使用默认字体
        font = None
    else:
        # 随机选择一个字体文件
        font_path = os.path.join(fonts_dir, random.choice(font_files))
        font = ImageFont.truetype(font_path, random.randint(36, 44))
    
    # 创建ImageCaptcha实例
    image = ImageCaptcha(width=img_width, height=img_height)
    
    captcha_text = generate_captcha_text(data_,min_=min_,max_=max_)
    
    # 生成图像
    data = image.generate(captcha_text)
    captcha_image = Image.open(data)
    
    # 添加干扰线
    draw = ImageDraw.Draw(captcha_image)
    for _ in range(random.randint(2, 5)):
        x1 = random.randint(0, img_width)
        y1 = random.randint(0, img_height)
        x2 = random.randint(0, img_width)
        y2 = random.randint(0, img_height)
        # 随机选择线条颜色（深色系）
        color = (random.randint(100, 250), random.randint(100, 250), random.randint(100, 250))
        draw.line([(x1, y1), (x2, y2)], fill=color, width=random.randint(1, 2))
    
    return captcha_text, captcha_image

if __name__ == '__main__':
    try:
        import dataset

        dataset.clear_folder(setting.PREDICT_DATASET_PATH)
        i = int(input('生成数量：'))
        LIST_CHAR_SET = []
        for char in setting.ALL_CHAR_SET:
            LIST_CHAR_SET.append(char)

        generate_images(i, setting.PREDICT_DATASET_PATH, data=LIST_CHAR_SET, img_width=160, img_height=60, fonts_dir='fonts',
                        min_=4, max_=4)
    except:
        pass
