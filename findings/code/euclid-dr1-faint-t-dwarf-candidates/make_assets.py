"""Skydex assets: candidate sheets (8 rows x VIS,Y,J,H,DES z,DES i; 6" cells), lead panel, and plot data."""
import sys, os, json, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); import cutouts
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
k = pd.read_csv(sys.argv[1]); B = ['VIS', 'Y', 'J', 'H', 'DES_Z', 'DES_I']; LAB = ['VIS', 'Y', 'J', 'H', 'DES z', 'DES i']
def st(im):
    if im is None or not np.isfinite(im).any(): return np.full((61, 61), np.nan)
    bg = np.nanmedian(im); s = 1.4826*np.nanmedian(np.abs(im-bg)) or 1
    return np.arcsinh((im-bg)/(2*s))
with ThreadPoolExecutor(6) as ex:
    C = list(ex.map(lambda r: cutouts.cutout(r.tileid, r.ra, r.dec, 30, B), [r for r in k.itertuples()]))
def sheet(rows, fn, title=None, scale=1.0):
    fig, ax = plt.subplots(len(rows), 6, figsize=(6*0.95*scale, len(rows)*1.0*scale), squeeze=False)
    for i, ri in enumerate(rows):
        for j, b in enumerate(B):
            a = ax[i, j]; im = C[ri].get(b, (None,))[0]
            a.imshow(st(im), origin='lower', cmap='gray_r', vmin=-1, vmax=4, interpolation='nearest')
            a.set_xticks([]); a.set_yticks([])
            a.plot([22, 26], [30, 30], color='#d00', lw=0.7); a.plot([30, 30], [34, 38], color='#d00', lw=0.7)
            if i == 0: a.set_title(LAB[j], fontsize=7, pad=2)
        ax[i, 0].set_ylabel(f"No. {k.no[ri]}", fontsize=6.5)
    plt.subplots_adjust(left=0.06, right=0.995, top=0.97 if len(rows) > 1 else 0.85, bottom=0.005, wspace=0.03, hspace=0.04)
    fig.savefig('/tmp/_s.png', dpi=120); plt.close(fig)
    im = Image.open('/tmp/_s.png').convert('RGB'); im.thumbnail((720, 1000))
    for q in (85, 75, 65, 55):
        im.save(fn, 'WEBP', quality=q)
        if os.path.getsize(fn) < 150_000: break
for s in range(0, len(k), 8):
    sheet(list(range(s, min(len(k), s+8))), f'{OUT}/sheet_{s//8+1:02d}.webp')
lead = int(sys.argv[3]) - 1
sheet([lead], f'{OUT}/lead.webp', scale=1.6)
print('ok', sorted(os.listdir(OUT)), [os.path.getsize(f'{OUT}/{f}') for f in sorted(os.listdir(OUT))])
