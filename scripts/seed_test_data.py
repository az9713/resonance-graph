#!/usr/bin/env python3
"""
Test Data Seeding Script for Resonance Graph

This script creates synthetic users with different interests to test
the resonance matching functionality locally.

Usage:
    cd backend
    python ../scripts/seed_test_data.py

Requirements:
    - Backend server running on localhost:8000
    - httpx installed (pip install httpx)
"""

import asyncio
import httpx
import uuid
import random
from datetime import datetime
from typing import List, Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"
SYNC_ENDPOINT = f"{API_BASE_URL}/sync_mind"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"

# Test content organized by interest category
TEST_CONTENT: Dict[str, List[Dict[str, str]]] = {
    "AI/ML": [
        {
            "title": "Understanding Transformer Architecture",
            "url": "https://arxiv.org/abs/1706.03762",
            "content": """
            The Transformer architecture has revolutionized natural language processing by
            introducing self-attention mechanisms that allow models to weigh the importance
            of different parts of the input sequence. Unlike recurrent neural networks,
            Transformers can process entire sequences in parallel, leading to significant
            improvements in training efficiency. The multi-head attention mechanism allows
            the model to jointly attend to information from different representation
            subspaces at different positions. Key innovations include positional encoding
            to maintain sequence order information, layer normalization for training stability,
            and residual connections to enable deeper networks.
            """
        },
        {
            "title": "GPT-4 Technical Analysis",
            "url": "https://openai.com/research/gpt-4",
            "content": """
            Large language models like GPT-4 demonstrate emergent capabilities that arise
            from scale. These models are trained on massive datasets using next-token
            prediction objectives. The resulting models exhibit reasoning abilities,
            code generation capabilities, and nuanced understanding of context.
            Reinforcement learning from human feedback (RLHF) helps align model outputs
            with human preferences and reduces harmful content generation. The attention
            mechanism allows these models to maintain context over long sequences while
            the feed-forward layers provide computational depth for complex transformations.
            """
        },
        {
            "title": "Neural Network Optimization Techniques",
            "url": "https://deeplearning.ai/optimization",
            "content": """
            Training deep neural networks requires careful optimization strategies.
            Gradient descent variants like Adam, SGD with momentum, and AdaGrad each
            have different convergence properties. Learning rate scheduling, including
            warmup periods and cosine annealing, can significantly impact final model
            performance. Batch normalization and layer normalization help stabilize
            training by reducing internal covariate shift. Regularization techniques
            including dropout, weight decay, and data augmentation prevent overfitting.
            """
        },
    ],
    "Finance/Trading": [
        {
            "title": "Quantitative Trading Strategies",
            "url": "https://quantfinance.com/strategies",
            "content": """
            Quantitative trading relies on mathematical models to identify market
            opportunities. Statistical arbitrage strategies exploit temporary price
            discrepancies between related securities. Mean reversion strategies assume
            prices will return to their historical averages, while momentum strategies
            bet on price trends continuing. High-frequency trading requires ultra-low
            latency infrastructure and co-location with exchange servers. Risk management
            through position sizing, stop-losses, and portfolio diversification is
            essential for long-term profitability.
            """
        },
        {
            "title": "Options Pricing and the Greeks",
            "url": "https://investopedia.com/options",
            "content": """
            The Black-Scholes model provides a theoretical framework for pricing
            European options. Delta measures the rate of change of option price with
            respect to the underlying asset price. Gamma represents the rate of change
            of delta. Theta captures time decay, while Vega measures sensitivity to
            volatility changes. Understanding the Greeks is essential for constructing
            hedged positions and managing portfolio risk. Implied volatility surfaces
            reveal market expectations about future price movements.
            """
        },
    ],
    "Cooking/Food": [
        {
            "title": "The Science of Fermentation",
            "url": "https://seriouseats.com/fermentation",
            "content": """
            Fermentation transforms simple ingredients through microbial action.
            Lactobacillus bacteria produce lactic acid, creating the tang in yogurt,
            sauerkraut, and kimchi. Saccharomyces cerevisiae yeast converts sugars to
            alcohol and carbon dioxide in bread and beer making. Temperature control
            is crucial for consistent fermentation results. Salt concentration affects
            which microorganisms thrive. Traditional fermentation techniques have been
            refined over thousands of years across different cultures.
            """
        },
        {
            "title": "Mastering the Maillard Reaction",
            "url": "https://foodlab.com/maillard",
            "content": """
            The Maillard reaction occurs when proteins and sugars are heated together,
            creating hundreds of flavor compounds. This browning reaction is responsible
            for the crust on seared steaks, the golden color of bread, and the complex
            flavors of roasted coffee. Temperature must exceed 280°F (140°C) for the
            reaction to occur. Moisture inhibits browning, so dry surfaces are essential.
            Different amino acids and sugars produce distinct flavor profiles, allowing
            chefs to manipulate taste through ingredient selection.
            """
        },
    ],
    "Philosophy/Ideas": [
        {
            "title": "Epistemology and Knowledge Formation",
            "url": "https://plato.stanford.edu/epistemology",
            "content": """
            Epistemology examines the nature, sources, and limits of knowledge.
            Foundationalism holds that knowledge rests on basic beliefs that require
            no further justification. Coherentism argues that beliefs are justified
            by their coherence with other beliefs in a system. The Gettier problem
            challenges the classical definition of knowledge as justified true belief.
            Contemporary debates focus on the role of testimony, memory, and perception
            in knowledge acquisition. Social epistemology examines how communities
            collectively generate and validate knowledge.
            """
        },
        {
            "title": "Existentialism and Authentic Living",
            "url": "https://philosophy.com/existentialism",
            "content": """
            Existentialist philosophy emphasizes individual existence, freedom, and
            choice. Sartre argued that existence precedes essence - we create our own
            meaning through actions. Heidegger's concept of 'being-toward-death'
            suggests authentic living requires confronting mortality. Kierkegaard
            distinguished between aesthetic, ethical, and religious stages of existence.
            Bad faith occurs when individuals deny their freedom and responsibility.
            Absurdism, developed by Camus, acknowledges the conflict between human
            desire for meaning and the universe's apparent meaninglessness.
            """
        },
    ],
    "Technology/Software": [
        {
            "title": "Distributed Systems Design Patterns",
            "url": "https://martinfowler.com/distributed",
            "content": """
            Building reliable distributed systems requires careful attention to
            consistency, availability, and partition tolerance tradeoffs. The CAP
            theorem states that distributed systems can provide at most two of these
            three guarantees. Event sourcing stores state changes as a sequence of
            events, enabling audit trails and temporal queries. CQRS separates read
            and write models for improved scalability. Circuit breakers prevent
            cascading failures, while bulkheads isolate components. Eventual
            consistency models require careful handling of concurrent updates.
            """
        },
        {
            "title": "WebAssembly and the Future of Web Performance",
            "url": "https://webassembly.org/docs",
            "content": """
            WebAssembly provides near-native performance in web browsers through a
            compact binary format. Languages like Rust, C++, and Go can compile to
            WASM, enabling complex applications in the browser. The linear memory
            model provides predictable performance characteristics. WASI extends
            WebAssembly capabilities beyond the browser to server-side applications.
            Component model proposals will enable better interoperability between
            WASM modules. Gaming, video processing, and computational workloads
            benefit most from WebAssembly's performance advantages.
            """
        },
    ],
}


