# stills.sh <name> <from li> <to li> : one picture per shot -> scratch/<name>.png
S=/tmp/claude-0/s/150813256647/scratchpad; rm -rf $S/$1; export NODE_PATH=$(npm root -g)
T=$(python3 -c "
import json;F=json.load(open('film2.json'));print(','.join('%.2f'%(s['t']+.8*(s['e']-s['t'])) for s in F['s'] if $2<=s['li']<=$3))")
W=2 node render2.js $S/$1 0 0 $T && ../../venv/bin/python sheet.py $S/$1 $S/$1.png 8
