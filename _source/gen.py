#!/usr/bin/env python3
"""Génère le site statique « Hoshiforge Japonais ».
Usage : python3 gen.py <dossier_donnees> <dossier_sortie>
dossier_donnees : kd.json (kanji-data), KANJIS.json (KANJIDIC2), kvg/*.svg (KanjiVG).
"""
import json, os, re, sys, html, shutil, hashlib
from datetime import date
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from examples import EX

HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
BASE = os.environ.get("SITE_URL", "https://hoshiforge-japonais.pages.dev").rstrip("/")
SITE = "Hoshiforge Japonais"
CONTACT = "hoshiforge.studio+contact@gmail.com"
TODAY = date.today().isoformat()
LEVELS = [5, 4, 3]  # niveaux JLPT publiés
esc = html.escape

# ---------- kana -> romaji ----------
H2R = {}
_base = ("あ a い i う u え e お o か ka き ki く ku け ke こ ko さ sa し shi す su せ se そ so "
         "た ta ち chi つ tsu て te と to な na に ni ぬ nu ね ne の no は ha ひ hi ふ fu へ he ほ ho "
         "ま ma み mi む mu め me も mo や ya ゆ yu よ yo ら ra り ri る ru れ re ろ ro わ wa を wo ん n "
         "が ga ぎ gi ぐ gu げ ge ご go ざ za じ ji ず zu ぜ ze ぞ zo だ da ぢ ji づ zu で de ど do "
         "ば ba び bi ぶ bu べ be ぼ bo ぱ pa ぴ pi ぷ pu ぺ pe ぽ po ゔ vu").split()
for i in range(0, len(_base), 2):
    H2R[_base[i]] = _base[i + 1]
YOON = {"ゃ": "ya", "ゅ": "yu", "ょ": "yo"}

def kata2hira(s):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)

def hira2kata(s):
    return "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in s)

def romaji(s):
    s = kata2hira(s.replace(".", "").replace("-", ""))
    out, i = "", 0
    while i < len(s):
        c = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if c == "っ":
            r = romaji(s[i + 1:i + 3]) if nxt else ""
            out += ("t" if r.startswith("ch") else r[:1]) if r else ""
            i += 1; continue
        if c == "ー":
            out += out[-1:] if out else ""; i += 1; continue
        if nxt in YOON and c in H2R:
            b = H2R[c]
            out += (b[:-1] + YOON[nxt][1:]) if b in ("shi", "chi", "ji") else (b[:-1] + YOON[nxt])
            i += 2; continue
        if c == "ん" and nxt and nxt in "あいうえおやゆよ":
            out += "n'"; i += 1; continue
        out += H2R.get(c, c); i += 1
    return out

def kun_html(r):
    r = r.strip("-")
    if "." in r:
        a, b = r.split(".", 1)
        return f'{esc(a)}<span class="oku">{esc(b)}</span>'
    return esc(r)

# ---------- données ----------
kd = json.load(open(os.path.join(DATA, "kd.json")))
kdic = {x["literal"]: x for x in json.load(open(os.path.join(DATA, "KANJIS.json")))}

FR_OVERRIDE = {"金": ["or", "argent (monnaie)", "métal"], "万": ["dix mille", "myriade"],
               "西": ["ouest"], "東": ["est"], "母": ["mère", "maman"],
               "服": ["vêtement", "habit"], "京": ["capitale"], "員": ["membre", "employé"],
               "工": ["artisanat", "industrie", "construction"], "姉": ["grande sœur"],
               "才": ["génie", "talent", "âge (ans)"], "米": ["riz", "Amérique", "mètre"],
               "両": ["les deux", "paire"], "合": ["correspondre", "convenir", "joindre"],
               "働": ["travailler"], "参": ["aller, venir (humble)", "participer"],
               "積": ["accumuler", "volume", "superficie"], "経": ["passer (temps)", "longitude", "sûtra"],
               "点": ["point", "note", "allumer"], "頂": ["sommet", "recevoir (humble)"],
               "葉": ["feuille", "brin"], "歯": ["dent"], "便": ["commodité", "courrier", "vol (avion)"]}
FR_DROP = re.compile(r"radical|branche terrestre|zodiaque|\d+ h à|°|Turquie|Espagne|\*\*")
KUN_DROP = {"姉": {"はは"}}

def fr_meanings(c):
    if c in FR_OVERRIDE:
        return FR_OVERRIDE[c]
    seen, res = set(), []
    for x in kdic[c]["meanings"].get("fr", []):
        if FR_DROP.search(x) or x.lower() in seen:
            continue
        seen.add(x.lower()); res.append(x)
    return res[:4]

