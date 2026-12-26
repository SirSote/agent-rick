#!/usr/bin/env bash
set -euo pipefail
cd /home/sirsote/scripts/agent-rick
OUT_DL="/home/sirsote/Downloads/sirsote finished clips"
mkdir -p "$OUT_DL"
for script in scripts/ig/0*.txt scripts/ig/10-hacking.txt; do
  name=$(basename "$script" .txt)
  echo "======== $name ========"
  ./venv/bin/python rick_pipeline.py --file "$script" --voice clone
  latest=$(ls -td output/rick_*/"${name}.mp4" | head -1)
  cp "$latest" "$OUT_DL/${name}.mp4"
  echo "copied $latest -> $OUT_DL/${name}.mp4"
done
echo DONE
