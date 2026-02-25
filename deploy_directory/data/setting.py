# -*- coding: UTF-8 -*-
# setting.py

import logging
import sys


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('./data/api_service.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# 字符集设置
ALL_CHAR_SET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
ALL_CHAR_SET_LEN = len(ALL_CHAR_SET)

# 图像尺寸
IMAGE_HEIGHT = 60
IMAGE_WIDTH = 160
