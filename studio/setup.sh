#!/usr/bin/env bash
# setup.sh <studio folder>: copies the engine there, installs Blender (as a Python module), builds the sounds and the characters.
# Safe to run again: it skips what is done. About 3 minutes and 1.5 GB of disk. Needs Linux or macOS on x86-64/arm64 and Python 3.13.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; W="${1:?usage: setup.sh <studio folder>}"; mkdir -p "$W/reels"; W="$(cd "$W" && pwd)"
[ "$HERE" = "$W" ] || { cp -rn "$HERE/engine" "$HERE/tools" "$HERE/../assets" "$W/" 2>/dev/null || true; cp "$HERE"/*.sh "$W/"; }
cd "$W"; for f in CHANNEL IDEAS; do [ -f $f.md ] || cp assets/$f.md .; done; SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
if ! command -v ffmpeg >/dev/null; then
  if command -v apt-get >/dev/null; then $SUDO apt-get update -qq && $SUDO apt-get install -y -qq ffmpeg; else echo "Install ffmpeg first (macOS: brew install ffmpeg)"; exit 1; fi
fi
if [ ! -x venv/bin/python ]; then
  if command -v python3.13 >/dev/null; then python3.13 -m venv venv; elif command -v uv >/dev/null; then uv venv --seed --python 3.13 venv; else pip install -q uv && uv venv --seed --python 3.13 venv; fi
fi
venv/bin/python -c "import bpy, skimage, scipy, soundfile, requests, PIL" 2>/dev/null || venv/bin/pip install -q --disable-pip-version-check "bpy==5.3.1" "numpy>=2.2,<3" scipy scikit-image pillow soundfile requests
if ! venv/bin/python -c "import bpy" 2>/dev/null && command -v apt-get >/dev/null; then   # system libraries Blender wants even without a screen
  $SUDO apt-get update -qq; $SUDO apt-get install -y -qq libx11-6 libxrender1 libxfixes3 libxi6 libxkbcommon0 libxext6 libsm6 libice6 libgl1 libegl1
fi
venv/bin/python -c "import bpy; print('Blender', bpy.app.version_string)"
[ -f sfx/index.json ] || venv/bin/python tools/sfx.py sfx >/dev/null
venv/bin/python engine/cast.py ${CASTLIST:-} | grep -v ": there" || true
printf 'venv/\ncast/\nsfx/\n__pycache__/\nreels/*/draft/\nreels/*/final/\nreels/*/stills/\nreels/*/master.mp4\nreels/*/small.mp4\nreels/*/vo/mix.wav\ntools/gem_usage.json\n' > .gitignore
(cd tools; python3 -c "import gem; print('Gemini key: works' if gem.key_ok() else 'Gemini key: not working yet (see step 2 in SKILL.md; pictures can be drafted without it)')" 2>/dev/null) || echo "Gemini key: could not be checked"
python3 -c "import torch, torchaudio" 2>/dev/null && echo "Exact word times: ready" || echo "Exact word times: optional, install with: venv/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu"
echo "Studio ready: $W"
