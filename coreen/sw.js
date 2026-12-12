/* Service worker Hoshiforge Japonais — généré, ne pas modifier à la main */
const CACHE = "hk-f3be6c5129";
const PRECACHE = ["/hangul/", "/syllabes/", "/romanisation/", "/vocabulaire/salutations/", "/quiz/salutations/", "/vocabulaire/chiffres-sino/", "/quiz/chiffres-sino/", "/vocabulaire/chiffres-natifs/", "/quiz/chiffres-natifs/", "/vocabulaire/famille/", "/quiz/famille/", "/vocabulaire/nourriture/", "/quiz/nourriture/", "/vocabulaire/couleurs/", "/quiz/couleurs/", "/vocabulaire/temps/", "/quiz/temps/", "/vocabulaire/corps/", "/quiz/corps/", "/vocabulaire/verbes/", "/quiz/verbes/", "/vocabulaire/adjectifs/", "/quiz/adjectifs/", "/vocabulaire/lieux/", "/quiz/lieux/", "/vocabulaire/transports/", "/quiz/transports/", "/vocabulaire/kdrama-kpop/", "/quiz/kdrama-kpop/", "/vocabulaire/", "/quiz/", "/", "/mentions-legales/", "/a-propos/", "/assets/style.css", "/assets/app.js", "/assets/hroman.js", "/assets/hangul.js", "/assets/vocab-quiz.js", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest", "/assets/v-salutations.json", "/assets/v-chiffres-sino.json", "/assets/v-chiffres-natifs.json", "/assets/v-famille.json", "/assets/v-nourriture.json", "/assets/v-couleurs.json", "/assets/v-temps.json", "/assets/v-corps.json", "/assets/v-verbes.json", "/assets/v-adjectifs.json", "/assets/v-lieux.json", "/assets/v-transports.json", "/assets/v-kdrama-kpop.json"];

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
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("hk-") && k !== CACHE).map((k) => caches.delete(k))))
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
