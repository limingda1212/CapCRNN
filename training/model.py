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
# model.py

import torch.nn as nn
import torch
import setting

# CTC损失函数
class CTCLoss(nn.Module):
    def __init__(self, blank_index=setting.ALL_CHAR_SET_LEN):
        super(CTCLoss, self).__init__()
        self.ctc_loss = nn.CTCLoss(blank=blank_index, reduction='mean', zero_infinity=True)
        self.blank_index = blank_index

    def forward(self, log_probs, targets, input_lengths, target_lengths):
        # log_probs: (T, N, C) 其中T是序列长度，N是batch size，C是类别数
        # targets: (N, S) 或 (sum(target_lengths)) 一维张量
        # input_lengths: (N,) 每个输入序列的长度
        # target_lengths: (N,) 每个目标序列的长度

        # 确保log_probs在log_softmax之后
        log_probs = log_probs.log_softmax(2)

        # 将targets转换为一维张量
        targets_flat = torch.cat([t[:l] for t, l in zip(targets, target_lengths)])

        return self.ctc_loss(log_probs, targets_flat, input_lengths, target_lengths)


# CNN+RNN+CTC模型
class CRNN(nn.Module):
    """CRNN模型用于验证码识别

        参数:
            None - 所有参数从setting.py读取

        特征:
            - 动态计算CNN输出维度
            - 使用GRU处理序列
            - CTC损失兼容
            - 支持双向RNN
    """
    def __init__(self):
        super(CRNN, self).__init__()

        # 定义CNN
        # CNN特征提取
        self.cnn = nn.Sequential(
            # 第一层：提取边缘特征
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 输出: [32, 30, 80]

            # 第二层：提取形状特征
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 输出: [64, 15, 40]

            # 第三层：提取高级特征
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d((2, 1)),  # 输出: [128, 7, 40] (保持宽度足够)

            # 添加Dropout防止过拟合
            nn.Dropout2d(0.2)
        )

        # 模拟输入，计算CNN输出维度
        with torch.no_grad():
            dummy_input = torch.randn(1, 1, setting.IMAGE_HEIGHT, setting.IMAGE_WIDTH)
            dummy_output = self.cnn(dummy_input)
            self.feature_channels = dummy_output.size(1)  # 128
            self.feature_height = dummy_output.size(2)  # 7
            self.feature_width = dummy_output.size(3)  # 40

        # 动态计算RNN输入尺寸
        self.rnn_input_size = self.feature_channels * self.feature_height  # 128*7=896

        # 初始化RNN（使用计算出的尺寸）
        self.rnn = nn.GRU(
            input_size=self.rnn_input_size,  # 不再是硬编码
            hidden_size=256,
            num_layers=2,
            bidirectional=True,
            batch_first=True,
            dropout=0.3
        )

        # 输出层
        self.fc = nn.Sequential(
            nn.Linear(512, 256),  # 512 = 256*2 (双向)
            nn.LayerNorm(256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, setting.ALL_CHAR_SET_LEN + 1)  # +1 for CTC blank
        )

        # 初始化权重
        self._initialize_weights()

    def _initialize_weights(self):
        """权重初始化"""
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.Linear):
                nn.init.normal_(m.weight, 0, 0.01)
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0)

    def forward(self, x):
        # CNN特征提取
        cnn_features = self.cnn(x)  # [batch, 128, height, width]

        # 动态获取特征图高度
        batch_size, channels, height, width = cnn_features.size()

        # 准备RNN输入
        # 转换维度: [batch, width, height * channels]
        rnn_input = cnn_features.permute(0, 3, 2, 1).contiguous()  # [batch, width, height, channels]
        rnn_input = rnn_input.view(batch_size, width,-1)  # [batch, width, height*channels] -1让PyTorch自动计算

        # # 维度校验（调试用）
        # assert rnn_input.size(-1) == self.rnn_input_size, \
        #     f"RNN输入维度不匹配！期望{self.rnn_input_size}，实际{rnn_input.size(-1)}"
        # print(f"特征图尺寸: {height}x{width}, 通道数: {channels}, RNN输入维度: {rnn_input_size}")

        # # 验证维度一致性（仅在调试时使用）
        # if hasattr(self, 'feature_height'):
        #     if height != self.feature_height or width != self.feature_width:
        #         print(f"警告：特征图尺寸变化！原：{self.feature_height}x{self.feature_width}，现：{height}x{width}")


        # RNN处理
        rnn_output, _ = self.rnn(rnn_input)  # [batch, width, hidden_size*2]

        # 输出层
        output = self.fc(rnn_output)  # [batch, width, num_classes]

        # 调整维度为 (width, batch, num_classes) 用于CTC
        output = output.permute(1, 0, 2)   # [40, batch, num_classes]

        return output