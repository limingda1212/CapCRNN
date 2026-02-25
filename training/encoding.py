# -*- coding: UTF-8 -*-
# encoding.py

import numpy as np
import setting

def char2pos(c):
    try:
        return setting.ALL_CHAR_SET.index(c)
    except ValueError:
        raise ValueError(f'字符 `{c}` 不在 ALL_CHAR_SET 中，请检查数据和 ALL_CHAR_SET 设置')

def encode(text):
    vector = np.zeros(setting.ALL_CHAR_SET_LEN * setting.MAX_CAPTCHA, dtype=float)
    for i, c in enumerate(text):
        pos = char2pos(c)
        idx = i * setting.ALL_CHAR_SET_LEN + pos
        vector[idx] = 1.0
    return vector

def decode(vec):
    """解码向量为字符串"""
    # 将一维向量重塑为 (MAX_CAPTCHA, ALL_CHAR_SET_LEN) 的矩阵
    char_matrix = vec.reshape(setting.MAX_CAPTCHA, -1)
    # 找出每个位置概率最大的字符索引
    char_indices = char_matrix.argmax(axis=1)
    # 将索引转换为字符
    return ''.join(setting.ALL_CHAR_SET[idx] for idx in char_indices)

if __name__ == '__main__':
    # 测试编码解码
    test_text = "BK7H"
    encoded = encode(test_text)
    decoded = decode(encoded)
    print(f"原始文本: {test_text}")
    print(f"解码结果: {decoded}")
    assert test_text == decoded, "编码解码测试失败！"