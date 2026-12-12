/* Service worker Hoshiforge Japonais — généré, ne pas modifier à la main */
const CACHE = "hf-ccbc628fbc";
const PRECACHE = ["/hiragana/", "/katakana/", "/kanji/n5/", "/kanji/%E4%B8%80/", "/kanji/%E4%BA%BA/", "/kanji/%E5%8D%81/", "/kanji/%E4%BA%8C/", "/kanji/%E4%B9%9D/", "/kanji/%E5%85%A5/", "/kanji/%E5%85%AB/", "/kanji/%E4%B8%83/", "/kanji/%E5%A4%A7/", "/kanji/%E4%B8%89/", "/kanji/%E4%B8%8A/", "/kanji/%E5%AD%90/", "/kanji/%E4%B8%8B/", "/kanji/%E5%B0%8F/", "/kanji/%E5%B1%B1/", "/kanji/%E5%A5%B3/", "/kanji/%E5%B7%9D/", "/kanji/%E5%8D%83/", "/kanji/%E5%9C%9F/", "/kanji/%E4%B8%87/", "/kanji/%E6%97%A5/", "/kanji/%E4%B8%AD/", "/kanji/%E6%9C%88/", "/kanji/%E4%BA%94/", "/kanji/%E4%BB%8A/", "/kanji/%E5%86%86/", "/kanji/%E5%85%AD/", "/kanji/%E5%8D%88/", "/kanji/%E6%B0%B4/", "/kanji/%E6%9C%A8/", "/kanji/%E5%A4%A9/", "/kanji/%E7%81%AB/", "/kanji/%E5%8F%8B/", "/kanji/%E7%88%B6/", "/kanji/%E6%9C%AC/", "/kanji/%E5%87%BA/", "/kanji/%E7%94%9F/", "/kanji/%E5%9B%9B/", "/kanji/%E5%A4%96/", "/kanji/%E5%8C%97/", "/kanji/%E5%8D%8A/", "/kanji/%E7%99%BD/", "/kanji/%E6%AF%8D/", "/kanji/%E5%8F%B3/", "/kanji/%E5%B7%A6/", "/kanji/%E5%B9%B4/", "/kanji/%E8%A1%8C/", "/kanji/%E6%B0%97/", "/kanji/%E7%99%BE/", "/kanji/%E5%85%88/", "/kanji/%E5%90%8D/", "/kanji/%E8%A5%BF/", "/kanji/%E6%AF%8E/", "/kanji/%E4%BC%91/", "/kanji/%E8%A6%8B/", "/kanji/%E6%9D%A5/", "/kanji/%E7%94%B7/", "/kanji/%E8%BB%8A/", "/kanji/%E4%BD%95/", "/kanji/%E5%9B%BD/", "/kanji/%E9%95%B7/", "/kanji/%E6%9D%B1/", "/kanji/%E9%87%91/", "/kanji/%E5%AD%A6/", "/kanji/%E9%9B%A8/", "/kanji/%E5%BE%8C/", "/kanji/%E5%89%8D/", "/kanji/%E9%A3%9F/", "/kanji/%E5%8D%97/", "/kanji/%E6%99%82/", "/kanji/%E9%AB%98/", "/kanji/%E6%9B%B8/", "/kanji/%E6%A0%A1/", "/kanji/%E9%96%93/", "/kanji/%E8%A9%B1/", "/kanji/%E9%9B%BB/", "/kanji/%E8%AA%9E/", "/kanji/%E8%81%9E/", "/kanji/%E8%AA%AD/", "/quiz/kanji-n5/", "/", "/a-propos/", "/mentions-legales/", "/assets/style.css", "/assets/app.js", "/assets/kana.js", "/assets/kanji-quiz.js", "/assets/strokes.js", "/assets/n5.json", "/favicon.svg", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest"];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => Promise.all(PRECACHE.map((u) => c.add(new Request(u, { cache: "reload" })).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("hf-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (e) => {
  if (e.data !== "status" || !e.source) return;
  caches.open(CACHE).then((c) => c.keys()).then((keys) => {
    const have = new Set(keys.map((r) => new URL(r.url).pathname));
    const cached = PRECACHE.filter((u) => have.has(u)).length;
    e.source.postMessage({ type: "status", cached, total: PRECACHE.length, version: CACHE });
  });
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Pages : réseau d'abord (contenu à jour), cache si hors connexion
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((res) => {
          if (res.ok && !res.redirected) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req, { ignoreSearch: true }).then((r) => r || caches.match("/")))
    );
    return;
  }

  // Fichiers (CSS, JS, données, icônes) : cache d'abord, mis à jour en arrière-plan
  e.respondWith(
    caches.match(req).then((cached) => {
      const net = fetch(req)
        .then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || net;
    })
  );
});
