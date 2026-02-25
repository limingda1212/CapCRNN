# CapCRNN

[中文翻译版本 | Chinese translation version (click here)](./README_CN.md)

An end-to-end variable-length captcha recognition model based on CRNN+CTC, supporting complex backgrounds, distortion, character adhesion, multiple fonts, and other high-difficulty captchas.

The project adopts a **five-stage progressive training strategy**, trained on ten synthetic datasets of varying difficulty, and the final model exhibits high generalization capability on real-world complex captchas.

**Relaxed accuracy** is used to evaluate model performance (referring to cases where characters like `1`, `I`, `l` are difficult even for humans to distinguish under distortion and noise; relaxation is enabled in such cases. Stage one data is not included in relaxation due to its simplicity).

Multiple fonts are used **(handwritten + printed)**.

---

## ✨ Features

- **Five-stage training**: Progressively improves model robustness from simple noise-free to highly distorted captchas.
- **Ten data generators**: Simulate various real-world captcha styles (gray lines, dot noise, blur, shadows, textured backgrounds, etc.).
- **Various fonts**: Use multiple fonts for captcha generation, including handwritten and regular printed fonts.
- **High accuracy**: Achieves over 96% full-string accuracy on mixed-difficulty test sets.
- **Easy deployment**: Provides a Flask API service supporting three image input methods: file, Base64, and URL.
- **Detailed evaluation**: Can test model performance separately on different fonts and difficulty stages, record easily confused character errors, propose relaxed accuracy, and enhance model practicality.

---

## 📁 Project Structure

### Training Code

```
.
├── train.py                 # Training entry (automatically loads the latest model)
├── model.py                 # CRNN model definition
├── dataset.py               # Dataset loading and preprocessing
├── evaluate.py              # Model evaluation (integrated test set)
├── individual_eval.py       # Fine-grained evaluation by stage and font
├── generate.py              # Five-stage data generation entry
├── phase*.py                # Stage-specific data generators (phase1_1~phase4_4)
├── setting.py               # Global configuration (character set, image size, training parameters)
├── encoding.py              # Character encoding/decoding utilities
├── img.py                   # Image standardization utilities
├── training_analysis.py     # Generate training process visualization images
├── fonts/                   # Font folder (normal_fonts, handwriting_fonts)
├── textures/                # Background texture images
├── dataset/                 # Training/evaluation/prediction datasets
│   ├── train/
│   ├── eval/
│   ├── predict/
│   └── individual_eval/
├── log.txt                  # Training logs and error records
└── model_eval.csv           # Summary of fine-grained evaluation results
```

### Deployment Code

```
.
├── app.py                   # Flask API service
├── data/                    # Model and configuration files
│   ├── crnn_best_*.pth      # Pre-trained model weights
│   ├── model.py             # Model definition (consistent with training)
│   └── setting.py           # Configuration (consistent with training)
└── examples/
    ├── api_client.py        # Python calling example
    └── dataset/             # Test images
```

---

## 🚀 Quick Start

### Requirements

- Python 3.8+
- PyTorch 1.10+
- Other dependencies: `pip install -r requirements.txt`  
  (Main dependencies: torch, torchvision, pillow, numpy, flask, gevent, opencv-python, matplotlib, etc.)

### Installation

```bash
git clone https://github.com/limingda1212/CapCRNN.git
cd ./CapCRNN/training/
pip install -r requirements.txt
```

---

## 🏋️ Training

### 1. Data Generation

The project includes built-in five-stage data generators that can directly generate training and evaluation sets:

- Note: Please download fonts and place them in the `./fonts` directory as required, and delete the prompt files (each font directory contains a Chinese prompt and an English prompt).

```bash
python generate.py
```
Follow the prompts to select a stage (1~5). The program will automatically clear existing data and generate images for the corresponding stage (training set + evaluation set).  
The generator requires font files (`./fonts/`) and texture images (`./textures/`). Please prepare them yourself or use default fonts.

| Data            | Preview Regular                                                | Preview Handwritten                                                     |
|---------------|------------------------------------------------------|-----------------------------------------------------------|
| `phase1_1.py` | ![Image](./readme_photos/cap/normal/phase1_1.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase1_1.png "Preview") | 
| `phase1_2.py` | ![Image](./readme_photos/cap/normal/phase1_2.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase1_2.png "Preview") |
| `phase2_1.py` | ![Image](./readme_photos/cap/normal/phase2_1.png "Preview") | None                                                         |
| `phase2_2.py` | ![Image](./readme_photos/cap/normal/phase2_2.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase2_2.png "Preview") |
| `phase3_1.py` | ![Image](./readme_photos/cap/normal/phase3_1.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase3_1.png "Preview") |
| `phase3_2.py` | ![Image](./readme_photos/cap/normal/phase3_2.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase3_2.png "Preview") |
| `phase3_3.py` | ![Image](./readme_photos/cap/normal/phase3_3.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase3_3.png "Preview") |
| `phase4_1.py` | ![Image](./readme_photos/cap/normal/phase4_1.png "Preview") | None                                                         |
| `phase4_2.py` | ![Image](./readme_photos/cap/normal/phase4_2.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase4_2.png "Preview") |
| `phase4_3.py` | ![Image](./readme_photos/cap/normal/phase4_3.png "Preview") | ![Image](./readme_photos/cap/handwriting/phase4_3.png "Preview") |
| `phase4_4.py` | ![Image](./readme_photos/cap/normal/phase4_4.png "Preview") | None                                                         |

