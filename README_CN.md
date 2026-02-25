# CapCRNN

一个基于CRNN+CTC的端到端不定长验证码识别模型，支持复杂背景、扭曲、粘连、多字体等高难度验证码。  

项目采用**五阶段渐进式训练策略**，在十种不同难度的合成数据集上训练，最终模型在真实复杂验证码上具备高泛化能力。

采用**放宽准确率**判别模型性能(指的是有时模型会遇到`1`,`I`,`l`等在扭曲噪点情况下人类都难以查别的字符,这时开启放宽,阶段一数据由于简单所以不参与放宽)

采用多种字体 **(手写体+打印体)**

---

## ✨ 特点

- **五阶段训练**：从简单无噪到高难扭曲，逐步提升模型鲁棒性。
- **十种数据生成器**：模拟真实世界的各种验证码风格（灰线、点噪、模糊、阴影、纹理背景等）。
- **各种不同的字体**: 使用各种不同字体生成验证码,包括手写体和普通打印体
- **高精度**：在混合难度测试集上整串准确率可达96%+。
- **易部署**：提供Flask API服务，支持文件、Base64、URL三种图片输入方式。
- **细致评估**：可分别测试模型在不同字体、不同难度阶段的表现，并记录易混淆字符错误,提出放宽准确率,增强模型实用性能。

---

## 📁 项目结构

### 训练代码

```
.
├── train.py                 # 训练入口（自动加载最新模型）
├── model.py                 # CRNN模型定义
├── dataset.py               # 数据集加载与预处理
├── evaluate.py              # 模型评估（集成测试集）
├── individual_eval.py       # 分阶段、分字体细粒度评估
├── generate.py              # 五阶段数据生成入口
├── phase*.py                # 各阶段具体数据生成器（phase1_1~phase4_4）
├── setting.py               # 全局配置（字符集、图像尺寸、训练参数）
├── encoding.py              # 字符编码/解码工具
├── img.py                   # 图像标准化工具
├── training_analysis.py     # 训练过程可视化图片生成
├── fonts/                   # 字体文件夹（normal_fonts, handwriting_fonts）
├── textures/                # 背景纹理图片
├── dataset/                 # 训练/评估/预测数据集
│   ├── train/
│   ├── eval/
│   ├── predict/
│   └── individual_eval/
├── log.txt                  # 训练日志和错误记录
└── model_eval.csv           # 细粒度评估结果汇总
```

### 部署代码

```
.
├── app.py                   # Flask API服务
├── data/                    # 模型与配置文件
│   ├── crnn_best_*.pth      # 预训练模型权重
│   ├── model.py             # 模型定义（与训练时一致）
│   └── setting.py           # 配置（与训练时一致）
└── 使用示例/
    ├── api_client.py        # Python调用示例
    └── dataset/             # 测试图片
```

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- PyTorch 1.10+
- 其他依赖：`pip install -r requirements.txt`  
  （主要依赖：torch, torchvision, pillow, numpy, flask, gevent, opencv-python, matplotlib等）

### 安装

```bash
git clone https://github.com/limingda1212/CapCRNN.git
cd ./CapCRNN/training/
pip install -r requirements.txt
```

---

## 🏋️ 训练

### 1. 数据生成

项目内置了五阶段数据生成器，可直接生成训练和评估集：

- 开始前注意:请先下载字体放在`./fonts`目录规定位置,并将提示文件删除(每种字体目录下有一个中文提示+一个英文提示)

```bash
python generate.py
```
根据提示选择阶段（1~5），程序会自动清空原有数据并生成对应阶段的图片（训练集+评估集）。  
生成器需要字体文件（`./fonts/`）和纹理图片（`./extures/`），请自行准备或使用默认字体。


| 数据            | 预览普通体                                                | 预览手写体                                                     |
|---------------|------------------------------------------------------|-----------------------------------------------------------|
| `phase1_1.py` | ![图片](./readme_photos/cap/normal/phase1_1.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase1_1.png "预览图") | 
| `phase1_2.py` | ![图片](./readme_photos/cap/normal/phase1_2.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase1_2.png "预览图") |
| `phase2_1.py` | ![图片](./readme_photos/cap/normal/phase2_1.png "预览图") | 无                                                         |
| `phase2_2.py` | ![图片](./readme_photos/cap/normal/phase2_2.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase2_2.png "预览图") |
| `phase3_1.py` | ![图片](./readme_photos/cap/normal/phase3_1.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase3_1.png "预览图") |
| `phase3_2.py` | ![图片](./readme_photos/cap/normal/phase3_2.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase3_2.png "预览图") |
| `phase3_3.py` | ![图片](./readme_photos/cap/normal/phase3_3.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase3_3.png "预览图") |
| `phase4_1.py` | ![图片](./readme_photos/cap/normal/phase4_1.png "预览图") | 无                                                         |
| `phase4_2.py` | ![图片](./readme_photos/cap/normal/phase4_2.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase4_2.png "预览图") |
| `phase4_3.py` | ![图片](./readme_photos/cap/normal/phase4_3.png "预览图") | ![图片](./readme_photos/cap/handwriting/phase4_3.png "预览图") |
| `phase4_4.py` | ![图片](./readme_photos/cap/normal/phase4_4.png "预览图") | 无                                                         |

