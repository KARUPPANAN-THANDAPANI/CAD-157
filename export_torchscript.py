import torch
from fusion_model import FusionModel

# 🔧 Dummy inputs for tracing
sample_img = torch.randn(1, 3, 224, 224)
sample_ids = torch.randint(0, 1000, (1, 128))
sample_mask = torch.ones(1, 128)

# 🧠 Load model
model = FusionModel(num_labels=3)
model.load_state_dict(torch.load("models/checkpoint_epoch1.pth", map_location="cpu"))
model.eval()

# 🚀 Export to TorchScript
traced_model = torch.jit.trace(model, (sample_img, sample_ids, sample_mask))
traced_model.save("models/fusion_model.pt")

print("✅ TorchScript model saved to models/fusion_model.pt")