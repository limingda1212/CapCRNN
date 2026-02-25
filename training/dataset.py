# -*- coding: UTF-8 -*-
# dataset.py

import os
import random
from torch.utils.data import DataLoader, Dataset
import torchvision.transforms as transforms
import torch
from PIL import Image, ImageFilter, ImageEnhance
from datetime import datetime
import torch.nn as nn
import csv

import setting


# ====== 1. 数据增强类 ======
class CaptchaAugmentation:
    """验证码专用的数据增强"""

    def __init__(self, p=0.5):
        self.p = p

    def __call__(self, img):
        # 确保图像为灰度模式
        if img.mode != "L":
            img = img.convert("L")

        # 随机应用各种增强
        if random.random() < self.p:
            # 随机对比度
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(random.uniform(0.8, 1.2))

        if random.random() < self.p:
            # 随机亮度
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(random.uniform(0.8, 1.2))

        if random.random() < self.p:
            # 随机锐化
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(random.uniform(0.5, 1.5))

        if random.random() < self.p:
            # 高斯模糊（轻微）
            img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0, 0.5)))

        if random.random() < self.p:
            # 随机弹性扭曲（模拟验证码扭曲）
            w, h = img.size
            dx = random.randint(-1, 1)
            dy = random.randint(-1, 1)
            img = img.transform((w, h), Image.AFFINE,
                                (1, 0, dx, 0, 1, dy),
                                fillcolor=0)

        return img


# ====== 2. Transform定义 ======
# 训练transform（包含数据增强）
train_transform = transforms.Compose([
    transforms.Grayscale(),
    CaptchaAugmentation(p=0.7),  # 70%概率应用增强
    transforms.Resize((setting.IMAGE_HEIGHT, setting.IMAGE_WIDTH)),
    transforms.ToTensor(),
])

# 评估transform（不包含数据增强）
eval_transform = transforms.Compose([
    transforms.Grayscale(),
    transforms.Resize((setting.IMAGE_HEIGHT, setting.IMAGE_WIDTH)),
    transforms.ToTensor(),
])


# ====== 3. 数据集类 ======
class CaptchaDataset(Dataset):
    def __init__(self, folder, transform=None):
        self.image_paths = [os.path.join(folder, f) for f in os.listdir(folder)
                            if f.lower().endswith((".png", ".jpg", ".jpeg"))]
        self.transform = transform

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        image_path = self.image_paths[idx]
        image = Image.open(image_path)

        # 获取标签（文件名格式为"标签_其他信息.扩展名"）
        filename = os.path.basename(image_path)
        label = filename.split("_")[0]

        if self.transform:
            image = self.transform(image)

        return image, label

def get_phase(folder):
    """获取阶段信息"""
    image_paths = [f for f in os.listdir(folder)
                        if f.lower().endswith((".png", ".jpg", ".jpeg"))]
    stages = {}
    for image_path in image_paths:
        stages[image_path.split("_")[0]] = image_path.split("_")[1].strip(".png")
    return stages

# ====== 4. Collate函数 ======
def crnn_collate_fn(batch):
    """自定义collate函数处理变长标签"""
    images = []
    labels = []

    for image, label in batch:
        images.append(image)
        labels.append(label)

    # 将图像堆叠成张量
    images = torch.stack(images, dim=0)

    return images, labels


# ====== 5. 数据加载器函数 ======
def get_train_data_loader(batch_size=None):
    """获取训练数据加载器"""
    if batch_size is None:
        batch_size = setting.batch_size

    dataset = CaptchaDataset(setting.TRAIN_DATASET_PATH, transform=train_transform)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        collate_fn=crnn_collate_fn,
        num_workers=2,  # 适当的工作进程数
        pin_memory=True if torch.cuda.is_available() else False
    )


def get_eval_data_loader(batch_size=1):
    """获取集成评估数据加载器"""
    dataset = CaptchaDataset(setting.EVAL_DATASET_PATH, transform=eval_transform)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        collate_fn=crnn_collate_fn,
        num_workers=1
    )


def get_individua_eval_data_loader(batch_size=1):
    """获取单独评估数据加载器"""
    dataset = CaptchaDataset(setting.INDIVIDUAL_EVAL_DATASET_PATH, transform=eval_transform)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        collate_fn=crnn_collate_fn,
        num_workers=1
    )

def get_predict_data_loader(batch_size=1):
    """获取预测数据加载器"""
    dataset = CaptchaDataset(setting.PREDICT_DATASET_PATH, transform=eval_transform)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=False,  # 预测时不需要shuffle
        collate_fn=crnn_collate_fn,
        num_workers=1
    )

# ====== 6. 训练日志保存函数 ======
def save_log(log):
    """保存+输出 训练日志"""
    with open("./log.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime("%Y-%m-%d_%H:%M:%S")}: {log}\n")
    print(log)

