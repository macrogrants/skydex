"""Channel A, pixel-level second check of the survivors (POST-HOC, amendment A13): the pre-written rule used the L4
catalogue, which misses sources blended with a bright star's halo. Here each Roman stamp is differenced with its own
180-degree rotation about the star (this removes the point-symmetric PSF, including the twelve diffraction spikes), the
difference is smoothed (Gaussian sigma 0.28 arcsec) and positive peaks with S/N >= 6 (noise: robust sigma in 0.5 arcsec
annuli of the smoothed difference) are listed between r_blind + 0.3 arcsec and 12 arcsec. For each peak: offset, flux in
an r = 0.8 arcsec aperture (catalogue-calibrated units), a size measure F(0.8)/F(0.4), whether an L4 catalogue source
lies within 0.6 arcsec, and whether the peak repeats in another exposure (within 0.4 arcsec).
usage: a21_pixel_check.py <table with id,(Sx3_mJy,Sx4_mJy)> <out.csv>"""
import sys, os, numpy as np, pandas as pd
from scipy import ndimage as ndi
sys.path.insert(0, "code/dyson"); from a_lib import *
RO = OUT + "/roman"; V = pd.read_csv(sys.argv[1], dtype={"id": str}); rows = []
def sm(a, s):
    w = np.isfinite(a).astype(float); b = ndi.gaussian_filter(np.where(np.isfinite(a), a, 0.0), s); n = ndi.gaussian_filter(w, s); return np.where(n > 0.5, b / np.maximum(n, 1e-6), np.nan)
def ap(a, x, y, r):
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; m = np.hypot(xx - x, yy - y) <= r; v = a[m]; return float(np.nansum(v)) if np.isfinite(v).mean() > 0.8 else np.nan
for v in V.itertuples():
    fz = RO + "/%s_stamps.npz" % v.id
    if not os.path.exists(fz): continue
    z = np.load(fz); con = pd.read_csv(RO + "/%s_contrast.csv" % v.id); N = pd.read_csv(RO + "/%s_neighbours.csv" % v.id); N = N[np.isfinite(N.sep)]; nE = (N.sep * np.sin(np.radians(N.pa))).values; nN = (N.sep * np.cos(np.radians(N.pa))).values
    tags = sorted({k[:-5] for k in z.files if k.endswith("_data")}); pk = []
    for t in tags:
        d = z[t + "_data"].astype(float); dq = z[t + "_dq"]; d[(dq & 1) > 0] = np.nan; x0, y0 = z[t + "_xy"]; no, ea = z[t + "_north"], z[t + "_east"]; scale = float(np.hypot(*no))   # pixels per arcsec
        yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; rot = ndi.map_coordinates(np.where(np.isfinite(d), d, 0.0), [2 * y0 - yy, 2 * x0 - xx], order=1, cval=np.nan); rm = ndi.map_coordinates(np.isfinite(d).astype(float), [2 * y0 - yy, 2 * x0 - xx], order=1, cval=0.0); rot[rm < 0.99] = np.nan
        A = d - rot; S = sm(A, 0.28 * scale); r = np.hypot(xx - x0, yy - y0) / scale; sig = np.full(d.shape, np.nan)
        for i in range(0, 33):
            m = (r >= 0.5 * i) & (r < 0.5 * (i + 1)); q = S[m]; q = q[np.isfinite(q)]
            if len(q) > 30: sig[m] = 1.4826 * np.median(np.abs(q - np.median(q)))
        snr = S / sig; rb = float(con[con.exp == t[:25]].r_blind.max()) if (con.exp == t[:25]).any() else 0.5; cal = float(con[con.exp == t[:25]].cal_njy_per_dn.iloc[0]) if (con.exp == t[:25]).any() else 51.6
        mx = (snr == ndi.maximum_filter(np.nan_to_num(snr, nan=-9), size=int(0.8 * scale) | 1)) & (snr >= 6) & (r >= rb + 0.3) & (r <= 12.0)
        for y, x in zip(*np.where(mx)):
            M = np.linalg.inv(np.array([[ea[0], no[0]], [ea[1], no[1]]])) @ np.array([x - x0, y - y0]); dE, dN = float(M[0]), float(M[1])
            f8 = ap(A, x, y, 0.8 * scale); f4 = ap(A, x, y, 0.4 * scale); dcat = float(np.min(np.hypot(nE - dE, nN - dN))) if len(nE) else np.inf; dmir = float(np.min(np.hypot(nE + dE, nN + dN))) if len(nE) else np.inf
            pk.append(dict(id=v.id, exp=t, sep=float(np.hypot(dE, dN)), pa=float(np.degrees(np.arctan2(dE, dN)) % 360), dE=dE, dN=dN, snr=float(snr[y, x]), flux08_nJy=f8 * cal if np.isfinite(f8) else np.nan, size_ratio=f8 / f4 if (np.isfinite(f4) and f4 > 0) else np.nan, in_catalogue=dcat < 0.6, d_cat=dcat, r_blind=rb, n_stamps=len(tags)))
    for p in pk:
        p["repeats"] = int(sum(1 for q in pk if q["exp"] != p["exp"] and np.hypot(q["dE"] - p["dE"], q["dN"] - p["dN"]) < 0.4)); p["ab08"] = 31.4 - 2.5 * np.log10(p["flux08_nJy"]) if (p["flux08_nJy"] or 0) > 0 else np.nan
        sx = max(getattr(v, "Sx3_mJy", np.nan) if p["sep"] <= 6 else np.nan, 0) if np.isfinite(getattr(v, "Sx3_mJy", np.nan)) else np.nan; p["ratio_W3"] = sx * 1e6 / p["flux08_nJy"] if (np.isfinite(sx) and sx > 0 and (p["flux08_nJy"] or 0) > 0 and p["sep"] <= 6) else np.nan
    rows += pk
R = pd.DataFrame(rows); R.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
U = R[~R.in_catalogue & (R.sep <= 6)].sort_values(["id", "sep"]); print("uncatalogued positive peaks within 6 arcsec (S/N>=6):"); print(U[["id", "exp", "sep", "pa", "snr", "ab08", "size_ratio", "ratio_W3", "repeats", "n_stamps", "r_blind"]].round(2).to_string(index=False))
print("stars with an uncatalogued peak within 6 arcsec:", U.id.nunique(), "of", V.id.nunique()); print("peaks matched to the catalogue within 6 arcsec:", int((R.in_catalogue & (R.sep <= 6)).sum()))
