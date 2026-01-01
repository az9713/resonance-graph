# Resonance Graph - Use Cases & Tutorials

**Resonance Graph: The AI Social Graph for Intellectual Connection**

> 12 hands-on use cases to help you understand and explore the Resonance Graph AI Social Graph system.

---

## Table of Contents

1. [Getting Started Use Cases](#getting-started-use-cases)
   - Use Case 1: Your First Resonance
   - Use Case 2: Understanding Similarity Scores
   - Use Case 3: Exploring Topic Tags
2. [Intermediate Use Cases](#intermediate-use-cases)
   - Use Case 4: Multi-Topic Profile Building
   - Use Case 5: Real-Time Matching
   - Use Case 6: Understanding the Time Window
3. [Advanced Use Cases](#advanced-use-cases)
   - Use Case 7: Simulating a Study Group
   - Use Case 8: Cross-Domain Discovery
   - Use Case 9: Research Collaboration Finder
4. [Developer Use Cases](#developer-use-cases)
   - Use Case 10: API Integration Testing
   - Use Case 11: Building a Dashboard
   - Use Case 12: Batch Content Processing

---

## Getting Started Use Cases

### Use Case 1: Your First Resonance

**Goal:** Experience the complete resonance workflow from start to finish.

**Time Required:** 10 minutes

**What You'll Learn:**
- How the extension captures content
- How matches are displayed
- The meaning of similarity scores

#### Step-by-Step Instructions

**Step 1: Verify Setup**

First, make sure everything is running:

```bash
# In terminal 1: Start the backend
cd backend
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs to verify the backend is running.

**Step 2: Seed Test Data**

We need other "users" to match with:

```bash
# In terminal 2: Run the seed script
python scripts/seed_test_data.py
```

You should see output showing test users being created.

**Step 3: Browse an Article**

1. Open Chrome with the extension installed
2. Navigate to a Wikipedia article about AI: https://en.wikipedia.org/wiki/Artificial_intelligence
3. **Actually read the page** - stay for at least 30 seconds
4. Watch the extension icon - it may update

**Step 4: Check Your Matches**

1. Click the Resonance Graph extension icon
2. Look at the "Current Page" section - you should see tags like "AI", "Technology"
3. Look at "Resonating Minds" - you should see matches from the seed data!

**Step 5: Understand the Results**

```
┌─────────────────────────────────────────┐
│  Resonating Minds (2)                   │
│  ┌───────────────────────────────────┐  │
│  │ ████████████████████████ 91%     │  │
│  │ "Technical analysis of GPT..."   │  │  ← This user was reading
│  │ openai.com/research              │  │    about similar AI topics!
│  └───────────────────────────────────┘  │
│  ┌───────────────────────────────────┐  │
│  │ ███████████████████████ 85%      │  │
│  │ "Transformer architecture..."    │  │  ← Another AI enthusiast
│  │ arxiv.org/papers                 │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

**Congratulations!** You've experienced your first resonance - the system found other people exploring similar intellectual territory.

---

### Use Case 2: Understanding Similarity Scores

**Goal:** Learn what similarity scores mean and how they're calculated.

**Time Required:** 15 minutes

**What You'll Learn:**
- How semantic similarity works
- Why some content matches and other doesn't
- The 75% threshold meaning

#### Step-by-Step Instructions

**Step 1: Create Strongly Similar Content**

Using the API directly, let's see how similar content scores:

```bash
# User A reads about Machine Learning
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "similarity-demo-user-a",
    "url": "https://test.com/ml-intro",
    "title": "Introduction to Machine Learning",
    "raw_text": "Machine learning is a subset of artificial intelligence that enables computers to learn from data. Neural networks, deep learning, and supervised learning are key concepts. Training data is used to build models that can make predictions.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T10:00:00Z"
  }'
```

```bash
# User B reads about Deep Learning (very similar)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "similarity-demo-user-b",
    "url": "https://test.com/deep-learning",
    "title": "Deep Learning Fundamentals",
    "raw_text": "Deep learning uses neural networks with many layers. Backpropagation trains these networks on large datasets. Convolutional networks excel at image recognition while transformers dominate natural language processing.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T10:01:00Z"
  }'
```

**Expected Result:** User B should match with User A at ~85-95% similarity.

**Step 2: Create Moderately Similar Content**

```bash
# User C reads about Data Science (related but broader)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "similarity-demo-user-c",
    "url": "https://test.com/data-science",
    "title": "Data Science Career Guide",
    "raw_text": "Data science combines statistics, programming, and domain expertise. Data scientists use Python, SQL, and visualization tools. Machine learning is one skill among many including data wrangling and business communication.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T10:02:00Z"
  }'
```

**Expected Result:** User C might match with A and B at ~75-85% (just above threshold).

**Step 3: Create Unrelated Content**

```bash
# User D reads about Cooking (completely different)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "similarity-demo-user-d",
    "url": "https://test.com/cooking",
    "title": "Italian Pasta Recipes",
    "raw_text": "The perfect carbonara requires eggs, pecorino romano, guanciale, and black pepper. Never add cream to authentic carbonara. The pasta water starch helps create a creamy sauce.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T10:03:00Z"
  }'
```

**Expected Result:** User D should have NO matches - cooking and ML are too different!

**Step 4: Analyze the Scores**

Create a simple analysis:

```
Topic Relationship          Expected Similarity
─────────────────────────────────────────────────
ML ↔ Deep Learning          Very High (85-95%)
ML ↔ Data Science           Moderate (75-85%)
ML ↔ Cooking                Very Low (<40%, no match)
Deep Learning ↔ Data Science Moderate-High (78-88%)
```

**Key Insight:** The similarity score reflects semantic meaning, not keyword matching. "Machine learning" and "neural networks" are semantically close even without sharing exact words.

---

### Use Case 3: Exploring Topic Tags

**Goal:** Understand how topic tags are automatically extracted and used.

**Time Required:** 10 minutes

**What You'll Learn:**
- How the LLM extracts topics
- Why tags matter for understanding matches
- How to interpret tag patterns

#### Step-by-Step Instructions

**Step 1: Process Diverse Content**

```bash
# Technology Article
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "tag-demo-user",
    "url": "https://test.com/tech",
    "title": "The Future of Quantum Computing",
    "raw_text": "Quantum computers use qubits that can exist in superposition. Companies like IBM and Google are racing to achieve quantum supremacy. Potential applications include cryptography, drug discovery, and optimization problems.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-15T11:00:00Z"
  }'
```

**Step 2: Examine the Response**

Look for the `context_tags` field in the response:

```json
{
  "context_tags": ["Quantum Computing", "Technology", "IBM", "Google", "Cryptography"]
}
```

**Step 3: Compare Tag Patterns**

Process different types of content and observe tag patterns:

| Content Type | Expected Tags |
|--------------|---------------|
| AI Research | AI, Machine Learning, Neural Networks, Research |
| Business News | Finance, Markets, Business, Economy |
| Cooking Blog | Cooking, Recipes, Food, Cuisine |
| Philosophy | Philosophy, Ethics, Ideas, Thought |
| Programming | Programming, Software, Code, Development |

**Step 4: Understanding Tag Overlap**

Tags help explain WHY two users matched:

```
Your reading:     [AI] [Machine Learning] [Python] [Data Science]
Their reading:    [AI] [Deep Learning] [TensorFlow] [Neural Networks]
                   ↑
                   Shared "AI" + semantic similarity in other tags
                   explains the 87% match!
```

**Exercise:** Read three different articles (via the extension) and note the tags for each. Can you predict which would match with each other?

---

## Intermediate Use Cases

### Use Case 4: Multi-Topic Profile Building

**Goal:** Build a diverse resonance profile that matches with different communities.

**Time Required:** 20 minutes

**What You'll Learn:**
- How your profile develops over time
- Matching across different interest areas
- The value of intellectual diversity

#### Step-by-Step Instructions

**Step 1: Create a Multi-Interest User**

We'll simulate a user with diverse interests:

```python
# Save as: scripts/build_profile.py
import httpx
import asyncio
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1/sync_mind"
USER_ID = "diverse-profile-demo"

INTERESTS = [
    {
        "category": "Technology",
        "url": "https://example.com/ai",
        "title": "AI Trends 2024",
        "content": """
        Artificial intelligence continues to advance rapidly. Large language
        models now demonstrate reasoning capabilities. Computer vision systems
        achieve near-human accuracy. The debate around AI ethics intensifies.
        """
    },
    {
        "category": "Philosophy",
        "url": "https://example.com/philosophy",
        "title": "Introduction to Existentialism",
        "content": """
        Existentialism emphasizes individual existence and freedom. Sartre
        argued that existence precedes essence. We create meaning through
        our choices and actions. Authenticity requires confronting mortality.
        """
    },
    {
        "category": "Finance",
        "url": "https://example.com/investing",
        "title": "Value Investing Principles",
        "content": """
        Warren Buffett's value investing strategy focuses on intrinsic value.
        Buy companies below their worth and hold long-term. Margin of safety
        protects against errors. Market fluctuations create opportunities.
        """
    },
    {
        "category": "Science",
        "url": "https://example.com/physics",
        "title": "Quantum Mechanics Basics",
        "content": """
        Quantum mechanics describes the behavior of particles at atomic scales.
        Wave-particle duality shows matter has both properties. The uncertainty
        principle limits what we can know. Entanglement connects distant particles.
        """
    }
]

async def build_profile():
    async with httpx.AsyncClient() as client:
        print(f"Building profile for user: {USER_ID}\n")

        for interest in INTERESTS:
            response = await client.post(
                API_BASE,
                json={
                    "user_id": USER_ID,
                    "url": interest["url"],
                    "title": interest["title"],
                    "raw_text": interest["content"],
                    "dwell_time_seconds": 60,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            result = response.json()

            print(f"Category: {interest['category']}")
            print(f"  Tags: {result.get('context_tags', [])}")
            print(f"  Matches: {len(result.get('resonating_users', []))}")
            print()

        print("Profile complete! This user can now match with:")
        print("  - AI/Tech enthusiasts")
        print("  - Philosophy readers")
        print("  - Finance/investing community")
        print("  - Science/physics learners")

if __name__ == "__main__":
    asyncio.run(build_profile())
```

Run it:
```bash
python scripts/build_profile.py
```

**Step 2: Create Category-Specific Users**

Now create users in each category to see matching:

```bash
# Run the seed script which includes diverse categories
python scripts/seed_test_data.py
```

**Step 3: Observe Cross-Category Matching**

The diverse-profile-demo user should match with different users based on which topic they're exploring:

```
When reading AI:      → Matches with AI seed users
When reading Finance: → Matches with Finance seed users
When reading Philosophy: → Matches with Philosophy seed users
```

**Key Insight:** A diverse intellectual profile creates more opportunities for meaningful connections.

---

### Use Case 5: Real-Time Matching

**Goal:** Experience resonance matching as it happens in real-time.

**Time Required:** 15 minutes

**What You'll Learn:**
- The live nature of resonance
- How timing affects matching
- The feeling of intellectual synchronicity

#### Step-by-Step Instructions

**Step 1: Set Up Two Browser Profiles**

1. In Chrome, click your profile icon (top right)
2. Click "Add" to create a new profile
3. Name it "Test User A"
4. Create another profile named "Test User B"
5. Load the extension in BOTH profiles

**Step 2: Coordinate Reading**

**In Profile A (Window 1):**
1. Open https://en.wikipedia.org/wiki/Machine_learning
2. Start reading and stay on the page

**In Profile B (Window 2):**
1. Open https://en.wikipedia.org/wiki/Deep_learning
2. Start reading and stay on the page

**Step 3: Wait for the Magic**

After 30-60 seconds on each page:

1. Click the extension icon in **Profile B**
2. You should see **Profile A** as a match!
3. The match shows what Profile A was reading about

```
┌─────────────────────────────────────────┐
│  Resonating Minds (1)                   │
│  ┌───────────────────────────────────┐  │
│  │ ████████████████████████ 89%     │  │
│  │ "An overview of machine learning │  │
│  │  and its applications..."        │  │
│  │ en.wikipedia.org/wiki/Machine_l. │  │
│  └───────────────────────────────────┘  │
│                                         │
│  🎉 Someone is exploring AI with you!  │
└─────────────────────────────────────────┘
```

**Step 4: Repeat with Different Topics**

Try the same experiment with:
- Both reading about blockchain
- One reading Python, one reading JavaScript (moderate match)
- One reading cooking, one reading finance (no match)

**Key Insight:** This is what real resonance feels like - two people, somewhere in the world, exploring the same intellectual territory at the same time.

---

### Use Case 6: Understanding the Time Window

**Goal:** Learn how the 24-hour time window affects matching.

**Time Required:** 15 minutes

**What You'll Learn:**
- Why old content doesn't match
- How recency keeps matches relevant
- Configuring the time window

#### Step-by-Step Instructions

**Step 1: Create an "Old" Event**

We'll manually create an event with an old timestamp:

```bash
# This event is from 2 days ago (outside 24-hour window)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "old-event-user",
    "url": "https://test.com/old-article",
    "title": "Ancient AI Article",
    "raw_text": "This is a detailed article about artificial intelligence, machine learning, and neural networks. It covers deep learning, transformers, and the future of AI.",
    "dwell_time_seconds": 60,
    "timestamp": "2024-01-13T10:00:00Z"
  }'
```

Note: The timestamp is 2 days ago.

**Step 2: Create a "New" Event on Similar Topic**

```bash
# This event is right now (inside 24-hour window)
curl -X POST http://localhost:8000/api/v1/sync_mind \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "new-event-user",
    "url": "https://test.com/new-article",
    "title": "Fresh AI Insights",
    "raw_text": "The latest developments in artificial intelligence show remarkable progress. Machine learning models are becoming more capable. Deep learning continues to advance.",
    "dwell_time_seconds": 60,
    "timestamp": "'$(date -u +"%Y-%m-%dT%H:%M:%SZ")'"
  }'
```

**Step 3: Observe the Results**

The new-event-user should NOT match with old-event-user because:
- old-event-user's content is outside the 24-hour window
- Only recent activity creates matches

**Step 4: Verify by Checking the Config**

```bash
curl http://localhost:8000/api/v1/config
```

Output:
```json
{
  "time_window_hours": 24,
  ...
}
```

**Key Insight:** The time window keeps matches fresh and relevant. You're finding people exploring ideas RIGHT NOW, not what someone read last month.

#### Modifying the Time Window

For testing, you can change this in `.env`:

```env
TIME_WINDOW_HOURS=168  # 1 week instead of 24 hours
```

Restart the backend to apply changes.

---

## Advanced Use Cases

### Use Case 7: Simulating a Study Group

**Goal:** Simulate multiple people studying the same course material.

**Time Required:** 20 minutes

**What You'll Learn:**
- Matching within a learning cohort
- How focused study creates tight clusters
- Potential for study group formation

#### Step-by-Step Instructions

**Step 1: Create Course Material**

```python
# Save as: scripts/study_group.py
import httpx
import asyncio
from datetime import datetime
import uuid

API_BASE = "http://localhost:8000/api/v1/sync_mind"

# Simulated students studying ML
STUDENTS = [
    {
        "id": f"student-{uuid.uuid4().hex[:8]}",
        "name": "Alice",
        "content": """
        Chapter 1: Introduction to Machine Learning. Machine learning is a
        method of data analysis that automates analytical model building.
        Using algorithms that iteratively learn from data, machine learning
        allows computers to find hidden insights.
        """
    },
    {
        "id": f"student-{uuid.uuid4().hex[:8]}",
        "name": "Bob",
        "content": """
        Chapter 2: Supervised Learning. In supervised learning, we train
        the model using labeled data. The algorithm learns the mapping
        function from input variables to output variables. Common examples
        include classification and regression.
        """
    },
    {
        "id": f"student-{uuid.uuid4().hex[:8]}",
        "name": "Carol",
        "content": """
        Chapter 3: Neural Networks. Neural networks are computing systems
        inspired by biological neural networks. They consist of layers of
        interconnected nodes. Deep learning uses many hidden layers.
        """
    },
    {
        "id": f"student-{uuid.uuid4().hex[:8]}",
        "name": "David",
        "content": """
        Chapter 4: Model Evaluation. We evaluate models using metrics like
        accuracy, precision, recall, and F1 score. Cross-validation helps
        assess how the model generalizes to new data.
        """
    },
    {
        "id": f"student-{uuid.uuid4().hex[:8]}",
        "name": "Eve",
        "content": """
        Chapter 5: Deep Learning Applications. Deep learning excels in
        image recognition, natural language processing, and speech
        recognition. Convolutional networks dominate computer vision.
        """
    }
]

async def simulate_study_group():
    async with httpx.AsyncClient() as client:
        print("=" * 60)
        print("ML COURSE STUDY GROUP SIMULATION")
        print("=" * 60 + "\n")

        results = []
        for student in STUDENTS:
            response = await client.post(
                API_BASE,
                json={
                    "user_id": student["id"],
                    "url": f"https://mlcourse.com/{student['name'].lower()}",
                    "title": f"ML Course - {student['name']}'s Study Session",
                    "raw_text": student["content"],
                    "dwell_time_seconds": 120,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            result = response.json()
            results.append({
                "name": student["name"],
                "tags": result.get("context_tags", []),
                "matches": len(result.get("resonating_users", []))
            })

            print(f"📚 {student['name']} finished studying")
            print(f"   Tags: {result.get('context_tags', [])}")
            print(f"   Found {len(result.get('resonating_users', []))} study partners!")

            for match in result.get("resonating_users", []):
                print(f"      → {match['similarity']:.0%} match with another ML student")
            print()

        print("\n" + "=" * 60)
        print("STUDY GROUP FORMATION RESULTS")
        print("=" * 60 + "\n")

        print("All students are connected through shared ML coursework!")
        print("In a real app, they could form study groups based on:")
        print("  - Which chapter they're on")
        print("  - Their specific interests (vision, NLP, etc.)")
        print("  - When they study (time patterns)")

if __name__ == "__main__":
    asyncio.run(simulate_study_group())
```

Run it:
```bash
python scripts/study_group.py
```

**Expected Output:**

```
================================================================
ML COURSE STUDY GROUP SIMULATION
================================================================

📚 Alice finished studying
   Tags: ['Machine Learning', 'Data Analysis', 'Algorithms']
   Found 0 study partners!

📚 Bob finished studying
   Tags: ['Supervised Learning', 'Classification', 'Regression']
   Found 1 study partners!
      → 82% match with another ML student

📚 Carol finished studying
   Tags: ['Neural Networks', 'Deep Learning', 'Computing']
   Found 2 study partners!
      → 85% match with another ML student
      → 78% match with another ML student

... and so on
```

**Key Insight:** Students studying the same material naturally form high-similarity clusters - perfect for study group formation!

---

### Use Case 8: Cross-Domain Discovery

**Goal:** Discover unexpected connections between different fields.

**Time Required:** 20 minutes

**What You'll Learn:**
- How ideas connect across domains
- Serendipitous intellectual discovery
- The power of interdisciplinary matching

#### Step-by-Step Instructions

**Step 1: Create Interdisciplinary Content**

```python
# Save as: scripts/cross_domain.py
import httpx
import asyncio
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1/sync_mind"

# Content that bridges domains
CROSS_DOMAIN_CONTENT = [
    {
        "user_id": "physicist-alice",
        "title": "Entropy in Physics",
        "content": """
        Entropy measures the disorder in a system. The second law of
        thermodynamics states that entropy always increases in isolated
        systems. This has profound implications for the arrow of time
        and the ultimate fate of the universe.
        """
    },
    {
        "user_id": "info-theorist-bob",
        "title": "Information Entropy",
        "content": """
        Shannon entropy quantifies information content. Higher entropy
        means more uncertainty and more information gained when resolved.
        This concept from information theory connects to thermodynamic
        entropy through statistical mechanics.
        """
    },
    {
        "user_id": "philosopher-carol",
        "title": "Philosophy of Information",
        "content": """
        Information philosophy examines the nature of information itself.
        Some argue information is fundamental to reality. The relationship
        between physical entropy and informational entropy raises deep
        questions about the nature of knowledge and reality.
        """
    },
    {
        "user_id": "biologist-david",
        "title": "Entropy in Biology",
        "content": """
        Living organisms maintain low entropy by consuming energy. Evolution
        can be understood as an entropy-reducing process locally. The origin
        of life involved transitions from high to low entropy states.
        """
    },
    {
        "user_id": "economist-eve",
        "title": "Entropy in Economics",
        "content": """
        Economic entropy refers to the tendency toward equilibrium and
        resource degradation. Concepts from thermodynamics help model
        economic processes. Sustainability requires managing entropy flows.
        """
    }
]

async def explore_cross_domain():
    async with httpx.AsyncClient() as client:
        print("=" * 60)
        print("CROSS-DOMAIN DISCOVERY EXPERIMENT")
        print("=" * 60)
        print("\nTheme: 'Entropy' across different disciplines\n")

        for content in CROSS_DOMAIN_CONTENT:
            response = await client.post(
                API_BASE,
                json={
                    "user_id": content["user_id"],
                    "url": f"https://test.com/{content['user_id']}",
                    "title": content["title"],
                    "raw_text": content["content"],
                    "dwell_time_seconds": 60,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            result = response.json()

            print(f"👤 {content['user_id']}")
            print(f"   Reading: {content['title']}")
            print(f"   Tags: {result.get('context_tags', [])}")

            matches = result.get('resonating_users', [])
            if matches:
                print(f"   🔗 Connected with:")
                for match in matches:
                    other_field = match['user_id'].split('-')[0]
                    print(f"      • {other_field} ({match['similarity']:.0%})")
            print()

        print("=" * 60)
        print("DISCOVERY INSIGHTS")
        print("=" * 60)
        print("""
The concept of 'entropy' connects:
  • Physics → Information Theory (Shannon's work)
  • Information Theory → Philosophy (nature of information)
  • Physics → Biology (life and thermodynamics)
  • Thermodynamics → Economics (resource flows)

These researchers might never meet at a traditional conference,
but they're all exploring related deep ideas!
        """)

if __name__ == "__main__":
    asyncio.run(explore_cross_domain())
```

**Step 2: Run the Experiment**

```bash
python scripts/cross_domain.py
```

**Key Insight:** Someone reading about entropy in physics might resonate with an economist studying resource flows - creating unexpected but valuable intellectual connections.

---

### Use Case 9: Research Collaboration Finder

**Goal:** Find potential collaborators based on research interests.

**Time Required:** 25 minutes

**What You'll Learn:**
- Using resonance for academic networking
- Identifying complementary expertise
- Building research communities

#### Step-by-Step Instructions

**Step 1: Create a Research Scenario**

```python
# Save as: scripts/research_collaboration.py
import httpx
import asyncio
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1/sync_mind"

RESEARCHERS = [
    {
        "id": "nlp-researcher",
        "focus": "NLP",
        "content": """
        Our research focuses on improving language model efficiency.
        We're developing novel attention mechanisms that reduce computational
        costs while maintaining accuracy. Current work involves sparse
        attention patterns and knowledge distillation techniques.
        """
    },
    {
        "id": "ml-systems-researcher",
        "focus": "ML Systems",
        "content": """
        We optimize machine learning infrastructure for production systems.
        Our work includes distributed training, model serving, and inference
        optimization. We're interested in reducing latency and improving
        throughput for large language models.
        """
    },
    {
        "id": "hci-researcher",
        "focus": "HCI",
        "content": """
        Our group studies human-AI interaction patterns. We research how
        users interact with language models and chatbots. Current projects
        include prompt engineering usability and AI explanation interfaces.
        """
    },
    {
        "id": "ethics-researcher",
        "focus": "AI Ethics",
        "content": """
        We examine the ethical implications of AI systems. Our research
        covers bias in language models, fairness in AI decision-making,
        and responsible AI development practices. We work on guidelines
        for ethical AI deployment.
        """
    },
    {
        "id": "cognitive-researcher",
        "focus": "Cognitive Science",
        "content": """
        Our lab studies how AI systems compare to human cognition.
        We research language processing in both neural networks and brains.
        Current work examines whether transformers model human language
        understanding accurately.
        """
    }
]

async def find_collaborators():
    async with httpx.AsyncClient() as client:
        print("=" * 70)
        print("RESEARCH COLLABORATION FINDER")
        print("=" * 70 + "\n")

        for researcher in RESEARCHERS:
            response = await client.post(
                API_BASE,
                json={
                    "user_id": researcher["id"],
                    "url": f"https://research.com/{researcher['id']}",
                    "title": f"{researcher['focus']} Research Overview",
                    "raw_text": researcher["content"],
                    "dwell_time_seconds": 120,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            result = response.json()

            print(f"🔬 {researcher['focus']} Researcher ({researcher['id']})")
            print(f"   Focus: {result.get('context_tags', [])}")

            matches = result.get('resonating_users', [])
            if matches:
                print(f"   Potential collaborators:")
                for match in matches[:3]:
                    print(f"      • {match['user_id']} ({match['similarity']:.0%} alignment)")
                    # Extract the focus area from summary
                    summary = match['content_summary'][:60]
                    print(f"        {summary}...")
            else:
                print("   No matches yet (first in their area)")
            print()

        print("=" * 70)
        print("COLLABORATION OPPORTUNITIES IDENTIFIED")
        print("=" * 70)
        print("""
Potential research collaborations:

1. NLP + ML Systems
   → Joint work on efficient inference for language models

2. NLP + Cognitive Science
   → Comparing neural and human language processing

3. HCI + AI Ethics
   → User studies on AI transparency and fairness

4. ML Systems + Ethics
   → Efficient implementation of fairness constraints

5. Cognitive Science + HCI
   → Brain-inspired AI interface design
        """)

if __name__ == "__main__":
    asyncio.run(find_collaborators())
```

**Step 2: Run and Analyze**

```bash
python scripts/research_collaboration.py
```

**Key Insight:** Researchers often work in silos. Resonance Graph can reveal connections between fields that might lead to novel interdisciplinary collaborations.

---

## Developer Use Cases

### Use Case 10: API Integration Testing

**Goal:** Learn how to test the API programmatically.

**Time Required:** 15 minutes

**What You'll Learn:**
- Testing API endpoints
- Handling responses
- Error scenarios

#### Complete Test Script

```python
# Save as: scripts/api_tests.py
"""
API Integration Tests for Resonance Graph
Run with: python scripts/api_tests.py
"""

import httpx
import asyncio
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"


async def test_health():
    """Test the health endpoint."""
    print("Testing: GET /health")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data["status"] == "healthy"
        print("  ✅ Health check passed")
        return True


async def test_config():
    """Test the config endpoint."""
    print("Testing: GET /config")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/config")

        assert response.status_code == 200
        data = response.json()
        assert "llm_provider" in data
        assert "similarity_threshold" in data
        print(f"  ✅ Config returned: {data['llm_provider']} provider")
        return True


async def test_sync_mind_success():
    """Test successful content processing."""
    print("Testing: POST /sync_mind (success)")
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/sync_mind",
            json={
                "user_id": "test-user-integration",
                "url": "https://test.com/article",
                "title": "Test Article",
                "raw_text": "This is a test article about technology and innovation. " * 20,
                "dwell_time_seconds": 60,
                "timestamp": datetime.utcnow().isoformat()
            },
            timeout=60.0  # LLM calls can be slow
        )

        assert response.status_code == 200, f"Got {response.status_code}: {response.text}"
        data = response.json()
        assert data["success"] == True
        assert "event_id" in data
        assert "content_summary" in data
        assert "context_tags" in data
        print(f"  ✅ Event created: {data['event_id'][:8]}...")
        print(f"  ✅ Tags: {data['context_tags']}")
        return True


async def test_sync_mind_validation_error():
    """Test validation error handling."""
    print("Testing: POST /sync_mind (validation error)")
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/sync_mind",
            json={
                "user_id": "test-user",
                # Missing required fields!
            }
        )

        assert response.status_code == 422  # Validation error
        print("  ✅ Validation error returned correctly")
        return True


async def test_stats():
    """Test the stats endpoint."""
    print("Testing: GET /stats")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/stats")

        assert response.status_code == 200
        data = response.json()
        assert "total_events" in data
        print(f"  ✅ Total events: {data['total_events']}")
        return True


async def test_delete_user():
    """Test user data deletion."""
    print("Testing: DELETE /user/{id}")
    async with httpx.AsyncClient() as client:
        response = await client.delete(f"{BASE_URL}/user/test-user-integration")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        print(f"  ✅ Deleted {data['deleted_events']} events")
        return True


async def run_all_tests():
    """Run all integration tests."""
    print("\n" + "=" * 50)
    print("RESONANCE GRAPH API INTEGRATION TESTS")
    print("=" * 50 + "\n")

    tests = [
        ("Health Check", test_health),
        ("Configuration", test_config),
        ("Sync Mind Success", test_sync_mind_success),
        ("Sync Mind Validation", test_sync_mind_validation_error),
        ("Statistics", test_stats),
        ("Delete User", test_delete_user),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            await test_func()
            passed += 1
        except AssertionError as e:
            print(f"  ❌ FAILED: {e}")
            failed += 1
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            failed += 1
        print()

    print("=" * 50)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 50)

    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    exit(0 if success else 1)
```

Run the tests:
```bash
python scripts/api_tests.py
```

---

### Use Case 11: Building a Dashboard

**Goal:** Create a simple web dashboard showing resonance stats.

**Time Required:** 20 minutes

**What You'll Learn:**
- Consuming API data
- Simple data visualization
- Building on top of the API

#### Simple Dashboard HTML

```html
<!-- Save as: scripts/dashboard.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Resonance Graph Dashboard</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: #1a1a2e;
            color: #fff;
        }
        h1 { color: #6366f1; }
        .card {
            background: #16213e;
            padding: 20px;
            border-radius: 8px;
            margin: 10px 0;
        }
        .stat {
            font-size: 48px;
            font-weight: bold;
            color: #22c55e;
        }
        .label {
            color: #94a3b8;
            font-size: 14px;
        }
        .status {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
        }
        .status.healthy { background: #22c55e; }
        .status.offline { background: #ef4444; }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            text-align: left;
            padding: 10px;
            border-bottom: 1px solid #334155;
        }
        th { color: #94a3b8; }
    </style>
</head>
<body>
    <h1>Resonance Graph Dashboard</h1>

    <div class="card">
        <span class="label">System Status</span>
        <p><span id="status" class="status">Checking...</span></p>
        <span class="label">Provider</span>
        <p id="provider">Loading...</p>
    </div>

    <div class="card">
        <span class="label">Total Events</span>
        <p class="stat" id="totalEvents">-</p>
    </div>

    <div class="card">
        <span class="label">Configuration</span>
        <table>
            <tr><th>Setting</th><th>Value</th></tr>
            <tr><td>LLM Provider</td><td id="llmProvider">-</td></tr>
            <tr><td>Embedding Provider</td><td id="embeddingProvider">-</td></tr>
            <tr><td>Similarity Threshold</td><td id="threshold">-</td></tr>
            <tr><td>Time Window</td><td id="timeWindow">-</td></tr>
            <tr><td>Max Matches</td><td id="maxMatches">-</td></tr>
        </table>
    </div>

    <div class="card">
        <span class="label">Last Updated</span>
        <p id="lastUpdated">-</p>
        <button onclick="refreshData()">Refresh</button>
    </div>

    <script>
        const API_BASE = 'http://localhost:8000/api/v1';

        async function refreshData() {
            try {
                // Health check
                const healthRes = await fetch(`${API_BASE}/health`);
                const health = await healthRes.json();

                document.getElementById('status').textContent = health.status;
                document.getElementById('status').className = 'status healthy';
                document.getElementById('provider').textContent =
                    `${health.llm_provider} / ${health.embedding_provider}`;

                // Stats
                const statsRes = await fetch(`${API_BASE}/stats`);
                const stats = await statsRes.json();
                document.getElementById('totalEvents').textContent = stats.total_events;

                // Config
                const configRes = await fetch(`${API_BASE}/config`);
                const config = await configRes.json();
                document.getElementById('llmProvider').textContent = config.llm_provider;
                document.getElementById('embeddingProvider').textContent = config.embedding_provider;
                document.getElementById('threshold').textContent = config.similarity_threshold;
                document.getElementById('timeWindow').textContent = `${config.time_window_hours} hours`;
                document.getElementById('maxMatches').textContent = config.max_matches;

                // Timestamp
                document.getElementById('lastUpdated').textContent = new Date().toLocaleString();

            } catch (e) {
                document.getElementById('status').textContent = 'Offline';
                document.getElementById('status').className = 'status offline';
                console.error('Error fetching data:', e);
            }
        }

        // Initial load
        refreshData();

        // Auto-refresh every 30 seconds
        setInterval(refreshData, 30000);
    </script>
</body>
</html>
```

**To use:**
1. Save the file
2. Open it in a browser (File → Open)
3. Make sure the backend is running
4. Watch it update!

---

### Use Case 12: Batch Content Processing

**Goal:** Process multiple pieces of content in parallel.

**Time Required:** 15 minutes

**What You'll Learn:**
- Efficient batch processing
- Async parallel execution
- Aggregating results

#### Batch Processing Script

```python
# Save as: scripts/batch_process.py
"""
Batch process multiple pieces of content efficiently.
"""

import httpx
import asyncio
from datetime import datetime
import uuid
from typing import List, Dict, Any

API_BASE = "http://localhost:8000/api/v1/sync_mind"

# Sample content to process
CONTENT_BATCH = [
    {
        "title": "Understanding Docker Containers",
        "text": "Docker containers package applications with their dependencies. Containers share the host OS kernel, making them lightweight. Docker images are built from Dockerfiles with layered instructions."
    },
    {
        "title": "Kubernetes Orchestration",
        "text": "Kubernetes manages containerized applications at scale. Pods are the smallest deployable units. Services expose pods to the network. Deployments manage replica sets."
    },
    {
        "title": "Cloud Architecture Patterns",
        "text": "Microservices architecture decomposes applications into services. Each service owns its data. API gateways route requests. Service meshes handle inter-service communication."
    },
    {
        "title": "Database Scaling Strategies",
        "text": "Horizontal scaling adds more database nodes. Sharding distributes data across nodes. Read replicas improve query performance. Caching reduces database load."
    },
    {
        "title": "Monitoring and Observability",
        "text": "Observability includes metrics, logs, and traces. Prometheus collects metrics. Grafana visualizes data. Distributed tracing tracks requests across services."
    }
]


async def process_single(
    client: httpx.AsyncClient,
    content: Dict[str, str],
    user_id: str
) -> Dict[str, Any]:
    """Process a single piece of content."""
    start_time = datetime.now()

    response = await client.post(
        API_BASE,
        json={
            "user_id": user_id,
            "url": f"https://batch.test/{uuid.uuid4().hex[:8]}",
            "title": content["title"],
            "raw_text": content["text"],
            "dwell_time_seconds": 60,
            "timestamp": datetime.utcnow().isoformat()
        },
        timeout=60.0
    )

    elapsed = (datetime.now() - start_time).total_seconds()

    if response.status_code == 200:
        result = response.json()
        return {
            "title": content["title"],
            "success": True,
            "tags": result.get("context_tags", []),
            "matches": len(result.get("resonating_users", [])),
            "time_seconds": elapsed
        }
    else:
        return {
            "title": content["title"],
            "success": False,
            "error": response.text,
            "time_seconds": elapsed
        }


async def process_batch_parallel(contents: List[Dict[str, str]], user_id: str):
    """Process all content in parallel."""
    async with httpx.AsyncClient() as client:
        tasks = [
            process_single(client, content, user_id)
            for content in contents
        ]
        results = await asyncio.gather(*tasks)
        return results


async def process_batch_sequential(contents: List[Dict[str, str]], user_id: str):
    """Process content sequentially (for comparison)."""
    results = []
    async with httpx.AsyncClient() as client:
        for content in contents:
            result = await process_single(client, content, user_id)
            results.append(result)
    return results


async def main():
    print("=" * 60)
    print("BATCH CONTENT PROCESSING")
    print("=" * 60 + "\n")

    user_id = f"batch-test-{uuid.uuid4().hex[:8]}"
    print(f"User ID: {user_id}\n")

    # Parallel processing
    print("Processing in parallel...")
    start = datetime.now()
    results = await process_batch_parallel(CONTENT_BATCH, user_id)
    parallel_time = (datetime.now() - start).total_seconds()

    print("\nResults:")
    for r in results:
        if r["success"]:
            print(f"  ✅ {r['title']}")
            print(f"     Tags: {r['tags']}")
            print(f"     Matches: {r['matches']}")
            print(f"     Time: {r['time_seconds']:.2f}s")
        else:
            print(f"  ❌ {r['title']}: {r['error']}")
        print()

    print(f"\nTotal parallel time: {parallel_time:.2f}s")
    print(f"Items processed: {len(results)}")
    print(f"Average per item: {parallel_time/len(results):.2f}s")

    # Compare with sequential (optional)
    print("\n" + "-" * 40)
    print("For comparison, sequential processing would take:")
    estimated_sequential = sum(r['time_seconds'] for r in results if r['success'])
    print(f"  ~{estimated_sequential:.2f}s (vs {parallel_time:.2f}s parallel)")
    print(f"  Speedup: {estimated_sequential/parallel_time:.1f}x")


if __name__ == "__main__":
    asyncio.run(main())
```

Run it:
```bash
python scripts/batch_process.py
```

---

## Summary

These 12 use cases demonstrate:

| Use Case | Key Learning |
|----------|--------------|
| 1. First Resonance | Basic workflow |
| 2. Similarity Scores | How matching works |
| 3. Topic Tags | Automatic categorization |
| 4. Multi-Topic Profile | Diverse interests |
| 5. Real-Time Matching | Live connections |
| 6. Time Window | Recency filtering |
| 7. Study Group | Learning communities |
| 8. Cross-Domain | Unexpected connections |
| 9. Research Finder | Academic networking |
| 10. API Testing | Development practices |
| 11. Dashboard | Data visualization |
| 12. Batch Processing | Efficient pipelines |

Each use case builds understanding progressively. Start with the basics and work your way up!
