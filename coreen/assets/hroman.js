/* Romanisation révisée du coréen (liaison, ㅎ muet, nasalisation, ㄹ, aspiration) — même logique que roman.py */
(function (g) {
  "use strict";
  var INI = ["g","kk","n","d","tt","r","m","b","pp","s","ss","","j","jj","ch","k","t","p","h"];
  var MED = ["a","ae","ya","yae","eo","e","yeo","ye","o","wa","wae","oe","yo","u","wo","we","wi","yu","eu","ui","i"];
  var FIN = [["",null],["k",0],["k",1],["k",9],["n",2],["n",12],["n",null],["t",3],["l",5],["k",0],["m",6],["l",7],["l",9],["l",16],["p",17],["l",null],["m",6],["p",7],["p",9],["t",9],["t",10],["ng",null],["t",12],["t",14],["k",15],["t",16],["p",17],["",null]];
  var REST = {3:"k",5:"n",9:"l",11:"l",12:"l",13:"l",14:"l",18:"p"};
  function dec(ch) {
    var c = ch.charCodeAt(0) - 0xAC00;
    return (c >= 0 && c < 11172) ? [Math.floor(c / 588), Math.floor((c % 588) / 28), c % 28] : null;
  }
  function romanize(text) {
    var chars = Array.from(text), syl = chars.map(dec), out = [];
    for (var i = 0; i < syl.length; i++) {
      var s = syl[i];
      if (!s) { out.push(chars[i]); continue; }
      var ini = s[0], med = s[1], fin = s[2], nxt = syl[i + 1] || null, prev = i > 0 ? syl[i - 1] : null;
      var rIni = INI[ini];
      if (prev) {
        var pf = prev[2];
        if (ini === 11 && FIN[pf][1] !== null) rIni = FIN[pf][1] === 5 ? "r" : INI[FIN[pf][1]];
        else if (ini === 11 && (pf === 6 || pf === 15)) rIni = pf === 6 ? "n" : "r";
        else if (ini === 5) { if (pf === 8 || pf === 4) rIni = "l"; else if (pf !== 0) rIni = "n"; }
        else if (ini === 18 && [1, 7, 17, 22].indexOf(pf) >= 0) rIni = {1: "k", 7: "t", 17: "p", 22: "ch"}[pf];
        else if (pf === 27 && [0, 3, 12].indexOf(ini) >= 0) rIni = {0: "k", 3: "t", 12: "ch"}[ini];
      }
      var rFin = FIN[fin][0];
      if (nxt && fin) {
        var ni = nxt[0];
        if (ni === 11) {
          if (FIN[fin][1] !== null) rFin = REST[fin] || "";
          else if (fin === 6 || fin === 15 || fin === 27) rFin = "";
        } else if (ni === 2 || ni === 6) {
          rFin = {k: "ng", t: "n", p: "m"}[rFin] || rFin;
        } else if (ni === 5) {
          if (fin === 4) rFin = "l";
          else rFin = {k: "ng", p: "m"}[rFin] || rFin;
        } else if (ni === 18 && [1, 7, 17, 22].indexOf(fin) >= 0) rFin = "";
        else if (fin === 27 && [0, 3, 12].indexOf(ni) >= 0) rFin = "";
      }
      if (fin === 6 && nxt && [0, 3, 12].indexOf(nxt[0]) >= 0) rFin = "n";
      out.push(rIni + MED[med] + rFin);
    }
    return out.join("");
  }
  function compose(ini, med, fin) { return String.fromCharCode(0xAC00 + (ini * 21 + med) * 28 + (fin || 0)); }
  g.HRoman = { romanize: romanize, compose: compose };
})(window);
