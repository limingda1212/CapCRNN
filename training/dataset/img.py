from PIL import Image
import numpy as np
from collections import Counter

def convert_captcha_image(input_path, output_path, target_width=160, target_height=60):
    """
    将验证码图片转换为标准尺寸(60×160)，智能处理缩放和填充

    参数:
    input_path: 原始图片路径
    output_path: 转换后图片保存路径
    target_width: 目标宽度(默认60)
    target_height: 目标高度(默认160)
    """
    # 打开原始图片并转换为RGB模式
    with Image.open(input_path) as img:
        img = img.convert('RGB')
        orig_width, orig_height = img.size

        # 情况4：图片尺寸正好符合要求
        if orig_width == target_width and orig_height == target_height:
            img.save(output_path)
            return

        # 计算缩放比例 (保持宽高比)
        width_ratio = target_width / orig_width
        height_ratio = target_height / orig_height

        # 情况1：两边都小于目标尺寸 (等比例放大)
        if orig_width < target_width and orig_height < target_height:
            # 选择能填满目标区域的缩放比例
            scale = max(width_ratio, height_ratio)

        # 情况2：一边大于一边小于 (等比例缩小到长边符合要求)
        elif (orig_width > target_width and orig_height < target_height) or \
                (orig_width < target_width and orig_height > target_height):
            # 选择能确保长边符合要求的缩放比例
            scale = min(width_ratio, height_ratio)

        # 情况3：两边都大于目标尺寸 (等比例缩小到短边符合要求)
        else:  # orig_width > target_width and orig_height > target_height
            # 选择能确保至少一边符合要求的缩放比例
            scale = min(width_ratio, height_ratio)

        # 计算新尺寸
        new_width = int(orig_width * scale)
        new_height = int(orig_height * scale)

        # 高质量缩放
        resized_img = img.resize((new_width, new_height), Image.LANCZOS)

        # 创建目标尺寸的新图像
        new_img = Image.new('RGB', (target_width, target_height))

        # 计算粘贴位置 (居中)
        paste_x = (target_width - new_width) // 2
        paste_y = (target_height - new_height) // 2

        # 获取背景填充色 (验证码中面积最多的颜色)
        bg_color = get_dominant_color(img)

        # 用背景色填充新图像
        new_img.paste(bg_color, (0, 0, target_width, target_height))

        # 将缩放后的图像粘贴到中心位置
        new_img.paste(resized_img, (paste_x, paste_y))

        # 保存结果
        new_img.save(output_path)


def get_dominant_color(img, sample_size=1000):
    """
    获取图像中面积最多的颜色 (背景色)

    参数:
    img: PIL图像对象
    sample_size: 采样像素数量

    返回:
    背景色的RGB元组
    """
    # 缩小图像以加速处理
    small_img = img.copy()
    small_img.thumbnail((50, 50))

    # 转换为numpy数组并采样
    pixels = np.array(small_img)
    pixels = pixels.reshape(-1, 3)

    # 如果图片像素很多，随机采样
    if len(pixels) > sample_size:
        indices = np.random.choice(len(pixels), sample_size, replace=False)
        pixels = pixels[indices]

    # 统计颜色出现频率
    color_counter = Counter(map(tuple, pixels))

    # 返回出现频率最高的颜色
    return color_counter.most_common(1)[0][0]


if __name__ == "__main__":
    from os import listdir,rename
    # 测试示例
    dir = 'predict'
    for i in listdir(dir):

        input_image = f"{dir}/{i}"
        text = str(i).split("_")
        output_image = f"individual_eval/{text[0]}_4_{text[1]}"


        convert_captcha_image(input_image, output_image)
        print(f"验证码已转换并保存至: {output_image}")

    
    # i = 1
    # for name in listdir('image'):
        
    #     old_name = f'image/{name}'
    #     new_name = f'image/{i}.png'

    #     rename(old_name,new_name)
    #     i += 1


    # input_image = '1.jpg'
    # output_image = '1.jpg'
    # convert_captcha_image(input_image, output_image)
    # print(f"验证码已转换并保存至: {output_image}")

    
