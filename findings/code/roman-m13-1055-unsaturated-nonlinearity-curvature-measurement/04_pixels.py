import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Pixel second-way subset (frozen RULES): seeded brightest headline units per (detector,date),
# slim-catalogue position in first slim exposure of the date, L2 range-read stamp via calcut (copied).
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, pyarrow.parquet as pq
from calcut import fetch_cutout
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin")
CRA, CDEC = 250.4218, 36.4599
def tp(ra, dec):
    return np.c_[(np.asarray(ra)-CRA)*np.cos(np.radians(CDEC))*3600.0, (np.asarray(dec)-CDEC)*3600.0]
rng = np.random.default_rng(20261214)
U = pd.read_parquet(os.path.join(W, "units_fit.parquet"))
HL = U[U.tier_headline & U.colour_guard].copy()
HL["grp"] = HL.det.values.astype(str)+"_d"+HL.date.values.astype(str)
targets = []
for gname, sub in HL.groupby("grp"):
    cand = sub.sort_values("mp")
    pool = cand[cand.mp.values<19.0]
    if len(pool) < 2: pool = cand
    take = pool.head(min(2, len(pool))) if len(pool)<=2 else pool.iloc[rng.choice(len(pool), size=2, replace=False)]
    for _, r in take.iterrows():
        targets.append(r)
T = pd.DataFrame(targets)
print(f"pixel targets n={len(T)} groups={T.grp.nunique()}", flush=True)
sub_exp = pd.read_csv(os.path.join(ROOT, "work/muse_m13bf/exposures_1055_subset.csv"))
first_exp = {int(d): sorted(g.exp.unique().tolist())[0] for d, g in sub_exp.groupby("date")}
print("first slim exposure per date:", first_exp, flush=True)
SLIM = os.path.join(ROOT, "work/muse_m13bf/cat_slim1055")
rows = []
for _, r in T.iterrows():
    det = str(r.det); date = int(r.date); exp = first_exp[date]
    rec = dict(grp=str(r.grp), det=det, date=date, sid=int(r.sid), mp=float(r.mp), m_f146=float(r.m_f146),
               G=float(r.G), bp_rp=float(r.bp_rp), exp=exp, ok=False, err="")
    fpath = os.path.join(SLIM, f"{exp}_{det}_f146.parquet")
    if not os.path.exists(fpath):
        rec["err"] = "slim_missing"; rows.append(rec); print(rec, flush=True); continue
    slim = pq.read_table(fpath, columns=["ra_psf","dec_psf","x_psf","y_psf","psf_flux"]).to_pandas()
    fin = np.isfinite(slim.ra_psf.values) & np.isfinite(slim.dec_psf.values) & np.isfinite(slim.x_psf.values) & np.isfinite(slim.y_psf.values) & np.isfinite(slim.psf_flux.values)
    slim = slim[fin].reset_index(drop=True)
    dxy = tp(slim.ra_psf.values, slim.dec_psf.values) - tp([r.ra],[r.dec])[0]
    dist = np.hypot(dxy[:,0], dxy[:,1]); j = int(np.argmin(dist))
    if not np.isfinite(dist[j]) or dist[j] > 1.0:
        rec["err"] = f"slim_nearest_{dist[j]:.2f}as"; rows.append(rec); print(rec, flush=True); continue
    xc = float(slim.x_psf.values[j]); yc = float(slim.y_psf.values[j]); psf_flux_slim = float(slim.psf_flux.values[j])
    rec["slim_sep"] = float(dist[j]); rec["psf_flux_slim"] = psf_flux_slim
    try:
        cut = fetch_cutout(exp, det, xc, yc, half=16)
    except Exception as e:
        rec["err"] = f"fetch_fail:{type(e).__name__}"; rows.append(rec); print(rec, flush=True); continue
    im = cut["data"].astype(float)*cut["njy_per_dn"]; dq = cut["dq"]
    xi, yi = int(round(xc))-cut["x0"], int(round(yc))-cut["y0"]
    yy, xx = np.mgrid[0:33, 0:33]; rr = np.hypot(xx-xi, yy-yi)
    ann = (rr>=10)&(rr<15)&np.isfinite(im)
    if ann.sum() < 20:
        rec["err"] = "annulus"; rows.append(rec); continue
    bkg = float(np.median(im[ann])); im0 = np.where(np.isfinite(im), im-bkg, np.nan)
    c5 = im0[yi-2:yi+3, xi-2:xi+3]; dq5 = dq[yi-2:yi+3, xi-2:xi+3]
    peak = float(np.nanmax(c5)) if np.isfinite(c5).any() else np.nan
    sat5 = bool(np.any(dq5 & 2)); nonlin5 = bool(np.any(dq5 & 65536))
    aper8 = float(np.nansum(np.where(rr<=8, im0, 0.0)))
    ratio = aper8/psf_flux_slim if psf_flux_slim>0 else np.nan
    rec.update(ok=True, peak_njy=peak, sat_dq_5x5=sat5, nonlin_dq_5x5=nonlin5,
               aper8=aper8, aper8_ratio=ratio, bkg=bkg)
    rec["pass_pixel"] = bool(np.isfinite(peak) and (not sat5) and np.isfinite(ratio) and 0.7<=ratio<=1.4)
    rows.append(rec)
    print(f"{rec['grp']} sid={int(r.sid)} mp={r.mp:.2f} peak={peak:.3g} sat5={sat5} nonlin5={nonlin5} aper8/psf={ratio:.3f} pass={rec['pass_pixel']}", flush=True)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(W, "pixel_subset.csv"), index=False)
ok = R[R.ok==True]
summ = dict(n_targets=int(len(R)), n_fetched=int(len(ok)), n_pass=int(ok.pass_pixel.sum()) if len(ok) else 0,
            pass_frac=float(ok.pass_pixel.mean()) if len(ok) else np.nan,
            n_sat_dq=int(ok.sat_dq_5x5.sum()) if len(ok) else 0, n_nonlin_dq=int(ok.nonlin_dq_5x5.sum()) if len(ok) else 0,
            ratio_min=float(ok.aper8_ratio.min()) if len(ok) else np.nan, ratio_max=float(ok.aper8_ratio.max()) if len(ok) else np.nan,
            ratio_med=float(ok.aper8_ratio.median()) if len(ok) else np.nan)
import json; json.dump(summ, open(os.path.join(W, "pixel_summary.json"), "w"), indent=1)
print("PIXEL SUMMARY", summ, flush=True)
print("DONE pixels", flush=True)