def strokes_svg(c):
    s = open(os.path.join(DATA, "kvg", "%05x.svg" % ord(c)), encoding="utf-8").read()
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', s)
    nums = re.findall(r'<text transform="matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)">(\d+)</text>', s)
    ps = "".join(f'<path d="{d}"/>' for d in paths)
    ns = "".join(f'<text x="{x}" y="{y}">{n}</text>' for x, y, n in nums)
    return (f'<svg class="strokes" viewBox="0 0 109 109" role="img" aria-label="Ordre des traits de {c}">'
            f'<g class="grid"><line x1="54.5" y1="0" x2="54.5" y2="109"/><line x1="0" y1="54.5" x2="109" y2="54.5"/></g>'
            f'<g class="paths">{ps}</g><g class="nums">{ns}</g></svg>'), len(paths)

KANJI = {}  # niveau -> liste
for lvl in LEVELS:
    lst = sorted([c for c, v in kd.items() if v.get("jlpt_new") == lvl],
                 key=lambda c: (kd[c]["strokes"], kd[c]["freq"] or 9999))
    missing = [c for c in lst if c not in EX]
    assert not missing, f"N{lvl} sans exemples : {missing}"
    KANJI[lvl] = []
    for c in lst:
        v = kd[c]
        on = [hira2kata(x) for x in v["readings_on"]][:4]
        kun = [x for x in v["readings_kun"] if x not in KUN_DROP.get(c, set())][:5]
        KANJI[lvl].append({
            "k": c, "lvl": lvl, "fr": fr_meanings(c), "on": on, "kun": kun,
            "on_r": [romaji(x) for x in on], "kun_r": [romaji(x) for x in kun],
            "ex": [{"w": w, "r": r, "rr": romaji(r), "fr": f} for w, r, f in EX[c]],
        })

# ---------- gabarit ----------
URLS = []

def page(path, title, desc, body, scripts=(), index=True):
    url = BASE + path
    sc = "".join(f'<script src="{s}" defer></script>' for s in scripts)
    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(url)}">
<meta property="og:locale" content="fr_FR">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#1f2a44">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Hoshi Japonais">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/app.js" defer></script>{sc}
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="/"><span class="logo-mark">星</span><span class="logo-text">Hoshi Japonais</span></a>
<nav><a href="/hiragana/">あ</a><a href="/katakana/">ア</a><a href="/kanji/">漢字</a><a href="/quiz/">Quiz</a><button type="button" class="btn small install-btn" data-install hidden>Installer</button></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>Données : <a href="https://www.edrdg.org/wiki/index.php/KANJIDIC_Project" rel="noopener">KANJIDIC2</a> (CC BY-SA 4.0), <a href="https://kanjivg.tagaini.net/" rel="noopener">KanjiVG</a> (CC BY-SA 3.0), <a href="https://github.com/davidluzgouveia/kanji-data" rel="noopener">kanji-data</a> (MIT). Fiches sous CC BY-SA 4.0.</p>
<p><a href="/a-propos/">À propos</a> · <a href="/mentions-legales/">Mentions légales</a> · <a href="https://hoshiforge-coreen.pages.dev/">Apprendre le coréen</a></p>
<p id="offline-status" class="offline-status"></p>
</div></footer>
</body>
</html>
"""
    d = os.path.join(OUT, path.lstrip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)
    if index:
        URLS.append(url)
    return url

def kgrid(lst):
    return '<div class="kgrid">' + "".join(
        f'<a class="kcell" data-k="{x["k"]}" href="/kanji/{x["k"]}/"><span class="kk">{x["k"]}</span><span class="km">{esc(x["fr"][0] if x["fr"] else "")}</span></a>'
        for x in lst) + "</div>"

# ---------- kana ----------
GOJUON = [["あ","い","う","え","お"],["か","き","く","け","こ"],["さ","し","す","せ","そ"],["た","ち","つ","て","と"],
          ["な","に","ぬ","ね","の"],["は","ひ","ふ","へ","ほ"],["ま","み","む","め","も"],["や","","ゆ","","よ"],
          ["ら","り","る","れ","ろ"],["わ","","","","を"],["ん","","","",""]]
DAKU = [["が","ぎ","ぐ","げ","ご"],["ざ","じ","ず","ぜ","ぞ"],["だ","ぢ","づ","で","ど"],["ば","び","ぶ","べ","ぼ"],["ぱ","ぴ","ぷ","ぺ","ぽ"]]
YO = [[c + y for y in "ゃゅょ"] for c in "きしちにひみりぎじびぴ"]

def kana_table(rows, kata):
    tr = ""
    for row in rows:
        tds = ""
        for ch in row:
            if not ch:
                tds += "<td></td>"; continue
            disp = hira2kata(ch) if kata else ch
            tds += f'<td><span class="kc">{disp}</span><span class="kr">{romaji(ch)}</span></td>'
        tr += f"<tr>{tds}</tr>"
    return f'<table class="kana">{tr}</table>'

for kata in (False, True):
    name = "katakana" if kata else "hiragana"
    Name = name.capitalize()
    body = f"""
