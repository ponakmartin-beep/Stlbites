// STL Bites offline support. VERSION changes automatically with every build.
const VERSION = "stl-bites-b3e9a68a04";
const TILES = "stl-map-tiles-v1", TILE_MAX = 1500;
const SHELL = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png", "favicon-32.png",
  "https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.js", "https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.css"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => Promise.allSettled(SHELL.map(u => c.add(u)))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION && k !== TILES).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // The page itself: try the network first so updates show up, fall back to the saved copy offline.
  if (req.mode === "navigate") {
    e.respondWith(fetch(req, { cache: "no-cache" }).then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put("index.html", copy)); return r; })
      .catch(() => caches.match("index.html").then(r => r || caches.match("./"))));
    return;
  }
  // App files and the map library: use the saved copy, refresh it in the background.
  if (url.origin === location.origin || url.host === "cdn.jsdelivr.net") {
    e.respondWith(caches.match(req).then(hit => {
      const net = fetch(req).then(r => { if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); } return r; }).catch(() => hit);
      return hit || net;
    }));
  }
  // Map tiles, map style, fonts and icons: saved after the first look, so the map opens fast next time.
  if (url.host === "tiles.openfreemap.org") {
    const tile = /\.(pbf|mvt)$/.test(url.pathname) || /\/planet\/\d/.test(url.pathname);
    e.respondWith(caches.open(TILES).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(r => { if (r.ok) { c.put(req, r.clone()); trim(c); } return r; }).catch(() => hit);
      return tile ? (hit || net) : (hit ? (net.catch(() => {}), hit) : net);
    })));
  }
});

let trimming = false;
function trim(c) {
  if (trimming) return; trimming = true;
  c.keys().then(k => Promise.all(k.slice(0, Math.max(0, k.length - TILE_MAX)).map(x => c.delete(x)))).finally(() => { trimming = false; });
}
