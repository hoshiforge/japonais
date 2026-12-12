#!/usr/bin/env python3
"""Génère le site statique « Hoshiforge Japonais ».
Usage : python3 gen.py <dossier_donnees> <dossier_sortie>
dossier_donnees doit contenir kd.json (kanji-data), KANJIS.json (KANJIDIC2) et kvg/*.svg (KanjiVG).
"""
import json, os, re, sys, html, shutil
from datetime import date
sys.path.insert(0, os.path.dirname(__file__))
from examples import EX

DATA, OUT = sys.argv[1], sys.argv[2]
BASE = os.environ.get("SITE_URL", "https://hoshiforge-japonais.pages.dev").rstrip("/")
SITE = "Hoshiforge Japonais"
CONTACT = "hoshiforge.studio+contact@gmail.com"
TODAY = date.today().isoformat()
esc = html.escape

# ---------- kana -> romaji (Hepburn) ----------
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
            # consonne doublée
            r = romaji(s[i + 1:i + 3]) if nxt else ""
            out += ("t" if r.startswith("ch") else r[:1]) if r else ""
            i += 1; continue
        if c == "ー":
            out += out[-1:] if out else ""; i += 1; continue
        if nxt in YOON and c in H2R:
            b = H2R[c]
            if b in ("shi", "chi", "ji"):
                out += b[:-1] + YOON[nxt][1:]
            else:
                out += b[:-1] + YOON[nxt]
            i += 2; continue
        if c == "ん" and nxt and nxt in "あいうえおやゆよ":
            out += "n'"; i += 1; continue
        out += H2R.get(c, c); i += 1
    return out

def kun_html(r):
    """た.べる -> た<span class=oku>べる</span>"""
    r = r.strip("-")
    if "." in r:
        a, b = r.split(".", 1)
        return f'{esc(a)}<span class="oku">{esc(b)}</span>'
    return esc(r)

# ---------- données ----------
kd = json.load(open(os.path.join(DATA, "kd.json")))
kdic = {x["literal"]: x for x in json.load(open(os.path.join(DATA, "KANJIS.json")))}
N5 = sorted([c for c, v in kd.items() if v.get("jlpt_new") == 5],
            key=lambda c: (kd[c]["strokes"], kd[c]["freq"] or 9999))
assert set(N5) <= set(EX), set(N5) - set(EX)

FR_OVERRIDE = {"金": ["or", "argent (monnaie)", "métal"], "万": ["dix mille", "myriade"],
               "西": ["ouest"], "東": ["est"], "母": ["mère", "maman"]}
FR_DROP = re.compile(r"radical|branche terrestre|zodiaque|\d+ h à|°|Turquie|Espagne")

def fr_meanings(c):
    if c in FR_OVERRIDE:
        return FR_OVERRIDE[c]
    m = [x for x in kdic[c]["meanings"].get("fr", []) if not FR_DROP.search(x)]
    seen, res = set(), []
    for x in m:
        if x.lower() not in seen:
            seen.add(x.lower()); res.append(x)
    return res[:4]

def strokes_svg(c):
    p = os.path.join(DATA, "kvg", "%05x.svg" % ord(c))
    s = open(p, encoding="utf-8").read()
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', s)
    nums = re.findall(r'<text transform="matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)">(\d+)</text>', s)
    ps = "".join(f'<path d="{d}"/>' for d in paths)
    ns = "".join(f'<text x="{x}" y="{y}">{n}</text>' for x, y, n in nums)
    return (f'<svg class="strokes" viewBox="0 0 109 109" role="img" aria-label="Ordre des traits de {c}">'
            f'<g class="grid"><line x1="54.5" y1="0" x2="54.5" y2="109"/><line x1="0" y1="54.5" x2="109" y2="54.5"/></g>'
            f'<g class="paths">{ps}</g><g class="nums">{ns}</g></svg>'), len(paths)

KANJI = []
for c in N5:
    v = kd[c]
    on = [hira2kata(x) for x in v["readings_on"]][:4]
    kun = v["readings_kun"][:5]
    KANJI.append({
        "k": c, "fr": fr_meanings(c), "on": on, "kun": kun,
        "on_r": [romaji(x) for x in on], "kun_r": [romaji(x) for x in kun],
        "strokes": v["strokes"],
        "ex": [{"w": w, "r": r, "rr": romaji(r), "fr": f} for w, r, f in EX[c]],
    })

