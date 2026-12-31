/* Lets space.html, and only that page, open without internet. The newest copy is used whenever there is a connection. The visitor's own files never pass here. */
const C='space-20',NEED=['space.html','assets/fonts.css','assets/back.js','assets/find.js','assets/letters.js','assets/bar.js','assets/space-doc.js','assets/meanings.js'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(NEED)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(L=>Promise.all(L.filter(k=>k.startsWith('space-')&&k!==C).map(k=>caches.delete(k)))).then(()=>clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(C).then(c=>c.put(u.pathname,k)))}return r}).catch(()=>caches.open(C).then(c=>c.match(u.pathname)).then(r=>r||Response.error())))});
