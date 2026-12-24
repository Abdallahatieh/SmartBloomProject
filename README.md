# SmartBloom 🌸

Graduation project: a web app that identifies flower species and detects plant leaf diseases from a photo.

- **Flower classifier:** EfficientNet-B0, fine-tuned on Oxford 102 Flowers (102 species)
- **Disease detector:** YOLO11s, trained on a merged plant disease dataset (50 classes)
- **Backend:** FastAPI
- **Frontend:** React + Vite + Tailwind, in English and Arabic
- **Recommendations (optional):** treatment tips from an LLM through OpenRouter

## Results

| Model | Metric (validation set) | Value |
|---|---|---|
| EfficientNet-B0 | Accuracy | 90.9% |
| YOLO11s | mAP@50 | 69.1% |
| YOLO11s | mAP@50-95 | 45.0% |
| YOLO11s | Precision / Recall | 74.8% / 65.1% |

YOLO11s values are from the last of 100 training epochs.

![Training curves](artifacts/disease_detector/20251122-135445_yolo11s/results.png)

![Sample predictions](artifacts/disease_detector/20251122-135445_yolo11s/val_batch0_pred.jpg)

## Run it

Both trained models are included, so no training is needed.

**Backend** (from the project root):

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install torch torchvision ultralytics fastapi uvicorn python-multipart pillow
uvicorn web_backend:app --reload
```

The API runs at http://127.0.0.1:8000, with interactive docs at `/docs`. The first start downloads the ImageNet weights for EfficientNet-B0.

**Frontend** (in a second terminal):

```bash
cd smartbloom-react
npm install
npm run dev
```

**AI recommendations (optional):** copy `smartbloom-react/.env.example` to `smartbloom-react/.env` and add your OpenRouter key. Without a key the app shows general treatment tips. Vite puts this key in the browser code, so use it for local runs only and do not deploy a build that contains it.

## API

| Method | Endpoint | Input | Returns |
|---|---|---|---|
| POST | `/predict_flower` | image `file` | species and confidence |
| POST | `/predict_disease` | image `file` | detected diseases, confidence and normalized boxes |

## Training

The datasets are not in the repository because of their size.

```bash
pip install -r requirements.txt scipy
python prepare_oxford_flowers.py     # splits Oxford 102 Flowers into train/val/test
python train_flower_classifier.py    # settings: configs/flower.yaml
python train_disease_detector.py     # settings: configs/disease.yaml
```

- **Flowers:** put the extracted `jpg/` folder, `imagelabels.mat` and `setid.mat` from [Oxford 102 Flowers](https://www.robots.ox.ac.uk/~vgg/data/flowers/102/) in `data/flower_classification/`.
- **Diseases:** `data/plant_disease_detection/merge_plant_datasets.py` merges PlantDoc and the Multi-Crop Disease Dataset. Update the paths in `data/plant_disease_detection/data.yaml` for your machine.

## Structure

```
web_backend.py               FastAPI server
train_*.py, configs/         training scripts and settings
interface_flower.py          flower prediction from the command line
inference_disease.py         disease prediction from the command line
smartbloom-react/            React frontend
web/                         earlier plain HTML/JS frontend
artifacts/                   trained models and training results
```
