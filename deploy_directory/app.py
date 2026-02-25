#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CapCRNN - A High-Accuracy Captcha Recognition System Based on CRNN
Copyright (C) 2026  李明达

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

Contact: limingda1212@outlook.com
"""
# main.py
"""
验证码识别API服务
通过HTTP接收验证码图片，使用训练好的CRNN模型进行识别
"""

def show_gpl_notice():
    """显示GPL要求的版权声明"""
    print("""
    CapCRNN - A High-Accuracy Captcha Recognition System Based on CRNN
    Copyright (C) 2026  李明达

    本程序是自由软件：您可以根据自由软件基金会发布的
    GNU通用公共许可证第三版或（您选择的）任何更高版本
    重新分发和/或修改它。

    本程序分发的目的是希望它有用，但没有任何担保；
    甚至没有适销性或特定用途适用性的隐含担保。
    有关更多详细信息，请参阅GNU通用公共许可证。

    您应该已经随本程序收到了GNU通用公共许可证的副本。
    如果没有，请访问 <https://www.gnu.org/licenses/>。
    """)

    # GPL建议添加的命令提示
    print("""\n保修信息:
    本程序不提供任何担保，在法律允许的最大范围内。
    详细条款请参考GNU通用公共许可证第15、16条。
    """)

    print("""再分发条件:
    您可以自由地再分发本程序，但必须遵守以下条件：
    1.保留原始版权声明和许可证信息
    2.提供完整的源代码
    3.修改后的版本必须以相同许可证发布
    完整条款请查看GNU通用公共许可证。
    """)

show_gpl_notice()

from flask import Flask, request, jsonify
from PIL import Image
import io
import torch
import numpy as np
import base64
from datetime import datetime
from gevent import pywsgi
import os
import glob
import requests
from collections import Counter

# 导入项目模块
from data.setting import ALL_CHAR_SET, ALL_CHAR_SET_LEN, IMAGE_WIDTH, IMAGE_HEIGHT, logger
from data.model import CRNN

app = Flask(__name__)

class CaptchaRecognizer:
    """验证码识别器"""

    def __init__(self, model_path=None):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"使用设备: {self.device}")

        # 加载模型
        self.model = CRNN().to(self.device)
        self.load_model(model_path)
        self.model.eval()

        # 字符集
        self.char_set = ALL_CHAR_SET
        self.blank_index = ALL_CHAR_SET_LEN

        logger.info("验证码识别器初始化完成")

    def load_model(self, model_path=None):
        """加载训练好的模型"""
        if model_path and os.path.exists(model_path):
            model_file = model_path
        else:
            # 自动查找最佳模型
            model_files = glob.glob(f'./data/crnn_*.pth')
            if not model_files:
                raise FileNotFoundError("未找到训练好的模型文件")

            # 优先选择准确率最高的模型
            best_acc = -1
            best_file = None
            for file in model_files:
                try:
                    if 'best' in file or 'acc' in file:
                        # 从文件名中提取准确率
                        acc_str = file.split('_')[-1].replace('.pth', '')
                        acc = float(acc_str)
                        if acc > best_acc:
                            best_acc = acc
                            best_file = file
                except:
                    continue

            if best_file:
                model_file = best_file
                logger.info(f"选择准确率最高的模型: {best_file}")
            else:
                model_file = model_files[-1]  # 选择最新的模型
                logger.info(f"选择最新模型: {model_file}")

        try:
            self.model.load_state_dict(torch.load(model_file, map_location=self.device))
            logger.info(f"成功加载模型: {model_file}")
        except Exception as e:
            logger.error(f"加载模型失败: {e}")
            raise

    def convert_captcha_image(self, input_path, output_path, target_width=160, target_height=60):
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

            # 情况1：图片尺寸正好符合要求
            if orig_width == target_width and orig_height == target_height:
                img.save(output_path)
                return

            # 计算缩放比例 (保持宽高比)
            width_ratio = target_width / orig_width
            height_ratio = target_height / orig_height

            # 情况2：两边都小于目标尺寸 (等比例放大)
            if orig_width < target_width and orig_height < target_height:
                # 选择能填满目标区域的缩放比例
                scale = max(width_ratio, height_ratio)

            # 情况3：一边大于一边小于 (等比例缩小到长边符合要求)
            elif (orig_width > target_width and orig_height < target_height) or \
                    (orig_width < target_width and orig_height > target_height):
                # 选择能确保长边符合要求的缩放比例
                scale = min(width_ratio, height_ratio)

            # 情况4：两边都大于目标尺寸 (等比例缩小到短边符合要求)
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
            bg_color = self.get_dominant_color(img)

            # 用背景色填充新图像
            new_img.paste(bg_color, (0, 0, target_width, target_height))

            # 将缩放后的图像粘贴到中心位置
            new_img.paste(resized_img, (paste_x, paste_y))

            # 保存结果
            new_img.save(output_path)

    def get_dominant_color(self, img, sample_size=1000):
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

    def preprocess_image(self, image_bytes):
        """
        预处理图片：转换为标准格式

        参数:
            image_bytes: 图片二进制数据

        返回:
            预处理后的torch张量
        """
        try:
            # 从字节流打开图片
            image = Image.open(io.BytesIO(image_bytes))

            # 如果是RGBA，转换为RGB
            if image.mode == 'RGBA':
                # 创建白色背景
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[3])
                image = background
            elif image.mode != 'RGB':
                image = image.convert('RGB')

            # 转换为标准尺寸
            # 先保存临时文件，然后调用转换函数
            temp_input = f"temp_input_{datetime.now().strftime('%Y%m%d%H%M%S%f')}.png"
            temp_output = f"temp_output_{datetime.now().strftime('%Y%m%d%H%M%S%f')}.png"

            try:
                # 保存临时文件
                image.save(temp_input)

                # 调用转换函数
                self.convert_captcha_image(
                    temp_input,
                    temp_output,
                    target_width=IMAGE_WIDTH,
                    target_height=IMAGE_HEIGHT
                )

                # 加载转换后的图片
                processed_image = Image.open(temp_output)

                # 转换为灰度图
                processed_image = processed_image.convert('L')

                # 转换为numpy数组
                img_array = np.array(processed_image)

                # 归一化
                img_array = img_array / 255.0

                # 添加batch和channel维度
                img_tensor = torch.FloatTensor(img_array).unsqueeze(0).unsqueeze(0)

                return img_tensor

            finally:
                # 清理临时文件
                for temp_file in [temp_input, temp_output]:
                    if os.path.exists(temp_file):
                        try:
                            os.remove(temp_file)
                        except:
                            pass

        except Exception as e:
            logger.error(f"图片预处理失败: {e}")
            raise

    def decode_ctc_predictions(self, preds):
        """
        解码CTC模型的预测结果

        参数:
            preds: 模型输出 (seq_len, batch_size, num_classes)

        返回:
            解码后的字符串
        """
        # 使用贪婪解码
        _, max_index = torch.max(preds, dim=2)  # (seq_len, batch_size)
        max_index = max_index.permute(1, 0)  # (batch_size, seq_len)

        decoded_texts = []
        for batch in max_index:
            # 合并重复的字符并移除空白符
            tokens = []
            prev_char = -1
            for char_idx in batch:
                if char_idx == self.blank_index:
                    # 遇到空白符时重置prev_char
                    prev_char = -1
                    continue

                # 处理重复字符：只有当字符改变时才添加
                if char_idx != prev_char:
                    if char_idx < len(self.char_set):
                        tokens.append(self.char_set[char_idx])
                    prev_char = char_idx
            decoded_texts.append(''.join(tokens))

        return decoded_texts

    def recognize(self, image_bytes):
        """
        识别验证码

        参数:
            image_bytes: 图片二进制数据

        返回:
            识别的字符串
        """
        try:
            # 预处理图片
            img_tensor = self.preprocess_image(image_bytes)
            img_tensor = img_tensor.to(self.device)

            # 模型预测
            with torch.no_grad():
                outputs = self.model(img_tensor)
                predictions = self.decode_ctc_predictions(outputs)

            if predictions:
                return predictions[0]
            else:
                return ""

        except Exception as e:
            logger.error(f"验证码识别失败: {e}")
            raise


# 全局识别器实例
recognizer = None


def init_recognizer():
    """初始化识别器"""
    global recognizer
    try:
        recognizer = CaptchaRecognizer()
        logger.info("验证码识别器初始化成功")
    except Exception as e:
        logger.error(f"初始化识别器失败: {e}")
        raise


@app.route('/')
def index():
    """首页"""
    return jsonify({
        "status": "ok",
        "service": "captcha-recognition-api",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "recognize": "/recognize (POST)",
            "recognize_base64": "/recognize/base64 (POST)"
        }
    })


@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    if recognizer:
        return jsonify({
            "status": "healthy",
            "device": str(recognizer.device),
            "timestamp": datetime.now().isoformat()
        })
    else:
        return jsonify({"status": "not_initialized"}), 503


@app.route('/recognize', methods=['POST'])
def recognize_captcha():
    """
    识别验证码API接口
    接收multipart/form-data格式的图片文件
    """
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({
                "error": "没有上传文件",
                "success": False
            }), 400

        file = request.files['file']

        # 检查文件名
        if file.filename == '':
            return jsonify({
                "error": "没有选择文件",
                "success": False
            }), 400

        # 读取图片字节
        image_bytes = file.read()

        if not image_bytes:
            return jsonify({
                "error": "文件内容为空",
                "success": False
            }), 400

        # 识别验证码
        start_time = datetime.now()
        result = recognizer.recognize(image_bytes)
        elapsed_time = (datetime.now() - start_time).total_seconds()

        logger.info(f"识别完成: {result}, 耗时: {elapsed_time:.3f}秒")

        return jsonify({
            "success": True,
            "result": result,
            "confidence": 1.0,  # 可根据需要添加置信度
            "processing_time": elapsed_time,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"API处理失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/recognize/base64', methods=['POST'])
def recognize_captcha_base64():
    """
    识别验证码API接口（Base64格式）
    接收JSON格式的base64编码图片
    """
    try:
        # 解析JSON数据
        data = request.get_json()

        if not data or 'image' not in data:
            return jsonify({
                "error": "缺少image字段",
                "success": False
            }), 400

        # 解码base64图片
        base64_image = data['image']

        # 移除可能的data URL前缀
        if ',' in base64_image:
            base64_image = base64_image.split(',')[1]

        try:
            image_bytes = base64.b64decode(base64_image)
        except Exception as e:
            return jsonify({
                "error": f"Base64解码失败: {e}",
                "success": False
            }), 400

        # 识别验证码
        start_time = datetime.now()
        result = recognizer.recognize(image_bytes)
        elapsed_time = (datetime.now() - start_time).total_seconds()

        logger.info(f"Base64识别完成: {result}, 耗时: {elapsed_time:.3f}秒")

        return jsonify({
            "success": True,
            "result": result,
            "processing_time": elapsed_time,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"Base64 API处理失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/recognize/url', methods=['POST'])
def recognize_captcha_url():
    """
    识别验证码API接口（URL方式）
    使用requests库
    """
    try:
        # 解析JSON数据
        data = request.get_json()

        if not data or 'url' not in data:
            return jsonify({
                "error": "缺少url字段",
                "success": False
            }), 400

        url = data['url']

        # 下载图片
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            image_bytes = response.content
        except Exception as e:
            return jsonify({
                "error": f"下载图片失败: {e}",
                "success": False
            }), 400

        # 识别验证码
        start_time = datetime.now()
        result = recognizer.recognize(image_bytes)
        elapsed_time = (datetime.now() - start_time).total_seconds()

        logger.info(f"URL识别完成: {result}, 耗时: {elapsed_time:.3f}秒")

        return jsonify({
            "success": True,
            "result": result,
            "processing_time": elapsed_time,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        logger.error(f"URL API处理失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500


def run_server(host='0.0.0.0', port=5000, debug=False):
    """运行Web服务器"""
    # 初始化识别器
    init_recognizer()

    if debug:
        # 调试模式
        app.run(host=host, port=port, debug=True)
    else:
        # 生产模式使用gevent
        server = pywsgi.WSGIServer((host, port), app)
        logger.info(f"服务器启动在 http://{host}:{port}")
        logger.info(f"健康检查: http://{host}:{port}/health")
        logger.info(f"识别接口: http://{host}:{port}/recognize")
        server.serve_forever()


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='验证码识别API服务')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='服务器地址')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口')
    parser.add_argument('--debug', action='store_true', help='调试模式')
    parser.add_argument('--model', type=str, help='指定模型文件路径')

    args = parser.parse_args()

    # 如果指定了模型，传递给初始化函数
    if args.model:
        recognizer = CaptchaRecognizer(args.model)

    run_server(host=args.host, port=args.port, debug=args.debug)