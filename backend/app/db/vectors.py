from __future__ import annotations
import pickle
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

INDEX_PATH = Path("./data/faiss_index.pkl")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

class VectorStore:
    def __init__(self) -> None:
        self.model: SentenceTransformer | None = None
        self.index: list[dict] = []
        self.mat: np.ndarray | None = None

    def initialize(self) -> None:
        self.model = SentenceTransformer(MODEL_NAME)
        if INDEX_PATH.exists():
            with INDEX_PATH.open("rb") as f:
                data = pickle.load(f)
                self.index, self.mat = data["index"], data["mat"]

    def encode(self, text: str) -> np.ndarray:
        assert self.model is not None
        return self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)

    def upsert(self, id: str, kind: str, text: str) -> None:
        vec = self.encode(text)
        self.index = [x for x in self.index if x["id"] != id]
        self.index.append({"id": id, "kind": kind, "text": text, "vec": vec})
        self._rebuild_mat()
        self._persist()

    def _rebuild_mat(self) -> None:
        if not self.index: self.mat = np.zeros((0, 384), dtype=np.float32)
        else: self.mat = np.vstack([x["vec"] for x in self.index]).astype(np.float32)

    def _persist(self) -> None:
        INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
        with INDEX_PATH.open("wb") as f: pickle.dump({"index": self.index, "mat": self.mat}, f)

    def search(self, query: str, k: int = 20, kind: str | None = None) -> list[dict]:
        if self.mat is None or self.mat.shape[0] == 0: return []
        q = self.encode(query).astype(np.float32)
        sims = self.mat @ q
        idxs = np.argsort(sims)[::-1][:k]
        results = []
        for i in idxs:
            item = self.index[i]
            if kind and item["kind"] != kind: continue
            results.append({**item, "score": float(sims[i])})
        return results

vector_store = VectorStore()