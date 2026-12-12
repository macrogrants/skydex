import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.ndimage import maximum_filter, binary_dilation

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
CELL = 2.0; SCALES = [15.0, 30.0, 60.0]
THR = {"A": (7.0, 25.0), "B": (6.0, 12.0)}
RA0, DEC0 = 80.5, -69.5

samp = pd.read_parquet(os.path.join(OUT, "sample.parquet"))
allxy = pd.read_parquet(os.path.join(OUT, "pooled_all.parquet"))
xi0, eta0 = allxy.xi.min() - 200, allxy.xi.max() + 200
et0, et1 = allxy.eta.min() - 200, allxy.eta.max() + 200
NX = int(np.ceil((samp.xi.max() + 200 - xi0) / CELL)); NY = int(np.ceil((et1 - et0) / CELL))
print("grid", NY, NX, flush=True)

def bin_counts(xi, eta, mag=None, bright=False):
    ix = ((xi - xi0) / CELL).astype(int); iy = ((eta - et0) / CELL).astype(int)
    m = (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY)
    if bright: m &= (mag <= 20.5)
    c = np.zeros((NY, NX))
    np.add.at(c, (iy[m], ix[m]), 1.0)
    return c

mask = bin_counts(allxy.xi.values, allxy.eta.values) > 0
mask = binary_dilation(mask, iterations=3)
np.savez(os.path.join(OUT, "grid.npz"), xi0=xi0, et0=et0, mask=mask)

# padded FFT shape
def next_fast(n):
    p = 1
    while p < n: p *= 2
    return p
PY_, PX_ = next_fast(NY + 200), next_fast(NX + 200)
RADII = sorted({15.,22.5,30.,45.,60.,90.,120.,180.})
def disk_kernel_fft(r_arcsec):
    r = r_arcsec / CELL; h = int(np.ceil(r))
    yy, xx = np.mgrid[-h:h+1, -h:h+1]
    k = ((xx**2 + yy**2) <= r*r).astype(float)
    return np.fft.rfft2(k, s=(PY_, PX_))
KFFT = {r: disk_kernel_fft(r) for r in RADII}
def conv_disk(cmap_fft, r):
    out = np.fft.irfft2(cmap_fft * KFFT[r], s=(PY_, PX_))
    h = int(np.ceil(r / CELL))
    return out[h:h+NY, h:h+NX]
def counts_fft(c):
    return np.fft.rfft2(c, s=(PY_, PX_))
MASK_FFT = counts_fft(mask.astype(float))
mask_disk = {r: conv_disk(MASK_FFT, r) for r in RADII}
mask_area = {r: mask_disk[r] * CELL*CELL for r in RADII}
mask_ncell = {r: mask_disk[r] for r in RADII}
# disk cell counts (for coverage fractions)
disk_ncell = {}
for r in RADII:
    h = int(np.ceil(r/CELL)); yy, xx = np.mgrid[-h:h+1, -h:h+1]
    disk_ncell[r] = float(((xx**2+yy**2) <= (r/CELL)**2).sum())

def sky(ix, iy):
    xi = xi0 + (ix + 0.5) * CELL; eta = et0 + (iy + 0.5) * CELL
    ra = RA0 + xi / (3600*np.cos(np.deg2rad(DEC0))); dec = DEC0 + eta/3600.0
    return ra, dec

def peaks_for(xi, eta, mag, channel, label):
    cmap = bin_counts(xi, eta, mag, bright=(channel == "B"))
    cf = counts_fft(cmap)
    disks = {r: conv_disk(cf, r) for r in RADII}
    rows = []
    counts_above = {}
    for R in SCALES:
        nin = disks[R]
        nann = disks[3*R] - disks[1.5*R]
        ain = mask_area[R]; aann = mask_area[3*R] - mask_area[1.5*R]
        with np.errstate(all="ignore"):
            B = nann * (ain / np.where(aann > 0, aann, np.nan))
            E = nin - B
            S = E / np.sqrt(np.maximum(B * (1 + ain/np.where(aann>0,aann,np.nan)), 1e-9))
        covin = mask_ncell[R] / disk_ncell[R]
        covann = (mask_ncell[3*R] - mask_ncell[1.5*R]) / (disk_ncell[3*R] - disk_ncell[1.5*R])
        ok = (covin >= 0.85) & (covann >= 0.70) & np.isfinite(S)
        sthr, ethr = THR[channel]
        above = ok & (S >= sthr) & (E >= ethr)
        Sf = np.where(ok, S, -np.inf)
        mx = maximum_filter(Sf, size=max(3, int(2*R/CELL)))
        ispeak = above & (S == mx)
        counts_above[R] = int(ispeak.sum())
        iy, ix = np.nonzero(ispeak)
        for j, i in zip(iy, ix):
            ra, dec = sky(i, j)
            rows.append(dict(label=label, channel=channel, R_arcsec=R, ra=float(ra), dec=float(dec),
                             xi=float(xi0+(i+0.5)*CELL), eta=float(et0+(j+0.5)*CELL),
                             Nin=float(nin[j,i]), Nann=float(nann[j,i]), B=float(B[j,i]),
                             excess=float(E[j,i]), S=float(S[j,i]), covin=float(covin[j,i])))
    return rows, counts_above, disks