# ---------- gabarit ----------
def page(path, title, desc, body, extra_head="", scripts=()):
    url = BASE + path
    sc = "".join(f'<script src="{s}" defer></script>' for s in scripts)
    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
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
<script src="/assets/app.js" defer></script>
{extra_head}{sc}
</head>
<body>
<header class="top"><div class="wrap">
<a class="logo" href="/"><span class="logo-mark">星</span> {SITE}</a>
<nav><a href="/hiragana/">Hiragana</a><a href="/katakana/">Katakana</a><a href="/kanji/n5/">Kanji N5</a><a href="/quiz/kanji-n5/">Quiz kanji</a><button type="button" class="btn small install-btn" data-install hidden>Installer l'app</button></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="foot"><div class="wrap">
<p>{SITE} — des outils gratuits pour apprendre le japonais en français.</p>
<p>Données : <a href="https://www.edrdg.org/wiki/index.php/KANJIDIC_Project" rel="noopener">KANJIDIC2</a> (EDRDG, CC BY-SA 4.0), ordre des traits <a href="https://kanjivg.tagaini.net/" rel="noopener">KanjiVG</a> (Ulrich Apel, CC BY-SA 3.0), niveaux JLPT <a href="https://github.com/davidluzgouveia/kanji-data" rel="noopener">kanji-data</a> (MIT). Les fiches de kanji sont publiées sous CC BY-SA 4.0.</p>
<p><a href="/a-propos/">À propos</a> · <a href="/mentions-legales/">Mentions légales</a></p>
<p id="offline-status" class="offline-status"></p>
</div></footer>
</body>
</html>
"""
    d = os.path.join(OUT, path.lstrip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)
    return url

URLS = []

# ---------- pages kana ----------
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
    usage = ("Les katakana servent surtout à écrire les mots étrangers (コーヒー, kōhī : café), les noms étrangers et les onomatopées."
             if kata else
             "Les hiragana servent à écrire les mots japonais sans kanji, les terminaisons des verbes et les particules grammaticales (は, を, に…).")
    body = f"""
<h1>{Name} : tableau complet et quiz</h1>
<p class="lead">Les 46 {name} de base, avec leur prononciation en romaji, puis les sons modifiés (dakuten) et les combinaisons (yōon). Testez-vous ensuite avec le quiz : il revient plus souvent sur les caractères que vous ratez.</p>
<p>{usage}</p>
<div class="quiz card" data-kana-quiz data-script="{name}" id="quiz">
  <div class="quiz-opts">
    <label><input type="checkbox" value="base" checked> Base (46)</label>
    <label><input type="checkbox" value="daku"> Dakuten (25)</label>
    <label><input type="checkbox" value="yoon"> Yōon (33)</label>
    <label class="sep"><input type="radio" name="mode-{name}" value="choice" checked> QCM</label>
    <label><input type="radio" name="mode-{name}" value="type"> Saisie</label>
  </div>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <form class="q-type" hidden><input type="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Tapez le romaji puis Entrée" aria-label="Réponse en romaji"></form>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>
