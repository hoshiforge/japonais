/* Service worker Hoshiforge Japonais — généré, ne pas modifier à la main */
const CACHE = "hf-a04d49c740";
const PRECACHE = ["/hiragana/", "/katakana/", "/kanji/", "/kanji/n5/", "/kanji/%E4%B8%80/", "/kanji/%E4%BA%BA/", "/kanji/%E5%8D%81/", "/kanji/%E4%BA%8C/", "/kanji/%E4%B9%9D/", "/kanji/%E5%85%A5/", "/kanji/%E5%85%AB/", "/kanji/%E4%B8%83/", "/kanji/%E5%A4%A7/", "/kanji/%E4%B8%89/", "/kanji/%E4%B8%8A/", "/kanji/%E5%AD%90/", "/kanji/%E4%B8%8B/", "/kanji/%E5%B0%8F/", "/kanji/%E5%B1%B1/", "/kanji/%E5%A5%B3/", "/kanji/%E5%B7%9D/", "/kanji/%E5%8D%83/", "/kanji/%E5%9C%9F/", "/kanji/%E4%B8%87/", "/kanji/%E6%97%A5/", "/kanji/%E4%B8%AD/", "/kanji/%E6%9C%88/", "/kanji/%E4%BA%94/", "/kanji/%E4%BB%8A/", "/kanji/%E5%86%86/", "/kanji/%E5%85%AD/", "/kanji/%E5%8D%88/", "/kanji/%E6%B0%B4/", "/kanji/%E6%9C%A8/", "/kanji/%E5%A4%A9/", "/kanji/%E7%81%AB/", "/kanji/%E5%8F%8B/", "/kanji/%E7%88%B6/", "/kanji/%E6%9C%AC/", "/kanji/%E5%87%BA/", "/kanji/%E7%94%9F/", "/kanji/%E5%9B%9B/", "/kanji/%E5%A4%96/", "/kanji/%E5%8C%97/", "/kanji/%E5%8D%8A/", "/kanji/%E7%99%BD/", "/kanji/%E6%AF%8D/", "/kanji/%E5%8F%B3/", "/kanji/%E5%B7%A6/", "/kanji/%E5%B9%B4/", "/kanji/%E8%A1%8C/", "/kanji/%E6%B0%97/", "/kanji/%E7%99%BE/", "/kanji/%E5%85%88/", "/kanji/%E5%90%8D/", "/kanji/%E8%A5%BF/", "/kanji/%E6%AF%8E/", "/kanji/%E4%BC%91/", "/kanji/%E8%A6%8B/", "/kanji/%E6%9D%A5/", "/kanji/%E7%94%B7/", "/kanji/%E8%BB%8A/", "/kanji/%E4%BD%95/", "/kanji/%E5%9B%BD/", "/kanji/%E9%95%B7/", "/kanji/%E6%9D%B1/", "/kanji/%E9%87%91/", "/kanji/%E5%AD%A6/", "/kanji/%E9%9B%A8/", "/kanji/%E5%BE%8C/", "/kanji/%E5%89%8D/", "/kanji/%E9%A3%9F/", "/kanji/%E5%8D%97/", "/kanji/%E6%99%82/", "/kanji/%E9%AB%98/", "/kanji/%E6%9B%B8/", "/kanji/%E6%A0%A1/", "/kanji/%E9%96%93/", "/kanji/%E8%A9%B1/", "/kanji/%E9%9B%BB/", "/kanji/%E8%AA%9E/", "/kanji/%E8%81%9E/", "/kanji/%E8%AA%AD/", "/kanji/n4/", "/kanji/%E5%8A%9B/", "/kanji/%E5%8F%A3/", "/kanji/%E5%B7%A5/", "/kanji/%E5%A4%95/", "/kanji/%E6%96%B9/", "/kanji/%E6%89%8B/", "/kanji/%E4%B8%8D/", "/kanji/%E5%85%AC/", "/kanji/%E5%BF%83/", "/kanji/%E6%96%87/", "/kanji/%E5%85%83/", "/kanji/%E5%B0%91/", "/kanji/%E6%AD%A2/", "/kanji/%E5%88%87/", "/kanji/%E7%89%9B/", "/kanji/%E7%8A%AC/", "/kanji/%E7%AB%8B/", "/kanji/%E4%BB%A3/", "/kanji/%E7%9B%AE/", "/kanji/%E7%94%B0/", "/kanji/%E4%B8%BB/", "/kanji/%E7%94%A8/", "/kanji/%E4%BB%A5/", "/kanji/%E4%B8%96/", "/kanji/%E6%AD%A3/", "/kanji/%E5%8F%B0/", "/kanji/%E5%BA%83/", "/kanji/%E4%BB%95/", "/kanji/%E5%8E%BB/", "/kanji/%E5%86%99/", "/kanji/%E5%8F%A4/", "/kanji/%E5%86%AC/", "/kanji/%E5%85%84/", "/kanji/%E4%BC%9A/", "/kanji/%E5%90%8C/", "/kanji/%E8%87%AA/", "/kanji/%E5%9C%B0/", "/kanji/%E5%A4%9A/", "/kanji/%E5%AE%89/", "/kanji/%E8%80%83/", "/kanji/%E6%AD%BB/", "/kanji/%E6%9C%89/", "/kanji/%E6%97%A9/", "/kanji/%E5%AD%97/", "/kanji/%E8%89%B2/", "/kanji/%E8%82%89/", "/kanji/%E7%A4%BE/", "/kanji/%E8%A8%80/", "/kanji/%E4%BD%93/", "/kanji/%E4%BD%9C/", "/kanji/%E8%BF%91/", "/kanji/%E5%A3%B2/", "/kanji/%E5%88%A5/", "/kanji/%E7%A7%81/", "/kanji/%E4%BD%8F/", "/kanji/%E7%94%BA/", "/kanji/%E8%B6%B3/", "/kanji/%E7%A9%B6/", "/kanji/%E5%8C%BB/", "/kanji/%E5%9B%B3/", "/kanji/%E8%8A%B1/", "/kanji/%E8%B5%A4/", "/kanji/%E8%B5%B0/", "/kanji/%E5%BC%9F/", "/kanji/%E4%BA%8B/", "/kanji/%E8%80%85/", "/kanji/%E6%98%8E/", "/kanji/%E4%BA%AC/", "/kanji/%E7%94%BB/", "/kanji/%E7%9F%A5/", "/kanji/%E7%89%A9/", "/kanji/%E4%BD%BF/", "/kanji/%E5%A7%8B/", "/kanji/%E7%A9%BA/", "/kanji/%E5%BA%97/", "/kanji/%E8%8B%B1/", "/kanji/%E5%91%B3/", "/kanji/%E5%A4%9C/", "/kanji/%E6%B3%A8/", "/kanji/%E6%AD%A9/", "/kanji/%E9%9D%92/", "/kanji/%E6%9C%8D/", "/kanji/%E5%A6%B9/", "/kanji/%E5%A7%89/", "/kanji/%E7%99%BA/", "/kanji/%E5%BA%A6/", "/kanji/%E6%8C%81/", "/kanji/%E6%80%9D/", "/kanji/%E7%95%8C/", "/kanji/%E9%87%8D/", "/kanji/%E6%B5%B7/", "/kanji/%E5%93%81/", "/kanji/%E8%A8%88/", "/kanji/%E5%BB%BA/", "/kanji/%E6%80%A5/", "/kanji/%E9%80%81/", "/kanji/%E7%A0%94/", "/kanji/%E5%BE%85/", "/kanji/%E6%98%A0/", "/kanji/%E9%9F%B3/", "/kanji/%E5%AE%A4/", "/kanji/%E9%A2%A8/", "/kanji/%E6%98%A5/", "/kanji/%E5%B1%8B/", "/kanji/%E7%A7%8B/", "/kanji/%E6%B4%8B/", "/kanji/%E6%98%BC/", "/kanji/%E8%8C%B6/", "/kanji/%E5%93%A1/", "/kanji/%E9%80%9A/", "/kanji/%E5%AE%B6/", "/kanji/%E9%99%A2/", "/kanji/%E7%89%B9/", "/kanji/%E7%9C%9F/", "/kanji/%E6%96%99/", "/kanji/%E8%B5%B7/", "/kanji/%E7%97%85/", "/kanji/%E5%B8%B0/", "/kanji/%E7%B4%99/", "/kanji/%E5%A4%8F/", "/kanji/%E6%97%85/", "/kanji/%E5%80%9F/", "/kanji/%E5%8B%89/", "/kanji/%E5%95%8F/", "/kanji/%E5%8B%95/", "/kanji/%E7%90%86/", "/kanji/%E5%BC%B7/", "/kanji/%E9%87%8E/", "/kanji/%E6%95%99/", "/kanji/%E7%B5%82/", "/kanji/%E8%BB%A2/", "/kanji/%E6%97%8F/", "/kanji/%E6%82%AA/", "/kanji/%E9%80%B1/", "/kanji/%E9%BB%92/", "/kanji/%E7%BF%92/", "/kanji/%E5%A0%82/", "/kanji/%E9%B3%A5/", "/kanji/%E9%AD%9A/", "/kanji/%E5%A0%B4/", "/kanji/%E9%96%8B/", "/kanji/%E9%81%93/", "/kanji/%E9%9B%86/", "/kanji/%E6%9C%9D/", "/kanji/%E9%81%8B/", "/kanji/%E7%9D%80/", "/kanji/%E7%AD%94/", "/kanji/%E8%B2%B7/", "/kanji/%E9%A3%B2/", "/kanji/%E8%B2%B8/", "/kanji/%E9%A3%AF/", "/kanji/%E6%A5%AD/", "/kanji/%E6%96%B0/", "/kanji/%E6%84%8F/", "/kanji/%E6%A5%BD/", "/kanji/%E8%A9%A6/", "/kanji/%E6%BC%A2/", "/kanji/%E9%8A%80/", "/kanji/%E6%AD%8C/", "/kanji/%E9%A7%85/", "/kanji/%E8%B3%AA/", "/kanji/%E8%A6%AA/", "/kanji/%E9%A4%A8/", "/kanji/%E9%A1%8C/", "/kanji/%E9%A8%93/", "/kanji/%E6%9B%9C/", "/quiz/", "/quiz/kanji-n5/", "/quiz/kanji-n4/", "/", "/mentions-legales/", "/a-propos/", "/assets/style.css", "/assets/app.js", "/assets/kana.js", "/assets/kanji-quiz.js", "/assets/strokes.js", "/assets/progress.js", "/favicon.svg", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest", "/assets/n5.json", "/assets/n4.json"];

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
