import json
from unittest.mock import patch

from sqlmodel import Session

from substrate.engine import run_reasoning_cycle
from substrate.models import ReasoningNode


def test_reasoning_cycle_creates_child(
    session: Session, root_node: ReasoningNode
):
    with patch("substrate.engine.call_model", return_value="mocked response"):
        new_node = run_reasoning_cycle(
            session, root_node.id, "What components are needed?"
        )

    assert new_node.parent_id == root_node.id
    assert new_node.node_type == "response"
    assert new_node.content == "mocked response"
    assert new_node.created_by == "agent"
    assert new_node.embedding != ""


def test_reasoning_cycle_embedding_stored(
    session: Session, root_node: ReasoningNode
):
    with patch("substrate.engine.call_model", return_value="test output"):
        new_node = run_reasoning_cycle(session, root_node.id, "test input")

    embedding = json.loads(new_node.embedding)
    assert isinstance(embedding, list)
    assert len(embedding) == 384
    assert all(isinstance(v, float) for v in embedding)


def test_reasoning_cycle_chained(
    session: Session, root_node: ReasoningNode
):
    with patch("substrate.engine.call_model", return_value="step one"):
        node_a = run_reasoning_cycle(session, root_node.id, "first question")

    with patch("substrate.engine.call_model", return_value="step two"):
        node_b = run_reasoning_cycle(session, node_a.id, "follow up")

    assert node_b.parent_id == node_a.id
    assert node_a.parent_id == root_node.id


def test_reasoning_cycle_branching(
    session: Session, root_node: ReasoningNode
):
    with patch("substrate.engine.call_model", return_value="branch A"):
        branch_a = run_reasoning_cycle(session, root_node.id, "explore option A")

    with patch("substrate.engine.call_model", return_value="branch B"):
        branch_b = run_reasoning_cycle(session, root_node.id, "explore option B")

    assert branch_a.parent_id == root_node.id
    assert branch_b.parent_id == root_node.id
    assert branch_a.id != branch_b.id
