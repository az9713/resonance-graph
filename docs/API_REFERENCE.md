# Resonance Graph - API Reference

**Resonance Graph: The AI Social Graph for Intellectual Connection**

> Complete documentation of all API endpoints, request/response formats, and error codes.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Authentication](#2-authentication)
3. [Base URL](#3-base-url)
4. [Endpoints](#4-endpoints)
5. [Data Models](#5-data-models)
6. [Error Handling](#6-error-handling)
7. [Rate Limiting](#7-rate-limiting)
8. [Examples](#8-examples)

---

## 1. Overview

The Resonance Graph API is the backend for an **AI Social Graph** - a REST API that processes content, generates semantic embeddings, and finds users with similar intellectual interests using artificial intelligence.

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Event** | A single content consumption instance (user reading a page) |
| **Resonance** | A match between users based on semantic similarity |
| **Embedding** | A vector representation of content (1536 dimensions for OpenAI) |
| **Similarity** | Cosine similarity between embeddings (0 to 1) |

### Response Format

All responses are JSON with the following structure:

```json
{
  "field1": "value1",
  "field2": "value2"
}
```

Errors return:
```json
{
  "detail": "Error description"
}
```

---

## 2. Authentication

### Current Implementation (MVP)

**No authentication required.** All endpoints are public.

User identity is established via a client-generated `user_id` (UUID) included in requests.

### Future Implementation

Production deployments should implement:
- JWT Bearer tokens in `Authorization` header
- OAuth 2.0 for user authentication
- API keys for service-to-service calls

---

## 3. Base URL

| Environment | Base URL |
|-------------|----------|
| Local Development | `http://localhost:8000` |
| API Version | `/api/v1` |

**Full Base URL:** `http://localhost:8000/api/v1`

---

## 4. Endpoints

### 4.1 POST /api/v1/sync_mind

**Description:** Main endpoint for processing content and finding resonating users.

**Purpose:**
1. Accept scraped content from the browser extension
2. Generate a summary using the LLM
3. Extract topic tags
4. Create a semantic embedding
5. Store in the vector database
6. Find and return similar users

#### Request

**Method:** `POST`

**URL:** `/api/v1/sync_mind`

**Headers:**
```
Content-Type: application/json
```

**Body:**

```json
{
  "user_id": "string (required)",
  "url": "string (required)",
  "title": "string (required)",
  "raw_text": "string (required)",
  "dwell_time_seconds": "integer (required)",
  "timestamp": "string (required, ISO 8601)"
}
```

| Field | Type | Required | Description | Constraints |
|-------|------|----------|-------------|-------------|
| `user_id` | string | Yes | Unique identifier for the user | UUID format recommended |
| `url` | string | Yes | URL of the page being processed | Valid URL format |
| `title` | string | Yes | Title of the page | Max 500 characters |
| `raw_text` | string | Yes | Extracted text content | Min 100 chars, processed up to 10,000 |
| `dwell_time_seconds` | integer | Yes | Time spent on page in seconds | Positive integer |
| `timestamp` | string | Yes | When the content was captured | ISO 8601 format |

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "success": true,
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "content_summary": "A technical paper discussing transformer architecture...",
  "context_tags": ["AI", "Transformers", "NLP", "Deep Learning"],
  "resonating_users": [
    {
      "user_id": "other-user-uuid",
      "source_url": "https://example.com/article",
      "content_summary": "Analysis of attention mechanisms...",
      "similarity": 0.89,
      "context_tags": "AI,Attention,Neural Networks"
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether processing succeeded |
| `event_id` | string | UUID of the created event |
| `content_summary` | string | LLM-generated summary (2-3 sentences) |
| `context_tags` | array[string] | Extracted topic tags (3-5 items) |
| `resonating_users` | array[ResonanceMatch] | Users with similar interests |

**ResonanceMatch Object:**

| Field | Type | Description |
|-------|------|-------------|
| `user_id` | string | ID of the matching user |
| `source_url` | string | URL they were reading |
| `content_summary` | string | Summary of their content |
| `similarity` | float | Match score (0.75 to 1.0) |
| `context_tags` | string | Comma-separated tags |

**Error Responses:**

| Status | Description | Example |
|--------|-------------|---------|
| `400` | Invalid request data | `{"detail": "raw_text must have at least 100 characters"}` |
| `422` | Validation error | `{"detail": [{"loc": ["body", "user_id"], "msg": "field required"}]}` |
| `500` | Processing error | `{"detail": "Error processing content: LLM API error"}` |

---

### 4.2 GET /api/v1/health

**Description:** Health check endpoint to verify the service is running.

#### Request

**Method:** `GET`

**URL:** `/api/v1/health`

**Headers:** None required

**Body:** None

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "status": "healthy",
  "service": "resonance-graph",
  "llm_provider": "openai",
  "embedding_provider": "openai"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Service health status |
| `service` | string | Service name |
| `llm_provider` | string | Configured LLM provider |
| `embedding_provider` | string | Configured embedding provider |

---

### 4.3 GET /api/v1/config

**Description:** Returns current configuration settings (without sensitive values).

#### Request

**Method:** `GET`

**URL:** `/api/v1/config`

**Headers:** None required

**Body:** None

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "llm_provider": "openai",
  "embedding_provider": "openai",
  "similarity_threshold": 0.75,
  "time_window_hours": 24,
  "max_matches": 5
}
```

| Field | Type | Description |
|-------|------|-------------|
| `llm_provider` | string | Active LLM provider |
| `embedding_provider` | string | Active embedding provider |
| `similarity_threshold` | float | Minimum similarity for matches |
| `time_window_hours` | integer | Hours to look back for matches |
| `max_matches` | integer | Maximum matches to return |

---

### 4.4 GET /api/v1/stats

**Description:** Returns database statistics.

#### Request

**Method:** `GET`

**URL:** `/api/v1/stats`

**Headers:** None required

**Body:** None

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "total_events": 1234
}
```

| Field | Type | Description |
|-------|------|-------------|
| `total_events` | integer | Total number of events in database |

---

### 4.5 DELETE /api/v1/user/{user_id}

**Description:** Deletes all data for a specific user (GDPR compliance).

#### Request

**Method:** `DELETE`

**URL:** `/api/v1/user/{user_id}`

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `user_id` | string | Yes | User ID to delete |

**Headers:** None required

**Body:** None

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "success": true,
  "deleted_events": 42,
  "user_id": "user-uuid-to-delete"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether deletion succeeded |
| `deleted_events` | integer | Number of events deleted |
| `user_id` | string | ID that was deleted |

**Error Response:**

| Status | Description |
|--------|-------------|
| `404` | User not found (no events to delete) |

---

### 4.6 GET /

**Description:** Root endpoint with API information.

#### Request

**Method:** `GET`

**URL:** `/`

**Headers:** None required

**Body:** None

#### Response

**Success Response:**

**Status Code:** `200 OK`

```json
{
  "name": "Resonance Graph",
  "version": "0.1.0",
  "docs": "/docs",
  "health": "/api/v1/health"
}
```

---

## 5. Data Models

### 5.1 ScrapedContent (Request)

Input model for the `/sync_mind` endpoint.

```python
class ScrapedContent(BaseModel):
    user_id: str
    url: HttpUrl
    title: str
    raw_text: str
    dwell_time_seconds: int
    timestamp: datetime
```

**JSON Schema:**
```json
{
  "type": "object",
  "required": ["user_id", "url", "title", "raw_text", "dwell_time_seconds", "timestamp"],
  "properties": {
    "user_id": {
      "type": "string",
      "description": "Unique user identifier"
    },
    "url": {
      "type": "string",
      "format": "uri",
      "description": "URL of the source page"
    },
    "title": {
      "type": "string",
      "maxLength": 500,
      "description": "Page title"
    },
    "raw_text": {
      "type": "string",
      "minLength": 100,
      "description": "Extracted page content"
    },
    "dwell_time_seconds": {
      "type": "integer",
      "minimum": 1,
      "description": "Time spent on page"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 timestamp"
    }
  }
}
```

### 5.2 SyncMindResponse (Response)

Output model from the `/sync_mind` endpoint.

```python
class SyncMindResponse(BaseModel):
    success: bool
    event_id: str
    resonating_users: List[ResonanceMatch]
    content_summary: str
    context_tags: List[str]
```

### 5.3 ResonanceMatch

Model for a single match in the response.

```python
class ResonanceMatch(BaseModel):
    user_id: str
    source_url: str
    content_summary: str
    similarity: float
    context_tags: str
```

### 5.4 HealthResponse

```python
class HealthResponse(BaseModel):
    status: str
    service: str
    llm_provider: str
    embedding_provider: str
```

### 5.5 ConfigResponse

```python
class ConfigResponse(BaseModel):
    llm_provider: str
    embedding_provider: str
    similarity_threshold: float
    time_window_hours: int
    max_matches: int
```

---

## 6. Error Handling

### Error Response Format

All errors return a JSON object with a `detail` field:

```json
{
  "detail": "Error description"
}
```

For validation errors (422), the format is:

```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "error message",
      "type": "error_type"
    }
  ]
}
```

### HTTP Status Codes

| Code | Name | Description |
|------|------|-------------|
| `200` | OK | Request succeeded |
| `400` | Bad Request | Invalid request format or parameters |
| `404` | Not Found | Resource not found |
| `422` | Unprocessable Entity | Validation error |
| `500` | Internal Server Error | Server-side processing error |

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `LLM API error` | Invalid API key or rate limit | Check API key in .env |
| `Embedding dimension mismatch` | Different embedding models | Use consistent embedding provider |
| `Collection not found` | ChromaDB not initialized | Make a request to create collection |

---

## 7. Rate Limiting

### Current Implementation (MVP)

**No rate limiting.** All requests are processed immediately.

### Recommended Production Limits

| Endpoint | Limit | Window |
|----------|-------|--------|
| `/sync_mind` | 60 requests | per minute |
| `/health`, `/config`, `/stats` | 300 requests | per minute |
| `/user/{id}` DELETE | 10 requests | per minute |

---

## 8. Examples

### 8.1 cURL Examples

**Sync Mind (Basic):**
```bash
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-123",
    "url": "https://example.com/article",
    "title": "Understanding AI",
    "raw_text": "Artificial intelligence has transformed how we interact with technology. Machine learning models can now understand natural language, generate images, and make predictions with remarkable accuracy.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T10:30:00Z"
  }'
```

**Health Check:**
```bash
curl http://localhost:8000/api/v1/health
```

**Get Stats:**
```bash
curl http://localhost:8000/api/v1/stats
```

**Delete User:**
```bash
curl -X DELETE http://localhost:8000/api/v1/user/test-user-123
```

### 8.2 Python Examples

**Using httpx (async):**
```python
import httpx
import asyncio

async def sync_content():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/sync_mind",
            json={
                "user_id": "python-user-456",
                "url": "https://example.com/python-article",
                "title": "Python Programming",
                "raw_text": "Python is a versatile programming language...",
                "dwell_time_seconds": 45,
                "timestamp": "2024-01-15T11:00:00Z"
            }
        )
        return response.json()

result = asyncio.run(sync_content())
print(result)
```

**Using requests (sync):**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/sync_mind",
    json={
        "user_id": "python-user-456",
        "url": "https://example.com/python-article",
        "title": "Python Programming",
        "raw_text": "Python is a versatile programming language...",
        "dwell_time_seconds": 45,
        "timestamp": "2024-01-15T11:00:00Z"
    }
)

print(response.json())
```

### 8.3 JavaScript Examples

**Using fetch:**
```javascript
async function syncContent() {
  const response = await fetch('http://localhost:8000/api/v1/sync_mind', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      user_id: 'js-user-789',
      url: 'https://example.com/js-article',
      title: 'JavaScript Fundamentals',
      raw_text: 'JavaScript is the language of the web...',
      dwell_time_seconds: 30,
      timestamp: new Date().toISOString(),
    }),
  });

  const data = await response.json();
  console.log(data);
  return data;
}

syncContent();
```

### 8.4 Complete Workflow Example

```python
#!/usr/bin/env python3
"""
Complete workflow demonstrating the Resonance Graph API.
"""

import httpx
import asyncio
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"


async def main():
    async with httpx.AsyncClient() as client:
        # Step 1: Check health
        print("1. Checking health...")
        health = await client.get(f"{API_BASE}/health")
        print(f"   Status: {health.json()['status']}")

        # Step 2: Check current stats
        print("\n2. Getting stats...")
        stats = await client.get(f"{API_BASE}/stats")
        print(f"   Total events: {stats.json()['total_events']}")

        # Step 3: Create first user's event
        print("\n3. Creating User A's event...")
        user_a_response = await client.post(
            f"{API_BASE}/sync_mind",
            json={
                "user_id": "demo-user-a",
                "url": "https://arxiv.org/transformers",
                "title": "Transformer Architecture",
                "raw_text": """
                    The Transformer architecture has revolutionized NLP by
                    introducing self-attention mechanisms. Unlike RNNs,
                    Transformers can process entire sequences in parallel,
                    leading to significant improvements in training efficiency.
                """,
                "dwell_time_seconds": 60,
                "timestamp": datetime.utcnow().isoformat(),
            }
        )
        result_a = user_a_response.json()
        print(f"   Event ID: {result_a['event_id']}")
        print(f"   Summary: {result_a['content_summary'][:80]}...")
        print(f"   Tags: {result_a['context_tags']}")
        print(f"   Matches: {len(result_a['resonating_users'])}")

        # Step 4: Create second user's event (similar content)
        print("\n4. Creating User B's event (similar topic)...")
        user_b_response = await client.post(
            f"{API_BASE}/sync_mind",
            json={
                "user_id": "demo-user-b",
                "url": "https://openai.com/gpt4",
                "title": "GPT-4 Technical Report",
                "raw_text": """
                    Large language models like GPT-4 demonstrate emergent
                    capabilities from scale. The attention mechanism allows
                    these models to maintain context over long sequences.
                    RLHF helps align outputs with human preferences.
                """,
                "dwell_time_seconds": 45,
                "timestamp": datetime.utcnow().isoformat(),
            }
        )
        result_b = user_b_response.json()
        print(f"   Event ID: {result_b['event_id']}")
        print(f"   Matches: {len(result_b['resonating_users'])}")

        # Check if User B matched with User A
        for match in result_b['resonating_users']:
            if 'demo-user-a' in match['user_id']:
                print(f"\n   ✅ RESONANCE DETECTED!")
                print(f"   User B matched with User A")
                print(f"   Similarity: {match['similarity']:.2%}")

        # Step 5: Check updated stats
        print("\n5. Final stats...")
        stats = await client.get(f"{API_BASE}/stats")
        print(f"   Total events: {stats.json()['total_events']}")

        # Step 6: Clean up (optional)
        print("\n6. Cleaning up demo users...")
        await client.delete(f"{API_BASE}/user/demo-user-a")
        await client.delete(f"{API_BASE}/user/demo-user-b")
        print("   Done!")


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Swagger UI

Interactive API documentation is available at:

**URL:** `http://localhost:8000/docs`

This provides:
- Interactive endpoint testing
- Request/response schema visualization
- Example values
- Try-it-out functionality

---

## ReDoc

Alternative API documentation:

**URL:** `http://localhost:8000/redoc`

This provides:
- Clean, readable documentation
- Print-friendly format
- Complete schema definitions
