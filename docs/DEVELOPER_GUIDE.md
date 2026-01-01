# Resonance Graph - Complete Developer Guide

**Resonance Graph: The AI Social Graph for Intellectual Connection**

> **Target Audience**: Developers with C/C++/Java experience who are new to Python web development, browser extensions, and AI/LLM applications.

Resonance Graph is an **AI Social Graph** - a system that uses artificial intelligence (LLMs and vector embeddings) to connect people based on their intellectual interests and content consumption patterns.

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Prerequisites & Environment Setup](#2-prerequisites--environment-setup)
3. [Understanding the Technology Stack](#3-understanding-the-technology-stack)
4. [Project Architecture](#4-project-architecture)
5. [Backend Deep Dive](#5-backend-deep-dive)
6. [Chrome Extension Deep Dive](#6-chrome-extension-deep-dive)
7. [How the Pieces Connect](#7-how-the-pieces-connect)
8. [Development Workflow](#8-development-workflow)
9. [Testing Strategies](#9-testing-strategies)
10. [Adding New Features](#10-adding-new-features)
11. [Debugging Guide](#11-debugging-guide)
12. [Code Style & Conventions](#12-code-style--conventions)
13. [Deployment Considerations](#13-deployment-considerations)

---

## 1. Introduction

### What is Resonance Graph?

Resonance Graph is a system that finds people with similar intellectual interests by analyzing what content they consume online. Think of it as a "Shazam for minds" - but instead of identifying songs, it identifies intellectual patterns and connects like-minded people.

### How It Works (High Level)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           THE JOURNEY OF A PAGE VIEW                    │
│                                                                         │
│  1. User reads article     2. Extension detects     3. Content sent     │
│     about AI for 30+          30 second dwell          to backend       │
│     seconds                                                             │
│                                                                         │
│       ┌─────┐                   ┌─────┐                 ┌─────┐         │
│       │ 📖  │ ─────────────────▶│ 🔍  │ ───────────────▶│ 🚀  │         │
│       └─────┘                   └─────┘                 └─────┘         │
│                                                                         │
│  4. LLM summarizes         5. Embedding created     6. Similar users    │
│     the content               (semantic fingerprint)   found in DB      │
│                                                                         │
│       ┌─────┐                   ┌─────┐                 ┌─────┐         │
│       │ 🤖  │ ─────────────────▶│ 📊  │ ───────────────▶│ 👥  │         │
│       └─────┘                   └─────┘                 └─────┘         │
│                                                                         │
│  7. Matches displayed                                                   │
│     in extension popup                                                  │
│                                                                         │
│       ┌─────┐                                                           │
│       │ 🎉  │  "2 people are also exploring AI right now!"              │
│       └─────┘                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### Why These Technologies?

| Technology | Why We Chose It | Alternative You Might Know |
|------------|-----------------|---------------------------|
| **Python** | Excellent AI/ML ecosystem, readable | Java, C++ |
| **FastAPI** | Modern, fast, automatic docs | Spring Boot, Express |
| **Pydantic** | Type-safe data validation | Java Beans, DTOs |
| **ChromaDB** | Easy local vector database | PostgreSQL (but for vectors) |
| **Chrome Extension** | Direct browser integration | Desktop app |

---

## 2. Prerequisites & Environment Setup

### 2.1 Required Software

Before starting, you need to install these tools. Follow each step carefully.

#### Step 1: Install Python 3.10+

**Windows:**
1. Go to https://www.python.org/downloads/
2. Download Python 3.10 or later (NOT Python 2.x)
3. Run the installer
4. **IMPORTANT**: Check "Add Python to PATH" during installation
5. Verify installation:
   ```cmd
   python --version
   # Should show: Python 3.10.x or higher
   ```

**macOS:**
```bash
# Install Homebrew first if you don't have it
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.11

# Verify
python3 --version
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
python3 --version
```

#### Step 2: Install Git

**Windows:**
1. Download from https://git-scm.com/download/win
2. Run installer with default options
3. Verify: Open Command Prompt and type `git --version`

**macOS:**
```bash
brew install git
```

**Linux:**
```bash
sudo apt install git
```

#### Step 3: Install a Code Editor

We recommend **Visual Studio Code** (VS Code):
1. Download from https://code.visualstudio.com/
2. Install recommended extensions:
   - Python (Microsoft)
   - Pylance (Microsoft)
   - Chrome Extension (if available)

#### Step 4: Install Chrome Browser

Download from https://www.google.com/chrome/ if not already installed.

### 2.2 Getting API Keys

You need at least ONE of these API keys. We recommend starting with OpenAI.

#### OpenAI API Key (Recommended for beginners)

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Click on "API Keys" in the left sidebar
4. Click "Create new secret key"
5. Copy the key (starts with `sk-`)
6. **IMPORTANT**: Save it somewhere safe - you can't see it again!

**Cost**: ~$0.01-0.05 per page analyzed (very affordable for testing)

#### Anthropic API Key (Optional)

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create and copy key (starts with `sk-ant-`)

#### Google Gemini API Key (Optional)

1. Go to https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key

#### Ollama (Free, Local - Optional)

If you want to run everything locally without API costs:

1. Go to https://ollama.ai/
2. Download and install for your OS
3. Open terminal and run:
   ```bash
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```
4. No API key needed!

### 2.3 Project Setup

Now let's set up the project. Follow these steps exactly.

#### Step 1: Navigate to Project Directory

```bash
# Open terminal/command prompt
cd path/to/resonance-graph
```

#### Step 2: Create Python Virtual Environment

A virtual environment isolates project dependencies. This is like having a separate "sandbox" for each project.

**Windows (Command Prompt):**
```cmd
cd backend
python -m venv .venv
.venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
```

**How to know it worked:** Your prompt should now show `(.venv)` at the beginning.

#### Step 3: Install Dependencies

```bash
# Make sure you're in the backend/ directory with venv activated
pip install -r requirements.txt
```

This installs all the Python packages the project needs. It may take 2-5 minutes.

#### Step 4: Configure Environment Variables

```bash
# Copy the example configuration
cp .env.example .env

# On Windows:
copy .env.example .env
```

Now edit `.env` with your API key:

```env
# Choose your provider
LLM_PROVIDER=openai
EMBEDDING_PROVIDER=openai

# Add your API key
OPENAI_API_KEY=sk-your-key-here

# Leave other settings as defaults for now
SIMILARITY_THRESHOLD=0.75
TIME_WINDOW_HOURS=24
MAX_MATCHES=5
```

#### Step 5: Start the Backend Server

```bash
uvicorn app.main:app --reload --port 8000
```

**What this command means:**
- `uvicorn` - The server that runs FastAPI
- `app.main:app` - Look in `app/main.py` for the `app` variable
- `--reload` - Automatically restart when code changes
- `--port 8000` - Listen on port 8000

**Success looks like:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx]
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

#### Step 6: Verify Backend is Running

Open your browser and go to: http://localhost:8000/docs

You should see the FastAPI automatic documentation page (Swagger UI).

#### Step 7: Generate Extension Icons

```bash
# From the project root (not backend/)
cd ..
pip install Pillow
python scripts/generate_icons.py
```

#### Step 8: Load the Chrome Extension

1. Open Chrome browser
2. Type `chrome://extensions/` in the address bar
3. Toggle ON "Developer mode" (top right corner)
4. Click "Load unpacked" button
5. Navigate to and select the `extension/` folder
6. You should see "Resonance Graph" in your extensions list

**Troubleshooting:**
- If you see errors about missing icons, make sure Step 7 completed
- If manifest errors appear, check `extension/manifest.json` syntax

---

## 3. Understanding the Technology Stack

This section explains each technology for developers coming from traditional backgrounds.

### 3.1 Python vs C++/Java

#### Key Differences

| Concept | C++/Java | Python |
|---------|----------|--------|
| Compilation | Compile then run | Interpret directly |
| Types | Static (declared) | Dynamic (inferred) |
| Blocks | Curly braces `{}` | Indentation |
| Memory | Manual/GC | Automatic GC |
| Entry point | `main()` function | Module execution |

#### Python Type Hints

Modern Python uses type hints for documentation and IDE support:

```python
# C++ style thinking
# int calculateAge(string birthDate) { ... }

# Python with type hints (what we use)
def calculate_age(birth_date: str) -> int:
    """Calculate age from birth date string."""
    # Implementation here
    return age

# The types are hints, not enforced at runtime
# But IDEs and tools like mypy can check them
```

#### Classes in Python

```python
# Java-style thinking
# public class User {
#     private String name;
#     public User(String name) { this.name = name; }
# }

# Python equivalent
class User:
    def __init__(self, name: str):
        self.name = name  # No private/public keywords

    def greet(self) -> str:
        return f"Hello, {self.name}"  # f-strings for formatting

# Usage
user = User("Alice")
print(user.greet())  # "Hello, Alice"
```

### 3.2 Async/Await (Concurrency)

This is crucial for web applications. Here's the mental model:

**The Problem:**
```
Traditional (Blocking):
Request 1: [====WAIT FOR DB====][process]
Request 2:                              [====WAIT FOR DB====][process]
Request 3:                                                            [====WAIT]...
Total time: Sum of all waits
```

**Async Solution:**
```
Async (Non-Blocking):
Request 1: [start][========WAIT========][finish]
Request 2:    [start][======WAIT======][finish]
Request 3:       [start][====WAIT====][finish]
                   ↑
            While waiting, other requests can start!
Total time: Maximum wait (not sum)
```

**Python syntax:**
```python
# Synchronous (blocking) - DON'T do this in web apps
def get_data():
    response = requests.get("http://api.com")  # Thread is blocked!
    return response.json()

# Asynchronous (non-blocking) - DO this
async def get_data():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://api.com")  # Yields control!
        return response.json()
```

### 3.3 FastAPI Framework

FastAPI is like Spring Boot for Python, but simpler.

**Key concepts:**

1. **Decorators** - The `@app.get("/")` syntax defines routes
2. **Path Parameters** - Variables in the URL path
3. **Query Parameters** - `?key=value` in URL
4. **Request Body** - JSON data in POST requests
5. **Response Model** - Automatic JSON serialization

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

# GET /items/42?detailed=true
@app.get("/items/{item_id}")
def get_item(item_id: int, detailed: bool = False):
    return {"item_id": item_id, "detailed": detailed}

# POST /items with JSON body
@app.post("/items")
def create_item(item: Item):  # FastAPI parses JSON into Item
    return {"created": item.name}
```

### 3.4 Pydantic (Data Validation)

Pydantic is like Java Bean Validation, but automatic based on type hints.

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class User(BaseModel):
    # Required fields
    name: str
    email: str

    # Optional with default
    age: Optional[int] = None

    # Validation constraints
    score: float = Field(ge=0, le=100)  # 0 <= score <= 100
    tags: List[str] = []  # Default empty list

# Usage
user = User(name="Alice", email="a@b.com", score=85)
print(user.model_dump())  # Convert to dictionary
print(user.model_dump_json())  # Convert to JSON string

# Validation happens automatically
try:
    bad_user = User(name="Bob", email="b@c.com", score=150)  # Error! score > 100
except ValidationError as e:
    print(e)  # Shows what went wrong
```

### 3.5 ChromaDB (Vector Database)

Traditional databases store rows and query by column values:
```sql
SELECT * FROM users WHERE age > 30 AND city = 'NYC';
```

Vector databases store arrays of numbers and query by similarity:
```python
# Store a vector
collection.add(
    ids=["doc1"],
    embeddings=[[0.1, 0.2, 0.3, ..., 0.9]],  # 1536 numbers
    metadatas=[{"title": "AI Paper"}]
)

# Find similar vectors
results = collection.query(
    query_embeddings=[[0.1, 0.2, 0.3, ..., 0.9]],
    n_results=5  # Top 5 most similar
)
```

**Why vectors?** AI models convert text to vectors where similar meanings = similar vectors:
```
"I love programming" → [0.8, 0.2, 0.1, ...]
"Coding is my passion" → [0.79, 0.21, 0.11, ...]  ← Very similar!
"I hate vegetables" → [0.1, 0.9, 0.3, ...]  ← Very different!
```

### 3.6 Chrome Extensions (Manifest V3)

A Chrome extension has these parts:

| Component | Purpose | Can Access |
|-----------|---------|------------|
| **manifest.json** | Configuration, permissions | N/A |
| **Service Worker** | Background logic, API calls | Chrome APIs, NOT DOM |
| **Content Script** | Runs in web pages | DOM, limited Chrome APIs |
| **Popup** | UI when clicking icon | Chrome APIs, own DOM |

**Communication pattern:**
```
Web Page DOM ←── Content Script ──→ Service Worker ──→ Backend API
                      │                    │
                      └── Can read page    └── Can make HTTP requests
```

---

## 4. Project Architecture

### 4.1 Directory Structure Explained

```
resonance-graph/
│
├── backend/                      # ═══ PYTHON BACKEND ═══
│   │
│   ├── app/                      # Main application package
│   │   │
│   │   ├── __init__.py          # Makes this a Python package (can be empty)
│   │   │
│   │   ├── main.py              # APPLICATION ENTRY POINT
│   │   │                         # - Creates FastAPI app
│   │   │                         # - Configures CORS
│   │   │                         # - Includes routers
│   │   │
│   │   ├── config.py            # CONFIGURATION
│   │   │                         # - Reads from .env file
│   │   │                         # - Defines all settings
│   │   │                         # - Provider configurations
│   │   │
│   │   ├── api/                  # API Layer
│   │   │   ├── __init__.py
│   │   │   ├── dependencies.py   # Dependency injection setup
│   │   │   │                      # - get_chroma_client()
│   │   │   │                      # - get_llm_provider()
│   │   │   │                      # - get_embedding_provider()
│   │   │   │
│   │   │   └── routes/
│   │   │       ├── __init__.py
│   │   │       └── resonance.py  # MAIN API ENDPOINTS
│   │   │                          # - POST /sync_mind
│   │   │                          # - GET /health
│   │   │                          # - GET /config
│   │   │                          # - GET /stats
│   │   │                          # - DELETE /user/{id}
│   │   │
│   │   ├── core/                 # Core Business Logic
│   │   │   ├── __init__.py
│   │   │   │
│   │   │   ├── llm/              # LLM PROVIDER ABSTRACTION
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py       # Abstract base class (interface)
│   │   │   │   ├── openai_provider.py
│   │   │   │   ├── anthropic_provider.py
│   │   │   │   ├── gemini_provider.py
│   │   │   │   ├── ollama_provider.py
│   │   │   │   └── factory.py    # Creates provider from config
│   │   │   │
│   │   │   ├── embeddings/       # EMBEDDING PROVIDER ABSTRACTION
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py       # Abstract base class
│   │   │   │   ├── openai_embedding.py
│   │   │   │   ├── gemini_embedding.py
│   │   │   │   ├── ollama_embedding.py
│   │   │   │   └── factory.py
│   │   │   │
│   │   │   └── vectordb/         # VECTOR DATABASE
│   │   │       ├── __init__.py
│   │   │       └── chroma_client.py  # ChromaDB wrapper
│   │   │                              # - upsert_event()
│   │   │                              # - query_similar()
│   │   │                              # - delete_user_events()
│   │   │
│   │   └── models/               # DATA MODELS
│   │       ├── __init__.py
│   │       └── resonance.py      # Pydantic models
│   │                              # - ScrapedContent (input)
│   │                              # - SyncMindResponse (output)
│   │                              # - ResonanceMatch
│   │
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Configuration template
│   └── .env                      # Your actual config (git-ignored)
│
├── extension/                    # ═══ CHROME EXTENSION ═══
│   │
│   ├── manifest.json             # EXTENSION CONFIGURATION
│   │                              # - Permissions
│   │                              # - Scripts to load
│   │                              # - Icons
│   │
│   ├── background/
│   │   └── service-worker.js     # CORE EXTENSION LOGIC
│   │                              # - Tab dwell tracking
│   │                              # - API communication
│   │                              # - User ID management
│   │                              # - Badge updates
│   │
│   ├── content/
│   │   └── content-script.js     # PAGE CONTENT EXTRACTION
│   │                              # - DOM traversal
│   │                              # - Noise removal
│   │                              # - Text extraction
│   │
│   ├── popup/                    # POPUP UI
│   │   ├── popup.html            # Structure
│   │   ├── popup.css             # Styling
│   │   └── popup.js              # Behavior
│   │
│   ├── options/                  # SETTINGS PAGE
│   │   ├── options.html
│   │   └── options.js
│   │
│   └── icons/                    # Extension icons
│       ├── icon16.png
│       ├── icon48.png
│       └── icon128.png
│
├── scripts/                      # ═══ UTILITY SCRIPTS ═══
│   ├── seed_test_data.py         # Create test users
│   └── generate_icons.py         # Generate placeholder icons
│
├── docs/                         # ═══ DOCUMENTATION ═══
│   ├── DEVELOPER_GUIDE.md        # This file
│   ├── USER_GUIDE.md
│   ├── ARCHITECTURE.md
│   └── ...
│
├── CLAUDE.md                     # Claude Code instructions
└── README.md                     # Project overview
```

### 4.2 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              COMPLETE DATA FLOW                             │
└─────────────────────────────────────────────────────────────────────────────┘

STEP 1: User browses a web page
═══════════════════════════════════════════════════════════════════════════════

    User opens: https://arxiv.org/paper-about-transformers

    ┌──────────────────────────────────────────────────────────────────────────┐
    │  CHROME BROWSER                                                          │
    │  ┌────────────────────────────────────────────────────────────────────┐  │
    │  │  Web Page: arxiv.org                                               │  │
    │  │  ┌──────────────────────────────────────────────────────────────┐  │  │
    │  │  │  <article>                                                   │  │  │
    │  │  │    The transformer architecture has revolutionized NLP...    │  │  │
    │  │  │    Attention mechanisms allow models to focus on...          │  │  │
    │  │  │  </article>                                                  │  │  │
    │  │  └──────────────────────────────────────────────────────────────┘  │  │
    │  │                                                                    │  │
    │  │  [Content Script Loaded - Waiting]                                 │  │
    │  └────────────────────────────────────────────────────────────────────┘  │
    └──────────────────────────────────────────────────────────────────────────┘


STEP 2: Dwell time tracking (30 seconds)
═══════════════════════════════════════════════════════════════════════════════

    ┌──────────────────────────────────────────────────────────────────────────┐
    │  SERVICE WORKER (Background)                                             │
    │                                                                          │
    │  tabDwellTimes = {                                                       │
    │    tabId: 42,                                                            │
    │    url: "https://arxiv.org/...",                                         │
    │    startTime: 1705312800000,  ← When user opened page                    │
    │    synced: false                                                         │
    │  }                                                                       │
    │                                                                          │
    │  Every 5 seconds:                                                        │
    │    currentTime - startTime = 30000ms (30 seconds)                        │
    │    30 seconds >= THRESHOLD (30 seconds) ✓                                │
    │    → TRIGGER SYNC!                                                       │
    └──────────────────────────────────────────────────────────────────────────┘


STEP 3: Content extraction
═══════════════════════════════════════════════════════════════════════════════

    ┌───────────────────┐         ┌───────────────────────────────────────────┐
    │  SERVICE WORKER   │ ──────▶ │  CONTENT SCRIPT                           │
    │                   │ message │                                           │
    │  "getContent"     │         │  1. Find main content:                    │
    └───────────────────┘         │     document.querySelector('article')     │
                                  │                                           │
                                  │  2. Remove noise:                         │
                                  │     - <nav>, <footer>, <script>           │
                                  │     - .advertisement, .sidebar            │
                                  │                                           │
                                  │  3. Extract text:                         │
                                  │     "The transformer architecture..."     │
                                  │                                           │
    ┌───────────────────┐         │  4. Return to service worker              │
    │  SERVICE WORKER   │ ◀────── │                                           │
    │                   │ response│                                           │
    │  {                │         └───────────────────────────────────────────┘
    │    text: "...",   │
    │    title: "...",  │
    │    url: "..."     │
    │  }                │
    └───────────────────┘


STEP 4: API call to backend
═══════════════════════════════════════════════════════════════════════════════

    SERVICE WORKER                                    FASTAPI BACKEND
    ┌─────────────────┐                              ┌─────────────────┐
    │                 │   POST /api/v1/sync_mind     │                 │
    │  fetch(         │ ────────────────────────────▶│  @router.post() │
    │    url,         │                              │                 │
    │    {            │   Request Body:              │                 │
    │      method:    │   {                          │                 │
    │        'POST',  │     "user_id": "abc-123",    │                 │
    │      body: JSON │     "url": "https://...",    │                 │
    │    }            │     "raw_text": "The trans.."│                 │
    │  )              │     "dwell_time_seconds": 35 │                 │
    │                 │   }                          │                 │
    └─────────────────┘                              └─────────────────┘


STEP 5: Backend processing pipeline
═══════════════════════════════════════════════════════════════════════════════

    ┌─────────────────────────────────────────────────────────────────────────┐
    │  FASTAPI BACKEND - /api/v1/sync_mind                                    │
    │                                                                         │
    │  INPUT: raw_text = "The transformer architecture has revolutionized..." │
    │                                                                         │
    │  ┌───────────────────────────────────────────────────────────────────┐  │
    │  │ STEP 5a: SUMMARIZE (LLM Provider)                                 │  │
    │  │                                                                   │  │
    │  │  Prompt: "Summarize this content in 2-3 sentences..."             │  │
    │  │                                                                   │  │
    │  │  OpenAI API Call:                                                 │  │
    │  │    model: "gpt-4o-mini"                                           │  │
    │  │    messages: [system prompt, user content]                        │  │
    │  │                                                                   │  │
    │  │  OUTPUT: summary = "A research paper introducing the Transformer  │  │
    │  │          architecture that uses self-attention mechanisms for     │  │
    │  │          parallel sequence processing in NLP tasks."              │  │
    │  └───────────────────────────────────────────────────────────────────┘  │
    │                              │                                          │
    │                              ▼                                          │
    │  ┌───────────────────────────────────────────────────────────────────┐  │
    │  │ STEP 5b: EXTRACT TAGS (LLM Provider)                              │  │
    │  │                                                                   │  │
    │  │  Prompt: "Extract 5 topic tags from this content..."              │  │
    │  │                                                                   │  │
    │  │  OUTPUT: tags = ["AI", "Transformers", "NLP", "Deep Learning",    │  │
    │  │                  "Attention Mechanism"]                           │  │
    │  └───────────────────────────────────────────────────────────────────┘  │
    │                              │                                          │
    │                              ▼                                          │
    │  ┌───────────────────────────────────────────────────────────────────┐  │
    │  │ STEP 5c: GENERATE EMBEDDING (Embedding Provider)                  │  │
    │  │                                                                   │  │
    │  │  Input: summary text                                              │  │
    │  │                                                                   │  │
    │  │  OpenAI Embedding API:                                            │  │
    │  │    model: "text-embedding-3-small"                                │  │
    │  │    input: "A research paper introducing the Transformer..."       │  │
    │  │                                                                   │  │
    │  │  OUTPUT: embedding = [0.023, -0.145, 0.892, ..., 0.034]           │  │
    │  │          (1536 floating-point numbers)                            │  │
    │  └───────────────────────────────────────────────────────────────────┘  │
    │                              │                                          │
    │                              ▼                                          │
    │  ┌───────────────────────────────────────────────────────────────────┐  │
    │  │ STEP 5d: STORE IN CHROMADB                                        │  │
    │  │                                                                   │  │
    │  │  collection.upsert(                                               │  │
    │  │    id: "event-uuid-12345",                                        │  │
    │  │    embedding: [0.023, -0.145, ...],                               │  │
    │  │    metadata: {                                                    │  │
    │  │      user_id: "abc-123",                                          │  │
    │  │      source_url: "https://arxiv.org/...",                         │  │
    │  │      content_summary: "A research paper...",                      │  │
    │  │      context_tags: "AI,Transformers,NLP,...",                     │  │
    │  │      timestamp: "2024-01-15T10:30:00Z"                            │  │
    │  │    }                                                              │  │
    │  │  )                                                                │  │
    │  └───────────────────────────────────────────────────────────────────┘  │
    │                              │                                          │
    │                              ▼                                          │
    │  ┌───────────────────────────────────────────────────────────────────┐  │
    │  │ STEP 5e: FIND SIMILAR USERS                                       │  │
    │  │                                                                   │  │
    │  │  collection.query(                                                │  │
    │  │    query_embedding: [0.023, -0.145, ...],                         │  │
    │  │    n_results: 5,                                                  │  │
    │  │    where: {                                                       │  │
    │  │      user_id != "abc-123",        # Not self                      │  │
    │  │      timestamp >= "24 hours ago"  # Recent only                   │  │
    │  │    }                                                              │  │
    │  │  )                                                                │  │
    │  │                                                                   │  │
    │  │  ChromaDB calculates cosine similarity:                           │  │
    │  │    similarity(query, doc1) = 0.92  ← Above threshold!             │  │
    │  │    similarity(query, doc2) = 0.45  ← Below 0.75 threshold         │  │
    │  │                                                                   │  │
    │  │  OUTPUT: matches = [                                              │  │
    │  │    {user_id: "xyz-789", similarity: 0.92, summary: "..."}         │  │
    │  │  ]                                                                │  │
    │  └───────────────────────────────────────────────────────────────────┘  │
    └─────────────────────────────────────────────────────────────────────────┘


STEP 6: Response back to extension
═══════════════════════════════════════════════════════════════════════════════

    FASTAPI BACKEND                                   SERVICE WORKER
    ┌─────────────────┐                              ┌─────────────────┐
    │                 │   HTTP 200 Response          │                 │
    │  return         │ ────────────────────────────▶│  response.json()│
    │  SyncMind       │                              │                 │
    │  Response(...)  │   {                          │  Store in       │
    │                 │     "success": true,         │  chrome.storage │
    │                 │     "event_id": "...",       │                 │
    │                 │     "resonating_users": [    │  Update badge   │
    │                 │       {                      │  to show "1"    │
    │                 │         "user_id": "xyz..",  │                 │
    │                 │         "similarity": 0.92,  │                 │
    │                 │         "summary": "..."     │                 │
    │                 │       }                      │                 │
    │                 │     ],                       │                 │
    │                 │     "content_summary": "..", │                 │
    │                 │     "context_tags": [...]    │                 │
    │                 │   }                          │                 │
    └─────────────────┘                              └─────────────────┘


STEP 7: Display in popup
═══════════════════════════════════════════════════════════════════════════════

    User clicks extension icon → Popup opens

    ┌─────────────────────────────────────────────┐
    │  RESONANCE GRAPH                     [●]    │
    │─────────────────────────────────────────────│
    │                                             │
    │  Current Page                               │
    │  ┌─────────────────────────────────────┐   │
    │  │ Attention Is All You Need           │   │
    │  │ [AI] [Transformers] [NLP]           │   │
    │  └─────────────────────────────────────┘   │
    │                                             │
    │  Resonating Minds (1)                       │
    │  ┌─────────────────────────────────────┐   │
    │  │ ████████████████████████ 92% match  │   │
    │  │ "A technical analysis of GPT-4..."  │   │
    │  │ openai.com/research/gpt4            │   │
    │  └─────────────────────────────────────┘   │
    │                                             │
    │  Someone else is exploring AI right now!   │
    └─────────────────────────────────────────────┘
```

---

## 5. Backend Deep Dive

### 5.1 Entry Point: main.py

```python
# backend/app/main.py - ANNOTATED

"""
This is the first file that runs when you start the server.
It creates the FastAPI application and configures everything.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.api.routes import resonance_router

# Get settings (reads from .env file)
settings = get_settings()

# Create the FastAPI application
# This is similar to creating a Spring Application in Java
app = FastAPI(
    title=settings.app_name,
    description="A semantic social graph...",
    version="0.1.0",
    debug=settings.debug,
)

# Configure CORS (Cross-Origin Resource Sharing)
# This allows the Chrome extension to make requests to this server
# Without CORS, browsers block requests from different origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "chrome-extension://*",  # Allow Chrome extensions
        "http://localhost:*",    # Allow local development
        "*",                     # Allow all (for MVP - tighten in production)
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Include routers (like adding controllers in Spring)
# This adds all the /api/v1/... endpoints
app.include_router(resonance_router)

# Root endpoint - just returns basic info
@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": "0.1.0",
        "docs": "/docs",       # Swagger UI URL
        "health": "/api/v1/health",
    }

# This part only runs if you execute this file directly
# (not when imported as a module)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",  # Module:variable
        host="0.0.0.0",  # Listen on all interfaces
        port=8000,
        reload=settings.debug,  # Auto-reload on code changes
    )
```

### 5.2 Configuration: config.py

```python
# backend/app/config.py - ANNOTATED

"""
Configuration management using Pydantic Settings.
This reads from environment variables and .env file.
"""

from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    All configuration options for the application.
    Values are read from environment variables automatically.

    For example:
        LLM_PROVIDER=openai in .env
        becomes
        settings.llm_provider = "openai"
    """

    # Application settings
    app_name: str = "Resonance Graph"
    debug: bool = False

    # Provider selection
    # Literal[] restricts to specific values (like an enum)
    llm_provider: Literal["openai", "anthropic", "gemini", "ollama"] = "openai"
    embedding_provider: Literal["openai", "gemini", "ollama"] = "openai"

    # API Keys (optional - depends on provider)
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""

    # Ollama settings (for local LLM)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    ollama_embedding_model: str = "nomic-embed-text"

    # Matching parameters
    similarity_threshold: float = 0.75  # 0-1, higher = stricter
    time_window_hours: int = 24
    max_matches: int = 5

    # ChromaDB settings
    chroma_persist_directory: str = "./chroma_data"
    chroma_collection_name: str = "resonance_events"

    class Config:
        # Tell Pydantic to read from .env file
        env_file = ".env"
        env_file_encoding = "utf-8"


# @lru_cache() caches the result - only creates Settings once
# This is a simple form of the Singleton pattern
@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

### 5.3 The Main Endpoint: resonance.py

```python
# backend/app/api/routes/resonance.py - ANNOTATED (key parts)

@router.post("/sync_mind", response_model=SyncMindResponse)
async def sync_mind(
    payload: ScrapedContent,  # FastAPI parses JSON into this
    chroma: ChromaDBClient = Depends(get_chroma_client),    # Injected
    llm: BaseLLMProvider = Depends(get_llm_provider),       # Injected
    embedder: BaseEmbeddingProvider = Depends(get_embedding_provider),
    settings: Settings = Depends(get_settings),
):
    """
    Main endpoint: Process content and find resonating users.

    This function:
    1. Takes scraped content from the browser extension
    2. Summarizes it using an LLM
    3. Extracts topic tags
    4. Creates a vector embedding
    5. Stores in the database
    6. Finds similar users
    7. Returns matches
    """
    try:
        # Step 1: Summarize the content using LLM
        # The LLM provider is abstracted - could be OpenAI, Claude, etc.
        summary = await llm.summarize(payload.raw_text)

        # Step 2: Extract topic tags
        tags = await llm.extract_tags(payload.raw_text)

        # Step 3: Generate embedding from summary
        # This creates a 1536-dimensional vector (for OpenAI)
        embedding = await embedder.embed(summary)

        # Step 4: Create unique event ID and store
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

        # Step 5: Find similar users (excluding self)
        matches = chroma.query_similar(
            embedding=embedding,
            user_id=payload.user_id,
            time_window_hours=settings.time_window_hours,
            top_k=settings.max_matches,
            similarity_threshold=settings.similarity_threshold,
        )

        # Step 6: Build response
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
        # In production, you'd log this properly
        raise HTTPException(
            status_code=500,
            detail=f"Error processing content: {str(e)}"
        )
```

### 5.4 Provider Pattern: LLM Abstraction

This is a key design pattern in the project - the Factory Pattern with Abstract Base Classes.

```python
# backend/app/core/llm/base.py

from abc import ABC, abstractmethod
from typing import List

class BaseLLMProvider(ABC):
    """
    Abstract interface for LLM providers.

    This is like a Java interface - it defines WHAT methods must exist
    but not HOW they work. Each provider implements its own version.
    """

    @abstractmethod
    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Generate a summary of the content."""
        pass  # No implementation - subclasses must provide it

    @abstractmethod
    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract topic tags from content."""
        pass

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        pass
```

```python
# backend/app/core/llm/openai_provider.py

from openai import AsyncOpenAI
from app.core.llm.base import BaseLLMProvider

class OpenAIProvider(BaseLLMProvider):
    """OpenAI implementation of the LLM provider."""

    def __init__(self, settings):
        # Create the OpenAI client
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Use OpenAI to summarize content."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "Summarize in 2-3 sentences..."
                },
                {
                    "role": "user",
                    "content": content[:10000]  # Truncate if too long
                }
            ],
            max_tokens=max_tokens,
            temperature=0.3,  # Lower = more deterministic
        )
        return response.choices[0].message.content.strip()

    # ... other methods
```

```python
# backend/app/core/llm/factory.py

class LLMProviderFactory:
    """
    Factory that creates the appropriate provider based on configuration.

    This pattern allows easy switching between providers without
    changing any other code.
    """

    _providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
    }

    @classmethod
    def create(cls, settings) -> BaseLLMProvider:
        provider_name = settings.llm_provider.lower()

        if provider_name not in cls._providers:
            raise ValueError(f"Unknown provider: {provider_name}")

        # Get the class and instantiate it
        provider_class = cls._providers[provider_name]
        return provider_class(settings)
```

**Why this pattern?**
```
Without abstraction:              With abstraction:

if provider == "openai":          provider = Factory.create(settings)
    openai.summarize(...)         provider.summarize(text)  # Works for ANY provider
elif provider == "anthropic":
    anthropic.summarize(...)      # To add a new provider:
elif provider == "gemini":        # 1. Create NewProvider class
    gemini.summarize(...)         # 2. Add to factory
# ... scattered everywhere        # 3. Done! No other changes needed
```

---

## 6. Chrome Extension Deep Dive

### 6.1 Understanding Manifest V3

The manifest.json file is like a configuration file that tells Chrome about your extension.

```json
{
  "manifest_version": 3,       // Must be 3 (V2 is deprecated)
  "name": "Resonance Graph",
  "version": "0.1.0",

  // Permissions the extension needs
  "permissions": [
    "storage",    // chrome.storage API (save data locally)
    "tabs",       // chrome.tabs API (get current tab info)
    "alarms",     // chrome.alarms API (scheduled tasks)
    "activeTab"   // Access to current tab when user clicks extension
  ],

  // URLs the extension can make requests to
  "host_permissions": [
    "http://localhost:8000/*"
  ],

  // Background script (runs independently of pages)
  "background": {
    "service_worker": "background/service-worker.js",
    "type": "module"  // Enable ES6 imports
  },

  // Scripts that run in web pages
  "content_scripts": [
    {
      "matches": ["https://*/*", "http://*/*"],  // All web pages
      "js": ["content/content-script.js"],
      "run_at": "document_idle"  // After page loads
    }
  ],

  // Popup UI when clicking the extension icon
  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": { ... }
  }
}
```

### 6.2 Service Worker Explained

```javascript
// extension/background/service-worker.js - ANNOTATED KEY PARTS

/**
 * SERVICE WORKER LIFECYCLE
 *
 * Unlike traditional background scripts, service workers:
 * 1. Can be terminated at any time to save resources
 * 2. Wake up on events (tab changes, alarms, messages)
 * 3. Cannot store state in variables between wake-ups
 * 4. Must use chrome.storage for persistence
 */

// Configuration
const CONFIG = {
  API_BASE_URL: 'http://localhost:8000/api/v1',
  DWELL_THRESHOLD_SECONDS: 30,  // Minimum time before syncing
  CHECK_INTERVAL_SECONDS: 5,     // How often to check dwell time
};

// This Map will be lost when service worker sleeps!
// For important state, use chrome.storage instead
const tabDwellTimes = new Map();

/**
 * Generate a UUID (like java.util.UUID.randomUUID())
 */
function generateUUID() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

/**
 * Get or create user ID - persisted in chrome.storage
 */
async function getUserId() {
  const result = await chrome.storage.local.get(['userId']);
  if (result.userId) {
    return result.userId;
  }

  // First time - create new ID
  const newUserId = generateUUID();
  await chrome.storage.local.set({ userId: newUserId });
  return newUserId;
}

/**
 * Send content to backend for processing
 *
 * This is the main function that communicates with FastAPI
 */
async function syncMind(tabId, url, title) {
  try {
    // Ask content script for page content
    // chrome.tabs.sendMessage sends TO the content script
    let content;
    try {
      content = await chrome.tabs.sendMessage(tabId, { action: 'getContent' });
    } catch (e) {
      console.log('Could not get content:', e.message);
      return null;
    }

    // Build the payload for the API
    const payload = {
      user_id: await getUserId(),
      url: url,
      title: title || content.title,
      raw_text: content.text,
      dwell_time_seconds: getDwellTime(tabId),
      timestamp: new Date().toISOString(),
    };

    // Make the API call
    const response = await fetch(`${CONFIG.API_BASE_URL}/sync_mind`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const result = await response.json();

    // Store result and update badge
    await storeResonanceResult(result, url, title);
    updateBadge(result.resonating_users?.length || 0);

    return result;
  } catch (error) {
    console.error('Error syncing:', error);
    return null;
  }
}

/**
 * EVENT LISTENERS
 *
 * These are the "wake up" triggers for the service worker.
 * Chrome will start the service worker when these events fire.
 */

// Extension installed or updated
chrome.runtime.onInstalled.addListener(async (details) => {
  console.log('Extension installed:', details.reason);
  await getUserId();  // Generate ID on first install

  // Set up periodic alarm (since we can't use setInterval)
  chrome.alarms.create('checkDwellTimes', {
    periodInMinutes: CONFIG.CHECK_INTERVAL_SECONDS / 60,
  });
});

// Alarm triggered
chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name === 'checkDwellTimes') {
    await checkDwellTimes();  // Check if any tab hit threshold
  }
});

// Tab switched
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  const tab = await chrome.tabs.get(activeInfo.tabId);
  startTrackingTab(activeInfo.tabId, tab.url);
});

// Page loaded
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete') {
    startTrackingTab(tabId, tab.url);
  }
});

// Message from content script or popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  // Handle different message types
  if (message.action === 'getStatus') {
    // Popup wants current status
    chrome.storage.local.get(['userId', 'latestResonance'])
      .then(data => sendResponse(data));
    return true;  // Keep channel open for async response
  }

  if (message.action === 'manualSync') {
    // User clicked "Sync Now" in popup
    chrome.tabs.query({ active: true, currentWindow: true })
      .then(async (tabs) => {
        const result = await syncMind(tabs[0].id, tabs[0].url, tabs[0].title);
        sendResponse(result);
      });
    return true;
  }
});
```

### 6.3 Content Script Explained

```javascript
// extension/content/content-script.js - ANNOTATED

/**
 * CONTENT SCRIPT CONTEXT
 *
 * This script runs IN the web page, so it can:
 * - Access the DOM (document, window)
 * - Read page content
 *
 * But it CANNOT:
 * - Access most Chrome APIs (only chrome.runtime for messaging)
 * - Access the extension's other scripts directly
 *
 * Think of it as a "spy" injected into web pages.
 */

// Selectors to EXCLUDE from content extraction
const EXCLUDED_SELECTORS = [
  'script', 'style', 'noscript',  // Not content
  'nav', 'header', 'footer',       // Navigation
  '.sidebar', '.advertisement',    // Noise
];

// Selectors that likely contain main content
const CONTENT_SELECTORS = [
  'article',           // Semantic article tag
  '[role="main"]',     // ARIA main content
  'main',              // Semantic main tag
  '.post-content',     // Common blog class
  '.article-content',
];

/**
 * Extract readable text from the page
 */
function getPageContent() {
  try {
    // Try to find main content first
    let mainElement = null;
    for (const selector of CONTENT_SELECTORS) {
      mainElement = document.querySelector(selector);
      if (mainElement) break;
    }

    // Fall back to body
    const element = mainElement || document.body;

    // Clone to avoid modifying the actual page
    const clone = element.cloneNode(true);

    // Remove noise elements
    EXCLUDED_SELECTORS.forEach(selector => {
      clone.querySelectorAll(selector).forEach(el => el.remove());
    });

    // Get text content
    let text = clone.innerText || '';
    text = text.replace(/\s+/g, ' ').trim();  // Normalize whitespace

    // Truncate if too long
    const MAX_LENGTH = 15000;
    if (text.length > MAX_LENGTH) {
      text = text.substring(0, MAX_LENGTH) + '...';
    }

    return {
      success: true,
      url: window.location.href,
      title: document.title,
      text: text,
    };
  } catch (error) {
    return {
      success: false,
      error: error.message,
    };
  }
}

/**
 * MESSAGE LISTENER
 *
 * The service worker communicates with us via messages.
 * We listen and respond.
 */
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getContent') {
    // Service worker wants page content
    const content = getPageContent();
    sendResponse(content);
    return true;  // Keep channel open
  }

  if (request.action === 'ping') {
    // Health check
    sendResponse({ alive: true });
    return true;
  }
});

// Log that we loaded (for debugging)
console.log('[Resonance] Content script loaded on:', window.location.href);
```

---

## 7. How the Pieces Connect

### 7.1 Communication Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        COMPONENT COMMUNICATION                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              CHROME BROWSER                                 │
│                                                                             │
│   ┌───────────────┐                         ┌───────────────────────────┐   │
│   │    POPUP      │                         │     SERVICE WORKER        │   │
│   │   (popup.js)  │◀───────────────────────▶│  (service-worker.js)      │   │
│   │               │  chrome.runtime         │                           │   │
│   │ • Show UI     │  .sendMessage()         │  • Track dwell time       │   │
│   │ • Display     │                         │  • Make API calls         │   │
│   │   matches     │                         │  • Store results          │   │
│   └───────────────┘                         │  • Update badge           │   │
│                                             └─────────────┬─────────────┘   │
│                                                           │                 │
│                                             chrome.tabs   │                 │
│                                             .sendMessage()│                 │
│                                                           │                 │
│                                                           ▼                 │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                         WEB PAGE                                    │   │
│   │  ┌───────────────────────────────────────────────────────────────┐  │   │
│   │  │  CONTENT SCRIPT (content-script.js)                           │  │   │
│   │  │                                                               │  │   │
│   │  │  • Runs in page context                                       │  │   │
│   │  │  • Can access DOM                                             │  │   │
│   │  │  • Extracts page content                                      │  │   │
│   │  │  • Responds to messages from service worker                   │  │   │
│   │  └───────────────────────────────────────────────────────────────┘  │   │
│   │                                                                     │   │
│   │  <html>                                                             │   │
│   │    <body>                                                           │   │
│   │      <article>Actual page content...</article>                      │   │
│   │    </body>                                                          │   │
│   │  </html>                                                            │   │
│   └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ HTTP (fetch)
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           FASTAPI BACKEND                                   │
│                        (http://localhost:8000)                              │
│                                                                             │
│   ┌───────────────────────────────────────────────────────────────────────┐ │
│   │  POST /api/v1/sync_mind                                               │ │
│   │                                                                       │ │
│   │  1. Receive JSON payload                                              │ │
│   │  2. Call LLM Provider → Summarize                                     │ │
│   │  3. Call LLM Provider → Extract Tags                                  │ │
│   │  4. Call Embedding Provider → Generate Vector                         │ │
│   │  5. Store in ChromaDB                                                 │ │
│   │  6. Query ChromaDB for similar users                                  │ │
│   │  7. Return matches                                                    │ │
│   └───────────────────────────────────────────────────────────────────────┘ │
│                                      │                                      │
│                                      ▼                                      │
│   ┌───────────────────────────────────────────────────────────────────────┐ │
│   │  ChromaDB (./chroma_data/)                                            │ │
│   │                                                                       │ │
│   │  Collection: resonance_events                                         │ │
│   │  ┌────────────────────────────────────────────────────────────────┐   │ │
│   │  │ ID       │ Embedding        │ Metadata                        │   │ │
│   │  ├──────────┼──────────────────┼─────────────────────────────────┤   │ │
│   │  │ event-1  │ [0.1, 0.2, ...]  │ {user_id, url, summary, tags}   │   │ │
│   │  │ event-2  │ [0.3, 0.1, ...]  │ {user_id, url, summary, tags}   │   │ │
│   │  └──────────┴──────────────────┴─────────────────────────────────┘   │ │
│   └───────────────────────────────────────────────────────────────────────┘ │
│                                                                             │
│                                      │                                      │
│                                      ▼                                      │
│   ┌───────────────────────────────────────────────────────────────────────┐ │
│   │  External APIs (based on provider)                                    │ │
│   │                                                                       │ │
│   │  • OpenAI API (api.openai.com)                                        │ │
│   │  • Anthropic API (api.anthropic.com)                                  │ │
│   │  • Google Gemini API (generativelanguage.googleapis.com)              │ │
│   │  • Ollama (localhost:11434)                                           │ │
│   └───────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 7.2 Data Structures

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         KEY DATA STRUCTURES                                 │
└─────────────────────────────────────────────────────────────────────────────┘

REQUEST TO BACKEND (ScrapedContent)
═══════════════════════════════════════════════════════════════════════════════

{
  "user_id": "abc-123-uuid-456",          // Browser-generated UUID
  "url": "https://arxiv.org/abs/1706",    // Page URL
  "title": "Attention Is All You Need",   // Page title
  "raw_text": "The dominant sequence...", // Extracted content (up to 15KB)
  "dwell_time_seconds": 45,               // How long user was on page
  "timestamp": "2024-01-15T10:30:00Z"     // ISO 8601 timestamp
}


RESPONSE FROM BACKEND (SyncMindResponse)
═══════════════════════════════════════════════════════════════════════════════

{
  "success": true,
  "event_id": "event-uuid-789",
  "content_summary": "A seminal paper introducing the Transformer...",
  "context_tags": ["AI", "Transformers", "NLP", "Deep Learning"],
  "resonating_users": [
    {
      "user_id": "xyz-other-user",
      "source_url": "https://openai.com/gpt4",
      "content_summary": "Technical analysis of GPT-4...",
      "similarity": 0.92,
      "context_tags": "AI,GPT,LLM"
    }
  ]
}


CHROMADB STORAGE
═══════════════════════════════════════════════════════════════════════════════

Collection: "resonance_events"

Each document has:
  - id: Unique event identifier
  - embedding: 1536-dimensional vector (for OpenAI)
  - metadata: Dictionary with:
      - user_id: Who created this event
      - source_url: What page they were reading
      - content_summary: LLM-generated summary
      - context_tags: Comma-separated tags
      - timestamp: When this happened
      - title: Page title
      - dwell_time: Seconds spent on page


CHROME STORAGE (chrome.storage.local)
═══════════════════════════════════════════════════════════════════════════════

{
  "userId": "abc-123-uuid-456",           // User's unique ID

  "latestResonance": {                    // Most recent sync result
    "timestamp": "2024-01-15T10:30:00Z",
    "url": "https://...",
    "title": "...",
    "summary": "...",
    "tags": ["AI", "..."],
    "matches": [...]
  },

  "resonanceHistory": [                   // Last 50 syncs
    { /* Same structure as latestResonance */ },
    ...
  ],

  "settings": {                           // User settings
    "apiUrl": "http://localhost:8000/api/v1",
    "dwellThreshold": 30
  }
}
```

---

## 8. Development Workflow

### 8.1 Day-to-Day Development

#### Starting Your Development Session

```bash
# 1. Open terminal in project directory
cd path/to/resonance-graph

# 2. Activate Python virtual environment
cd backend
source .venv/bin/activate  # macOS/Linux
# or
.venv\Scripts\activate     # Windows

# 3. Start the backend server
uvicorn app.main:app --reload --port 8000

# 4. Open another terminal for other tasks
# The --reload flag means changes auto-restart the server
```

#### Making Backend Changes

1. Edit the Python file
2. Save the file
3. Uvicorn automatically restarts (watch the terminal)
4. Test your changes via:
   - Browser: http://localhost:8000/docs (Swagger UI)
   - curl: `curl http://localhost:8000/api/v1/health`
   - Python: `python scripts/seed_test_data.py demo`

#### Making Extension Changes

1. Edit the JavaScript file
2. Save the file
3. Go to `chrome://extensions/`
4. Find Resonance Graph and click the refresh icon (↻)
5. If changing manifest.json, you may need to "Remove" and "Load unpacked" again

### 8.2 Common Development Tasks

#### Adding a Console Log (Debugging)

**Backend (Python):**
```python
# In any Python file
print(f"Debug: variable = {variable}")

# Or use the logging module
import logging
logging.info(f"Processing request for user: {user_id}")
```

**Extension (JavaScript):**
```javascript
// In service worker or content script
console.log('[Resonance] Debug:', variable);

// View logs:
// - Service worker: chrome://extensions → Inspect views: service worker
// - Content script: Open DevTools on any page → Console tab
```

#### Checking What's in ChromaDB

```python
# Create a file: scripts/inspect_db.py

import chromadb

client = chromadb.PersistentClient(path="./backend/chroma_data")
collection = client.get_collection("resonance_events")

# Count documents
print(f"Total events: {collection.count()}")

# Get all documents
results = collection.get(include=["metadatas", "documents"])
for i, meta in enumerate(results["metadatas"]):
    print(f"\nEvent {i+1}:")
    print(f"  User: {meta.get('user_id', 'N/A')[:20]}...")
    print(f"  URL: {meta.get('source_url', 'N/A')[:50]}...")
    print(f"  Tags: {meta.get('context_tags', 'N/A')}")
```

#### Clearing the Database

```python
# scripts/clear_db.py

import chromadb
import shutil
import os

# Option 1: Delete specific collection
client = chromadb.PersistentClient(path="./backend/chroma_data")
client.delete_collection("resonance_events")

# Option 2: Delete entire database directory
# shutil.rmtree("./backend/chroma_data", ignore_errors=True)

print("Database cleared!")
```

---

## 9. Testing Strategies

### 9.1 Testing the Backend

#### Manual Testing with Swagger UI

1. Go to http://localhost:8000/docs
2. Click on `POST /api/v1/sync_mind`
3. Click "Try it out"
4. Enter test data:
```json
{
  "user_id": "test-user-123",
  "url": "https://example.com/test",
  "title": "Test Article",
  "raw_text": "This is a test article about artificial intelligence and machine learning. It discusses how transformers have revolutionized natural language processing.",
  "dwell_time_seconds": 60,
  "timestamp": "2024-01-15T10:30:00Z"
}
```
5. Click "Execute"
6. Check the response

#### Automated Testing with pytest

```python
# tests/test_api.py

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_sync_mind_endpoint():
    payload = {
        "user_id": "test-user",
        "url": "https://test.com",
        "title": "Test",
        "raw_text": "Test content about AI...",
        "dwell_time_seconds": 30,
        "timestamp": "2024-01-15T10:00:00Z"
    }
    response = client.post("/api/v1/sync_mind", json=payload)
    assert response.status_code == 200
    assert response.json()["success"] == True
```

Run tests:
```bash
cd backend
pip install pytest pytest-asyncio
pytest tests/ -v
```

### 9.2 Testing the Extension

#### Manual Testing Checklist

1. **Installation Test**
   - [ ] Extension loads without errors
   - [ ] Icon appears in toolbar
   - [ ] Popup opens when clicking icon

2. **Content Extraction Test**
   - [ ] Visit a news article
   - [ ] Open DevTools (F12) → Console
   - [ ] Look for "[Resonance] Content script loaded"
   - [ ] Type in console: `chrome.runtime.sendMessage({action: 'ping'})`

3. **Dwell Time Test**
   - [ ] Visit a page
   - [ ] Wait 30+ seconds
   - [ ] Check backend logs for incoming request

4. **Matching Test**
   - [ ] Run `python scripts/seed_test_data.py`
   - [ ] Visit an AI-related article
   - [ ] Wait 30 seconds
   - [ ] Click extension icon
   - [ ] Verify matches appear

### 9.3 Testing Multiple Users Locally

Since this is a social matching system, you need multiple "users" to test matching.

#### Option 1: Chrome Profiles

```
1. Click your profile icon in Chrome (top right)
2. Click "Add"
3. Create "Test User A" profile
4. Create "Test User B" profile
5. Load extension in BOTH profiles
6. In Profile A: Visit AI article, wait 30s
7. In Profile B: Visit similar AI article, wait 30s
8. Check if they match!
```

#### Option 2: Seed Script

```bash
# This creates synthetic users in the database
python scripts/seed_test_data.py

# Demo mode shows matching in action
python scripts/seed_test_data.py demo
```

#### Option 3: Separate Chrome Instances

```bash
# Terminal 1: Chrome with User A data
chrome.exe --user-data-dir="C:\temp\chrome-user-a"

# Terminal 2: Chrome with User B data
chrome.exe --user-data-dir="C:\temp\chrome-user-b"
```

---

## 10. Adding New Features

### 10.1 Adding a New LLM Provider

Let's say you want to add support for a new LLM called "NewAI".

**Step 1: Create the provider file**

```python
# backend/app/core/llm/newai_provider.py

from typing import List
from app.core.llm.base import BaseLLMProvider
from app.config import Settings

class NewAIProvider(BaseLLMProvider):
    """NewAI implementation of LLM provider."""

    def __init__(self, settings: Settings):
        # Initialize the NewAI client
        self.api_key = settings.newai_api_key
        self.model = settings.newai_model
        # Initialize client library...

    async def summarize(self, content: str, max_tokens: int = 500) -> str:
        """Summarize using NewAI."""
        # Call NewAI API
        response = await newai_client.generate(
            prompt=f"Summarize: {content}",
            max_tokens=max_tokens
        )
        return response.text

    async def extract_tags(self, content: str, max_tags: int = 5) -> List[str]:
        """Extract tags using NewAI."""
        # Implementation...
        pass

    @property
    def provider_name(self) -> str:
        return "newai"
```

**Step 2: Add to factory**

```python
# backend/app/core/llm/factory.py

from app.core.llm.newai_provider import NewAIProvider

class LLMProviderFactory:
    _providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "gemini": GeminiProvider,
        "ollama": OllamaProvider,
        "newai": NewAIProvider,  # Add this line
    }
```

**Step 3: Add configuration**

```python
# backend/app/config.py

class Settings(BaseSettings):
    # ... existing settings ...

    # Add NewAI settings
    newai_api_key: str = ""
    newai_model: str = "newai-default"

    # Update the Literal type
    llm_provider: Literal["openai", "anthropic", "gemini", "ollama", "newai"] = "openai"
```

**Step 4: Update .env.example**

```env
# NewAI
NEWAI_API_KEY=
NEWAI_MODEL=newai-default
```

**Step 5: Update documentation**

Add NewAI to README.md, CLAUDE.md, and this guide.

### 10.2 Adding a New API Endpoint

**Step 1: Define the model (if needed)**

```python
# backend/app/models/resonance.py

class UserStats(BaseModel):
    """Response model for user statistics."""
    user_id: str
    total_events: int
    unique_topics: List[str]
    most_active_hour: int
```

**Step 2: Add the endpoint**

```python
# backend/app/api/routes/resonance.py

@router.get("/user/{user_id}/stats", response_model=UserStats)
async def get_user_stats(
    user_id: str,
    chroma: ChromaDBClient = Depends(get_chroma_client),
):
    """Get statistics for a specific user."""
    events = chroma.get_user_events(user_id)

    # Calculate statistics
    unique_topics = set()
    for event in events:
        tags = event.get("context_tags", "").split(",")
        unique_topics.update(tags)

    return UserStats(
        user_id=user_id,
        total_events=len(events),
        unique_topics=list(unique_topics),
        most_active_hour=calculate_most_active_hour(events),
    )
```

**Step 3: Test the endpoint**

```bash
# Using curl
curl http://localhost:8000/api/v1/user/test-user-123/stats

# Or use Swagger UI
# http://localhost:8000/docs
```

### 10.3 Adding Extension Features

**Example: Add a "history" page**

**Step 1: Create HTML**

```html
<!-- extension/history/history.html -->
<!DOCTYPE html>
<html>
<head>
  <title>Resonance History</title>
  <link rel="stylesheet" href="history.css">
</head>
<body>
  <h1>Your Resonance History</h1>
  <div id="historyList"></div>
  <script src="history.js"></script>
</body>
</html>
```

**Step 2: Create JavaScript**

```javascript
// extension/history/history.js

async function loadHistory() {
  const { resonanceHistory } = await chrome.storage.local.get(['resonanceHistory']);
  const list = document.getElementById('historyList');

  if (!resonanceHistory || resonanceHistory.length === 0) {
    list.innerHTML = '<p>No history yet.</p>';
    return;
  }

  list.innerHTML = resonanceHistory.map(item => `
    <div class="history-item">
      <h3>${item.title}</h3>
      <p>${item.summary}</p>
      <span>Matches: ${item.matches?.length || 0}</span>
    </div>
  `).join('');
}

document.addEventListener('DOMContentLoaded', loadHistory);
```

**Step 3: Add to manifest (if needed)**

```json
// If you want to open it as a new tab:
"chrome_url_overrides": {
  "newtab": "history/history.html"
}

// Or add as a page accessible via chrome.tabs.create
```

---

## 11. Debugging Guide

### 11.1 Backend Debugging

#### Problem: Backend won't start

```
Error: ModuleNotFoundError: No module named 'app'
```

**Solution:**
```bash
# Make sure you're in the backend directory
cd backend

# Make sure venv is activated
source .venv/bin/activate

# Make sure dependencies are installed
pip install -r requirements.txt
```

#### Problem: API key errors

```
Error: Invalid API key
```

**Solution:**
1. Check `.env` file exists and has correct keys
2. Make sure there are no extra spaces or quotes around keys
3. Restart the server after changing `.env`

#### Problem: ChromaDB errors

```
Error: Collection not found
```

**Solution:**
```bash
# The collection is created on first use
# Try making a request to /sync_mind first

# Or create collection manually:
python -c "
import chromadb
client = chromadb.PersistentClient(path='./chroma_data')
client.get_or_create_collection('resonance_events')
print('Collection created!')
"
```

### 11.2 Extension Debugging

#### Finding Extension Logs

1. **Service Worker Logs:**
   - Go to `chrome://extensions/`
   - Find Resonance Graph
   - Click "Inspect views: service worker"
   - This opens DevTools for the service worker

2. **Content Script Logs:**
   - Go to any web page
   - Open DevTools (F12)
   - Look for `[Resonance]` messages in Console

3. **Popup Logs:**
   - Right-click the extension icon
   - Click "Inspect popup"
   - This opens DevTools for the popup

#### Problem: Extension not loading

```
Manifest file is missing or unreadable
```

**Solution:**
1. Make sure all icon files exist (run `python scripts/generate_icons.py`)
2. Check manifest.json for JSON syntax errors
3. Try removing and re-loading the extension

#### Problem: Content script not running

**Solution:**
1. Check if the URL is in the `matches` pattern in manifest.json
2. Some pages block content scripts (chrome://, extension pages)
3. Add console.log at the start of content-script.js to verify loading

#### Problem: API calls failing from extension

```
Error: Failed to fetch
```

**Solution:**
1. Make sure backend is running
2. Check CORS is configured in main.py
3. Verify the URL in service-worker.js matches your backend
4. Check `host_permissions` in manifest.json

---

## 12. Code Style & Conventions

### 12.1 Python Style

We follow PEP 8 with these additions:

```python
# Imports: stdlib, third-party, local (separated by blank lines)
import os
from typing import List, Optional

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import Settings

# Type hints on all function signatures
def process_data(input_data: str, max_length: int = 100) -> dict:
    """
    Docstrings for all public functions.

    Args:
        input_data: Description of input
        max_length: Description with default

    Returns:
        Description of return value
    """
    pass

# Class names: PascalCase
class UserService:
    pass

# Function/variable names: snake_case
def get_user_by_id(user_id: str) -> User:
    pass

# Constants: UPPER_SNAKE_CASE
MAX_CONTENT_LENGTH = 15000
```

### 12.2 JavaScript Style

```javascript
// ES6+ syntax
const CONFIG = {
  API_URL: 'http://localhost:8000',
};

// async/await for Chrome APIs
async function getUserId() {
  const result = await chrome.storage.local.get(['userId']);
  return result.userId;
}

// Descriptive function names
function extractMainContentFromPage() { ... }

// Comments for non-obvious code
// Chrome service workers may sleep, so we use alarms instead of setInterval
chrome.alarms.create('checkDwell', { periodInMinutes: 0.1 });

// Error handling
try {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
} catch (error) {
  console.error('[Resonance] API error:', error);
}
```

### 12.3 Git Commit Messages

```
feat: Add support for Gemini LLM provider
fix: Resolve content extraction on dynamic pages
docs: Update developer guide with debugging section
refactor: Extract embedding logic to separate module
test: Add unit tests for ChromaDB client
chore: Update dependencies to latest versions
```

---

## 13. Deployment Considerations

### 13.1 This MVP is for Local Development Only

The current implementation is designed for local development and testing. For production deployment, you would need:

1. **Authentication**: Add proper user authentication (OAuth, JWT)
2. **Rate Limiting**: Prevent API abuse
3. **HTTPS**: Secure all communications
4. **Database**: Consider PostgreSQL + pgvector instead of ChromaDB
5. **Hosting**: Deploy backend to cloud (AWS, GCP, etc.)
6. **Extension Publishing**: Submit to Chrome Web Store

### 13.2 Security Notes

**Current (MVP - Local Only):**
- CORS allows all origins (for easy development)
- No authentication (user ID is self-generated)
- API keys in .env file (never commit to git!)

**For Production:**
- Restrict CORS to specific origins
- Implement proper authentication
- Use environment variables or secrets management
- Add rate limiting
- Validate all inputs
- Log security events

---

## Conclusion

You now have a comprehensive understanding of the Resonance Graph project. Key takeaways:

1. **Architecture**: Chrome Extension → FastAPI Backend → LLM Providers → ChromaDB
2. **Provider Pattern**: Easy to switch between LLM/embedding providers
3. **Async**: Everything uses async/await for better performance
4. **Testing**: Multiple strategies for testing a social matching system
5. **Extensibility**: Clear patterns for adding new features

For questions or issues, refer to:
- This guide for development concepts
- `docs/TROUBLESHOOTING.md` for common problems
- `docs/API_REFERENCE.md` for API details
- `CLAUDE.md` for quick reference

Happy coding!
