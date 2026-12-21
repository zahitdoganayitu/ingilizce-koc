#!/bin/sh
# Bütün senaryolar 3 parça hâlinde paralel. Kullanım: CDP_PORT=9361 sh araclar/senaryo.sh URL
cd "$(dirname "$0")/.." || exit 1; T=$(mktemp -d); P=""; K=0
for i in 1 2 3; do python3 araclar/senaryo.py "$1" $i/3 >"$T/$i" 2>&1 & P="$P $!"; done
for p in $P; do wait "$p" || K=1; done
cat "$T/1" "$T/2" "$T/3"; rm -r "$T"; exit $K
