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
# api_client.py
"""
验证码识别API客户端示例
爬虫可以使用这个客户端调用识别服务
"""

import requests
import base64
import os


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

class CaptchaAPIClient:
    """验证码API客户端"""

    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url.rstrip('/')

    def recognize_from_file(self, file_path):
        """
        从文件识别验证码

        参数:
            file_path: 图片文件路径

        返回:
            识别结果字符串
        """
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f'{self.base_url}/recognize', files=files)

        return self._parse_response(response)

    def recognize_from_bytes(self, image_bytes, filename="captcha.png"):
        """
        从字节流识别验证码

        参数:
            image_bytes: 图片字节数据
            filename: 文件名

        返回:
            识别结果字符串
        """
        files = {'file': (filename, image_bytes, 'image/png')}
        response = requests.post(f'{self.base_url}/recognize', files=files)

        return self._parse_response(response)

    def recognize_from_base64(self, base64_image):
        """
        从Base64字符串识别验证码

        参数:
            base64_image: base64编码的图片字符串

        返回:
            识别结果字符串
        """
        data = {'image': base64_image}
        response = requests.post(
            f'{self.base_url}/recognize/base64',
            json=data,
            headers={'Content-Type': 'application/json'}
        )

        return self._parse_response(response)

    def recognize_from_url(self, image_url):
        """
        从URL识别验证码

        参数:
            image_url: 图片URL地址

        返回:
            识别结果字符串
        """
        data = {'url': image_url}
        response = requests.post(
            f'{self.base_url}/recognize/url',
            json=data,
            headers={'Content-Type': 'application/json'}
        )

        return self._parse_response(response)

    def _parse_response(self, response):
        """解析API响应"""
        try:
            result = response.json()
            if result.get('success'):
                return result.get('result', '')
            else:
                print(f"识别失败: {result.get('error')}")
                return None
        except Exception as e:
            print(f"解析响应失败: {e}")
            return None

    def health_check(self):
        """检查服务状态"""
        try:
            response = requests.get(f'{self.base_url}/health', timeout=5)
            return response.json()
        except:
            return None


# 使用示例
if __name__ == '__main__':
    # 创建客户端
    client = CaptchaAPIClient("http://localhost:5000")

    # 检查服务状态
    health = client.health_check()
    if health:
        print(f"服务状态: {health}")
    else:
        print("服务不可用")
        exit(1)

    from os import listdir, rename

    # 测试示例
    dir = 'dataset'
    for i in listdir(dir):
        img = dir + '/' + i

        # 示例1：从文件识别
        # if os.path.exists(img):
        #     result = client.recognize_from_file(img)
        #     print(f"文件识别结果: {i}:{result}")

        # 示例2：从Base64识别
        with open(img, 'rb') as f:
            base64_str = base64.b64encode(f.read()).decode('utf-8')
            result = client.recognize_from_base64(base64_str)
            print(f"Base64识别结果: 文件:{i} -> 结果:{result}")

    # 示例3：从URL识别
    # result = client.recognize_from_url('http://example.com/captcha.png')
    # print(f"URL识别结果: {result}")