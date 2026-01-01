"""
ChromaDB client wrapper for vector storage and similarity search.
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta


class ChromaDBClient:
    """
    Wrapper around ChromaDB for storing and querying embeddings.

    ChromaDB is a local-first vector database that stores embeddings
    and allows similarity search using cosine distance.
    """

    def __init__(self, persist_directory: str, collection_name: str):
        """
        Initialize the ChromaDB client.

        Args:
            persist_directory: Directory to store the database files
            collection_name: Name of the collection to use
        """
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )

        # Create or get collection with cosine similarity
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def upsert_event(
        self,
        event_id: str,
        embedding: List[float],
        metadata: Dict[str, Any]
    ) -> None:
        """
        Insert or update a resonance event.

        Args:
            event_id: Unique identifier for the event
            embedding: Vector representation of the content
            metadata: Additional data (user_id, url, summary, etc.)
        """
        # ChromaDB requires string values in metadata
        str_metadata = {
            k: str(v) if not isinstance(v, str) else v
            for k, v in metadata.items()
        }

        self.collection.upsert(
            ids=[event_id],
            embeddings=[embedding],
            metadatas=[str_metadata]
        )

    def query_similar(
        self,
        embedding: List[float],
        user_id: str,
        time_window_hours: int = 24,
        top_k: int = 5,
        similarity_threshold: float = 0.75
    ) -> List[Dict[str, Any]]:
        """
        Find similar resonance events from other users.

        Args:
            embedding: Query embedding vector
            user_id: Current user's ID (to exclude from results)
            time_window_hours: Only consider events within this time window
            top_k: Maximum number of results to return
            similarity_threshold: Minimum similarity score (0-1)

        Returns:
            List of matching events with metadata and similarity scores
        """
        # Calculate cutoff timestamp
        cutoff_time = (
            datetime.utcnow() - timedelta(hours=time_window_hours)
        ).isoformat()

        # Query with filters
        # Note: ChromaDB's where clause has limitations, so we filter post-query
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k + 20,  # Get extra results to filter
            include=["metadatas", "distances"]
        )

        # Process results
        matches = []
        if results["ids"] and results["ids"][0]:
            for i, event_id in enumerate(results["ids"][0]):
                metadata = results["metadatas"][0][i]
                distance = results["distances"][0][i]

                # Convert distance to similarity (ChromaDB returns cosine distance)
                # For cosine space: similarity = 1 - distance
                similarity = 1 - distance

                # Apply filters
                if metadata.get("user_id") == user_id:
                    continue  # Skip self

                event_timestamp = metadata.get("timestamp", "")
                if event_timestamp and event_timestamp < cutoff_time:
                    continue  # Skip old events

                if similarity < similarity_threshold:
                    continue  # Skip low similarity

                # Parse context_tags back to list
                tags_str = metadata.get("context_tags", "")
                context_tags = [t.strip() for t in tags_str.split(",") if t.strip()]

                matches.append({
                    "event_id": event_id,
                    "user_id": metadata.get("user_id", ""),
                    "source_url": metadata.get("source_url", ""),
                    "content_summary": metadata.get("content_summary", ""),
                    "similarity": round(similarity, 4),
                    "context_tags": context_tags,
                    "timestamp": metadata.get("timestamp", "")
                })

                if len(matches) >= top_k:
                    break

        # Sort by similarity descending
        matches.sort(key=lambda x: x["similarity"], reverse=True)

        return matches

    def get_event(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Get a single event by ID."""
        result = self.collection.get(ids=[event_id], include=["metadatas"])
        if result["ids"]:
            return result["metadatas"][0]
        return None

    def delete_user_events(self, user_id: str) -> int:
        """
        Delete all events for a user (GDPR compliance).

        Returns:
            Number of events deleted
        """
        # Get all events for this user
        results = self.collection.get(
            where={"user_id": user_id},
            include=["metadatas"]
        )

        if results["ids"]:
            self.collection.delete(ids=results["ids"])
            return len(results["ids"])
        return 0

    def count_events(self) -> int:
        """Get total number of events in the collection."""
        return self.collection.count()
