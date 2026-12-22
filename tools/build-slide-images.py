"""Build the showcase images for the homepage carousel from the reference catalogue pdf/NATO 1.pdf.

The client asked for this catalogue's product photos. The PDF itself stays local (git-ignored); only the
finished WebP files are committed. For each slide in SLIDES:

  assets/images/products/slides/<key>-hero.webp     the large insert of that page, lightly sharpened, as a plain
                                                    cut-out. The page turns it into a rotatable 3D insert (.i3d)
  assets/images/products/slides/<key>-1..n.webp     the small inserts of that page, in page order, enlarged 2x
                                                    (shown in the row under the 3D insert)

"Rework" is deliberately conservative: resampling, mild unsharp mask and a touch of contrast only. Nothing is
painted or regenerated, so the markings on the inserts (SF, 40, M, MM1 ...) stay exactly as photographed.

Run from the project folder:   python tools/build-slide-images.py [key ...]   (needs PyMuPDF, Pillow, numpy)
To add a slide: list the page's images with page.get_images(full=True) / page.get_image_rects(xref), add an entry
below, run this, then add { hero, strip } for that family in PC_FAMILY (tools/build-pages.js) and rebuild the pages.
"""
import io
import os
import sys
import pymupdf
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PDF = os.path.join(ROOT, 'pdf', 'NATO 1.pdf')
OUT = os.path.join(ROOT, 'assets', 'images', 'products', 'slides')

# page: 1-based PDF page. hero / small: (image xref, soft-mask xref), or (page, xref, soft-mask) for an image on
# another page. hero_scale: enlarge the hero (small sources). rotate_small: tilt the small images (deg, counter-clockwise).
# The hero is never tilted here: a tilted flat image breaks the 3D solid (its back face would cross the front like an X).
# Tilt the 3D insert on the page instead (`tilt` in PC_FAMILY).
# small_fit: scale each small image so its longest side is this many px (default: just enlarge 2x).
SLIDES = {
    'cermet': {  # page 26 "Cermet": TNGG-style cermet insert (own transparency); small row = the 3 x 2 grid, row by row
        'page': 26, 'hero': (821, 822), 'hero_scale': 1,
        'small': [(831, 832), (835, 836), (833, 834), (824, 825), (826, 827), (828, 829)],
    },
    'threading': {  # page 66 "Threading inserts": small row = the seven inserts of the page, top row then bottom row.
                    # No hero: the page's big insert is only a soft 1131px photo, so the site uses Duratec's own NZ6130
                    # threading insert photo (products/grades/nz6130-er.webp) as the 3D insert instead.
        'page': 66, 'hero': None,
        'small': [(5592, 5593), (5594, 5595), (5596, 5597), (5590, 5591), (5588, 5589), (5586, 5587), (5584, 5585)],
    },
    'drilling': {  # page 64 "Drilling inserts": the big inserts are part of the full-page photo (no transparency), so the
                   # hero is cut out of that photo (hero_photo: image xref, crop box in image px, brightness threshold,
                   # clip polygons in crop px). Left WCMX insert; the clip removes the floor shadow under its dark flank.
                   # Small row = the six inserts of the left column, top to bottom.
        'page': 64, 'hero_photo': (5538, (540, 770, 1770, 2010), 196,
                                   [[(1172, 1030), (1240, 1030), (1240, 1250), (985, 1250), (1005, 1212), (1060, 1182),
                                     (1110, 1142), (1140, 1106), (1165, 1066)]]),
        'small': [(5541, 5542), (5539, 5540), (5543, 5544), (5545, 5546), (5547, 5548), (5549, 5550)],
    },
    'grooving': {  # page 56 "Parting & grooving": the four double-ended inserts are cut off by the page edge there, but
                   # the embedded images are complete (only the 4th, MGMN-TF, is half; its full picture is on page 57).
                   # Hero = the large grey insert, upright (the page tilts it 30 deg in 3D, like page 56). Small row =
                   # the other complete inserts of pages 56 + 57, tilted 30 deg like the page.
        'page': 56, 'hero': (5359, 5360), 'hero_scale': 1, 'rotate_small': 30, 'small_fit': 300,
        'small': [(56, 5375, 5376), (56, 5367, 5368), (57, 5405, 5406), (57, 5401, 5402),
                  (57, 5429, 5430), (57, 5410, 5411), (57, 5423, 5424), (57, 5420, 5421)],
    },
    'turning': {  # page 8 "Turning inserts": purple SF insert; small row = stainless series (top row), then steel series
        'page': 8, 'hero': (381, 382), 'hero_scale': 1,
        'small': [(387, 388), (383, 384), (389, 390), (391, 392), (393, 394), (395, 396), (385, 386), (398, 399)],
    },
    'milling': {  # page 39 "Milling inserts": HNMX insert; small row = the 3 x 2 grid, row by row
        'page': 39, 'hero': (1033, 1034), 'hero_scale': 1.5,
        'small': [(1051, 1052), (1058, 1059), (1049, 1050), (1056, 1057), (1047, 1048), (1054, 1055)],
    },
}


