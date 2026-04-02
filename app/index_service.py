from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np

from app.config import settings


class FaissIndexService:
    def __init__(self):
        self.dimension = settings.embedding_dim
        self.index_path = Path(settings.faiss_index_path)
        self.ids_path = Path(settings.faiss_ids_path)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.ids = np.array([], dtype=np.int64)
        self._load()

    def _load(self) -> None:
        if self.index_path.exists():
            self.index = faiss.read_index(str(self.index_path))
        if self.ids_path.exists():
            self.ids = np.load(self.ids_path)

    def _save(self) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(self.index_path))
        np.save(self.ids_path, self.ids)

    def add(self, embedding_ids: List[int], embeddings: List[np.ndarray]) -> None:
        if not embeddings:
            return
        matrix = np.vstack(embeddings).astype("float32")
        self.index.add(matrix)
        self.ids = np.concatenate([self.ids, np.array(embedding_ids, dtype=np.int64)])
        self._save()

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Tuple[int, float]]:
        if self.index.ntotal == 0:
            return []
        query = query_embedding.astype("float32").reshape(1, -1)
        scores, idx = self.index.search(query, min(top_k, self.index.ntotal))

        matches: List[Tuple[int, float]] = []
        for score, faiss_idx in zip(scores[0], idx[0]):
            embedding_id = int(self.ids[faiss_idx])
            matches.append((embedding_id, float(score)))
        return matches

    def rebuild(self, embedding_rows: List[Tuple[int, np.ndarray]]) -> None:
        self.index = faiss.IndexFlatIP(self.dimension)
        self.ids = np.array([], dtype=np.int64)
        if not embedding_rows:
            self._save()
            return
        ids, vecs = zip(*embedding_rows)
        self.ids = np.array(ids, dtype=np.int64)
        self.index.add(np.vstack(vecs).astype("float32"))
        self._save()
