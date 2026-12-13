/* sw.js (12/12/2026 v2) · la app abre aunque se caiga el internet.
   Páginas (la principal y las fichas): SIEMPRE la versión nueva de internet; la copia guardada solo si no hay internet.
   Archivos (json, js, css, imágenes): la versión nueva; si tarda más de 8 s, la copia guardada y se actualiza por detrás.
   No guarda nada de Google ni de otros sitios. */
const CACHE = 'cgo-' + self.registration.scope;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.cache === 'no-store') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  const nav = r.mode === 'navigate' || r.destination === 'iframe' || /\.html?$/i.test(u.pathname);
  if (!nav && !/\.(json|js|css|png|jpe?g|webp|svg)$/i.test(u.pathname)) return;
  const key = new Request(u.origin + u.pathname);
  e.respondWith(caches.open(CACHE).then(async c => {
    const red = (nav ? fetch(r.url, { cache: 'no-cache', credentials: 'same-origin' }) : fetch(r)).then(res => { if (res && res.ok && res.type === 'basic') c.put(key, res.clone()).catch(() => {}); return res; });
    if (nav) return red.catch(async () => (await c.match(key)) || Response.error());
    const guardada = await c.match(key);
    if (!guardada) return red;
    red.catch(() => {});
    const t = new Promise(ok => setTimeout(() => ok(guardada), 8000));
    return Promise.race([red.catch(() => guardada), t]);
  }));
});
