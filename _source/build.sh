#!/bin/sh
# Reconstruit le site dans le dépôt : sh build.sh <dossier_donnees> <depot>
set -e
D=$(dirname "$0")
OUT="$2"
# vide le dépôt sauf .git, README, .gitignore et le fichier de vérification Google
find "$OUT" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md ! -name .gitignore ! -name 'google*.html' ! -name _source ! -name coreen -exec rm -rf {} +
cp -r "$D"/static/. "$OUT"/
python3 "$D"/icons.py "$OUT"
python3 "$D"/gen.py "$1" "$OUT"
