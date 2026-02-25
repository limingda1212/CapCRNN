# -*- coding: UTF-8 -*-
# evaluate.py

import torch
import setting
import dataset
import warnings

warnings.filterwarnings("ignore", message="CUDA initialization")

def get_confusion_groups():
    """定义易混淆字符组"""
    return [
        {'I', 'l', '1', '|'},  # 大写I、小写l、数字1、竖线
        {'O', '0', 'o'},  # 大写O、数字0、小写o
        {'Z', 'z', '2'},  # 大写Z、小写z、数字2
        {'S', 's'},   # {'S', 's', '5', '$'},  # 大写S、小写s、数字5
        # {'B', '8'},  # 大写B、数字8
        {'q', '9'},  # {'g', 'q', '9'},  # 小写g、小写q、数字9
        {'V', 'v'},  # V、v
        {'U', 'u'},  # U、u
        {'W', 'w'},  # W、w
        {'X', 'x'},  # X、x
        {'Y', 'y'},  # Y、y
        {'C', 'c'},  # C、c
        {'K', 'k'},  # K、k
        {'P', 'p'},  # P、p
        # {'F', 'f'},  # F、f
        # {'T', 't'},  # T、t
        # {'D', 'd'},  # D、d
        # {'G', 'g'},  # G、g
        # {'J', 'j'},  # J、j
        # {'L', 'l'},  # L、l
        # {'M', 'm'},  # M、m
        # {'N', 'n'},  # N、n
        # {'R', 'r'},  # R、r
    ]


def is_char_confusable(pred_char, true_char, stage):
    """判断两个字符是否易混淆（根据阶段）"""
    if stage == '1':
        return pred_char == true_char  # 对于简单的:阶段1严格匹配

    # 获取混淆组
    confusion_groups = get_confusion_groups()

    # 查找true_char所在的组
    for group in confusion_groups:
        if true_char in group:
            return pred_char in group

    return pred_char == true_char  # 不在任何混淆组中，严格匹配


def calculate_relaxed_accuracy(predictions, labels, stages):
    """计算放宽后的准确率"""
    correct = 0
    total = len(predictions)

    for pred, true, stage in zip(predictions, labels, stages):
        # 长度必须相同
        if len(pred) != len(true):
            continue

        # 逐个字符比较
        char_correct = True
        for p_char, t_char in zip(pred, true):
            if not is_char_confusable(p_char, t_char, stage):
                char_correct = False
                break

        if char_correct:
            correct += 1

    return correct / total if total > 0 else 0


