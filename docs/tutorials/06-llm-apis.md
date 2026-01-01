# Tutorial 6: LLM APIs (OpenAI, Anthropic, Gemini, Ollama)

This tutorial covers how to use various Large Language Model (LLM) APIs for text generation and embeddings.

---

## Table of Contents

1. [What is an LLM?](#what-is-an-llm)
2. [Common API Pattern](#common-api-pattern)
3. [OpenAI API](#openai-api)
4. [Anthropic Claude API](#anthropic-claude-api)
5. [Google Gemini API](#google-gemini-api)
6. [Ollama (Local LLMs)](#ollama-local-llms)
7. [Async Versions](#async-versions)
8. [Embeddings](#embeddings)
9. [Best Practices](#best-practices)
10. [Practice Exercises](#practice-exercises)

---

## What is an LLM?

**Large Language Model**: A neural network trained on massive text data that can:
- Generate text (completions)
- Answer questions
- Summarize content
- Extract information
- Convert text to vectors (embeddings)

### How LLMs Work (Simplified)

```
Input: "The capital of France is"
         │
         ▼
┌─────────────────────────────┐
│        LLM Model            │
│  (billions of parameters)   │
│                             │
│  Predicts most likely       │
│  next tokens based on       │
│  patterns learned during    │
│  training                   │
└─────────────────────────────┘
         │
         ▼
Output: "Paris"
```

### Key Concepts

| Term | Meaning |
|------|---------|
| **Token** | Basic unit of text (roughly 4 chars or 3/4 of a word) |
| **Prompt** | The input you send to the model |
| **Completion** | The model's response |
| **Temperature** | Randomness: 0 = deterministic, 1 = creative |
| **Max Tokens** | Maximum length of response |
| **System Prompt** | Instructions that set the model's behavior |

---

## Common API Pattern

All LLM providers follow a similar pattern:

```
Input:  List of messages (system + user + assistant turns)
Output: Generated text response
```

### Message Structure

```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a programming language..."},
    {"role": "user", "content": "Can you give an example?"}
]
```

| Role | Purpose |
|------|---------|
| `system` | Set behavior, personality, constraints |
| `user` | Human input |
| `assistant` | Model's previous responses (for context) |

---

## OpenAI API

### Installation

```bash
pip install openai
```

### Setup

```python
from openai import OpenAI

# API key from environment variable OPENAI_API_KEY
client = OpenAI()

# Or explicitly set key
client = OpenAI(api_key="sk-...")
```

### Chat Completion

```python
from openai import OpenAI

client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o-mini",  # or "gpt-4o", "gpt-3.5-turbo"
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Summarize this: Machine learning is a branch of artificial intelligence that enables computers to learn from data and improve their performance without being explicitly programmed."}
    ],
    max_tokens=500,
    temperature=0.7  # 0=deterministic, 1=creative
)

# Extract the response text
print(response.choices[0].message.content)
# "Machine learning is an AI subset that allows computers to learn
#  and improve from data without explicit programming."
```

### Available Models

| Model | Best For | Cost |
|-------|----------|------|
| `gpt-4o` | Complex reasoning, best quality | $$$ |
| `gpt-4o-mini` | Good balance of quality/cost | $$ |
| `gpt-3.5-turbo` | Simple tasks, fastest | $ |

### Response Structure

```python
response.choices[0].message.content  # The actual text
response.choices[0].finish_reason    # "stop", "length", etc.
response.usage.prompt_tokens         # Tokens in input
response.usage.completion_tokens     # Tokens in output
response.usage.total_tokens          # Total tokens used
```

---

## Anthropic Claude API

### Installation

```bash
pip install anthropic
```

### Setup

```python
import anthropic

# API key from environment variable ANTHROPIC_API_KEY
client = anthropic.Anthropic()

# Or explicitly set key
client = anthropic.Anthropic(api_key="sk-ant-...")
```

### Chat Completion

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-3-haiku-20240307",
    max_tokens=500,
    messages=[
        {"role": "user", "content": "Summarize this: Machine learning is a branch of artificial intelligence..."}
    ],
    system="You are a helpful assistant that provides concise summaries."  # System prompt is separate
)

# Extract the response text
print(response.content[0].text)
```

### Available Models

| Model | Best For | Speed |
|-------|----------|-------|
| `claude-3-opus-20240229` | Complex reasoning, best quality | Slow |
| `claude-3-sonnet-20240229` | Balanced quality/speed | Medium |
| `claude-3-haiku-20240307` | Simple tasks, fastest | Fast |

### Key Differences from OpenAI

1. System prompt is a separate parameter, not in messages
2. Response is in `response.content[0].text` not `response.choices[0].message.content`
3. No built-in embedding model (use OpenAI or Gemini for embeddings)

---

## Google Gemini API

### Installation

```bash
pip install google-generativeai
```

### Setup

```python
import google.generativeai as genai

# Configure with API key
genai.configure(api_key="...")  # Or GOOGLE_API_KEY env var
```

### Chat Completion

```python
import google.generativeai as genai

genai.configure(api_key="YOUR_API_KEY")

model = genai.GenerativeModel('gemini-1.5-flash')

response = model.generate_content(
    "Summarize this: Machine learning is a branch of artificial intelligence..."
)

print(response.text)
```

### With System Instructions

```python
model = genai.GenerativeModel(
    'gemini-1.5-flash',
    system_instruction="You are a helpful assistant that provides concise summaries."
)

response = model.generate_content("Summarize this: ...")
print(response.text)
```

### Available Models

| Model | Best For |
|-------|----------|
| `gemini-1.5-pro` | Complex tasks, best quality |
| `gemini-1.5-flash` | Fast, good quality |
| `gemini-1.0-pro` | Legacy, still capable |

### Chat Conversation

```python
model = genai.GenerativeModel('gemini-1.5-flash')
chat = model.start_chat()

response1 = chat.send_message("What is Python?")
print(response1.text)

response2 = chat.send_message("Can you give an example?")
print(response2.text)  # Remembers the context
```

---

## Ollama (Local LLMs)

Ollama runs open-source LLMs locally. No API key needed, but requires installation.

### Installation

1. Download from https://ollama.ai
2. Install and run the app
3. Pull models you want to use

```bash
# Pull models
ollama pull llama3.2
ollama pull nomic-embed-text  # For embeddings

# List installed models
ollama list

# Run interactively (optional)
ollama run llama3.2
```

### Using via HTTP API

```python
import httpx

OLLAMA_URL = "http://localhost:11434"

def generate(prompt: str, model: str = "llama3.2") -> str:
    response = httpx.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "stream": False  # Get complete response
        },
        timeout=60.0
    )
    return response.json()["response"]

# Usage
result = generate("Summarize: Machine learning is a branch of AI...")
print(result)
```

### Chat Format

```python
import httpx

def chat(messages: list, model: str = "llama3.2") -> str:
    response = httpx.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": model,
            "messages": messages,
            "stream": False
        },
        timeout=60.0
    )
    return response.json()["message"]["content"]

# Usage
result = chat([
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "What is Python?"}
])
print(result)
```

### Available Models (Examples)

| Model | Size | Best For |
|-------|------|----------|
| `llama3.2` | 3B | General purpose, fast |
| `llama3.2:70b` | 70B | Best quality (needs GPU) |
| `mistral` | 7B | Good balance |
| `codellama` | 7B | Code generation |
| `nomic-embed-text` | - | Embeddings only |

---

## Async Versions

For FastAPI, use async clients for better performance.

### OpenAI Async

```python
from openai import AsyncOpenAI

client = AsyncOpenAI()

async def summarize(text: str) -> str:
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Summarize concisely."},
            {"role": "user", "content": text}
        ]
    )
    return response.choices[0].message.content
```

### Anthropic Async

```python
import anthropic

client = anthropic.AsyncAnthropic()

async def summarize(text: str) -> str:
    response = await client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=500,
        messages=[{"role": "user", "content": f"Summarize: {text}"}]
    )
    return response.content[0].text
```

### Gemini Async

```python
import google.generativeai as genai

genai.configure(api_key="...")

async def summarize(text: str) -> str:
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = await model.generate_content_async(f"Summarize: {text}")
    return response.text
```

### Ollama Async

```python
import httpx

async def summarize(text: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2",
                "prompt": f"Summarize: {text}",
                "stream": False
            },
            timeout=60.0
        )
        return response.json()["response"]
