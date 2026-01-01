# Resonance Graph - User Guide

**Resonance Graph: The AI Social Graph for Intellectual Connection**

> **Find Your Intellectual Tribe** - Connect with people who are exploring the same ideas as you, in real-time.

---

## Table of Contents

1. [What is Resonance Graph?](#1-what-is-resonance-graph)
2. [Quick Start Guide (5 Minutes)](#2-quick-start-guide-5-minutes)
3. [How It Works](#3-how-it-works)
4. [Using the Extension](#4-using-the-extension)
5. [Understanding Your Matches](#5-understanding-your-matches)
6. [Privacy & Your Data](#6-privacy--your-data)
7. [Customizing Settings](#7-customizing-settings)
8. [Tips for Better Matches](#8-tips-for-better-matches)
9. [Frequently Asked Questions](#9-frequently-asked-questions)
10. [Getting Help](#10-getting-help)

---

## 1. What is Resonance Graph?

Resonance Graph is an **AI Social Graph** - a new type of social network that uses artificial intelligence to automatically connect people based on their intellectual interests, rather than explicit friend requests.

### The Problem

Have you ever wished you could find others who share your intellectual interests? Traditional social media connects you based on who you know, not what you're curious about. You might have hundreds of "friends" but no one to discuss that fascinating article you just read.

### The Solution

Resonance Graph creates connections based on **intellectual resonance** - the overlap in what you're reading, learning, and exploring online. When you spend time reading an article about quantum computing, Resonance Graph finds others who are also diving into quantum computing right now.

As an AI Social Graph, it uses:
- **AI (LLMs)** to understand the content you read
- **Vector embeddings** to find semantically similar interests
- **Real-time matching** to connect you with others exploring the same ideas

### Key Concepts

| Term | What It Means |
|------|---------------|
| **Resonance** | When two people are exploring similar intellectual territory |
| **Dwell Time** | How long you spend reading something (shows genuine interest) |
| **Similarity Score** | How closely your interests match (0-100%) |
| **Context Tags** | Topics automatically detected from what you're reading |

---

## 2. Quick Start Guide (5 Minutes)

### Prerequisites

Before starting, make sure you have:
- Google Chrome browser installed
- The Resonance Graph backend running (ask your administrator or see Developer Guide)

### Step 1: Install the Extension (1 minute)

1. Open Google Chrome
2. Type `chrome://extensions/` in the address bar and press Enter
3. Toggle ON **"Developer mode"** in the top right corner
4. Click **"Load unpacked"** button
5. Navigate to the `resonance-graph/extension` folder and select it
6. You should see the Resonance Graph icon appear in your toolbar

```
┌─────────────────────────────────────────────────────────────────┐
│  Chrome Extensions Page                                         │
│                                                                 │
│  [Developer mode: ON ●]                                         │
│                                                                 │
│  [Load unpacked] [Pack extension] [Update]                      │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ 🔵 Resonance Graph                                       │   │
│  │ Find intellectual resonance...                           │   │
│  │ ID: abcdefghijk...                                       │   │
│  │ [Details] [Remove]                          [Enabled ●]  │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Step 2: Verify Connection (30 seconds)

1. Click the Resonance Graph icon in your toolbar
2. Look for the status indicator in the top right
3. It should show **"Connected"** with a green dot

```
┌─────────────────────────────────────┐
│  Resonance                   [● Connected]
│─────────────────────────────────────│
│  ...                                │
└─────────────────────────────────────┘
```

If it shows "Disconnected" or "Backend offline", the backend server isn't running. Ask your administrator for help.

### Step 3: Start Browsing (ongoing)

1. Browse the web as you normally would
2. When you spend 30+ seconds on a page, Resonance Graph analyzes it
3. Click the extension icon anytime to see your matches

### Step 4: See Your First Match (2-3 minutes)

To see matching in action:

1. Open a Wikipedia article about something you're interested in (e.g., "Machine Learning")
2. Actually read it for at least 30 seconds
3. Click the Resonance Graph icon
4. You'll see:
   - A summary of what you're reading
   - Tags like "AI", "Machine Learning", "Technology"
   - Any users with similar interests

**Note**: On a fresh installation, you might not see matches immediately. The system builds your resonance profile over time.

---

## 3. How It Works

### The Journey of Your Reading

```
YOU READ AN ARTICLE
        │
        ▼
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   "Transformers have revolutionized natural language            │
│    processing by introducing self-attention mechanisms..."      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
        │
        │ After 30 seconds of reading...
        ▼
┌─────────────────────────────────────────────────────────────────┐
│  RESONANCE GRAPH EXTRACTS THE ESSENCE                           │
│                                                                 │
│  Summary: "A technical paper discussing transformer             │
│           architecture and attention mechanisms in NLP"         │
│                                                                 │
│  Tags: [AI] [Transformers] [NLP] [Deep Learning]               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
        │
        │ Compared against other readers...
        ▼
┌─────────────────────────────────────────────────────────────────┐
│  RESONANCE DETECTED!                                            │
│                                                                 │
│  👤 Someone in Tokyo is reading about GPT architectures         │
│     Similarity: 92%                                             │
│                                                                 │
│  👤 Someone in London is reading about attention mechanisms     │
│     Similarity: 87%                                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### What Makes a Match?

Two readers "resonate" when:

1. **Similar Content**: You're reading about related topics
2. **Recent Activity**: Both readings happened within the last 24 hours
3. **High Similarity**: The semantic similarity is above 75%

### What Resonance Graph Does NOT Do

- ❌ Track your exact browsing history
- ❌ Store the full text of what you read
- ❌ Share your identity with other users
- ❌ Run on every page (only pages you genuinely read)
- ❌ Work on sensitive pages (banking, email, etc.)

---

## 4. Using the Extension

### The Popup Interface

Click the Resonance Graph icon to open the popup:

```
┌─────────────────────────────────────────────────────────────────┐
│  Resonance                                        [● Connected] │
│─────────────────────────────────────────────────────────────────│
│                                                                 │
│  CURRENT PAGE                                                   │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ Understanding Transformer Architecture                     │ │
│  │ [AI] [Transformers] [NLP] [Deep Learning]                 │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  [          Sync Now          ]                                 │
│                                                                 │
│─────────────────────────────────────────────────────────────────│
│                                                                 │
│  RESONATING MINDS (2)                                           │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ ████████████████████████████████████████████ 92% match    │ │
│  │ "Technical analysis of large language models..."          │ │
│  │ openai.com/research                                       │ │
│  └───────────────────────────────────────────────────────────┘ │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ ██████████████████████████████████████ 87% match          │ │
│  │ "Overview of attention mechanisms in neural networks..."  │ │
│  │ arxiv.org/papers                                          │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│─────────────────────────────────────────────────────────────────│
│                                                                 │
│  RECENT ACTIVITY                                                │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ Machine Learning Basics              2 matches    5m ago  │ │
│  │ Python Programming Guide             0 matches    1h ago  │ │
│  │ Climate Change Research              1 match      2h ago  │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│─────────────────────────────────────────────────────────────────│
│  ID: abc12...                                       [Settings]  │
└─────────────────────────────────────────────────────────────────┘
```

### Understanding Each Section

#### Status Indicator
Shows if you're connected to the backend:
- 🟢 **Connected** - Everything working
- 🟡 **Connecting...** - Establishing connection
- 🔴 **Disconnected** - Backend not available

#### Current Page
Shows what Resonance Graph detected on the page you're viewing:
- **Title**: The page title or detected article name
- **Tags**: Automatically extracted topics

#### Sync Now Button
Manually trigger analysis without waiting for the dwell timer.

#### Resonating Minds
Your matches - people reading similar content:
- **Similarity bar**: Visual representation of match strength
- **Percentage**: 0-100% match score
- **Summary**: What they were reading about
- **Source**: Where they were reading it

#### Recent Activity
Your last 5 synced pages and how many matches each had.

### The Badge Number

The extension icon may show a number badge:

```
┌─────┐
│ 🔵  │   No badge = No recent matches
└─────┘

┌─────┐
│ 🔵 3│   Badge "3" = 3 people resonating with your current reading
└─────┘
```

---

## 5. Understanding Your Matches

### Similarity Scores Explained

| Score | Meaning | What It Feels Like |
|-------|---------|-------------------|
| 90-100% | Nearly identical interests | "We could be reading the same article!" |
| 80-89% | Very similar | "We're definitely exploring the same field" |
| 75-79% | Related interests | "There's meaningful overlap here" |
| Below 75% | Not shown | Filtered out as not relevant enough |

### What the Tags Mean

Tags are automatically extracted topics. They help you understand WHY you matched:

```
Your tags:      [AI] [Machine Learning] [Python]
Their tags:     [AI] [Deep Learning] [Neural Networks]
                 ↑
                 The overlap creates the match!
```

### Interpreting the Summary

The summary is a brief description of what the other person was reading. It's generated by AI to protect their privacy while still being informative:

- ✅ "A technical paper on neural network architectures"
- ✅ "Blog post about productivity techniques for programmers"
- ❌ Not the actual text they read
- ❌ Not their personal information

### Time Window

Matches only include activity from the last 24 hours. This keeps matches fresh and relevant - you're finding people exploring similar ideas RIGHT NOW.

---

## 6. Privacy & Your Data

### What IS Stored

| Data | Where | Purpose |
|------|-------|---------|
| Anonymous User ID | Your browser | Links your activities together |
| Content summaries | Backend server | Finding matches |
| Topic tags | Backend server | Categorizing interests |
| Semantic embeddings | Backend server | Similarity matching |

### What IS NOT Stored

- ❌ Your name, email, or identity
- ❌ Full text of pages you visit
- ❌ Your browsing history
- ❌ Pages you visit for less than 30 seconds
- ❌ Sensitive pages (banking, email, etc.)

### Your User ID

Your User ID is a random string like `abc123-def456-ghi789`. It:
- Is generated randomly on your computer
- Has no connection to your real identity
- Can be reset anytime in Settings
- Is the only way to link your activities

### Data Deletion

You can delete all your data at any time:
1. Click the extension icon
2. Click "Settings"
3. Click "Clear All Data" - removes your local history
4. Click "Reset User ID" - creates a new anonymous identity

Your data on the server can be deleted via the API (see administrator).

### Pages We Skip

The extension automatically ignores:
- Banking sites
- Email sites
- Login pages
- Chrome internal pages
- Extension pages
- Local files

---

## 7. Customizing Settings

### Accessing Settings

1. Click the Resonance Graph icon
2. Click "Settings" in the bottom right

### Available Settings

#### API URL
Where your backend is running. Default: `http://localhost:8000/api/v1`

Only change this if instructed by your administrator.

#### Dwell Threshold
How long you need to stay on a page before it's analyzed.

| Setting | Effect |
|---------|--------|
| 15 seconds | More pages analyzed, possibly including casual glances |
| 30 seconds (default) | Balanced - catches genuine reading |
| 60 seconds | Stricter - only deep reading |

#### User ID Display
Shows your anonymous user ID. You can't change it directly, but you can reset it.

#### Clear All Data
Removes all locally stored history and matches.

#### Reset User ID
Generates a new anonymous ID. Use this if you want a fresh start - you'll no longer match with your previous reading patterns.

---

## 8. Tips for Better Matches

### Do: Read Deeply

The longer you spend on quality content, the more accurate your resonance profile becomes.

```
Better Match Material:
✅ Long-form articles
✅ Research papers
✅ In-depth blog posts
✅ Educational content
✅ Documentation

Less Useful:
❌ Quick news headlines
❌ Social media feeds
❌ Image galleries
❌ Video pages (without transcript)
```

### Do: Explore Diverse Topics

The system works best when you have varied interests that can match with different people:

```
Great Profile:
├── Primary Interest: Machine Learning
├── Secondary: Philosophy of Mind
├── Hobby: Cooking Techniques
└── Current Reading: Climate Science

This person can match with:
- AI researchers
- Philosophy enthusiasts
- Food bloggers
- Climate scientists
```

### Do: Be Patient

Resonance Graph builds your profile over time. After a few days of normal reading, you'll see more relevant matches.

### Don't: Game the System

Spending time on pages you don't actually read won't help - the summaries will reveal mismatches:

```
Your summary: "Quick tips for SEO optimization"
Their summary: "Deep analysis of distributed consensus algorithms"
Result: Low similarity, no match
```

### Don't: Expect Instant Results

If you're the only person using the system (e.g., local testing), you won't have anyone to match with. Matches require multiple users exploring similar content.

---

## 9. Frequently Asked Questions

### General Questions

**Q: Do I need to create an account?**
A: No! Resonance Graph uses a randomly generated anonymous ID. No account needed.

**Q: Can other users see who I am?**
A: No. Users only see anonymized summaries of content, not your identity or the exact pages you visited.

**Q: Why don't I see any matches?**
A: Common reasons:
- You're the only user (in local testing)
- No one else is reading similar content right now
- The 24-hour time window excludes older activity
- Content wasn't similar enough (below 75% threshold)

**Q: Why did a page I read not get analyzed?**
A: Possible reasons:
- You were on the page for less than 30 seconds
- The page had very little text content
- The page was on an excluded list (banking, email)
- The backend was temporarily unavailable

### Technical Questions

**Q: What happens if the backend goes offline?**
A: The extension continues tracking locally. When the backend returns, you can use "Sync Now" to catch up.

**Q: Does this work on mobile?**
A: Currently, only Chrome desktop is supported. Mobile browser extensions have limited capabilities.

**Q: Can I use this with Firefox/Safari/Edge?**
A: Currently Chrome only. The extension uses Chrome-specific APIs.

**Q: How much data does this use?**
A: Very little. Each sync sends about 1-2KB of data (just the summary and metadata, not the full page).

### Privacy Questions

**Q: Is my browsing history being tracked?**
A: No. Only pages where you spend 30+ seconds are processed, and only summaries are stored.

**Q: Can my employer see my matches?**
A: Whoever runs the backend server can see anonymized data, but not your real identity.

**Q: How do I completely opt out?**
A: Disable or remove the extension from `chrome://extensions/`.

---

## 10. Getting Help

### Self-Help Resources

1. **This Guide**: Re-read relevant sections
2. **Troubleshooting Guide**: See `docs/TROUBLESHOOTING.md`
3. **Check Status**: Click extension → look for green "Connected"

### Common Issues Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| "Backend offline" | Make sure the server is running |
| No matches showing | Wait for other users, or run seed script |
| Extension not loading | Check icons exist, reload extension |
| Popup not opening | Click directly on icon (not right-click) |

### Reporting Issues

If you encounter bugs:
1. Note what you were doing when it happened
2. Check the browser console (F12) for errors
3. Report to your administrator or the development team

### Feature Requests

Have ideas for improvements? Document them clearly:
- What problem does it solve?
- How would it work?
- Why is it important?

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     RESONANCE GRAPH QUICK REFERENCE                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  BASIC USAGE                                                                │
│  ───────────────────────────────────────────────────────────────────────── │
│  • Browse normally                                                          │
│  • Spend 30+ seconds on pages you genuinely read                           │
│  • Click extension icon to see matches                                      │
│                                                                             │
│  UNDERSTANDING MATCHES                                                      │
│  ───────────────────────────────────────────────────────────────────────── │
│  • 90%+ = Nearly identical interests                                        │
│  • 80-89% = Very similar                                                    │
│  • 75-79% = Related interests                                               │
│  • Below 75% = Not shown                                                    │
│                                                                             │
│  BADGE NUMBERS                                                              │
│  ───────────────────────────────────────────────────────────────────────── │
│  • Number on icon = current resonating users                                │
│  • No badge = no current matches                                            │
│                                                                             │
│  SETTINGS ACCESS                                                            │
│  ───────────────────────────────────────────────────────────────────────── │
│  • Click icon → Settings link (bottom right)                                │
│  • Clear data: removes local history                                        │
│  • Reset ID: creates new anonymous identity                                 │
│                                                                             │
│  PRIVACY                                                                    │
│  ───────────────────────────────────────────────────────────────────────── │
│  • Anonymous ID (no real identity stored)                                   │
│  • Only summaries stored (not full pages)                                   │
│  • Banking/email sites excluded automatically                               │
│                                                                             │
│  TROUBLESHOOTING                                                            │
│  ───────────────────────────────────────────────────────────────────────── │
│  • Red dot = Backend offline → contact admin                                │
│  • No matches = Normal if few users                                         │
│  • Extension not loading = Reload in chrome://extensions                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

**Enjoy finding your intellectual tribe!**

*The Resonance Graph Team*
