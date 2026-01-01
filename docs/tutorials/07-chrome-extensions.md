# Tutorial 7: Chrome Extensions (Manifest V3)

This tutorial explains how Chrome extensions work, specifically using Manifest V3, the current standard.

---

## Table of Contents

1. [What is a Chrome Extension?](#what-is-a-chrome-extension)
2. [Anatomy of an Extension](#anatomy-of-an-extension)
3. [manifest.json Explained](#manifestjson-explained)
4. [Service Worker (Background Script)](#service-worker-background-script)
5. [Content Scripts](#content-scripts)
6. [Popup UI](#popup-ui)
7. [Chrome Storage API](#chrome-storage-api)
8. [Message Passing](#message-passing)
9. [Loading Your Extension](#loading-your-extension)
10. [Practice Exercises](#practice-exercises)

---

## What is a Chrome Extension?

A Chrome extension is a small program that runs inside the browser. It can:
- Modify web pages (inject scripts/styles)
- Add browser UI (popups, sidebars)
- Run background tasks
- Access browser APIs (tabs, storage, history)

### Extension Components

```
┌─────────────────────────────────────────────────────────────────┐
│                          BROWSER                                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                     SERVICE WORKER                        │  │
│  │  • Runs in the background                                 │  │
│  │  • Listens for events                                     │  │
│  │  • Makes API calls                                        │  │
│  │  • No DOM access                                          │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              ↑↓                                 │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │     POPUP       │    │  CONTENT SCRIPT │                    │
│  │  • UI when      │    │  • Runs in web  │                    │
│  │    user clicks  │    │    page context │                    │
│  │    icon         │    │  • DOM access   │                    │
│  │  • HTML/CSS/JS  │    │  • Limited APIs │                    │
│  └─────────────────┘    └─────────────────┘                    │
│                                 ↓                               │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                     WEB PAGE                              │  │
│  │  • The website the user is viewing                        │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Anatomy of an Extension

### File Structure

```
my-extension/
├── manifest.json          # Required: metadata and permissions
├── background/
│   └── service-worker.js  # Background script (event-driven)
├── content/
│   └── content-script.js  # Runs in web page context
├── popup/
│   ├── popup.html         # Popup UI when clicking icon
│   ├── popup.js           # Popup logic
│   └── popup.css          # Popup styles
├── options/
│   ├── options.html       # Settings page
│   └── options.js
└── icons/
    ├── icon16.png         # Toolbar icon
    ├── icon48.png         # Extension management
    └── icon128.png        # Chrome Web Store
```

### Minimum Viable Extension

```
minimal-extension/
├── manifest.json
└── background/
    └── service-worker.js
```

---

## manifest.json Explained

The manifest is the configuration file that tells Chrome about your extension.

### Basic Structure

```json
{
  "manifest_version": 3,
  "name": "My Extension",
  "version": "1.0.0",
  "description": "Does cool things",

  "permissions": [...],
  "host_permissions": [...],

  "background": {...},
  "content_scripts": [...],
  "action": {...}
}
```

### Complete Example

```json
{
  "manifest_version": 3,
  "name": "Resonance Graph",
  "version": "1.0.0",
  "description": "Track intellectual resonance across the web",

  "permissions": [
    "storage",
    "tabs",
    "alarms",
    "activeTab"
  ],

  "host_permissions": [
    "http://localhost:8000/*"
  ],

  "background": {
    "service_worker": "background/service-worker.js",
    "type": "module"
  },

  "content_scripts": [
    {
      "matches": ["https://*/*", "http://*/*"],
      "js": ["content/content-script.js"],
      "run_at": "document_idle"
    }
  ],

  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": {
      "16": "icons/icon16.png",
      "48": "icons/icon48.png",
      "128": "icons/icon128.png"
    }
  },

  "icons": {
    "16": "icons/icon16.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  }
}
```

### Permissions Explained

| Permission | Provides Access To |
|------------|-------------------|
| `storage` | chrome.storage API for saving data |
| `tabs` | chrome.tabs API for tab information |
| `alarms` | chrome.alarms API for scheduled tasks |
| `activeTab` | Access to current tab when user invokes extension |
| `scripting` | Programmatically inject scripts |
| `notifications` | Show desktop notifications |

### Host Permissions

Allows your extension to make network requests:

```json
"host_permissions": [
  "http://localhost:8000/*",
  "https://api.example.com/*",
  "*://*.wikipedia.org/*"
]
```

---

## Service Worker (Background Script)

The service worker is the "brain" of your extension. It:
- Runs in the background (but not constantly!)
- Handles events
- Makes API calls
- Coordinates between components

### Manifest V3 Key Change

**Old (V2)**: Background pages ran persistently
**New (V3)**: Service workers are event-driven and can be terminated

### Basic Service Worker

```javascript
// background/service-worker.js

// Called when extension is installed
chrome.runtime.onInstalled.addListener((details) => {
  console.log("Extension installed!", details.reason);

  // Initialize storage
  chrome.storage.local.set({
    userId: crypto.randomUUID(),
    settings: { dwellThreshold: 30 }
  });
});

// Called when extension starts
chrome.runtime.onStartup.addListener(() => {
  console.log("Browser started, extension waking up");
});
```

### Listening for Tab Events

```javascript
// Track when tabs are updated
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete') {
    console.log(`Tab ${tabId} finished loading: ${tab.url}`);
  }
});

// Track when tabs are activated (user switches tabs)
chrome.tabs.onActivated.addListener((activeInfo) => {
  console.log(`Switched to tab ${activeInfo.tabId}`);
});

// Track when tabs are closed
chrome.tabs.onRemoved.addListener((tabId) => {
  console.log(`Tab ${tabId} closed`);
});
```

### Using Alarms (Instead of setTimeout)

Service workers can be terminated at any time. Use alarms for scheduled tasks:

```javascript
// DON'T do this - setTimeout won't work reliably
setTimeout(() => {
  doSomething();  // May never run!
}, 60000);

// DO this instead - alarms persist
chrome.alarms.create('myTask', { delayInMinutes: 1 });

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === 'myTask') {
    doSomething();  // Guaranteed to run
  }
});

// Repeating alarm
chrome.alarms.create('checkData', {
  periodInMinutes: 5  // Every 5 minutes
});
```

### Message Handling

```javascript
// Listen for messages from content scripts or popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  console.log("Received message:", message);
  console.log("From:", sender.tab ? sender.tab.url : "popup");

  if (message.action === 'getData') {
    // Async response
    fetchData().then(data => {
      sendResponse({ success: true, data });
    });
    return true;  // Keep message channel open for async response
  }

  if (message.action === 'saveSettings') {
    chrome.storage.local.set({ settings: message.settings });
    sendResponse({ success: true });
  }
});
```

---

## Content Scripts

Content scripts run in the context of web pages. They can:
- Read and modify the DOM
- Listen for page events
- Send messages to the service worker

### Cannot Do:
- Access chrome.* APIs (except runtime, storage)
- Access extension pages directly
- Access other page scripts' variables

### Basic Content Script

```javascript
// content/content-script.js

console.log("Content script loaded on:", window.location.href);

// Extract page content
function getPageContent() {
  // Try to find the main article
  const article = document.querySelector('article')
    || document.querySelector('main')
    || document.querySelector('.content')
    || document.body;

  return {
    title: document.title,
    url: window.location.href,
    text: article.innerText.slice(0, 10000)  // Limit size
  };
}

// Listen for messages from service worker
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getContent') {
    const content = getPageContent();
    sendResponse(content);
  }
  return true;
});
```

### Sending Messages to Service Worker

```javascript
// content/content-script.js

