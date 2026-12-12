#!/usr/bin/env python3
"""Génère le site statique « Hoshiforge Coréen ».  Usage : python3 gen_ko.py <dossier_sortie>"""
import json, os, sys, html, shutil, hashlib
from datetime import date
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from roman import romanize, JAMO_INI, JAMO_MED
from vocab import THEMES

OUT = sys.argv[1]
BASE = os.environ.get("SITE_URL", "https://hoshiforge-coreen.pages.dev").rstrip("/")
SITE = "Hoshiforge Coréen"
SHORT = "Hoshi Coréen"
CONTACT = "hoshiforge.studio+contact@gmail.com"
TODAY = date.today().isoformat()
esc = html.escape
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
<link rel="icon" href="/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/icons/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#1f2a44">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{SHORT}">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/app.js" defer></script>{sc}
</head>
<body class="ko">
<header class="top"><div class="wrap">
<a class="logo" href="/"><span class="logo-mark">한</span><span class="logo-text">{SHORT}</span></a>
<nav><a href="/hangul/">한글</a><a href="/vocabulaire/">Mots</a><a href="/romanisation/">Aa</a><a href="/quiz/">Quiz</a><button type="button" class="btn small install-btn" data-install hidden>Installer</button></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>{SITE} — outils gratuits pour apprendre à lire le coréen, en français.</p>
<p><a href="/a-propos/">À propos</a> · <a href="/mentions-legales/">Mentions légales</a></p>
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

# ---------- lettres ----------
CONS = [("ㄱ", "g / k", "g de « gâteau », k en fin de syllabe"), ("ㄴ", "n", "n"), ("ㄷ", "d / t", "d doux, t en fin de syllabe"),
        ("ㄹ", "r / l", "r battu entre voyelles, l en fin de syllabe"), ("ㅁ", "m", "m"), ("ㅂ", "b / p", "b doux, p en fin de syllabe"),
        ("ㅅ", "s", "s (« ch » devant i)"), ("ㅇ", "muet / ng", "muet au début, « ng » en fin de syllabe"),
        ("ㅈ", "j", "« dj » doux"), ("ㅊ", "ch", "« tch » soufflé"), ("ㅋ", "k", "k soufflé"), ("ㅌ", "t", "t soufflé"),
        ("ㅍ", "p", "p soufflé"), ("ㅎ", "h", "h aspiré")]
DBL = [("ㄲ", "kk", "k tendu, sans souffle"), ("ㄸ", "tt", "t tendu"), ("ㅃ", "pp", "p tendu"), ("ㅆ", "ss", "s tendu"), ("ㅉ", "jj", "« dj » tendu")]
VOW = [("ㅏ", "a", "a"), ("ㅑ", "ya", "ya"), ("ㅓ", "eo", "o ouvert, comme dans « or »"), ("ㅕ", "yeo", "yo ouvert"),
       ("ㅗ", "o", "o fermé, comme dans « eau »"), ("ㅛ", "yo", "yo fermé"), ("ㅜ", "u", "ou"), ("ㅠ", "yu", "you"),
       ("ㅡ", "eu", "eu, lèvres non arrondies"), ("ㅣ", "i", "i")]
CVOW = [("ㅐ", "ae", "è"), ("ㅒ", "yae", "yè"), ("ㅔ", "e", "é"), ("ㅖ", "ye", "yé"), ("ㅘ", "wa", "oua"), ("ㅙ", "wae", "ouè"),
        ("ㅚ", "oe", "oué"), ("ㅝ", "wo", "ouo"), ("ㅞ", "we", "oué"), ("ㅟ", "wi", "oui"), ("ㅢ", "ui", "eui")]

def letters(lst):
    return '<div class="lgrid">' + "".join(
        f'<div class="lcell"><span class="lk">{c}</span><span class="lr">{esc(r)}</span><span class="lh">{esc(h)}</span></div>'
        for c, r, h in lst) + "</div>"

