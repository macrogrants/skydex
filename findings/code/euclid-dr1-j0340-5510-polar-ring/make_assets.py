"""Skydex assets for the verified odd-galaxy candidates.

For each target: a 512x512 Euclid DR1 MER colour cutout (H red, Y green, VIS blue; asinh; north up, east left)
and a 3x3 panel figure (Euclid VIS/Y/J/H, the DES g/r/i/z images resampled onto the
MER grid, and the Legacy Survey DR10 grz colour image) that shows which features appear in which instrument.

Usage: python3 -I make_assets.py <dir holding euclid_cut.py> <out dir>
Reads public data only: IRSA S3 Euclid DR1 MER BGSUB mosaics (HTTP range reads, via euclid_cut.py) and the
Legacy Survey viewer cutout service.
"""
import io, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, sys.argv[1])
import euclid_cut as E  # noqa: E402

OUT = sys.argv[2]
FOV = 40.0  # arcsec
NPX = int(FOV / 0.1)  # MER grid is 0.1"/px
TARGETS = {  # id: (tile, ra, dec)
    'W5036': (102015164, 55.1060537, -55.1683437),
}


def stretch(a, lo=20, hi=99.7, soft=30.0):
    a = np.nan_to_num(np.asarray(a, float))
    bg, h = np.percentile(a, lo), np.percentile(a, hi)
    s = max((h - bg) / soft, 1e-9)
    return np.clip(np.arcsinh((a - bg) / s) / np.arcsinh((h - bg) / s), 0, 1)


def bands(tile, ra, dec):
    out = {}
    for b in ('VIS', 'NIR-Y', 'NIR-J', 'NIR-H', 'DES-G', 'DES-R', 'DES-I', 'DES-Z'):
        a, _ = E.cutout(tile, ra, dec, NPX, b)
        out[b] = a
    return out


def colour(bd, px=512):
    rgb = np.dstack([stretch(bd[b]) for b in ('NIR-H', 'NIR-Y', 'VIS')])[::-1]  # rows flipped: north up; MER CD1_1<0 so east is left
    return Image.fromarray((rgb * 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)


def legacy(ra, dec, px=160):
    url = f'https://www.legacysurvey.org/viewer/cutout.jpg?ra={ra}&dec={dec}&layer=ls-dr10&pixscale={FOV / px:.4f}&size={px}'
    return Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=120).read())).convert('RGB')


def save_webp(img, path, limit=150_000):
    for q in (82, 76, 70, 62, 55):
        img.save(path, 'WEBP', quality=q, method=6)
        if os.path.getsize(path) <= limit:
            return q
    raise RuntimeError('cannot compress ' + path)


def panel(bd, ls, path, tile_px=220):
    names = [('VIS', 'Euclid VIS'), ('NIR-Y', 'Euclid Y'), ('NIR-J', 'Euclid J'), ('NIR-H', 'Euclid H'),
             ('DES-G', 'DES g (MER)'), ('DES-R', 'DES r (MER)'), ('DES-I', 'DES i (MER)'), ('DES-Z', 'DES z (MER)')]
    im = Image.new('RGB', (3 * tile_px, 3 * (tile_px + 16)), (0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (b, lab) in enumerate(names + [(None, 'Legacy Survey DR10 grz')]):
        x, y = (i % 3) * tile_px, (i // 3) * (tile_px + 16)
        t = ls.resize((tile_px, tile_px), Image.LANCZOS) if b is None else \
            Image.fromarray((stretch(bd[b]) * 255).astype(np.uint8)[::-1]).resize((tile_px, tile_px), Image.LANCZOS).convert('RGB')
        im.paste(t, (x, y + 16)); d.text((x + 3, y + 2), f'{lab} · 40"', fill=(255, 255, 255))
    return save_webp(im, path)


if __name__ == '__main__':
    only = sys.argv[3:]  # optional subset of target ids
    for tid, (tile, ra, dec) in TARGETS.items():
        if only and tid not in only:
            continue
        os.makedirs(os.path.join(OUT, tid), exist_ok=True)
        bd = bands(tile, ra, dec)
        q = save_webp(colour(bd), os.path.join(OUT, tid, 'cutout.webp'))
        print(tid, 'cutout q', q, os.path.getsize(os.path.join(OUT, tid, 'cutout.webp')))
        ls = legacy(ra, dec)
        ls.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, tid, 'legacy_dr10.webp'), 'WEBP', quality=80, method=6)
        if tid in ('D128', 'W5036'):
            q = panel(bd, ls, os.path.join(OUT, tid, 'bands.webp'))
            print(tid, 'bands q', q, os.path.getsize(os.path.join(OUT, tid, 'bands.webp')))
