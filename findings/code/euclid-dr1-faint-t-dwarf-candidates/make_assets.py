"""Skydex assets, 512 x 512 px WebP: candidate sheets (8 rows x VIS, Y, J, H, DES z, DES i; 6" cells) and a lead panel (2 x 3)."""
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
def save512(fig, fn):
    """Render to exactly 512 x 512 px (Skydex cutout size), WebP under 150 KB."""
    fig.savefig('/tmp/_s.png', dpi=100); plt.close(fig)
    im = Image.open('/tmp/_s.png').convert('RGB')
    if im.size != (512, 512):
        im.thumbnail((512, 512)); bg = Image.new('RGB', (512, 512), 'white'); bg.paste(im, ((512 - im.size[0]) // 2, (512 - im.size[1]) // 2)); im = bg
    for q in (90, 82, 75, 65):
        im.save(fn, 'WEBP', quality=q)
        if os.path.getsize(fn) < 150_000: break
def panel(a, im, lab=None, ylab=None, fs=7):
    a.imshow(st(im), origin='lower', cmap='gray_r', vmin=-1, vmax=4, interpolation='nearest')
    a.set_xticks([]); a.set_yticks([])
    a.plot([22, 26], [30, 30], color='#d00', lw=0.8); a.plot([30, 30], [34, 38], color='#d00', lw=0.8)
    if lab: a.set_title(lab, fontsize=fs, pad=2)
    if ylab: a.set_ylabel(ylab, fontsize=fs - 0.5)
def sheet(rows, fn):
    fig, ax = plt.subplots(8, 6, figsize=(5.12, 5.12), squeeze=False)
    for i in range(8):
        for j, b in enumerate(B):
            a = ax[i, j]
            if i < len(rows): panel(a, C[rows[i]].get(b, (None,))[0], LAB[j] if i == 0 else None, f"No. {k.no[rows[i]]}" if j == 0 else None, fs=6.5)
            else: a.axis('off')
    plt.subplots_adjust(left=0.07, right=0.995, top=0.965, bottom=0.005, wspace=0.03, hspace=0.04)
    save512(fig, fn)
def lead_panel(ri, fn):
    fig, ax = plt.subplots(2, 3, figsize=(5.12, 5.12))
    for j, b in enumerate(B): panel(ax.flat[j], C[ri].get(b, (None,))[0], LAB[j], fs=10)
    fig.suptitle(f"No. {k.no[ri]}", fontsize=10, y=0.985)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.08, wspace=0.04, hspace=0.12)
    save512(fig, fn)
for s in range(0, len(k), 8):
    sheet(list(range(s, min(len(k), s+8))), f'{OUT}/sheet_{s//8+1:02d}.webp')
lead = int(sys.argv[3]) - 1
lead_panel(lead, f'{OUT}/lead.webp')
print('ok', sorted(os.listdir(OUT)), [os.path.getsize(f'{OUT}/{f}') for f in sorted(os.listdir(OUT))])