def evaluate_model(model, dataloader=None):
    """集成评估"""
    device = next(model.parameters()).device
    model.eval()

    if dataloader is None:
        dataloader = dataset.get_eval_data_loader()

    stages = dataset.get_phase(setting.EVAL_DATASET_PATH)

    correct_strict = 0  # 严格匹配
    correct_relaxed = 0  # 放宽匹配
    total = 0
    w_true = 0
    min_true = 0

    # 存储预测结果用于分析
    all_predictions = []
    all_labels = []
    all_stages = []

    with torch.no_grad():
        for images, true_labels in dataloader:
            images = images.to(device)
            outputs = model(images)
            pred_texts = decode_ctc_predictions(outputs)

            for i, pred_text in enumerate(pred_texts):
                # 真实文本,总数
                true_text = true_labels[i]
                total += 1

                # 阶段信息
                stage = stages.get(true_text,"1")
                # print(stage)

                # 严格匹配
                if pred_text == true_text:
                    correct_strict += 1

                # 放宽匹配
                if len(pred_text) == len(true_text):
                    char_correct = True
                    for p_char, t_char in zip(pred_text, true_text):
                        if not is_char_confusable(p_char, t_char, stage):
                            char_correct = False
                            break
                    if char_correct:
                        correct_relaxed += 1

                # 其他统计
                if len(pred_text) == len(true_text):
                    w_true += 1
                if len(pred_text) < 4:
                    min_true += 1

                # 每100个样本打印一次
                if total % 100 == 0:
                    print(f"样本: {total}, 当前放宽准确率: {correct_relaxed / total:.2%}, 当前严格准确率: {correct_strict / total:.2%}")

                # 存储用于分析
                all_predictions.append(pred_text)
                all_labels.append(true_text)
                all_stages.append(stage)

    # 计算各种准确率
    strict_accuracy = correct_strict / total if total > 0 else 0
    relaxed_accuracy = correct_relaxed / total if total > 0 else 0
    w_accuracy = w_true / total if total > 0 else 0
    min_ratio = min_true / total if total > 0 else 0

    # 输出详细统计
    dataset.save_log(f"========= 评估结果 =========")
    dataset.save_log(f"总样本数: {total}")
    dataset.save_log(f"严格匹配正确: {correct_strict}")
    dataset.save_log(f"放宽匹配正确: {correct_relaxed}")
    dataset.save_log(f"严格准确率: {strict_accuracy:.3%}")
    dataset.save_log(f"放宽准确率: {relaxed_accuracy:.3%}")
    dataset.save_log(f"位数正确率: {w_accuracy:.3%} ({w_true}/{total})")
    dataset.save_log(f"预测位数<4的比例: {min_ratio:.3%} ({min_true}/{total})")

    # 分析混淆错误
    analyze_confusion_errors(all_predictions, all_labels, all_stages)

    return strict_accuracy, relaxed_accuracy


def analyze_confusion_errors(predictions, labels, stages):
    """分析混淆错误"""
    confusion_counts = {}
    stage_errors = {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0}

    for pred, label, stage in zip(predictions, labels, stages):
        if len(pred) != len(label):
            continue

        for p_char, l_char in zip(pred, label):
            if p_char != l_char:
                # 检查是否属于混淆组
                confusable = False
                for group in get_confusion_groups():
                    if l_char in group and p_char in group:
                        confusable = True
                        key = f"{l_char}→{p_char}"
                        confusion_counts[key] = confusion_counts.get(key, 0) + 1
                        break

                if confusable:
                    stage_errors[stage] = stage_errors.get(stage, 0) + 1

    # 输出混淆分析
    if confusion_counts:
        dataset.save_wrong_samples(f"\n混淆错误分析:")
        dataset.save_wrong_samples(f"各阶段混淆错误数: {stage_errors}")
        dataset.save_wrong_samples(f"常见混淆对:")
        for pair, count in sorted(confusion_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            dataset.save_wrong_samples(f"  {pair}: {count}次")

def decode_ctc_predictions(preds, blank_index=setting.ALL_CHAR_SET_LEN):
    """
    解码CTC模型的预测结果

    参数:
        preds: 模型输出 (seq_len, batch_size, num_classes)
        blank_index: 空白符的索引

    返回:
        list: 解码后的字符串列表
    """
    # 使用贪婪解码
    _, max_index = torch.max(preds, dim=2)  # (seq_len, batch_size)
    max_index = max_index.permute(1, 0)  # (batch_size, seq_len)

    decoded_texts = []
    for batch in max_index:
        # 合并重复的字符并移除空白符 - 修复重复字符问题
        tokens = []
        prev_char = -1
        for char_idx in batch:
            if char_idx == blank_index:
                # 遇到空白符时重置prev_char
                prev_char = -1
                continue
            
            # 处理重复字符：只有当字符改变时才添加
            if char_idx != prev_char:
                if char_idx < len(setting.ALL_CHAR_SET):
                    tokens.append(setting.ALL_CHAR_SET[char_idx])
                prev_char = char_idx
        decoded_texts.append(''.join(tokens))

    # 可选：验证输出长度
    seq_len, batch_size, num_classes = preds.shape
    if seq_len != 40:  # 应该等于feature_width
        print(f"警告：序列长度{seq_len}不等于预期的40")
    # print(decoded_texts)
    return decoded_texts
