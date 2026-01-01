/**
 * Resonance Graph - Options Page Script
 */

const DEFAULT_SETTINGS = {
  apiUrl: 'http://localhost:8000/api/v1',
  dwellThreshold: 30,
};

// DOM Elements
const elements = {
  apiUrl: document.getElementById('apiUrl'),
  dwellThreshold: document.getElementById('dwellThreshold'),
  userIdDisplay: document.getElementById('userIdDisplay'),
  saveBtn: document.getElementById('saveBtn'),
  clearDataBtn: document.getElementById('clearDataBtn'),
  resetIdBtn: document.getElementById('resetIdBtn'),
  statusMessage: document.getElementById('statusMessage'),
};

/**
 * Show status message
 */
function showStatus(message, type = 'success') {
  elements.statusMessage.textContent = message;
  elements.statusMessage.className = `status-message ${type}`;

  setTimeout(() => {
    elements.statusMessage.className = 'status-message';
  }, 3000);
}

/**
 * Load settings from storage
 */
async function loadSettings() {
  const data = await chrome.storage.local.get([
    'settings',
    'userId',
  ]);

  const settings = data.settings || DEFAULT_SETTINGS;

  elements.apiUrl.value = settings.apiUrl || DEFAULT_SETTINGS.apiUrl;
  elements.dwellThreshold.value = settings.dwellThreshold || DEFAULT_SETTINGS.dwellThreshold;

  if (data.userId) {
    elements.userIdDisplay.textContent = data.userId;
  } else {
    elements.userIdDisplay.textContent = 'Not generated yet';
  }
}

/**
 * Save settings to storage
 */
async function saveSettings() {
  const settings = {
    apiUrl: elements.apiUrl.value.trim() || DEFAULT_SETTINGS.apiUrl,
    dwellThreshold: parseInt(elements.dwellThreshold.value) || DEFAULT_SETTINGS.dwellThreshold,
  };

  await chrome.storage.local.set({ settings });
  showStatus('Settings saved successfully!', 'success');
}

/**
 * Clear all resonance data
 */
async function clearAllData() {
  if (!confirm('Are you sure you want to clear all resonance history? This cannot be undone.')) {
    return;
  }

  await chrome.storage.local.remove([
    'resonanceHistory',
    'latestResonance',
  ]);

  showStatus('All data cleared successfully!', 'success');
}

/**
 * Reset user ID
 */
async function resetUserId() {
  if (!confirm('Are you sure you want to reset your User ID? You will no longer be matched with your previous resonance patterns.')) {
    return;
  }

  // Generate new UUID
  const newUserId = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });

  await chrome.storage.local.set({ userId: newUserId });
  elements.userIdDisplay.textContent = newUserId;

  showStatus('User ID has been reset!', 'success');
}

/**
 * Initialize options page
 */
function init() {
  // Load current settings
  loadSettings();

  // Event listeners
  elements.saveBtn.addEventListener('click', saveSettings);
  elements.clearDataBtn.addEventListener('click', clearAllData);
  elements.resetIdBtn.addEventListener('click', resetUserId);
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', init);