def generate_user_id() -> str:
    """Generate a unique user ID."""
    return f"test-user-{uuid.uuid4()}"


async def check_backend_health(client: httpx.AsyncClient) -> bool:
    """Check if the backend is running."""
    try:
        response = await client.get(HEALTH_ENDPOINT)
        return response.status_code == 200
    except Exception as e:
        print(f"Backend health check failed: {e}")
        return False


async def sync_content(
    client: httpx.AsyncClient,
    user_id: str,
    content: Dict[str, str],
    category: str,
) -> Dict[str, Any]:
    """Send content to the sync_mind endpoint."""
    payload = {
        "user_id": user_id,
        "url": content["url"],
        "title": content["title"],
        "raw_text": content["content"].strip(),
        "dwell_time_seconds": random.randint(30, 180),
        "timestamp": datetime.utcnow().isoformat(),
    }

    try:
        response = await client.post(SYNC_ENDPOINT, json=payload, timeout=60.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error syncing content: {e}")
        return {"success": False, "error": str(e)}


async def seed_users(num_users_per_category: int = 2) -> None:
    """Seed the database with test users from different interest categories."""

    async with httpx.AsyncClient() as client:
        # Check backend health
        print("Checking backend health...")
        if not await check_backend_health(client):
            print("ERROR: Backend is not running!")
            print("Start the backend with: uvicorn app.main:app --reload --port 8000")
            return

        print("Backend is healthy. Starting to seed test data...\n")

        results_by_category: Dict[str, List[Dict]] = {}

        for category, contents in TEST_CONTENT.items():
            print(f"\n{'='*60}")
            print(f"Category: {category}")
            print(f"{'='*60}")

            results_by_category[category] = []

            for i in range(min(num_users_per_category, len(contents))):
                user_id = generate_user_id()
                content = contents[i]

                print(f"\nUser: {user_id[:30]}...")
                print(f"  Reading: {content['title']}")

                result = await sync_content(client, user_id, content, category)

                if result.get("success"):
                    matches = result.get("resonating_users", [])
                    print(f"  Summary: {result.get('content_summary', 'N/A')[:80]}...")
                    print(f"  Tags: {', '.join(result.get('context_tags', []))}")
                    print(f"  Matches found: {len(matches)}")

                    for match in matches:
                        similarity = match.get("similarity", 0)
                        match_summary = match.get("content_summary", "")[:50]
                        print(f"    -> {match['user_id'][:20]}... (sim: {similarity:.2f})")
                        print(f"       {match_summary}...")

                    results_by_category[category].append({
                        "user_id": user_id,
                        "matches": len(matches),
                    })
                else:
                    print(f"  ERROR: {result.get('error', 'Unknown error')}")

                # Small delay to avoid overwhelming the API
                await asyncio.sleep(0.5)

        # Print summary
        print(f"\n\n{'='*60}")
        print("SEEDING COMPLETE - SUMMARY")
        print(f"{'='*60}\n")

        for category, results in results_by_category.items():
            total_users = len(results)
            total_matches = sum(r["matches"] for r in results)
            print(f"{category}:")
            print(f"  Users seeded: {total_users}")
            print(f"  Total matches: {total_matches}")
            print()


async def demo_matching() -> None:
    """
    Demonstrate matching by creating two users with similar interests
    and showing they match each other.
    """
    print("\n" + "="*60)
    print("DEMO: Two users reading similar AI content")
    print("="*60 + "\n")

    async with httpx.AsyncClient() as client:
        if not await check_backend_health(client):
            print("Backend not running!")
            return

        # User A reads about Transformers
        user_a = "demo-alice-" + str(uuid.uuid4())[:8]
        content_a = TEST_CONTENT["AI/ML"][0]

        print(f"User A ({user_a}) reads: {content_a['title']}")
        result_a = await sync_content(client, user_a, content_a, "AI/ML")
        print(f"  Tags: {result_a.get('context_tags', [])}")
        print(f"  Matches: {len(result_a.get('resonating_users', []))}")

        await asyncio.sleep(1)

        # User B reads about GPT-4
        user_b = "demo-bob-" + str(uuid.uuid4())[:8]
        content_b = TEST_CONTENT["AI/ML"][1]

        print(f"\nUser B ({user_b}) reads: {content_b['title']}")
        result_b = await sync_content(client, user_b, content_b, "AI/ML")
        print(f"  Tags: {result_b.get('context_tags', [])}")

        matches = result_b.get('resonating_users', [])
        print(f"  Matches: {len(matches)}")

        for match in matches:
            if user_a in match['user_id']:
                print(f"\n  RESONANCE DETECTED!")
                print(f"  User B matched with User A (similarity: {match['similarity']:.2f})")
                print(f"  Both are exploring AI/Transformers topics!")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        asyncio.run(demo_matching())
    else:
        asyncio.run(seed_users(num_users_per_category=2))
