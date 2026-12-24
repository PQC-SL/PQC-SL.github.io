// Network first, so players get updates; the cache is only for being offline.
const CACHE = 'latticequest-3';
const FILES = ['./', 'game.js', 'explorer.js', 'protocols.js', 'engine.js', 'pqc.js', 'art/chip.webp', 'art/floor-tall.webp', 'art/floor-wide.webp', 'art/gauge.webp', 'art/gem.webp', 'art/gemoff.webp', 'art/hero.webp', 'art/icon-192.png', 'art/icon-512.png', 'art/laptop.webp', 'art/letter-data.webp', 'art/letter-key.webp', 'art/letter-proof.webp', 'art/letter-setup.webp', 'art/magpie.webp', 'art/mole.webp', 'art/phone.webp', 'art/room-assay.webp', 'art/room-lattice.webp', 'art/room-magpie.webp', 'art/room-migration.webp', 'art/room-noise.webp', 'art/room-signing.webp', 'art/router.webp', 'art/salt.webp', 'art/seal.webp', 'art/server.webp', 'art/stack.webp', 'manifest.webmanifest', 'fonts/bowlby-one.woff2', 'fonts/work-sans.woff2'];
self.addEventListener('install', (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then((r) => {
    if (r.ok) { const copy = r.clone(); e.waitUntil(caches.open(CACHE).then((c) => c.put(e.request, copy))); }
    return r;
  }).catch(() => caches.open(CACHE).then((c) => c.match(e.request, { ignoreSearch: true })).then((r) => r || Response.error())));
});
