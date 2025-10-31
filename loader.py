import torch
from torch.utils.data import Dataset
import pandas as pd
import cv2
import albumentations as A
from albumentations.pytorch import ToTensorV2

LABELS = ["Pneumonia", "Effusion", "TB"]

def encode_labels(label_str):
    label_list = label_str.split("|")
    return torch.tensor([1 if label in label_list else 0 for label in LABELS], dtype=torch.float)

class FusionDataset(Dataset):
    def __init__(self, manifest_csv, tokenizer, augment=False):
        self.entries = pd.read_csv(manifest_csv)
        self.tokenizer = tokenizer
        self.augment = augment
        self.transform = A.Compose([
            A.Resize(224, 224),
            A.Rotate(limit=5, p=0.3),
            A.HorizontalFlip(p=0.5),
            A.RandomBrightnessContrast(p=0.3),
            ToTensorV2()
        ])

    def __len__(self):
        return len(self.entries)

    def __getitem__(self, idx):
        row = self.entries.iloc[idx]
        img_path = row["image_path"]
        label_str = row.get("label", "")
        note = row.get("note", "No clinical note.")

        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"Image not found: {img_path}")
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        img = self.transform(image=img)["image"]

        tokenized = self.tokenizer(note, padding="max_length", truncation=True, max_length=128, return_tensors="pt")
        input_ids = tokenized["input_ids"].squeeze()
        attention_mask = tokenized["attention_mask"].squeeze()
        label = encode_labels(label_str)

        return img, input_ids, attention_mask, label