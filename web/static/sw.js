/* Offline support: shell precache, cache-first assets, network-first pages. */
const V = 'itsf-__VERSION__', SHELL = __SHELL__;
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('itsf-') && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  const page = r.mode === 'navigate' || r.destination === 'document';
  e.respondWith(page
    ? fetch(r).then(x => { const y = x.clone(); caches.open(V).then(c => c.put(r, y)); return x; }).catch(() => caches.match(r, { ignoreSearch: true }).then(x => x || caches.match(new URL('index.html', self.registration.scope).href)))
    : caches.match(r).then(x => x || fetch(r).then(y => { if (y.ok) { const z = y.clone(); caches.open(V).then(c => c.put(r, z)); } return y; })));
});
self.addEventListener('message', async e => {
  if (!e.data || !e.data.precache) return;
  const c = await caches.open(V); let n = 0;
  for (const u of e.data.precache) { try { if (!(await c.match(u))) await c.add(u); n++; } catch (x) {} }
  (await self.clients.matchAll()).forEach(cl => cl.postMessage({ done: n }));
});
