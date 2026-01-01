# Known Limitations

**Resonance Graph: The AI Social Graph for Intellectual Connection**

This document describes the current limitations of Resonance Graph - an AI Social Graph that uses artificial intelligence to connect people based on intellectual interests. Understanding these limitations will help you use the system effectively and avoid common pitfalls.

---

## Table of Contents

1. [Content Type Support](#content-type-support)
2. [LLM Provider Configuration](#llm-provider-configuration)
3. [Embedding Provider Constraints](#embedding-provider-constraints)
4. [Chrome Extension Limitations](#chrome-extension-limitations)
5. [Matching Algorithm Limitations](#matching-algorithm-limitations)
6. [Scalability Limitations](#scalability-limitations)
7. [Privacy and Data Limitations](#privacy-and-data-limitations)

---

## Content Type Support

### Supported Content Types

| Content Type | Supported | Notes |
|--------------|-----------|-------|
| HTML pages | **Yes** | Full support - articles, blogs, documentation |
| Plain text in HTML | **Yes** | Extracted from page body |
| HTML with JavaScript-rendered content | **Partial** | Only content present at `document_idle` |
| Static web pages | **Yes** | Wikipedia, news sites, blogs |

### NOT Supported Content Types

| Content Type | Supported | Reason |
|--------------|-----------|--------|
| **PDF files** | **No** | Chrome's PDF viewer doesn't expose DOM; content script cannot extract text |
| **Images** | **No** | No OCR capability; cannot read text in images |
| **Videos** | **No** | No transcription capability |
| **Audio** | **No** | No transcription capability |
| **Word documents (.docx)** | **No** | Binary format, not rendered in browser |
| **Google Docs** | **No** | Content Security Policy blocks content scripts |
| **Microsoft Office Online** | **No** | Content Security Policy blocks content scripts |
| **Banking/financial sites** | **No** | Security policies block content scripts |
| **Chrome internal pages** | **No** | `chrome://`, `chrome-extension://`, `about:` pages are excluded |

### PDF Workaround

For PDF content, use the HTML version when available:

```
Instead of:  https://arxiv.org/pdf/1706.03762
Use:         https://arxiv.org/abs/1706.03762

Instead of:  https://example.com/document.pdf
Use:         Find the HTML version of the document
```

### Minimum Content Requirements

- **Minimum text length**: 100 characters
- **Maximum text length**: 15,000 characters (truncated beyond this)
- Pages with less than 100 characters of extractable text are skipped

---

## LLM Provider Configuration

### Default Provider

The system defaults to **OpenAI** for both LLM and embedding providers:

```env
LLM_PROVIDER=openai      # Default
EMBEDDING_PROVIDER=openai # Default
```

**Important**: Simply adding an API key (e.g., `GEMINI_API_KEY`) does NOT automatically switch providers. You must explicitly set:

```env
LLM_PROVIDER=gemini
EMBEDDING_PROVIDER=gemini
GEMINI_API_KEY=your-key-here
```

### Environment Variable Precedence

Environment variables are loaded in this order (later sources override earlier):

1. System environment variables (highest priority)
2. User environment variables (Windows)
3. `.env` file in `backend/` directory (lowest priority)

**Example issue**: If you have `OPENAI_API_KEY` set as a Windows User Environment Variable, it will be used even if your `.env` file has a placeholder value.

To check for system-level variables:

```bash
# Windows PowerShell
[Environment]::GetEnvironmentVariable('OPENAI_API_KEY', 'User')
[Environment]::GetEnvironmentVariable('OPENAI_API_KEY', 'Machine')

# macOS/Linux
echo $OPENAI_API_KEY
env | grep -i api_key
```

### Provider-Specific Limitations

| Provider | LLM | Embeddings | Notes |
|----------|-----|------------|-------|
| OpenAI | Yes | Yes | Recommended; best quality embeddings |
| Anthropic | Yes | **No** | Must use different embedding provider |
| Gemini | Yes | Yes | Good alternative to OpenAI |
| Ollama | Yes | Yes | Local; no API key needed; slower |

**Anthropic Limitation**: Claude models do not provide embeddings. If using `LLM_PROVIDER=anthropic`, you must use a different embedding provider:

```env
LLM_PROVIDER=anthropic
EMBEDDING_PROVIDER=openai  # or gemini, ollama
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...  # Still needed for embeddings
```

---

## Embedding Provider Constraints

### Dimension Incompatibility

Different providers produce embeddings with different dimensions:

| Provider | Model | Dimensions |
|----------|-------|------------|
| OpenAI | text-embedding-3-small | 1536 |
| OpenAI | text-embedding-3-large | 3072 |
| Gemini | text-embedding-004 | 768 |
| Ollama | nomic-embed-text | 768 |

**Critical**: Embeddings from different providers are **incompatible**. You cannot:
- Query OpenAI embeddings with a Gemini embedding
- Mix embedding providers in the same database

**When switching providers**, you must reset the database:

```bash
# Stop the backend
# Delete existing data
rm -rf backend/chroma_data/

# Update .env with new provider
# Restart backend
# Re-seed test data
python scripts/seed_test_data.py
```

### No Migration Path

There is currently no automatic migration between embedding providers. Changing providers means losing all existing embeddings.

---

## Chrome Extension Limitations

### Pages Where Extension Cannot Run

The content script cannot inject or run on:

1. **Chrome internal pages**: `chrome://`, `chrome-extension://`, `about:`
2. **New tab page**: Default new tab
3. **Chrome Web Store**: `chrome.google.com/webstore`
4. **PDF viewer**: `*.pdf` URLs opened in Chrome
5. **File URLs**: `file://` (unless explicitly allowed in extension settings)
6. **Sites with strict CSP**: Some sites block all extension scripts

### Dwell Time Tracking

- **Threshold**: 30 seconds minimum on a page
- **Tab focus required**: Timer only counts when tab is active
- **Service worker lifecycle**: Service workers can be terminated by Chrome; some state may be lost
- **No persistence across browser restart**: Dwell time resets when browser closes

### User Identity

- **UUID-based**: Each browser profile gets a unique UUID
- **No authentication**: No login system; UUID is the only identifier
- **Profile-bound**: Different Chrome profiles = different user IDs
- **Not synced**: User ID does not sync across devices

---

## Matching Algorithm Limitations

### Cosine Similarity Constraints

- **Threshold**: Default 0.75 (configurable)
- **Same embedding space required**: Can only match embeddings from the same provider
- **Semantic, not keyword**: "JavaScript" and "ECMAScript" may match; exact keyword matching is not guaranteed

### Time Window

- **Default**: 24 hours
- **Hard cutoff**: Events older than the time window are excluded from matching
- **No decay function**: Events at 23 hours are treated the same as events at 1 hour

### Self-Exclusion

- Users cannot match with themselves
- Events from the same `user_id` are always excluded from match results

### Maximum Matches

- **Default limit**: 5 matches returned
- Higher similarity matches are returned first
- Lower-ranked matches are simply not returned (not stored separately)

---

## Scalability Limitations

### Local Development Only

This is an MVP designed for local development and testing:

- **Single server**: No load balancing
- **Local ChromaDB**: Embedded database, not distributed
- **No caching layer**: Every request hits the LLM and database
- **No rate limiting**: Can overwhelm API quotas with heavy use

### Database Size

- **ChromaDB limitations**: Performance degrades with millions of vectors
- **No automatic cleanup**: Old events accumulate indefinitely
- **Manual reset required**: Delete `chroma_data/` to clear

### Concurrent Users

- **No horizontal scaling**: Single Python process
- **Async but single-threaded**: Can handle concurrent requests but on one CPU core
- **LLM calls are blocking**: Heavy LLM usage creates bottlenecks

---

## Privacy and Data Limitations

### Data Storage

- **All data stored locally**: In `backend/chroma_data/`
- **No encryption at rest**: ChromaDB files are not encrypted
- **Summaries stored**: LLM-generated summaries are stored, not just embeddings
- **URLs stored**: Full URLs of visited pages are recorded

### Data Deletion

- **User deletion endpoint**: `DELETE /api/v1/user/{user_id}` removes user data
- **No selective deletion**: Cannot delete individual events
- **No export functionality**: Cannot export your data

### No Privacy Controls

- **No anonymization**: User IDs are stored with all events
- **No consent management**: Extension starts tracking immediately
- **No opt-out for specific sites**: All trackable sites are tracked (after dwell threshold)

---

## Summary of Key Limitations

| Category | Limitation | Impact |
|----------|------------|--------|
| Content | PDFs not supported | Must use HTML versions |
| Content | Min 100 chars required | Very short pages skipped |
| Providers | Must explicitly set provider | API key alone doesn't switch |
| Providers | Anthropic has no embeddings | Need second provider |
| Embeddings | Dimensions incompatible | Can't switch without reset |
| Extension | 30s dwell minimum | Quick visits not tracked |
| Extension | Some sites blocked | Banking, Google Docs excluded |
| Matching | 24h time window | Old content doesn't match |
| Scale | Local only | Not production-ready |
| Privacy | No encryption | Data stored in plain files |

---

## Future Improvements

These limitations may be addressed in future versions:

- [ ] PDF text extraction via external service
- [ ] Automatic provider detection from API keys
- [ ] Embedding migration tools
- [ ] Configurable dwell time threshold
- [ ] Site allowlist/blocklist in extension
- [ ] Sliding time windows with decay
- [ ] Production deployment guide
- [ ] Data encryption at rest
- [ ] User data export functionality