<h1>{Name}</h1>
<div class="quiz card" data-kana-quiz data-script="{name}" id="quiz">
  <div class="quiz-opts">
    <label><input type="checkbox" value="base" checked> Base</label>
    <label><input type="checkbox" value="daku"> Dakuten</label>
    <label><input type="checkbox" value="yoon"> Yōon</label>
    <label class="sep"><input type="radio" name="mode-{name}" value="choice" checked> Choix</label>
    <label><input type="radio" name="mode-{name}" value="type"> Saisie</label>
  </div>
  <div class="q-progress" aria-hidden="true"><i></i></div><p class="q-progress-txt"></p>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <form class="q-type" hidden><input type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="romaji + Entrée" aria-label="Réponse en romaji"></form>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>
<h2>Les 46 {name}</h2>
{kana_table(GOJUON, kata)}
<h2>Dakuten</h2>
{kana_table(DAKU, kata)}
<h2>Yōon</h2>
{kana_table(YO, kata)}
"""
    page(f"/{name}/", f"{Name} : tableau complet et quiz gratuit | {SITE}",
         f"Les {name} en tableau avec romaji (base, dakuten, yōon) et un quiz gratuit qui revient sur vos erreurs.",
         body, scripts=("/assets/kana.js",))

# ---------- kanji : hub, listes par niveau, fiches ----------
cards = "".join(f'<a class="card go" href="/kanji/n{l}/"><span class="kk">N{l}</span><b>{len(KANJI[l])} kanji</b></a>' for l in LEVELS)
page("/kanji/", f"Kanji du JLPT par niveau, en français | {SITE}",
     "Les kanji du JLPT N5, N4 et N3 avec sens en français, lectures, ordre des traits animé et quiz.",
     f'<h1>Kanji</h1><div class="cards3">{cards}</div>')

for lvl in LEVELS:
    lst = KANJI[lvl]
    groups = "".join(
        f'<div class="serie"><div class="serie-h"><span class="muted">{i*10+1}–{min(i*10+10, len(lst))}</span>'
        f'<a href="/quiz/kanji-n{lvl}/?serie={i}">Quiz →</a></div>{kgrid(lst[i*10:i*10+10])}</div>'
        for i in range((len(lst) + 9) // 10))
    body = f"""
<h1>Kanji N{lvl} <span class="muted">· {len(lst)} <span data-progress-out></span></span></h1>
<p><a class="btn" href="/quiz/kanji-n{lvl}/">Quiz N{lvl}</a></p>
<div data-progress-key="hf-kanji-n{lvl}">{groups}</div>
"""
    page(f"/kanji/n{lvl}/", f"Kanji JLPT N{lvl} : les {len(lst)} kanji avec leur sens en français | {SITE}",
         f"Les {len(lst)} kanji du JLPT N{lvl} avec sens en français, lectures on et kun, ordre des traits animé et quiz gratuit.",
         body, scripts=("/assets/progress.js",))
    for i, x in enumerate(lst):
        c = x["k"]
        svg, n = strokes_svg(c)
        prev_k = lst[i - 1]["k"] if i > 0 else None
        next_k = lst[i + 1]["k"] if i + 1 < len(lst) else None
        on = "".join(f'<li><span class="jp">{esc(r)}</span> <span class="ro">{esc(rr)}</span></li>' for r, rr in zip(x["on"], x["on_r"])) or "<li>—</li>"
        kun = "".join(f'<li><span class="jp">{kun_html(r)}</span> <span class="ro">{esc(rr)}</span></li>' for r, rr in zip(x["kun"], x["kun_r"])) or "<li>—</li>"
        ex = "".join(f'<li><span class="jp big2">{esc(e["w"])}</span><span class="exr"><span class="jp">{esc(e["r"])}</span> <span class="ro">{esc(e["rr"])}</span></span><span class="exf">{esc(e["fr"])}</span></li>' for e in x["ex"])
        sens = ", ".join(x["fr"])
        nav = (f'<a href="/kanji/{prev_k}/">← {prev_k}</a>' if prev_k else "<span></span>") + \
              f'<a href="/kanji/n{lvl}/">N{lvl}</a>' + \
              (f'<a href="/kanji/{next_k}/">{next_k} →</a>' if next_k else "<span></span>")
        body = f"""
