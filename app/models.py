from datetime import datetime
from typing import Optional

from sqlmodel import Column, DateTime, Field, SQLModel


class Individual(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(index=True, unique=True)
    full_name_encrypted: str
    national_id_encrypted: str
    metadata_encrypted: str = "{}"
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime(timezone=False), nullable=False),
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime(timezone=False), nullable=False),
    )


class FaceEmbedding(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    individual_id: int = Field(index=True, foreign_key="individual.id")
    embedding: bytes
    image_sha256: str = Field(index=True)
    source: str = "api"
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime(timezone=False), nullable=False),
    )