```

---

## Embeddings

Embeddings convert text into numerical vectors for similarity search.

### OpenAI Embeddings

```python
from openai import OpenAI

client = OpenAI()

response = client.embeddings.create(
    model="text-embedding-3-small",  # or "text-embedding-3-large"
    input="Machine learning is fascinating"
)

vector = response.data[0].embedding  # List of 1536 floats
print(f"Dimensions: {len(vector)}")  # 1536
```

### Gemini Embeddings

```python
import google.generativeai as genai

genai.configure(api_key="...")

result = genai.embed_content(
    model="models/text-embedding-004",
    content="Machine learning is fascinating"
)

vector = result['embedding']  # List of 768 floats
print(f"Dimensions: {len(vector)}")  # 768
```

### Ollama Embeddings

```python
import httpx

response = httpx.post(
    "http://localhost:11434/api/embeddings",
    json={
        "model": "nomic-embed-text",
        "prompt": "Machine learning is fascinating"
    }
)

vector = response.json()["embedding"]  # List of 768 floats
print(f"Dimensions: {len(vector)}")  # 768
```

### Embedding Dimensions by Provider

| Provider | Model | Dimensions |
|----------|-------|------------|
| OpenAI | text-embedding-3-small | 1536 |
| OpenAI | text-embedding-3-large | 3072 |
| Google | text-embedding-004 | 768 |
| Ollama | nomic-embed-text | 768 |

**Important**: All embeddings in your database must use the same model/dimensions!

---

## Best Practices

### 1. Handle Rate Limits

```python
import time
from openai import OpenAI, RateLimitError

