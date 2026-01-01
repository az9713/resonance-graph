"""
Pydantic models for the Resonance Graph API.
These define the data structures for requests and responses.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid


class ResonanceEvent(BaseModel):
    """
    The atomic unit of the resonance graph.
    Represents a single content consumption event with its embedding.
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    source_url: str
    content_summary: str
    embedding: List[float]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    context_tags: List[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "user_id": "browser-uuid-123",
                "source_url": "https://arxiv.org/abs/2301.00234",
                "content_summary": "A paper on transformer architectures...",
                "embedding": [0.1, 0.2, 0.3],
                "timestamp": "2024-01-15T10:30:00Z",
                "context_tags": ["AI", "Transformers", "Deep Learning"]
            }
        }


class ScrapedContent(BaseModel):
    """Content sent from the Chrome extension."""
    user_id: str
    url: str
    title: str
    raw_text: str
    dwell_time_seconds: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "browser-uuid-123",
                "url": "https://arxiv.org/abs/2301.00234",
                "title": "Attention Is All You Need",
                "raw_text": "We propose a new simple network architecture...",
                "dwell_time_seconds": 45,
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }


class ResonanceMatch(BaseModel):
    """A matching user with similar interests."""
    user_id: str
    source_url: str
    content_summary: str
    similarity: float
    context_tags: List[str]


class SyncMindResponse(BaseModel):
    """Response from the /sync_mind endpoint."""
    success: bool
    event_id: str
    resonating_users: List[ResonanceMatch]
    content_summary: str
    context_tags: List[str]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    llm_provider: str
    embedding_provider: str


class ConfigResponse(BaseModel):
    """Configuration info response (without secrets)."""
    llm_provider: str
    embedding_provider: str
    similarity_threshold: float
    time_window_hours: int
    max_matches: int
