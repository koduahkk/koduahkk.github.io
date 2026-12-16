#!/usr/bin/env bash
# make_thumbs.sh <video-slug> [new]
#   new    -> create aitrends-2d-studio/projects/<slug>-thumbs from the skill template (copies the video's cast + sets)
#   (none) -> render the 3 concepts and write 1280x720 PNGs + a side-by-side comparison to projects/<slug>/out/
set -euo pipefail
SLUG=${1:?usage: make_thumbs.sh <video-slug> [new]}
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
STUDIO="$(cd "$SKILL/../../../aitrends-2d-studio" && pwd)"
VID="$STUDIO/projects/$SLUG"; T="$STUDIO/projects/$SLUG-thumbs"
if [ "${2:-}" = "new" ]; then
  [ -d "$VID" ] || { echo "no video project $VID"; exit 1; }
  [ -e "$T" ] && { echo "$T exists — edit it instead"; exit 1; }
  cp -r "$SKILL/template" "$T"
  cp "$VID/scenes/cast.js" "$T/scenes/_cast.js"
  cp "$VID/scenes/sets/places.js" "$T/scenes/places.js"
  echo "created $T — now write the 3 concepts in $T/scenes/thumb.js"; exit 0
fi
cd "$STUDIO"; export PW_CHROMIUM=${PW_CHROMIUM:-/opt/pw-browsers/chromium}
rm -rf "$T/build/stills"
node render.mjs --project "projects/$SLUG-thumbs" --stills 1,3,5 | grep -iE "error|wrote" || true
mkdir -p "$VID/out"; i=0
for s in 1s_1.00 3s_3.00 5s_5.00; do i=$((i+1))
  ffmpeg -loglevel error -y -i "$T/build/stills/$s.png" -vf scale=1280:720:flags=lanczos "$VID/out/thumb_$i.png"
done
ffmpeg -loglevel error -y -i "$VID/out/thumb_1.png" -i "$VID/out/thumb_2.png" -i "$VID/out/thumb_3.png" \
  -filter_complex "[0]scale=640:-1[a];[1]scale=640:-1[b];[2]scale=640:-1[c];[a][b][c]hstack=3" "$VID/out/thumbs_compare.png"
# phone-size check: how they look in a feed (~ 246 px wide)
ffmpeg -loglevel error -y -i "$VID/out/thumbs_compare.png" -vf scale=738:-1 "$T/build/phone_check.png"
echo "wrote $VID/out/thumb_1..3.png, thumbs_compare.png; phone check: $T/build/phone_check.png"