def quiz_box(sets, opts):
    boxes = "".join(f'<label><input type="checkbox" value="{v}"> {l}</label>' for v, l in opts)
    return f"""<div class="quiz card" data-hangul-quiz data-sets="{sets}" id="quiz">
  <div class="quiz-opts">{boxes}
    <label class="sep"><input type="radio" name="hmode" value="choice" checked> Choix</label>
    <label><input type="radio" name="hmode" value="type"> Saisie</label>
  </div>
  <div class="q-progress" aria-hidden="true"><i></i></div><p class="q-progress-txt"></p>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <form class="q-type" hidden><input type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="romanisation + Entrée" aria-label="Réponse en romanisation"></form>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>"""

LETTER_OPTS = [("cons", "Consonnes"), ("vow", "Voyelles"), ("dbl", "Doubles"), ("cvow", "Composées"), ("syl", "Syllabes")]
page("/hangul/", f"Alphabet coréen (hangul) : tableau et quiz gratuit | {SITE}",
     "L'alphabet coréen en un tableau : 14 consonnes, 10 voyelles, consonnes doubles et voyelles composées, avec la prononciation en français et un quiz.",
     f"""
<h1>Hangul · 한글</h1>
{quiz_box("cons,vow", LETTER_OPTS)}
<h2>14 consonnes</h2>{letters(CONS)}
<h2>10 voyelles</h2>{letters(VOW)}
<h2>Consonnes doubles</h2>{letters(DBL)}
<h2>Voyelles composées</h2>{letters(CVOW)}
<p class="next"><a href="/syllabes/">Assembler les lettres en syllabes →</a></p>
""", scripts=("/assets/hroman.js", "/assets/hangul.js"))

# ---------- syllabes ----------
BI = [0, 2, 3, 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18]
BM = [0, 2, 4, 6, 8, 12, 13, 17, 18, 20]
head = "".join(f"<th>{JAMO_MED[m]}</th>" for m in BM)
rows = ""
for i in BI:
    tds = ""
    for m in BM:
        ch = chr(0xAC00 + (i * 21 + m) * 28)
        tds += f'<td><span class="kc">{ch}</span><span class="kr">{romanize(ch)}</span></td>'
    rows += f"<tr><th>{JAMO_INI[i]}</th>{tds}</tr>"
page("/syllabes/", f"Syllabes coréennes : tableau et quiz de lecture | {SITE}",
     "Comment les lettres coréennes forment des syllabes : tableau des 140 syllabes de base avec romanisation et quiz de lecture.",
     f"""
<h1>Syllabes</h1>
<p class="lead">Consonne + voyelle (+ consonne finale) = une syllabe : ㅎ + ㅏ + ㄴ = 한.</p>
{quiz_box("syl", LETTER_OPTS)}
<h2>Les 140 syllabes de base</h2>
<div class="tablewrap"><table class="kana syl"><thead><tr><th></th>{head}</tr></thead><tbody>{rows}</tbody></table></div>
""", scripts=("/assets/hroman.js", "/assets/hangul.js"))

# ---------- romanisation ----------
page("/romanisation/", f"Romanisation du coréen : convertisseur hangul → lettres latines | {SITE}",
     "Convertissez du coréen (hangul) en lettres latines avec la romanisation révisée officielle, règles de liaison et de nasalisation comprises.",
     """
<h1>Romanisation</h1>
<div class="card tool" data-roman-tool>
  <textarea rows="3" aria-label="Texte en coréen" placeholder="안녕하세요">안녕하세요</textarea>
  <output aria-live="polite"></output>
  <p><button type="button" class="btn small" data-copy>Copier</button></p>
</div>
<p class="muted">Romanisation révisée (système officiel sud-coréen), avec liaison, nasalisation et assimilation du ㄹ. Les noms propres ont parfois une orthographe d'usage différente.</p>
""", scripts=("/assets/hroman.js", "/assets/hangul.js"))

