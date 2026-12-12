"""Injection v2 (RULES Amendment A2): correct curve-of-growth r50 and wider/stronger bar component.
v1 retained as failed design (r50 clipped at 1.1 arcsec for all trials, thin diluted bar, 0/9 recovery).
Same frozen classifier (barclass.py) and thresholds; new blind seed 20261213; scorer is separate step 05.
usage: 04b_inject_gen2.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

os.makedirs("work/muse_barfrac/inject2", exist_ok=True)
rng = np.random.default_rng(20261213)
PX = 0.055
yy, xx = np.mgrid[0:181, 0:181]
X = (xx - 90) * PX; Y = (yy - 90) * PX
R = np.hypot(X, Y)


def conv_fft(a, sig_px):
    fy = np.fft.fftfreq(181)[:, None]; fx = np.fft.fftfreq(181)[None, :]
    k = np.exp(-2 * (np.pi ** 2) * (sig_px ** 2) * ((fx ** 2 + fy ** 2)))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * k))


def growth_r50(img):
    tot = float(np.nansum(np.clip(img, 0, None)))
    rs = np.arange(0.05, 4.01, 0.05)
    cum = np.array([float(np.nansum(np.clip(img[R <= r], 0, None))) for r in rs])
    j = int(np.searchsorted(cum, 0.5 * tot))
    return float(rs[min(j, len(rs) - 1)])


def model(barred):
    pa_disk = rng.uniform(0, 180); e_disk = rng.uniform(0.1, 0.5); q = 1 - e_disk
    h = rng.uniform(0.45, 0.85)
    th = np.radians(pa_disk)
    xr = X * np.cos(th) + Y * np.sin(th); yr = -X * np.sin(th) + Y * np.cos(th)
    rell = np.sqrt(xr ** 2 + (yr / q) ** 2)
    disk = np.exp(-rell / h)
    bulge_amp = rng.uniform(0.2, 0.6)
    img = disk + bulge_amp * np.exp(-(X ** 2 + Y ** 2) / (2 * 0.25 ** 2))
    off = 0.0; bf = 0.0; blen = 0.0
    if barred:
        off = rng.uniform(25, 70); bf = rng.uniform(0.30, 0.50)
        blen = rng.uniform(1.4, 2.4) * h
        thb = np.radians(pa_disk + off)
        xb = X * np.cos(thb) + Y * np.sin(thb); yb = -X * np.sin(thb) + Y * np.cos(thb)
        sig_short = rng.uniform(0.18, 0.28)
        bar = np.exp(-(xb / (blen / 2)) ** 4 - (yb / sig_short) ** 2)
        peak = float(np.max(img))
        img = img * (1 - bf) + peak * (bf / max(1 - bf, 0.05)) * 0.8 * bar * np.exp(-np.hypot(X, Y) / (2 * blen))
    img = conv_fft(img, 1.4)
    r50 = float(np.clip(growth_r50(img), 0.4, 1.2))
    noise = rng.uniform(0.015, 0.045)
    img = img / max(float(np.max(img)), 1e-30) * 1000.0
    img = img + rng.normal(0, noise * 1000.0, img.shape)
    return img.astype("f4"), dict(pa_disk=pa_disk, e_disk=e_disk, h=h, bar_offset=float(off),
                                  bar_fluxfrac=float(bf), bar_len=float(blen), r50_cat=r50, noise=float(1000 * noise))


kinds = [True] * 9 + [False] * 9
rng.shuffle(kinds)
rows = []
for i, b in enumerate(kinds):
    code = f"INJ2-{i+1:02d}"
    img, pars = model(b)
    np.savez_compressed(f"work/muse_barfrac/inject2/{code}.npz", s_f158=img, n_f158=np.array(3))
    rows.append(dict(code=code, truly_barred=bool(b), **pars))
pd.DataFrame(rows).to_csv("work/muse_barfrac/inject2_truth.csv", index=False)
print(pd.DataFrame(rows)[["code", "truly_barred", "e_disk", "bar_offset", "bar_fluxfrac", "r50_cat"]].to_string(index=False))