// Send data to service worker
chrome.runtime.sendMessage({
  action: 'pageLoaded',
  data: getPageContent()
});

// With response handling
chrome.runtime.sendMessage(
  { action: 'saveContent', content: getPageContent() },
  (response) => {
    if (response.success) {
      console.log("Content saved!");
    }
  }
);
```

### Modifying the Page

```javascript
// Add a floating indicator
const indicator = document.createElement('div');
indicator.id = 'resonance-indicator';
indicator.innerHTML = '🔗';
indicator.style.cssText = `
  position: fixed;
  bottom: 20px;
  right: 20px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #4CAF50;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 10000;
  font-size: 20px;
`;
document.body.appendChild(indicator);

indicator.addEventListener('click', () => {
  chrome.runtime.sendMessage({ action: 'openPopup' });
});
```

---

## Popup UI

The popup appears when the user clicks the extension icon.

### popup.html

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <link rel="stylesheet" href="popup.css">
</head>
<body>
  <div class="container">
    <h1>Resonance Graph</h1>

    <div id="status">
      <span class="dot" id="statusDot"></span>
      <span id="statusText">Connected</span>
    </div>

    <div id="matches">
      <h2>Resonating Users</h2>
      <ul id="matchList">
        <!-- Populated by JavaScript -->
      </ul>
    </div>

    <div id="empty" style="display: none;">
      No matches yet. Keep exploring!
    </div>
  </div>

  <script src="popup.js"></script>
</body>
</html>
```

