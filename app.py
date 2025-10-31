import gradio as gr
import torch
from PIL import Image
from torchvision import transforms
from transformers import AutoTokenizer
from fusion_model import FusionModel

# ✅ Config
LABELS = ["glioma", "meningioma", "no_tumor", "pituitary"]
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ✅ Load model
model = FusionModel(num_labels=len(LABELS)).to(DEVICE)
model.load_state_dict(torch.load("models/fusion_checkpoint.pth", map_location=DEVICE))
model.eval()

# ✅ Tokenizer and transform
tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])

# ✅ Prediction function
def predict(image, text):
    image = transform(image).unsqueeze(0).to(DEVICE)
    tokens = tokenizer(text, padding="max_length", truncation=True, max_length=128, return_tensors="pt")
    input_ids = tokens["input_ids"].to(DEVICE)
    attention_mask = tokens["attention_mask"].to(DEVICE)

    with torch.no_grad():
        logits, _, _ = model(image, input_ids, attention_mask)
        probs = torch.sigmoid(logits).cpu().numpy()[0]
        results = {label: float(f"{prob:.2f}") for label, prob in zip(LABELS, probs)}
    return results

# ✅ Gradio interface
demo = gr.Interface(
    fn=predict,
    inputs=[
        gr.Image(type="pil", label="Upload MRI Image"),
        gr.Textbox(lines=2, label="Text Description", value="Brain tumor MRI scan")
    ],
    outputs=gr.Label(num_top_classes=4, label="Predicted Tumor Type"),
    title="🧠 Tumor Classification Fusion Model",
    description="Upload an MRI image and enter a description to predict tumor type using image-text fusion."
)

demo.launch()