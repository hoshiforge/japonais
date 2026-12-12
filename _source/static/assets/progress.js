(function () {
  "use strict";
  // Marque les kanji maîtrisés (3 bonnes réponses d'affilée) sur les pages de liste
  document.querySelectorAll("[data-progress-key]").forEach(function (grid) {
    var stats = {};
    try { stats = JSON.parse(localStorage.getItem(grid.dataset.progressKey) || "{}"); } catch (e) { return; }
    var cells = grid.querySelectorAll("[data-k]"), n = 0;
    cells.forEach(function (c) {
      var s = stats[c.dataset.k];
      if (s && s[2] >= 3) { c.classList.add("ok"); n++; }
    });
    var out = document.querySelector("[data-progress-out]");
    if (out && n) out.textContent = "· " + n + " maîtrisés";
  });
})();
