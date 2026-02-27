from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import Depends, FastAPI
from sqlmodel import Session

from .database import get_session, init_db
from .embeddings import embed_text, serialize_embedding
from .engine import run_reasoning_cycle
from .graph_store import get_all_nodes, get_node, get_path_to_root
from .models import CreateNodeRequest, ReasonRequest, ReasoningNode


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Graph Reasoning Substrate", lifespan=lifespan)


@app.post("/root", response_model=ReasoningNode)
def create_root(
    body: CreateNodeRequest,
    session: Session = Depends(get_session),
):
    embedding = serialize_embedding(embed_text(body.content))
    node = ReasoningNode(
        parent_id=None,
        node_type=body.node_type,
        content=body.content,
        embedding=embedding,
        created_by="human",
    )
    session.add(node)
    session.commit()
    session.refresh(node)
    return node


@app.post("/reason/{node_id}", response_model=ReasoningNode)
def reason(
    node_id: UUID,
    body: ReasonRequest,
    session: Session = Depends(get_session),
):
    get_node(session, node_id)
    return run_reasoning_cycle(session, node_id, body.content)


@app.post("/node/{node_id}/pin", response_model=ReasoningNode)
def toggle_pin(
    node_id: UUID,
    session: Session = Depends(get_session),
):
    node = get_node(session, node_id)
    node.pinned = not node.pinned
    session.add(node)
    session.commit()
    session.refresh(node)
    return node


@app.get("/node/{node_id}", response_model=ReasoningNode)
def read_node(
    node_id: UUID,
    session: Session = Depends(get_session),
):
    return get_node(session, node_id)


@app.get("/graph")
def read_graph(session: Session = Depends(get_session)):
    nodes = get_all_nodes(session)
    return {
        "nodes": [n.model_dump() for n in nodes],
        "edges": [
            {"from": str(n.parent_id), "to": str(n.id)}
            for n in nodes
            if n.parent_id is not None
        ],
    }


@app.get("/path/{node_id}")
def read_path(
    node_id: UUID,
    session: Session = Depends(get_session),
):
    path = get_path_to_root(session, node_id)
    return [
        {"node": n.model_dump(), "depth": d}
        for n, d in reversed(path)
    ]
