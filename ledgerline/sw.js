/* Ledgerline service worker: makes the app installable and usable offline.
   Network first (so updates show up right away), cached copy when offline. Only this site's own files are cached;
   your financial data lives in the browser's local storage, never in this cache, and AI requests are never touched. */
const CACHE = 'll-v10';
const SHELL = ['./', 'index.html', 'style.css?v=10', 'core.js?v=10', 'data.js?v=10', 'biz.js?v=10', 'personal.js?v=10', 'personalx.js?v=10', 'spendx.js?v=10', 'invest.js?v=10', 'credit.js?v=10', 'planx.js?v=10', 'ai.js?v=10', 'claude.js?v=10', 'lab.js?v=10', 'trades.js?v=10', 'bizx.js?v=10', 'checkup.js?v=10', 'app.js?v=10', 'manifest.webmanifest', 'img/icon-192.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).catch(() => {})); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || !u.pathname.includes('/ledgerline/')) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(ca => ca.put(e.request, c)); } return r; })
    .catch(() => caches.match(e.request).then(m => m || caches.match('./'))));
});