client = OpenAI()

def summarize_with_retry(text: str, max_retries: int = 3) -> str:
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": f"Summarize: {text}"}]
            )
            return response.choices[0].message.content
        except RateLimitError:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
```

### 2. Use Environment Variables

```python
import os
from openai import OpenAI

# Never hardcode API keys!
# Set OPENAI_API_KEY environment variable
client = OpenAI()  # Automatically uses OPENAI_API_KEY

# Or use .env file with python-dotenv
from dotenv import load_dotenv
load_dotenv()
```

### 3. Set Timeouts

```python
from openai import OpenAI

client = OpenAI(timeout=30.0)  # 30 second timeout

# Or per-request
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[...],
    timeout=10.0
)
```

### 4. Validate Responses

```python
def summarize(text: str) -> str | None:
    try:
        response = client.chat.completions.create(...)

        if not response.choices:
            return None

        content = response.choices[0].message.content
        if not content or len(content.strip()) < 10:
            return None

        return content
    except Exception as e:
        print(f"Error: {e}")
        return None
```

### 5. Log Token Usage

```python
def summarize(text: str) -> str:
    response = client.chat.completions.create(...)

    # Log for cost tracking
    print(f"Tokens used: {response.usage.total_tokens}")
    print(f"Cost: ${response.usage.total_tokens * 0.000001:.6f}")

    return response.choices[0].message.content
```

---

## Practice Exercises

### Exercise 1: Multi-Provider Wrapper

Create a function that can use any provider based on a parameter.

```python
# Your code here

# Expected usage:
# result = summarize("Long text...", provider="openai")
# result = summarize("Long text...", provider="anthropic")
# result = summarize("Long text...", provider="gemini")
```

<details>
<summary>Solution</summary>

```python
from openai import OpenAI
import anthropic
import google.generativeai as genai

def summarize(text: str, provider: str = "openai") -> str:
    if provider == "openai":
        client = OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": f"Summarize: {text}"}]
        )
        return response.choices[0].message.content

    elif provider == "anthropic":
        client = anthropic.Anthropic()
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=500,
            messages=[{"role": "user", "content": f"Summarize: {text}"}]
        )
        return response.content[0].text

    elif provider == "gemini":
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(f"Summarize: {text}")
        return response.text

    else:
        raise ValueError(f"Unknown provider: {provider}")
```
</details>

### Exercise 2: Embedding + Similarity

Generate embeddings for two texts and calculate their cosine similarity.

```python
# Your code here

# Expected:
# text1 = "Machine learning is great"
# text2 = "AI and ML are awesome"
# text3 = "I love pizza"
#
# similarity(text1, text2) should be high (~0.8+)
# similarity(text1, text3) should be low (~0.3-)
```

<details>
<summary>Solution</summary>

```python
from openai import OpenAI
import numpy as np

client = OpenAI()

def get_embedding(text: str) -> list[float]:
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(a: list[float], b: list[float]) -> float:
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# Test
text1 = "Machine learning is great"
text2 = "AI and ML are awesome"
text3 = "I love pizza"

emb1 = get_embedding(text1)
emb2 = get_embedding(text2)
emb3 = get_embedding(text3)

print(f"text1 vs text2: {cosine_similarity(emb1, emb2):.3f}")
print(f"text1 vs text3: {cosine_similarity(emb1, emb3):.3f}")
```
</details>

### Exercise 3: Async Batch Processing

Process multiple texts concurrently using async.

```python
# Your code here

# Expected:
# texts = ["Text 1...", "Text 2...", "Text 3..."]
# summaries = await summarize_batch(texts)
# Should be faster than sequential processing
```

<details>
<summary>Solution</summary>

```python
import asyncio
from openai import AsyncOpenAI

client = AsyncOpenAI()

async def summarize_one(text: str) -> str:
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Summarize briefly: {text}"}],
        max_tokens=100
    )
    return response.choices[0].message.content

async def summarize_batch(texts: list[str]) -> list[str]:
    """Process all texts concurrently."""
    tasks = [summarize_one(text) for text in texts]
    return await asyncio.gather(*tasks)

# Usage
async def main():
    texts = [
        "Python is a programming language...",
        "Machine learning uses data...",
        "The web is built on HTTP..."
    ]
    summaries = await summarize_batch(texts)
    for i, summary in enumerate(summaries):
        print(f"{i+1}: {summary}")

asyncio.run(main())
```
</details>

---

## Next Steps

Now that you understand LLM APIs, continue to:
- [Tutorial 7: Chrome Extensions](./07-chrome-extensions.md)