<div class="kanji-top">
  <div class="card strokes-card">
    {svg}
    <div class="row"><button type="button" class="btn small" data-replay aria-label="Rejouer l'animation">↻</button><label class="small"><input type="checkbox" data-nums checked> N°</label><span class="muted">{n} traits</span></div>
  </div>
  <div class="facts">
    <h1><span class="hk">{c}</span> {esc(sens)}</h1>
    <dl>
      <dt>On</dt><dd><ul class="readings">{on}</ul></dd>
      <dt>Kun</dt><dd><ul class="readings">{kun}</ul></dd>
    </dl>
    <span class="tag">JLPT N{lvl}</span>
  </div>
</div>
<ul class="exlist">{ex}</ul>
<nav class="pager">{nav}</nav>
"""
        page(f"/kanji/{c}/", f"Kanji {c} : sens « {x['fr'][0] if x['fr'] else ''} », lectures et ordre des traits (JLPT N{lvl}) | {SITE}",
             f"Kanji {c} ({sens}) : lectures on {'、'.join(x['on']) or '—'} et kun, ordre des traits animé ({n} traits) et mots courants.",
             body, scripts=("/assets/strokes.js",))

# ---------- quiz ----------
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
qcards = ('<a class="card go" href="/hiragana/#quiz"><span class="kk">あ</span><b>Hiragana</b></a>'
          '<a class="card go" href="/katakana/#quiz"><span class="kk">ア</span><b>Katakana</b></a>' +
          "".join(f'<a class="card go" href="/quiz/kanji-n{l}/"><span class="kk">N{l}</span><b>Kanji N{l}</b></a>' for l in LEVELS))
page("/quiz/", f"Quiz de japonais gratuits : kana et kanji | {SITE}",
     "Quiz gratuits de hiragana, katakana et kanji du JLPT, en français, qui reviennent sur vos erreurs.",
     f'<h1>Quiz</h1><div class="cards3">{qcards}</div>')
for lvl in LEVELS:
    data = [{"k": x["k"], "fr": x["fr"][:2],
             "r": (x["kun"][0].replace(".", "").strip("-") if x["kun"] else kata2hira(x["on"][0])),
             "rr": (x["kun_r"][0] if x["kun"] else x["on_r"][0])} for x in KANJI[lvl]]
    json.dump(data, open(os.path.join(OUT, "assets", f"n{lvl}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    body = f"""
<h1>Quiz kanji N{lvl}</h1>
<div class="quiz card" data-kanji-quiz data-src="/assets/n{lvl}.json" data-key="hf-kanji-n{lvl}" id="quiz">
  <div class="quiz-opts">
    <label><input type="radio" name="kmode" value="k2fr" checked> Kanji → sens</label>
    <label><input type="radio" name="kmode" value="fr2k"> Sens → kanji</label>
    <label><input type="radio" name="kmode" value="k2r"> Lecture</label>
    <select name="serie" aria-label="Série"><option value="all">Tous</option><option value="rev">À revoir</option></select>
  </div>
  <div class="q-progress" aria-hidden="true"><i></i></div><p class="q-progress-txt"></p>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>
