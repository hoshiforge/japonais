(function () {
  "use strict";
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () {});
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
