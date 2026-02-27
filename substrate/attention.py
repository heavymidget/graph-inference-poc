import numpy as np

ALPHA = 0.6   # semantic similarity weight
BETA = 0.3    # recency weight
GAMMA = 0.1   # pinned weight
TOP_K = 6


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va = np.array(a)
    vb = np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)


def recency_weight(depth: int) -> float:
    return 1.0 / (1.0 + depth)


def score_node(
    similarity: float,
    depth: int,
    pinned: bool,
    *,
    alpha: float = ALPHA,
    beta: float = BETA,
    gamma: float = GAMMA,
) -> float:
    return (
        similarity * alpha
        + recency_weight(depth) * beta
        + (1.0 if pinned else 0.0) * gamma
    )
