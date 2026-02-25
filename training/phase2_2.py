"""
第二阶段训练专用验证码生成器
特征：少量噪点、适度字符偏移/旋转、更多干扰线、轻微纹理（可选）
难度对比：比第一阶段增加 → 旋转±15°、3-4条干扰线、少量噪点、字符偏移加大
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

import setting


class Stage2CaptchaGenerator:
    def __init__(self, data=setting.ALL_CHAR_SET,
                 fonts_dir=setting.NORMAL_FONTS, texture_dir=None):
        """
        第二阶段验证码生成器初始化
        :param data: 验证码字符集（新增小写字母，增加识别难度）
        :param fonts_dir: 字体文件夹路径
        :param texture_dir: 纹理文件夹路径（可选，轻微纸张纹理）
        """
        self.data = data
        self.fonts_dir = fonts_dir
        self.texture_dir = texture_dir
        self.font_files = self._find_fonts()

        # 第二阶段核心参数（适度提升难度）
        self.font_size = (32, 40)  # 字体大小（范围略宽）
        self.rotate_range = (-15, 15)  # 字符旋转角度（±15°）
        self.line_count = 3  # 干扰线数量（3条）
        self.dot_count = 50  # 干扰点数量（少量噪点）
        self.bg_color = (200, 240)  # 背景色（对比度略降）
        self.text_color = (30, 130)  # 文字颜色
        self.line_color = (120, 190)  # 干扰线颜色
        self.dot_color = (100, 200)  # 干扰点颜色
        self.char_offset = (2, 4)  # 字符偏移（适度增大）
        self.char_spacing = (1, 3)  # 字符间距波动（1-3像素）
        self.text_length_prob = [0.9, 0.1]  # 90%概率4位，10%概率5位

    def _find_fonts(self):
        """查找可用字体（兼容Windows/Linux/Mac）"""
        font_files = []
        # 本地字体文件夹
        if os.path.exists(self.fonts_dir) and os.path.isdir(self.fonts_dir):
            for file in os.listdir(self.fonts_dir):
                if file.lower().endswith(('.ttf', '.otf', '.ttc')):
                    font_files.append(os.path.join(self.fonts_dir, file))

        # 本地无字体时，使用系统默认字体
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
        """获取随机可用字体"""
        if not self.font_files:
            return ImageFont.load_default(size=font_size)

        while True:
            font_path = random.choice(self.font_files)
            try:
                return ImageFont.truetype(font_path, font_size)
            except Exception as e:
                continue

    def _random_color(self, min_val, max_val):
        """生成指定范围的随机RGB颜色"""
        return (
            random.randint(min_val, max_val),
            random.randint(min_val, max_val),
            random.randint(min_val, max_val)
        )

    def _apply_light_texture(self, image):
        """应用轻微纸张纹理（可选，第二阶段轻度纹理）"""
        if not self.texture_dir or not os.path.exists(self.texture_dir):
            return image

        # 筛选纹理文件
        texture_files = [f for f in os.listdir(self.texture_dir)
                         if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not texture_files:
            return image

        # 随机选一张纹理，调整大小并混合（透明度极低，仅轻微效果）
        texture_path = os.path.join(self.texture_dir, random.choice(texture_files))
        texture = Image.open(texture_path).convert('RGBA').resize(image.size)
        blended = Image.blend(image.convert('RGBA'), texture, alpha=0.1)  # 仅10%透明度
        return blended.convert('RGB')

    def generate_captcha_text(self):
        """生成验证码文本（90%概率4位，10%概率5位）"""
        length = 4 if random.random() < self.text_length_prob[0] else 4
        return ''.join(random.choice(self.data) for _ in range(length))

    def draw_single_char(self, char, font_size):
        """绘制单个字符（±15°旋转、适度偏移）"""
        # 字符画布（避免旋转裁剪）
        char_canvas = Image.new('RGBA', (font_size + 15, font_size + 15), (0, 0, 0, 0))
        draw = ImageDraw.Draw(char_canvas)
        font = self._get_random_font(font_size)

        # 文字颜色（对比度略降）
        text_color = self._random_color(*self.text_color)
        draw.text((8, 8), char, fill=text_color, font=font)

        # 适度旋转（±15°）
        rotate_angle = random.randint(*self.rotate_range)
        char_canvas = char_canvas.rotate(rotate_angle, expand=False, resample=Image.BICUBIC)

        return char_canvas

    def generate_captcha_image(self, text, width=160, height=60):
        """生成第二阶段验证码图片（少量噪点、更多干扰线）"""
        # 创建背景（对比度略降）
        bg_color = self._random_color(*self.bg_color)
        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # 绘制多条干扰线（3条）
        for _ in range(self.line_count):
            line_color = self._random_color(*self.line_color)
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            draw.line([(x1, y1), (x2, y2)], fill=line_color, width=1)

        # 绘制少量干扰点（50个，第二阶段新增）
        for _ in range(self.dot_count):
            dot_color = self._random_color(*self.dot_color)
            x = random.randint(0, width)
            y = random.randint(0, height)
            draw.point((x, y), fill=dot_color)

        # 绘制字符（适度偏移）
        char_width = width // len(text)
        font_size = random.randint(*self.font_size)

        for idx, char in enumerate(text):
            char_img = self.draw_single_char(char, font_size)
            # 字符位置（适度偏移）
            x = idx * char_width + random.randint(*self.char_spacing)
            y = (height - font_size) // 2 + random.randint(*self.char_offset)
            image.paste(char_img, (x, y), char_img)

        # 应用轻微纹理（可选）
        if self.texture_dir:
            image = self._apply_light_texture(image)

        return image

    def batch_generate(self, count, save_dir=setting.PREDICT_DATASET_PATH, width=160, height=60):
        """批量生成第二阶段验证码（带进度提示）"""
        os.makedirs(save_dir, exist_ok=True)

        for i in range(count):
            # 生成验证码文本和图片
            captcha_text = self.generate_captcha_text()
            captcha_img = self.generate_captcha_image(captcha_text, width, height)

            # 保存图片（文件名含验证码文本，方便训练标注）
            img_path = os.path.join(save_dir, f"{captcha_text}_2_2{i + 1}.png")
            captcha_img.save(img_path)

            # 进度提示
            if (i + 1) % 200 == 0:
                print(f"阶段2.3: 已生成 {i + 1}/{count} 张")

# ---------------------- 调用示例 ----------------------
if __name__ == "__main__":
    import dataset
    dataset.clear_folder(setting.PREDICT_DATASET_PATH)
    # 初始化生成器（可选配置纹理文件夹，无则不启用纹理）
    generator = Stage2CaptchaGenerator(
        fonts_dir=setting.HANDWRITING_FONTS,  # 字体文件夹（无则自动用系统字体）
        texture_dir="textures"  # 纹理文件夹（可选，无则跳过纹理）
    )

    # 批量生成
    generator.batch_generate(
        count=10,  # 生成数量
        save_dir=setting.PREDICT_DATASET_PATH,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
