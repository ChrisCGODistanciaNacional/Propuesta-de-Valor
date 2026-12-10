/* sw.js (10/12/2026) · la app abre aunque se caiga el internet.
   Con internet: siempre la versión nueva (si tarda más de 3,5 s, muestra la copia guardada y la actualiza por detrás).
   Sin internet: la copia guardada, con las imágenes en su peso real. No guarda nada de Google ni de otros sitios. */
const CACHE = 'cgo-' + self.registration.scope;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.cache === 'no-store') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  const nav = r.mode === 'navigate';
  if (!nav && !/\.(json|js|css|png|jpe?g|webp|svg|html)$/i.test(u.pathname)) return;
  const key = new Request(u.origin + u.pathname);
  e.respondWith(caches.open(CACHE).then(async c => {
    const red = fetch(r).then(res => { if (res && res.ok && res.type === 'basic') c.put(key, res.clone()).catch(() => {}); return res; });
    const guardada = await c.match(key);
    if (!guardada) return red;
    red.catch(() => {});
    const t = new Promise(ok => setTimeout(() => ok(guardada), 3500));
    return Promise.race([red.catch(() => guardada), t]);
  }));
});
