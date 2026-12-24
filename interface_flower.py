"""
SmartBloom Flower Classifier Inference (EfficientNet-B0)
Test on a single image or live camera feed.
"""

import os
import json
import torch
import torch.nn as nn
from torchvision import transforms
from torchvision.models import efficientnet_b0, EfficientNet_B0_Weights
from PIL import Image
import cv2

# ---------- CONFIG ----------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(PROJECT_ROOT, "./artifacts/flower_classifier/20251110-182620/best_model.pth")  # adjust to your run
CLASS_INDEX_PATH = os.path.join(PROJECT_ROOT, "./data/flower_classification/class_index.json")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ---------- Load model ----------
with open(CLASS_INDEX_PATH, "r") as f:
    CLASS_INDEX = json.load(f)
IDX_TO_NAME = {i: v for i, v in enumerate(CLASS_INDEX.values())}

weights = EfficientNet_B0_Weights.IMAGENET1K_V1
model = efficientnet_b0(weights=weights)
in_features = model.classifier[1].in_features
model.classifier[1] = nn.Linear(in_features, len(CLASS_INDEX))
checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
model.load_state_dict(checkpoint["model_state_dict"])
model.to(DEVICE).eval()

# ---------- Transforms ----------
transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

def predict_flower(img: Image.Image):
    x = transform(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        logits = model(x)
        probs = torch.softmax(logits, dim=1)[0]
        conf, idx = torch.max(probs, dim=0)
    return IDX_TO_NAME[int(idx.item())], float(conf.item())

# ---------- Image mode ----------
def infer_image(path):
    img = Image.open(path).convert("RGB")
    name, conf = predict_flower(img)
    print(f"🌸 Predicted: {name} ({conf*100:.2f}%)")


if __name__ == "__main__":
    mode = input("Enter mode [img]: ").strip().lower()
    path = input("Image path: ").strip()
    infer_image(path)

