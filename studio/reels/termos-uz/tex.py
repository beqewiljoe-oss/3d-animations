"""Pictures for this reel (run once: venv/bin/python <reel>/tex.py). Replace by real screens of your product when you have one."""
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(H + '/tex', exist_ok=True); f = lambda s: ImageFont.truetype(os.path.join(H, '../../assets/font.ttf'), s)
for n, p, c in (('low', 1, '#ff3b2f'), ('ok', 78, '#2fd27a')):
    im = Image.new('RGB', (1170, 1992), '#0b1024'); d = ImageDraw.Draw(im); d.rounded_rectangle((235, 760, 885, 1110), 70, outline='#e8ecff', width=22); d.rounded_rectangle((905, 870, 945, 1000), 18, fill='#e8ecff'); d.rounded_rectangle((275, 800, 275 + max(60, 5.7 * p), 1070), 40, fill=c)
    d.text((585, 1290), f'{p}%', font=f(230), fill=c, anchor='mm'); im.save(f'{H}/tex/{n}.png')
