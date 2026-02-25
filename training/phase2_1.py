from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random
import os
import setting

# 获取字体文件的绝对路径
FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts/FreeSans.ttf")

def get_random_point(img_size:list):
    x = random.randint(0, img_size[0])
    y = random.randint(0, img_size[1])
    return x, y


def draw_lines(img, pen,img_width:int,img_height:int):
    line_width = 1
    color = (191, 191, 191)

    # 绘制边框
    pen.rectangle([0, 0, img_width - 1, img_height - 1], outline=color, width=line_width)

    # 绘制干扰线
    for _ in range(20):
        pen.line([get_random_point(img_size=[img_width,img_height]), get_random_point(img_size=[img_width,img_height])], fill=color, width=line_width)
    return img


def draw_texts(img, pen,img_width:int,img_height:int,data,min_:int,max_:int):
    total = random.randint(min_,max_)
    if total == 8:
        FONT_SIZE = 22
    elif total == 7:
        FONT_SIZE = 24
    elif total == 6:
        FONT_SIZE = 28
    elif total == 5:
        FONT_SIZE = 32
    else:
        FONT_SIZE = 38
    seed = data
    # 使用随机颜色
    base_colors = [(random.randint(0, 100), random.randint(0, 100), random.randint(100, 255))]

    char_list = []
    x_gap = img_width / (total + 0.5)  # 更合理的间距计算

    try:
        font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    except IOError:
        # 字体加载失败时使用默认字体
        font = ImageFont.load_default()

    char_widths = []  # 存储每个字符的实际宽度

    # 预计算字符宽度
    for i in range(total):
        char = random.choice(seed)
        char_list.append(char)
        # 获取字符实际宽度（避免使用字面量偏移）
        bbox = font.getbbox(char)
        char_width = bbox[2] - bbox[0]
        char_widths.append(char_width)

    # 计算起始位置（居中显示）
    total_width = sum(char_widths) + (total - 5) * (x_gap * 0.5)
    start_x = (img_width - total_width) / 4

    # 绘制字符
    for i, (char, width) in enumerate(zip(char_list, char_widths)):
        # 动态颜色（基于基础色微调）
        color = (
            min(255, base_colors[0][0] + random.randint(-20, 20)),
            min(255, base_colors[0][1] + random.randint(-20, 20)),
            min(255, base_colors[0][2] + random.randint(-20, 20))
        )

        # 垂直居中
        y = (img_height - FONT_SIZE) / 2 + random.randint(-5, 5)
        pen.text((start_x, y), char, fill=color, font=font)
        start_x += width + x_gap * 0.2  # 添加字符间距

    return img, "".join(char_list)


def generate_captcha(num:int, output_dir,img_width:int,img_height:int,data:str,min_:int,max_:int):
    """安全创建目录"""
    # 创建目录（如果不存在）
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    for i in range(num):
        img = Image.new("RGB", (img_width, img_height), "white")
        pen = ImageDraw.Draw(img)

        img = draw_lines(img, pen,img_width=img_width,img_height=img_height)
        img, text = draw_texts(img, pen,img_width, img_height,data=data,min_=min_,max_=max_)

        save_path = f"{output_dir}/{text}_2_1{i + 1}.png"
        img.save(save_path)
        if (i + 1) % 100 == 0:
            print(f"阶段2.1: 已生成 {i + 1}/{num} 张")


if __name__ == "__main__":
    import dataset
    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    try:
        i = int(input('生成数量：'))
        generate_captcha(i,output_dir=setting.EVAL_DATASET_PATH,img_width=160,img_height=60,data=setting.ALL_CHAR_SET,min_=4,max_=4)
    except:
        pass