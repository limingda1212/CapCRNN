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

from threading import Thread
import dataset

import setting
import phase1_1
import phase1_2

import phase2_1
import phase2_2

import phase3_1
import phase3_2
import phase3_3

import phase4_1
import phase4_2
import phase4_3
import phase4_4


# ALL_CHAR_SET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@#$%&?*!'  # 字符集
# ALL_CHAR_SET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'  # 字符集
ALL_CHAR_SET = setting.ALL_CHAR_SET

LIST_CHAR_SET = []
for char in ALL_CHAR_SET:
    LIST_CHAR_SET.append(char)


# 阶段1
def generated_1(count, path, font):
    # 纯色背景

    # 初始化生成器（字体文件夹可根据实际修改，无则自动用系统字体）
    generator = phase1_1.Stage1CaptchaGenerator(fonts_dir=font)

    # 批量生成1000张第一阶段训练用验证码（可调整数量）
    generator.batch_generate(
        count=count,  # 生成数量
        save_dir=path,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
    print(f"1-1-1号 : 已生成{count}张")

def generated_2(count, path,font, min_, max_):
    # 纯色背景

    dataset = phase1_2.generate_captcha_dataset(count, fonts_dir=font, font_size=32, image_size=(160, 60), data=LIST_CHAR_SET,
                                       min_=min_,
                                       max_=max_)
    phase1_2.save_captcha_dataset(count, dataset, path)
    print(f"1-2-2号 : 已生成{count}张")

# 阶段2
def generated_3(count, path, min_, max_):
    # 背景多灰线
    phase2_1.generate_captcha(count, output_dir=path, img_width=160, img_height=60, data=ALL_CHAR_SET,
                     min_=min_, max_=max_)
    print(f"2-1-3号 : 已生成{count}张")

def generated_4(count, path,font):
    # 平常见到的,干扰线点较少

    # 初始化生成器（可选配置纹理文件夹，无则不启用纹理）
    generator = phase2_2.Stage2CaptchaGenerator(
        fonts_dir=font,  # 字体文件夹（无则自动用系统字体）
        texture_dir="textures"  # 纹理文件夹（可选，无则跳过纹理）
    )

    # 批量生成
    generator.batch_generate(
        count,  # 生成数量
        save_dir=path,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
    print(f"2-2-4号 : 已生成{count}张")

# 阶段3
def generated_5(count, path, font, min_, max_):
    # 融化效果
    phase3_1.generate_dataset(
        num_images=count,
        output_dir=path,
        img_width=160,
        img_height=60,
        fonts_dir=font,
        texture_dir='textures',
        data=ALL_CHAR_SET,
        min_=min_,
        max_=max_
    )
    print(f"3-1-5号 : 已生成{count}张")

# !
def generated_6(count, path, font):
    # 与 generated_4 差不多,但是干扰线点增多

    # 初始化生成器（纹理文件夹可选，无则跳过纹理）
    generator = phase3_2.Stage3CaptchaGenerator(
        fonts_dir=font,  # 字体文件夹（无则自动用系统字体）
        texture_dir="textures"  # 纹理文件夹（可选，增强干扰）
    )

    # 批量生成
    generator.batch_generate(
        count,  # 生成数量
        save_dir=path,  # 保存目录
        width=160,  # 图片宽度
        height=60  # 图片高度
    )
    print(f"3-2-6号 : {count}张")

def generated_7(count, path, font):
    phase3_3.generate_and_save_captcha(count, font, path)
    print(f"3-3-7号 : 已生成{count}张")

# 阶段4
def generated_8(count, path, font, min_, max_):
    # 对比度降低,字符扭曲

    phase4_1.generate_images(count, path, data=LIST_CHAR_SET, img_width=160, img_height=60,
                    fonts_dir=font,
                    min_=min_, max_=max_)
    print(f"4-1-8号 : 已生成{count}张")

def generated_9(count, path, font):
    # 与generated_6差不多,更严重的扭曲,更大的字体大小差异

    generator = phase4_2.CaptchaGeneratorJS(fonts_dir=font)
    generator.generate_images(
        count,
        path=path,
        img_width=160,
        img_height=60,
        min_=4,
        max_=4
    )
    print(f"4-2-9号 : 已生成{count}张")

def generated_10(count, path, font):
    # 带各种背景

    # 初始化生成器
    generator = phase4_3.Stage4CaptchaGenerator(
        fonts_dir=font,
        texture_dir="textures",
        bg_images_dir="textures"
    )

    # 批量生成
    generator.batch_generate(
        count,  # 生成数量
        save_dir=path,
        width=160,
        height=60
    )
    print(f"4-3-10号 : 已生成{count}张")

def generated_11(count, path):
    # 阴影版
    phase4_4.generate_images(
        count,
        path,

    )
    print(f"4-4-11号 : 已生成{count}张")
    
def clear_generate():
    print("清理")

    path_eval = setting.EVAL_DATASET_PATH
    path_train = setting.TRAIN_DATASET_PATH
    path_predict = setting.PREDICT_DATASET_PATH
    path_individual_eval = setting.INDIVIDUAL_EVAL_DATASET_PATH
    
    print("清理选择")
    i = 1
    path = [path_eval, path_train, path_predict, path_individual_eval]
    for folder in path:
        print(f"{i} : {folder}")
        i += 1
    clear_choice = input(f"选择(1-{i}):")
    if clear_choice in ["1","2","3","4"]:
        dataset.clear_folder(path[int(clear_choice)-1])
    else:
        print("错误")

def phase_1_generate():
    print("阶段1")
    max_ = setting.MAX_CAPTCHA
    min_ = setting.MIN_CAPTCHA
    font = setting.NORMAL_FONTS

    path_eval = setting.EVAL_DATASET_PATH
    path_train = setting.TRAIN_DATASET_PATH

    # 清空之前的
    
    dataset.clear_folder(path_eval)
    dataset.clear_folder(path_train)

    generated_1(50000, path_train,font)
    generated_2(50000,path_train,font,min_,max_)

    generated_1(1000,path_eval,font)
    generated_2(1000,path_eval,font,min_,max_)

def phase_2_generate():
    print("阶段2")
    max_ = setting.MAX_CAPTCHA
    min_ = setting.MIN_CAPTCHA
    font = setting.NORMAL_FONTS

    path_train = setting.TRAIN_DATASET_PATH
    path_eval = setting.EVAL_DATASET_PATH

    # 清空之前的
    
    dataset.clear_folder(path_eval)
    dataset.clear_folder(path_train)

    # 阶段2
    generated_3(24000, path_train, min_, max_)
    generated_4(24000, path_train, font)
    # 混入部分阶段1的
    generated_1(6500, path_train, font)
    generated_2(5000, path_train, font, min_, max_)
    # 加入少量阶段3的
    generated_5(250, path_train, font, min_, max_)
    generated_6(250, path_train, font)


    # 阶段2
    generated_3(900, path_eval, min_, max_)
    generated_4(800, path_eval, font)
    # 混入部分阶段1的
    generated_1(100, path_eval, font)
    generated_2(100, path_eval, font, min_, max_)

def phase_3_generate():
    print("阶段3")
    font1 = setting.NORMAL_FONTS
    font2 = setting.HANDWRITING_FONTS
    max_ = setting.MAX_CAPTCHA
    min_ = setting.MIN_CAPTCHA

    path_train = setting.TRAIN_DATASET_PATH
    path_eval = setting.EVAL_DATASET_PATH

    # 清空之前的
    
    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    dataset.clear_folder(setting.TRAIN_DATASET_PATH)

    # 阶段3
    generated_5(23000, path_train, font1, min_, max_)
    generated_6(23000,path_train,font1)
    # 混入部分阶段1的
    generated_1(5000, path_train, font1)
    generated_2(5000, path_train, font1, min_ ,max_)
    generated_1(500, path_train, font2)
    generated_2(500, path_train, font2, min_, max_)
    # 混入部分阶段2的
    generated_3(5000,path_train,min_, max_)   # 没有手写体的
    generated_4(5000, path_train, font1)
    generated_4(500, path_train, font2)
    # 加入少量阶段4的
    generated_8(500, path_train, font1, min_, max_)
    generated_9(250, path_train, font1)
    generated_10(250, path_train, font1)
    generated_11(250, path_train)

    # 阶段3
    generated_5(1400, path_eval, font1, min_, max_)
    generated_6(1400, path_eval, font1)
    # 混入部分阶段1的
    generated_1(100, path_eval, font1)
    generated_2(100, path_eval ,font1, min_, max_)
    generated_1(50, path_eval, font2)
    generated_2(50, path_eval, font2, min_, max_)
    # 混入部分阶段2的
    generated_3(100, path_eval, min_, max_)  # 没有手写体的
    generated_4(50, path_eval, font1)
    generated_4(50, path_eval, font2)

def phase_4_generate():
    print("阶段4")
    font1 = setting.NORMAL_FONTS
    font2 = setting.HANDWRITING_FONTS
    max_ = setting.MAX_CAPTCHA
    min_ = setting.MIN_CAPTCHA

    path_train = setting.TRAIN_DATASET_PATH
    path_eval = setting.EVAL_DATASET_PATH

    # 清空之前的
    
    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    dataset.clear_folder(setting.TRAIN_DATASET_PATH)

    # 创建线程
    threads_train = [
        Thread(target=generated_1(5000, path_train, font1)),
        Thread(target=generated_1(2500, path_train, font2)),
        
        Thread(target=generated_2(5000, path_train, font1, min_, max_)),
        Thread(target=generated_2(2500, path_train, font2, min_, max_)),
        
        Thread(target=generated_3(5000, path_train, min_, max_)),
        
        Thread(target=generated_4(5000, path_train, font1)),
        Thread(target=generated_4(2500, path_train, font2)),
        
        Thread(target=generated_5(5000, path_train, font1, min_, max_)),
        Thread(target=generated_5(2500, path_train, font2, min_, max_)),
        
        Thread(target=generated_7(5000, path_train, font1)),
        Thread(target=generated_7(2500, path_train, font2)),
        
        Thread(target=generated_8(5000, path_train, font1, min_, max_)),
        
        Thread(target=generated_9(5000, path_train, font1)),
        Thread(target=generated_9(2500, path_train, font2)),
        
        Thread(target=generated_10(5000, path_train, font1)),
        Thread(target=generated_10(2500, path_train, font2)),

        Thread(target=generated_11(5000, path_train)),
    ]

    # 启动所有线程
    for t in threads_train:
        t.start()

    # 等待所有线程完成
    for t in threads_train:
        t.join()

    threads_eval = [
        Thread(target=generated_1(500, path_eval, font1)),
        Thread(target=generated_1(250, path_eval, font2)),
        
        Thread(target=generated_2(500, path_eval, font1, min_, max_)),
        Thread(target=generated_2(250, path_eval, font2, min_, max_)),
        
        Thread(target=generated_3(500, path_eval, min_, max_)),
        
        Thread(target=generated_4(500, path_eval, font1)),
        Thread(target=generated_4(250, path_eval, font2)),
        
        Thread(target=generated_5(500, path_eval, font1, min_, max_)),
        Thread(target=generated_5(250, path_eval, font2, min_, max_)),
        
        Thread(target=generated_7(500, path_eval, font1)),
        Thread(target=generated_7(250, path_eval, font2)),
        
        Thread(target=generated_8(500, path_eval, font1, min_, max_)),
        
        Thread(target=generated_9(500, path_eval, font1)),
        Thread(target=generated_9(250, path_eval, font2)),
        
        Thread(target=generated_10(500, path_eval, font1)),
        Thread(target=generated_10(250, path_eval, font2)),

        Thread(target=generated_11(500, path_eval)),
    ]

    # 启动所有线程
    for t in threads_eval:
        t.start()

    # 等待所有线程完成
    for t in threads_eval:
        t.join()

def phase_5_generate():
    print("阶段5")
    max_ = setting.MAX_CAPTCHA
    min_ = setting.MIN_CAPTCHA
    font1 = setting.NORMAL_FONTS
    font2 = setting.HANDWRITING_FONTS

    path_train = setting.TRAIN_DATASET_PATH
    path_eval = setting.EVAL_DATASET_PATH

    # 清空之前的
    
    dataset.clear_folder(setting.EVAL_DATASET_PATH)
    dataset.clear_folder(setting.TRAIN_DATASET_PATH)

    # 创建线程
    threads_train = [
        Thread(target=generated_1(15000, path_train, font1)),
        Thread(target=generated_1(2500, path_train, font2)),
        
        Thread(target=generated_2(7500, path_train, font1, min_, max_)),
        Thread(target=generated_2(2500, path_train, font2, min_, max_)),
        
        Thread(target=generated_3(5000, path_train, min_, max_)),
        
        Thread(target=generated_4(7500, path_train, font1)),
        Thread(target=generated_4(2500, path_train, font2)),
        
        Thread(target=generated_5(7500, path_train, font1, min_, max_)),
        Thread(target=generated_5(2500, path_train, font2, min_, max_)),
        
        Thread(target=generated_7(7500, path_train, font1)),
        Thread(target=generated_7(5000, path_train, font2)),
        
        Thread(target=generated_8(10000, path_train, font1, min_, max_)),
        
        Thread(target=generated_9(12500, path_train, font1)),
        Thread(target=generated_9(2500, path_train, font2)),
        
        Thread(target=generated_10(7500, path_train, font1)),
        Thread(target=generated_10(2500, path_train, font2)),

        Thread(target=generated_11(10000, path_train)),
    ]

    # 启动所有线程
    for t in threads_train:
        t.start()

    # 等待所有线程完成
    for t in threads_train:
        t.join()


    threads_eval = [
        Thread(target=generated_1(500, path_eval, font1)),
        Thread(target=generated_1(250, path_eval, font2)),
        
        Thread(target=generated_2(500, path_eval, font1, min_, max_)),
        Thread(target=generated_2(250, path_eval, font2, min_, max_)),
        
        Thread(target=generated_3(500, path_eval, min_, max_)),
        
        Thread(target=generated_4(500, path_eval, font1)),
        Thread(target=generated_4(250, path_eval, font2)),
        
        Thread(target=generated_5(500, path_eval, font1, min_, max_)),
        Thread(target=generated_5(250, path_eval, font2, min_, max_)),
        
        Thread(target=generated_7(500, path_eval, font1)),
        Thread(target=generated_7(250, path_eval, font2)),
        
        Thread(target=generated_8(500, path_eval, font1, min_, max_)),
        
        Thread(target=generated_9(500, path_eval, font1)),
        Thread(target=generated_9(250, path_eval, font2)),
        
        Thread(target=generated_10(500, path_eval, font1)),
        Thread(target=generated_10(250, path_eval, font2)),

        Thread(target=generated_11(500, path_eval)),
        
    ]

    # 启动所有线程
    for t in threads_eval:
        t.start()

    # 等待所有线程完成
    for t in threads_eval:
        t.join()


if __name__ == '__main__':
    while True:
        choice = input("阶段选择(1-5;0清空,其他退出):")
        if choice == "1":
            phase_1_generate()
        elif choice == "2":
            phase_2_generate()
        elif choice == "3":
            phase_3_generate()
        elif choice == "4":
            phase_4_generate()
        elif choice == "5":
            phase_5_generate()
        elif choice == "0":
            clear_generate()
        else:
            print("退出")
            break
