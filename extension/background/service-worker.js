/**
 * Resonance Graph - Service Worker
 *
 * Handles:
 * - Tab dwell time tracking
 * - User ID generation and storage
 * - API calls to backend
 * - Badge updates for resonance matches
 */

// Configuration
const CONFIG = {
  API_BASE_URL: 'http://localhost:8000/api/v1',
  DWELL_THRESHOLD_SECONDS: 30,
  CHECK_INTERVAL_SECONDS: 5,
  MIN_CONTENT_LENGTH: 100,
};

// State tracking (will be lost when service worker sleeps)
const tabDwellTimes = new Map(); // tabId -> { url, startTime, lastCheck }

/**
 * Generate a UUID v4
 */
function generateUUID() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

/**
 * Get or create user ID
 */
async function getUserId() {
  const result = await chrome.storage.local.get(['userId']);
  if (result.userId) {
    return result.userId;
  }

  const newUserId = generateUUID();
  await chrome.storage.local.set({ userId: newUserId });
  console.log('[Resonance] Generated new user ID:', newUserId);
  return newUserId;
}

/**
 * Check if URL should be tracked (exclude internal pages, extensions, etc.)
 */
function shouldTrackUrl(url) {
  if (!url) return false;

  const excludedPatterns = [
    /^chrome:\/\//,
    /^chrome-extension:\/\//,
    /^about:/,
    /^edge:\/\//,
    /^brave:\/\//,
    /^file:\/\//,
    /^view-source:/,
    /^data:/,
  ];

  return !excludedPatterns.some(pattern => pattern.test(url));
}

/**
 * Send content to backend for processing
 */
async function syncMind(tabId, url, title) {
  try {
    // Request content from content script
    let content;
    try {
      const response = await chrome.tabs.sendMessage(tabId, { action: 'getContent' });
      content = response;
    } catch (e) {
      console.log('[Resonance] Could not get content from tab:', e.message);
      return null;
    }

    if (!content || !content.text || content.text.length < CONFIG.MIN_CONTENT_LENGTH) {
      console.log('[Resonance] Content too short or empty, skipping');
      return null;
    }

    const userId = await getUserId();
    const dwellInfo = tabDwellTimes.get(tabId);
    const dwellTimeSeconds = dwellInfo
      ? Math.floor((Date.now() - dwellInfo.startTime) / 1000)
      : CONFIG.DWELL_THRESHOLD_SECONDS;

    const payload = {
      user_id: userId,
      url: url,
      title: title || content.title || 'Untitled',
      raw_text: content.text,
      dwell_time_seconds: dwellTimeSeconds,
      timestamp: new Date().toISOString(),
    };

    console.log('[Resonance] Sending to backend:', {
      url: payload.url,
      textLength: payload.raw_text.length,
      dwellTime: payload.dwell_time_seconds,
    });

    const response = await fetch(`${CONFIG.API_BASE_URL}/sync_mind`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(`API error: ${response.status} - ${errorText}`);
    }

    const result = await response.json();
    console.log('[Resonance] Backend response:', result);

    // Store the result
    await storeResonanceResult(result, url, title);

    // Update badge
    updateBadge(result.resonating_users?.length || 0);

    return result;

  } catch (error) {
    console.error('[Resonance] Error syncing mind:', error);
    return null;
  }
}

/**
 * Store resonance result in local storage
 */
async function storeResonanceResult(result, url, title) {
  const stored = await chrome.storage.local.get(['resonanceHistory', 'latestResonance']);

  const historyEntry = {
    timestamp: new Date().toISOString(),
    url: url,
    title: title,
    eventId: result.event_id,
    summary: result.content_summary,
    tags: result.context_tags,
    matches: result.resonating_users || [],
  };

  // Update history (keep last 50 entries)
  const history = stored.resonanceHistory || [];
  history.unshift(historyEntry);
  if (history.length > 50) {
    history.pop();
  }

  await chrome.storage.local.set({
    resonanceHistory: history,
    latestResonance: historyEntry,
  });
}

/**
 * Update extension badge with match count
 */
