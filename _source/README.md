# Source du site

Ce dossier contient le générateur du site (servi tel quel par Cloudflare, mais non indexé).

Reconstruire :
1. Télécharger les données dans un dossier `data/` :
   - `KANJIS.json` : `npm pack kanjidic2-json` puis extraire `package/KANJIS.json`
   - `kd.json` : https://raw.githubusercontent.com/davidluzgouveia/kanji-data/master/kanji.json
   - `kvg/<code>.svg` : https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/<code>.svg
2. `SITE_URL=https://hoshiforge-japonais.pages.dev sh _source/build.sh data .` depuis la racine du dépôt.
