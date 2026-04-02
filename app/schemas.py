from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class IndividualCreate(BaseModel):
    code: str = Field(description="External reference code for the individual")
    full_name: str
    national_id: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IndividualUpdate(BaseModel):
    full_name: Optional[str] = None
    national_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class IndividualResponse(BaseModel):
    id: int
    code: str
    full_name: str
    national_id: str
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class MatchResult(BaseModel):
    individual: IndividualResponse
    similarity: float


class SearchResponse(BaseModel):
    top_k: int
    matches: List[MatchResult]


class HealthResponse(BaseModel):
    status: str
