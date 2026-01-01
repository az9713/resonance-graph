# Quick Start Guide

**Resonance Graph: The AI Social Graph for Intellectual Connection**

Get Resonance Graph - an AI Social Graph that connects people based on intellectual interests - running and test it in under 10 minutes.

---

## Prerequisites

- Python 3.10+
- Chrome browser
- OpenAI API key (or Ollama installed locally)

---

## Step 1: Start the Backend (2 minutes)

```bash
# Navigate to backend
cd resonance-graph/backend

# Create and activate virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

Edit `.env` and set your API key:
```env
LLM_PROVIDER=openai
EMBEDDING_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-key-here
```

Start the server:
```bash
uvicorn app.main:app --reload --port 8000
```

Verify it's running: http://localhost:8000/docs

---

## Step 2: Generate Extension Icons (30 seconds)

```bash
# Install Pillow (if not already installed)
pip install Pillow

# Generate icons
python scripts/generate_icons.py
```

---

## Step 3: Load the Chrome Extension (1 minute)

1. Open Chrome and go to: `chrome://extensions/`
2. Enable **Developer mode** (toggle in top-right)
3. Click **Load unpacked**
4. Select the `resonance-graph/extension` folder
5. Pin the extension: Click puzzle icon in toolbar → Pin "Resonance Graph"

---

## Step 4: Seed Test Data (30 seconds)

```bash
# From the backend directory with venv activated
python scripts/seed_test_data.py
```

This creates 10 synthetic users across 5 interest categories (AI, Finance, Cooking, Philosophy, Technology).

---

## Step 5: Test the Extension (2 minutes)

1. **Visit an AI-related article** (HTML page, not PDF):
   - https://arxiv.org/abs/1706.03762 (Attention Is All You Need)
   - https://en.wikipedia.org/wiki/Transformer_(machine_learning_model)
   - Any AI/ML blog post

2. **Wait 30 seconds** or click the extension icon and press **Sync Now**

3. **Check the popup** - you should see:
   - Tags extracted from the article
   - 2-3 resonating minds (matches from seeded AI users)
   - Similarity scores (0.85-0.97 for related content)

---

## Quick Verification Checklist

```
[ ] Backend running: http://localhost:8000/health returns {"status":"healthy",...}
[ ] Config correct: http://localhost:8000/api/v1/config shows your provider
[ ] Extension loaded: Purple icon visible in Chrome toolbar
[ ] Test data seeded: http://localhost:8000/api/v1/stats shows {"total_events": 10+}
[ ] Matching works: Extension popup shows resonating minds after syncing
```

---

## Common Issues

| Issue | Solution |
|-------|----------|
| "Connection refused" | Backend not running - start uvicorn |
| No matches found | Run `python scripts/seed_test_data.py` |
| Extension not loading | Check for icon files in `extension/icons/` |
| PDF not working | Use HTML version (e.g., `/abs/` instead of `/pdf/`) |
| Wrong provider | Check `LLM_PROVIDER` in `.env`, restart backend |

---

## What's Next?

- **Test cross-category filtering**: Visit a cooking site - should get 0 matches
- **Multi-user test**: Create second Chrome profile, load extension, browse similar content
- **Adjust sensitivity**: Lower `SIMILARITY_THRESHOLD` in `.env` to 0.65 for more matches
- **Try different providers**: Switch to Gemini or Ollama (remember to re-seed after changing embedding provider)

---

## API Quick Reference

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Current config
curl http://localhost:8000/api/v1/config

# Database stats
curl http://localhost:8000/api/v1/stats

# Manual sync (for testing)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-123",
    "url": "https://example.com/article",
    "title": "Test Article",
    "raw_text": "This is a test article about artificial intelligence and machine learning transformers.",
    "dwell_time_seconds": 60
  }'
```

---

## Clean Start

If something goes wrong, reset everything:

```bash
# Stop the backend (Ctrl+C)

# Delete database
rm -rf backend/chroma_data/

# Restart backend
uvicorn app.main:app --reload --port 8000

# Re-seed test data
python scripts/seed_test_data.py
```
