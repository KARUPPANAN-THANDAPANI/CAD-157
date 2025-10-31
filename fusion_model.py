import torch
import torch.nn as nn
from torchvision.models import resnet50, ResNet50_Weights
from transformers import AutoModel

# ✅ Image Encoder using ResNet50
class ImageEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        base_model = resnet50(weights=ResNet50_Weights.DEFAULT)  # Updated to avoid warnings
        self.encoder = nn.Sequential(*list(base_model.children())[:-1])  # Remove final FC
        self.fc = nn.Linear(2048, 512)

    def forward(self, x):
        x = self.encoder(x).squeeze()  # [B, 2048]
        return self.fc(x)              # [B, 512]

# ✅ Text Encoder using Bio_ClinicalBERT
class TextEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.bert = AutoModel.from_pretrained("emilyalsentzer/Bio_ClinicalBERT")
        self.fc = nn.Linear(self.bert.config.hidden_size, 512)

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        cls_token = outputs.last_hidden_state[:, 0, :]  # [B, 768]
        return self.fc(cls_token)                       # [B, 512]

# ✅ Fusion Model combining image and text
class FusionModel(nn.Module):
    def __init__(self, num_labels=4):  # Updated for 4 tumor classes
        super().__init__()
        self.image_encoder = ImageEncoder()
        self.text_encoder = TextEncoder()
        self.fusion = nn.Linear(1024, 1024)
        self.classifier = nn.Sequential(
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(1024, num_labels)
        )

    def forward(self, image, input_ids, attention_mask):
        img_emb = self.image_encoder(image)                     # [B, 512]
        txt_emb = self.text_encoder(input_ids, attention_mask)  # [B, 512]
        fused = torch.cat([img_emb, txt_emb], dim=1)            # [B, 1024]
        x = self.fusion(fused)                                  # [B, 1024]
        logits = self.classifier(x)                             # [B, num_labels]
        return logits, img_emb, txt_emb