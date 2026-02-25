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
# train.py

import torch
import glob
import os

import dataset
import setting
from setting import Phase5
from evaluate import evaluate_model
from model import CRNN, CTCLoss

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

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"使用设备: {device}")
dataset.save_log(f"当前阶段: 批次={setting.batch_size}, LR={setting.learning_rate}")

start_epoch = 1

def main():
    # 创建模型
    model = CRNN().to(device)
    dataset.save_log(f"模型参数量: {sum(p.numel() for p in model.parameters()):,}")

    # 检查是否有预训练模型
    model_files = glob.glob(f'crnn_*.pth')
    if model_files:
        # 加载最新模型
        model_files.sort(key=os.path.getmtime)
        latest_model = model_files[-1]
        model.load_state_dict(torch.load(latest_model, map_location=device))
        dataset.save_log(f"加载预训练模型: {latest_model}")
    else:
        dataset.save_log("初始化新模型")

    # 使用CTC损失
    ctc_loss = CTCLoss(blank_index=setting.ALL_CHAR_SET_LEN)

    # 优化器 - 使用AdamW
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=setting.learning_rate,
        weight_decay=setting.WEIGHT_DECAY,
        betas=(0.9, 0.999)
    )

    # 学习率调度器 - 余弦退火
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer,
        T_max=setting.num_epochs,
        eta_min=setting.learning_rate * 0.01  # 最小学习率是初始的1%
    )

    # 早停机制
    best_accuracy = 0
    early_stop_counter = 0
    early_stop_patience = 8  # n个epoch无提升则停止

    # 获取数据加载器
    train_dataloader = dataset.get_train_data_loader()

    # 训练循环
    for epoch in range(start_epoch, setting.num_epochs + 1):
        model.train()
        total_loss = 0
        total_samples = 0

        dataset.save_log(f"当前学习率: {optimizer.param_groups[0]['lr']:.6f}")

        for batch_idx, (images, true_labels) in enumerate(train_dataloader):
            images = images.to(device)

            # 准备标签数据
            # 使用dataset.py中的process_batch处理数据
            valid_images, targets, target_lengths, valid_batch_size = dataset.process_batch(
                images, true_labels, device, setting.MAX_CAPTCHA
            )

            # 如果没有有效样本，跳过这个批次
            if valid_batch_size == 0:
                dataset.save_log(f"批次 {batch_idx + 1}: 无有效样本，跳过")
                continue

            # 移动图像到设备
            images = valid_images.to(device)

            # 输入长度 (序列长度 = 特征图宽度)
            input_lengths = torch.full((valid_batch_size,), model.feature_width, dtype=torch.long).to(device)

            # 移动目标张量到设备
            targets = targets.to(device)
            target_lengths = target_lengths.to(device)

            # 更新批次大小
            batch_size = valid_batch_size

            # 前向传播
            optimizer.zero_grad()
            outputs = model(images)

            # 计算损失
            loss = ctc_loss(outputs, targets, input_lengths, target_lengths)

            # 反向传播
            loss.backward()

            # 梯度裁剪
            torch.nn.utils.clip_grad_norm_(
                model.parameters(),
                max_norm=setting.GRADIENT_CLIP
            )

            # 优化
            optimizer.step()

            # 统计
            total_loss += loss.item() * batch_size
            total_samples += batch_size

            # 每n个批次打印一次进度
            if (batch_idx + 1) % 10 == 0:
                avg_loss = total_loss / total_samples
                print(f"Epoch [{epoch}/{setting.num_epochs}] Step [{batch_idx + 1:3d}/{len(train_dataloader)}] Loss: {loss.item():.4f} Avg: {avg_loss:.4f}")
            # 每10n个批次保存一次进度
            if (batch_idx + 1) % 100 == 0:
                avg_loss = total_loss / total_samples
                print("Save log:",end="")
                dataset.save_log(f"Epoch [{epoch}/{setting.num_epochs}] Step [{batch_idx + 1:3d}/{len(train_dataloader)}] Loss: {loss.item():.4f} Avg: {avg_loss:.4f}")
                # save model
                torch.save(model.state_dict, "model.pth")


        # 计算平均损失
        avg_loss = total_loss / total_samples if total_samples > 0 else 0
        dataset.save_log(f"平均损失: {avg_loss:.4f}")

        # 评估模型
        strict_accuracy, relaxed_accuracy = evaluate_model(model)
        eval_accuracy = relaxed_accuracy
        dataset.save_log(f"评价集准确率: {eval_accuracy:.2%}")

        # 检查是否达到目标
        if eval_accuracy >= setting.TARGET_ACCURACY:
            best_accuracy = eval_accuracy   # 达标更新成功率，便于训练结束打印
            model_path = f"./crnn_acc_{eval_accuracy:.4f}.pth"
            torch.save(model.state_dict(), model_path)
            dataset.save_log(f"✓ 达到目标准确率 {setting.TARGET_ACCURACY:.2%}!")
            dataset.save_log(f"模型已保存: {model_path}")
            if setting.CURRENT_PHASE != Phase5:
                dataset.save_log("训练完成!准备进入下一阶段")

            break

        # 更新学习率
        scheduler.step()

        # 保存最佳模型
        if eval_accuracy > best_accuracy:
            best_accuracy = eval_accuracy
            early_stop_counter = 0

            model_path = f"./crnn_best_{best_accuracy:.4f}.pth"
            torch.save(model.state_dict(), model_path)
            dataset.save_log(f"✓ 保存最佳模型: {model_path}")
        else:
            early_stop_counter += 1
            dataset.save_log(f"⚠ 准确率未提升 ({early_stop_counter}/{early_stop_patience})")

            if early_stop_counter >= early_stop_patience:
                dataset.save_log(f"✗ 早停触发: {early_stop_patience}个epoch未提升")
                break

    dataset.save_log(f"\n训练结束，最佳准确率: {best_accuracy:.2%}")


if __name__ == '__main__':
    main()
