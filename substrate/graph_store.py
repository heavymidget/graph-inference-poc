from uuid import UUID

from fastapi import HTTPException
from sqlmodel import Session, select

from .models import ReasoningNode


def get_node(session: Session, node_id: UUID) -> ReasoningNode:
    node = session.get(ReasoningNode, node_id)
    if node is None:
        raise HTTPException(status_code=404, detail=f"Node {node_id} not found")
    return node


def get_children(session: Session, node_id: UUID) -> list[ReasoningNode]:
    stmt = select(ReasoningNode).where(ReasoningNode.parent_id == node_id)
    return list(session.exec(stmt).all())


def get_path_to_root(
    session: Session, node_id: UUID
) -> list[tuple[ReasoningNode, int]]:
    """Walk from node_id up to root, returning (node, depth) pairs.

    depth=0 is the starting node (most recent), increasing toward root.
    """
    path: list[tuple[ReasoningNode, int]] = []
    current = get_node(session, node_id)
    depth = 0

    while current:
        path.append((current, depth))
        if current.parent_id is None:
            break
        current = get_node(session, current.parent_id)
        depth += 1

    return path


def get_all_nodes(session: Session) -> list[ReasoningNode]:
    return list(session.exec(select(ReasoningNode)).all())
