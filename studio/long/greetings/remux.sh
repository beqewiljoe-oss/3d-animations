#!/bin/bash
# new sound on finished pictures: bash remux.sh <scratch folder>   (run sound.py first)
cd "$(dirname "$0")"; A="volume=1.6dB,aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=0,aresample=48000"
for x in "greetings 320k" "greetings-youtube 256k" "greetings-phone 112k"; do set -- $x "$1"; f=$1
 ffmpeg -v error -y -i $f.mp4 -i audio.wav -map 0:v -map 1:a -c:v copy -af "$A" -c:a aac -b:a $2 -shortest -movflags +faststart ${TMPDIR:-/tmp}/remux_$f.mp4 && mv ${TMPDIR:-/tmp}/remux_$f.mp4 $f.mp4; ls -la $f.mp4; done
