import json

from sentence_transformers import SentenceTransformer

_model = SentenceTransformer("all-MiniLM-L6-v2")


def embed_text(text: str) -> list[float]:
    return _model.encode(text).tolist()


def serialize_embedding(vec: list[float]) -> str:
    return json.dumps(vec)


def deserialize_embedding(vec_str: str) -> list[float]:
    if not vec_str:
        return []
    return json.loads(vec_str)
