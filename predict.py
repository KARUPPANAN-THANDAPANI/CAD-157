import torch
from PIL import Image
from torchvision import transforms
from transformers import AutoTokenizer
from fusion_model import FusionModel

# ✅ Config
MODEL_PATH = "models/fusion_checkpoint.pth"
LABELS = ["glioma", "meningioma", "no_tumor", "pituitary"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ✅ Load model
model = FusionModel(num_labels=len(LABELS)).to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# ✅ Tokenizer and transforms
tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])

# ✅ Predict function
def predict(image_path, text_input="Brain tumor MRI scan"):
    image = Image.open(image_path).convert("RGB")
    image = transform(image).unsqueeze(0).to(DEVICE)

    tokens = tokenizer(text_input, padding="max_length", truncation=True, max_length=128, return_tensors="pt")
    input_ids = tokens["input_ids"].to(DEVICE)
    attention_mask = tokens["attention_mask"].to(DEVICE)

    with torch.no_grad():
        logits, _, _ = model(image, input_ids, attention_mask)
        probs = torch.sigmoid(logits).cpu().numpy()[0]
        binary = (probs > 0.5).astype(int)

    print("🔍 Prediction:")
    for i, label in enumerate(LABELS):
        print(f" - {label}: {'✅' if binary[i] else '❌'} ({probs[i]:.2f})")

# ✅ Example usage
if __name__ == "__main__":
    predict("data/images/glioma/glioma101.png")