"""
第三阶段训练专用验证码生成器
核心：固定4位字符（匹配模型主攻方向），显著提升干扰强度
难度对比：比第二阶段增加 → 旋转±20°、6条干扰线（部分加粗）、100个噪点、更大偏移、轻微字符模糊、纹理增强
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import setting

class Stage3CaptchaGenerator:
    def __init__(self, data=setting.ALL_CHAR_SET,
                 fonts_dir=setting.NORMAL_FONTS, texture_dir='textures'):
        """
        第三阶段验证码生成器初始化
        :param data: 验证码字符集（大小写字母+数字，保持不变）
        :param fonts_dir: 字体文件夹路径
        :param texture_dir: 纹理文件夹路径（可选，增强纹理）
        """
        self.data = data
        self.fonts_dir = fonts_dir
        self.texture_dir = texture_dir
        self.font_files = self._find_fonts()

        # 第三阶段核心参数（固定4位字符，提升干扰强度）
        self.font_size = (28, 38)  # 字体大小范围更宽（稍小，增加识别难度）
        self.rotate_range = (-20, 20)  # 字符旋转角度（±20°，比第二阶段大）
        self.line_count = 6  # 干扰线数量（6条，翻倍）
        self.dot_count = 100  # 干扰点数量（100个，翻倍）
        self.bg_color = (200, 240)  # 背景色（对比度进一步降低）
        self.text_color = (30, 120)  # 文字颜色（范围更广）
        self.line_color = (100, 200)  # 干扰线颜色（对比度降低）
        self.dot_color = (80, 220)  # 干扰点颜色（范围更广）
        self.char_offset = (3, 6)  # 字符偏移（进一步加大）
        self.char_spacing = (2, 5)  # 字符间距波动（2-5像素）
        self.line_width_prob = 0.5  # 50%概率干扰线加粗（2像素）

    def _find_fonts(self):
        """查找可用字体（兼容多系统，保持和前两阶段一致）"""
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
        """获取随机可用字体（容错处理）"""
        if not self.font_files:
            return ImageFont.load_default(size=font_size)

        while True:
            font_path = random.choice(self.font_files)
            try:
                return ImageFont.truetype(font_path, font_size)
            except Exception:
                continue

    def _random_color(self, min_val, max_val):
        """生成指定范围的随机RGB颜色"""
        return (
            random.randint(min_val, max_val),
            random.randint(min_val, max_val),
            random.randint(min_val, max_val)
        )

    def _apply_enhanced_texture(self, image):
        """应用增强版纸张纹理（第三阶段纹理更明显）"""
        if not self.texture_dir or not os.path.exists(self.texture_dir):
            return image

        # 筛选纹理文件
        texture_files = [f for f in os.listdir(self.texture_dir)
                         if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not texture_files:
            return image

        # 随机选纹理，混合透明度提升至15%（第二阶段是10%）
        texture_path = os.path.join(self.texture_dir, random.choice(texture_files))
        texture = Image.open(texture_path).convert('RGBA').resize(image.size)
        blended = Image.blend(image.convert('RGBA'), texture, alpha=0.15)
        return blended.convert('RGB')

    def generate_captcha_text(self):
        """严格生成4位验证码文本（匹配模型主攻方向）"""
        return ''.join(random.choice(self.data) for _ in range(4))

    def draw_single_char(self, char, font_size):
        """绘制单个字符（更大旋转+轻微模糊）"""
        # 字符画布（更大余量避免裁剪）
        char_canvas = Image.new('RGBA', (font_size + 20, font_size + 20), (0, 0, 0, 0))
        draw = ImageDraw.Draw(char_canvas)
        font = self._get_random_font(font_size)

        # 文字颜色（对比度更低）
        text_color = self._random_color(*self.text_color)
        draw.text((10, 10), char, fill=text_color, font=font)

        # 更大角度旋转（±20°）
        rotate_angle = random.randint(*self.rotate_range)
        char_canvas = char_canvas.rotate(rotate_angle, expand=False, resample=Image.BICUBIC)

        # 第三阶段新增：轻微高斯模糊（增加识别难度）
        char_canvas = char_canvas.filter(ImageFilter.GaussianBlur(radius=0.5))

        return char_canvas

    def generate_captcha_image(self, text, width=160, height=60):
        """生成第三阶段验证码图片（固定4位，强干扰）"""
        # 验证字符长度（强制4位）
        if len(text) != 4:
            raise ValueError("第三阶段仅支持4位字符验证码")

        # 创建背景（对比度进一步降低）
        bg_color = self._random_color(*self.bg_color)
        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # 绘制更多干扰线（6条，部分加粗）
        for _ in range(self.line_count):
            line_color = self._random_color(*self.line_color)
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            # 50%概率加粗干扰线（2像素）
            line_width = 2 if random.random() < self.line_width_prob else 1
            draw.line([(x1, y1), (x2, y2)], fill=line_color, width=line_width)

        # 绘制更多干扰点（100个，第二阶段2倍）
        for _ in range(self.dot_count):
            dot_color = self._random_color(*self.dot_color)
            x = random.randint(0, width)
            y = random.randint(0, height)
            draw.point((x, y), fill=dot_color)

        # 绘制4位字符（更大偏移）
        char_width = width // 4  # 固定4位，均分宽度
        font_size = random.randint(*self.font_size)

        for idx, char in enumerate(text):
            char_img = self.draw_single_char(char, font_size)
            # 字符位置（更大偏移）
            x = idx * char_width + random.randint(*self.char_spacing)
            y = (height - font_size) // 2 + random.randint(*self.char_offset)
            image.paste(char_img, (x, y), char_img)

        # 应用增强纹理（第三阶段纹理更明显）
        if self.texture_dir:
            image = self._apply_enhanced_texture(image)

        # 整体轻微锐化（平衡模糊，避免完全无法识别）
        image = image.filter(ImageFilter.SHARPEN)

        return image

    def batch_generate(self, count, save_dir=setting.TRAIN_DATASET_PATH, width=160, height=60):
        """批量生成第三阶段验证码（固定4位，带进度提示）"""
        os.makedirs(save_dir, exist_ok=True)

        for i in range(count):
            try:
                # 生成固定4位验证码文本和图片
                captcha_text = self.generate_captcha_text()
                captcha_img = self.generate_captcha_image(captcha_text, width, height)

                # 保存图片（文件名含4位验证码，方便训练标注）
                img_path = os.path.join(save_dir, f"{captcha_text}_3_2{i + 1}.png")
                captcha_img.save(img_path)

                # 进度提示（每300张提示一次）
                if (i + 1) % 300 == 0:
                    print(f"阶段3.2: 已生成 {i + 1}/{count} 张")
            except Exception as e:
                print(f"生成第{i + 1}张验证码失败：{e}")
                continue


# ---------------------- 调用示例 ----------------------
if __name__ == "__main__":
    import dataset

    dataset.clear_folder(setting.PREDICT_DATASET_PATH)
    # 初始化生成器（纹理文件夹可选，无则跳过纹理）
    generator = Stage3CaptchaGenerator(
        fonts_dir=setting.NORMAL_FONTS,  # 字体文件夹（无则自动用系统字体）
        texture_dir="textures"  # 纹理文件夹（可选，增强干扰）
    )

    # 批量生成
    generator.batch_generate(
        count=100,  # 生成数量
        save_dir=setting.PREDICT_DATASET_PATH,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
