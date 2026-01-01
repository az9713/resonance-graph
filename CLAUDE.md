# CLAUDE.md - Claude Code Instructions for Resonance Graph

## Project Overview

**Resonance Graph: The AI Social Graph for Intellectual Connection**

Resonance Graph is an **AI Social Graph** - a system that uses artificial intelligence (LLMs and vector embeddings) to connect people based on intellectual resonance, matching users who consume similar content in real-time. It consists of:

1. **FastAPI Backend** (`backend/`) - Python REST API with LLM integration
2. **Chrome Extension** (`extension/`) - Manifest V3 browser extension
3. **Documentation** (`docs/`) - Comprehensive guides and tutorials

## Project Structure

```
resonance-graph/
├── backend/                    # FastAPI backend application
│   ├── app/
│   │   ├── main.py            # Application entry point
│   │   ├── config.py          # Pydantic Settings configuration
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   └── resonance.py   # Main API endpoints
│   │   │   └── dependencies.py    # FastAPI dependency injection
│   │   ├── core/
│   │   │   ├── llm/           # LLM provider abstraction
│   │   │   │   ├── base.py    # Abstract base class
│   │   │   │   ├── openai_provider.py
│   │   │   │   ├── anthropic_provider.py
│   │   │   │   ├── gemini_provider.py
│   │   │   │   ├── ollama_provider.py
│   │   │   │   └── factory.py
│   │   │   ├── embeddings/    # Embedding provider abstraction
│   │   │   │   ├── base.py
│   │   │   │   ├── openai_embedding.py
│   │   │   │   ├── gemini_embedding.py
│   │   │   │   ├── ollama_embedding.py
│   │   │   │   └── factory.py
│   │   │   └── vectordb/
│   │   │       └── chroma_client.py  # ChromaDB wrapper
│   │   └── models/
│   │       └── resonance.py   # Pydantic request/response models
│   ├── requirements.txt
│   └── .env.example
├── extension/                  # Chrome Extension (Manifest V3)
│   ├── manifest.json
│   ├── background/
│   │   └── service-worker.js  # Core extension logic
│   ├── content/
│   │   └── content-script.js  # Page content extraction
│   ├── popup/                 # Extension popup UI
│   ├── options/               # Settings page
│   └── icons/
├── scripts/                   # Utility scripts
│   ├── seed_test_data.py     # Test data generation
│   └── generate_icons.py     # Icon generation
├── docs/                      # Documentation
└── README.md
```

## Key Technologies

| Technology | Purpose | Version |
|------------|---------|---------|
| Python | Backend language | 3.10+ |
| FastAPI | Web framework | 0.109+ |
| Pydantic | Data validation | 2.5+ |
| ChromaDB | Vector database | 0.4+ |
| OpenAI SDK | LLM/Embedding provider | 1.10+ |
| Anthropic SDK | LLM provider | 0.18+ |
| Google GenAI | LLM/Embedding provider | 0.3+ |
| Chrome Extension | Browser integration | Manifest V3 |

## Common Development Tasks

### Starting the Backend

```bash
cd backend
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
uvicorn app.main:app --reload --port 8000
```

### Running Tests

```bash
cd backend
pytest tests/ -v
```

### Seeding Test Data

```bash
python scripts/seed_test_data.py        # Seed multiple users
python scripts/seed_test_data.py demo   # Demo matching between 2 users
```

### Loading Extension in Chrome

1. Navigate to `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked"
4. Select the `extension/` folder

## Architecture Patterns

### Provider Abstraction (Factory Pattern)

LLM and Embedding providers use the Factory pattern for pluggability:

```python
# Abstract interface
class BaseLLMProvider(ABC):
    @abstractmethod
    async def summarize(self, content: str) -> str: pass
    @abstractmethod
    async def extract_tags(self, content: str) -> List[str]: pass

# Factory creates the appropriate provider
provider = LLMProviderFactory.create(settings)  # Returns OpenAI, Anthropic, etc.
```

### Dependency Injection

FastAPI's `Depends()` is used for injecting services:

```python
@router.post("/sync_mind")
async def sync_mind(
    payload: ScrapedContent,
    chroma: ChromaDBClient = Depends(get_chroma_client),
    llm: BaseLLMProvider = Depends(get_llm_provider),
):
    ...
```

### Chrome Extension Communication

```
Content Script ←→ Service Worker ←→ Backend API
      │                 │
      └── DOM Access    └── Tab tracking, API calls
```

## Configuration

All configuration is in `backend/.env`:

```env
# Provider selection
LLM_PROVIDER=openai          # openai | anthropic | gemini | ollama
EMBEDDING_PROVIDER=openai    # openai | gemini | ollama