<h2>Les 46 {name} de base</h2>
{kana_table(GOJUON, kata)}
<h2>Dakuten et handakuten</h2>
<p>Deux petits traits (゛) ou un petit rond (゜) en haut à droite changent la consonne : k → g, s → z, t → d, h → b ou p.</p>
{kana_table(DAKU, kata)}
<h2>Combinaisons (yōon)</h2>
<p>Un caractère en i suivi d'un petit ya, yu ou yo forme une seule syllabe : き + ゃ = kya.</p>
{kana_table(YO, kata)}
<p class="next">Ensuite : {'<a href="/kanji/n5/">les 79 kanji du JLPT N5</a>' if kata else '<a href="/katakana/">les katakana</a>'}.</p>
"""
    URLS.append(page(f"/{name}/", f"{Name} : tableau complet et quiz gratuit en français | {SITE}",
                     f"Apprenez les {name} : tableau des 46 caractères avec romaji, dakuten, yōon et un quiz gratuit qui insiste sur vos erreurs.",
                     body, scripts=("/assets/kana.js",)))

# ---------- liste N5 ----------
cells = "".join(
    f'<a class="kcell" href="/kanji/{x["k"]}/"><span class="kk">{x["k"]}</span><span class="km">{esc(x["fr"][0] if x["fr"] else "")}</span></a>'
    for x in KANJI)
rows = "".join(
    f'<tr><td class="big"><a href="/kanji/{x["k"]}/">{x["k"]}</a></td><td>{esc(", ".join(x["fr"]))}</td>'
    f'<td>{esc("、".join(x["on"]))}</td><td>{esc("、".join(r.strip("-") for r in x["kun"]))}</td><td>{x["strokes"]}</td></tr>'
    for x in KANJI)
body = f"""
<h1>Les 79 kanji du JLPT N5, avec leur sens en français</h1>
<p class="lead">La liste des kanji du niveau N5 du JLPT, le premier niveau du test. Chaque kanji a sa fiche : sens en français, lectures on et kun avec romaji, ordre des traits animé et mots d'exemple.</p>
<p>Le JLPT ne publie plus de liste officielle : celle-ci reprend la liste de référence utilisée par la plupart des manuels (79 kanji), classée du plus simple au plus complexe.</p>
<p><a class="btn" href="/quiz/kanji-n5/">Faire le quiz des kanji N5</a></p>
<div class="kgrid">{cells}</div>
<h2>Tableau récapitulatif</h2>
<div class="tablewrap"><table class="list"><thead><tr><th>Kanji</th><th>Sens</th><th>On</th><th>Kun</th><th>Traits</th></tr></thead><tbody>{rows}</tbody></table></div>
"""
URLS.append(page("/kanji/n5/", f"Kanji JLPT N5 : les 79 kanji avec leur sens en français | {SITE}",
                 "Liste des 79 kanji du JLPT N5 avec sens en français, lectures on et kun, nombre de traits, ordre des traits animé et quiz gratuit.",
                 body))

# ---------- fiches kanji ----------
for i, x in enumerate(KANJI):
    c = x["k"]
    svg, n = strokes_svg(c)
    prev_k = KANJI[i - 1]["k"] if i > 0 else None
    next_k = KANJI[i + 1]["k"] if i + 1 < len(KANJI) else None
    on = "".join(f'<li><span class="jp">{esc(r)}</span> <span class="ro">{esc(rr)}</span></li>' for r, rr in zip(x["on"], x["on_r"])) or "<li>—</li>"
    kun = "".join(f'<li><span class="jp">{kun_html(r)}</span> <span class="ro">{esc(rr)}</span></li>' for r, rr in zip(x["kun"], x["kun_r"])) or "<li>—</li>"
    ex = "".join(f'<tr><td class="jp big2">{esc(e["w"])}</td><td><span class="jp">{esc(e["r"])}</span><br><span class="ro">{esc(e["rr"])}</span></td><td>{esc(e["fr"])}</td></tr>' for e in x["ex"])
    sens = ", ".join(x["fr"])
    nav = ""
    if prev_k: nav += f'<a href="/kanji/{prev_k}/">← {prev_k}</a>'
    nav += '<a href="/kanji/n5/">Tous les kanji N5</a>'
    if next_k: nav += f'<a href="/kanji/{next_k}/">{next_k} →</a>'
    body = f"""
<p class="crumbs"><a href="/kanji/n5/">Kanji N5</a> › {c}</p>
<h1><span class="hk">{c}</span> Kanji {c} : sens « {esc(x["fr"][0] if x["fr"] else "")} »</h1>
<div class="kanji-top">
  <div class="card strokes-card">
    {svg}
    <div class="row"><button type="button" class="btn small" data-replay>Rejouer l'animation</button><label class="small"><input type="checkbox" data-nums checked> Numéros</label></div>
    <p class="muted">{n} traits</p>
  </div>
  <div class="card facts">
    <dl>
      <dt>Sens</dt><dd>{esc(sens)}</dd>
      <dt>Lecture on (sino-japonaise)</dt><dd><ul class="readings">{on}</ul></dd>
      <dt>Lecture kun (japonaise)</dt><dd><ul class="readings">{kun}</ul></dd>
      <dt>Niveau</dt><dd>JLPT N5</dd>
    </dl>
  </div>
