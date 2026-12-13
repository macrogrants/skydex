"""Vetting cutout grids. Usage: python vetgrid.py <in.csv> <outprefix> [half_pix] [per_fig]
Rows = objects; columns VIS, Y, J, H, DES z, DES i. 0.1"/pix MER grid. Saves numpy cutouts too."""
import sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
import cutouts

BANDS = ['VIS', 'Y', 'J', 'H', 'DES_Z', 'DES_I']

def stretch(im):
    if im is None or not np.isfinite(im).any(): return np.zeros((2, 2))
    bg = np.nanmedian(im); s = 1.4826*np.nanmedian(np.abs(im - bg)) or 1
    return np.arcsinh((im - bg)/(2*s))

def main():
    inp, pre = sys.argv[1], sys.argv[2]
    half = int(sys.argv[3]) if len(sys.argv) > 3 else 40; per = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    d = pd.read_csv(inp).reset_index(drop=True)
    os.makedirs(os.path.dirname(pre) or '.', exist_ok=True)
    def get(i):
        r = d.iloc[i]
        return cutouts.cutout(r.tileid, r.ra, r.dec, half, BANDS)
    with ThreadPoolExecutor(6) as ex:
        cuts = list(ex.map(get, range(len(d))))
    np.save(pre + '_cutouts.npy', np.array([{b: (c[b][0] if b in c else None) for b in BANDS} for c in cuts], dtype=object), allow_pickle=True)
    for f0 in range(0, len(d), per):
        sub = range(f0, min(len(d), f0+per))
        fig, ax = plt.subplots(len(sub), len(BANDS), figsize=(1.6*len(BANDS), 1.7*len(sub)), squeeze=False)
        for k, i in enumerate(sub):
            r = d.iloc[i]
            for j, b in enumerate(BANDS):
                a = ax[k, j]; im = cuts[i].get(b, (None, None))[0]
                a.imshow(stretch(im), origin='lower', cmap='gray_r', vmin=-1, vmax=4)
                a.set_xticks([]); a.set_yticks([])
                c = (im.shape[1]//2, im.shape[0]//2) if im is not None else (1, 1)
                a.plot([c[0]-8, c[0]-4], [c[1], c[1]], 'r-', lw=0.8); a.plot([c[0], c[0]], [c[1]+4, c[1]+8], 'r-', lw=0.8)
                if k == 0: a.set_title(b, fontsize=8)
            lab = f"{i}: J{r.J:.2f} I-J{r.IJ:.1f}\nY-J{r.YJ:.2f} J-H{r.JH:.2f}" if np.isfinite(r.get('IJ', np.nan)) else f"{i}: J{r.J:.2f}\nY-J{r.YJ:.2f} J-H{r.JH:.2f}"
            ax[k, 0].set_ylabel(lab, fontsize=6)
        plt.tight_layout(pad=0.2); fig.savefig(f'{pre}_{f0//per:02d}.png', dpi=110); plt.close(fig)
    print('done', len(d))

if __name__ == '__main__':
    main()
