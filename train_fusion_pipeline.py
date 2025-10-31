import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from PIL import Image, UnidentifiedImageError
from torchvision import transforms
from transformers import AutoTokenizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
from fusion_model import FusionModel  # Ensure this file is in the same directory

# ✅ Config
IMAGE_FOLDER = "data/images"
LABELS = ["glioma", "meningioma", "no_tumor", "pituitary"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
NUM_LABELS = len(LABELS)
BATCH_SIZE = 8
EPOCHS = 2

# ✅ Tokenizer
tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")

# ✅ Scan image files and assign labels from folder names
def collect_labeled_images(image_folder):
    items = []
    for root, _, files in os.walk(image_folder):
        label_name = os.path.basename(root).lower()
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
                full_path = os.path.join(root, f)
                if label_name in LABELS:
                    label_vector = [1 if label_name == lbl else 0 for lbl in LABELS]
                    items.append((full_path, label_vector))
    return items

# ✅ Dataset class
class SplitImageDataset(Dataset):
    def __init__(self, items, tokenizer):
        self.items = items
        self.tokenizer = tokenizer
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor()
        ])

    def __len__(self):
        return len(self.items)

    def __getitem__(self, idx):
        img_path, label_vector = self.items[idx]
        try:
            image = Image.open(img_path).convert("RGB")
        except UnidentifiedImageError:
            # Skip corrupted image
            return self.__getitem__((idx + 1) % len(self.items))

        image = self.transform(image)
        text = "Brain tumor MRI scan"
        label = torch.tensor(label_vector, dtype=torch.float)

        tokens = self.tokenizer(text, padding="max_length", truncation=True, max_length=128, return_tensors="pt")
        input_ids = tokens["input_ids"].squeeze(0)
        attention_mask = tokens["attention_mask"].squeeze(0)

        return image, input_ids, attention_mask, label

# ✅ Prepare data
all_items = collect_labeled_images(IMAGE_FOLDER)
if not all_items:
    raise ValueError("❌ No labeled images found in the dataset folder.")

train_items, val_items = train_test_split(all_items, test_size=0.2, random_state=42)
train_dataset = SplitImageDataset(train_items, tokenizer)
val_dataset = SplitImageDataset(val_items, tokenizer)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE)

print(f"✅ Training samples: {len(train_dataset)}, Validation samples: {len(val_dataset)}")

# ✅ Model setup
model = FusionModel(num_labels=NUM_LABELS).to(DEVICE)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
criterion = nn.BCEWithLogitsLoss()

# ✅ Training and evaluation
def train_one_epoch(epoch):
    model.train()
    total_loss = 0
    for image, input_ids, attention_mask, labels in train_loader:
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

    print(f"✅ Epoch {epoch+1} complete. Avg Train Loss: {total_loss / len(train_loader):.4f}")
    evaluate_model()

def evaluate_model():
    model.eval()
    all_preds = []
    all_labels = []

    with torch.no_grad():
        for image, input_ids, attention_mask, labels in val_loader:
            image = image.to(DEVICE)
            input_ids = input_ids.to(DEVICE)
            attention_mask = attention_mask.to(DEVICE)
            labels = labels.to(DEVICE)

            logits, _, _ = model(image, input_ids, attention_mask)
            preds = torch.sigmoid(logits).cpu().numpy()
            labels = labels.cpu().numpy()

            binary_preds = (preds > 0.5).astype(int)
            all_preds.extend(binary_preds)
            all_labels.extend(labels)

    acc = accuracy_score(all_labels, all_preds)
    f1 = f1_score(all_labels, all_preds, average="macro")
    print(f"📊 Validation Accuracy: {acc:.4f}, F1 Score: {f1:.4f}")

# ✅ Run training
for epoch in range(EPOCHS):
    train_one_epoch(epoch)

# ✅ Save model
os.makedirs("models", exist_ok=True)
torch.save(model.state_dict(), "models/fusion_checkpoint.pth")
print("✅ Model trained and saved.")