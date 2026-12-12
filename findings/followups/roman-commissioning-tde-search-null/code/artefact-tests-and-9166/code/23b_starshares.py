"""How concentrated real point sources are on the detector: for bright unsaturated stars of a field whose full stamp set is on disk, the share of
the 0.2-arcsec aperture sum (aperture on the light centroid, as in 23_pixtest.py) carried by the brightest 1, 2 and 3 pixels of single exposures.
The 99th percentile per filter is the limit a real source cannot exceed, used by 23_pixtest.py together with the PSF-model value.
usage: 23b_starshares.py <field> [max exposures per filter = 12]
Output: work/tde/<field>/star_shares.csv ; all fields together in work/tde/summary/star_shares.csv"""
import sys, glob, tdelib as L
from tdelib import np, pd, os
from pixshare import H, apw, sky_sub, shares
f = sys.argv[1]; nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 12; D = L.field_dir(f); S = pd.read_parquet(D + "/sample.parquet").set_index("oid")
star = S[(S.ext == 0) & (S.m04 > 17.5) & (S.m04 < 20.5)]; star = star.sample(min(len(star), 500), random_state=1); rows = []     # 500 stars are enough for a 99th percentile
for fl in L.FIELDS[f]["filts"]:
    files = sorted(glob.glob(D + "/stamps/*_%s.npz" % fl)); files = files[::max(1, len(files) // nmax)][:nmax]; res = []
    for p in files:
        z = np.load(p)
        if "stamp" not in z.files: continue
        zo, zs, zf, zx, zy = z["oid"], z["stamp"], z["flag"], z["x"], z["y"]      # (an .npz member is decompressed at every access: read each once)
        for i in np.flatnonzero(np.isin(zo, star.index)):
            st = zs[i].astype(float); fg = zf[i]
            if (fg[H - 3:H + 4, H - 3:H + 4] != 0).any() or st.max() >= 5.9e4: continue
            d = sky_sub(st, fg); x, y = float(zx[i]), float(zy[i]); S_, sh, rms, off, ij, oc = shares(d, x - np.rint(x), y - np.rint(y), 1.0); noise = np.std(d[np.hypot(*np.mgrid[-H:H + 1, -H:H + 1]) > 8]) * 3.2
            if S_ > 0 and S_ / noise > 100 and off < 0.5: res.append(sh + [rms, S_ / noise])
    r = np.array(res)
    if len(r) < 50: print(fl, "too few star stamps:", len(r)); continue
    rows.append(dict(field=f, filt=fl, n_star_stamps=len(r), n_exposures=len(files), **{"top%d_q%s" % (k + 1, q): float(np.quantile(r[:, k], int(q) / 100.0)) for k in range(3) for q in ("50", "90", "99", "100")}, rms_px_q01=float(np.quantile(r[:, 3], 0.01))))
O = pd.DataFrame(rows); O.to_csv(D + "/star_shares.csv", index=False); P = L.WORK + "/summary/star_shares.csv"
A = pd.concat([pd.read_csv(P)] if os.path.exists(P) else [] + [O]) if False else (pd.concat([pd.read_csv(P)[lambda d: d.field != f], O]) if os.path.exists(P) else O); A.to_csv(P, index=False)
pd.set_option("display.width", 250); print(A.round(3).to_string(index=False))
