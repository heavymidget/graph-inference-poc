import json
from datetime import datetime
from uuid import UUID

from sqlmodel import Session

from substrate.models import ReasoningNode


def test_create_node_defaults(session: Session):
    node = ReasoningNode(
        parent_id=None,
        node_type="prompt",
        content="hello",
        embedding=json.dumps([0.0] * 384),
        created_by="human",
    )
    session.add(node)
    session.commit()
    session.refresh(node)

    assert isinstance(node.id, UUID)
    assert node.parent_id is None
    assert node.confidence == 1.0
    assert node.pinned is False
    assert isinstance(node.timestamp, datetime)


def test_parent_child_relationship(session: Session):
    parent = ReasoningNode(
        parent_id=None,
        node_type="prompt",
        content="parent",
        embedding="[]",
        created_by="human",
    )
    session.add(parent)
    session.commit()
    session.refresh(parent)

    child = ReasoningNode(
        parent_id=parent.id,
        node_type="response",
        content="child",
        embedding="[]",
        created_by="agent",
    )
    session.add(child)
    session.commit()
    session.refresh(child)

    assert child.parent_id == parent.id


def test_node_types(session: Session):
    for ntype in ("prompt", "analysis", "response", "observation"):
        node = ReasoningNode(
            parent_id=None,
            node_type=ntype,
            content=f"type={ntype}",
            embedding="[]",
            created_by="human",
        )
        session.add(node)
        session.commit()
        session.refresh(node)
        assert node.node_type == ntype
