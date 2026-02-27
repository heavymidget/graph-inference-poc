import pytest
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from substrate.models import ReasoningNode


@pytest.fixture(name="engine")
def fixture_engine():
    engine = create_engine(
        "sqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture(name="session")
def fixture_session(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture()
def root_node(session: Session) -> ReasoningNode:
    """Pre-populated root node with a known embedding."""
    import json

    embedding = [0.1] * 384
    node = ReasoningNode(
        parent_id=None,
        node_type="prompt",
        content="Design a distributed control plane",
        embedding=json.dumps(embedding),
        created_by="human",
    )
    session.add(node)
    session.commit()
    session.refresh(node)
    return node


@pytest.fixture()
def chain_of_three(session: Session) -> list[ReasoningNode]:
    """Root -> child -> grandchild chain for path traversal tests."""
    import json

    nodes = []
    parent_id = None
    contents = [
        "Root reasoning node",
        "First analysis step",
        "Second analysis step",
    ]
    types = ["prompt", "analysis", "response"]
    creators = ["human", "agent", "agent"]

    for i, (content, ntype, creator) in enumerate(
        zip(contents, types, creators)
    ):
        emb = [0.1 * (i + 1)] * 384
        node = ReasoningNode(
            parent_id=parent_id,
            node_type=ntype,
            content=content,
            embedding=json.dumps(emb),
            created_by=creator,
        )
        session.add(node)
        session.commit()
        session.refresh(node)
        nodes.append(node)
        parent_id = node.id

    return nodes