def save_wrong_samples(wrong):
    """保存+输出 错误日志"""
    with open("./wrong.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime("%Y-%m-%d_%H:%M:%S")}: {wrong}\n")

def insert_header(file_path, data):
    with open(file_path, 'r') as file:
        rows = list(csv.reader(file))
    rows.insert(0, data)
    with open(file_path, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerows(rows)
def save_result(model_name, result):
    """保存模型评估结果"""
    file = "./model_eval.csv"
    with open(file,"r", encoding="utf-8") as f:
        reader = csv.reader(f)
        first_row = next(reader)
        if first_row[0] != "模型":
            insert_header(file,["模型", "数据集", "严格准确率", "放宽准确率", "位数正确率", "位数<4率"])
    with open(file, "a", encoding="utf-8") as f:
        writer = csv.writer(f)
        # 准备内容
        result.insert(0, model_name)
        writer.writerow(result)

# ====== 7. 数据统计函数 ======
def analyze_dataset():
    """分析数据集的统计信息"""
    train_dataset = CaptchaDataset(setting.TRAIN_DATASET_PATH)
    eval_dataset = CaptchaDataset(setting.EVAL_DATASET_PATH)

    print("数据集统计信息:")
    print(f"训练集样本数: {len(train_dataset)}")
    print(f"评估集样本数: {len(eval_dataset)}")

    # 统计标签长度分布
    train_lengths = {}
    eval_lengths = {}

    for _, label in train_dataset:
        length = len(label)
        train_lengths[length] = train_lengths.get(length, 0) + 1

    for _, label in eval_dataset:
        length = len(label)
        eval_lengths[length] = eval_lengths.get(length, 0) + 1

    print("\n训练集标签长度分布:")
    for length in sorted(train_lengths.keys()):
        print(f"  长度{length}: {train_lengths[length]}个 ({train_lengths[length] / len(train_dataset):.1%})")

    print("\n评估集标签长度分布:")
    for length in sorted(eval_lengths.keys()):
        print(f"  长度{length}: {eval_lengths[length]}个 ({eval_lengths[length] / len(eval_dataset):.1%})")

# ====== 8. 批次数据处理函数 ======
def process_batch(images, true_labels, device, max_captcha=setting.MAX_CAPTCHA):
    """
    处理批次数据，过滤无效标签，返回有效数据

    参数:
        images: 原始图像张量
        true_labels: 原始标签列表
        device: 设备（cpu/cuda）
        max_captcha: 最大验证码长度

    返回:
        valid_images: 有效图像张量 [batch, 1, height, width]
        valid_targets: 填充后的目标张量 [batch, max_len]
        valid_target_lengths: 目标长度张量 [batch]
        batch_size: 有效样本数量
    """
    valid_images = []
    valid_targets = []
    valid_target_lengths = []

    for img, label in zip(images, true_labels):
        # 验证标签格式
        if not isinstance(label, str):
            save_log(f"警告: 标签不是字符串类型: {type(label)}，跳过")
            continue

        # 验证标签长度
        if len(label) != max_captcha:
            save_log(f"警告: 标签长度错误，期望{max_captcha}，实际{len(label)}: '{label}'，跳过")
            continue

        # 验证字符是否在字符集中
        try:
            indices = [setting.ALL_CHAR_SET.index(c) for c in label]
        except ValueError as e:
            save_log(f"警告: 标签包含非法字符: '{label}'，错误: {e}，跳过")
            continue

        valid_images.append(img)
        valid_targets.append(torch.tensor(indices, dtype=torch.long))
        valid_target_lengths.append(len(indices))

    # 如果没有有效样本，返回None
    if not valid_images:
        return None, None, None, 0

    # 堆叠有效图像
    valid_images = torch.stack(valid_images)

    # 创建填充后的目标张量
    targets_padded = nn.utils.rnn.pad_sequence(
        valid_targets,
        batch_first=True,
        padding_value=setting.ALL_CHAR_SET_LEN
    )

    target_lengths_tensor = torch.tensor(valid_target_lengths, dtype=torch.long)

    return valid_images, targets_padded, target_lengths_tensor, len(valid_images)

# ====== 9. 训练数据清空 ======
def clear_folder(path):
    """清空文件夹但不删除文件夹本身"""
    if not os.path.exists(path):
        return

    print(f"清空文件夹: {path}")
    for filename in os.listdir(path):
        file_path = os.path.join(path, filename)
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                clear_folder(file_path)
                os.rmdir(file_path)
        except Exception as e:
            print(f"删除错误 {file_path}: {e}")

if __name__ == '__main__':
    # 分析数据集的统计信息
    analyze_dataset()
