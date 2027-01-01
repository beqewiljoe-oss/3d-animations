#!/bin/bash
# v2 film (real photos and clips), 24 pictures a second, pieces of 50 s; finished pieces are kept, so use a NEW folder after changes. bash full2.sh <work folder> [pieces to redo]
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); O=$1; mkdir -p $O; T=$(python3 -c "import json,math;print(math.ceil(json.load(open('film2.json'))['total']*24))"); shift; for p in "$@"; do rm -f $O/p$p.mp4; done
for ((a=0,i=100;a<T;a+=1200,i++)); do [ -f $O/p$i.mp4 ] && continue; rm -rf $O/f; b=$((a+1200)); W=4 node render2.js $O/f $a $b || exit 1
 n=$(ls $O/f/*.jpg | wc -l); w=$((T-a<1200?T-a:1200)); [ $n -eq $w ] || { echo "piece $i: $n of $w frames, stopped"; exit 1; }
 ffmpeg -v error -y -framerate 24 -start_number $a -i $O/f/%05d.jpg -c:v libx264 -preset medium -crf 23 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -color_range tv -vf scale=in_range=pc:out_range=tv $O/t.mp4 && mv $O/t.mp4 $O/p$i.mp4; echo "piece $i: $(du -h $O/p$i.mp4 | cut -f1), $(date +%T)"; done
rm -rf $O/f; ls $O/p1*.mp4 | sed "s/.*/file '&'/" > $O/list; ffmpeg -v error -y -f concat -safe 0 -i $O/list -i audio.wav -map 0:v -map 1:a -c:v copy -af volume=1.6dB,aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=0,aresample=48000 -c:a aac -b:a 320k -shortest -movflags +faststart greetings.mp4; ls -la greetings.mp4
