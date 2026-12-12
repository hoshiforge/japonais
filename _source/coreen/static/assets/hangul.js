(function () {
  "use strict";
  // Quiz de lecture du hangul : lettres et syllabes
  var SETS = {
    cons: [["ㄱ","g",["k"]],["ㄴ","n"],["ㄷ","d",["t"]],["ㄹ","r",["l"]],["ㅁ","m"],["ㅂ","b",["p"]],["ㅅ","s"],["ㅇ","ng",["-","muet"]],["ㅈ","j"],["ㅊ","ch"],["ㅋ","k"],["ㅌ","t"],["ㅍ","p"],["ㅎ","h"]],
    vow: [["ㅏ","a"],["ㅑ","ya"],["ㅓ","eo"],["ㅕ","yeo"],["ㅗ","o"],["ㅛ","yo"],["ㅜ","u"],["ㅠ","yu"],["ㅡ","eu"],["ㅣ","i"]],
    dbl: [["ㄲ","kk"],["ㄸ","tt"],["ㅃ","pp"],["ㅆ","ss"],["ㅉ","jj"]],
    cvow: [["ㅐ","ae"],["ㅒ","yae"],["ㅔ","e"],["ㅖ","ye"],["ㅘ","wa"],["ㅙ","wae"],["ㅚ","oe"],["ㅝ","wo"],["ㅞ","we"],["ㅟ","wi"],["ㅢ","ui"]]
  };
  var BASIC_INI = [0, 2, 3, 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18];
  var BASIC_MED = [0, 2, 4, 6, 8, 12, 13, 17, 18, 20, 1, 5];
  var FINS = [0, 0, 0, 1, 4, 8, 16, 17, 21];
  function store(key, val) {
    try { if (val === undefined) return JSON.parse(localStorage.getItem(key) || "{}"); localStorage.setItem(key, JSON.stringify(val)); } catch (e) { return {}; }
  }
  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function rnd(a) { return a[Math.floor(Math.random() * a.length)]; }

  document.querySelectorAll("[data-hangul-quiz]").forEach(function (root) {
    var key = "hf-hangul";
    var stats = store(key) || {};
    var elQ = root.querySelector(".q-char"), elA = root.querySelector(".q-answers"),
        elF = root.querySelector(".q-feedback"), elS = root.querySelector(".q-score"),
        form = root.querySelector(".q-type"), input = form.querySelector("input"),
        elBar = root.querySelector(".q-progress i"), elProg = root.querySelector(".q-progress-txt");
    var pool = [], cur = null, good = 0, total = 0, streak = 0, locked = false, syll = false;
    var defaults = (root.dataset.sets || "cons,vow").split(",");
    root.querySelectorAll(".quiz-opts input[type=checkbox]").forEach(function (cb) { cb.checked = defaults.indexOf(cb.value) >= 0; });

    function mode() { var r = root.querySelector("input[type=radio]:checked"); return r ? r.value : "choice"; }
    function build() {
      pool = []; syll = false;
      root.querySelectorAll(".quiz-opts input[type=checkbox]").forEach(function (cb) {
        if (!cb.checked) return;
        if (cb.value === "syl") { syll = true; return; }
        SETS[cb.value].forEach(function (x) { pool.push({ c: x[0], r: x[1], alt: x[2] || [] }); });
      });
      if (!pool.length && !syll) { syll = false; root.querySelector("input[value=cons]").checked = true; build(); }
    }
    function makeSyl() {
      var c = HRoman.compose(rnd(BASIC_INI), rnd(BASIC_MED), rnd(FINS));
      return { c: c, r: HRoman.romanize(c), alt: [], syl: true };
    }
    function weight(it) { var s = stats[it.c] || [0, 0, 0]; return 1 + 3 * s[1] / (s[0] + s[1] + 1) + (s[0] + s[1] === 0 ? 1 : 0); }
    function pick() {
      if (syll && (!pool.length || Math.random() < 0.5)) return makeSyl();
      var tot = 0, ws = pool.map(function (it) { var w = weight(it); if (cur && it.c === cur.c) w = 0; tot += w; return w; });
      var r = Math.random() * tot;
      for (var i = 0; i < pool.length; i++) { r -= ws[i]; if (r <= 0) return pool[i]; }
      return pool[0];
    }
    function progress() {
      if (!pool.length) { elBar.style.width = "0"; elProg.textContent = ""; return; }
      var n = pool.filter(function (it) { var s = stats[it.c]; return s && s[2] >= 3; }).length;
      elBar.style.width = (100 * n / pool.length) + "%";
      elProg.textContent = n + " / " + pool.length + " maîtrisées";
    }
    function score() { elS.textContent = total ? good + " / " + total + " · série " + streak : ""; }
    function distractors() {
      var opts = [cur.r], tries = 0;
      while (opts.length < 4 && tries++ < 300) {
        var o = cur.syl ? makeSyl().r : rnd(pool).r;
        if (opts.indexOf(o) < 0 && cur.alt.indexOf(o) < 0) opts.push(o);
      }
      return shuffle(opts);
    }
    function next() {
      locked = false; cur = pick(); elQ.textContent = cur.c; elF.textContent = ""; elF.className = "q-feedback";
      if (mode() === "type") {
        elA.hidden = true; form.hidden = false; input.value = ""; input.focus({ preventScroll: true });
      } else {
        form.hidden = true; elA.hidden = false; elA.innerHTML = "";
        distractors().forEach(function (o) {
          var b = document.createElement("button"); b.type = "button"; b.textContent = o;
          b.onclick = function () { answer(o, b); }; elA.appendChild(b);
        });
      }
    }
    function answer(val, btn) {
      if (locked) return; locked = true;
      val = (val || "").trim().toLowerCase().replace(/\s+/g, "");
      var ok = val === cur.r || cur.alt.indexOf(val) >= 0;
      if (!cur.syl) { var s = stats[cur.c] || [0, 0, 0]; s[ok ? 0 : 1]++; s[2] = ok ? (s[2] || 0) + 1 : 0; stats[cur.c] = s; store(key, stats); }
      total++; if (ok) { good++; streak++; } else streak = 0;
      elF.textContent = (ok ? "✓ " : "✗ ") + cur.c + " = " + cur.r + (cur.alt.length && cur.alt[0] !== "-" ? " (ou " + cur.alt[0] + ")" : "");
      elF.className = "q-feedback " + (ok ? "ok" : "ko");
      elA.querySelectorAll("button").forEach(function (b) { if (b.textContent === cur.r) b.classList.add("ok"); });
      if (btn && !ok) btn.classList.add("ko");
      score(); progress(); setTimeout(next, ok ? 700 : 1700);
    }
    form.addEventListener("submit", function (e) { e.preventDefault(); answer(input.value); });
    root.querySelectorAll(".quiz-opts input").forEach(function (i) { i.addEventListener("change", function () { build(); progress(); next(); }); });
    document.addEventListener("keydown", function (e) {
      if (mode() !== "choice" || !/^[1-4]$/.test(e.key)) return;
      var b = elA.querySelectorAll("button")[+e.key - 1]; if (b) b.click();
    });
    build(); progress(); next(); score();
  });

  // Outil de romanisation
  var tool = document.querySelector("[data-roman-tool]");
  if (tool) {
    var ta = tool.querySelector("textarea"), out = tool.querySelector("output"), copy = tool.querySelector("[data-copy]");
    function run() { out.textContent = HRoman.romanize(ta.value); }
    ta.addEventListener("input", run);
    if (copy) copy.addEventListener("click", function () {
      try { navigator.clipboard.writeText(out.textContent); copy.textContent = "Copié ✓"; setTimeout(function () { copy.textContent = "Copier"; }, 1500); } catch (e) {}
    });
    run();
  }
})();