xi, eta, mag = samp.xi.values, samp.eta.values, samp.mag.values
all_rows, summary = [], []
base_disks = {}
for ch in ("A", "B"):
    rows, cnt, disks = peaks_for(xi, eta, mag, ch, "real")
    all_rows += rows; base_disks[ch] = disks
    summary.append(dict(label="real", channel=ch, **{f"R{int(k)}": v for k, v in cnt.items()}))
    print("real", ch, cnt, flush=True)

def block_shuffle(xi, eta, seed, block=240.0):
    r = np.random.default_rng(seed)
    bx = np.floor(xi / block) * block; by = np.floor(eta / block) * block
    return bx + r.random(len(xi)) * block, by + r.random(len(eta)) * block

for s in range(4):
    name = f"blockshuffle{s}"
    xs, ys = block_shuffle(xi, eta, 100 + s)
    for ch in ("A", "B"):
        rows, cnt, _ = peaks_for(xs, ys, mag, ch, name)
        for r in rows: r["label"] = name
        all_rows += rows
        summary.append(dict(label=name, channel=ch, **{f"R{int(k)}": v for k, v in cnt.items()}))
        print(name, ch, cnt, flush=True)

rng = np.random.default_rng(42)
for s in range(3):
    magsh = rng.permutation(mag)
    rows, cnt, _ = peaks_for(xi, eta, magsh, "B", f"magshuffle{s}")
    all_rows += rows
    summary.append(dict(label=f"magshuffle{s}", channel="B", **{f"R{int(k)}": v for k, v in cnt.items()}))
    print(f"magshuffle{s}", "B", cnt, flush=True)

pd.DataFrame(summary).to_csv(os.path.join(OUT, "control_counts.csv"), index=False)
real = pd.DataFrame([r for r in all_rows if r["label"] == "real"])
real.to_csv(os.path.join(OUT, "peaks_real_raw.csv"), index=False)
# merged list: descending S, suppress within 60 arcsec
merged = []
if len(real):
    real = real.sort_values("S", ascending=False)
    kept = []
    for _, r in real.iterrows():
        if all((r.xi-k.xi)**2 + (r.eta-k.eta)**2 > 60**2 for k in kept):
            kept.append(r); merged.append(r)
pd.DataFrame(merged).to_csv(os.path.join(OUT, "candidates_merged.csv"), index=False)
print("merged candidates:", len(merged))
print(pd.DataFrame(summary).to_string())

# ---------- injections on block-shuffled base (seed 99) ----------
print("injections...", flush=True)
rng = np.random.default_rng(7)
bxi, byi = block_shuffle(xi, eta, 99)
sh_disks = {}
for ch in ("A", "B"):
    cmap = bin_counts(bxi, byi, mag, bright=(ch == "B"))
    cf = counts_fft(cmap); sh_disks[ch] = {r: conv_disk(cf, r) for r in RADII}
# usable centres from mask (R=60 is strictest)
cov60 = mask_ncell[60.0]/disk_ncell[60.0]
covann60 = (mask_ncell[180.0]-mask_ncell[90.0])/(disk_ncell[180.0]-disk_ncell[90.0])
usable = np.nonzero((cov60 >= 0.85) & (covann60 >= 0.70))
uidx = rng.choice(len(usable[0]), size=4000, replace=False)
centres = [(xi0+(usable[1][k]+0.5)*CELL, et0+(usable[0][k]+0.5)*CELL) for k in uidx]
magA = mag.copy(); magB = mag[mag <= 20.5].copy()
rows = []
NCONF = {"A": [15,30,60,120], "B": [10,20,40,80]}
for ch in ("A","B"):
    sthr, ethr = THR[ch]
    for R in SCALES:
        base_in = sh_disks[ch][R]; base_ann = sh_disks[ch][3*R]-sh_disks[ch][1.5*R]
        ain = mask_area[R]; aann = mask_area[3*R]-mask_area[1.5*R]; ratio = ain/np.where(aann>0,aann,np.nan)
        for ninj in NCONF[ch]:
            rec = 0
            for t in range(20):
                cx, cy = centres[rng.integers(len(centres))]
                n = ninj
                # gaussian sigma=R/2 truncated 3sigma; rejection resample
                xs = []; ys = []
                while len(xs) < n:
                    gx = rng.normal(cx, R/2, n*2); gy = rng.normal(cy, R/2, n*2)
                    m = ((gx-cx)**2+(gy-cy)**2) <= (3*R)**2
                    xs.extend(gx[m].tolist()); ys.extend(gy[m].tolist())
                xs = np.array(xs[:n]); ys = np.array(ys[:n])
                d2 = (xs-cx)**2+(ys-cy)**2
                inj_in = float((d2 <= R*R).sum()); inj_ann = float(((d2 > (1.5*R)**2) & (d2 <= (3*R)**2)).sum())
                ix = int(round((cx-xi0)/CELL-0.5)); iy = int(round((cy-et0)/CELL-0.5))
                ix = min(max(ix,0),NX-1); iy = min(max(iy,0),NY-1)
                Nin = base_in[iy,ix]+inj_in; Nann = base_ann[iy,ix]+inj_ann
                B = Nann*ratio[iy,ix]; E = Nin-B
                S = E/np.sqrt(max(B*(1+ratio[iy,ix]),1e-9))
                if S >= sthr and E >= ethr: rec += 1
            rows.append(dict(channel=ch, R_arcsec=R, N_inj=ninj, recovered=rec, trials=20, frac=rec/20))
            print("inj", ch, R, ninj, rec, flush=True)
pd.DataFrame(rows).to_csv(os.path.join(OUT, "injections.csv"), index=False)
print("DONE")
