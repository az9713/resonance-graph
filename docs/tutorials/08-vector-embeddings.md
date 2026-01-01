# Tutorial 8: Vector Embeddings & Similarity

This tutorial explains how text is converted to vectors and how similarity is calculated - the core concepts behind semantic search.

---

## Table of Contents

1. [What are Embeddings?](#what-are-embeddings)
2. [How Embeddings are Created](#how-embeddings-are-created)
3. [Understanding Dimensions](#understanding-dimensions)
4. [Cosine Similarity](#cosine-similarity)
5. [Other Distance Metrics](#other-distance-metrics)
6. [Semantic Search vs Keyword Search](#semantic-search-vs-keyword-search)
7. [Practical Examples](#practical-examples)
8. [Practice Exercises](#practice-exercises)

---

## What are Embeddings?

Embeddings are **learned numerical representations** of data. Think of them as coordinates in a high-dimensional space where **similar items are close together**.

### Analogy: City Coordinates

A 2D map gives each city coordinates:
```
New York:  (40.7, -74.0)
Boston:    (42.4, -71.1)
Los Angeles: (34.1, -118.2)
```

Cities that are geographically close have similar coordinates.

### Text Embeddings

An embedding model gives each text "coordinates" in high-dimensional space:
```
"I love programming"     → [0.023, -0.145, 0.892, ..., 0.034]
"Coding is my passion"   → [0.025, -0.142, 0.889, ..., 0.031]  ← Similar!
"I hate vegetables"      → [0.876, 0.234, -0.123, ..., 0.567]  ← Different!
```

Texts with similar meanings have similar vectors.

### Visualization (Simplified to 2D)

```
                      Cooking
                         ●
                         │
                         │         ● "pasta recipe"
                         │        ╱
                         │       ╱
                         │      ●  "Italian cuisine"
     ────────────────────┼─────────────────────────────────────
                         │
                         │                    ● "neural networks"
                         │                   ╱
                         │                  ╱  similar
                         │                 ╱
                         │                ● "machine learning"
                         │
                                            Programming
```

---

## How Embeddings are Created

### The Process

```
┌──────────────────┐
│   Input Text     │
│ "Hello world"    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   Tokenizer      │
│ ["Hello", "world"]│
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   Neural Network │
│  (Trained on     │
│   billions of    │
│   text samples)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   Output Vector  │
│ [0.1, 0.2, ...]  │
│   (1536 numbers) │
└──────────────────┘
```

### What the Model Learns

During training, the model learns to:
1. Place similar texts close together
2. Place different texts far apart
3. Capture semantic relationships (king - man + woman = queen)
4. Understand context ("bank" in finance vs river context)

### You Don't Train the Model

You use pre-trained models via APIs:

```python
from openai import OpenAI

client = OpenAI()

response = client.embeddings.create(
    model="text-embedding-3-small",
    input="Machine learning is fascinating"
)

vector = response.data[0].embedding
# [0.023, -0.145, 0.892, ..., 0.034] - 1536 numbers
```

---

## Understanding Dimensions

### Why 1536 Dimensions?

More dimensions = more nuance captured. But also:
- More storage required
- Slower to compare
- Diminishing returns past a point

### Model Dimensions Comparison

| Model | Dimensions | Notes |
|-------|------------|-------|
| OpenAI text-embedding-3-small | 1536 | Good balance |
| OpenAI text-embedding-3-large | 3072 | More nuanced |
| Google text-embedding-004 | 768 | Faster, smaller |
| Ollama nomic-embed-text | 768 | Local, free |

### What Each Dimension Represents

Individual dimensions don't have human-interpretable meanings. They're abstract features learned during training:
- Maybe dimension 42 captures "formality"
- Maybe dimension 789 captures "technical vs casual"
- We don't know exactly, and it doesn't matter!

What matters: Similar texts → similar vectors.

---

## Cosine Similarity

### The Problem

How do we measure if two vectors are "similar"?

### Cosine Similarity Explained

Cosine similarity measures the **angle** between two vectors, ignoring their lengths.

```
                    B
                   ╱
                  ╱
                 ╱ θ (angle)
                ╱
               ╱
     ─────────●────────→ A
             Origin
```

- **cos(0°) = 1** → Same direction → Identical meaning
- **cos(90°) = 0** → Perpendicular → Unrelated
- **cos(180°) = -1** → Opposite direction → Opposite meaning

### Visual Examples

```
Case 1: Similar (small angle)
         B
        ╱
       ╱ 15°
      ╱
     ●────────→ A
     cos(15°) = 0.97 → Very similar!

Case 2: Different (large angle)
       B
       │
       │ 90°
       │
     ●────────→ A
     cos(90°) = 0 → Unrelated

Case 3: Somewhat related
         B
        ╱
       ╱ 45°
      ╱
     ●────────→ A
     cos(45°) = 0.71 → Somewhat similar
```

### The Formula

```
                    A · B
cosine_similarity = ─────────
                    |A| × |B|

Where:
  A · B = sum of element-wise products
  |A| = magnitude (length) of vector A
```

### Python Implementation

```python
import numpy as np

def cosine_similarity(a: list, b: list) -> float:
    """Calculate cosine similarity between two vectors."""
    a = np.array(a)
    b = np.array(b)

    dot_product = np.dot(a, b)
    magnitude_a = np.linalg.norm(a)
    magnitude_b = np.linalg.norm(b)

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


# Example with simple vectors
vec1 = [1, 0, 0]
vec2 = [1, 0, 0]  # Same direction
vec3 = [0, 1, 0]  # Perpendicular
vec4 = [-1, 0, 0] # Opposite

print(cosine_similarity(vec1, vec2))  # 1.0 (identical)
print(cosine_similarity(vec1, vec3))  # 0.0 (unrelated)
print(cosine_similarity(vec1, vec4))  # -1.0 (opposite)
```

### Why Cosine for Text?

**Ignores magnitude**: Document length doesn't affect similarity.

A 100-word article about AI should match a 10,000-word book about AI - both are about AI, just different lengths.

```
Short article: [0.8, 0.1, 0.1]  (magnitude: 0.82)
Long book:     [0.8, 0.1, 0.1] × 10 = [8, 1, 1]  (magnitude: 8.2)

Euclidean distance: Very different! (different magnitudes)
Cosine similarity: Same! (same direction)
```

---

## Other Distance Metrics

### Euclidean Distance (L2)

Measures straight-line distance. Good when magnitude matters.

```
Distance = √[(x₁-x₂)² + (y₁-y₂)² + ...]

Example:
A = [0, 0]
B = [3, 4]
Distance = √[3² + 4²] = √25 = 5
```

```python
import numpy as np

def euclidean_distance(a: list, b: list) -> float:
    return np.linalg.norm(np.array(a) - np.array(b))
```

### Dot Product (Inner Product)

Simple multiplication and sum. Fast to compute.

```
A · B = a₁×b₁ + a₂×b₂ + ...

Example:
A = [1, 2, 3]
B = [4, 5, 6]
A · B = 1×4 + 2×5 + 3×6 = 32
```

### When to Use What

| Metric | Use When | Example |
|--------|----------|---------|
| Cosine | Text, when length varies | Document similarity |
| Euclidean | Images, spatial data | Image similarity |
| Dot Product | Pre-normalized vectors | Fast search |

### ChromaDB Distance vs Similarity

ChromaDB returns **distance**, not similarity:
```python
# For cosine space:
distance = 1 - cosine_similarity

# So:
distance = 0   → identical
distance = 1   → unrelated
distance = 2   → opposite

# Convert back to similarity:
similarity = 1 - distance
```

---

## Semantic Search vs Keyword Search

### Keyword Search (Traditional)

```
Query: "machine learning"
Match: Documents containing "machine" AND "learning"
Miss:  "AI algorithms that learn from data" (no exact match)
```

### Semantic Search (With Embeddings)

```
Query: "machine learning"
        ↓ embed
    [0.8, 0.15, 0.05, ...]

Search: Find vectors close to query vector

Match: "AI algorithms that learn from data"
       [0.79, 0.16, 0.04, ...]  ← High similarity!

The embedding model knows these mean the same thing.
```

### Comparison

| Aspect | Keyword | Semantic |
|--------|---------|----------|
| "Python programming" matches "coding in Python" | No | Yes |
| "car" matches "automobile" | No | Yes |
| Exact phrase matching | Perfect | Approximate |
| Speed | Faster | Slower |
| Setup | Simple | Requires embedding model |

### When to Use Which

- **Keyword**: Exact matches, product codes, IDs
- **Semantic**: Natural language, finding similar content
- **Hybrid**: Combine both for best results

---

## Practical Examples

### Example 1: Finding Similar Articles

```python
from openai import OpenAI
import numpy as np

client = OpenAI()

def get_embedding(text: str) -> list:
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# Sample articles
articles = [
    "Machine learning enables computers to learn from data",
    "Deep learning uses neural networks with many layers",
    "The best pasta recipe requires fresh ingredients",
    "Stock market showed gains in tech sector today",
    "Neural networks are inspired by biological brains"
]

# Embed all articles
embeddings = [get_embedding(article) for article in articles]

# Query
query = "artificial intelligence and neural networks"
query_embedding = get_embedding(query)

# Find similar
results = []
for i, (article, emb) in enumerate(zip(articles, embeddings)):
    sim = cosine_similarity(query_embedding, emb)
    results.append((sim, article))

# Sort by similarity
results.sort(reverse=True)

print("Query:", query)
print("\nResults:")
for sim, article in results:
    print(f"  {sim:.3f}: {article[:50]}...")
```

Output:
```
Query: artificial intelligence and neural networks

Results:
  0.891: Neural networks are inspired by biological brains...
  0.867: Deep learning uses neural networks with many layers...
  0.823: Machine learning enables computers to learn from data...
  0.312: Stock market showed gains in tech sector today...
  0.198: The best pasta recipe requires fresh ingredients...
```

### Example 2: Content Clustering

```python
# Using the same embeddings from above

# Find clusters of similar content
threshold = 0.7

for i, (article_i, emb_i) in enumerate(zip(articles, embeddings)):
    similar = []
    for j, (article_j, emb_j) in enumerate(zip(articles, embeddings)):
        if i != j:
            sim = cosine_similarity(emb_i, emb_j)
            if sim > threshold:
                similar.append((sim, article_j[:30]))

    if similar:
        print(f"\n{article_i[:30]}...")
        print("  Similar to:")
        for sim, art in sorted(similar, reverse=True):
            print(f"    {sim:.2f}: {art}...")
```

### Example 3: Resonance Graph Matching

```python
# Simplified version of how Resonance Graph works

def find_resonating_users(
    user_embedding: list,
    all_embeddings: list,
    user_ids: list,
    current_user: str,
    threshold: float = 0.75
) -> list:
    """Find users with similar interests."""
    matches = []

    for emb, user_id in zip(all_embeddings, user_ids):
        if user_id == current_user:
            continue  # Skip self

        similarity = cosine_similarity(user_embedding, emb)
        if similarity >= threshold:
            matches.append({
                "user_id": user_id,
                "similarity": similarity
            })

    # Sort by similarity
    matches.sort(key=lambda x: x["similarity"], reverse=True)
    return matches

# Usage
alice_reading = get_embedding("Article about transformer architecture in NLP")
bob_reading = get_embedding("Discussion about attention mechanisms in AI")
charlie_reading = get_embedding("Best chocolate cake recipe")

embeddings = [alice_reading, bob_reading, charlie_reading]
users = ["alice", "bob", "charlie"]

# Find who resonates with Alice
matches = find_resonating_users(
    alice_reading, embeddings, users, "alice", threshold=0.75
)

print("Users resonating with Alice:")
for match in matches:
    print(f"  {match['user_id']}: {match['similarity']:.2%} similar")

# Output:
# Users resonating with Alice:
#   bob: 89% similar
# (Charlie not shown - cooking is below 75% threshold)
```

---

## Practice Exercises

### Exercise 1: Similarity Calculator

Write a function that takes two texts and returns their cosine similarity.

```python
# Your code here

# Expected:
# similarity("I love dogs", "Dogs are great pets") → ~0.75+
# similarity("I love dogs", "The stock market crashed") → ~0.2 or less
```

<details>
<summary>Solution</summary>

```python
from openai import OpenAI
import numpy as np

client = OpenAI()

def text_similarity(text1: str, text2: str) -> float:
    # Get embeddings
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=[text1, text2]
    )

    emb1 = np.array(response.data[0].embedding)
    emb2 = np.array(response.data[1].embedding)

    # Calculate cosine similarity
    return np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))

# Test
print(text_similarity("I love dogs", "Dogs are great pets"))
print(text_similarity("I love dogs", "The stock market crashed"))
```
</details>

### Exercise 2: Find Outliers

Given a list of texts, find which ones are "outliers" (don't fit with the rest).

```python
# Your code here

texts = [
    "Python is a great programming language",
    "JavaScript is used for web development",
    "The Eiffel Tower is in Paris",  # Outlier!
    "Java is popular for enterprise software",
    "C++ is used for system programming",
    "My cat loves to sleep all day"  # Outlier!
]

# Find texts that are dissimilar to the group average
```

<details>
<summary>Solution</summary>

```python
from openai import OpenAI
import numpy as np

client = OpenAI()

def find_outliers(texts: list, threshold: float = 0.5) -> list:
    # Get all embeddings
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    embeddings = [np.array(d.embedding) for d in response.data]

    # Calculate average embedding
    avg_embedding = np.mean(embeddings, axis=0)

    # Find texts that are far from average
    outliers = []
    for text, emb in zip(texts, embeddings):
        sim = np.dot(emb, avg_embedding) / (np.linalg.norm(emb) * np.linalg.norm(avg_embedding))
        if sim < threshold:
            outliers.append((text, sim))

    return sorted(outliers, key=lambda x: x[1])

texts = [
    "Python is a great programming language",
    "JavaScript is used for web development",
    "The Eiffel Tower is in Paris",
    "Java is popular for enterprise software",
    "C++ is used for system programming",
    "My cat loves to sleep all day"
]

outliers = find_outliers(texts, threshold=0.6)
print("Outliers:")
for text, sim in outliers:
    print(f"  {sim:.2f}: {text}")
```
</details>

### Exercise 3: Topic Classifier

Create a simple topic classifier using embeddings.

```python
# Your code here

# Topics with example texts
topics = {
    "technology": "computers, software, programming, AI",
    "sports": "football, basketball, soccer, athletics",
    "cooking": "recipes, ingredients, kitchen, baking"
}

# Classify these:
texts_to_classify = [
    "The new iPhone features AI capabilities",
    "Lakers won against Celtics last night",
    "Add flour and eggs to make the dough"
]
```

<details>
<summary>Solution</summary>

```python
from openai import OpenAI
import numpy as np

client = OpenAI()

def classify_topics(topics: dict, texts: list) -> list:
    # Get topic embeddings
    topic_names = list(topics.keys())
    topic_descriptions = list(topics.values())

    topic_response = client.embeddings.create(
        model="text-embedding-3-small",
        input=topic_descriptions
    )
    topic_embeddings = {
        name: np.array(topic_response.data[i].embedding)
        for i, name in enumerate(topic_names)
    }

    # Classify each text
    results = []
    for text in texts:
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        text_emb = np.array(response.data[0].embedding)

        # Find most similar topic
        best_topic = None
        best_sim = -1

        for topic_name, topic_emb in topic_embeddings.items():
            sim = np.dot(text_emb, topic_emb) / (
                np.linalg.norm(text_emb) * np.linalg.norm(topic_emb)
            )
            if sim > best_sim:
                best_sim = sim
                best_topic = topic_name

        results.append((text, best_topic, best_sim))

    return results

topics = {
    "technology": "computers, software, programming, AI",
    "sports": "football, basketball, soccer, athletics",
    "cooking": "recipes, ingredients, kitchen, baking"
}

texts = [
    "The new iPhone features AI capabilities",
    "Lakers won against Celtics last night",
    "Add flour and eggs to make the dough"
]

for text, topic, confidence in classify_topics(topics, texts):
    print(f"{topic} ({confidence:.0%}): {text}")
```
</details>

---

## Next Steps

Now that you understand embeddings and similarity, continue to:
- [Tutorial 9: Local Testing & Multi-User Simulation](./09-local-testing.md)
