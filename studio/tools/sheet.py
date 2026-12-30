"""Contact sheet of frames or of a video:  python tools/sheet.py <folder | video.mp4> <out.png> [columns=8] [width=180] [every n-th frame=1; for a video: seconds=1]"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw
d, o = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8; w = int(sys.argv[4]) if len(sys.argv) > 4 else 180; ev = float(sys.argv[5]) if len(sys.argv) > 5 else 1; h = w * 16 // 9
if os.path.isdir(d): F = [(int(os.path.basename(f)[:-4]) / 24, f) for f in sorted(glob.glob(d + '/*.png'))[::int(ev)]]
else: t = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-i', d, '-vf', f'fps=1/{ev},scale={w}:-1', f'{t}/%04d.png'], check=True); F = [((i + .5) * ev, f) for i, f in enumerate(sorted(glob.glob(t + '/*.png')))]
im = Image.new('RGB', (n * w, -(-len(F) // n) * h))
for i, (t, f) in enumerate(F): a = Image.open(f).convert('RGB').resize((w, h)); ImageDraw.Draw(a).text((4, 4), f'{t:.1f}', fill='white'); im.paste(a, (i % n * w, i // n * h))
im.save(o); print(o, im.size, len(F), 'frames')
