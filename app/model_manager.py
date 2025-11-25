"""
SigLIP Model Manager - Singleton pattern để load model 1 lần duy nhất
"""

import os
from typing import Optional

import torch
from transformers import AutoModel, AutoProcessor


class SigLIPModelManager:
    """Quản lý SigLIP model singleton"""

    _instance: Optional["SigLIPModelManager"] = None
    _model = None
    _processor = None
    _device = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Khởi tạo model nếu chưa được load"""
        if self._model is None:
            self._load_model()

    def _load_model(self):
        """Load SigLIP model và processor"""
        model_name = os.getenv("MODEL_NAME", "google/siglip2-large-patch16-512")
        device_name = os.getenv(
            "DEVICE", "cuda" if torch.cuda.is_available() else "cpu"
        )

        print(f"🔄 Loading SigLIP model: {model_name}")
        print(f"🖥️  Device: {device_name}")

        self._device = torch.device(device_name)
        self._processor = AutoProcessor.from_pretrained(model_name)
        self._model = AutoModel.from_pretrained(model_name).to(self._device)
        self._model.eval()  # Set to evaluation mode

        print("✅ Model loaded successfully!")

    def extract_image_embedding(self, image) -> torch.Tensor:
        """
        Trích xuất embedding từ ảnh

        Args:
            image: PIL Image object

        Returns:
            torch.Tensor: Vector embedding của ảnh (đã normalize)
        """
        with torch.no_grad():
            inputs = self._processor(images=image, return_tensors="pt").to(self._device)
            image_features = self._model.get_image_features(**inputs)
            # Normalize vector để tính cosine similarity nhanh hơn
            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            return image_features.cpu()

    def extract_text_embedding(self, text: str) -> torch.Tensor:
        """
        Trích xuất embedding từ text

        Args:
            text: Query string

        Returns:
            torch.Tensor: Vector embedding của text (đã normalize)
        """
        with torch.no_grad():
            # SigLIP 2 yêu cầu padding="max_length" và max_length=64
            inputs = self._processor(
                text=[text],
                return_tensors="pt",
                padding="max_length",
                max_length=64,
                truncation=True,
            ).to(self._device)
            text_features = self._model.get_text_features(**inputs)
            # Normalize vector
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            return text_features.cpu()

    @property
    def device(self):
        """Trả về device đang sử dụng"""
        return self._device

    @property
    def embedding_dim(self):
        """Trả về dimension của embedding vector"""
        return self._model.config.vision_config.hidden_size


# Global instance
model_manager = SigLIPModelManager()
