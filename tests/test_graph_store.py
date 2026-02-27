import json
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlmodel import Session

from substrate.graph_store import (
    get_all_nodes,
    get_children,
    get_node,
    get_path_to_root,
)
from substrate.models import ReasoningNode


def test_get_node_found(session: Session, root_node: ReasoningNode):
    fetched = get_node(session, root_node.id)
    assert fetched.id == root_node.id
    assert fetched.content == root_node.content


def test_get_node_not_found(session: Session):
    with pytest.raises(HTTPException) as exc_info:
        get_node(session, uuid4())
    assert exc_info.value.status_code == 404


def test_get_children(session: Session, chain_of_three: list[ReasoningNode]):
    root, child, _ = chain_of_three
    children = get_children(session, root.id)
    assert len(children) == 1
    assert children[0].id == child.id


def test_get_children_empty(session: Session, root_node: ReasoningNode):
    children = get_children(session, root_node.id)
    assert children == []


def test_get_path_to_root(session: Session, chain_of_three: list[ReasoningNode]):
    root, child, grandchild = chain_of_three
    path = get_path_to_root(session, grandchild.id)

    assert len(path) == 3
    assert path[0][0].id == grandchild.id
    assert path[0][1] == 0
    assert path[1][0].id == child.id
    assert path[1][1] == 1
    assert path[2][0].id == root.id
    assert path[2][1] == 2


def test_get_path_to_root_single(session: Session, root_node: ReasoningNode):
    path = get_path_to_root(session, root_node.id)
    assert len(path) == 1
    assert path[0][0].id == root_node.id
    assert path[0][1] == 0


def test_get_all_nodes(session: Session, chain_of_three: list[ReasoningNode]):
    all_nodes = get_all_nodes(session)
    assert len(all_nodes) == 3


def test_branching(session: Session, root_node: ReasoningNode):
    """Two children from the same parent form a branch."""
    branch_a = ReasoningNode(
        parent_id=root_node.id,
        node_type="analysis",
        content="Branch A",
        embedding=json.dumps([0.2] * 384),
        created_by="agent",
    )
    branch_b = ReasoningNode(
        parent_id=root_node.id,
        node_type="analysis",
        content="Branch B",
        embedding=json.dumps([0.3] * 384),
        created_by="agent",
    )
    session.add(branch_a)
    session.add(branch_b)
    session.commit()

    children = get_children(session, root_node.id)
    assert len(children) == 2
    child_ids = {c.id for c in children}
    assert branch_a.id in child_ids
    assert branch_b.id in child_ids