### popup.css

```css
body {
  width: 300px;
  min-height: 200px;
  margin: 0;
  padding: 16px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

h1 {
  margin: 0;
  font-size: 18px;
  color: #1a1a1a;
}

#status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #f5f5f5;
  border-radius: 6px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #4CAF50;
}

.dot.error {
  background: #f44336;
}

#matchList {
  list-style: none;
  padding: 0;
  margin: 0;
}

#matchList li {
  padding: 12px;
  background: #f9f9f9;
  border-radius: 6px;
  margin-bottom: 8px;
}

.similarity {
  color: #666;
  font-size: 12px;
}
```

### popup.js

```javascript
// popup/popup.js

document.addEventListener('DOMContentLoaded', async () => {
  const statusDot = document.getElementById('statusDot');
  const statusText = document.getElementById('statusText');
  const matchList = document.getElementById('matchList');
  const emptyState = document.getElementById('empty');

  // Load saved matches from storage
  const { matches = [], lastSync } = await chrome.storage.local.get(['matches', 'lastSync']);

  if (matches.length === 0) {
    document.getElementById('matches').style.display = 'none';
    emptyState.style.display = 'block';
    return;
  }

  // Display matches
  matchList.innerHTML = matches.map(match => `
    <li>
      <div class="summary">${match.content_summary}</div>
      <div class="similarity">${Math.round(match.similarity * 100)}% similar</div>
    </li>
  `).join('');

  // Update status
  if (lastSync) {
    const ago = Math.round((Date.now() - lastSync) / 60000);
    statusText.textContent = `Last sync: ${ago} min ago`;
  }
});

// Listen for updates
chrome.storage.onChanged.addListener((changes) => {
  if (changes.matches) {
    location.reload();  // Simple way to refresh
  }
});
```

---

## Chrome Storage API

Chrome Storage persists data for your extension.

### Types of Storage

| Type | Size Limit | Synced? | Use Case |
|------|------------|---------|----------|
| `local` | 10MB | No | Large data, local only |
| `sync` | 100KB | Yes | Settings across devices |
| `session` | 10MB | No | Temporary, cleared on restart |

### Basic Operations

```javascript
// Set data
await chrome.storage.local.set({
  userId: 'abc123',
  settings: { theme: 'dark' }
});

// Get data
const { userId, settings } = await chrome.storage.local.get(['userId', 'settings']);
console.log(userId);    // 'abc123'
console.log(settings);  // { theme: 'dark' }

// Get all data
const all = await chrome.storage.local.get(null);

// Remove specific keys
await chrome.storage.local.remove(['oldKey']);

// Clear all
await chrome.storage.local.clear();
```

### Listen for Changes

```javascript
chrome.storage.onChanged.addListener((changes, areaName) => {
  if (areaName !== 'local') return;

  if (changes.settings) {
    console.log('Old settings:', changes.settings.oldValue);
    console.log('New settings:', changes.settings.newValue);
  }
});
```

### Storage Best Practices

```javascript
// Use a structured approach
const STORAGE_KEYS = {
  USER_ID: 'userId',
  SETTINGS: 'settings',
  MATCHES: 'matches',
  LAST_SYNC: 'lastSync'
};

async function getSettings() {
  const { [STORAGE_KEYS.SETTINGS]: settings } = await chrome.storage.local.get(STORAGE_KEYS.SETTINGS);
  return settings || { dwellThreshold: 30 };
}

async function saveSettings(newSettings) {
  await chrome.storage.local.set({ [STORAGE_KEYS.SETTINGS]: newSettings });
}
```

---

## Message Passing

Components communicate through messages.

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SERVICE WORKER                              │
│                                                                 │
│  chrome.runtime.onMessage.addListener(...)                      │
│                      ↑                 ↑                        │
│                      │ sendMessage     │ sendMessage            │
│                      │                 │                        │
└──────────────────────┼─────────────────┼────────────────────────┘
                       │                 │
          ┌────────────┴──┐         ┌────┴────────────┐
          │               │         │                 │
          ▼               │         │                 ▼
┌─────────────────┐       │         │        ┌─────────────────┐
│  CONTENT SCRIPT │       │         │        │     POPUP       │
│                 │       │         │        │                 │
│  Can only send  │       │         │        │  Can only send  │
│  to service     │       │         │        │  to service     │
│  worker         │       │         │        │  worker         │
└─────────────────┘       │         │        └─────────────────┘
                          │         │
                          ▼         ▼
                    chrome.tabs.sendMessage(tabId, ...)
                    (Service worker → Content Script)