<p class="muted"><a href="/kanji/n{lvl}/">Liste des kanji N{lvl}</a></p>
"""
    page(f"/quiz/kanji-n{lvl}/", f"Quiz kanji JLPT N{lvl} gratuit en français | {SITE}",
         f"Quiz gratuit sur les {len(KANJI[lvl])} kanji du JLPT N{lvl} : sens, kanji à partir du sens, lectures.",
         body, scripts=("/assets/kanji-quiz.js",))

# ---------- accueil ----------
home_cards = ('<a class="card go" href="/hiragana/"><span class="kk">あ</span><b>Hiragana</b></a>'
              '<a class="card go" href="/katakana/"><span class="kk">ア</span><b>Katakana</b></a>' +
              "".join(f'<a class="card go" href="/kanji/n{l}/"><span class="kk">N{l}</span><b>Kanji N{l}</b></a>' for l in LEVELS))
body = f"""
<section class="hero">
<h1>Apprendre à lire le japonais</h1>
<p class="lead">Kana et kanji du JLPT, en français. Gratuit, sans compte, même hors connexion.</p>
<div class="cards3">{home_cards}</div>
</section>
<section class="install" data-install-section>
<p><button type="button" class="btn" data-install hidden>Installer l'application</button></p>
<p class="muted" data-install-fallback>Installer l'app : menu du navigateur → « Installer » ou « Ajouter à l'écran d'accueil ».</p>
<p class="muted" data-ios-hint hidden>iPhone : Partager → « Sur l'écran d'accueil ».</p>
</section>
"""
page("/", f"Apprendre les hiragana, katakana et kanji en français | {SITE}",
     "Quiz et tableaux gratuits pour apprendre les hiragana, les katakana et les kanji du JLPT N5, N4 et N3, avec sens en français et ordre des traits.",
     body)

# ---------- pages légales ----------
page("/mentions-legales/", f"Mentions légales | {SITE}", "Mentions légales du site.", f"""
<h1>Mentions légales</h1>
<h2>Éditeur</h2>
<p>Ce site est édité par Hoshiforge, particulier non professionnel. Conformément à l'article 6-III-2 de la loi n° 2004-575 du 21 juin 2004 (LCEN), l'identité de l'éditeur a été communiquée à l'hébergeur.</p>
<p>Contact : <a href="mailto:{CONTACT}">{CONTACT}</a></p>
<h2>Hébergement</h2>
<p>Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, États-Unis.</p>
<h2>Données personnelles et cookies</h2>
<p>Ce site ne dépose aucun cookie. Votre progression dans les quiz est enregistrée uniquement dans votre navigateur (stockage local) ; vous pouvez l'effacer en vidant les données du site.</p>
<p>La fréquentation est mesurée avec Cloudflare Web Analytics, sans cookie et sans identifiant personnel : seules des statistiques agrégées (pages vues, pays, type d'appareil) sont collectées.</p>
<h2>Licences</h2>
<p>Données de kanji : KANJIDIC2 (EDRDG, CC BY-SA 4.0). Tracés : KanjiVG (Ulrich Apel, CC BY-SA 3.0). Niveaux JLPT : kanji-data (David Gouveia, MIT). Les fiches de kanji sont publiées sous CC BY-SA 4.0.</p>
""")
page("/a-propos/", f"À propos | {SITE}", "À propos du site.", f"""
<h1>À propos</h1>
<p>{SITE} : des outils gratuits pour les francophones qui apprennent à lire le japonais.</p>
<p>Une erreur dans une fiche ? <a href="mailto:{CONTACT}">{CONTACT}</a></p>
""")

# ---------- 404, robots, sitemap ----------
page("/404-tmp/", f"Page introuvable | {SITE}", "Page introuvable.", '<h1>Page introuvable</h1><p><a href="/">Accueil</a></p>', index=False)
shutil.move(os.path.join(OUT, "404-tmp", "index.html"), os.path.join(OUT, "404.html"))
os.rmdir(os.path.join(OUT, "404-tmp"))
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /_source/\nDisallow: /coreen/\nSitemap: {BASE}/sitemap.xml\n")
sm = "".join(f"<url><loc>{esc(BASE + quote(u[len(BASE):]))}</loc><lastmod>{TODAY}</lastmod></url>" for u in URLS)
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')

# ---------- PWA : manifeste + service worker ----------
manifest = {
    "name": SITE, "short_name": "Hoshi Japonais", "lang": "fr",
    "description": "Hiragana, katakana et kanji du JLPT en français : tableaux, fiches et quiz hors connexion.",
    "start_url": "/?source=app", "scope": "/", "display": "standalone",
    "background_color": "#14171f", "theme_color": "#1f2a44",
    "icons": [
        {"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    "shortcuts": [{"name": "Quiz", "url": "/quiz/"}] + [{"name": f"Kanji N{l}", "url": f"/kanji/n{l}/"} for l in LEVELS],
}
json.dump(manifest, open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pre = [quote(u[len(BASE):]) for u in URLS] + [
    "/assets/style.css", "/assets/app.js", "/assets/kana.js", "/assets/kanji-quiz.js", "/assets/strokes.js", "/assets/progress.js",
    "/favicon.svg", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest"] + \
    [f"/assets/n{l}.json" for l in LEVELS]
h = hashlib.sha1()
for root, dirs, files in sorted(os.walk(OUT)):
    dirs[:] = sorted(d for d in dirs if d not in (".git", "_source", "coreen"))
    for f in sorted(files):
        if f != "sw.js":
            h.update(open(os.path.join(root, f), "rb").read())
sw = open(os.path.join(HERE, "sw-template.js"), encoding="utf-8").read()
h.update(sw.encode())
sw = sw.replace("__VERSION__", h.hexdigest()[:10]).replace("__PRECACHE__", json.dumps(pre, ensure_ascii=False))
open(os.path.join(OUT, "sw.js"), "w", encoding="utf-8").write(sw)
print(f"{len(URLS)} pages indexables, {len(pre)} fichiers hors connexion")
