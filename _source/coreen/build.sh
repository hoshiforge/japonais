#!/bin/sh
# Reconstruit le site coréen dans le dépôt : sh build.sh <depot>
set -e
D=$(dirname "$0")
OUT="$1"
find "$OUT" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md ! -name .gitignore ! -name 'google*.html' ! -name _source -exec rm -rf {} +
cp -r "$D"/static/. "$OUT"/
python3 "$D"/icons.py "$OUT"
python3 "$D"/gen_ko.py "$OUT"
