import torch
import numpy as np
from fusion_model import FusionModel
from transformers import AutoTokenizer
import cv2

LABELS = ["Pneumonia", "Effusion", "TB"]

def preprocess_image(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    img = cv2.resize(img, (224, 224))
    img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    img = torch.tensor(img / 255.0, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0)
    return img

def preprocess_text(note, tokenizer):
    tokens = tokenizer(note, return_tensors="pt", padding="max_length", truncation=True, max_length=128)
    return tokens["input_ids"], tokens["attention_mask"]

def run_inference(image_path, note, save_prefix="img_001"):
    tokenizer = AutoTokenizer.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")
    model = FusionModel(num_labels=len(LABELS))
    model.load_state_dict(torch.load("models/checkpoint_epoch1.pth", map_location="cpu"))
    model.eval()

    image = preprocess_image(image_path)
    input_ids, attention_mask = preprocess_text(note, tokenizer)

    with torch.no_grad():
        logits, img_emb, txt_emb = model(image, input_ids, attention_mask)
        probs = torch.sigmoid(logits).squeeze().numpy()
        top_k = [LABELS[i] for i in probs.argsort()[::-1][:3]]

        np.save(f"embs/{save_prefix}_img.npy", img_emb.squeeze().numpy())
        np.save(f"embs/{save_prefix}_txt.npy", txt_emb.squeeze().numpy())

        return {
            "predictions": dict(zip(LABELS, probs.round(2).tolist())),
            "top_k": top_k,
            "img_embedding_path": f"embs/{save_prefix}_img.npy",
            "txt_embedding_path": f"embs/{save_prefix}_txt.npy"
        }