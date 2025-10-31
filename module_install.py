import subprocess
import sys

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install"] + package.split())

# 🧠 Core ML and NLP
install("torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118")
install("transformers")
install("sentencepiece")  # Required for T5 tokenizer

# 🖼️ Vision models and augmentation
install("timm")
install("albumentations")
install("opencv-python")

# 📚 Data handling and metrics
install("pandas")
install("scikit-learn")
install("matplotlib")
install("tqdm")

# ⚡ Training and utilities
install("datasets")
install("pytorch-lightning")