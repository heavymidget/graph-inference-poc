from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlmodel import Field, SQLModel


class ReasoningNode(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    parent_id: Optional[UUID] = Field(default=None, index=True)

    node_type: str = Field(
        ...,
        description="prompt | analysis | response | observation",
    )
    content: str

    embedding: str = Field(default="", description="JSON-serialized float vector")
    confidence: float = Field(default=1.0)
    created_by: str = Field(
        ...,
        description="human | agent",
    )

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )
    pinned: bool = Field(default=False)


class NodeResponse(BaseModel):
    id: UUID
    parent_id: Optional[UUID]
    node_type: str
    content: str
    confidence: float
    created_by: str
    timestamp: datetime
    pinned: bool

    model_config = {"from_attributes": True}


class CreateNodeRequest(BaseModel):
    content: str
    node_type: str = "prompt"


class ReasonRequest(BaseModel):
    content: str
