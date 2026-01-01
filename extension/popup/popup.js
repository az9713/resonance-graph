/**
 * Resonance Graph - Popup Script
 *
 * Handles the popup UI interactions and displays resonance data.
 */

// DOM Elements
const elements = {
  statusIndicator: document.getElementById('statusIndicator'),
  statusDot: document.querySelector('.status-dot'),
  statusText: document.querySelector('.status-text'),
  pageTitle: document.getElementById('pageTitle'),
  currentTags: document.getElementById('currentTags'),
  syncNowBtn: document.getElementById('syncNowBtn'),
  matchCount: document.getElementById('matchCount'),
  matchesList: document.getElementById('matchesList'),
  historyList: document.getElementById('historyList'),
  userId: document.getElementById('userId'),
  optionsLink: document.getElementById('optionsLink'),
};

/**
 * Update connection status indicator
 */
function updateStatus(status, message) {
  elements.statusDot.className = 'status-dot';

  switch (status) {
    case 'connected':
      elements.statusDot.classList.add('connected');
      elements.statusText.textContent = message || 'Connected';
      break;
    case 'error':
      elements.statusDot.classList.add('error');
      elements.statusText.textContent = message || 'Disconnected';
      break;
    default:
      elements.statusText.textContent = message || 'Connecting...';
  }
}

/**
 * Create a tag element
 */
function createTagElement(tag) {
  const span = document.createElement('span');
  span.className = 'tag';
  span.textContent = tag;
  return span;
}

/**
 * Format relative time
 */
function formatRelativeTime(timestamp) {
  const now = new Date();
  const then = new Date(timestamp);
  const diffMs = now - then;
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);

  if (diffMins < 1) return 'Just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  return then.toLocaleDateString();
}

/**
 * Render matches list
 */
function renderMatches(matches) {
  elements.matchCount.textContent = matches.length;

  if (!matches || matches.length === 0) {
    elements.matchesList.innerHTML = '<p class="empty-state">No resonance detected yet. Keep exploring!</p>';
    return;
  }

  elements.matchesList.innerHTML = matches.map(match => `
    <div class="match-card">
      <div class="match-header">
        <span class="match-tags">${(match.context_tags || '').split(',').slice(0, 3).map(t => `<span class="tag">${t.trim()}</span>`).join('')}</span>
        <span class="match-similarity">${Math.round(match.similarity * 100)}% match</span>
      </div>
      <p class="match-summary">${match.content_summary || 'Similar content detected'}</p>
      <p class="match-url">${truncateUrl(match.source_url)}</p>
    </div>
  `).join('');
}

/**
 * Render history list
 */
function renderHistory(history) {
  if (!history || history.length === 0) {
    elements.historyList.innerHTML = '<p class="empty-state">No activity recorded yet.</p>';
    return;
  }

  const recentHistory = history.slice(0, 5);
  elements.historyList.innerHTML = recentHistory.map(item => `
    <div class="history-item">
      <div>
        <p class="history-title">${item.title || 'Untitled'}</p>
        <p class="history-time">${formatRelativeTime(item.timestamp)}</p>
      </div>
      <span class="history-matches">${item.matches?.length || 0} matches</span>
    </div>
  `).join('');
}

/**
 * Truncate URL for display
 */
function truncateUrl(url) {
  if (!url) return '';
  try {
    const parsed = new URL(url);
    let display = parsed.hostname + parsed.pathname;
    if (display.length > 40) {
      display = display.substring(0, 37) + '...';
    }
    return display;
  } catch {
    return url.substring(0, 40);
  }
}

/**
 * Update current page info
 */
async function updateCurrentPage() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab) {
      elements.pageTitle.textContent = tab.title || 'Current page';
    }
  } catch (e) {
    elements.pageTitle.textContent = 'Unable to read page';
  }
}

/**
 * Update current page tags from latest resonance
 */
function updateCurrentTags(tags) {
  elements.currentTags.innerHTML = '';
  if (tags && tags.length > 0) {
    tags.forEach(tag => {
      elements.currentTags.appendChild(createTagElement(tag));
    });
  }
}

/**
 * Handle manual sync button click
 */
async function handleSyncNow() {
  elements.syncNowBtn.classList.add('loading');
  elements.syncNowBtn.disabled = true;

  try {
    const result = await chrome.runtime.sendMessage({ action: 'manualSync' });

    if (result && result.success) {
      // Update UI with new data
      updateCurrentTags(result.context_tags);
      renderMatches(result.resonating_users || []);

      // Refresh history
      const data = await chrome.storage.local.get(['resonanceHistory']);
      renderHistory(data.resonanceHistory || []);
    } else {
      console.log('Sync returned no result or failed');
    }
  } catch (e) {
    console.error('Sync error:', e);
  } finally {
    elements.syncNowBtn.classList.remove('loading');
    elements.syncNowBtn.disabled = false;
  }
}

/**
 * Check backend health
 */
async function checkHealth() {
  try {
    const result = await chrome.runtime.sendMessage({ action: 'checkHealth' });
    if (result && result.healthy) {
      updateStatus('connected', `${result.llm_provider} ready`);
    } else {
      updateStatus('error', 'Backend offline');
    }
  } catch (e) {
    updateStatus('error', 'Connection failed');
  }
}

/**
 * Load and display stored data
 */
async function loadStoredData() {
  try {
    const data = await chrome.runtime.sendMessage({ action: 'getStatus' });

    // Update user ID
    if (data.userId) {
      elements.userId.textContent = `ID: ${data.userId.substring(0, 8)}...`;
    }

    // Update latest resonance
    if (data.latestResonance) {
      updateCurrentTags(data.latestResonance.tags || []);
      renderMatches(data.latestResonance.matches || []);
    }

    // Update history
    renderHistory(data.resonanceHistory || []);

  } catch (e) {
    console.error('Error loading stored data:', e);
  }
}

/**
 * Initialize popup
 */
async function init() {
  // Set up event listeners
  elements.syncNowBtn.addEventListener('click', handleSyncNow);
  elements.optionsLink.addEventListener('click', (e) => {
    e.preventDefault();
    chrome.runtime.openOptionsPage();
  });

  // Load initial data
  await updateCurrentPage();
  await loadStoredData();

  // Check backend health
  await checkHealth();
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', init);