def extract(doc, xref, smask):
    rgb = Image.open(io.BytesIO(doc.extract_image(xref)['image'])).convert('RGB')
    alpha = Image.open(io.BytesIO(doc.extract_image(smask)['image'])).convert('L').resize(rgb.size)
    rgb.putalpha(alpha)
    return rgb.crop(rgb.getbbox())


def polish(im, sharpen=(1.2, 55, 2), contrast=1.04):
    """Mild clean-up that keeps every marking: contrast + unsharp mask on the colour channels only."""
    rgb, a = im.convert('RGB'), im.getchannel('A')
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=sharpen[0], percent=sharpen[1], threshold=sharpen[2]))
    rgb.putalpha(a)
    return rgb


def _grow(m, n):    # binary dilation by n px (repeated 3x3 max: fast, all in C)
    for _ in range(n):
        m = m.filter(ImageFilter.MaxFilter(3))
    return m


def _shrink(m, n):  # binary erosion by n px
    for _ in range(n):
        m = m.filter(ImageFilter.MinFilter(3))
    return m


def _fill_small_holes(mask, keep_frac=.02, scale=2):
    """Fill gaps enclosed by the insert (highlights read as background, small marks); keep big ones open (the
    through-hole). Works on a 1/scale copy, so the flood fills stay fast."""
    small = mask.resize((mask.width // scale, mask.height // scale), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    w, h = small.size
    outside = small.copy()
    for xy in [(x, 0) for x in range(0, w, 8)] + [(x, h - 1) for x in range(0, w, 8)] +               [(0, y) for y in range(0, h, 8)] + [(w - 1, y) for y in range(0, h, 8)]:
        if outside.getpixel(xy) == 0:
            ImageDraw.floodfill(outside, xy, 64)                         # background reachable from the border
    holes = np.asarray(outside) == 0                                     # enclosed gaps
    fill = np.zeros_like(holes)
    area = (np.asarray(small) == 255).sum()
    while holes.any():
        y, x = np.argwhere(holes)[0]
        g = Image.fromarray((holes * 255).astype(np.uint8)).copy(); ImageDraw.floodfill(g, (int(x), int(y)), 128)
        comp = np.asarray(g) == 128
        if comp.sum() < area * keep_frac:
            fill |= comp
        holes &= ~comp
    fill = Image.fromarray((fill * 255).astype(np.uint8)).resize(mask.size, Image.NEAREST)
    return _grow(fill, scale)                                            # cover the gap edges at full size


def _box_blur(a, r):  # mean over a (2r+1)^2 window (numpy, edge-padded)
    k = 2 * r + 1
    c = np.pad(np.pad(a, r, mode='edge').cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def _keep_main(mask, seed, scale=2):
    """Keep only the part of the mask connected to `seed` (drops detached specks). Flood fill on a 1/scale copy."""
    small = mask.resize((mask.width // scale, mask.height // scale), Image.BOX).point(lambda v: 255 if v > 0 else 0)
    ImageDraw.floodfill(small, (seed[0] // scale, seed[1] // scale), 128)
    main = _grow(small.point(lambda v: 255 if v == 128 else 0).resize(mask.size, Image.NEAREST), scale)
    return Image.fromarray(np.minimum(np.asarray(mask), np.asarray(main)))


def cutout(doc, xref, box, thresh, clips=(), opts=None, open_px=4, margin=14):
    """Cut an insert out of a photo on a light, plain background (no AI, no repainting):
    `thresh` gives a rough shape; the background brightness is then estimated around it (it varies across the photo
    and is brighter seen through the hole), and a pixel belongs to the insert when it is at least `margin` darker than
    the background there (this keeps bright highlights on the insert). An opening (shrink, then grow) drops floor specks; `clips` (polygons, crop px)
    remove what touches the insert but isn't it (its floor shadow); opts['tint']: also count a pixel as insert when its
    colour is warmer than this (red minus blue, smoothed), for bright faces on a bluish background; opts['edge_px']:
    how far the outline is pulled in (default 3); small enclosed gaps are filled, the through-hole stays
    open; the outline is smoothed, pulled in 3px and softened, so no light fringe of the background shows."""
    photo = Image.open(io.BytesIO(doc.extract_image(xref)['image'])).convert('RGB').crop(box)
    lum = (np.asarray(photo).astype(np.float32) @ np.array([.299, .587, .114], np.float32)).astype(np.float64)
    rough = np.asarray(_grow(Image.fromarray(((lum < thresh) * 255).astype(np.uint8)), 22)) > 0
    w = (~rough).astype(np.float64)
    bg = _box_blur(lum * w, 60) / np.maximum(_box_blur(w, 60), 1e-6)    # local background brightness
    bg[_box_blur(w, 60) < .02] = np.median(lum[~rough])                 # deep inside the insert: no samples
    ins = lum < bg - margin
    opts = opts or {}
    if 'tint' in opts:
        rgb = np.asarray(photo).astype(np.float64)
        ins |= _box_blur(rgb[..., 0] - rgb[..., 2], 2) > opts['tint']
    m = Image.fromarray((ins * 255).astype(np.uint8))
    m = _grow(_shrink(m, open_px), open_px)
    for poly in clips:
        ImageDraw.Draw(m).polygon(poly, fill=0)
    seed = tuple(int(v) for v in np.unravel_index(np.argmin(lum), lum.shape)[::-1])   # darkest pixel = on the insert
    m = _keep_main(m, seed)
    m = Image.fromarray(np.maximum(np.asarray(m), np.asarray(_fill_small_holes(m))))
    m = m.filter(ImageFilter.GaussianBlur(7)).point(lambda v: 255 if v > 127 else 0)   # smooth ragged edges and jogs
    alpha = _shrink(m, opts.get('edge_px', 3)).filter(ImageFilter.GaussianBlur(1.1))   # pull the outline in 3px: no light rim of the floor
    photo.putalpha(alpha)
    return photo.crop(photo.getbbox())


def enlarge(im, f):
    return im if f == 1 else im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)


def tilt(im, deg):
    if not deg:
        return im
    im = im.rotate(deg, resample=Image.BICUBIC, expand=True)
    return im.crop(im.getbbox())


def fit(im, longest):
    return enlarge(im, longest / max(im.size))


def save(im, name, q=92):
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, name)
    im.save(dst, 'WEBP', quality=q, method=6)
    print('wrote', os.path.relpath(dst, ROOT), im.size, round(os.path.getsize(dst) / 1024), 'KB')


def build(doc, key, cfg):
    ref = lambda r: r if len(r) == 3 else (cfg['page'],) + tuple(r)
    heroes = [ref(cfg['hero'])] if cfg.get('hero') else [(cfg['page'], cfg['hero_photo'][0], 0)] if 'hero_photo' in cfg else []
    for pg, x, m in heroes + [ref(r) for r in cfg['small']]:
        assert x in {img[0] for img in doc[pg - 1].get_images(full=True)},             f'{key}: xref {x} not on page {pg}: the PDF changed, re-check the xrefs'
    deg = cfg.get('rotate_small', 0)
    if 'hero_photo' in cfg:
        hero = cutout(doc, *cfg['hero_photo'])
    elif cfg.get('hero'):
        _, x, m = ref(cfg['hero'])
        hero = extract(doc, x, m)
    else:
        hero = None   # this slide's 3D insert uses another image (see PC_FAMILY)
    if hero is not None:
        save(polish(enlarge(hero, cfg.get('hero_scale', 1))), f'{key}-hero.webp')
    for i, r in enumerate(cfg['small'], 1):
        _, x, m = ref(r)
        im = extract(doc, x, m)
        im = fit(im, cfg['small_fit'] * 1.0) if cfg.get('small_fit') else enlarge(im, 2)
        save(polish(tilt(im, deg), sharpen=(1.6, 70, 1), contrast=1.05), f'{key}-{i}.webp')


def main():
    doc = pymupdf.open(PDF)
    keys = sys.argv[1:] or list(SLIDES)
    for key in keys:
        build(doc, key, SLIDES[key])


main()
