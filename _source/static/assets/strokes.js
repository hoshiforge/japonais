(function () {
  "use strict";
  var svg = document.querySelector("svg.strokes");
  if (!svg) return;
  var paths = Array.prototype.slice.call(svg.querySelectorAll(".paths path"));
  var nums = svg.querySelector(".nums");
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var timers = [];
  function play() {
    timers.forEach(clearTimeout); timers = [];
    var t = 0;
    paths.forEach(function (p) {
      var len = p.getTotalLength();
      p.style.transition = "none";
      p.style.strokeDasharray = len;
      p.style.strokeDashoffset = reduce ? 0 : len;
      if (reduce) return;
      var dur = Math.max(250, len * 9);
      timers.push(setTimeout(function () {
        p.style.transition = "stroke-dashoffset " + dur + "ms linear";
        p.style.strokeDashoffset = 0;
      }, t + 50));
      t += dur + 150;
    });
  }
  var btn = document.querySelector("[data-replay]");
  if (btn) btn.addEventListener("click", play);
  var cb = document.querySelector("[data-nums]");
  if (cb) cb.addEventListener("change", function () { nums.style.display = cb.checked ? "" : "none"; });
  play();
})();
