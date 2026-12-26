#!/usr/bin/env bash
# Instagram feed post: 4:5 1080x1350, H.264 + AAC, 30fps, video ≥3500 kbps.
# Native 4:5 masters: transcode only. 9:16 masters: do NOT pad (that fails IG feed).
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <in.mp4> <out-1080x1350.mp4>" >&2
  exit 1
fi

IN="$1"
OUT="$2"
WH=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$IN" | awk -F, '{print $1"x"$2}')
if [[ "$WH" != 1080x1350 ]]; then
  echo "error: need a native 1080x1350 render (got $WH). Do not pillarbox 9:16." >&2
  echo "Render: node remotion/render.js --composition RickVideoFeed ..." >&2
  exit 1
fi

VF="fps=30,format=yuv420p,setsar=1"
ffmpeg -y -i "$IN" \
  -vf "$VF" \
  -c:v libx264 -profile:v high -level 4.1 -preset medium \
  -b:v 4500k -minrate 4000k -maxrate 8000k -bufsize 8000k \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart \
  -r 30 \
  "$OUT"
