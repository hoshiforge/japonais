(function () {
  "use strict";
  var root = document.querySelector("[data-kanji-quiz]");
  if (!root) return;
  var elQ = root.querySelector(".q-char"), elA = root.querySelector(".q-answers"),
      elF = root.querySelector(".q-feedback"), elS = root.querySelector(".q-score");
  var data = [], cur = null, good = 0, total = 0, streak = 0, locked = false, key = root.dataset.key || "hf-kanji";
  var stats = {};
  try { stats = JSON.parse(localStorage.getItem(key) || "{}"); } catch (e) { stats = {}; }
  function save() { try { localStorage.setItem(key, JSON.stringify(stats)); } catch (e) {} }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function mode() { return root.querySelector("input[name=kmode]:checked").value; }
  function weight(it) { var s = stats[it.k] || [0, 0]; return 1 + 3 * s[1] / (s[0] + s[1] + 1) + (s[0] + s[1] === 0 ? 1 : 0); }
  function pick() {
    var tot = 0, ws = data.map(function (it) { var w = weight(it); if (cur && it.k === cur.k) w = 0; tot += w; return w; });
    var r = Math.random() * tot;
    for (var i = 0; i < data.length; i++) { r -= ws[i]; if (r <= 0) return data[i]; }
    return data[0];
  }
  function label(it, m) {
    if (m === "k2fr") return it.fr.join(", ");
    if (m === "fr2k") return it.k;
    return it.r + " (" + it.rr + ")";
  }
  function score() { elS.textContent = total ? good + " / " + total + " bonnes réponses · série : " + streak : ""; }
  function next() {
    locked = false; cur = pick(); var m = mode();
    elF.textContent = ""; elF.className = "q-feedback";
    elQ.textContent = m === "fr2k" ? cur.fr.join(", ") : cur.k;
    elQ.classList.toggle("small-text", m === "fr2k");
    var opts = [cur];
    while (opts.length < 4) { var o = data[Math.floor(Math.random() * data.length)]; if (opts.indexOf(o) < 0 && label(o, m) !== label(cur, m)) opts.push(o); }
    elA.innerHTML = "";
    shuffle(opts).forEach(function (o) {
      var b = document.createElement("button"); b.type = "button"; b.textContent = label(o, m);
      if (m === "fr2k") b.classList.add("jpbtn");
      b.onclick = function () { answer(o, b); }; elA.appendChild(b);
    });
  }
  function answer(o, btn) {
    if (locked) return; locked = true;
    var ok = o === cur, m = mode();
    var s = stats[cur.k] || [0, 0]; s[ok ? 0 : 1]++; stats[cur.k] = s; save();
    total++; if (ok) { good++; streak++; } else streak = 0;
    elF.innerHTML = "";
    var t = document.createTextNode((ok ? "Correct : " : "Raté : ") + cur.k + " = " + cur.fr.join(", ") + " · " + cur.r + " (" + cur.rr + ") · ");
    var a = document.createElement("a"); a.href = "/kanji/" + cur.k + "/"; a.textContent = "fiche";
    elF.appendChild(t); elF.appendChild(a);
    elF.className = "q-feedback " + (ok ? "ok" : "ko");
    elA.querySelectorAll("button").forEach(function (b) { if (b.textContent === label(cur, m)) b.classList.add("ok"); });
    if (!ok) btn.classList.add("ko");
    score(); setTimeout(next, ok ? 900 : 2200);
  }
  root.querySelectorAll("input[name=kmode]").forEach(function (i) { i.addEventListener("change", next); });
  document.addEventListener("keydown", function (e) {
    if (!/^[1-4]$/.test(e.key)) return;
    var b = elA.querySelectorAll("button")[+e.key - 1]; if (b) b.click();
  });
  fetch(root.dataset.src).then(function (r) { return r.json(); }).then(function (d) { data = d; next(); score(); })
    .catch(function () { elQ.textContent = "Erreur de chargement, rechargez la page."; });
})();
