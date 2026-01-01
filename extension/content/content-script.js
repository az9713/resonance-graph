/**
 * Resonance Graph - Content Script
 *
 * Runs in the context of web pages to extract readable content.
 * Communicates with service worker via chrome.runtime messaging.
 */

// Configuration
const CONFIG = {
  MAX_TEXT_LENGTH: 15000,  // Max characters to extract
  MIN_TEXT_LENGTH: 100,    // Minimum useful content
};

/**
 * Elements to exclude from content extraction
 */
const EXCLUDED_SELECTORS = [
  'script',
  'style',
  'noscript',
  'iframe',
  'nav',
  'header',
  'footer',
  'aside',
  '.nav',
  '.navigation',
  '.menu',
  '.sidebar',
  '.advertisement',
  '.ad',
  '.ads',
  '.social-share',
  '.comments',
  '.comment',
  '.related-posts',
  '.recommended',
  '#comments',
  '[role="navigation"]',
  '[role="banner"]',
  '[role="complementary"]',
  '[aria-hidden="true"]',
];

/**
 * Priority selectors for finding main content
 */
const CONTENT_SELECTORS = [
  'article',
  '[role="main"]',
  'main',
  '.post-content',
  '.article-content',
  '.entry-content',
  '.content',
  '.post',
  '.article',
  '#content',
  '#main-content',
  '.markdown-body',  // GitHub
  '.notion-page-content',  // Notion
];

/**
 * Extract text from an element, excluding noise
 */
function extractTextFromElement(element) {
  // Clone to avoid modifying the page
  const clone = element.cloneNode(true);

  // Remove excluded elements
  EXCLUDED_SELECTORS.forEach(selector => {
    clone.querySelectorAll(selector).forEach(el => el.remove());
  });

  // Get text content
  let text = clone.innerText || clone.textContent || '';

  // Clean up whitespace
  text = text
    .replace(/\s+/g, ' ')  // Collapse whitespace
    .replace(/\n\s*\n/g, '\n\n')  // Normalize paragraph breaks
    .trim();

  return text;
}

/**
 * Find the main content container
 */
function findMainContent() {
  // Try priority selectors first
  for (const selector of CONTENT_SELECTORS) {
    const element = document.querySelector(selector);
    if (element) {
      const text = extractTextFromElement(element);
      if (text.length >= CONFIG.MIN_TEXT_LENGTH) {
        return { element, text };
      }
    }
  }

  // Fall back to body
  return {
    element: document.body,
    text: extractTextFromElement(document.body),
  };
}

/**
 * Extract page metadata
 */
function extractMetadata() {
  const metadata = {
    title: document.title || '',
    description: '',
    author: '',
    publishedDate: '',
    keywords: [],
  };

  // Meta description
  const metaDesc = document.querySelector('meta[name="description"]');
  if (metaDesc) {
    metadata.description = metaDesc.getAttribute('content') || '';
  }

  // Open Graph description as fallback
  const ogDesc = document.querySelector('meta[property="og:description"]');
  if (!metadata.description && ogDesc) {
    metadata.description = ogDesc.getAttribute('content') || '';
  }

  // Author
  const authorMeta = document.querySelector('meta[name="author"]');
  if (authorMeta) {
    metadata.author = authorMeta.getAttribute('content') || '';
  }

  // Published date
  const dateMeta = document.querySelector('meta[property="article:published_time"]');
  if (dateMeta) {
    metadata.publishedDate = dateMeta.getAttribute('content') || '';
  }

  // Keywords
  const keywordsMeta = document.querySelector('meta[name="keywords"]');
  if (keywordsMeta) {
    const keywordsContent = keywordsMeta.getAttribute('content') || '';
    metadata.keywords = keywordsContent.split(',').map(k => k.trim()).filter(k => k);
  }

  return metadata;
}

/**
 * Get full page content for the service worker
 */
function getPageContent() {
  try {
    const { text } = findMainContent();
    const metadata = extractMetadata();

    // Truncate if too long
    const truncatedText = text.length > CONFIG.MAX_TEXT_LENGTH
      ? text.substring(0, CONFIG.MAX_TEXT_LENGTH) + '...'
      : text;

    return {
      success: true,
      url: window.location.href,
      title: metadata.title,
      text: truncatedText,
      textLength: text.length,
      truncated: text.length > CONFIG.MAX_TEXT_LENGTH,
      metadata: metadata,
    };
  } catch (error) {
    console.error('[Resonance] Error extracting content:', error);
    return {
      success: false,
      error: error.message,
      url: window.location.href,
      title: document.title,
      text: '',
    };
  }
}

/**
 * Check if the page is likely to have meaningful content
 */
function isContentPage() {
  // Skip obvious non-content pages
  const url = window.location.href.toLowerCase();
  const skipPatterns = [
    /\/search\?/,
    /\/login/,
    /\/signin/,
    /\/signup/,
    /\/register/,
    /\/cart/,
    /\/checkout/,
    /\/account/,
    /\/settings/,
    /\/preferences/,
  ];

  if (skipPatterns.some(pattern => pattern.test(url))) {
    return false;
  }

  // Check if there's enough content
  const { text } = findMainContent();
  return text.length >= CONFIG.MIN_TEXT_LENGTH;
}

// ----- Message Listener -----

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getContent') {
    const content = getPageContent();
    sendResponse(content);
    return true;
  }

  if (request.action === 'isContentPage') {
    sendResponse({ isContent: isContentPage() });
    return true;
  }

  if (request.action === 'ping') {
    sendResponse({ alive: true });
    return true;
  }
});

// Log that content script is loaded (for debugging)
console.log('[Resonance] Content script loaded on:', window.location.href);
