"""Build the two product groups for slide 1 of the homepage carousel.

Writes assets/images/products/banner/banner-left.webp and banner-right.webp:
Duratec's own transparent cut-outs, arranged so they stand on a glossy floor, with soft contact
shadows and a fading floor reflection, in the style of the client's reference banner (tall tools
behind, inserts in front). The page places them on both sides of the heading (see .pc-cluster in swiss.css).

Run from the project folder:   python tools/build-banner.py   (needs Pillow + numpy)
Edit LEFT / RIGHT below to move, resize or swap pieces, then run it again.

Canvas: W x H pixels; the floor line is at FLOOR (px from the top) = 80% of the height (keep in sync with --floor in swiss.css). Everything below FLOOR is reflection.
Piece: (file under assets/images/products/, height in px, centre x in px, bottom y in px, rotate deg CCW)
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'assets', 'images', 'products')
OUT = os.path.join(SRC, 'banner')
W, H, FLOOR = 1400, 1200, 960

# Drawn back to front. Rotation is applied before scaling; the image is then trimmed to its pixels.
LEFT = [
    ('grades/nz6130-er.webp',        470, 300, FLOOR - 60, 10),      # large threading insert, behind the row
    ('cutouts/drilling-family.webp', 900, 640, FLOOR, 60.6),        # U-drill standing upright (tip down)
    ('grades/nz3308-ir.webp',        250, 190, FLOOR + 6, -4),       # threading inserts in front
    ('cutouts/milling-family.webp',  230, 640, FLOOR + 14, 0),       # row of milling inserts on the floor
    ('turning-grades/steel-cnmg.webp', 430, 1110, FLOOR + 10, -8),   # big insert closest to the heading
]
RIGHT = [
    ('turning-grades/ss-hero.webp',   560, 930, FLOOR - 2, 6),       # large purple insert, behind
    ('turning-grades/st-dcmt.webp',   250, 520, FLOOR - 230, -18),   # gold rhombus, raised (leans on the back piece)
    ('grades/nz6530-a.webp',          330, 360, FLOOR + 6, -6),      # rainbow thread-milling insert
    ('cutouts/milling-inserts.webp',  250, 700, FLOOR + 12, 4),      # copper octagon
    ('grades/t60-spmt-pd.webp',       270, 1210, FLOOR + 14, -6),    # gold-bronze square
    ('turning-grades/st-tcmt.webp',   200, 1000, FLOOR + 20, 10),    # small triangle, front
]


def load(path, height, rot):
    im = Image.open(os.path.join(SRC, path)).convert('RGBA')
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox())
    w = round(im.width * height / im.height)
    return im.resize((w, height), Image.LANCZOS)


def compose(pieces, name):
    scene = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shadows = Image.new('L', (W, H), 0)
    placed = []
    for path, h, cx, by, rot in pieces:
        im = load(path, h, rot)
        x, y = round(cx - im.width / 2), round(by - im.height)
        placed.append((im, x, y))
        # contact shadow: a soft ellipse under the footprint
        d = ImageDraw.Draw(shadows)
        sw = im.width * .42
        d.ellipse([cx - sw, by - 14, cx + sw, by + 16], fill=120)

    shadows = shadows.filter(ImageFilter.GaussianBlur(16))
    shadow_rgba = Image.new('RGBA', (W, H), (28, 36, 44, 0))
    shadow_rgba.putalpha(shadows)

    # reflection: each piece mirrored around its own floor contact, faded and slightly blurred
    refl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for im, x, y in placed:
        m = im.transpose(Image.FLIP_TOP_BOTTOM)
        refl.alpha_composite(m, (x, y + im.height))  # mirrored just below its floor contact
    refl = refl.filter(ImageFilter.GaussianBlur(2.2))
    a = np.array(refl).astype(np.float32)
    fade = np.zeros(H, np.float32)
    span = H - FLOOR
    fade[FLOOR:] = np.clip(1 - (np.arange(span) / (span * .75)), 0, 1) ** 1.6 * .32
    a[:, :, 3] *= fade[:, None]
    refl = Image.fromarray(a.astype(np.uint8))

    for im, x, y in placed:
        scene.alpha_composite(im, (x, y))
    # pieces never extend below the floor in the scene layer (reflection handles that)
    s = np.array(scene)
    s[FLOOR + 22:, :, 3] = 0
    scene = Image.fromarray(s)

    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(refl)
    out.alpha_composite(shadow_rgba)
    out.alpha_composite(scene)
    # trim left/right only, so the floor stays at FLOOR / H of the image height in both files (CSS relies on it)
    l, _, r, _ = out.getbbox()
    out = out.crop((l, 0, r, H))
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, name)
    out.save(dst, 'WEBP', quality=88, method=6)
    print('wrote', os.path.relpath(dst, ROOT), out.size, round(os.path.getsize(dst) / 1024), 'KB')


compose(LEFT, 'banner-left.webp')
compose(RIGHT, 'banner-right.webp')
