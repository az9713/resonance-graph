# Troubleshooting Guide

**Resonance Graph: The AI Social Graph for Intellectual Connection**

This guide helps you diagnose and fix common issues with the Resonance Graph AI Social Graph application.

---

## Table of Contents

1. [Quick Diagnostic Checklist](#quick-diagnostic-checklist)
2. [Backend Issues](#backend-issues)
3. [Chrome Extension Issues](#chrome-extension-issues)
4. [LLM Provider Issues](#llm-provider-issues)
5. [Embedding Provider Issues](#embedding-provider-issues)
6. [ChromaDB Issues](#chromadb-issues)
7. [Network and CORS Issues](#network-and-cors-issues)
8. [Performance Issues](#performance-issues)
9. [Data Issues](#data-issues)
10. [Development Environment Issues](#development-environment-issues)
11. [Getting Help](#getting-help)

---

## Quick Diagnostic Checklist

Before diving into specific issues, run through this checklist:

```
[ ] Backend server running? (http://localhost:8000/health)
[ ] Correct Python version? (3.9+)
[ ] Virtual environment activated?
[ ] Environment variables set in .env?
[ ] API keys valid and not expired?
[ ] Extension loaded in Chrome?
[ ] Extension enabled (not disabled)?
[ ] No browser console errors?
[ ] ChromaDB directory exists and writable?
```

### Quick Health Check Commands

```bash
# Check if backend is running
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","version":"0.1.0","providers":{"llm":"openai","embedding":"openai"}}

# Check Python version
python --version
# Should be 3.9 or higher

# Check if required ports are free
# Windows
netstat -an | findstr "8000"

# macOS/Linux
lsof -i :8000
```

---

## Backend Issues

### Issue: "Module not found" Error

**Symptoms:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**Cause:** Dependencies not installed or virtual environment not activated.

**Solution:**
```bash
# Step 1: Make sure you're in the backend directory
cd resonance-graph/backend

# Step 2: Create virtual environment (if not exists)
python -m venv .venv

# Step 3: Activate virtual environment
# Windows (Command Prompt)
.venv\Scripts\activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Verify installation
pip list | grep fastapi
```

---

### Issue: "Address already in use" Error

**Symptoms:**
```
ERROR:    [Errno 48] Address already in use
ERROR:    [Errno 98] Address already in use  (Linux)
ERROR:    [WinError 10048] Only one usage of each socket address (Windows)
```

**Cause:** Port 8000 is already in use by another process.

**Solution:**
```bash
# Option 1: Find and kill the process using port 8000

# Windows (Command Prompt as Administrator)
netstat -ano | findstr :8000
# Note the PID (last column)
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
# Note the PID
kill -9 <PID>

# Option 2: Use a different port
uvicorn app.main:app --reload --port 8001

# Remember to update extension settings to use new port!
```

---

### Issue: Server Starts But Crashes Immediately

**Symptoms:**
- Server starts, then crashes with traceback
- Error mentions configuration or environment variables

**Cause:** Missing or invalid environment variables.

**Solution:**
```bash
# Step 1: Check if .env file exists
ls -la .env  # or: dir .env (Windows)

# Step 2: If missing, create from example
cp .env.example .env

# Step 3: Edit .env with required values
# At minimum, set ONE provider:

# For OpenAI:
LLM_PROVIDER=openai
EMBEDDING_PROVIDER=openai
OPENAI_API_KEY=sk-your-actual-key-here

# For Ollama (no API key needed):
LLM_PROVIDER=ollama
EMBEDDING_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434

# Step 4: Restart server
uvicorn app.main:app --reload
```

---

### Issue: "pydantic.error_wrappers.ValidationError"

**Symptoms:**
```
pydantic.error_wrappers.ValidationError: X validation errors for Settings
```

**Cause:** Required configuration values are missing or have wrong types.

**Solution:**
```bash
# Check your .env file for these common mistakes:

# WRONG: Quotes around values (not always needed, but can cause issues)
OPENAI_API_KEY="sk-xxx"

# RIGHT: No quotes
OPENAI_API_KEY=sk-xxx

# WRONG: Spaces around equals sign
LLM_PROVIDER = openai

# RIGHT: No spaces
LLM_PROVIDER=openai

# WRONG: Boolean as string with quotes
DEBUG="true"

# RIGHT: Boolean without quotes
DEBUG=true
```

---

### Issue: "No module named 'app'"

**Symptoms:**
```
ModuleNotFoundError: No module named 'app'
```

**Cause:** Running uvicorn from wrong directory.

**Solution:**
```bash
# Make sure you're in the backend directory
pwd  # Should show: .../resonance-graph/backend

# If not, navigate there
cd resonance-graph/backend

# Then run uvicorn
uvicorn app.main:app --reload
```

---

## Chrome Extension Issues

### Issue: Extension Not Appearing in Chrome

**Symptoms:**
- Extension icon not visible in toolbar
- Extension not in chrome://extensions

**Solution:**
```
Step 1: Open Chrome and go to: chrome://extensions/

Step 2: Enable "Developer mode" (toggle in top-right corner)

Step 3: Click "Load unpacked"

Step 4: Navigate to: resonance-graph/extension/
        (Select the FOLDER, not a file inside it)

Step 5: Click "Select Folder"

Step 6: Extension should now appear in the list

Step 7: Pin it to toolbar:
        - Click puzzle piece icon in toolbar
        - Find "Resonance Graph"
        - Click the pin icon
```

---

### Issue: Extension Shows "Error" Badge

**Symptoms:**
- Red "Error" badge on extension icon
- Extension not functioning

**Solution:**
```
Step 1: Go to chrome://extensions/

Step 2: Find Resonance Graph extension

Step 3: Click "Errors" button (if visible)

Step 4: Read the error message

Common errors and fixes:

ERROR: "Could not load manifest"
FIX: Check manifest.json for syntax errors (missing commas, brackets)

ERROR: "Service worker registration failed"
FIX: Check background/service-worker.js for JavaScript errors

ERROR: "Cannot read properties of undefined"
FIX: Usually missing chrome.storage data - try removing and re-adding extension
```

---

### Issue: Content Not Being Tracked

**Symptoms:**
- Spending time on pages but no resonance events recorded
- Popup shows "No content tracked yet"

**Causes and Solutions:**

```
CAUSE 1: Page type is excluded
- Extension ignores: chrome://, about:, file://, new tab
- Solution: Test on a real website like wikipedia.org

CAUSE 2: Dwell time threshold not met
- Default is 30 seconds of active time
- Solution: Stay on page longer, keep tab focused

CAUSE 3: Content script not injected
- Check: Right-click page → Inspect → Console
- Look for content script errors
- Solution: Refresh the page or reload extension

CAUSE 4: Page has Content Security Policy blocking
- Some sites block extension scripts
- Solution: Test on different websites
```

---

### Issue: "Connection Refused" in Extension

**Symptoms:**
- Extension shows "Cannot connect to server"
- Console shows: `net::ERR_CONNECTION_REFUSED`

**Solution:**
```
Step 1: Check if backend is running
        Open browser: http://localhost:8000/health

        If "This site can't be reached":
        → Backend is not running
        → Start it: uvicorn app.main:app --reload

        If you see JSON response:
        → Backend is running, check extension settings

Step 2: Check extension is pointing to correct URL
        - Click extension icon
        - Go to Settings/Options
        - Verify API URL is: http://localhost:8000
        - Not https (we're using http locally)

Step 3: Check CORS settings in backend
        The backend should allow localhost origins.
        Check backend/app/main.py for CORS middleware.
```

---

### Issue: Extension Works But No Matches Found

**Symptoms:**
- Events are being tracked
- But no resonating users ever appear

**Causes:**

```
CAUSE 1: You're the only user
- Resonance requires OTHER users reading similar content
- Solution: Use test data seeding (see Use Cases documentation)

CAUSE 2: Similarity threshold too high
- Default 0.75 might be too strict
- Solution: Lower SIMILARITY_THRESHOLD in .env to 0.5 for testing

CAUSE 3: Time window expired
- Matches only show for events within 24 hours
- Solution: Seed fresh test data or check TIME_WINDOW_HOURS setting

CAUSE 4: Embedding provider issue
- Embeddings might not be generating correctly
- Solution: Check backend logs for embedding errors
```

---

## LLM Provider Issues

### Issue: OpenAI "Invalid API Key"

**Symptoms:**
```
openai.AuthenticationError: Invalid API key
```

**Solution:**
```bash
# Step 1: Verify your API key format
# OpenAI keys start with: sk-
# Should look like: sk-proj-xxxxxxxxxxxxx

# Step 2: Check key is set in .env
cat .env | grep OPENAI
# Should show: OPENAI_API_KEY=sk-...

# Step 3: Verify key is valid at OpenAI dashboard
# Go to: https://platform.openai.com/api-keys
# Check key is active and not expired

# Step 4: Check for billing issues
# Go to: https://platform.openai.com/account/billing
# Ensure you have credits or valid payment method

# Step 5: Regenerate key if needed
# Create new key at OpenAI dashboard
# Update .env with new key
# Restart backend server
```

---

### Issue: OpenAI "Rate Limit Exceeded"

**Symptoms:**
```
openai.RateLimitError: Rate limit exceeded
```

**Solution:**
```
Short-term fixes:
1. Wait a few minutes and try again
2. Reduce request frequency

Long-term fixes:
1. Upgrade your OpenAI plan
2. Implement request queuing
3. Switch to a different provider temporarily

To check your rate limits:
https://platform.openai.com/account/rate-limits
```

---

### Issue: Anthropic "Invalid API Key"

**Symptoms:**
```
anthropic.AuthenticationError: Invalid API key
```

**Solution:**
```bash
# Step 1: Verify your API key format
# Anthropic keys start with: sk-ant-
# Should look like: sk-ant-api03-xxxxxxxxxxxxx

# Step 2: Check key is set correctly in .env
cat .env | grep ANTHROPIC
# Should show: ANTHROPIC_API_KEY=sk-ant-...

# Step 3: Verify key at Anthropic Console
# Go to: https://console.anthropic.com/settings/keys
# Check key exists and is active

# Step 4: Check if LLM_PROVIDER is set to anthropic
cat .env | grep LLM_PROVIDER
# Should show: LLM_PROVIDER=anthropic
```

---

### Issue: Gemini "API Key Invalid"

**Symptoms:**
```
google.api_core.exceptions.InvalidArgument: API key invalid
```

**Solution:**
```bash
# Step 1: Verify API key is set
cat .env | grep GEMINI
# Should show: GEMINI_API_KEY=your-key

# Step 2: Get a valid key from Google AI Studio
# Go to: https://makersuite.google.com/app/apikey
# Create new key if needed

# Step 3: Ensure Generative AI API is enabled
# Go to: https://console.cloud.google.com/apis
# Enable "Generative Language API"

# Step 4: Update .env and restart
GEMINI_API_KEY=your-new-key
```

---

### Issue: Ollama "Connection Refused"

**Symptoms:**
```
httpx.ConnectError: Connection refused
Error connecting to http://localhost:11434
```

**Solution:**
```bash
# Step 1: Check if Ollama is installed
ollama --version
# If "command not found": Install from https://ollama.ai

# Step 2: Check if Ollama is running
# Try to list models:
ollama list

# If error, start Ollama:
# macOS: Ollama should auto-start, or open Ollama app
# Linux: ollama serve
# Windows: Start Ollama from Start Menu

# Step 3: Pull required models if not present
ollama pull llama3.2
ollama pull nomic-embed-text

# Step 4: Verify Ollama is responding
curl http://localhost:11434/api/tags
# Should return list of installed models

# Step 5: Check OLLAMA_BASE_URL in .env
cat .env | grep OLLAMA
# Should show: OLLAMA_BASE_URL=http://localhost:11434
```

---

### Issue: Ollama "Model Not Found"

**Symptoms:**
```
Error: model 'llama3.2' not found
```

**Solution:**
```bash
# Step 1: List available models
ollama list

# Step 2: Pull the required model
ollama pull llama3.2

# For embeddings:
ollama pull nomic-embed-text

# Step 3: Verify model is downloaded
ollama list
# Should show llama3.2 and nomic-embed-text

# Note: Model names must match exactly
# Check .env for configured model names
```

---

## Embedding Provider Issues

### Issue: Embedding Dimension Mismatch

**Symptoms:**
```
ValueError: Embedding dimension mismatch: expected 1536, got 768
```

**Cause:** Switching between providers with different embedding dimensions.

**Solution:**
```bash
# Different providers produce different dimensions:
# - OpenAI text-embedding-3-small: 1536
# - Google text-embedding-004: 768
# - Ollama nomic-embed-text: 768

# If you switch providers, you need to reset the database:

# Step 1: Stop the backend server

# Step 2: Delete existing ChromaDB data
rm -rf backend/chroma_data/
# Windows: rmdir /s /q backend\chroma_data

# Step 3: Restart server
# Database will be recreated with correct dimensions

# WARNING: This deletes all stored embeddings!
# In production, you'd need a migration strategy
```

---

### Issue: Empty Embeddings Returned

**Symptoms:**
- API returns empty embedding arrays
- Similarity always 0

**Solution:**
```bash
# Step 1: Check if text is being passed correctly
# Add logging to see what's being embedded

# Step 2: Test embedding directly
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user",
    "url": "https://test.com",
    "raw_text": "This is a test of the embedding system.",
    "dwell_time_seconds": 30
  }'

# Step 3: Check backend logs for embedding errors
# Look for: "Generating embedding for..."

# Step 4: Test embedding provider directly
# Python test:
from openai import OpenAI
client = OpenAI()
response = client.embeddings.create(
    model="text-embedding-3-small",
    input="Test text"
)
print(len(response.data[0].embedding))  # Should be 1536
```

---

## ChromaDB Issues

### Issue: "Database is locked"

**Symptoms:**
```
sqlite3.OperationalError: database is locked
```

**Cause:** Multiple processes trying to access ChromaDB simultaneously.

**Solution:**
```bash
# Step 1: Stop all running backend instances
# Kill any uvicorn processes

# Windows
taskkill /IM python.exe /F

# macOS/Linux
pkill -f uvicorn

# Step 2: Check for orphaned processes
ps aux | grep python
# Kill any remaining

# Step 3: Restart single instance
uvicorn app.main:app --reload

# Note: Only run ONE backend instance at a time during development
```

---

### Issue: "Collection not found"

**Symptoms:**
```
ValueError: Collection resonance_events does not exist
```

**Solution:**
```bash
# The collection should be auto-created on first use.
# If not:

# Step 1: Check ChromaDB directory permissions
ls -la backend/chroma_data/
# Should be readable/writable by your user

# Step 2: Delete and let it recreate
rm -rf backend/chroma_data/

# Step 3: Restart server - collection will be created fresh
uvicorn app.main:app --reload
```

---

### Issue: ChromaDB Data Corruption

**Symptoms:**
- Strange errors when querying
- Inconsistent results
- "Invalid data" errors

**Solution:**
```bash
# For development, easiest fix is to reset:

# Step 1: Stop server
# Ctrl+C in terminal

# Step 2: Delete ChromaDB data
rm -rf backend/chroma_data/

# Step 3: Restart
uvicorn app.main:app --reload

# Step 4: Re-seed test data if needed
python scripts/seed_test_data.py
```

---

## Network and CORS Issues

### Issue: CORS Error in Browser Console

**Symptoms:**
```
Access to fetch at 'http://localhost:8000/...' from origin 'chrome-extension://...'
has been blocked by CORS policy
```

**Solution:**
```python
# Check backend/app/main.py has CORS configured:

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "chrome-extension://*",  # Allow all extensions
        "http://localhost:*",     # Allow localhost
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# After making changes, restart the server
```

---

### Issue: "Network Error" in Extension

**Symptoms:**
- Extension shows "Network Error"
- Backend is running and accessible in browser

**Possible Causes:**

```
CAUSE 1: HTTPS vs HTTP mismatch
- Extension might be using HTTPS
- Backend only serves HTTP locally
- Fix: Ensure extension uses http://localhost:8000

CAUSE 2: Content Security Policy
- Some websites block extension network requests
- Fix: Test on different websites

CAUSE 3: Firewall blocking
- Local firewall might block the connection
- Fix: Add exception for port 8000

# To debug:
1. Open extension popup
2. Right-click → Inspect
3. Go to Network tab
4. Watch for failed requests
5. Click on failed request to see details
```

---

## Performance Issues

### Issue: Slow Response Times

**Symptoms:**
- API calls take several seconds
- Extension seems laggy

**Diagnosis:**
```bash
# Check response times
time curl http://localhost:8000/health

# If slow, check which part is slow:
# 1. LLM summarization (usually 1-3 seconds)
# 2. Embedding generation (usually 0.5-1 second)
# 3. ChromaDB query (usually <0.1 second)

# Backend logs show timing for each step
```

**Solutions:**

```
FOR SLOW LLM:
- Use faster model (gpt-4o-mini instead of gpt-4)
- Use Ollama with smaller local model
- Reduce max_tokens in summarization

FOR SLOW EMBEDDINGS:
- OpenAI embeddings are generally fast
- Ollama embeddings can be slow on first call (model loading)
- Gemini embeddings are usually fast

FOR SLOW CHROMADB:
- Only happens with very large datasets
- For development, shouldn't be an issue
```

---

### Issue: High Memory Usage

**Symptoms:**
- Python process using gigabytes of RAM
- System becoming slow

**Solution:**
```bash
# Check memory usage
# Windows
tasklist | findstr python

# macOS/Linux
ps aux | grep python

# Causes and fixes:

CAUSE 1: Large Ollama models loaded
- Larger models use more VRAM/RAM
- Fix: Use smaller models (llama3.2 3B instead of 70B)

CAUSE 2: ChromaDB caching
- ChromaDB keeps data in memory
- Fix: Restart server to clear cache

CAUSE 3: Memory leak (rare)
- Fix: Restart server periodically during development
```

---

## Data Issues

### Issue: Duplicate Events Being Created

**Symptoms:**
- Same content appearing multiple times
- Database growing unexpectedly fast

**Solution:**
```
The system uses upsert logic to prevent true duplicates.
But events are unique per:
- user_id
- url
- timestamp

Same content at different times = different events (by design)

If you want to prevent re-tracking same URL:
- Modify extension to check if URL was recently tracked
- Add deduplication logic based on URL + time window
```

---

### Issue: Old Data Not Expiring

**Symptoms:**
- Matches include very old events
- Database keeps growing indefinitely

**Current Design:**
```
Events are filtered by TIME_WINDOW_HOURS during queries.
But old data remains in ChromaDB.

For development, periodic cleanup:

# Delete all data older than 7 days
# (Would need to implement in production)

# For now, just reset if database gets too large:
rm -rf backend/chroma_data/
```

---

## Development Environment Issues

### Issue: Python Version Mismatch

**Symptoms:**
```
SyntaxError: invalid syntax
TypeError: 'type' object is not subscriptable (for List[str] etc.)
```

**Solution:**
```bash
# Check Python version
python --version

# Needs Python 3.9+
# If you have multiple versions:

# Windows
py -3.11 -m venv .venv

# macOS (with pyenv)
pyenv local 3.11.0
python -m venv .venv

# Linux
python3.11 -m venv .venv
```

---

### Issue: "pip" Not Recognized

**Symptoms:**
```
'pip' is not recognized as an internal or external command
```

**Solution:**
```bash
# Use python -m pip instead
python -m pip install -r requirements.txt

# Or ensure virtual environment is activated
# (See virtual environment activation above)
```

---

### Issue: SSL Certificate Errors

**Symptoms:**
```
ssl.SSLCertVerificationError: certificate verify failed
```

**Solution:**
```bash
# Usually on corporate networks with SSL inspection

# Option 1: Update certificates
pip install --upgrade certifi

# Option 2: Set environment variable (less secure)
# Windows
set REQUESTS_CA_BUNDLE=

# macOS/Linux
export REQUESTS_CA_BUNDLE=""

# Option 3: Use trusted hosts (for pip only)
pip install --trusted-host pypi.org --trusted-host pypi.python.org -r requirements.txt
```

---

### Issue: Git Line Ending Issues (Windows)

**Symptoms:**
- Files show as modified when they shouldn't
- Strange characters in files

**Solution:**
```bash
# Configure Git for consistent line endings
git config --global core.autocrlf true

# For this project specifically
git config core.autocrlf true

# Fix existing files
git rm --cached -r .
git reset --hard
```

---

## Getting Help

### Information to Include When Asking for Help

When reporting issues, include:

1. **Operating System and Version**
   ```bash
   # Windows
   systeminfo | findstr /B /C:"OS Name" /C:"OS Version"

   # macOS
   sw_vers

   # Linux
   cat /etc/os-release
   ```

2. **Python Version**
   ```bash
   python --version
   ```

3. **Package Versions**
   ```bash
   pip list
   ```

4. **Environment Variables (without secrets!)**
   ```bash
   # Don't share actual API keys!
   cat .env | sed 's/=.*/=<REDACTED>/'
   ```

5. **Full Error Message and Traceback**

6. **Steps to Reproduce**

7. **What You Already Tried**

### Log Collection

```bash
# Run server with debug logging
LOG_LEVEL=DEBUG uvicorn app.main:app --reload 2>&1 | tee debug.log

# This saves all output to debug.log
# Share this file (remove sensitive info first)
```

### Useful Debug Commands

```bash
# Test backend directly
curl -v http://localhost:8000/health

# Test full flow
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "debug-user",
    "url": "https://test.com",
    "raw_text": "Test content for debugging.",
    "dwell_time_seconds": 30
  }' | python -m json.tool

# Check Chrome extension logs
# 1. Go to chrome://extensions
# 2. Find Resonance Graph
# 3. Click "Service Worker" link
# 4. Check Console tab for errors

# Check content script logs
# 1. Go to any webpage
# 2. Right-click → Inspect
# 3. Console tab
# 4. Look for [Resonance] prefixed messages
```

---

## Common Error Messages Quick Reference

| Error | Likely Cause | Quick Fix |
|-------|--------------|-----------|
| `ModuleNotFoundError` | Venv not activated or deps not installed | `pip install -r requirements.txt` |
| `Connection refused` | Server not running | Start uvicorn |
| `Invalid API key` | Wrong/missing API key | Check .env file |
| `Rate limit exceeded` | Too many API calls | Wait and retry |
| `CORS error` | Missing CORS config | Check main.py middleware |
| `Database locked` | Multiple processes | Kill extra processes |
| `Model not found` | Ollama model not pulled | `ollama pull <model>` |
| `Dimension mismatch` | Changed embedding provider | Delete chroma_data/ |
| `Validation error` | Wrong config format | Check .env syntax |

---

## Still Stuck?

If you've tried everything above:

1. **Search existing issues**: Check if someone else had the same problem
2. **Check the logs**: Most issues are revealed in the backend logs
3. **Simplify**: Try with minimal config (just OpenAI, default settings)
4. **Start fresh**: Sometimes deleting venv and chroma_data helps
5. **Ask for help**: Include all the debug info mentioned above
