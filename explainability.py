import torch
import cv2
import numpy as np
import matplotlib.pyplot as plt
from torchvision.transforms import ToTensor
from fusion_model import FusionModel

def get_heatmap(image_path, label_idx, model_path="models/checkpoint_epoch1.pth"):
    # Load and preprocess image
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    img = cv2.resize(img, (224, 224))
    img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
    img_tensor = torch.tensor(img_rgb / 255.0, dtype=torch.float32).permute(2, 0, 1).unsqueeze(0)
    img_tensor.requires_grad_()

    # Load model
    model = FusionModel()
    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()

    # Forward pass (text inputs are dummy)
    dummy_ids = torch.zeros((1, 128), dtype=torch.long)
    dummy_mask = torch.ones((1, 128), dtype=torch.long)
    logits, _, _ = model(img_tensor, dummy_ids, dummy_mask)
    score = logits[:, label_idx].squeeze()
    score.backward()

    # Get gradients
    grads = img_tensor.grad.data.squeeze().numpy().mean(axis=0)
    heatmap = np.maximum(grads, 0)
    heatmap = cv2.resize(heatmap, (224, 224))
    heatmap = (heatmap - heatmap.min()) / (heatmap.max() + 1e-8)
    overlay = cv2.applyColorMap(np.uint8(255 * heatmap), cv2.COLORMAP_JET)
    blended = cv2.addWeighted(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), 0.5, overlay, 0.5, 0)

    # Display
    plt.imshow(blended)
    plt.title(f"Grad-CAM for label index {label_idx}")
    plt.axis("off")
    plt.show()