function updateBadge(matchCount) {
  if (matchCount > 0) {
    chrome.action.setBadgeText({ text: String(matchCount) });
    chrome.action.setBadgeBackgroundColor({ color: '#4CAF50' });
  } else {
    chrome.action.setBadgeText({ text: '' });
  }
}

/**
 * Handle tab dwell time tracking
 */
function startTrackingTab(tabId, url) {
  if (!shouldTrackUrl(url)) {
    return;
  }

  tabDwellTimes.set(tabId, {
    url: url,
    startTime: Date.now(),
    lastCheck: Date.now(),
    synced: false,
  });

  console.log('[Resonance] Started tracking tab:', tabId, url);
}

/**
 * Stop tracking a tab
 */
function stopTrackingTab(tabId) {
  tabDwellTimes.delete(tabId);
}

/**
 * Check dwell times and trigger sync if threshold met
 */
async function checkDwellTimes() {
  const now = Date.now();

  for (const [tabId, info] of tabDwellTimes.entries()) {
    if (info.synced) continue;

    const dwellSeconds = (now - info.startTime) / 1000;

    if (dwellSeconds >= CONFIG.DWELL_THRESHOLD_SECONDS) {
      console.log('[Resonance] Dwell threshold reached for tab:', tabId);

      // Mark as synced to avoid re-syncing
      info.synced = true;
      tabDwellTimes.set(tabId, info);

      // Get tab info and sync
      try {
        const tab = await chrome.tabs.get(tabId);
        if (tab && tab.url === info.url) {
          await syncMind(tabId, tab.url, tab.title);
        }
      } catch (e) {
        console.log('[Resonance] Tab no longer exists:', tabId);
        stopTrackingTab(tabId);
      }
    }
  }
}

// ----- Event Listeners -----

// Extension installed
chrome.runtime.onInstalled.addListener(async (details) => {
  console.log('[Resonance] Extension installed:', details.reason);

  // Generate user ID on install
  await getUserId();

  // Set up alarm for dwell time checking
  chrome.alarms.create('checkDwellTimes', {
    periodInMinutes: CONFIG.CHECK_INTERVAL_SECONDS / 60,
  });

  // Initialize storage
  const stored = await chrome.storage.local.get(['resonanceHistory']);
  if (!stored.resonanceHistory) {
    await chrome.storage.local.set({ resonanceHistory: [] });
  }
});

// Alarm triggered (for dwell time checking)
chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name === 'checkDwellTimes') {
    await checkDwellTimes();
  }
});

// Tab activated (user switched to this tab)
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  try {
    const tab = await chrome.tabs.get(activeInfo.tabId);
    startTrackingTab(activeInfo.tabId, tab.url);
  } catch (e) {
    console.log('[Resonance] Could not get tab info:', e.message);
  }
});

// Tab updated (URL changed or page loaded)
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  if (changeInfo.status === 'complete' && tab.url) {
    // Reset tracking when URL changes
    const existing = tabDwellTimes.get(tabId);
    if (!existing || existing.url !== tab.url) {
      startTrackingTab(tabId, tab.url);
    }
  }
});

// Tab closed
chrome.tabs.onRemoved.addListener((tabId) => {
  stopTrackingTab(tabId);
});

// Message from content script or popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'getStatus') {
    // Return current status for popup
    chrome.storage.local.get(['userId', 'latestResonance', 'resonanceHistory'])
      .then(data => sendResponse(data));
    return true; // Keep channel open for async response
  }

  if (message.action === 'manualSync') {
    // Manual sync triggered from popup
    chrome.tabs.query({ active: true, currentWindow: true })
      .then(async (tabs) => {
        if (tabs[0]) {
          const result = await syncMind(tabs[0].id, tabs[0].url, tabs[0].title);
          sendResponse(result);
        } else {
          sendResponse(null);
        }
      });
    return true;
  }

  if (message.action === 'checkHealth') {
    // Check backend health
    fetch(`${CONFIG.API_BASE_URL}/health`)
      .then(res => res.json())
      .then(data => sendResponse({ healthy: true, ...data }))
      .catch(err => sendResponse({ healthy: false, error: err.message }));
    return true;
  }
});

// Initialize on service worker start
console.log('[Resonance] Service worker started');
