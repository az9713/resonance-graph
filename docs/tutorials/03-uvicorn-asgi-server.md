# Tutorial 3: Uvicorn - ASGI Server

Uvicorn is the server that runs your FastAPI application. This tutorial explains what it is and how to use it.

---

## Table of Contents

1. [What is Uvicorn?](#what-is-uvicorn)
2. [WSGI vs ASGI](#wsgi-vs-asgi)
3. [Running Uvicorn](#running-uvicorn)
4. [Command Line Options](#command-line-options)
5. [Request Lifecycle](#request-lifecycle)
6. [Production Configuration](#production-configuration)
7. [Troubleshooting](#troubleshooting)

---

## What is Uvicorn?

Uvicorn is the **server** that runs your FastAPI application. It's the equivalent of:
- Tomcat/Jetty for Java Spring
- IIS for ASP.NET
- Nginx + Gunicorn for traditional Python (WSGI)

### The Full Picture

```
                    Internet
                        │
                        ▼
┌─────────────────────────────────────────┐
│           Reverse Proxy                 │
│      (Nginx, Apache, Caddy)             │  ← Optional in production
│                                         │
└─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────┐
│              Uvicorn                    │
│         (ASGI Server)                   │  ← This is what we're learning
│                                         │
│   Receives HTTP → Converts to ASGI →   │
│   Calls FastAPI → Sends HTTP Response   │
└─────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────┐
│             FastAPI                     │
│         (Your Application)              │  ← Your code
│                                         │
│   Routes, Validation, Business Logic    │
└─────────────────────────────────────────┘
```

---

## WSGI vs ASGI

### WSGI (Old Way)

**WSGI (Web Server Gateway Interface)**: Synchronous, one-request-per-thread.

```
Request 1 ──▶ Thread 1 ──▶ [Wait for DB] ──▶ Response
Request 2 ──▶ Thread 2 ──▶ [Wait for DB] ──▶ Response
Request 3 ──▶ Thread 3 ──▶ [Wait for DB] ──▶ Response

Each request blocks a thread while waiting for I/O.
100 concurrent requests = 100 threads needed.
```

### ASGI (New Way)

**ASGI (Asynchronous Server Gateway Interface)**: Async, many requests per thread.

```
Request 1 ──┐
Request 2 ──┼──▶ Event Loop ──▶ [Yield while waiting] ──▶ Responses
Request 3 ──┘

While one request waits for I/O, others can run.
100 concurrent requests ≈ 1 thread + event loop.
```

### Why ASGI for FastAPI?

FastAPI is async-first. It uses ASGI to:
- Handle many concurrent connections efficiently
- Support WebSockets
- Enable async/await in your code
- Achieve high performance

---

## Running Uvicorn

### Basic Command

```bash
uvicorn app.main:app
```

Breaking down the command:
- `uvicorn` - The server command
- `app.main` - Python module path (the file `app/main.py`)
- `:app` - The FastAPI instance variable name in that file
- Separator is `:` between module and variable

### File Structure Reference

```
project/
├── app/
│   └── main.py    ← Contains: app = FastAPI()
```

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI()  # This is the 'app' in 'app.main:app'

@app.get("/")
def root():
    return {"message": "Hello"}
```

### Common Startup Patterns

```bash
# Pattern 1: Module path
uvicorn app.main:app

# Pattern 2: Package with __init__
uvicorn app:app
# (requires app/__init__.py with 'app = FastAPI()')

# Pattern 3: Simple script
uvicorn main:app
# (for main.py in current directory)

# Pattern 4: Factory function
uvicorn "app.main:create_app()"
# (for functions that return FastAPI instances)
```

---

## Command Line Options

### Development Options

```bash
uvicorn app.main:app \
    --reload \           # Auto-reload on code changes
    --host 0.0.0.0 \     # Listen on all interfaces
    --port 8000          # Port number
```

### All Common Options

| Option | Description | Default |
|--------|-------------|---------|
| `--reload` | Auto-reload on file changes | Off |
| `--host HOST` | Bind to host address | 127.0.0.1 |
| `--port PORT` | Bind to port | 8000 |
| `--workers N` | Number of worker processes | 1 |
| `--log-level LEVEL` | Log level (debug, info, warning, error) | info |
| `--access-log` | Enable access logging | On |
| `--no-access-log` | Disable access logging | - |

### Development vs Production

```bash
# Development (single process, auto-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production (multiple workers, no reload)
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Why Different Settings?

| Setting | Development | Production | Reason |
|---------|------------|------------|--------|
| `--reload` | Yes | No | Reload is slow and not needed |
| `--workers` | 1 | 2-4 | Multiple processes for parallelism |
| `--host` | 0.0.0.0 or 127.0.0.1 | 0.0.0.0 | 0.0.0.0 allows external access |
| `--log-level` | debug | info | Less noise in production |

---

## Request Lifecycle

Here's what happens when a request comes in:

```
1. Browser sends HTTP request to localhost:8000
          │
          ▼
2. Operating system receives on port 8000
          │
          ▼
3. Uvicorn accepts the TCP connection
          │
          ▼
4. Uvicorn reads raw HTTP bytes
   "GET /api/users HTTP/1.1\r\nHost: localhost..."
          │
          ▼
5. Uvicorn parses HTTP into ASGI scope
   {
       "type": "http",
       "method": "GET",
       "path": "/api/users",
       "headers": [...],
       ...
   }
          │
          ▼
6. Uvicorn calls your FastAPI app with scope
   await app(scope, receive, send)
          │
          ▼
7. FastAPI matches route → calls your function
   @app.get("/api/users")
   def get_users():
       return {"users": [...]}
          │
          ▼
8. Your function returns data (dict, Pydantic model)
          │
          ▼
9. FastAPI serializes to JSON
   '{"users": [...]}'
          │
          ▼
10. FastAPI calls 'send()' with response
          │
          ▼
11. Uvicorn converts to HTTP bytes
    "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n..."
          │
          ▼
12. Uvicorn sends bytes over TCP
          │
          ▼
13. Browser receives and displays response
```

---

## Production Configuration

### Using a Process Manager

In production, use a process manager to keep Uvicorn running:

```bash
# With systemd (Linux)
# /etc/systemd/system/myapp.service

[Unit]
Description=My FastAPI Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/myapp
ExecStart=/var/www/myapp/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### Behind a Reverse Proxy

For production, run Uvicorn behind Nginx:

```nginx
# /etc/nginx/sites-available/myapp

server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Worker Count Recommendation

```bash
# General rule: 2 × CPU cores + 1
# For a 4-core machine:
uvicorn app.main:app --workers 9

# But for memory-intensive apps, use fewer
uvicorn app.main:app --workers 4
```

---

## Troubleshooting

### "Address already in use"

```bash
# Find what's using port 8000

# macOS/Linux
lsof -i :8000

# Windows
netstat -ano | findstr :8000

# Kill the process
kill <PID>      # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or use a different port
uvicorn app.main:app --port 8001
```

### "Module not found"

```bash
# Make sure you're in the right directory
pwd  # Should show: .../your-project

# Make sure structure matches command
# For: uvicorn app.main:app
# Need: app/main.py with 'app = FastAPI()'

# Check Python path
python -c "import app.main; print(app.main.app)"
```

### "No module named 'uvicorn'"

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # macOS/Linux
.venv\Scripts\activate     # Windows

# Install uvicorn
pip install uvicorn[standard]
```

### Reload Not Working

```bash
# Some changes don't trigger reload:
# - .env file changes
# - Adding new packages
# - Changes outside the watched directory

# Restart manually with Ctrl+C and re-run command

# Specify what to watch
uvicorn app.main:app --reload --reload-dir app
```

---

## Uvicorn vs Alternatives

| Server | Type | Best For |
|--------|------|----------|
| Uvicorn | ASGI | FastAPI, async apps (recommended) |
| Gunicorn | WSGI | Traditional sync apps |
| Gunicorn + Uvicorn | Both | Production with process management |
| Hypercorn | ASGI | HTTP/2 support |
| Daphne | ASGI | Django Channels |

### Gunicorn with Uvicorn Workers

For production, you might use Gunicorn as the process manager with Uvicorn workers:

```bash
pip install gunicorn

gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

This gives you:
- Gunicorn's robust process management
- Uvicorn's async performance

---

## Quick Reference

```bash
# Development
uvicorn app.main:app --reload

# Development with network access
uvicorn app.main:app --reload --host 0.0.0.0

# Production (single machine)
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000

# Production (with Gunicorn)
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Check if running
curl http://localhost:8000/health
```

---

## Next Steps

Now that you understand how Uvicorn runs your app, continue to:
- [Tutorial 4: Pydantic Data Validation](./04-pydantic-validation.md)
