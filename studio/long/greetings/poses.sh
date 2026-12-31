# every character in every pose, 4 processes
cd "$(dirname "$0")/../.."; O=long/greetings/cut; mkdir -p $O
P(){ w=$1; k=$2; shift 2; venv/bin/python tools/cutout.py $O \
 "$k.smile:{\"who\":\"$w\",\"m\":\"smile\"}" "$k.grin:{\"who\":\"$w\",\"m\":\"grin\",\"arms\":{\"-1\":[-0.55,-0.45,1.55],\"1\":[0.55,-0.45,1.55]}}" \
 "$k.shock:{\"who\":\"$w\",\"m\":\"shock\",\"brow\":[0.06,8],\"arms\":{\"-1\":[-0.60,-0.40,2.40],\"1\":[0.60,-0.40,2.40]}}" \
 "$k.sad:{\"who\":\"$w\",\"m\":\"sad\",\"brow\":[0.02,16],\"gaze\":[0,-12],\"pitch\":-6}" \
 "$k.wave:{\"who\":\"$w\",\"m\":\"grin\",\"roll\":6,\"arms\":{\"-1\":[-0.42,-0.1,1.2],\"1\":[0.85,-0.25,2.75]}}" \
 "$k.up:{\"who\":\"$w\",\"m\":\"a\",\"arms\":{\"-1\":[-0.75,-0.2,2.85],\"1\":[0.75,-0.2,2.85]}}" \
 "$k.think:{\"who\":\"$w\",\"m\":\"shut\",\"gaze\":[14,16],\"yaw\":12,\"roll\":-7,\"brow\":[0.04,0],\"arms\":{\"-1\":[-0.42,-0.1,1.2],\"1\":[0.16,-0.62,1.92]}}" \
 "$k.point:{\"who\":\"$w\",\"m\":\"e1\",\"gaze\":[14,0],\"yaw\":16,\"arms\":{\"-1\":[-0.42,-0.1,1.2],\"1\":[1.15,-0.45,2.1]}}" \
 "$k.kiss:{\"who\":\"$w\",\"a\":80,\"m\":\"o2\",\"blink\":1,\"lean\":8}" 2>&1 | grep -E "Error" | grep -v CUEW; }
P aziz T & P malika L & P examiner B & P ona N & wait