### 2. 配置训练参数

编辑 `setting.py` 中的 `CURRENT_PHASE` 类，调整 `num_epochs`、`batch_size`、`learning_rate` 等。  
五阶段配置已预定义（Phase1~Phase5），可直接切换。

### 3. 开始训练

```bash
python train.py
```
- 评估时会出现放宽准确率,**放宽准确率**指的是有时模型会遇到`1`,`I`,`l`等在扭曲噪点情况下人类都难以查别的字符,这时开启放宽,只要 模型 预测结果 在 放宽字符表 中 同一集合 就算这个 字符预测 正确,阶段一数据由于简单所以不参与放宽
- 同理,严格准确率是指模型预测必须与标签完全一致,甚至不允许大小写错误
- 自动加载同目录下最新的 `.pth` 模型继续训练（若无则新建）。
- 每10个batch打印损失，每个epoch结束后在评估集上测试，保存最佳模型 `crnn_best_{acc}.pth`。
- 当达到当前阶段目标准确率或触发早停时结束。
- 切换下一阶段只需修改`setting.py`中的阶段选择,然后运行`generate.py`重新生成此阶段的验证码

### 4. 训练可视化

```bash
python training_analysis.py
```
生成损失曲线和准确率曲线图。

---

## 📊 评估

### 集成测试

```bash
python evaluate.py
```
在 `dataset/eval/` 上评估模型，输出严格准确率、放宽准确率（考虑易混淆字符）、位数正确率等。

### 细粒度分项测试

```bash
python individual_eval.py
```
选择阶段（1~5）或“全部测试”，程序会自动生成对应难度的1000张图片（分普通体/手写体），评估模型并记录结果到 `model_eval.csv`。  
可直观了解模型在不同字体和干扰类型上的表现。

---

## 🖥️ 部署

### 启动API服务

```bash
cd deploy_directory   # 进入部署文件夹
python app.py --host 0.0.0.0 --port 5000
```
可选参数：
- `--model`：指定模型文件路径（默认自动选择 `data/` 下准确率最高的模型）
- `--debug`：启用Flask调试模式

### API接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/recognize` | POST | 接收 `multipart/form-data` 文件，字段名 `file` |
| `/recognize/base64` | POST | JSON格式 `{"image": "base64字符串"}`（可含data URL前缀） |
| `/recognize/url` | POST | JSON格式 `{"url": "图片直链"}` |

**返回示例**：
```json
{
  "success": true,
  "result": "A1B2",
  "processing_time": 0.123,
  "timestamp": "2025-02-14T12:34:56"
}
```

### 客户端调用示例

```python
# api_client.py
import requests

# 文件上传
with open('captcha.png', 'rb') as f:
    resp = requests.post('http://localhost:5000/recognize', files={'file': f})
print(resp.json()['result'])

# Base64
import base64
with open('captcha.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
resp = requests.post('http://localhost:5000/recognize/base64', json={'image': b64})
print(resp.json()['result'])
```

---

## 🧠 模型

我训练好的高泛化能力模型：

- **主干模型**：`crnn_best_0.9605.pth`（在五阶段混合数据集上训练，整串准确率96.05%,泛化能力高）
- **分支微调**：
  - `branch1/`：针对特定风格微调，准确率进一步提升至96.18%(针对训练使用的验证码),但同时对于没见过的高难验证码泛化能力减弱
  - `branch2/`：针对基础第一阶段的微调，准确率94.59%,但实际在96%左右,这个微调分支对于较简单的验证码识别正确率更高

---

### 📈 结果概览

在包含十种不同难度的测试集上，主干模型+分支1模型表现如下：

![图片](./readme_photos/model_branch1.png "分支1(branch1)模型性能柱状图")

经测试,ddddocr在`全混合`数据集中只有`16%`正确率,且已知全混合中有`25%`的无干扰阶段一数据.

而本项目训练模型能达到`95%`左右正确率

---

## 🛠️ 自定义

- **字符集**：修改 `setting.py` 中的 `ALL_CHAR_SET`，重新训练模型。
- **字符长度** 修改 `setting.py` 中的 `MAX_CAPTCHA`.
- **图像尺寸**：调整 `IMAGE_WIDTH` 和 `IMAGE_HEIGHT`，并确保所有生成器输出对应尺寸。
- **易混淆字符组**：在 `evaluate.py` 的 `get_confusion_groups()` 中定义。

---

## 📄 许可证

本项目使用[GPLv3](LICENSE)证书

---

## 🙏 致谢

感谢所有开源验证码生成器和OCR项目的启发。

---

如果有任何问题或建议，欢迎提交Issue或Pull Request。