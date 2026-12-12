"""Local text embeddings for the person x aspect score.

Model: BAAI/bge-small-en-v1.5 through fastembed (ONNX, CPU, 384 dimensions, vectors are
unit length so a dot product is the cosine similarity). Aspect queries use the model's query
form (fastembed adds BGE's retrieval instruction); papers use the passage form.

Paper vectors are cached in data/cache/embed/<model>.sqlite keyed by OpenAlex work id, so a
paper is embedded once and reruns are fast.
"""
from __future__ import annotations

import sqlite3
import threading
from pathlib import Path

import numpy as np

from . import config

MODEL_NAME = "BAAI/bge-small-en-v1.5"
MAX_TOKENS = 256          # title + start of the abstract; longer text is cut by the tokenizer
BATCH = 8             # measured 12 Dec: batch 4-8 ~145-155 papers/s, batch 64 ~79/s (padding)

_lock = threading.Lock()
_model = None


def _get_model():
    global _model
    if _model is None:
        from fastembed import TextEmbedding
        _model = TextEmbedding(MODEL_NAME, cache_dir=str(config.CACHE_DIR / "models"),
                               max_length=MAX_TOKENS)
    return _model


class Embedder:
    def __init__(self, db_path: Path | None = None, text_tag: str = ""):
        """`text_tag` names how the paper text is built, so a change gets a fresh cache."""
        tag = MODEL_NAME.split("/")[-1]
        name = f"{tag}-{MAX_TOKENS}{'-' + text_tag if text_tag else ''}.sqlite"
        self.db_path = Path(db_path or config.CACHE_DIR / "embed" / name)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.embedded = 0       # new vectors computed in this process
        self.cache_hits = 0

    def _db(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.db_path, timeout=30)
        db.execute("CREATE TABLE IF NOT EXISTS vec (id TEXT PRIMARY KEY, v BLOB)")
        return db

    def passages(self, texts: dict[str, str]) -> dict[str, np.ndarray]:
        """{work_id: text} -> {work_id: unit vector}."""
        out: dict[str, np.ndarray] = {}
        ids = list(texts)
        with _lock:
            db = self._db()
            try:
                for i in range(0, len(ids), 500):
                    chunk = ids[i:i + 500]
                    q = "SELECT id, v FROM vec WHERE id IN (%s)" % ",".join("?" * len(chunk))
                    for wid, blob in db.execute(q, chunk):
                        out[wid] = np.frombuffer(blob, dtype=np.float32)
                self.cache_hits += len(out)
                todo = [w for w in ids if w not in out]
                if todo:
                    model = _get_model()
                    vecs = list(model.passage_embed([texts[w] for w in todo], batch_size=BATCH))
                    rows = []
                    for w, v in zip(todo, vecs):
                        v = np.asarray(v, dtype=np.float32)
                        out[w] = v
                        rows.append((w, v.tobytes()))
                    db.executemany("INSERT OR REPLACE INTO vec VALUES (?, ?)", rows)
                    db.commit()
                    self.embedded += len(todo)
            finally:
                db.close()
        return out

    def queries(self, texts: list[str]) -> np.ndarray:
        with _lock:
            model = _get_model()
            return np.array([np.asarray(v, dtype=np.float32) for v in model.query_embed(texts)])