</div>
<h2>Mots courants avec {c}</h2>
<table class="list ex"><thead><tr><th>Mot</th><th>Lecture</th><th>Sens</th></tr></thead><tbody>{ex}</tbody></table>
<p class="muted">La partie en gris dans les lectures kun (okurigana) s'écrit en hiragana après le kanji.</p>
<p><a class="btn" href="/quiz/kanji-n5/">S'entraîner sur les kanji N5</a></p>
<nav class="pager">{nav}</nav>
"""
    URLS.append(page(f"/kanji/{c}/", f"Kanji {c} : sens « {x['fr'][0] if x['fr'] else ''} », lectures et ordre des traits (JLPT N5) | {SITE}",
                     f"Kanji {c} ({sens}) : lectures on {'、'.join(x['on']) or '—'} et kun, ordre des traits animé ({n} traits) et mots courants, en français.",
                     body, scripts=("/assets/strokes.js",)))

# ---------- quiz kanji ----------
quiz_data = [{"k": x["k"], "fr": x["fr"][:2], "r": (x["kun"][0].replace(".", "").strip("-") if x["kun"] else kata2hira(x["on"][0])),
              "rr": (x["kun_r"][0] if x["kun"] else x["on_r"][0])} for x in KANJI]
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
json.dump(quiz_data, open(os.path.join(OUT, "assets", "n5.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
body = """
<h1>Quiz kanji JLPT N5 gratuit</h1>
<p class="lead">Entraînez-vous sur les 79 kanji du N5 : trouvez le sens d'un kanji, le kanji qui correspond à un sens, ou sa lecture. Les kanji ratés reviennent plus souvent.</p>
<div class="quiz card" data-kanji-quiz id="quiz">
  <div class="quiz-opts">
    <label><input type="radio" name="kmode" value="k2fr" checked> Kanji → sens</label>
    <label><input type="radio" name="kmode" value="fr2k"> Sens → kanji</label>
    <label><input type="radio" name="kmode" value="k2r"> Kanji → lecture</label>
  </div>
  <div class="q-char" aria-live="polite"></div>
  <div class="q-answers"></div>
  <p class="q-feedback" aria-live="polite"></p>
  <p class="q-score"></p>
</div>
<p>Besoin de réviser avant ? <a href="/kanji/n5/">Voir la liste des 79 kanji N5</a>.</p>
"""
URLS.append(page("/quiz/kanji-n5/", f"Quiz kanji JLPT N5 gratuit en français | {SITE}",
                 "Quiz gratuit sur les 79 kanji du JLPT N5 : sens en français, kanji à partir du sens, lectures. Les erreurs reviennent plus souvent.",
                 body, scripts=("/assets/kanji-quiz.js",)))

# ---------- accueil ----------
sample = "".join(f'<a class="kcell" href="/kanji/{x["k"]}/"><span class="kk">{x["k"]}</span><span class="km">{esc(x["fr"][0])}</span></a>' for x in KANJI[:12])
body = f"""
<section class="hero">
<h1>Apprendre à lire le japonais, en français</h1>
<p class="lead">Des tableaux et des quiz gratuits pour apprendre les hiragana, les katakana et les kanji du JLPT N5. Sans inscription, sans publicité envahissante.</p>
<div class="cards3">
  <a class="card go" href="/hiragana/"><span class="kk">あ</span><b>Hiragana</b><span>Tableau et quiz</span></a>
  <a class="card go" href="/katakana/"><span class="kk">ア</span><b>Katakana</b><span>Tableau et quiz</span></a>
  <a class="card go" href="/kanji/n5/"><span class="kk">日</span><b>Kanji N5</b><span>79 fiches et quiz</span></a>
