from uuid import UUID

from sqlmodel import Session

from .attention import TOP_K, cosine_similarity, score_node
from .embeddings import deserialize_embedding
from .graph_store import get_path_to_root
from .models import ReasoningNode

SYSTEM_PROMPT = (
    "You are operating inside a graph-based reasoning substrate. "
    "Use only the provided context nodes to inform your response."
)


def build_context(
    session: Session,
    active_node_id: UUID,
    user_input_embedding: list[float],
    top_k: int = TOP_K,
) -> str:
    path = get_path_to_root(session, active_node_id)

    scored: list[tuple[float, ReasoningNode]] = []
    for node, depth in path:
        node_embedding = deserialize_embedding(node.embedding)
        if not node_embedding:
            similarity = 0.0
        else:
            similarity = cosine_similarity(user_input_embedding, node_embedding)
        s = score_node(similarity, depth, node.pinned)
        scored.append((s, node))

    scored.sort(key=lambda x: x[0], reverse=True)
    selected = [n for _, n in scored[:top_k]]
    selected.sort(key=lambda n: n.timestamp)

    context_text = ""
    for node in selected:
        context_text += f"\n[{node.node_type.upper()} | {node.created_by}]\n"
        context_text += f"{node.content}\n"

    return f"{SYSTEM_PROMPT}\n\nContext:\n{context_text}"
