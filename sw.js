/* Çevrimdışı çalışma. Sürüm değişince eski önbellek silinir. */
const V = 'ing-v5.4';
/* Yazı tipleri Google'dan geliyor. Same-origin şartı bunları önbelleğe almıyordu,
   uçak modunda sayfa sistem fontuna düşüyordu. Bu iki kaynak da önbelleklenir. */
const FONT_HOSTS = /^https:\/\/fonts\.(googleapis|gstatic)\.com$/;
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== V).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const origin = new URL(e.request.url).origin;
  const isFont = FONT_HOSTS.test(origin);

  // Yazı tipleri değişmez: varsa önbellekten ver, yoksa indir ve sakla.
  if (isFont) {
    e.respondWith(
      caches.match(e.request).then(hit => hit || fetch(e.request).then(r => {
        if (r.ok || r.type === 'opaque') {
          const copy = r.clone();
          e.waitUntil(caches.open(V).then(c => c.put(e.request, copy)));
        }
        return r;
      }).catch(() => new Response('', { status: 504 })))
    );
    return;
  }

  if (origin !== location.origin) return;

  /* Ağ önce, ama ağa mahkûm değil: 3 sn'de cevap gelmezse (çekmeyen metro bağlantısı) ya da sunucu
     hata döndürürse önbellekteki sürüm açılır. İnen yeni sürüm yine arkada önbelleğe yazılır. */
  const sayfa = e.request.mode === 'navigate' && /\/(index\.html)?$/.test(new URL(e.request.url).pathname);
  const ag = fetch(e.request).then(r => {
    if (r.ok) { const kopya = r.clone(); e.waitUntil(caches.open(V).then(c => c.put(sayfa ? './index.html' : e.request, kopya))); }
    return r;
  });
  e.waitUntil(ag.catch(() => {}));
  const yedek = () => caches.match(sayfa ? './index.html' : e.request);
  e.respondWith((async () => {
    let r = null;
    try { r = await Promise.race([ag, new Promise(ok => setTimeout(ok, 3000, null))]); } catch (_) {}
    if (r && r.ok) return r;
    return (await yedek()) || r || ag;
  })());
});
