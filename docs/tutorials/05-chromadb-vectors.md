# Tutorial 5: ChromaDB - Vector Database

ChromaDB is a vector database that stores and queries high-dimensional vectors. This is the technology that enables semantic similarity matching in Resonance Graph.

---

## Table of Contents

1. [What is a Vector Database?](#what-is-a-vector-database)
2. [Why Vectors?](#why-vectors)
3. [ChromaDB Basics](#chromadb-basics)
4. [Adding Data](#adding-data)
5. [Querying Data](#querying-data)
6. [Filtering with Where Clauses](#filtering-with-where-clauses)
7. [Distance Metrics](#distance-metrics)
8. [Persistence](#persistence)
9. [Practice Exercises](#practice-exercises)

---

## What is a Vector Database?

### Traditional Database Query

```sql
SELECT * FROM users WHERE age > 30 AND city = 'NYC';
```
This finds exact matches based on structured criteria.

### Vector Database Query

```python
query_vector = [0.1, 0.5, 0.3, ..., 0.7]  # 1536 numbers
results = db.query(query_vector, top_k=5)  # 5 most similar vectors
```
This finds items that are "semantically similar" based on vector proximity.

### Comparison

| Feature | Traditional DB | Vector DB |
|---------|---------------|-----------|
| Data Type | Rows with columns | Vectors (arrays of numbers) |
| Query | Exact match (WHERE) | Similarity (nearest neighbor) |
| Use Case | Structured data | Semantic search, recommendations |
| Example | Find user by ID | Find similar documents |

---

## Why Vectors?

### The Magic of Embeddings

AI models can convert text, images, or other data into **vectors** where **similar meanings = nearby vectors**.

```
Text                          Vector (simplified)
─────────────────────────────────────────────────────────
"I love programming"      →   [0.2, 0.8, 0.1, ...]
"Coding is my passion"    →   [0.21, 0.79, 0.12, ...]  ← Very similar!
"I hate vegetables"       →   [0.9, 0.1, 0.7, ...]     ← Very different!
```

### Visualizing the Concept

Imagine a 2D map where each point represents a piece of text:

```
                     Cooking ●
                           │
                           │         ● Pasta recipe
                           │
                           │
    ───────────────────────┼────────────────────────────────────
                           │
                           │                    ● AI paper
                           │                   ╱
                           │                  ╱  (close together)
                           │                 ╱
                           │                ● ML article
                           │
                                              Programming ●
```

In reality, these vectors have 768-3072 dimensions, but the concept is the same: similar content = nearby points.

---

## ChromaDB Basics

### Installation

```bash
pip install chromadb
```

### Creating a Client

```python
import chromadb

# Option 1: In-memory (data lost when program exits)
client = chromadb.Client()

# Option 2: Persistent (data saved to disk)
client = chromadb.PersistentClient(path="./chroma_data")
```

### Collections

A collection is like a table. Each collection stores vectors with the same structure.

```python
# Create or get a collection
collection = client.get_or_create_collection(
    name="my_documents",
    metadata={"hnsw:space": "cosine"}  # Use cosine similarity
)

# List all collections
collections = client.list_collections()

# Get existing collection
collection = client.get_collection("my_documents")

# Delete a collection
client.delete_collection("my_documents")
```

---

## Adding Data

### Basic Add

```python
collection.add(
    ids=["doc1", "doc2", "doc3"],           # Unique identifiers
    embeddings=[
        [0.1, 0.2, 0.3, ...],                # Vector for doc1
        [0.4, 0.5, 0.6, ...],                # Vector for doc2
        [0.1, 0.2, 0.35, ...],               # Vector for doc3
    ],
    metadatas=[                              # Optional metadata
        {"source": "web", "author": "Alice"},
        {"source": "book", "author": "Bob"},
        {"source": "web", "author": "Charlie"},
    ],
    documents=[                              # Optional: original text
        "Machine learning is fascinating",
        "Cooking recipes for beginners",
        "Deep learning neural networks",
    ]
)
```

### Upsert (Insert or Update)

```python
# If ID exists, update it. If not, insert.
collection.upsert(
    ids=["doc1"],
    embeddings=[[0.15, 0.25, 0.35, ...]],
    metadatas=[{"source": "web", "author": "Alice", "updated": True}]
)
```

### Update Existing

```python
# Update only specific fields
collection.update(
    ids=["doc1"],
    metadatas=[{"author": "Alice Smith"}]  # Only update metadata
)
```

### Delete

```python
# Delete by ID
collection.delete(ids=["doc1", "doc2"])

# Delete by filter
collection.delete(where={"source": "web"})
```

---

## Querying Data

### Basic Query

```python
results = collection.query(
    query_embeddings=[[0.1, 0.2, 0.3, ...]],  # Find similar to this
    n_results=5                                # Return top 5
)

print(results)
# {
#     'ids': [['doc3', 'doc1', 'doc2']],  # Ordered by similarity
#     'distances': [[0.01, 0.15, 0.89]],  # Lower = more similar
#     'metadatas': [[{...}, {...}, {...}]],
#     'documents': [[...], [...], [...]],
#     'embeddings': None  # Not included by default
# }
```

### Include Specific Fields

```python
results = collection.query(
    query_embeddings=[[0.1, 0.2, 0.3, ...]],
    n_results=5,
    include=["documents", "metadatas", "distances", "embeddings"]
)
```

### Query Multiple Vectors at Once

```python
results = collection.query(
    query_embeddings=[
        [0.1, 0.2, 0.3, ...],  # Query 1
        [0.4, 0.5, 0.6, ...]   # Query 2
    ],
    n_results=3
)

# Results for query 1
results['ids'][0]       # ['doc1', 'doc2', 'doc3']
results['distances'][0] # [0.01, 0.15, 0.3]

# Results for query 2
results['ids'][1]       # ['doc5', 'doc6', 'doc7']
results['distances'][1] # [0.02, 0.12, 0.4]
```

### Get by ID

```python
# Get specific documents by ID
results = collection.get(
    ids=["doc1", "doc2"],
    include=["documents", "metadatas", "embeddings"]
)
```

---

## Filtering with Where Clauses

### Exact Match

```python
results = collection.query(
    query_embeddings=[[...]],
    n_results=5,
    where={"author": "Alice"}  # Only Alice's documents
)
```

### Comparison Operators

```python
# Greater than
where={"age": {"$gt": 30}}

# Greater than or equal
where={"age": {"$gte": 30}}

# Less than
where={"age": {"$lt": 30}}

# Less than or equal
where={"age": {"$lte": 30}}

# Not equal
where={"status": {"$ne": "deleted"}}

# In list
where={"category": {"$in": ["tech", "science"]}}

# Not in list
where={"category": {"$nin": ["spam", "deleted"]}}
```

### Logical Operators

```python
# AND
where={
    "$and": [
        {"source": "web"},
        {"timestamp": {"$gte": "2024-01-01"}}
    ]
}

# OR
where={
    "$or": [
        {"author": "Alice"},
        {"author": "Bob"}
    ]
}

# Nested
where={
    "$and": [
        {"status": "active"},
        {
            "$or": [
                {"priority": "high"},
                {"deadline": {"$lt": "2024-02-01"}}
            ]
        }
    ]
}
```

### Where Document (Text Search)

```python
# Search document text (basic substring match)
results = collection.query(
    query_embeddings=[[...]],
    n_results=5,
    where_document={"$contains": "machine learning"}
)
```

---

## Distance Metrics

### Cosine Similarity (Default for Text)

- Measures the **angle** between vectors
- Range: -1 (opposite) to 1 (identical)
- **Ignores magnitude** (vector length)
- Best for: Text embeddings

```python
collection = client.create_collection(
    name="text_docs",
    metadata={"hnsw:space": "cosine"}
)
```

**ChromaDB returns distance, not similarity**:
- Distance = 1 - cosine_similarity
- Distance 0 = identical
- Distance 2 = opposite

### Euclidean Distance (L2)

- Measures **straight-line distance**
- Range: 0 (identical) to infinity
- **Sensitive to magnitude**
- Best for: Image embeddings, when magnitude matters

```python
collection = client.create_collection(
    name="images",
    metadata={"hnsw:space": "l2"}
)
```

### Inner Product (IP)

- Dot product of vectors
- Faster computation
- Best for: Normalized vectors

```python
collection = client.create_collection(
    name="fast_search",
    metadata={"hnsw:space": "ip"}
)
```

### Choosing a Metric

| Use Case | Metric | Why |
|----------|--------|-----|
| Text similarity | cosine | Ignores document length |
| Image similarity | l2 | Preserves magnitude info |
| Normalized vectors | ip | Fastest, equivalent to cosine |

---

## Persistence

### Persistent Client

```python
import chromadb

# Data is automatically saved to disk
client = chromadb.PersistentClient(path="./chroma_data")

# Create collection
collection = client.get_or_create_collection("my_docs")

# Add data
collection.add(ids=["1"], embeddings=[[0.1, 0.2, 0.3]])

# Data is saved automatically
# No need to call save() or close()
```

### Directory Structure

```
chroma_data/
├── chroma.sqlite3      # Metadata, IDs, documents
└── xxxxxxxx-xxxx-...   # Vector index files
    ├── data_level0.bin
    ├── header.bin
    ├── index_metadata.json
    └── length.bin
```

### Backup and Restore

```bash
# Backup: just copy the directory
cp -r chroma_data/ chroma_backup/

# Restore: copy back
cp -r chroma_backup/ chroma_data/
```

### Reset

```python
# Delete all data
client.reset()  # Deletes all collections

# Or delete specific collection
client.delete_collection("my_docs")

# Or delete the directory
import shutil
shutil.rmtree("./chroma_data")
```

---

## In Resonance Graph

Here's how Resonance Graph uses ChromaDB:

```python
# 1. User reads content
raw_text = "Article about transformer architecture in NLP..."

# 2. Generate summary (via LLM)
summary = "Discussion of attention mechanisms in neural networks"

# 3. Generate embedding (via embedding model)
embedding = openai.embeddings.create(
    model="text-embedding-3-small",
    input=summary
).data[0].embedding  # [0.1, 0.2, ..., 0.n]

# 4. Store in ChromaDB
collection.upsert(
    ids=[event_id],
    embeddings=[embedding],
    metadatas=[{
        "user_id": "user-abc",
        "source_url": "https://arxiv.org/...",
        "content_summary": summary,
        "timestamp": "2024-01-15T10:30:00Z"
    }]
)

# 5. Find similar users
results = collection.query(
    query_embeddings=[embedding],
    n_results=5,
    where={
        "user_id": {"$ne": "user-abc"},  # Exclude self
        # Time filter would go here
    }
)

# 6. Calculate similarity and return matches
for i, distance in enumerate(results['distances'][0]):
    similarity = 1 - distance  # Convert distance to similarity
    if similarity > 0.75:  # Threshold
        user_id = results['metadatas'][0][i]['user_id']
        # This user has similar interests!
```

---

## Practice Exercises

### Exercise 1: Basic CRUD

Create a collection, add 5 documents with embeddings, query for similar ones, then delete one.

```python
# Your code here

# Hints:
# 1. Use fake embeddings (simple lists of numbers)
# 2. Add metadata for filtering
# 3. Query and print results
# 4. Delete by ID
```

<details>
<summary>Solution</summary>

```python
import chromadb

client = chromadb.Client()  # In-memory for practice

collection = client.create_collection(
    name="practice",
    metadata={"hnsw:space": "cosine"}
)

# Add documents with fake embeddings (in reality, use an embedding model)
collection.add(
    ids=["doc1", "doc2", "doc3", "doc4", "doc5"],
    embeddings=[
        [0.1, 0.2, 0.3],  # AI topic
        [0.15, 0.25, 0.35],  # Similar to doc1
        [0.8, 0.1, 0.05],  # Cooking topic
        [0.82, 0.12, 0.06],  # Similar to doc3
        [0.5, 0.5, 0.5],  # Neutral
    ],
    metadatas=[
        {"topic": "AI", "author": "Alice"},
        {"topic": "AI", "author": "Bob"},
        {"topic": "Cooking", "author": "Charlie"},
        {"topic": "Cooking", "author": "Diana"},
        {"topic": "General", "author": "Eve"},
    ],
    documents=[
        "Machine learning is great",
        "Neural networks are powerful",
        "Best pasta recipe",
        "How to bake bread",
        "Random thoughts about life",
    ]
)

# Query for similar to AI topic
results = collection.query(
    query_embeddings=[[0.1, 0.2, 0.3]],
    n_results=3,
    include=["documents", "metadatas", "distances"]
)

print("Similar to AI query:")
for i in range(len(results['ids'][0])):
    print(f"  {results['ids'][0][i]}: {results['documents'][0][i]}")
    print(f"    Distance: {results['distances'][0][i]:.4f}")

# Delete one document
collection.delete(ids=["doc5"])
print(f"\nCollection count: {collection.count()}")  # 4
```
</details>

### Exercise 2: Filtering

Query for documents with similarity > 0.8 from a specific author.

```python
# Your code here
```

<details>
<summary>Solution</summary>

```python
# Using the same collection from Exercise 1
results = collection.query(
    query_embeddings=[[0.1, 0.2, 0.3]],
    n_results=10,
    where={"topic": "AI"},  # Filter by topic
    include=["documents", "metadatas", "distances"]
)

# Filter by similarity threshold
threshold = 0.2  # Distance threshold (lower = more similar)
for i in range(len(results['ids'][0])):
    distance = results['distances'][0][i]
    if distance < threshold:
        print(f"Match: {results['documents'][0][i]}")
        print(f"  Author: {results['metadatas'][0][i]['author']}")
        print(f"  Similarity: {1 - distance:.2f}")
```
</details>

### Exercise 3: Simulating Resonance

Create a mini version of the Resonance Graph matching system.

```python
# Your code here

# Steps:
# 1. Add 3 users with their reading embeddings
# 2. Query to find matches for each user
# 3. Print "resonating" pairs (similarity > 0.7, excluding self)
```

<details>
<summary>Solution</summary>

```python
import chromadb
from datetime import datetime

client = chromadb.Client()
collection = client.create_collection(
    name="resonance",
    metadata={"hnsw:space": "cosine"}
)

# Simulate 3 users reading different content
users = [
    {
        "user_id": "alice",
        "embedding": [0.8, 0.15, 0.05],  # AI interest
        "content": "Reading about transformers"
    },
    {
        "user_id": "bob",
        "embedding": [0.78, 0.18, 0.04],  # Also AI interest!
        "content": "Learning about GPT models"
    },
    {
        "user_id": "charlie",
        "embedding": [0.1, 0.85, 0.05],  # Cooking interest
        "content": "Best Italian recipes"
    }
]

# Add all users
for user in users:
    collection.add(
        ids=[f"{user['user_id']}-{datetime.now().isoformat()}"],
        embeddings=[user['embedding']],
        metadatas=[{
            "user_id": user['user_id'],
            "content": user['content'],
            "timestamp": datetime.now().isoformat()
        }]
    )

# Find resonance for each user
print("Finding resonance matches:\n")
for user in users:
    results = collection.query(
        query_embeddings=[user['embedding']],
        n_results=10,
        where={"user_id": {"$ne": user['user_id']}}  # Exclude self
    )

    print(f"{user['user_id'].upper()} reading '{user['content']}':")

    found_match = False
    for i in range(len(results['ids'][0])):
        distance = results['distances'][0][i]
        similarity = 1 - distance

        if similarity > 0.7:  # Threshold
            found_match = True
            match_user = results['metadatas'][0][i]['user_id']
            match_content = results['metadatas'][0][i]['content']
            print(f"  ✓ Resonates with {match_user} ({similarity:.0%})")
            print(f"    → {match_content}")

    if not found_match:
        print("  No resonating users found")
    print()
```
</details>

---

## Next Steps

Now that you understand ChromaDB, continue to:
- [Tutorial 6: LLM APIs](./06-llm-apis.md)