### 2. Configure Training Parameters

Edit the `CURRENT_PHASE` class in `setting.py` to adjust `num_epochs`, `batch_size`, `learning_rate`, etc.  
Five-stage configurations are pre-defined (Phase1~Phase5) and can be switched directly.

### 3. Start Training

```bash
python train.py
```
- Relaxed accuracy appears during evaluation. **Relaxed accuracy** refers to cases where the model encounters characters like `1`, `I`, `l` that are difficult even for humans to distinguish under distortion and noise. When relaxation is enabled, if the model's prediction falls within the same set in the relaxed character table, the character is considered correct. Stage one data is not included in relaxation due to its simplicity.
- Similarly, strict accuracy means the model's prediction must be exactly the same as the label, not even allowing case errors.
- Automatically loads the latest `.pth` model in the same directory to continue training (creates a new one if none exists).
- Prints loss every 10 batches, tests on the evaluation set after each epoch, and saves the best model `crnn_best_{acc}.pth`.
- Ends when the target accuracy for the current stage is reached or early stopping is triggered.
- To switch to the next stage, simply modify the stage selection in `setting.py`, then run `generate.py` to regenerate captchas for that stage.

### 4. Training Visualization

```bash
python training_analysis.py
```
Generates loss curve and accuracy curve plots.

---

## 📊 Evaluation

### Integrated Testing

```bash
python evaluate.py
```
Evaluates the model on `dataset/eval/`, outputting strict accuracy, relaxed accuracy (considering easily confused characters), digit accuracy, etc.

### Fine-grained Sub-item Testing

```bash
python individual_eval.py
```
Select a stage (1~5) or "test all". The program will automatically generate 1000 images of corresponding difficulty (split into regular/handwritten fonts), evaluate the model, and record results in `model_eval.csv`.  
This provides intuitive insight into model performance across different fonts and interference types.

---

## 🖥️ Deployment

### Start API Service

```bash
cd deploy_directory   # Enter the deployment folder
python app.py --host 0.0.0.0 --port 5000
```
Optional parameters:
- `--model`: Specify the model file path (default automatically selects the model with the highest accuracy in `data/`)
- `--debug`: Enable Flask debug mode

### API Endpoints

| Endpoint | Method | Description |
|------|------|------|
| `/health` | GET | Health check |
| `/recognize` | POST | Receives `multipart/form-data` file with field name `file` |
| `/recognize/base64` | POST | JSON format `{"image": "base64 string"}` (can include data URL prefix) |
| `/recognize/url` | POST | JSON format `{"url": "direct image link"}` |

**Response Example**:
```json
{
  "success": true,
  "result": "A1B2",
  "processing_time": 0.123,
  "timestamp": "2025-02-14T12:34:56"
}
```

### Client Example

```python
# api_client.py
import requests

# File upload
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

## 🧠 Model

My trained high-generalization models:

- **Backbone model**: `crnn_best_0.9605.pth` (trained on the five-stage mixed dataset, 96.05% full-string accuracy, high generalization)
- **Branch fine-tuned models**:
  - `branch1/`: Fine-tuned for specific styles, accuracy further improved to 96.18% (for the captchas used in training), but generalization on unseen high-difficulty captchas is reduced.
  - `branch2/`: Fine-tuned on the basic first stage, accuracy 94.59%, but actually around 96% in practice. This fine-tuned branch has higher recognition accuracy for simpler captchas.

---

### 📈 Results Overview

On a test set containing ten different difficulty levels, the performance of the backbone model + branch1 model is as follows:

![Image](./readme_photos/model_branch1.png "Performance bar chart of branch1 model")

Tests show that ddddocr only achieves `16%` accuracy on the `full mixed` dataset, which is known to contain `25%` interference-free stage one data.

In contrast, the model trained in this project achieves around `95%` accuracy.

---

## 🛠️ Customization

- **Character set**: Modify `ALL_CHAR_SET` in `setting.py` and retrain the model.
- **Character length**: Modify `MAX_CAPTCHA` in `setting.py`.
- **Image size**: Adjust `IMAGE_WIDTH` and `IMAGE_HEIGHT`, ensuring all generators output the corresponding size.
- **Confusable character groups**: Define in `get_confusion_groups()` in `evaluate.py`.

---

## 📄 License

This project is licensed under the [GPLv3](LICENSE) license.

---

## 🙏 Acknowledgements

Thanks to all open-source captcha generator and OCR projects for their inspiration.

---

If you have any questions or suggestions, feel free to submit an Issue or Pull Request.