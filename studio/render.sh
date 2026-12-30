#!/usr/bin/env bash
# render.sh <reel folder> stills t=1.2,3.4   small quick pictures of these seconds
# render.sh <reel folder> draft              every second frame, small, then preview.mp4 (a few minutes)
# render.sh <reel folder> final              every frame at 720x1280 (about an hour for 30 s on 4 cores: run it in the background)
# render.sh <reel folder> video              captions + sound + two-pass encode -> <reel>/<name>.mp4
set -e; cd "$(dirname "$0")"; R="${1%/}"; M="$2"; PY=venv/bin/python; J="${JOBS:-$(getconf _NPROCESSORS_ONLN)}"; [ "$J" -gt 8 ] && J=8
F=$($PY -c "import json,sys;print(round(json.load(open(sys.argv[1]+'/timeline.json'))['total']*24))" "$R")
go() { # quality, folder, step: workers take slices of 40 frames
  export R_THREADS=1; seq 0 40 $((F-1)) | xargs -P"$J" -I{} sh -c "$PY engine/film.py $1 $R $R/$2 {}-\$(({}+40)):$3 > $R/$2_{}.log 2>&1 || echo 'slice {} failed, see $R/$2_{}.log'"; }
case "$M" in
  stills) $PY engine/film.py draft "$R" "$R/stills" "$3" 2>&1 | grep -v CUEW | grep -E "^F |Error|, line" || true;;
  draft) rm -rf "$R/draft"; go draft draft 2; $PY tools/sound.py "$R"; $PY tools/comp.py "$R" "$R/draft" "$R/preview.mp4" 2; echo "$R/preview.mp4";;
  final) go final final 1; $PY tools/check.py "$R" "$R/final"; echo done > "$R/final.done";;
  video) $PY tools/sound.py "$R"; $PY tools/comp.py "$R" "$R/final" "$R/master.mp4"; O="$R/$(basename "$R").mp4"; C="-c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -b:v 6M -maxrate 12M -bufsize 16M -colorspace bt709 -color_primaries bt709 -color_trc bt709"
    ffmpeg -y -v error -i "$R/master.mp4" $C -pass 1 -passlogfile "$R/p2" -an -f mp4 /dev/null; ffmpeg -y -v error -i "$R/master.mp4" $C -pass 2 -passlogfile "$R/p2" -c:a copy -movflags +faststart "$O"; rm -f "$R"/p2*; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration,size -of compact "$O"; echo "$O";;
  *) sed -n 2,6p "$0"; exit 1;;
esac