</div>
</section>
<h2>Par où commencer ?</h2>
<ol class="steps">
<li><b>Les hiragana</b> d'abord : 46 caractères, quelques jours suffisent avec le quiz.</li>
<li><b>Les katakana</b> ensuite, pour les mots étrangers.</li>
<li><b>Les kanji N5</b> : 79 caractères, chacun avec ses lectures, son ordre des traits et des mots courants.</li>
</ol>
<h2>Premiers kanji</h2>
<div class="kgrid">{sample}</div>
<p><a href="/kanji/n5/">Voir les 79 kanji N5 →</a></p>
<section class="card install" id="installer" data-install-section>
<h2>Installer l'application</h2>
<p>Ajoutez {SITE} à l'écran d'accueil de votre téléphone ou de votre ordinateur : il s'ouvre comme une app, en plein écran, et les quiz fonctionnent même sans connexion. Gratuit, sans compte, sans passer par un store.</p>
<p><button type="button" class="btn" data-install hidden>Installer l'application</button></p>
<p data-install-fallback><b>Android (Chrome) :</b> menu ⋮ puis « Installer l'application » ou « Ajouter à l'écran d'accueil ». <b>Ordinateur (Chrome, Edge) :</b> icône d'installation à droite de la barre d'adresse.</p>
<p data-ios-hint hidden><b>iPhone et iPad (Safari) :</b> touchez le bouton Partager, puis « Sur l'écran d'accueil ».</p>
</section>
"""
URLS.append(page("/", f"Apprendre les hiragana, katakana et kanji en français | {SITE}",
                 "Quiz et tableaux gratuits pour apprendre les hiragana, les katakana et les 79 kanji du JLPT N5, avec sens en français et ordre des traits.",
                 body))

# ---------- pages légales ----------
page("/mentions-legales/", f"Mentions légales | {SITE}", "Mentions légales du site.", f"""
<h1>Mentions légales</h1>
<h2>Éditeur</h2>
<p>Ce site est édité par Hoshiforge, particulier non professionnel. Conformément à l'article 6-III-2 de la loi n° 2004-575 du 21 juin 2004 (LCEN), l'identité de l'éditeur a été communiquée à l'hébergeur.</p>
<p>Contact : <a href="mailto:{CONTACT}">{CONTACT}</a></p>
<h2>Hébergement</h2>
<p>Cloudflare, Inc., 101 Townsend St, San Francisco, CA 94107, États-Unis — cloudflare.com.</p>
<h2>Données personnelles et cookies</h2>
<p>Ce site ne dépose aucun cookie et ne collecte aucune donnée personnelle. Votre progression dans les quiz est enregistrée uniquement dans votre navigateur (stockage local), elle n'est jamais envoyée à un serveur. Vous pouvez l'effacer en vidant les données du site dans votre navigateur.</p>
<h2>Propriété intellectuelle et licences</h2>
<p>Les données de kanji proviennent de KANJIDIC2 (Electronic Dictionary Research and Development Group, licence CC BY-SA 4.0), les tracés de KanjiVG (Ulrich Apel, licence CC BY-SA 3.0) et les niveaux JLPT de kanji-data (David Gouveia, licence MIT). Les fiches de kanji sont publiées sous licence CC BY-SA 4.0.</p>
""")
page("/a-propos/", f"À propos | {SITE}", "À propos du site.", f"""
<h1>À propos</h1>
<p>{SITE} propose des outils gratuits pour les francophones qui apprennent à lire le japonais : tableaux et quiz de kana, fiches et quiz de kanji. La plupart des ressources de qualité n'existent qu'en anglais ; celles-ci sont pensées directement en français.</p>
<p>Une erreur dans une fiche ? Écrivez à <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
""")

# ---------- 404, robots, sitemap ----------
page("/404-tmp/", f"Page introuvable | {SITE}", "Page introuvable.", '<h1>Page introuvable</h1><p><a href="/">Retour à l\'accueil</a></p>')
shutil.move(os.path.join(OUT, "404-tmp", "index.html"), os.path.join(OUT, "404.html"))
os.rmdir(os.path.join(OUT, "404-tmp"))
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
from urllib.parse import quote
sm = "".join(f"<url><loc>{esc(BASE + quote(u[len(BASE):]))}</loc><lastmod>{TODAY}</lastmod></url>" for u in URLS)
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
# ---------- PWA : manifeste + service worker ----------
import hashlib
manifest = {
    "name": SITE, "short_name": "Hoshi Japonais", "lang": "fr",
    "description": "Hiragana, katakana et kanji du JLPT N5 en français : tableaux, fiches et quiz hors connexion.",
    "start_url": "/?source=app", "scope": "/", "display": "standalone",
    "background_color": "#14171f", "theme_color": "#1f2a44",
    "icons": [
        {"src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
    "shortcuts": [
        {"name": "Quiz hiragana", "url": "/hiragana/#quiz"},
        {"name": "Quiz kanji N5", "url": "/quiz/kanji-n5/"}],
}
json.dump(manifest, open(os.path.join(OUT, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pre = [quote(u[len(BASE):]) for u in URLS] + ["/a-propos/", "/mentions-legales/"] + [
    "/assets/style.css", "/assets/app.js", "/assets/kana.js", "/assets/kanji-quiz.js", "/assets/strokes.js",
    "/assets/n5.json", "/favicon.svg", "/icons/icon-192.png", "/icons/apple-touch-icon.png", "/manifest.webmanifest"]
h = hashlib.sha1()
for root, _, files in sorted(os.walk(OUT)):
    for f in sorted(files):
        h.update(open(os.path.join(root, f), "rb").read())
h.update(open(os.path.join(os.path.dirname(__file__), "sw-template.js"), "rb").read())
for f in ("style.css", "app.js", "kana.js", "kanji-quiz.js", "strokes.js"):
    h.update(open(os.path.join(os.path.dirname(__file__), "static", "assets", f), "rb").read())
sw = open(os.path.join(os.path.dirname(__file__), "sw-template.js"), encoding="utf-8").read()
sw = sw.replace("__VERSION__", h.hexdigest()[:10]).replace("__PRECACHE__", json.dumps(pre, ensure_ascii=False))
open(os.path.join(OUT, "sw.js"), "w", encoding="utf-8").write(sw)

print(f"{len(URLS)} pages indexables générées dans {OUT}")
