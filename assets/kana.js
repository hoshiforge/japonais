(function () {
  "use strict";
  var SETS = {
    base: "あa いi うu えe おo かka きki くku けke こko さsa しshi すsu せse そso たta ちchi つtsu てte とto なna にni ぬnu ねne のno はha ひhi ふfu へhe ほho まma みmi むmu めme もmo やya ゆyu よyo らra りri るru れre ろro わwa をwo んn",
    daku: "がga ぎgi ぐgu げge ごgo ざza じji ずzu ぜze ぞzo だda ぢji づzu でde どdo ばba びbi ぶbu べbe ぼbo ぱpa ぴpi ぷpu ぺpe ぽpo",
    yoon: "きゃkya きゅkyu きょkyo しゃsha しゅshu しょsho ちゃcha ちゅchu ちょcho にゃnya にゅnyu にょnyo ひゃhya ひゅhyu ひょhyo みゃmya みゅmyu みょmyo りゃrya りゅryu りょryo ぎゃgya ぎゅgyu ぎょgyo じゃja じゅju じょjo びゃbya びゅbyu びょbyo ぴゃpya ぴゅpyu ぴょpyo"
  };
  // réponses acceptées en plus du Hepburn
  var ALT = { shi: ["si"], chi: ["ti"], tsu: ["tu"], fu: ["hu"], ji: ["zi", "di"], zu: ["du"], wo: ["o"], sha: ["sya"], shu: ["syu"], sho: ["syo"], cha: ["tya", "cya"], chu: ["tyu", "cyu"], cho: ["tyo", "cyo"], ja: ["zya", "jya"], ju: ["zyu", "jyu"], jo: ["zyo", "jyo"], n: ["nn"] };

  function parse(s, kata) {
    return s.split(" ").map(function (t) {
      var m = t.match(/^([^a-z]+)([a-z]+)$/);
      var ch = m[1];
      if (kata) ch = ch.replace(/[ぁ-ゖ]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) + 0x60); });
      return { c: ch, r: m[2] };
    });
  }
  function store(key, val) {
    try { if (val === undefined) return JSON.parse(localStorage.getItem(key) || "{}"); localStorage.setItem(key, JSON.stringify(val)); } catch (e) { return {}; }
  }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  document.querySelectorAll("[data-kana-quiz]").forEach(function (root) {
    var kata = root.dataset.script === "katakana";
    var key = "hf-kana-" + root.dataset.script;
    var stats = store(key) || {};
    var elQ = root.querySelector(".q-char"), elA = root.querySelector(".q-answers"),
        elF = root.querySelector(".q-feedback"), elS = root.querySelector(".q-score"),
        form = root.querySelector(".q-type"), input = form.querySelector("input"),
        elBar = root.querySelector(".q-progress i"), elProg = root.querySelector(".q-progress-txt");
    var pool = [], cur = null, good = 0, total = 0, streak = 0, locked = false;

    function mode() { var r = root.querySelector('input[type=radio]:checked'); return r ? r.value : "choice"; }
    function build() {
      pool = [];
      root.querySelectorAll(".quiz-opts input[type=checkbox]").forEach(function (cb) { if (cb.checked) pool = pool.concat(parse(SETS[cb.value], kata)); });
      if (!pool.length) { root.querySelector('input[value=base]').checked = true; pool = parse(SETS.base, kata); }
    }
    function weight(it) { var s = stats[it.c] || [0, 0, 0]; return 1 + 3 * s[1] / (s[0] + s[1] + 1) + (s[0] + s[1] === 0 ? 1 : 0); }
    function pick() {
      var tot = 0, ws = pool.map(function (it) { var w = weight(it); if (cur && it.c === cur.c) w = 0; tot += w; return w; });
      var r = Math.random() * tot;
      for (var i = 0; i < pool.length; i++) { r -= ws[i]; if (r <= 0) return pool[i]; }
      return pool[0];
    }
    function progress() {
      var n = pool.filter(function (it) { var s = stats[it.c]; return s && s[2] >= 3; }).length;
      elBar.style.width = (pool.length ? 100 * n / pool.length : 0) + "%";
      elProg.textContent = n + " / " + pool.length + " maîtrisés";
    }
    function score() { elS.textContent = total ? good + " / " + total + " bonnes réponses · série : " + streak : ""; }
    function next() {
      locked = false; cur = pick(); elQ.textContent = cur.c; elF.textContent = ""; elF.className = "q-feedback";
      if (mode() === "type") {
        elA.hidden = true; form.hidden = false; input.value = ""; input.focus({ preventScroll: true });
      } else {
        form.hidden = true; elA.hidden = false; elA.innerHTML = "";
        var opts = [cur.r], tries = 0;
        while (opts.length < 4 && tries++ < 200) { var o = pool[Math.floor(Math.random() * pool.length)].r; if (opts.indexOf(o) < 0) opts.push(o); }
        shuffle(opts).forEach(function (o) {
          var b = document.createElement("button"); b.type = "button"; b.textContent = o;
          b.onclick = function () { answer(o, b); }; elA.appendChild(b);
        });
      }
    }
    function answer(val, btn) {
      if (locked) return; locked = true;
      val = (val || "").trim().toLowerCase();
      var ok = val === cur.r || (ALT[cur.r] || []).indexOf(val) >= 0;
      var s = stats[cur.c] || [0, 0, 0]; s[ok ? 0 : 1]++; s[2] = ok ? (s[2] || 0) + 1 : 0; stats[cur.c] = s; store(key, stats);
      total++; if (ok) { good++; streak++; } else streak = 0;
      elF.textContent = ok ? "Correct : " + cur.c + " = " + cur.r : "Raté : " + cur.c + " se lit « " + cur.r + " »";
      elF.className = "q-feedback " + (ok ? "ok" : "ko");
      elA.querySelectorAll("button").forEach(function (b) { if (b.textContent === cur.r) b.classList.add("ok"); });
      if (btn && !ok) btn.classList.add("ko");
      score(); progress(); setTimeout(next, ok ? 700 : 1600);
    }
    form.addEventListener("submit", function (e) { e.preventDefault(); answer(input.value); });
    root.querySelectorAll(".quiz-opts input").forEach(function (i) { i.addEventListener("change", function () { build(); progress(); next(); }); });
    document.addEventListener("keydown", function (e) {
      if (mode() !== "choice" || !/^[1-4]$/.test(e.key)) return;
      var b = elA.querySelectorAll("button")[+e.key - 1]; if (b) b.click();
    });
    build(); progress(); next(); score();
  });
})();
