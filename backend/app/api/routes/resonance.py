"""
Main API routes for the Resonance Graph.
"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
import uuid

from app.config import Settings, get_settings
from app.models.resonance import (
    ScrapedContent,
    SyncMindResponse,
    ResonanceMatch,
    HealthResponse,
    ConfigResponse,
)
from app.core.llm import BaseLLMProvider
from app.core.embeddings import BaseEmbeddingProvider
from app.core.vectordb import ChromaDBClient
from app.api.dependencies import (
    get_chroma_client,
    get_llm_provider,
    get_embedding_provider,
)

router = APIRouter(prefix="/api/v1", tags=["resonance"])


@router.post("/sync_mind", response_model=SyncMindResponse)
async def sync_mind(
    payload: ScrapedContent,
    chroma: ChromaDBClient = Depends(get_chroma_client),
    llm: BaseLLMProvider = Depends(get_llm_provider),
    embedder: BaseEmbeddingProvider = Depends(get_embedding_provider),
    settings: Settings = Depends(get_settings),
):
    """
    Main endpoint: Process content and find resonating users.

    Workflow:
    1. Summarize content using LLM
    2. Extract topic tags using LLM
    3. Generate embedding vector
    4. Store in ChromaDB
    5. Query for similar users
    6. Return matches above threshold
    """
    try:
        # 1. Summarize the content
        summary = await llm.summarize(payload.raw_text)

        # 2. Extract topic tags
        tags = await llm.extract_tags(payload.raw_text)

        # 3. Generate embedding from summary
        embedding = await embedder.embed(summary)

        # 4. Create event ID and store
        event_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()

        chroma.upsert_event(
            event_id=event_id,
            embedding=embedding,
            metadata={
                "user_id": payload.user_id,
                "source_url": payload.url,
                "content_summary": summary,
                "timestamp": timestamp,
                "context_tags": ",".join(tags),
                "title": payload.title,
                "dwell_time": payload.dwell_time_seconds,
            }
        )

        # 5. Find similar users
        matches = chroma.query_similar(
            embedding=embedding,
            user_id=payload.user_id,
            time_window_hours=settings.time_window_hours,
            top_k=settings.max_matches,
            similarity_threshold=settings.similarity_threshold,
        )

        # 6. Convert to response format
        resonating_users = [
            ResonanceMatch(
                user_id=m["user_id"],
                source_url=m["source_url"],
                content_summary=m["content_summary"],
                similarity=m["similarity"],
                context_tags=m["context_tags"],
            )
            for m in matches
        ]

        return SyncMindResponse(
            success=True,
            event_id=event_id,
            resonating_users=resonating_users,
            content_summary=summary,
            context_tags=tags,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing content: {str(e)}"
        )


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)):
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        service="resonance-graph",
        llm_provider=settings.llm_provider,
        embedding_provider=settings.embedding_provider,
    )


@router.get("/config", response_model=ConfigResponse)
async def get_config(settings: Settings = Depends(get_settings)):
    """Return current configuration (without secrets)."""
    return ConfigResponse(
        llm_provider=settings.llm_provider,
        embedding_provider=settings.embedding_provider,
        similarity_threshold=settings.similarity_threshold,
        time_window_hours=settings.time_window_hours,
        max_matches=settings.max_matches,
    )


@router.get("/stats")
async def get_stats(chroma: ChromaDBClient = Depends(get_chroma_client)):
    """Get database statistics."""
    return {
        "total_events": chroma.count_events(),
    }


@router.delete("/user/{user_id}")
async def delete_user_data(
    user_id: str,
    chroma: ChromaDBClient = Depends(get_chroma_client),
):
    """
    Delete all data for a user (GDPR compliance).
    """
    deleted_count = chroma.delete_user_events(user_id)
    return {
        "success": True,
        "deleted_events": deleted_count,
        "user_id": user_id,
    }
