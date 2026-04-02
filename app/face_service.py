import hashlib
from typing import List, Tuple

import cv2
import numpy as np
from insightface.app import FaceAnalysis

from app.config import settings


class FaceService:
    def __init__(self):
        self.app = FaceAnalysis(name=settings.insightface_model, providers=["CPUExecutionProvider"])
        self.app.prepare(ctx_id=0, det_size=(settings.insightface_det_size, settings.insightface_det_size))

    @staticmethod
    def _decode_image(content: bytes) -> np.ndarray:
        arr = np.frombuffer(content, dtype=np.uint8)
        image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Invalid image payload")
        return image

    def extract_embeddings(self, image_bytes_list: List[bytes]) -> List[Tuple[np.ndarray, str]]:
        results: List[Tuple[np.ndarray, str]] = []
        for payload in image_bytes_list:
            image = self._decode_image(payload)
            faces = self.app.get(image)
            if not faces:
                continue
            best_face = max(faces, key=lambda f: f.det_score)
            emb = best_face.embedding.astype("float32")
            emb /= np.linalg.norm(emb)
            sha = hashlib.sha256(payload).hexdigest()
            results.append((emb, sha))
        return results
