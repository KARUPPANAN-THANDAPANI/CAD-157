import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from transformers import AutoTokenizer
from fusion_model import FusionModel
from loader import FusionDataset  # ✅ Make sure loader.py is in the same folder

# ✅ Config
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
LABELS = ["Pneumonia", "Effusion", "TB"]
NUM_LABELS = len(LABELS)
BATCH_SIZE = 8
EPOCHS = 2
MANIFEST_PATH = "data/processed/split/train.csv"

# 🧠 Initialize model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")
model = FusionModel(num_labels=NUM_LABELS).to(DEVICE)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
criterion = nn.BCEWithLogitsLoss()

# 📦 Load dataset
dataset = FusionDataset(MANIFEST_PATH, tokenizer, augment=True)
loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

# 🔁 Training loop
def train_one_epoch(epoch):
    model.train()
    total_loss = 0
    for image, input_ids, attention_mask, labels in loader:
        image = image.to(DEVICE)
        input_ids = input_ids.to(DEVICE)
        attention_mask = attention_mask.to(DEVICE)
        labels = labels.to(DEVICE)

        logits, img_emb, txt_emb = model(image, input_ids, attention_mask)
        loss = criterion(logits, labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    avg_loss = total_loss / len(loader)
    print(f"✅ Epoch {epoch+1} complete. Avg Loss: {avg_loss:.4f}")

# 🚀 Run training
for epoch in range(EPOCHS):
    train_one_epoch(epoch)

# 💾 Save checkpoint
torch.save(model.state_dict(), "models/checkpoint_epoch1.pth")
print("✅ Model checkpoint saved.")