# API Keys (set based on provider)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=...

# Matching parameters
SIMILARITY_THRESHOLD=0.75    # 0-1, higher = stricter matching
TIME_WINDOW_HOURS=24         # Only match recent events
MAX_MATCHES=5                # Maximum matches to return
```

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/sync_mind` | POST | Process content, find matches |
| `/api/v1/health` | GET | Health check |
| `/api/v1/config` | GET | Current configuration |
| `/api/v1/stats` | GET | Database statistics |
| `/api/v1/user/{user_id}` | DELETE | Delete user data (GDPR) |

## Code Style Guidelines

- **Python**: Follow PEP 8, use type hints everywhere
- **JavaScript**: ES6+ modules, async/await for Chrome APIs
- **Documentation**: Docstrings for all public functions
- **Error Handling**: Use specific exceptions, never bare `except:`

## Adding a New LLM Provider

1. Create `backend/app/core/llm/newprovider.py`
2. Extend `BaseLLMProvider`
3. Implement `summarize()` and `extract_tags()`
4. Register in `factory.py`
5. Add config options to `config.py`
6. Update `.env.example`

## Adding a New Embedding Provider

Same pattern as LLM providers in `backend/app/core/embeddings/`

## Common Issues

### "Connection refused" to backend
- Backend not running: `uvicorn app.main:app --reload`
- Wrong port: Check extension's API_BASE_URL config

### Extension not capturing content
- Page hasn't reached dwell threshold (30s)
- Some pages block content scripts (banking, etc.)
- Check browser console for errors

### No matches found
- Database empty: Run `seed_test_data.py`
- Similarity threshold too high: Lower in `.env`
- Time window too narrow: Increase `TIME_WINDOW_HOURS`

## Testing Locally with Multiple Users

Since this is a social matching system:

1. **Chrome Profiles**: Create multiple Chrome profiles, each gets unique user ID
2. **Seed Script**: `python scripts/seed_test_data.py` creates synthetic users
3. **User Data Dirs**: `chrome.exe --user-data-dir="C:\temp\user-a"`

## Documentation

- `docs/QUICK_START.md` - **Start here!** Get running in under 10 minutes
- `docs/LIMITATIONS.md` - **Important!** Supported content types, provider constraints
- `docs/RESONANCE_GRAPH_EXPLAINED.md` - What is the "Resonance Graph"? (graph vs vectors)
- `docs/DEVELOPER_GUIDE.md` - Complete developer documentation
- `docs/USER_GUIDE.md` - End user guide with quick start
- `docs/ARCHITECTURE.md` - System architecture deep dive
- `docs/API_REFERENCE.md` - Complete API documentation
- `docs/USE_CASES.md` - 10+ educational use cases
- `docs/TROUBLESHOOTING.md` - Common issues and solutions
- `docs/tutorials/` - Step-by-step technology tutorials

## Key Limitations

- **PDF files NOT supported** - Use HTML versions (e.g., `/abs/` instead of `/pdf/`)
- **Provider defaults to OpenAI** - Must explicitly set `LLM_PROVIDER` and `EMBEDDING_PROVIDER`
- **Embedding dimensions incompatible** - Switching providers requires database reset
- **System env vars override .env** - Check for `OPENAI_API_KEY` in system variables

## Important Files to Know

| File | Purpose |
|------|---------|
| `backend/app/config.py` | All configuration, start here for settings |
| `backend/app/api/routes/resonance.py` | Main API logic |
| `backend/app/core/llm/base.py` | LLM interface definition |
| `backend/app/core/vectordb/chroma_client.py` | Vector DB operations |
| `extension/background/service-worker.js` | Extension core logic |
| `extension/content/content-script.js` | Page content extraction |

## Git Workflow

- Main branch: `main`
- Feature branches: `feature/description`
- Commit messages: Conventional commits (`feat:`, `fix:`, `docs:`)

## Acknowledgements

- **Inspiration**: Inspired by [a16z's "Big Ideas" video on AI in 2026](https://www.youtube.com/watch?v=J6_nNjy3al8&t=333s), specifically [AI as a Relationship Facilitator](https://www.youtube.com/watch?v=J6_nNjy3al8&t=467s) (7:47)
- **Development**: All code and documentation generated by [Claude Code](https://claude.ai/claude-code) powered by [Claude Opus 4.5](https://www.anthropic.com/claude)
- **Naming**: "Resonance Graph" emerged from brainstorming with [Gemini 2.0](https://deepmind.google/technologies/gemini/)

## Contact & Resources

- Plan file: `C:\Users\simon\.claude\plans\staged-tinkering-backus.md`
- Contains: Technology tutorials, architecture docs, implementation plan
