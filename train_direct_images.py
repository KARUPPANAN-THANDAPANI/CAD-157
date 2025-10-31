import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from PIL import Image
from torchvision import transforms
from transformers import AutoTokenizer
from fusion_model import FusionModel

# ✅ Config
IMAGE_FOLDER = "data/images"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
LABELS = ["glioma", "meningioma", "no_tumor", "pituitary"]
NUM_LABELS = len(LABELS)
BATCH_SIZE = 8
EPOCHS = 2

# ✅ Tokenizer
tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")

# ✅ Dataset class with recursive scan and folder-based labels
class DirectImageDataset(Dataset):
    def __init__(self, image_folder, tokenizer):
        self.image_folder = image_folder
        self.tokenizer = tokenizer
        self.image_files = []

        for root, _, files in os.walk(image_folder):
            label_name = os.path.basename(root).lower()
            for f in files:
                if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
                    full_path = os.path.join(root, f)
                    if label_name in LABELS:
                        label_vector = [1 if label_name == lbl else 0 for lbl in LABELS]
                        self.image_files.append((full_path, label_vector))

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, idx):
        img_path, label_vector = self.image_files[idx]
        image = Image.open(img_path).convert("RGB")
        image = self.transform(image)

        text = "Brain tumor MRI scan"
        label = torch.tensor(label_vector, dtype=torch.float)

        tokens = self.tokenizer(text, padding="max_length", truncation=True, max_length=128, return_tensors="pt")
        input_ids = tokens["input_ids"].squeeze(0)
        attention_mask = tokens["attention_mask"].squeeze(0)

        return image, input_ids, attention_mask, label

# ✅ Load dataset
dataset = DirectImageDataset(IMAGE_FOLDER, tokenizer)
print(f"✅ Found {len(dataset)} labeled images in {IMAGE_FOLDER}")
print("🖼️ Sample paths:")
for path, label in dataset.image_files[:5]:
    print(" -", path)

if len(dataset) == 0:
    raise ValueError("❌ No valid image files found. Check folder names and extensions.")

loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

# ✅ Model setup
model = FusionModel(num_labels=NUM_LABELS).to(DEVICE)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
criterion = nn.BCEWithLogitsLoss()

# ✅ Training loop
def train_one_epoch(epoch):
    model.train()
    total_loss = 0
    for image, input_ids, attention_mask, labels in loader:
        image = image.to(DEVICE)
        input_ids = input_ids.to(DEVICE)
        attention_mask = attention_mask.to(DEVICE)
        labels = labels.to(DEVICE)

        logits, _, _ = model(image, input_ids, attention_mask)
        loss = criterion(logits, labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    print(f"✅ Epoch {epoch+1} complete. Avg Loss: {total_loss / len(loader):.4f}")

# ✅ Run training
for epoch in range(EPOCHS):
    train_one_epoch(epoch)

# ✅ Save model
os.makedirs("models", exist_ok=True)
torch.save(model.state_dict(), "models/checkpoint_direct.pth")
print("✅ Model trained and saved.")