```

### Content Script ↔ Service Worker

```javascript
// Content script sending
chrome.runtime.sendMessage({ action: 'getData' }, (response) => {
  console.log("Got response:", response);
});

// Service worker receiving
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'getData') {
    // sender.tab contains info about the sending tab
    console.log("From tab:", sender.tab.url);
    sendResponse({ data: 'here is your data' });
  }
  return true;  // Required for async sendResponse
});
```

### Service Worker → Content Script

```javascript
// Service worker sending to specific tab
chrome.tabs.sendMessage(tabId, { action: 'highlight' }, (response) => {
  console.log("Content script responded:", response);
});

// Content script receiving
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'highlight') {
    document.body.style.background = 'yellow';
    sendResponse({ success: true });
  }
  return true;
});
```

### Popup ↔ Service Worker

```javascript
// Popup sending
chrome.runtime.sendMessage({ action: 'getMatches' }, (response) => {
  displayMatches(response.matches);
});

// Service worker handles same as content script
```

---

## Loading Your Extension

### Development Mode

1. Open Chrome
2. Navigate to `chrome://extensions/`
3. Enable "Developer mode" (toggle in top-right)
4. Click "Load unpacked"
5. Select your extension folder
6. Extension appears in the list

### Debugging

```
Service Worker:
  chrome://extensions/ → Your Extension → "Service Worker" link

Content Script:
  Right-click page → Inspect → Console
  Look for messages from your content script

Popup:
  Right-click extension icon → Inspect popup
```

### Reloading Changes

After modifying code:
1. Go to `chrome://extensions/`
2. Click the refresh icon on your extension
3. Reload any pages using content scripts

### Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| "Manifest file is missing or unreadable" | Invalid JSON in manifest | Check for syntax errors |
| "Service worker registration failed" | JS error in service worker | Check console for errors |
| "Cannot read properties of undefined" | Accessing uninitialized storage | Check storage.get returns |

---

## Practice Exercises

### Exercise 1: Hello World Extension

Create a minimal extension that:
- Shows a popup with "Hello, World!"
- Logs a message when installed

<details>
<summary>Solution</summary>

**manifest.json:**
```json
{
  "manifest_version": 3,
  "name": "Hello World",
  "version": "1.0.0",
  "action": {
    "default_popup": "popup.html"
  },
  "background": {
    "service_worker": "service-worker.js"
  }
}
```

**popup.html:**
```html
<!DOCTYPE html>
<html>
<body>
  <h1>Hello, World!</h1>
</body>
</html>
```

**service-worker.js:**
```javascript
chrome.runtime.onInstalled.addListener(() => {
  console.log("Extension installed!");
});
```
</details>

### Exercise 2: Page Title Logger

Create an extension that logs the title of every page you visit.

<details>
<summary>Solution</summary>

**manifest.json:**
```json
{
  "manifest_version": 3,
  "name": "Title Logger",
  "version": "1.0.0",
  "permissions": ["tabs"],
  "background": {
    "service_worker": "service-worker.js"
  }
}
```

**service-worker.js:**
```javascript
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab.title) {
    console.log(`📄 ${tab.title}`);
    console.log(`   ${tab.url}`);
  }
});
```
</details>

### Exercise 3: Content Extractor

Create an extension that extracts and displays the main content of a page in the popup.

<details>
<summary>Solution</summary>

**manifest.json:**
```json
{
  "manifest_version": 3,
  "name": "Content Extractor",
  "version": "1.0.0",
  "permissions": ["activeTab", "scripting"],
  "action": {
    "default_popup": "popup.html"
  }
}
```

**popup.html:**
```html
<!DOCTYPE html>
<html>
<head>
  <style>
    body { width: 400px; padding: 10px; font-family: sans-serif; }
    #content { max-height: 300px; overflow-y: auto; }
  </style>
</head>
<body>
  <h2 id="title">Loading...</h2>
  <div id="content"></div>
  <script src="popup.js"></script>
</body>
</html>
```

**popup.js:**
```javascript
async function extractContent() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

  const results = await chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => {
      const article = document.querySelector('article')
        || document.querySelector('main')
        || document.body;
      return {
        title: document.title,
        content: article.innerText.slice(0, 1000)
      };
    }
  });

  const { title, content } = results[0].result;
  document.getElementById('title').textContent = title;
  document.getElementById('content').textContent = content + '...';
}

extractContent();
```
</details>

---

## Next Steps

Now that you understand Chrome extensions, continue to:
- [Tutorial 8: Vector Embeddings & Similarity](./08-vector-embeddings.md)
