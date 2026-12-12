(function () {
  "use strict";
  function status(txt, ok) {
    var el = document.getElementById("offline-status");
    if (!el) return;
    el.textContent = txt;
    el.className = "offline-status" + (ok ? " ok" : "");
  }
  if (!("serviceWorker" in navigator)) {
    status("Mode hors connexion non pris en charge par ce navigateur.");
  } else {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").then(function () {
        return navigator.serviceWorker.ready;
      }).then(function (reg) {
        var tries = 0;
        navigator.serviceWorker.addEventListener("message", function (e) {
          var d = e.data || {};
          if (d.type !== "status") return;
          if (d.cached >= d.total) status("✓ Disponible hors connexion", true);
          else status("Préparation du mode hors connexion… (" + d.cached + "/" + d.total + ")");
          if (d.cached < d.total && tries < 40) setTimeout(ask, 1500);
        });
        function ask() { tries++; if (reg.active) reg.active.postMessage("status"); }
        status("Préparation du mode hors connexion…");
        ask();
      }).catch(function (err) {
        status("Mode hors connexion indisponible : " + (err && err.message ? err.message : err));
      });
    });
  }
  var standalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
  var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var deferred = null;
  function show(sel, on) { document.querySelectorAll(sel).forEach(function (el) { el.hidden = !on; }); }

  if (standalone) {
    show("[data-install-section]", false);
    return;
  }
  if (ios) show("[data-ios-hint]", true);

  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    deferred = e;
    show("[data-install]", true);
    show("[data-install-fallback]", false);
  });
  document.querySelectorAll("[data-install]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice.finally(function () { deferred = null; show("[data-install]", false); });
    });
  });
  window.addEventListener("appinstalled", function () { show("[data-install]", false); });
})();
