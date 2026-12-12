(function () {
  "use strict";
  var root = document.querySelector("[data-kanji-quiz]");
  if (!root) return;
  var MASTER = 3; // bonnes réponses d'affilée pour « maîtrisé »
  var elQ = root.querySelector(".q-char"), elA = root.querySelector(".q-answers"),
      elF = root.querySelector(".q-feedback"), elS = root.querySelector(".q-score"),
      elSerie = root.querySelector("select[name=serie]"),
      elBar = root.querySelector(".q-progress i"), elProg = root.querySelector(".q-progress-txt");
  var data = [], pool = [], cur = null, good = 0, total = 0, streak = 0, locked = false, key = root.dataset.key || "hf-kanji";
  var stats = {};
  try { stats = JSON.parse(localStorage.getItem(key) || "{}"); } catch (e) { stats = {}; }
  function save() { try { localStorage.setItem(key, JSON.stringify(stats)); } catch (e) {} }
  function st(k) { var s = stats[k] || [0, 0, 0]; if (s.length < 3) s[2] = 0; return s; }
  function mastered(k) { return st(k)[2] >= MASTER; }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function mode() { return root.querySelector("input[name=kmode]:checked").value; }

  function progress() {
    var n = data.filter(function (it) { return mastered(it.k); }).length;
    elBar.style.width = (data.length ? 100 * n / data.length : 0) + "%";
    elProg.textContent = n + " / " + data.length + " maîtrisés";
  }
  function buildPool() {
    var v = elSerie.value;
    if (v === "all") pool = data.slice();
    else if (v === "rev") pool = data.filter(function (it) { return !mastered(it.k); });
    else { var i = +v; pool = data.slice(i * 10, i * 10 + 10); }
  }
  function weight(it) { var s = st(it.k); return 1 + 3 * s[1] / (s[0] + s[1] + 1) + (s[0] + s[1] === 0 ? 1 : 0) + (s[2] >= MASTER ? -0.7 : 0); }
  function pick() {
    var tot = 0, ws = pool.map(function (it) { var w = weight(it); if (cur && it.k === cur.k && pool.length > 1) w = 0; tot += w; return w; });
    var r = Math.random() * tot;
    for (var i = 0; i < pool.length; i++) { r -= ws[i]; if (r <= 0) return pool[i]; }
    return pool[0];
  }
  function label(it, m) {
    if (m === "k2fr") return it.fr.join(", ");
    if (m === "fr2k") return it.k;
    return it.r + " (" + it.rr + ")";
  }
  function score() { elS.textContent = total ? good + " / " + total + " · série " + streak : ""; }
  function next() {
    locked = false; elF.textContent = ""; elF.className = "q-feedback";
    if (!pool.length) {
      elQ.textContent = "✓"; elQ.classList.remove("small-text"); elA.innerHTML = "";
      elF.textContent = "Tout est maîtrisé dans cette sélection."; elF.className = "q-feedback ok";
      return;
    }
    cur = pick(); var m = mode();
    elQ.textContent = m === "fr2k" ? cur.fr.join(", ") : cur.k;
    elQ.classList.toggle("small-text", m === "fr2k");
    var opts = [cur], tries = 0;
    while (opts.length < 4 && tries++ < 500) {
      var o = data[Math.floor(Math.random() * data.length)];
      if (opts.indexOf(o) < 0 && label(o, m) !== label(cur, m)) opts.push(o);
    }
    elA.innerHTML = "";
    shuffle(opts).forEach(function (o) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = label(o, m);
      if (m === "fr2k") b.classList.add("jpbtn");
      b.onclick = function () { answer(o, b); }; elA.appendChild(b);
    });
  }
  function answer(o, btn) {
    if (locked || !cur) return; locked = true;
    var ok = o === cur, m = mode();
    var s = st(cur.k); s[ok ? 0 : 1]++; s[2] = ok ? s[2] + 1 : 0; stats[cur.k] = s; save();
    total++; if (ok) { good++; streak++; } else streak = 0;
    elF.innerHTML = "";
    elF.appendChild(document.createTextNode((ok ? "✓ " : "✗ ") + cur.k + " = " + cur.fr.join(", ") + " · " + cur.r + " (" + cur.rr + ") · "));
    var a = document.createElement("a"); a.href = "/kanji/" + cur.k + "/"; a.textContent = "fiche";
    elF.appendChild(a);
    elF.className = "q-feedback " + (ok ? "ok" : "ko");
    elA.querySelectorAll("button").forEach(function (b) { if (b.textContent === label(cur, m)) b.classList.add("ok"); });
    if (!ok) btn.classList.add("ko");
    score(); progress();
    if (elSerie.value === "rev" && mastered(cur.k)) buildPool();
    setTimeout(next, ok ? 900 : 2200);
  }
  root.querySelectorAll("input[name=kmode]").forEach(function (i) { i.addEventListener("change", next); });
  elSerie.addEventListener("change", function () { buildPool(); cur = null; next(); });
  document.addEventListener("keydown", function (e) {
    if (!/^[1-4]$/.test(e.key) || e.target.tagName === "SELECT") return;
    var b = elA.querySelectorAll("button")[+e.key - 1]; if (b) b.click();
  });
  fetch(root.dataset.src).then(function (r) { return r.json(); }).then(function (d) {
    data = d;
    for (var i = 0; i * 10 < d.length; i++) {
      var opt = document.createElement("option"); opt.value = i;
      opt.textContent = d.slice(i * 10, i * 10 + 10).map(function (x) { return x.k; }).join("");
      elSerie.appendChild(opt);
    }
    var p = new URLSearchParams(location.search).get("serie");
    if (p !== null && elSerie.querySelector('option[value="' + p + '"]')) elSerie.value = p;
    buildPool(); progress(); next(); score();
  }).catch(function () { elQ.textContent = "Erreur de chargement, rechargez la page."; });
})();
