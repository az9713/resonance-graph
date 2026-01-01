# Tutorial 9: Local Testing & Multi-User Simulation

The Resonance Graph is a social application that matches users with similar interests. But during local development, how do you test matching when you only have one computer? This tutorial covers strategies for simulating multiple users.

---

## Table of Contents

1. [The Challenge](#the-challenge)
2. [Solution 1: Multiple Chrome Profiles](#solution-1-multiple-chrome-profiles)
3. [Solution 2: Test Data Seeding Script](#solution-2-test-data-seeding-script)
4. [Solution 3: Direct ChromaDB Seeding](#solution-3-direct-chromadb-seeding)
5. [Solution 4: API Testing with curl](#solution-4-api-testing-with-curl)
6. [Understanding Why This Works](#understanding-why-this-works)
7. [Testing Scenarios](#testing-scenarios)
8. [Practice Exercises](#practice-exercises)

---

## The Challenge

The Resonance Graph matches users based on **what they're reading**. But during local development:
- You only have one computer
- You only have one browser
- How do you test matching between "worldwide users"?

### The Good News

Location doesn't matter! The system matches on **semantic similarity**, not geography. A user in Tokyo reading about AI will match with a user in New York also reading about AI.

This means your local testing is **fully representative** of worldwide behavior.

---

## Solution 1: Multiple Chrome Profiles

Chrome profiles are completely isolated - different storage, cookies, and extension instances.

### How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│  Chrome Profile: "Developer Alice"                              │
│  ├─ Extension Instance A (UUID: alice-123)                      │
│  ├─ Reads arxiv.org AI papers                                   │
│  └─ Generates embeddings in "AI" region                         │
├─────────────────────────────────────────────────────────────────┤
│  Chrome Profile: "Developer Bob"                                │
│  ├─ Extension Instance B (UUID: bob-456)                        │
│  ├─ Reads same AI papers                                        │
│  └─ MATCHES with Alice! (similarity 0.92)                       │
├─────────────────────────────────────────────────────────────────┤
│  Chrome Profile: "Developer Charlie"                            │
│  ├─ Extension Instance C (UUID: charlie-789)                    │
│  ├─ Reads cooking blogs                                         │
│  └─ No matches (different embedding region)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼ All hit the same local backend
┌─────────────────────────────────────────────────────────────────┐
│  FastAPI Backend (localhost:8000)                               │
│  ChromaDB stores all three users' embeddings                    │
└─────────────────────────────────────────────────────────────────┘
```

### Step-by-Step Setup

1. **Create Chrome Profiles**
   ```
   1. Open Chrome
   2. Click your profile icon (top right corner)
   3. Click "Add" or "Add another account"
   4. Select "Continue without an account" (for local testing)
   5. Name it "Test User A"
   6. Repeat for "Test User B", "Test User C", etc.
   ```

2. **Load Extension in Each Profile**
   ```
   For EACH profile:
   1. Open that profile's Chrome window
   2. Go to chrome://extensions/
   3. Enable Developer mode
   4. Click "Load unpacked"
   5. Select the extension/ folder
   ```

3. **Test Matching**
   ```
   Profile A (Alice):
   1. Open an AI article (arxiv, tech blog, etc.)
   2. Wait 30+ seconds (dwell threshold)
   3. Extension sends data to backend

   Profile B (Bob):
   1. Open a similar AI article
   2. Wait 30+ seconds
   3. Extension shows: "1 person is also exploring AI!"
   ```

### Tips

- Keep each profile window open side-by-side
- Use different browser windows (not tabs)
- Each profile has its own unique user ID
- You can have as many profiles as you want

---

## Solution 2: Test Data Seeding Script

Create synthetic users programmatically by calling the API directly.

### Basic Seeding Script

```python
# scripts/seed_test_data.py
import httpx
import uuid
from datetime import datetime
import random

API_URL = "http://localhost:8000/api/v1/sync_mind"

# Simulated users with different interests
TEST_USERS = [
    {
        "user_id": f"test-ai-alice-{uuid.uuid4().hex[:8]}",
        "interest": "AI/ML",
        "content": """
        This paper introduces the Transformer architecture, a novel approach
        that relies entirely on attention mechanisms. The model achieves
        state-of-the-art results on machine translation benchmarks.
        The key innovation is the self-attention mechanism that allows
        the model to weigh the importance of different words in a sequence.
        """
    },
    {
        "user_id": f"test-ai-bob-{uuid.uuid4().hex[:8]}",
        "interest": "AI/ML",
        "content": """
        Large language models have revolutionized natural language processing.
        GPT-4 demonstrates emergent reasoning capabilities through scale.
        The attention mechanism allows models to focus on relevant context.
        Training on diverse internet text enables broad generalization.
        """
    },
    {
        "user_id": f"test-cooking-charlie-{uuid.uuid4().hex[:8]}",
        "interest": "Cooking",
        "content": """
        The perfect risotto requires patience and constant stirring.
        Start with a soffritto of onions, add arborio rice, and slowly
        incorporate warm chicken stock ladle by ladle. The creamy texture
        comes from the starch released during cooking.
        """
    },
    {
        "user_id": f"test-finance-diana-{uuid.uuid4().hex[:8]}",
        "interest": "Finance",
        "content": """
        Quantitative trading strategies use mathematical models to identify
        trading opportunities. High-frequency trading relies on low latency
        and co-location with exchange servers. Statistical arbitrage
        exploits price discrepancies between related securities.
        """
    },
    {
        "user_id": f"test-finance-eve-{uuid.uuid4().hex[:8]}",
        "interest": "Finance",
        "content": """
        The Black-Scholes model provides a framework for option pricing.
        Modern portfolio theory emphasizes diversification to minimize risk
        while maximizing expected returns. Risk management is crucial
        for long-term investment success.
        """
    },
]

def seed_database():
    """Seed the database with test users."""
    print("Seeding test data...")
    print("-" * 50)

    for user in TEST_USERS:
        payload = {
            "user_id": user["user_id"],
            "url": f"https://test.com/{user['interest'].lower().replace('/', '-')}/article",
            "title": f"Test article about {user['interest']}",
            "raw_text": user["content"],
            "dwell_time_seconds": random.randint(30, 300),
            "timestamp": datetime.utcnow().isoformat()
        }

        try:
            response = httpx.post(API_URL, json=payload, timeout=30.0)
            result = response.json()

            print(f"\n{user['user_id']}")
            print(f"  Interest: {user['interest']}")
            print(f"  Matches: {len(result.get('resonating_users', []))}")

            for match in result.get('resonating_users', []):
                sim = match.get('similarity', 0)
                print(f"    → {match['user_id'][:30]}... ({sim:.0%} similar)")

        except Exception as e:
            print(f"  Error: {e}")

    print("\n" + "-" * 50)
    print("Seeding complete!")

if __name__ == "__main__":
    seed_database()
```

### Expected Output

```
Seeding test data...
--------------------------------------------------

test-ai-alice-a1b2c3d4
  Interest: AI/ML
  Matches: 0

test-ai-bob-e5f6g7h8
  Interest: AI/ML
  Matches: 1
    → test-ai-alice-a1b2c3d4... (89% similar)

test-cooking-charlie-i9j0k1l2
  Interest: Cooking
  Matches: 0

test-finance-diana-m3n4o5p6
  Interest: Finance
  Matches: 0

test-finance-eve-q7r8s9t0
  Interest: Finance
  Matches: 1
    → test-finance-diana-m3n4o5... (85% similar)

--------------------------------------------------
Seeding complete!
```

### Running the Script

```bash
cd resonance-graph
python scripts/seed_test_data.py
```

---

## Solution 3: Direct ChromaDB Seeding

Bypass the API and seed embeddings directly into ChromaDB.

### When to Use

- Testing specific similarity scenarios
- Performance testing with many records
- Testing edge cases

### Script

```python
# scripts/seed_chroma_directly.py
import chromadb
from datetime import datetime
import uuid
import numpy as np

# Create pre-computed embeddings for test scenarios
# In production, you'd use the actual embedding model

def create_test_embeddings():
    """Create synthetic embeddings for different topics."""
    # Base vectors for different topics (simplified to 10 dimensions)
    # Real embeddings would be 768-1536 dimensions

    # AI topic cluster
    ai_base = np.array([0.8, 0.15, 0.05, 0.02, 0.03, 0.01, 0.02, 0.01, 0.01, 0.01])

    # Cooking topic cluster
    cooking_base = np.array([0.1, 0.85, 0.7, 0.5, 0.3, 0.2, 0.1, 0.05, 0.02, 0.01])

    # Finance topic cluster
    finance_base = np.array([0.3, 0.2, 0.1, 0.05, 0.8, 0.7, 0.6, 0.4, 0.3, 0.2])

    return {
        "ai_user_1": {
            "embedding": (ai_base + np.random.normal(0, 0.02, 10)).tolist(),
            "metadata": {
                "user_id": "ai-alice-001",
                "source_url": "https://arxiv.org/transformer-paper",
                "content_summary": "Paper on attention mechanisms",
                "context_tags": "AI,Transformers,NLP",
                "timestamp": datetime.utcnow().isoformat()
            }
        },
        "ai_user_2": {
            "embedding": (ai_base + np.random.normal(0, 0.02, 10)).tolist(),
            "metadata": {
                "user_id": "ai-bob-002",
                "source_url": "https://openai.com/gpt4",
                "content_summary": "GPT-4 technical analysis",
                "context_tags": "AI,GPT,LLM",
                "timestamp": datetime.utcnow().isoformat()
            }
        },
        "cooking_user": {
            "embedding": cooking_base.tolist(),
            "metadata": {
                "user_id": "cook-charlie-003",
                "source_url": "https://allrecipes.com/pasta",
                "content_summary": "Italian pasta recipe",
                "context_tags": "Cooking,Italian,Recipes",
                "timestamp": datetime.utcnow().isoformat()
            }
        },
        "finance_user": {
            "embedding": finance_base.tolist(),
            "metadata": {
                "user_id": "fin-diana-004",
                "source_url": "https://bloomberg.com/markets",
                "content_summary": "Market analysis report",
                "context_tags": "Finance,Markets,Trading",
                "timestamp": datetime.utcnow().isoformat()
            }
        }
    }

def seed_directly():
    """Seed ChromaDB directly with test data."""
    # Connect to same database as backend
    client = chromadb.PersistentClient(path="./backend/chroma_data")

    # Get or create collection (same as backend uses)
    collection = client.get_or_create_collection(
        name="resonance_events",
        metadata={"hnsw:space": "cosine"}
    )

    test_data = create_test_embeddings()

    for name, data in test_data.items():
        event_id = str(uuid.uuid4())
        collection.upsert(
            ids=[event_id],
            embeddings=[data["embedding"]],
            metadatas=[data["metadata"]]
        )
        print(f"Seeded: {name} ({data['metadata']['user_id']})")

    # Verify with a query
    print("\n--- Verification Query ---")
    ai_embedding = test_data["ai_user_1"]["embedding"]
    results = collection.query(
        query_embeddings=[ai_embedding],
        n_results=5,
        include=["metadatas", "distances"]
    )

    print("Similar to AI User 1:")
    for i, meta in enumerate(results["metadatas"][0]):
        distance = results["distances"][0][i]
        similarity = 1 - distance
        print(f"  {meta['user_id']}: {similarity:.1%} similar")

if __name__ == "__main__":
    seed_directly()
```

---

## Solution 4: API Testing with curl

Quick testing without writing Python scripts.

### Basic Request

```bash
# Seed a user
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-001",
    "url": "https://example.com/ai-article",
    "raw_text": "Machine learning and artificial intelligence are transforming...",
    "dwell_time_seconds": 45
  }'
```

### Seed Multiple Users (Bash Script)

```bash
#!/bin/bash
# scripts/seed_curl.sh

API="http://localhost:8000/api/v1/sync_mind"

# AI User 1
curl -s -X POST $API \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alice-ai-001",
    "url": "https://arxiv.org/paper1",
    "raw_text": "Transformer architecture uses attention mechanisms for NLP tasks.",
    "dwell_time_seconds": 60
  }' | jq .

# AI User 2
curl -s -X POST $API \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "bob-ai-002",
    "url": "https://arxiv.org/paper2",
    "raw_text": "Large language models demonstrate emergent capabilities at scale.",
    "dwell_time_seconds": 45
  }' | jq .

# Cooking User
curl -s -X POST $API \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "charlie-cook-003",
    "url": "https://recipes.com/pasta",
    "raw_text": "The perfect pasta requires fresh ingredients and proper timing.",
    "dwell_time_seconds": 30
  }' | jq .

echo "Done seeding!"
```

### Running

```bash
chmod +x scripts/seed_curl.sh
./scripts/seed_curl.sh
```

---

## Understanding Why This Works

### Key Insight: Location Doesn't Matter

The Resonance Graph matches on **semantic similarity**, not geographic location or network origin.

```
Tokyo user reads "Transformer architecture paper"
   → Embedding: [0.82, 0.15, 0.03, ...]

New York user reads "GPT-4 technical report"
   → Embedding: [0.79, 0.18, 0.05, ...]

Cosine Similarity: 0.94 → MATCH!

The matching algorithm doesn't care where the HTTP request came from.
```

### What the Backend Sees

```
Request 1: { user_id: "alice", url: "...", raw_text: "AI content..." }
Request 2: { user_id: "bob", url: "...", raw_text: "AI content..." }

The backend:
1. Processes each request identically
2. Generates embeddings from content
3. Stores in ChromaDB
4. Finds similar embeddings
5. Returns matches

Whether alice and bob are:
- Different Chrome profiles on your laptop
- Seeded from a Python script
- Real users from different countries

The matching logic is the same!
```

---

## Testing Scenarios

### Scenario 1: Perfect Match

Two users reading the exact same content.

```python
user1_content = "Machine learning tutorial introduction"
user2_content = "Machine learning tutorial introduction"
# Expected: Very high similarity (>0.95)
```

### Scenario 2: Similar Topic, Different Content

Two users reading about the same topic but different articles.

```python
user1_content = "Transformer architecture for NLP"
user2_content = "BERT model for text classification"
# Expected: High similarity (0.75-0.90)
```

### Scenario 3: Unrelated Topics

Two users with completely different interests.

```python
user1_content = "Deep learning neural networks"
user2_content = "Best chocolate cake recipe"
# Expected: Low similarity (<0.5)
```

### Scenario 4: Edge Case - Ambiguous Content

Content that could match multiple topics.

```python
user1_content = "Python programming tutorial"
user2_content = "Python snake care guide"
# Expected: Lower than expected (different domains)
```

### Scenario 5: Time Window Filtering

Test that old content doesn't match.

```python
# 1. Seed user with old timestamp
# 2. Seed current user
# 3. Verify no match (if TIME_WINDOW_HOURS = 24)
```

---

## Testing Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         LOCAL DEVELOPMENT SETUP                             │
│                                                                             │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐  │
│  │ Chrome Profile A    │  │ Chrome Profile B    │  │ Chrome Profile C    │  │
│  │ (Manual Testing)    │  │ (Manual Testing)    │  │ (Manual Testing)    │  │
│  │ UUID: alice-123     │  │ UUID: bob-456       │  │ UUID: charlie-789   │  │
│  └──────────┬──────────┘  └──────────┬──────────┘  └──────────┬──────────┘  │
│             │                        │                        │             │
│             └────────────────────────┼────────────────────────┘             │
│                                      │                                      │
│  ┌───────────────────────────────────┼───────────────────────────────────┐  │
│  │                                   │                                   │  │
│  │  ┌─────────────────┐              │              ┌─────────────────┐  │  │
│  │  │ Python Seed     │──────────────┼──────────────│ curl/httpie     │  │  │
│  │  │ Script          │              │              │ Commands        │  │  │
│  │  └────────┬────────┘              │              └────────┬────────┘  │  │
│  │           │                       │                       │           │  │
│  │           └───────────────────────┼───────────────────────┘           │  │
│  │                                   ▼                                   │  │
│  │            ┌──────────────────────────────────────────┐               │  │
│  │            │         FastAPI Backend                  │               │  │
│  │            │         localhost:8000                   │               │  │
│  │            └──────────────────────┬───────────────────┘               │  │
│  │                                   │                                   │  │
│  │            ┌──────────────────────▼───────────────────┐               │  │
│  │            │         ChromaDB                         │               │  │
│  │            │         ./chroma_data/                   │               │  │
│  │            │                                          │               │  │
│  │            │  ┌─────────┬─────────┬─────────────────┐ │               │  │
│  │            │  │ alice   │ bob     │ synthetic-001   │ │               │  │
│  │            │  │ vectors │ vectors │ vectors         │ │               │  │
│  │            │  └─────────┴─────────┴─────────────────┘ │               │  │
│  │            └──────────────────────────────────────────┘               │  │
│  │                                                                       │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  All test approaches hit the SAME backend and database                      │
│  Resonance matching works identically for real or simulated users           │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Practice Exercises

### Exercise 1: Create Test Users

Write a seeding script that creates 10 users across 3 topic clusters (AI, Sports, Music).

<details>
<summary>Solution</summary>

```python
import httpx
import uuid

API_URL = "http://localhost:8000/api/v1/sync_mind"

TOPIC_CONTENT = {
    "AI": [
        "Neural networks and deep learning fundamentals",
        "Natural language processing with transformers",
        "Computer vision and image recognition",
    ],
    "Sports": [
        "Basketball training and conditioning tips",
        "Soccer tactics and team strategies",
        "Marathon running and endurance training",
    ],
    "Music": [
        "Guitar chord progressions for beginners",
        "Music production with digital audio workstations",
        "Classical piano technique and practice",
    ]
}

def seed_users():
    for topic, contents in TOPIC_CONTENT.items():
        for i, content in enumerate(contents):
            user_id = f"{topic.lower()}-user-{i+1}-{uuid.uuid4().hex[:6]}"

            payload = {
                "user_id": user_id,
                "url": f"https://{topic.lower()}.example.com/article-{i+1}",
                "raw_text": content,
                "dwell_time_seconds": 60
            }

            response = httpx.post(API_URL, json=payload, timeout=30.0)
            result = response.json()

            matches = len(result.get('resonating_users', []))
            print(f"{topic}: {user_id} - {matches} matches")

if __name__ == "__main__":
    seed_users()
```
</details>

### Exercise 2: Test Threshold Sensitivity

Create a script that tests different similarity thresholds to understand matching behavior.

<details>
<summary>Solution</summary>

```python
import httpx
import numpy as np

# First, seed some test data
API_URL = "http://localhost:8000/api/v1/sync_mind"

# Create users with varying similarity
users = [
    ("exact-match-1", "Machine learning is fascinating"),
    ("exact-match-2", "Machine learning is fascinating"),  # Identical
    ("similar-1", "Deep learning and neural networks"),   # Very similar
    ("similar-2", "AI and artificial intelligence"),      # Similar
    ("somewhat-related", "Python programming for data science"),  # Somewhat
    ("unrelated", "Best chocolate cake recipe"),          # Unrelated
]

print("Seeding users...")
for user_id, content in users:
    httpx.post(API_URL, json={
        "user_id": user_id,
        "url": f"https://test.com/{user_id}",
        "raw_text": content,
        "dwell_time_seconds": 60
    }, timeout=30.0)
    print(f"  Seeded: {user_id}")

# Now query and analyze
print("\n\nAnalyzing matches for 'exact-match-1'...")
response = httpx.post(API_URL, json={
    "user_id": "exact-match-1",
    "url": "https://test.com/query",
    "raw_text": "Machine learning is fascinating",
    "dwell_time_seconds": 60
}, timeout=30.0)

result = response.json()
print("\nMatches:")
for match in result.get('resonating_users', []):
    sim = match['similarity']
    print(f"  {match['user_id']}: {sim:.2%}")

print("\nThreshold analysis:")
for threshold in [0.9, 0.8, 0.7, 0.6, 0.5]:
    matches_above = [m for m in result.get('resonating_users', [])
                     if m['similarity'] >= threshold]
    print(f"  >= {threshold:.0%}: {len(matches_above)} matches")
```
</details>

### Exercise 3: Time Window Testing

Test that the time window filter works correctly.

<details>
<summary>Solution</summary>

```python
import httpx
from datetime import datetime, timedelta
import time

API_URL = "http://localhost:8000/api/v1/sync_mind"

# This requires modifying the backend to accept custom timestamps
# For testing, we can simulate by:
# 1. Seed old data
# 2. Wait or manually adjust TIME_WINDOW_HOURS
# 3. Query and verify no matches

print("Time window testing:")
print("-" * 50)

# Create a user now
response = httpx.post(API_URL, json={
    "user_id": "current-user",
    "url": "https://test.com/now",
    "raw_text": "Machine learning fundamentals",
    "dwell_time_seconds": 60
}, timeout=30.0)

matches = len(response.json().get('resonating_users', []))
print(f"Current user - Matches with existing data: {matches}")

# Note: To truly test time window, you would need to:
# 1. Set TIME_WINDOW_HOURS=0.01 (36 seconds) in .env
# 2. Seed data
# 3. Wait 40 seconds
# 4. Query and verify no matches
# 5. Reset TIME_WINDOW_HOURS=24

print("\nTo test time windows properly:")
print("1. Set TIME_WINDOW_HOURS=0.01 in .env")
print("2. Restart backend")
print("3. Run seeding script")
print("4. Wait 40 seconds")
print("5. Query - should have no matches")
```
</details>

---

## Next Steps

You now have a complete toolkit for testing the Resonance Graph locally. Key takeaways:

1. **Multiple Chrome profiles** for manual end-to-end testing
2. **Python seeding scripts** for automated test data
3. **Direct ChromaDB access** for edge case testing
4. **curl commands** for quick API testing

Location doesn't matter - local testing is fully representative of worldwide behavior because matching is based purely on content similarity.

---

## Tutorial Series Complete!

You've completed all 9 tutorials:

1. Python for C++/Java Developers
2. FastAPI Web Framework
3. Uvicorn ASGI Server
4. Pydantic Data Validation
5. ChromaDB Vector Database
6. LLM APIs
7. Chrome Extensions
8. Vector Embeddings & Similarity
9. Local Testing & Multi-User Simulation

You're now ready to develop, test, and extend the Resonance Graph!
