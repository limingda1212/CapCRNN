
import os
import random
from PIL import Image, ImageDraw, ImageFont

import setting


class CaptchaGeneratorJS:
    def __init__(self, data='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz', fonts_dir=setting.NORMAL_FONTS):
        self.data = data
        self.fonts_dir = fonts_dir
        self.font_files = self.find_fonts()
        
        # 验证码参数
        self.font_size_min = 20
        self.font_size_max = 40
        self.bg_color_min = 180
        self.bg_color_max = 240
        self.text_color_min = 60
        self.text_color_max = 160
        self.line_color_min = 40
        self.line_color_max = 180
        self.dot_color_min = 0
        self.dot_color_max = 255
        
    def find_fonts(self):
        """从指定文件夹获取所有可用字体"""
        font_files = []
        
        # 确保字体目录存在
        if os.path.exists(self.fonts_dir) and os.path.isdir(self.fonts_dir):
            # 遍历字体目录，收集所有字体文件
            for file in os.listdir(self.fonts_dir):
                if file.lower().endswith(('.ttf', '.otf', '.ttc')):
                    font_files.append(os.path.join(self.fonts_dir, file))
        
        # 如果没有找到字体文件，尝试使用系统默认字体
        if not font_files:
            print(f"警告: 在 {self.fonts_dir} 目录中未找到字体文件，将尝试使用系统字体")
            font_files = self.find_system_fonts()
        
        # 如果仍然没有字体，使用PIL默认字体
        if not font_files:
            print("警告: 未找到任何字体文件，将使用PIL默认字体")
        
        return font_files
    
    def find_system_fonts(self):
        """尝试查找系统默认字体作为后备"""
        possible_fonts = [
            "arial.ttf", "arialbd.ttf", "arialbi.ttf", "ariali.ttf",
            "DejaVuSans.ttf", "FreeSans.ttf", "LiberationSans-Regular.ttf"
        ]
        
        font_dirs = [
            "/usr/share/fonts/truetype/",
            "/usr/share/fonts/truetype/dejavu/",
            "/usr/share/fonts/truetype/freefont/",
            "/usr/share/fonts/truetype/liberation/",
            "C:/Windows/Fonts/"
        ]
        
        found_fonts = []
        for font_dir in font_dirs:
            if os.path.exists(font_dir):
                for font in possible_fonts:
                    path = os.path.join(font_dir, font)
                    if os.path.exists(path):
                        found_fonts.append(path)
        
        return found_fonts

    def random_num(self, min_val, max_val):
        """生成指定范围内的随机数"""
        return random.randint(min_val, max_val)

    def random_color(self, min_val, max_val):
        """生成随机颜色"""
        return (
            self.random_num(min_val, max_val),
            self.random_num(min_val, max_val),
            self.random_num(min_val, max_val)
        )

    def draw_text(self, draw, char, index, total_chars, width, height):
        """绘制单个字符（含随机旋转）"""
        # 计算字符位置
        char_width = width // total_chars
        x = index * char_width + self.random_num(0, char_width // 3)
        y = self.random_num(0, height // 3)
        
        # 随机字体大小
        font_size = self.random_num(self.font_size_min, self.font_size_max)
        
        # 选择随机字体
        font = None
        if self.font_files:
            font_path = random.choice(self.font_files)
            try:
                font = ImageFont.truetype(font_path, font_size)
            except:
                print(f"警告: 加载字体失败: {font_path}")
        
        # 如果无法加载字体，使用默认字体
        if not font:
            font = ImageFont.load_default()
        
        # 随机旋转角度
        angle = self.random_num(-20, 20)
        
        # 创建字符临时图像
        char_img = Image.new('RGBA', (char_width * 2, height * 2), (0, 0, 0, 0))
        char_draw = ImageDraw.Draw(char_img)
        
        # 绘制字符
        char_color = self.random_color(self.text_color_min, self.text_color_max)
        char_draw.text((0, 0), char, fill=char_color, font=font)
        
        # 旋转字符
        rotated_char = char_img.rotate(angle, expand=1, resample=Image.BICUBIC)
        
        # 计算旋转后字符的位置
        bbox = rotated_char.getbbox()
        if bbox:
            char_w, char_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            paste_x = max(0, x - char_w // 1)
            paste_y = max(0, y - char_h // 1)
            return rotated_char, (paste_x, paste_y)
        return None, (0, 0)

    def draw_line(self, draw, width, height):
        """绘制干扰线"""
        for _ in range(8):  # 绘制4条干扰线
            x1 = self.random_num(0, width)
            y1 = self.random_num(0, height)
            x2 = self.random_num(0, width)
            y2 = self.random_num(0, height)
            line_color = self.random_color(self.line_color_min, self.line_color_max)
            draw.line([(x1, y1), (x2, y2)], fill=line_color, width=1)

    def draw_dot(self, draw, width, height):
        """绘制干扰点"""
        for _ in range(50):  # 绘制50个干扰点
            x = self.random_num(0, width)
            y = self.random_num(0, height)
            dot_color = self.random_color(self.dot_color_min, self.dot_color_max)
            draw.point((x, y), fill=dot_color)

    def generate_captcha_image(self, text, width=160, height=60):
        """生成单个验证码图片（JS风格）"""
        # 创建空白图像
        image = Image.new('RGB', (width, height), (255, 255, 255))
        draw = ImageDraw.Draw(image)
        
        # 填充随机背景色
        bg_color = self.random_color(self.bg_color_min, self.bg_color_max)
        draw.rectangle([(0, 0), (width, height)], fill=bg_color)
        
        # 绘制干扰线和干扰点
        self.draw_line(draw, width, height)
        self.draw_dot(draw, width, height)
        
        # 绘制每个字符
        for i, char in enumerate(text):
            char_img, pos = self.draw_text(draw, char, i, len(text), width, height)
            if char_img:
                image.paste(char_img, pos, char_img)
        
        return image

    def generate_captcha_text(self, min_length=4, max_length=6):
        """生成验证码文本"""
        length = random.randint(min_length, max_length)
        return ''.join(random.choice(self.data) for _ in range(length))

    def generate_images(self, count, path, img_width=160, img_height=60, min_=4, max_=6):
        """批量生成验证码图片"""
        os.makedirs(path, exist_ok=True)
        
        for i in range(count):
            # 生成验证码文本
            captcha_text = self.generate_captcha_text(min_, max_)
            
            # 生成验证码图片
            img = self.generate_captcha_image(captcha_text, img_width, img_height)
            
            # 保存图片
            filename = f"{captcha_text}_4_2{i+1}.png"
            img.save(os.path.join(path, filename))
            
            # 每生成100张打印一次进度
            if (i + 1) % 100 == 0:
                print(f"阶段4.2: 已生成 {i + 1}/{count} 张")

if __name__ == '__main__':
    try:
        import dataset

        dataset.clear_folder(setting.PREDICT_DATASET_PATH)
        i = int(input('生成数量：'))
        generator = CaptchaGeneratorJS(fonts_dir=setting.NORMAL_FONTS)
        generator.generate_images(
            count=i,
            path=setting.PREDICT_DATASET_PATH,
            img_width=160,
            img_height=60,
            min_=4,
            max_=4
        )
    except:
        pass

