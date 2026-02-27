from uuid import UUID

from sqlmodel import Session

from .context import build_context
from .embeddings import embed_text, serialize_embedding
from .inference import call_model
from .models import ReasoningNode


def run_reasoning_cycle(
    session: Session,
    active_node_id: UUID,
    user_input: str,
) -> ReasoningNode:
    user_embedding = embed_text(user_input)

    context_prompt = build_context(session, active_node_id, user_embedding)
    full_prompt = f"{context_prompt}\n\nUser:\n{user_input}\n"

    model_output = call_model(full_prompt)

    response_embedding = embed_text(model_output)
    new_node = ReasoningNode(
        parent_id=active_node_id,
        node_type="response",
        content=model_output,
        embedding=serialize_embedding(response_embedding),
        created_by="agent",
    )

    session.add(new_node)
    session.commit()
    session.refresh(new_node)

    return new_node
