# individual_eval.py

from evaluate import decode_ctc_predictions,is_char_confusable
from model import CRNN
import dataset
import setting
import torch
import generate

import os

# 基本信息
max_ = setting.MAX_CAPTCHA
min_ = setting.MIN_CAPTCHA
font1 = setting.NORMAL_FONTS
font2 = setting.HANDWRITING_FONTS
path = setting.INDIVIDUAL_EVAL_DATASET_PATH
info = ""

# 独立运行评估
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = CRNN().to(device)

# 加载指定模型
model_file = './crnn_best_0.9745.pth'

if os.path.exists(model_file):
    model.load_state_dict(torch.load(model_file, map_location=device))
else:
    # 加载最优模型
    import glob
    model_files = glob.glob(f'crnn_*_*.pth')
    if model_files:
        # 查找准确率最高的模型
        best_file = None
        best_acc = -1
        for file in model_files:
            try:
                acc_str = file.split('_')[-1].replace('.pth', '')
                acc = float(acc_str)
                if acc > best_acc:
                    best_acc = acc
                    best_file = file
            except:
                continue

        if best_file:
            model_file = best_file
            model.load_state_dict(torch.load(model_file, map_location=device))
    else:
        print("没有模型")
        exit(0)

print(f"加载模型: {model_file}")

def evaluate_model(model, dataloader=None):
    """独立评估函数"""
    device = next(model.parameters()).device
    model.eval()

    # 加载评估
    if dataloader is None:
        dataloader = dataset.get_individua_eval_data_loader()

    stages = dataset.get_phase(path)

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
    print(f"========= 评估结果 =========")
    print(f"总样本数: {total}")
    print(f"严格匹配正确: {correct_strict}")
    print(f"放宽匹配正确: {correct_relaxed}")
    print(f"严格准确率: {strict_accuracy:.3%}")
    print(f"放宽准确率: {relaxed_accuracy:.3%}")
    print(f"位数正确率: {w_accuracy:.3%} ({w_true}/{total})")
    print(f"预测位数<4的比例: {min_ratio:.3%} ({min_true}/{total})")

    # 保存
    dataset.save_result(model_name=model_file,result=[f"{info}",f"{strict_accuracy:.3%}", f"{relaxed_accuracy:.3%}", f"{w_accuracy:.3%}", f"{min_ratio:.3%}"])


    return strict_accuracy, relaxed_accuracy

def phase_1_predict():
    global info

    info = "普通体-无干扰纯色背景"
    print(info)
    dataset.clear_folder(path)
    generate.generated_1(1000, path, font1)
    evaluate_model(model)

    info = "手写体-无干扰纯色背景"
    print(info)
    dataset.clear_folder(path)
    generate.generated_1(1000, path, font2)
    evaluate_model(model)

def phase_2_predict():
    global info

    info = "普通体-背景多灰线版"
    print(info)
    dataset.clear_folder(path)
    generate.generated_3(1000, path, min_, max_)
    evaluate_model(model)

    info = "普通体-较少干扰点版"
    print(info)
    dataset.clear_folder(path)
    generate.generated_4(1000, path, font1)
    evaluate_model(model)

    info = "手写体-较少干扰点版"
    print(info)
    dataset.clear_folder(path)
    generate.generated_4(1000, path, font2)
    evaluate_model(model)

def phase_3_predict():
    global info

    info = "普通体-融化效果"
    print(info)
    dataset.clear_folder(path)
    generate.generated_5(1000, path, font1, min_, max_)
    evaluate_model(model)

    info = "普通体-模糊像素风"
    print(info)
    dataset.clear_folder(path)
    generate.generated_7(1000, path, font1)
    evaluate_model(model)

    info = "手写体-融化效果"
    print(info)
    dataset.clear_folder(path)
    generate.generated_5(1000, path, font2, min_, max_)
    evaluate_model(model)

    info = "手写体-模糊像素风"
    print(info)
    dataset.clear_folder(path)
    generate.generated_7(1000, path, font2)
    evaluate_model(model)

def phase_4_predict():
    global info

    info = "普通体-对比度降低,字符扭曲"
    print(info)
    dataset.clear_folder(path)
    generate.generated_8(1000, path, font1, min_, max_)
    evaluate_model(model)

    info = "普通体-更严重的扭曲,更大的字体大小差异"
    print(info)
    dataset.clear_folder(path)
    generate.generated_9(1000, path, font1)
    evaluate_model(model)

    info = "手写体-更严重的扭曲,更大的字体大小差异"
    print(info)
    dataset.clear_folder(path)
    generate.generated_9(1000, path, font2)
    evaluate_model(model)

    info = "普通体-带各种背景"
    print(info)
    dataset.clear_folder(path)
    generate.generated_10(1000, path, font1)
    evaluate_model(model)

    info = "手写体-带各种背景"
    print(info)
    dataset.clear_folder(path)
    generate.generated_10(1000, path, font2)
    evaluate_model(model)

    info = "普通体-字符阴影"
    print(info)
    dataset.clear_folder(path)
    generate.generated_11(1000, path)
    evaluate_model(model)

def phase_5_predict():
    global info

    info = "全混合"
    print(info)
    dataset.clear_folder(path)
    generate.generated_1(250, path, font1)
    generate.generated_1(250, path, font2)
    generate.generated_2(250, path, font1, min_, max_)
    generate.generated_2(250, path, font2, min_, max_)
    generate.generated_3(250, path, min_, max_)
    generate.generated_4(250, path, font2)
    generate.generated_4(250, path, font1)
    generate.generated_5(250, path, font1, min_, max_)
    generate.generated_5(250, path, font2, min_, max_)
    generate.generated_7(250, path, font1)
    generate.generated_7(250, path, font2)
    generate.generated_8(250, path, font1, min_, max_)
    generate.generated_9(250, path, font1)
    generate.generated_9(250, path, font2)
    generate.generated_10(250, path, font1)
    generate.generated_10(250, path, font2)
    generate.generated_11(250, path)
    evaluate_model(model)


if __name__ == "__main__":
    while True:
        print("1-5正常阶段,0全部测试,a不生成直接测试")
        phase = input("阶段选择(0,1-5):")

        if phase == "1":
            phase_1_predict()
        elif phase == "2":
            phase_2_predict()
        elif phase == "3":
            phase_3_predict()
        elif phase == "4":
            phase_4_predict()
        elif phase == "5":
            phase_5_predict()
        elif phase == "0":
            phase_1_predict()
            phase_2_predict()
            phase_3_predict()
            phase_4_predict()
            phase_5_predict()
        elif phase == "a":
            info = "直接测试"
            print(info)
            evaluate_model(model)

        else:
            break

