// Offline support: keep a copy of every page, but always try the network first so updates show up.
const CACHE = 'wnba-sim-v6';
const CORE = ['./', 'index.html', 'how-it-works.html', 'teams.html', 'players.html', 'data.html', 'history.html', 'city.html', 'resolution-board-2028.html',
  'protection-board-2028.html', 'protection-board-2029.html', 'protection-board-2030.html',
  'protection-board-2024.html', 'protection-board-2026.html', 'live.js?v=3', 'live-config.js?v=3',
  'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;   // live rooms and outside links go straight out
  e.respondWith(fetch(req, {cache: 'no-cache'}).then(res => {   // skip the browser's 10-minute copy so new versions show on the next open
    if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req, {ignoreSearch: true})));
});
