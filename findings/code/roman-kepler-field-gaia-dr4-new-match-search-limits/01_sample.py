import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd, pyarrow.parquet as pq

# Frozen sample (RULES 2026-12-13): 988 pm-cached 1087 L4 F146 catalogues.
foot = pd.read_csv("work/pm/kepler1087/footprint_det.csv", usecols=["exp","mjd"])
exp_mjd = foot.groupby("exp")["mjd"].first().to_dict()
files = sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))
print("files", len(files), flush=True)
COLS = ["ra_psf","dec_psf","psf_flux","psf_flux_err","sharpness","is_extended","x_psf","y_psf","det"]
parts = []
for i, f in enumerate(files):
    exp = os.path.basename(f)[:-len("_f146.parquet")]
    mjd = exp_mjd.get(exp, np.nan)
    t = pq.read_table(f, columns=COLS).to_pandas()
    flux = t["psf_flux"].values.astype(float); err = t["psf_flux_err"].values.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        mag = 31.4 - 2.5*np.log10(np.where(flux > 0, flux, np.nan))
        snr = flux/err
    ok = (mag <= 20.0) & (snr >= 10) & (~t["is_extended"].values.astype(bool)) & \
         (t["sharpness"].values >= 0.3) & (t["sharpness"].values <= 1.3) & \
         np.isfinite(t["ra_psf"].values) & np.isfinite(t["dec_psf"].values)
    d = t.loc[ok, ["ra_psf","dec_psf","sharpness","x_psf","y_psf","det"]].copy()
    d["mag"] = mag[ok]; d["snr"] = snr[ok]; d["exp"] = exp; d["mjd"] = mjd
    parts.append(d)
    if i % 100 == 0: print(i, len(d), flush=True)
D = pd.concat(parts, ignore_index=True)
print("filtered detections", len(D), "files", len(files), "mjd missing", int(D.mjd.isna().sum()), flush=True)
D.to_parquet("work/muse_kepgaia4new/detections_bright.parquet", index=False)

# Cluster within 1.0 arcsec: grid cells of 1 arcsec (tangent coords at field centre), union-find on 3x3 neighbours.
ra = D.ra_psf.values; dec = D.dec_psf.values
dec0 = np.radians(np.median(dec))
x = ra*np.cos(dec0)*3600.0; y = dec*3600.0
cell = 1.0
cx = np.floor(x/cell).astype(np.int64); cy = np.floor(y/cell).astype(np.int64)
parent = np.arange(len(D))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
def union(a, b):
    ra_, rb_ = find(a), find(b)
    if ra_ != rb_: parent[rb_] = ra_
grid = {}
for i in range(len(D)):
    grid.setdefault((cx[i], cy[i]), []).append(i)
for i in range(len(D)):
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for j in grid.get((cx[i]+dx, cy[i]+dy), ()):
                if j <= i: continue
                if (x[i]-x[j])**2 + (y[i]-y[j])**2 <= 1.0:
                    union(i, j)
roots = np.array([find(i) for i in range(len(D))])
D["cluster"] = roots
g = D.groupby("cluster")
S = pd.DataFrame({
    "ra": g.ra_psf.median(), "dec": g.dec_psf.median(),
    "mag_f146": g.mag.median(), "epoch_mjd": g.mjd.median(),
    "n_det": g.size(), "n_dates": g.mjd.apply(lambda s: len(set(np.floor(s.dropna().values).astype(int)))) if False else np.nan,
    "sharp_med": g.sharpness.median(),
})
# n_dates / n_detectors / best detection vectorised-ish
nd = D.groupby("cluster")["mjd"].nunique()
S["n_dates"] = nd.values
S["n_detectors"] = D.groupby("cluster")["det"].nunique().values
S["snmax"] = D.groupby("cluster")["snr"].max().values
bi = D.groupby("cluster")["snr"].idxmax()
best = D.loc[bi.values]
S["best_exp"] = best.exp.values; S["best_det"] = best.det.values.astype(int)
S["best_x"] = best.x_psf.values; S["best_y"] = best.y_psf.values
S = S[S.n_det >= 3].reset_index(drop=True)
S["rid"] = np.arange(len(S))
S["tier_mag"] = np.where(S.mag_f146 <= 19.0, "T1_le19", "T2_19_20")
# nearest other sample source (arcsec) via grid
from scipy.spatial import cKDTree
tree = cKDTree(np.column_stack([S.ra.values*np.cos(dec0), S.dec.values]))
dd, _ = tree.query(np.column_stack([S.ra.values*np.cos(dec0), S.dec.values]), k=2)
S["nn_arcsec"] = dd[:,1]*3600.0
S.to_parquet("work/muse_kepgaia4new/sample_1087.parquet", index=False)
print("sample sources >=3 detections:", len(S), "T1", int((S.mag_f146<=19).sum()), "T2", int((S.mag_f146>19).sum()))
print("epoch median MJD", float(np.nanmedian(S.epoch_mjd.values)), "yr", 2000+(float(np.nanmedian(S.epoch_mjd.values))-51544.5)/365.25)
print("ra range", S.ra.min(), S.ra.max(), "dec range", S.dec.min(), S.dec.max())
print("n_dates distribution:\n", S.n_dates.value_counts().sort_index().to_string())
print("DONE")
