# Resonance Graph - System Architecture

**Resonance Graph: The AI Social Graph for Intellectual Connection**

> A comprehensive technical overview of the system architecture for developers and architects.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Component Architecture](#2-component-architecture)
3. [Data Flow](#3-data-flow)
4. [Design Patterns](#4-design-patterns)
5. [Database Design](#5-database-design)
6. [Security Architecture](#6-security-architecture)
7. [Scalability Considerations](#7-scalability-considerations)
8. [Technology Decisions](#8-technology-decisions)

---

## 1. System Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            RESONANCE GRAPH SYSTEM                           │
└─────────────────────────────────────────────────────────────────────────────┘

                               ┌─────────────────┐
                               │   USER BROWSER  │
                               │                 │
                               │  ┌───────────┐  │
                               │  │  Chrome   │  │
                               │  │ Extension │  │
                               │  └─────┬─────┘  │
                               └───────│────────┘
                                       │
                                       │ HTTPS/HTTP
                                       │ JSON API
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              BACKEND LAYER                                  │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                         FastAPI Application                           │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐   │  │
│  │  │   Routes    │  │ Dependencies│  │   Models    │  │   Config    │   │  │
│  │  └──────┬──────┘  └──────┬──────┘  └─────────────┘  └─────────────┘   │  │
│  └─────────│────────────────│────────────────────────────────────────────┘  │
│            │                │                                               │
│            ▼                ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                          CORE LAYER                                 │    │
│  │                                                                     │    │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐  │    │
│  │  │  LLM Providers  │  │    Embedding    │  │    Vector DB        │  │    │
│  │  │                 │  │    Providers    │  │    (ChromaDB)       │  │    │
│  │  │ ├─ OpenAI       │  │ ├─ OpenAI       │  │                     │  │    │
│  │  │ ├─ Anthropic    │  │ ├─ Gemini       │  │ • Store embeddings  │  │    │
│  │  │ ├─ Gemini       │  │ └─ Ollama       │  │ • Query similarity  │  │    │
│  │  │ └─ Ollama       │  │                 │  │ • Filter metadata   │  │    │
│  │  └────────┬────────┘  └────────┬────────┘  └──────────┬──────────┘  │    │
│  └───────────│────────────────────│─────────────────────│──────────────┘    │
│              │                    │                     │                   │
└──────────────│────────────────────│─────────────────────│───────────────────┘
               │                    │                     │
               ▼                    ▼                     ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────────────┐
│  External LLM APIs  │ │  Embedding APIs     │ │   Local File Storage        │
│                     │ │                     │ │                             │
│ • OpenAI            │ │ • OpenAI            │ │   ./chroma_data/            │
│ • Anthropic         │ │ • Gemini            │ │   └── resonance_events/     │
│ • Google            │ │ • Ollama (local)    │ │       ├── embeddings        │
│ • Ollama (local)    │ │                     │ │       └── metadata          │
└─────────────────────┘ └─────────────────────┘ └─────────────────────────────┘
```

### System Characteristics

| Characteristic | Current Implementation | Notes |
|---------------|----------------------|-------|
| **Architecture Style** | Monolithic + Plugin | Single backend with pluggable providers |
| **Communication** | REST over HTTP | JSON payloads |
| **State Management** | Stateless API | State in ChromaDB + browser storage |
| **Deployment** | Local development | Single machine |
| **Scaling** | Vertical only | Single instance |

---

## 2. Component Architecture

### 2.1 Chrome Extension Components

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CHROME EXTENSION                                    │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                      MANIFEST.JSON                                    │  │
│  │  Defines: permissions, scripts, icons, popup                          │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─────────────────────┐     ┌─────────────────────────────────────────┐   │
│  │   SERVICE WORKER    │     │              WEB PAGE                    │   │
│  │  (Background)       │     │                                         │   │
│  │                     │     │  ┌───────────────────────────────────┐  │   │
│  │  Responsibilities:  │     │  │         CONTENT SCRIPT            │  │   │
│  │  • Tab tracking     │◀───▶│  │                                   │  │   │
│  │  • Dwell timing     │msgs │  │  Responsibilities:                │  │   │
│  │  • API calls        │     │  │  • DOM access                     │  │   │
│  │  • User ID mgmt     │     │  │  • Content extraction             │  │   │
│  │  • Badge updates    │     │  │  • Noise removal                  │  │   │
│  │  • Alarm handling   │     │  │                                   │  │   │
│  └──────────┬──────────┘     │  └───────────────────────────────────┘  │   │
│             │                └─────────────────────────────────────────┘   │
│             │                                                              │
│             │ chrome.runtime                                               │
│             │ .sendMessage()                                               │
│             ▼                                                              │
│  ┌─────────────────────┐     ┌─────────────────────────────────────────┐   │
│  │      POPUP UI       │     │            OPTIONS PAGE                 │   │
│  │                     │     │                                         │   │
│  │  • Display matches  │     │  • API URL config                       │   │
│  │  • Show status      │     │  • Dwell threshold                      │   │
│  │  • Manual sync      │     │  • Clear data                           │   │
│  │  • Recent history   │     │  • Reset user ID                        │   │
│  └─────────────────────┘     └─────────────────────────────────────────┘   │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                     CHROME.STORAGE.LOCAL                              │  │
│  │  Persisted data: userId, resonanceHistory, latestResonance, settings │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Backend Components

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND APPLICATION                               │
│                                                                             │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                         app/main.py                                   │  │
│  │                                                                       │  │
│  │  FastAPI() ──► CORS Middleware ──► Router Registration ──► Uvicorn   │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         API LAYER                                   │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────────┐    │    │
│  │  │ app/api/routes/resonance.py                                 │    │    │
│  │  │                                                             │    │    │
│  │  │ POST /api/v1/sync_mind   ──► Main processing pipeline       │    │    │
│  │  │ GET  /api/v1/health      ──► Health check                   │    │    │
│  │  │ GET  /api/v1/config      ──► Current configuration          │    │    │
│  │  │ GET  /api/v1/stats       ──► Database statistics            │    │    │
│  │  │ DEL  /api/v1/user/{id}   ──► User data deletion             │    │    │
│  │  └─────────────────────────────────────────────────────────────┘    │    │
│  │                                                                     │    │
│  │  ┌─────────────────────────────────────────────────────────────┐    │    │
│  │  │ app/api/dependencies.py                                     │    │    │
│  │  │                                                             │    │    │
│  │  │ get_chroma_client()      ──► Singleton ChromaDB client      │    │    │
│  │  │ get_llm_provider()       ──► Configured LLM provider        │    │    │
│  │  │ get_embedding_provider() ──► Configured embedding provider  │    │    │
│  │  └─────────────────────────────────────────────────────────────┘    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         CORE LAYER                                  │    │
│  │                                                                     │    │
│  │  ┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐  │    │
│  │  │ app/core/llm/     │ │app/core/embeddings│ │ app/core/vectordb/│  │    │
│  │  │                   │ │                   │ │                   │  │    │
│  │  │ base.py           │ │ base.py           │ │ chroma_client.py  │  │    │
│  │  │ ├─ summarize()    │ │ └─ embed()        │ │ ├─ upsert_event() │  │    │
│  │  │ └─ extract_tags() │ │                   │ │ ├─ query_similar()│  │    │
│  │  │                   │ │                   │ │ └─ delete_user()  │  │    │
│  │  │ factory.py        │ │ factory.py        │ │                   │  │    │
│  │  │ └─ create()       │ │ └─ create()       │ │                   │  │    │
│  │  │                   │ │                   │ │                   │  │    │
│  │  │ Implementations:  │ │ Implementations:  │ │                   │  │    │
│  │  │ • openai_provider │ │ • openai_embed    │ │                   │  │    │
│  │  │ • anthropic_prov. │ │ • gemini_embed    │ │                   │  │    │
│  │  │ • gemini_provider │ │ • ollama_embed    │ │                   │  │    │
│  │  │ • ollama_provider │ │                   │ │                   │  │    │
│  │  └───────────────────┘ └───────────────────┘ └───────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        DATA LAYER                                   │    │
│  │                                                                     │    │
│  │  ┌───────────────────────────────────────────────────────────────┐  │    │
│  │  │ app/models/resonance.py                                       │  │    │
│  │  │                                                               │  │    │
│  │  │ ScrapedContent     ──► Input from extension                   │  │    │
│  │  │ SyncMindResponse   ──► Output to extension                    │  │    │
│  │  │ ResonanceMatch     ──► Individual match data                  │  │    │
│  │  │ HealthResponse     ──► Health check response                  │  │    │
│  │  │ ConfigResponse     ──► Configuration response                 │  │    │
│  │  └───────────────────────────────────────────────────────────────┘  │    │
│  │                                                                     │    │
│  │  ┌───────────────────────────────────────────────────────────────┐  │    │
│  │  │ app/config.py                                                 │  │    │
│  │  │                                                               │  │    │
│  │  │ Settings(BaseSettings)  ──► All configuration from .env       │  │    │
│  │  │ get_settings()          ──► Cached settings singleton         │  │    │
│  │  └───────────────────────────────────────────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Data Flow

### 3.1 Main Processing Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      /sync_mind PROCESSING PIPELINE                         │
└─────────────────────────────────────────────────────────────────────────────┘

INPUT                                                                OUTPUT
──────                                                               ───────
{                                                                    {
  user_id,                                                            success,
  url,                                                                event_id,
  title,                                                              content_summary,
  raw_text,          ──────────────────────────────────────────────►  context_tags,
  dwell_time,                                                         resonating_users[]
  timestamp                                                          }
}

                              PIPELINE STAGES
─────────────────────────────────────────────────────────────────────────────

STAGE 1: VALIDATION
┌─────────────────────────────────────────────────────────────────────────────┐
│  Pydantic validates input JSON against ScrapedContent model                 │
│                                                                             │
│  Checks:                                                                    │
│  • user_id is string                                                        │
│  • url is valid URL format                                                  │
│  • raw_text exists and has content                                          │
│  • dwell_time_seconds is positive integer                                   │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 2: SUMMARIZATION
┌─────────────────────────────────────────────────────────────────────────────┐
│  LLM Provider generates a concise summary                                   │
│                                                                             │
│  Input:  raw_text (up to 10,000 characters)                                 │
│  Output: summary (2-3 sentences, ~100-200 words)                            │
│                                                                             │
│  Purpose: Reduce noise, extract key concepts                                │
│  Time: ~500ms-2s depending on provider                                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 3: TAG EXTRACTION
┌─────────────────────────────────────────────────────────────────────────────┐
│  LLM Provider extracts topic tags                                           │
│                                                                             │
│  Input:  raw_text (same content)                                            │
│  Output: tags (3-5 topic keywords)                                          │
│                                                                             │
│  Example: ["Machine Learning", "Neural Networks", "Python"]                 │
│  Time: ~300ms-1s depending on provider                                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 4: EMBEDDING GENERATION
┌─────────────────────────────────────────────────────────────────────────────┐
│  Embedding Provider converts summary to vector                              │
│                                                                             │
│  Input:  summary text                                                       │
│  Output: embedding vector (1536 floats for OpenAI, 768 for others)          │
│                                                                             │
│  Why summary, not raw_text?                                                 │
│  • Embeddings work better on clean, focused text                            │
│  • Consistent input size                                                    │
│  • Noise reduction                                                          │
│                                                                             │
│  Time: ~100-300ms depending on provider                                     │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 5: STORAGE
┌─────────────────────────────────────────────────────────────────────────────┐
│  ChromaDB stores the event                                                  │
│                                                                             │
│  Stored:                                                                    │
│  • ID: UUID for this event                                                  │
│  • Embedding: The vector                                                    │
│  • Metadata: user_id, url, summary, tags, timestamp, title, dwell_time     │
│                                                                             │
│  Time: ~10-50ms (local file I/O)                                            │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 6: SIMILARITY QUERY
┌─────────────────────────────────────────────────────────────────────────────┐
│  ChromaDB finds similar events                                              │
│                                                                             │
│  Query:                                                                     │
│  • Vector: The embedding we just created                                    │
│  • Filters:                                                                 │
│    - user_id != current user (don't match with self)                        │
│    - timestamp >= (now - 24 hours) (recent only)                            │
│  • Limit: top 5 results                                                     │
│                                                                             │
│  ChromaDB uses HNSW algorithm for approximate nearest neighbor search       │
│  Returns: documents with cosine similarity scores                           │
│                                                                             │
│  Time: ~10-100ms depending on database size                                 │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 7: FILTERING
┌─────────────────────────────────────────────────────────────────────────────┐
│  Filter matches by similarity threshold                                     │
│                                                                             │
│  Default threshold: 0.75 (75%)                                              │
│                                                                             │
│  ChromaDB returns distance (1 - similarity for cosine space)                │
│  We convert: similarity = 1 - distance                                      │
│  Keep only: similarity >= threshold                                         │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
STAGE 8: RESPONSE
┌─────────────────────────────────────────────────────────────────────────────┐
│  Build and return response                                                  │
│                                                                             │
│  Response includes:                                                         │
│  • success: true                                                            │
│  • event_id: UUID of stored event                                           │
│  • content_summary: Generated summary                                       │
│  • context_tags: Extracted tags                                             │
│  • resonating_users: Array of matches above threshold                       │
│                                                                             │
│  Total pipeline time: ~1-4 seconds (dominated by LLM calls)                 │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Extension Message Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     EXTENSION MESSAGE FLOW                                  │
└─────────────────────────────────────────────────────────────────────────────┘

USER OPENS A PAGE
─────────────────────────────────────────────────────────────────────────────

Tab Event: onUpdated (status: 'complete')
                │
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  SERVICE WORKER                                                           │
│                                                                           │
│  1. Check if URL should be tracked                                        │
│     - Not chrome://, file://, etc.                                        │
│                                                                           │
│  2. Start dwell timer                                                     │
│     tabDwellTimes.set(tabId, {url, startTime, synced: false})            │
│                                                                           │
│  3. Set up periodic check via chrome.alarms                               │
└───────────────────────────────────────────────────────────────────────────┘


DWELL THRESHOLD REACHED (30 seconds)
─────────────────────────────────────────────────────────────────────────────

Alarm: checkDwellTimes
                │
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  SERVICE WORKER                                                           │
│                                                                           │
│  1. Check elapsed time for each tracked tab                               │
│  2. If threshold reached and not synced:                                  │
│     - Mark as synced                                                      │
│     - Request content from content script                                 │
└───────────────────────────────────────────────────────────────────────────┘
                │
                │  chrome.tabs.sendMessage({action: 'getContent'})
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  CONTENT SCRIPT                                                           │
│                                                                           │
│  1. Find main content element                                             │
│  2. Clone and clean (remove nav, ads, scripts)                            │
│  3. Extract text                                                          │
│  4. Return: {url, title, text}                                            │
└───────────────────────────────────────────────────────────────────────────┘
                │
                │  Response with content
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  SERVICE WORKER                                                           │
│                                                                           │
│  1. Build payload with userId, content, dwell time                        │
│  2. Call backend API: POST /api/v1/sync_mind                              │
│  3. On response:                                                          │
│     - Store in chrome.storage.local                                       │
│     - Update badge with match count                                       │
└───────────────────────────────────────────────────────────────────────────┘


USER CLICKS POPUP
─────────────────────────────────────────────────────────────────────────────

Click Event: extension icon
                │
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  POPUP                                                                    │
│                                                                           │
│  1. Load: DOMContentLoaded                                                │
│  2. Request status from service worker                                    │
│     chrome.runtime.sendMessage({action: 'getStatus'})                     │
│  3. Render UI with stored data                                            │
│  4. Check backend health                                                  │
└───────────────────────────────────────────────────────────────────────────┘
                │
                │  chrome.runtime.sendMessage()
                ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  SERVICE WORKER                                                           │
│                                                                           │
│  1. Read from chrome.storage.local                                        │
│  2. Return: {userId, latestResonance, resonanceHistory}                   │
└───────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Design Patterns

### 4.1 Factory Pattern (LLM/Embedding Providers)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FACTORY PATTERN                                     │
└─────────────────────────────────────────────────────────────────────────────┘

                         ┌─────────────────────┐
                         │   BaseLLMProvider   │
                         │   <<abstract>>      │
                         ├─────────────────────┤
                         │ + summarize()       │
                         │ + extract_tags()    │
                         │ + provider_name     │
                         └──────────┬──────────┘
                                    │
            ┌───────────────────────┼───────────────────────┐
            │                       │                       │
            ▼                       ▼                       ▼
┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐
│   OpenAIProvider    │ │  AnthropicProvider  │ │   GeminiProvider    │
├─────────────────────┤ ├─────────────────────┤ ├─────────────────────┤
│ + summarize()       │ │ + summarize()       │ │ + summarize()       │
│ + extract_tags()    │ │ + extract_tags()    │ │ + extract_tags()    │
│ + provider_name     │ │ + provider_name     │ │ + provider_name     │
└─────────────────────┘ └─────────────────────┘ └─────────────────────┘
            ▲                       ▲                       ▲
            │                       │                       │
            └───────────────────────┼───────────────────────┘
                                    │
                         ┌──────────┴──────────┐
                         │ LLMProviderFactory  │
                         ├─────────────────────┤
                         │ + create(settings)  │
                         └─────────────────────┘
                                    │
                                    │  Reads settings.llm_provider
                                    │  Returns appropriate instance
                                    ▼
                         ┌─────────────────────┐
                         │   Client Code       │
                         │                     │
                         │ provider = Factory  │
                         │   .create(settings) │
                         │ provider.summarize()│
                         └─────────────────────┘

Benefits:
• Easy to add new providers
• Client code doesn't change when providers change
• Configuration-driven provider selection
• Single place to manage provider instantiation
```

### 4.2 Dependency Injection Pattern

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DEPENDENCY INJECTION IN FASTAPI                          │
└─────────────────────────────────────────────────────────────────────────────┘

TRADITIONAL APPROACH (Tightly Coupled):
──────────────────────────────────────────────────────────────────────────────

@router.post("/sync_mind")
async def sync_mind(payload: ScrapedContent):
    # Direct instantiation - hard to test, hard to swap
    settings = Settings()
    chroma = ChromaDBClient(settings.chroma_path)
    llm = OpenAIProvider(settings.openai_key)

    # Now we can use them...


DEPENDENCY INJECTION APPROACH (Loosely Coupled):
──────────────────────────────────────────────────────────────────────────────

# dependencies.py - Define providers
@lru_cache()  # Singleton pattern
def get_chroma_client() -> ChromaDBClient:
    settings = get_settings()
    return ChromaDBClient(settings.chroma_persist_directory)

@lru_cache()
def get_llm_provider() -> BaseLLMProvider:
    settings = get_settings()
    return LLMProviderFactory.create(settings)


# routes.py - Declare dependencies
@router.post("/sync_mind")
async def sync_mind(
    payload: ScrapedContent,
    chroma: ChromaDBClient = Depends(get_chroma_client),      # Injected!
    llm: BaseLLMProvider = Depends(get_llm_provider),         # Injected!
    embedder: BaseEmbeddingProvider = Depends(get_embedding_provider),
):
    # Dependencies are provided, not created
    summary = await llm.summarize(payload.raw_text)


Benefits:
• Easy to mock for testing
• Centralized configuration
• Singleton management (via @lru_cache)
• Declarative dependency specification
• FastAPI handles instantiation lifecycle
```

### 4.3 Repository Pattern (ChromaDB Client)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        REPOSITORY PATTERN                                   │
└─────────────────────────────────────────────────────────────────────────────┘

                         ┌─────────────────────────────────────────────────┐
                         │              ChromaDBClient                     │
                         │              (Repository)                       │
                         ├─────────────────────────────────────────────────┤
                         │                                                 │
                         │  + upsert_event(id, embedding, metadata)        │
                         │    → Abstract away ChromaDB's collection.add()  │
                         │                                                 │
                         │  + query_similar(embedding, filters...)         │
                         │    → Abstract away collection.query()           │
                         │                                                 │
                         │  + delete_user_events(user_id)                  │
                         │    → Abstract away collection.delete()          │
                         │                                                 │
                         │  + count_events()                               │
                         │    → Abstract away collection.count()           │
                         │                                                 │
                         └─────────────────────────────────────────────────┘
                                              │
                                              │ Uses internally
                                              ▼
                         ┌─────────────────────────────────────────────────┐
                         │              chromadb.Collection                │
                         │              (Actual Database)                  │
                         └─────────────────────────────────────────────────┘

Benefits:
• Business logic doesn't know about ChromaDB specifics
• Easy to swap database (e.g., to pgvector for production)
• Encapsulates query complexity
• Consistent interface for data access
```

---

## 5. Database Design

### 5.1 ChromaDB Schema

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    CHROMADB COLLECTION: resonance_events                    │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              DOCUMENT STRUCTURE                             │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ID (Primary Key)                                                           │
│  ───────────────                                                            │
│  Type: String (UUID)                                                        │
│  Example: "550e8400-e29b-41d4-a716-446655440000"                            │
│                                                                             │
│  EMBEDDING (Vector)                                                         │
│  ─────────────────                                                          │
│  Type: List[float]                                                          │
│  Dimensions: 1536 (OpenAI) or 768 (Gemini/Ollama)                          │
│  Example: [0.023, -0.145, 0.892, ..., 0.034]                               │
│                                                                             │
│  METADATA (Document Properties)                                             │
│  ─────────────────────────────                                              │
│  ┌──────────────────┬──────────────────────────────────────────────────┐   │
│  │ Field            │ Description                                      │   │
│  ├──────────────────┼──────────────────────────────────────────────────┤   │
│  │ user_id          │ Anonymous user identifier (UUID string)          │   │
│  │ source_url       │ URL of the page that was read                    │   │
│  │ content_summary  │ LLM-generated summary (100-200 words)            │   │
│  │ context_tags     │ Comma-separated topic tags                       │   │
│  │ timestamp        │ ISO 8601 datetime string                         │   │
│  │ title            │ Page title                                       │   │
│  │ dwell_time       │ Seconds spent on page (integer)                  │   │
│  └──────────────────┴──────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Index Configuration

```
Collection Settings:
  name: "resonance_events"
  metadata:
    hnsw:space: "cosine"     # Distance metric for similarity
    hnsw:construction_ef: 100  # Index construction quality
    hnsw:search_ef: 100        # Search quality

HNSW (Hierarchical Navigable Small World):
• Approximate Nearest Neighbor algorithm
• O(log N) query time
• Trade-off between accuracy and speed
• "cosine" space returns: distance = 1 - cosine_similarity
```

### 5.3 Query Patterns

```
PATTERN 1: Find Similar Users
──────────────────────────────────────────────────────────────────────────────
collection.query(
    query_embeddings=[embedding],     # The vector to match
    n_results=5,                      # Top 5 results
    where={
        "$and": [
            {"user_id": {"$ne": current_user_id}},   # Not self
            {"timestamp": {"$gte": cutoff_time}}      # Within time window
        ]
    },
    include=["metadatas", "distances"]
)


PATTERN 2: Get User's Events
──────────────────────────────────────────────────────────────────────────────
collection.get(
    where={"user_id": user_id},
    include=["metadatas"]
)


PATTERN 3: Delete User's Data
──────────────────────────────────────────────────────────────────────────────
# Get IDs first
results = collection.get(where={"user_id": user_id})
# Then delete
collection.delete(ids=results["ids"])
```

---

## 6. Security Architecture

### 6.1 Current Security Model (MVP)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    MVP SECURITY MODEL (Local Development)                   │
└─────────────────────────────────────────────────────────────────────────────┘

AUTHENTICATION: None
─────────────────────────────────────────────────────────────────────────────
• User ID is self-generated (client creates UUID)
• No verification of user identity
• Suitable only for local development/testing

AUTHORIZATION: None
─────────────────────────────────────────────────────────────────────────────
• All endpoints are public
• Any user can query any data
• Delete endpoint trusts user_id parameter

TRANSPORT: HTTP (not HTTPS)
─────────────────────────────────────────────────────────────────────────────
• Local development uses plain HTTP
• API keys in requests are not encrypted
• Suitable only for localhost

DATA PROTECTION: Minimal
─────────────────────────────────────────────────────────────────────────────
• Summaries reduce stored detail
• No PII intentionally stored
• No encryption at rest
```

### 6.2 Production Security Requirements

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    PRODUCTION SECURITY REQUIREMENTS                         │
└─────────────────────────────────────────────────────────────────────────────┘

REQUIRED FOR PRODUCTION:
─────────────────────────────────────────────────────────────────────────────

1. HTTPS Everywhere
   • TLS 1.3 minimum
   • Certificate management
   • HTTP to HTTPS redirect

2. Authentication
   • OAuth 2.0 or JWT tokens
   • Secure user registration
   • Session management

3. Authorization
   • Users can only access their own data
   • Role-based access for admin functions
   • Rate limiting per user

4. Input Validation
   • Strict payload validation (already done via Pydantic)
   • Content sanitization
   • Size limits on raw_text

5. CORS Restrictions
   • Whitelist specific origins
   • Remove wildcard "*"

6. Secrets Management
   • No API keys in code or .env files
   • Use cloud secrets managers
   • Rotate keys regularly

7. Logging & Monitoring
   • Security event logging
   • Anomaly detection
   • Audit trails

8. Data Protection
   • Encryption at rest
   • Encryption in transit
   • Data retention policies
   • GDPR compliance (delete endpoint exists)
```

---

## 7. Scalability Considerations

### 7.1 Current Limitations

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    CURRENT SCALABILITY LIMITATIONS                          │
└─────────────────────────────────────────────────────────────────────────────┘

SINGLE INSTANCE:
• One backend process
• One ChromaDB instance
• Vertical scaling only (bigger machine)

CHROMADB LIMITS:
• File-based storage
• Single-machine database
• Performance degrades after ~1M documents

LLM API BOTTLENECK:
• Sequential processing
• Rate limits from providers
• ~1-4 seconds per request

EXPECTED CAPACITY (Current Architecture):
• Users: ~100 concurrent
• Events/day: ~10,000
• Database size: ~100,000 documents
```

### 7.2 Scaling Strategies

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         SCALING STRATEGIES                                  │
└─────────────────────────────────────────────────────────────────────────────┘

HORIZONTAL SCALING (Multiple Instances):
─────────────────────────────────────────────────────────────────────────────

┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Backend 1  │     │  Backend 2  │     │  Backend 3  │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
                    Load Balancer
                           │
                           ▼
             ┌─────────────────────────┐
             │  Shared Vector Database │
             │  (Pinecone, Weaviate,   │
             │   or pgvector)          │
             └─────────────────────────┘

Requirements:
• Replace ChromaDB with distributed vector DB
• Stateless backend (move state to shared DB)
• Add load balancer (nginx, AWS ALB)


ASYNC PROCESSING:
─────────────────────────────────────────────────────────────────────────────

              ┌─────────────┐
              │   Backend   │
              └──────┬──────┘
                     │
                     ▼
              ┌─────────────┐
              │ Task Queue  │
              │  (Celery/   │
              │   Redis)    │
              └──────┬──────┘
                     │
       ┌─────────────┼─────────────┐
       ▼             ▼             ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│  Worker 1   │ │  Worker 2   │ │  Worker 3   │
│ (LLM calls) │ │ (LLM calls) │ │ (LLM calls) │
└─────────────┘ └─────────────┘ └─────────────┘

Benefits:
• Immediate response to client
• Parallel LLM processing
• Better rate limit handling


CACHING:
─────────────────────────────────────────────────────────────────────────────

┌─────────────┐
│   Request   │
└──────┬──────┘
       │
       ▼
┌─────────────┐     Cache Hit     ┌─────────────┐
│   Cache     │ ─────────────────▶│   Response  │
│  (Redis)    │                   └─────────────┘
└──────┬──────┘
       │ Cache Miss
       ▼
┌─────────────┐
│   Backend   │
└─────────────┘

What to cache:
• LLM summaries (same URL = same summary)
• Embeddings (same summary = same embedding)
• Query results (with TTL)
```

---

## 8. Technology Decisions

### 8.1 Decision Record: LLM Provider Abstraction

```
DECISION: Abstract LLM providers behind a common interface

CONTEXT:
• Need to support multiple LLM providers (OpenAI, Anthropic, Gemini, Ollama)
• Providers have different APIs, models, and capabilities
• Users should be able to switch providers easily

OPTIONS CONSIDERED:
1. Direct provider SDK usage (scattered throughout code)
2. Single provider only (simpler, but limiting)
3. Abstraction layer with factory pattern (chosen)

DECISION RATIONALE:
• Flexibility: Easy to add new providers
• Testability: Can mock the interface
• Maintainability: Provider-specific code isolated
• User choice: Configuration-driven selection

CONSEQUENCES:
• Additional abstraction layer adds complexity
• Must maintain parity across providers
• Some provider-specific features may not be exposed
```

### 8.2 Decision Record: ChromaDB for Vector Storage

```
DECISION: Use ChromaDB for vector storage

CONTEXT:
• Need vector database for semantic similarity search
• MVP is local development only
• Should be easy to set up

OPTIONS CONSIDERED:
1. ChromaDB (chosen)
   • Pros: Zero config, file-based, Python-native
   • Cons: Single machine, not production-ready

2. Pinecone
   • Pros: Fully managed, scalable
   • Cons: Requires account, not local

3. PostgreSQL + pgvector
   • Pros: Familiar SQL, production-ready
   • Cons: Requires PostgreSQL setup

4. Weaviate
   • Pros: Full-featured, GraphQL
   • Cons: Complex setup for MVP

DECISION RATIONALE:
• Simplicity: pip install and go
• No external dependencies
• Sufficient for MVP scale
• Can migrate to Pinecone/pgvector for production

CONSEQUENCES:
• Limited to single-machine deployment
• Will need migration path for production
• Performance ceiling at ~1M documents
```

### 8.3 Decision Record: Chrome Extension vs Web App

```
DECISION: Build as Chrome Extension instead of web application

CONTEXT:
• Need to track user reading behavior
• Need access to page content
• Should work across all websites

OPTIONS CONSIDERED:
1. Chrome Extension (chosen)
   • Pros: Direct DOM access, passive tracking, cross-site
   • Cons: Chrome-only, installation friction

2. Bookmarklet
   • Pros: Easy to install
   • Cons: Manual activation, limited capabilities

3. Browser proxy
   • Pros: Works everywhere
   • Cons: Complex setup, privacy concerns

4. Web app with manual URL input
   • Pros: No installation
   • Cons: Friction, no automatic tracking

DECISION RATIONALE:
• Best UX: Passive, automatic content capture
• Full access: Can extract any page content
• Rich API: Chrome extension APIs for storage, alarms, etc.

CONSEQUENCES:
• Chrome-only (could port to Firefox later)
• Requires extension installation
• Must follow Chrome's Manifest V3 requirements
```

---

## Architecture Summary

Resonance Graph is an **AI Social Graph** - a system that uses artificial intelligence to connect people based on intellectual resonance.

The system is built with:

1. **Modular Backend**: FastAPI with pluggable providers and dependency injection
2. **Browser Integration**: Chrome Extension with service worker architecture
3. **Vector Storage**: ChromaDB for similarity search
4. **Design Patterns**: Factory, Repository, Dependency Injection
5. **Clear Boundaries**: API layer, Core logic, Data layer separation

This architecture supports the MVP use case while providing clear paths for production scaling.
