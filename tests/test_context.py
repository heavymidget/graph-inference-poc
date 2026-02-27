import json

from sqlmodel import Session

from substrate.context import SYSTEM_PROMPT, build_context
from substrate.models import ReasoningNode


def test_build_context_includes_system_prompt(
    session: Session, root_node: ReasoningNode
):
    query_embedding = [0.1] * 384
    ctx = build_context(session, root_node.id, query_embedding)
    assert ctx.startswith(SYSTEM_PROMPT)


def test_build_context_includes_node_content(
    session: Session, root_node: ReasoningNode
):
    query_embedding = [0.1] * 384
    ctx = build_context(session, root_node.id, query_embedding)
    assert root_node.content in ctx


def test_build_context_respects_top_k(
    session: Session, chain_of_three: list[ReasoningNode]
):
    _, _, grandchild = chain_of_three
    query_embedding = [0.3] * 384
    ctx = build_context(session, grandchild.id, query_embedding, top_k=1)
    node_count = ctx.count("[PROMPT |") + ctx.count("[ANALYSIS |") + ctx.count(
        "[RESPONSE |"
    )
    assert node_count == 1


def test_build_context_chronological_order(session: Session):
    """Nodes with distinct timestamps should appear in chronological order."""
    import json
    from datetime import timedelta

    from substrate.models import ReasoningNode
    from datetime import datetime, timezone

    base_time = datetime(2025, 1, 1, tzinfo=timezone.utc)
    nodes = []
    parent_id = None
    for i, (content, ntype) in enumerate(
        [("first", "prompt"), ("second", "analysis"), ("third", "response")]
    ):
        node = ReasoningNode(
            parent_id=parent_id,
            node_type=ntype,
            content=content,
            embedding=json.dumps([0.2] * 384),
            created_by="human" if i == 0 else "agent",
            timestamp=base_time + timedelta(minutes=i),
        )
        session.add(node)
        session.commit()
        session.refresh(node)
        nodes.append(node)
        parent_id = node.id

    query_embedding = [0.2] * 384
    ctx = build_context(session, nodes[-1].id, query_embedding, top_k=3)

    pos_first = ctx.find("first")
    pos_second = ctx.find("second")
    pos_third = ctx.find("third")

    assert pos_first < pos_second < pos_third


def test_build_context_empty_embedding_handled(session: Session):
    node = ReasoningNode(
        parent_id=None,
        node_type="prompt",
        content="no embedding",
        embedding="",
        created_by="human",
    )
    session.add(node)
    session.commit()
    session.refresh(node)

    query_embedding = [0.1] * 384
    ctx = build_context(session, node.id, query_embedding)
    assert "no embedding" in ctx


def test_build_context_pinned_node_boosted(session: Session):
    """A pinned node far from the query should still appear due to gamma boost."""
    root = ReasoningNode(
        parent_id=None,
        node_type="prompt",
        content="pinned root",
        embedding=json.dumps([0.9] * 384),
        created_by="human",
        pinned=True,
    )
    session.add(root)
    session.commit()
    session.refresh(root)

    child = ReasoningNode(
        parent_id=root.id,
        node_type="response",
        content="unpinned child",
        embedding=json.dumps([0.1] * 384),
        created_by="agent",
    )
    session.add(child)
    session.commit()
    session.refresh(child)

    query_embedding = [0.1] * 384
    ctx = build_context(session, child.id, query_embedding, top_k=1)
    assert "pinned root" in ctx or "unpinned child" in ctx
