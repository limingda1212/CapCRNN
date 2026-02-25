"""
第一阶段训练专用验证码生成器
特征：无噪点、字符偏移小、旋转角度±5°内、干扰线极少、字体清晰
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

import setting


class Stage1CaptchaGenerator:
    def __init__(self, data=setting.ALL_CHAR_SET, fonts_dir='fonts'):
        """
        第一阶段验证码生成器初始化
        :param data: 验证码字符集（数字+大写字母，简化识别难度）
        :param fonts_dir: 字体文件夹路径
        """
        self.data = data
        self.fonts_dir = fonts_dir
        self.font_files = self._find_fonts()
        # 核心参数
        self.font_size = (34, 40)  # 字体大小（稳定，偏差小）
        self.rotate_range = (-5, 5)  # 字符旋转角度（±5°内）
        self.line_count = 0  # 干扰线数量
        self.dot_count = 0 # 干扰点数量
        self.bg_color = (240, 250)  # 背景色（浅灰，干净）
        self.text_color = (50, 100)  # 文字颜色（深灰，对比清晰）
        self.line_color = (150, 180)  # 干扰线颜色（浅灰，不干扰识别）
        self.char_offset = (1, 2)  # 字符偏移（极小，垂直/水平）
        self.char_spacing = (0, 3)  # 字符间距波动（像素）

    def _find_fonts(self):
        """查找可用字体（优先本地，无则用系统默认）"""
        font_files = []
        # 查找本地字体文件夹
        if os.path.exists(self.fonts_dir) and os.path.isdir(self.fonts_dir):
            for file in os.listdir(self.fonts_dir):
                if file.lower().endswith(('.ttf', '.otf', '.ttc')):
                    font_files.append(os.path.join(self.fonts_dir, file))

        # 本地无字体时，查找系统默认字体
        if not font_files:
            print("警告：未找到本地字体，使用系统默认字体")
            system_font_paths = [
                "C:/Windows/Fonts/arial.ttf",  # Windows
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux
                "/Library/Fonts/Arial.ttf"  # Mac
            ]
            for path in system_font_paths:
                if os.path.exists(path):
                    font_files.append(path)
                    break

        return font_files

    def _get_random_font(self, font_size):
        """获取随机字体（保证字体可用）"""
        if not self.font_files:
            return ImageFont.load_default(size=font_size)

        while True:
            font_path = random.choice(self.font_files)
            try:
                return ImageFont.truetype(font_path, font_size)
            except:
                continue

    def _random_color(self, min_val, max_val):
        """生成随机颜色（范围可控）"""
        return (
            random.randint(min_val, max_val),
            random.randint(min_val, max_val),
            random.randint(min_val, max_val)
        )

    def generate_captcha_text(self, length=4):
        """生成固定长度验证码文本（4位，简化训练）"""
        return ''.join(random.choice(self.data) for _ in range(length))

    def draw_single_char(self, char, font_size):
        """绘制单个字符（极小偏移、微弱旋转）"""
        # 字符画布（略大于字符，避免裁剪）
        char_canvas = Image.new('RGBA', (font_size + 10, font_size + 10), (0, 0, 0, 0))
        draw = ImageDraw.Draw(char_canvas)
        font = self._get_random_font(font_size)

        # 字符颜色（对比清晰）
        text_color = self._random_color(*self.text_color)
        draw.text((5, 5), char, fill=text_color, font=font)

        # 微弱旋转（±5°内）
        rotate_angle = random.randint(*self.rotate_range)
        char_canvas = char_canvas.rotate(rotate_angle, expand=False, resample=Image.BICUBIC)

        return char_canvas

    def generate_captcha_image(self, text, width=160, height=60):
        """生成验证码图片（无噪点、小偏移）"""
        # 创建空白背景（干净浅灰）
        bg_color = self._random_color(*self.bg_color)
        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # 绘制极简干扰线
        if self.line_count > 0:
            line_color = self._random_color(*self.line_color)
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            draw.line([(x1, y1), (x2, y2)], fill=line_color, width=1)

        # 绘制字符（极小偏移，均匀分布）
        char_width = width // len(text)
        font_size = random.randint(*self.font_size)

        for idx, char in enumerate(text):
            char_img = self.draw_single_char(char, font_size)
            # 字符位置（极小偏移）
            x = idx * char_width + random.randint(*self.char_spacing)
            y = (height - font_size) // 2 + random.randint(*self.char_offset)
            # 粘贴字符（透明通道）
            image.paste(char_img, (x, y), char_img)

        return image

    def batch_generate(self, count, save_dir=setting.EVAL_DATASET_PATH, width=160, height=60):
        """批量生成第一阶段验证码"""
        # 创建保存目录
        os.makedirs(save_dir, exist_ok=True)

        for i in range(count):
            # 生成验证码文本和图片
            captcha_text = self.generate_captcha_text(length=4)
            captcha_img = self.generate_captcha_image(captcha_text, width, height)

            # 保存图片（文件名=验证码文本，方便训练标注）
            img_path = os.path.join(save_dir, f"{captcha_text}_1_1{i + 1}.png")
            captcha_img.save(img_path)

            # 进度提示
            if (i + 1) % 100 == 0:
                print(f"阶段1.1:已生成 {i + 1}/{count} 张")


# ---------------------- 调用示例 ----------------------
if __name__ == "__main__":
    import dataset
    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    # 初始化生成器（字体文件夹可根据实际修改，无则自动用系统字体）
    generator = Stage1CaptchaGenerator(fonts_dir=setting.HANDWRITING_FONTS)

    # 批量生成1000张第一阶段训练用验证码（可调整数量）
    generator.batch_generate(
        count=10,  # 生成数量
        save_dir=setting.EVAL_DATASET_PATH,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
