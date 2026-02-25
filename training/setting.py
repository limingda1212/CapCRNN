# -*- coding: UTF-8 -*-
# setting.py
import os

# 数据路径
TRAIN_DATASET_PATH = 'dataset' + os.path.sep + 'train'  # 训练集
EVAL_DATASET_PATH = 'dataset' + os.path.sep + 'eval'  # 评价集
PREDICT_DATASET_PATH = 'dataset' + os.path.sep + 'predict'  # 预测集
INDIVIDUAL_EVAL_DATASET_PATH = 'dataset'+ os.path.sep + 'individual_eval'  # 独立评估集
# INDIVIDUAL_EVAL_DATASET_PATH = 'dataset' + os.path.sep + 'predict'

# 字符集设置
ALL_CHAR_SET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
ALL_CHAR_SET_LEN = len(ALL_CHAR_SET)
# 最大4字符,最小4字符,表示模型只支持4字符
MAX_CAPTCHA = 4
MIN_CAPTCHA = 4

# 图像尺寸
IMAGE_HEIGHT = 60
IMAGE_WIDTH = 160

# 字体
NORMAL_FONTS = "fonts/normal_fonts"
HANDWRITING_FONTS = "fonts/handwriting_fonts"

# ====== 五阶段训练配置 ======

# 第一阶段：基础特征学习（简单验证码）
class Phase1:
    num_epochs = 15          # 可适当延长，基础要扎实
    batch_size = 256         # 大批次，加速学习
    learning_rate = 0.003    # 较高学习率
    gradient_clip = 10.0     # 大梯度裁剪
    weight_decay = 0.00001   # 极轻的正则化
    target_accuracy = 0.98   # 目标：98%(基础扎实)
    description = "第一阶段：简单验证码（无噪点，轻微偏转）"

# 第二阶段：噪声适应性训练（加噪点）
class Phase2:
    num_epochs = 20
    batch_size = 128         # 减半批次
    learning_rate = 0.0008    # 降低学习率
    gradient_clip = 5.0      # 中等梯度裁剪
    weight_decay = 0.0001    # 增加正则化
    target_accuracy = 0.80   # 目标稍低（因为有新噪声）
    description = "第二阶段：加入噪点（准确率可能暂时下降）"

# 第三阶段：中等难度巩固
class Phase3:
    num_epochs = 25
    batch_size = 64          # 继续减小批次
    learning_rate = 0.0004   # 中等学习率
    gradient_clip = 3.0      # 适中梯度裁剪
    weight_decay = 0.0003    # 中等正则化
    target_accuracy = 0.85   # 目标：85%
    description = "第三阶段：中等难度验证码"

# 第四阶段：高难度挑战
class Phase4:
    num_epochs = 30
    batch_size = 32          # 小批次
    learning_rate = 0.0002   # 小学习率
    gradient_clip = 2.0      # 较严格梯度裁剪
    weight_decay = 0.0005    # 较强正则化
    target_accuracy = 0.93   # 目标：93%
    description = "第四阶段：高难度验证码（扭曲、密集噪点）"

# 第五阶段：稳定微调
class Phase5:
    num_epochs = 50          # 长周期微调
    batch_size = 16          # 极小批次
    learning_rate = 0.00005  # 极低学习率
    gradient_clip = 1.0      # 严格梯度裁剪
    weight_decay = 0.001     # 强正则化
    target_accuracy = 0.96   # 最终目标：96% - 98%
    description = "第五阶段：全难度混合，稳定微调"

# 选择当前阶段
CURRENT_PHASE = Phase1

# 训练参数
num_epochs = CURRENT_PHASE.num_epochs
batch_size = CURRENT_PHASE.batch_size
learning_rate = CURRENT_PHASE.learning_rate
TARGET_ACCURACY = CURRENT_PHASE.target_accuracy
GRADIENT_CLIP = CURRENT_PHASE.gradient_clip
WEIGHT_DECAY = CURRENT_PHASE.weight_decay

print("基本信息:")
print(f"字符集大小:{ALL_CHAR_SET_LEN}")
print(f"验证码最大长度:{MAX_CAPTCHA}")
print(f"模型输出层大小:{MAX_CAPTCHA * ALL_CHAR_SET_LEN}")
print(f'图像大小:{IMAGE_WIDTH}*{IMAGE_HEIGHT}')
print(f'学习率:{learning_rate:.10f}')
print(f'准确率目标:{TARGET_ACCURACY * 100}%')