# ---------- vocabulaire ----------
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
tcards = ""
for slug, title, words in THEMES:
    items = [{"k": w, "fr": [f], "r": rr or romanize(w)} for w, f, rr in words]
    json.dump(items, open(os.path.join(OUT, "assets", f"v-{slug}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    lis = "".join(f'<li><span class="kw">{esc(x["k"])}</span><span class="ro">{esc(x["r"])}</span><span class="exf">{esc(x["fr"][0])}</span></li>' for x in items)
    sample = items[0]["k"]
    tcards += f'<a class="card go" href="/vocabulaire/{slug}/"><span class="kk small-k">{esc(sample)}</span><b>{esc(title)}</b><span class="muted">{len(items)} mots</span></a>'
    page(f"/vocabulaire/{slug}/", f"Vocabulaire coréen : {title.lower()} (avec romanisation) | {SITE}",
         f"{title} en coréen : {len(items)} mots essentiels avec hangul, romanisation et traduction en français, plus un quiz.",
         f"""
<p class="crumbs"><a href="/vocabulaire/">Vocabulaire</a> › {esc(title)}</p>
<h1>{esc(title)}</h1>
<p><a class="btn" href="/quiz/{slug}/">Quiz</a></p>
<ul class="wlist">{lis}</ul>
""")
    page(f"/quiz/{slug}/", f"Quiz de vocabulaire coréen : {title.lower()} | {SITE}",
         f"Quiz gratuit : {title.lower()} en coréen. Du coréen vers le français, du français vers le coréen, ou la romanisation.",
         f"""
<h1>Quiz · {esc(title)}</h1>
<div class="quiz card" data-kanji-quiz data-src="/assets/v-{slug}.json" data-key="hf-ko-{slug}" id="quiz">
  <div class="quiz-opts">
    <label><input type="radio" name="kmode" value="k2fr" checked> 한 → fr</label>
    <label><input type="radio" name="kmode" value="fr2k"> fr → 한</label>
    <label><input type="radio" name="kmode" value="k2r"> Romanisation</label>
    <select name="serie" aria-label="Série"><option value="all">Tous</option><option value="rev">À revoir</option></select>
  </div>
  <div class="q-progress" aria-hidden="true"><i></i></div><p class="q-progress-txt"></p>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>
<p class="muted"><a href="/vocabulaire/{slug}/">Liste des mots</a></p>
""", scripts=("/assets/vocab-quiz.js",))

page("/vocabulaire/", f"Vocabulaire coréen de base par thème | {SITE}",
     "Le vocabulaire coréen essentiel par thème (salutations, chiffres, famille, nourriture, K-drama…) avec romanisation, traduction et quiz.",
     f'<h1>Vocabulaire</h1><div class="cards3">{tcards}</div>')

qcards = ('<a class="card go" href="/hangul/#quiz"><span class="kk">ㄱ</span><b>Lettres</b></a>'
          '<a class="card go" href="/syllabes/#quiz"><span class="kk">한</span><b>Syllabes</b></a>' +
          "".join(f'<a class="card go" href="/quiz/{s}/"><b>{esc(t)}</b></a>' for s, t, _ in THEMES))
page("/quiz/", f"Quiz de coréen gratuits | {SITE}", "Quiz gratuits de coréen : alphabet, syllabes et vocabulaire par thème.",
     f'<h1>Quiz</h1><div class="cards3">{qcards}</div>')

# ---------- accueil ----------
page("/", f"Apprendre le coréen : hangul, vocabulaire et quiz en français | {SITE}",
     "Apprenez à lire le coréen gratuitement : alphabet hangul, syllabes, vocabulaire par thème et convertisseur de romanisation, même hors connexion.",
     f"""
<section class="hero">
<h1>Apprendre à lire le coréen</h1>
<p class="lead">Hangul, syllabes et vocabulaire, en français. Gratuit, sans compte, même hors connexion.</p>
<div class="cards3">
<a class="card go" href="/hangul/"><span class="kk">한글</span><b>Hangul</b></a>
<a class="card go" href="/syllabes/"><span class="kk">가</span><b>Syllabes</b></a>
<a class="card go" href="/vocabulaire/"><span class="kk">말</span><b>Vocabulaire</b></a>
<a class="card go" href="/romanisation/"><span class="kk">Aa</span><b>Romanisation</b></a>
</div>
</section>
<section class="install" data-install-section>
<p><button type="button" class="btn" data-install hidden>Installer l'application</button></p>
<p class="muted" data-install-fallback>Installer l'app : menu du navigateur → « Installer » ou « Ajouter à l'écran d'accueil ».</p>
<p class="muted" data-ios-hint hidden>iPhone : Partager → « Sur l'écran d'accueil ».</p>
</section>
""")

page("/mentions-legales/", f"Mentions légales | {SITE}", "Mentions légales du site.", f"""
<h1>Mentions légales</h1>
<h2>Éditeur</h2>
<p>Ce site est édité par Hoshiforge, particulier non professionnel. Conformément à l'article 6-III-2 de la loi n° 2004-575 du 21 juin 2004 (LCEN), l'identité de l'éditeur a été communiquée à l'hébergeur.</p>
<p>Contact : <a href="mailto:{CONTACT}">{CONTACT}</a></p>
<h2>Hébergement</h2>
<p>Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, États-Unis.</p>
<h2>Données personnelles et cookies</h2>
<p>Ce site ne dépose aucun cookie. Votre progression dans les quiz est enregistrée uniquement dans votre navigateur (stockage local).</p>
<p>La fréquentation est mesurée avec Cloudflare Web Analytics, sans cookie et sans identifiant personnel : seules des statistiques agrégées sont collectées.</p>
""")
page("/a-propos/", f"À propos | {SITE}", "À propos du site.", f"""
<h1>À propos</h1>
<p>{SITE} : des outils gratuits pour les francophones qui apprennent à lire le coréen. Site jumeau de <a href="https://hoshiforge-japonais.pages.dev/">Hoshiforge Japonais</a>.</p>
<p>Une erreur ? <a href="mailto:{CONTACT}">{CONTACT}</a></p>
""")
page("/404-tmp/", f"Page introuvable | {SITE}", "Page introuvable.", '<h1>Page introuvable</h1><p><a href="/">Accueil</a></p>', index=False)
shutil.move(os.path.join(OUT, "404-tmp", "index.html"), os.path.join(OUT, "404.html"))
os.rmdir(os.path.join(OUT, "404-tmp"))
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /_source/\nSitemap: {BASE}/sitemap.xml\n")
sm = "".join(f"<url><loc>{esc(BASE + quote(u[len(BASE):]))}</loc><lastmod>{TODAY}</lastmod></url>" for u in URLS)
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')

manifest = {"name": SITE, "short_name": SHORT, "lang": "fr",
            "description": "Hangul, syllabes et vocabulaire coréen en français, hors connexion.",
            "start_url": "/?source=app", "scope": "/", "display": "standalone",
            "background_color": "#14171f", "theme_color": "#1f2a44",
            "icons": [{"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                      {"src": "/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
            "shortcuts": [{"name": "Quiz hangul", "url": "/hangul/#quiz"}, {"name": "Vocabulaire", "url": "/vocabulaire/"}]}
json.dump(manifest, open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pre = [quote(u[len(BASE):]) for u in URLS] + ["/assets/style.css", "/assets/app.js", "/assets/hroman.js", "/assets/hangul.js",
       "/assets/vocab-quiz.js", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest"] + \
      [f"/assets/v-{s}.json" for s, _, _ in THEMES]
h = hashlib.sha1()
for root, dirs, files in sorted(os.walk(OUT)):
    dirs[:] = sorted(d for d in dirs if d not in (".git", "_source"))
    for f in sorted(files):
        if f != "sw.js":
            h.update(open(os.path.join(root, f), "rb").read())
sw = open(os.path.join(HERE, "sw-template.js"), encoding="utf-8").read()
h.update(sw.encode())
sw = sw.replace("hf-__VERSION__", "hk-__VERSION__").replace('k.startsWith("hf-")', 'k.startsWith("hk-")')
sw = sw.replace("__VERSION__", h.hexdigest()[:10]).replace("__PRECACHE__", json.dumps(pre, ensure_ascii=False))
open(os.path.join(OUT, "sw.js"), "w", encoding="utf-8").write(sw)
print(f"{len(URLS)} pages, {sum(len(w) for _, _, w in THEMES)} mots, {len(pre)} fichiers hors connexion")
