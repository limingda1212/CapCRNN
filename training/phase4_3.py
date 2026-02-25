"""
第四阶段训练专用验证码生成器（最终优化版）
核心特性：
1. 高对比度配色（字符与背景清晰区分，不融合）
2. 字符位置精准居中（彻底修复偏下问题）
3. 保留第四阶段难度：大旋转/大间距/背景多样性/多干扰
4. 固定4位字符，严格边界控制（不越界、不偏位）
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import setting


class Stage4CaptchaGenerator:
    def __init__(self,
                 data=setting.ALL_CHAR_SET,
                 fonts_dir=setting.NORMAL_FONTS,
                 texture_dir=None,
                 bg_images_dir='textures'):
        """第四阶段初始化（修复字符位置+高对比度）"""
        self.data = data
        self.fonts_dir = fonts_dir
        self.texture_dir = texture_dir
        self.bg_images_dir = bg_images_dir
        self.font_files = self._find_fonts()
        self.bg_image_list = self._load_bg_images()

        # 第四阶段核心难度参数（保留）
        self.font_size_range = (25, 35)  # 字体大小差距加大
        self.rotate_range = (-25, 25)  # 旋转角度±25°
        self.line_count = 8  # 干扰线8条（70%加粗）
        self.dot_count = 150  # 噪点150个
        self.char_spacing_range = (3, 8)  # 字符间距波动3-8px
        self.line_width_prob = 0.7  # 70%概率干扰线加粗
        self.blur_radius = 0.3  # 轻微模糊（不影响识别）
        self.bg_use_image_prob = 0.3  # 30%背景图 + 70%纯色背景

        # 高对比度配色（彻底解决融合问题）
        self.bg_colors = [
            (245, 250, 255),  # 浅蓝底
            (250, 245, 255),  # 浅紫底
            (255, 248, 240),  # 浅橙底
            (240, 255, 245),  # 浅绿底
            (255, 255, 240)  # 浅黄底
        ]
        self.text_colors = [
            (20, 60, 120),  # 深蓝字
            (80, 20, 100),  # 深紫字
            (130, 60, 20),  # 深橙字
            (20, 90, 50),  # 深绿字
            (100, 80, 20)  # 深黄字
        ]
        self.line_colors = [
            (100, 120, 180),  # 浅蓝线
            (120, 100, 160),  # 浅紫线
            (160, 120, 100),  # 浅橙线
            (100, 160, 120),  # 浅绿线
            (160, 160, 100)  # 浅黄线
        ]
        self.dot_colors = [
            (180, 200, 220),  # 浅蓝点
            (200, 180, 220),  # 浅紫点
            (220, 200, 180),  # 浅橙点
            (180, 220, 200),  # 浅绿点
            (220, 220, 180)  # 浅黄点
        ]

    def _find_fonts(self):
        """查找可用字体（兼容多系统）"""
        font_files = []
        if os.path.exists(self.fonts_dir) and os.path.isdir(self.fonts_dir):
            for file in os.listdir(self.fonts_dir):
                if file.lower().endswith(('.ttf', '.otf', '.ttc')):
                    font_files.append(os.path.join(self.fonts_dir, file))

        if not font_files:
            print("警告：未找到本地字体，使用系统默认字体")
            system_font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/Library/Fonts/Arial.ttf"
            ]
            for path in system_font_paths:
                if os.path.exists(path):
                    font_files.append(path)
                    break
        return font_files

    def _load_bg_images(self):
        """加载背景图片列表"""
        bg_images = []
        if not self.bg_images_dir or not os.path.exists(self.bg_images_dir):
            return bg_images

        for file in os.listdir(self.bg_images_dir):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                try:
                    img_path = os.path.join(self.bg_images_dir, file)
                    bg_img = Image.open(img_path).convert('RGB')
                    bg_images.append(bg_img)
                except Exception as e:
                    print(f"跳过损坏的背景图 {file}：{e}")
        return bg_images

    def _get_random_font(self, font_size):
        """获取随机可用字体"""
        if not self.font_files:
            return ImageFont.load_default(size=font_size)

        while True:
            font_path = random.choice(self.font_files)
            try:
                return ImageFont.truetype(font_path, font_size)
            except Exception:
                continue

    def _create_bg_image(self, width, height):
        """创建背景（30%背景图 + 70%高对比度纯色）"""
        # 随机选择背景类型
        if random.random() < self.bg_use_image_prob and self.bg_image_list:
            # 背景图：调整尺寸并确保亮度适中
            bg_img = random.choice(self.bg_image_list).resize((width, height), Image.Resampling.LANCZOS)
            # 轻微提亮背景图，保证字符对比度
            bg_img = bg_img.point(lambda p: min(255, p + 20))
            return bg_img
        else:
            # 纯色背景：高对比度浅色系
            bg_color = random.choice(self.bg_colors)
            bg_img = Image.new('RGB', (width, height), bg_color)
            return bg_img

    def generate_captcha_text(self):
        """严格生成4位验证码文本"""
        return ''.join(random.choice(self.data) for _ in range(4))

    def draw_single_char(self, char, font_size):
        """
        绘制单个字符（大旋转+轻微模糊，高对比度）
        核心：字符画布居中绘制，避免旋转后偏移
        """
        # 字符画布（足够余量，避免旋转裁剪）
        char_canvas_size = font_size + 20
        char_canvas = Image.new('RGBA', (char_canvas_size, char_canvas_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(char_canvas)
        font = self._get_random_font(font_size)

        # 高对比度文字颜色
        text_color = random.choice(self.text_colors)

        # 字符绘制在画布正中心（关键：避免旋转后偏移）
        text_x = (char_canvas_size - font_size) // 2
        text_y = (char_canvas_size - font_size) // 2
        draw.text((text_x, text_y), char, fill=text_color, font=font)

        # 大角度旋转（±25°）
        rotate_angle = random.randint(*self.rotate_range)
        char_canvas = char_canvas.rotate(rotate_angle, expand=False, resample=Image.BICUBIC)

        # 轻微模糊（不影响识别）
        char_canvas = char_canvas.filter(ImageFilter.GaussianBlur(radius=self.blur_radius))

        return char_canvas

    def _calc_char_pos(self, char_img, idx, char_base_width, img_height, font_size):
        """
        精准计算字符位置（彻底修复偏下问题）
        :return: 精准居中的x, y坐标（不越界）
        """
        char_w, char_h = char_img.size

        # 水平位置：基础间距 + 随机波动（不越界）
        base_x = idx * char_base_width + random.randint(*self.char_spacing_range)
        safe_x = max(0, min(base_x, 160 - char_w))  # 160是图片宽度

        # 垂直位置：精准居中（核心修复偏下问题）
        # 计算逻辑：图片高度/2 - 字符画布高度/2 + 微小随机偏移（±2px）
        base_y = (img_height - char_h) // 2 + random.randint(-2, 2)
        safe_y = max(0, min(base_y, img_height - char_h))

        return safe_x, safe_y

    def generate_captcha_image(self, text, width=160, height=60):
        """
        生成第四阶段验证码图片
        核心：字符精准居中 + 高对比度 + 严格边界控制
        """
        # 强制4位字符校验
        if len(text) != 4:
            raise ValueError("第四阶段仅支持4位字符验证码")

        # 1. 创建高对比度背景
        bg_img = self._create_bg_image(width, height)
        draw = ImageDraw.Draw(bg_img)

        # 2. 绘制高对比度干扰线（8条，70%加粗）
        for _ in range(self.line_count):
            line_color = random.choice(self.line_colors)
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            line_width = 2 if random.random() < self.line_width_prob else 1
            draw.line([(x1, y1), (x2, y2)], fill=line_color, width=line_width)

        # 3. 绘制高对比度噪点（150个）
        for _ in range(self.dot_count):
            dot_color = random.choice(self.dot_colors)
            x = random.randint(0, width)
            y = random.randint(0, height)
            draw.point((x, y), fill=dot_color)

        # 4. 绘制4位字符（精准居中，不偏下、不越界）
        char_base_width = width // 4  # 4位字符基础宽度
        font_sizes = [random.randint(*self.font_size_range) for _ in range(4)]

        for idx, char in enumerate(text):
            font_size = font_sizes[idx]
            char_img = self.draw_single_char(char, font_size)

            # 精准计算字符位置（核心修复偏下问题）
            char_x, char_y = self._calc_char_pos(
                char_img, idx, char_base_width, height, font_size
            )

            # 粘贴字符（透明通道，不越界）
            bg_img.paste(char_img, (char_x, char_y), char_img)

        return bg_img

    def batch_generate(self, count, save_dir=setting.TRAIN_DATASET_PATH, width=160, height=60):
        """批量生成第四阶段验证码（带进度提示）"""
        os.makedirs(save_dir, exist_ok=True)

        success_count = 0
        for i in range(count):
            try:
                # 生成固定4位验证码
                captcha_text = self.generate_captcha_text()
                captcha_img = self.generate_captcha_image(captcha_text, width, height)

                # 保存图片
                img_path = os.path.join(save_dir, f"{captcha_text}_4_3{i + 1}.png")
                captcha_img.save(img_path)

                success_count += 1
                # 进度提示（每100张）
                if (i + 1) % 100 == 0:
                    print(f"阶段4.3:已生成 {i + 1}/{count} 张")
            except Exception as e:
                print(f"生成第{i + 1}张验证码失败：{e}")
                continue



# ---------------------- 调用示例 ----------------------
if __name__ == "__main__":
    import dataset

    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    # 初始化生成器
    generator = Stage4CaptchaGenerator(
        fonts_dir=setting.NORMAL_FONTS,
        texture_dir="textures",
        bg_images_dir="textures"
    )

    # 批量生成
    generator.batch_generate(
        count=1000,  # 生成数量
        save_dir=setting.EVAL_DATASET_PATH,
        width=160,
        height=60
    )
