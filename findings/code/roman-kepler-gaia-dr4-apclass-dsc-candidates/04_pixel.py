import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Pixel vetting adapted from muse_kepxp4 09_pixel.py (L2 F146 growth/centroid/
# neighbour/wedge; orientation fix there) and muse_bulgeapclass 04_pixel.py
# (PASS rule). Frozen in RULES.md: cap 15/family, ranked tier_prob desc,
# sep asc, source_id asc. L2 files fetched then deleted.
import sys, pathlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
sys.path.insert(0, "code")
import numpy as np, pandas as pd, pyarrow.parquet as pq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import ROOT, WORK, stamp
import s3util

lines = []
def log(m):
    lines.append(str(m)); print(m, flush=True)

log(f"04_pixel {stamp()} UTC")
pool_p = os.path.join(WORK, "pool_pre.csv")
if os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt")) or not os.path.exists(pool_p) or os.path.getsize(pool_p) < 10:
    log("NOT CHECKED/empty pool: no pixel vetting (0 rows)")
    pd.DataFrame(columns=["source_id", "tier", "pixel_pass", "pixel_status"]).to_csv(
        os.path.join(WORK, "pixel_verdicts.csv"), index=False)
    open(os.path.join(WORK, "04_pixel.log"), "w").write("\n".join(lines) + "\n")
    print("DONE04_NOT_CHECKED"); sys.exit(0)

Ppool = pd.read_csv(pool_p, dtype={"source_id": str})
parts = []
for fam in ["HIGH-QSO", "HIGH-GALAXY"]:
    q = Ppool[Ppool.tier == fam].sort_values(["tier_prob", "gaia_sep", "source_id"],
                                             ascending=[False, True, True]).head(15)
    parts.append(q)
P = pd.concat(parts, ignore_index=True) if parts else Ppool.iloc[:0]
P.to_csv(os.path.join(WORK, "pixel_set.csv"), index=False)
log(f"pixel set n={len(P)} tiers={P.tier.value_counts().to_dict() if len(P) else {}}")

PX = 0.11
def measure(arr, x, y, swap=False):
    xi, yi = int(round(x)), int(round(y)); R = 45
    sub = (arr[yi-R:yi+R+1, xi-R:xi+R+1] if not swap else arr[xi-R:xi+R+1, yi-R:yi+R+1]).astype("f8")
    if sub.shape[0] < 10 or sub.shape[1] < 10:
        return dict(growth=np.nan, centroid_off_arcsec=np.inf, sky=np.nan, f03=np.nan)
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; r = np.hypot(xx-R, yy-R) * PX
    sky = np.nanmedian(sub[(r > 1.4) & (r < 2.2)]); s = sub - sky
    def ap(rr): return float(np.nansum(s[r <= rr]))
    f02, f04, f03 = ap(0.2), ap(0.4), ap(0.3)
    m = (r <= 0.3) & (s > 0)
    off = float(np.hypot(float(np.nansum(xx[m]*s[m])/np.nansum(s[m]))-R,
                         float(np.nansum(yy[m]*s[m])/np.nansum(s[m]))-R)*PX) if m.sum() > 3 and np.nansum(s[m]) > 0 else np.inf
    return dict(growth=(f04/f02 if f02 else np.nan), centroid_off_arcsec=off, sky=sky, f03=f03, f02=f02)

def peak_offset(arr, x, y, swap):
    h = 10; xi, yi = int(round(x)), int(round(y))
    sub = arr[yi-h:yi+h+1, xi-h:xi+h+1] if not swap else arr[xi-h:xi+h+1, yi-h:yi+h+1]
    if sub.size == 0 or not np.isfinite(sub).any(): return np.inf
    dy, dx = np.unravel_index(np.nanargmax(sub), sub.shape); return float(np.hypot(dx-h, dy-h))

def wedge_toward(arr, x, y, xb, yb, swap=False):
    xi, yi = int(round(x)), int(round(y)); R = 20
    sub = (arr[yi-R:yi+R+1, xi-R:xi+R+1] if not swap else arr[xi-R:xi+R+1, yi-R:yi+R+1]).astype("f8")
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; dx, dy = xx-R, yy-R; r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx); ta = np.arctan2(yb-y, xb-x)
    def w(a0):
        d = np.abs((ang-a0+np.pi) % (2*np.pi) - np.pi); m = (r >= 3) & (r <= 15) & (d < 0.35)
        return float(np.nanmean(sub[m])) if m.any() else np.nan
    return w(ta), w(ta+np.pi)

tmpdir = pathlib.Path(WORK) / "tmp_img"; tmpdir.mkdir(exist_ok=True, parents=True)
stamp_dir = pathlib.Path(WORK) / "stamps"; stamp_dir.mkdir(exist_ok=True, parents=True)
cache = {}
def get_cal(exp, det):
    k = (exp, int(det))
    if k in cache: return cache[k]
    cache.clear()
    dest = tmpdir / f"{exp}_wfi{int(det):02d}_f146_cal.asdf"
    key = f"roman/public/1087/L2/{exp}_wfi{int(det):02d}_f146_cal.asdf"
    try:
        s3util.get(key, str(dest))
        import asdf
        with asdf.open(dest) as af:
            arr = np.asarray(af["roman"]["data"]).astype("f8")
            try: arr = arr * float(af["roman"]["meta"]["photometry"]["byte_scaling"])
            except Exception: pass
    finally:
        try: dest.unlink()
        except Exception: pass
    cache[k] = arr
    return arr

rows = []; stamps = []
for i, cand in P.iterrows():
    rec = dict(source_id=str(cand.source_id), tier=cand.tier, ra=float(cand.ra), dec=float(cand.dec),
               gaia_sep=float(cand.gaia_sep), pq=float(cand.pq) if pd.notna(cand.get("pq")) else np.nan,
               pg=float(cand.pg) if pd.notna(cand.get("pg")) else np.nan,
               ps=float(cand.ps) if pd.notna(cand.get("ps")) else np.nan,
               mag_f146=float(cand.mag_f146), nn_arcsec=float(cand.nn_arcsec),
               n_det=int(cand.n_det) if pd.notna(cand.get("n_det")) else np.nan,
               n_dates=int(cand.n_dates) if pd.notna(cand.get("n_dates")) else np.nan,
               pixel_pass=False, pixel_status="PIXEL_NOT_CHECKED")
    exp = str(cand.best_exp); det = int(cand.best_det); x, y = float(cand.best_x), float(cand.best_y)
    rec.update(exp=exp, det=det, x=x, y=y)
    catp = os.path.join(ROOT, f"work/pm/kepler1087/roman/{exp}_f146.parquet")
    if not os.path.exists(catp):
        rec["pixel_status"] = f"PIXEL_NOT_CHECKED_cat_missing_{exp}"; rows.append(rec); log(f"{rec['source_id']} {rec['pixel_status']}"); continue
    try:
        cat = pq.read_table(catp, columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "det"]).to_pandas()
    except Exception as e:
        rec["pixel_status"] = f"PIXEL_NOT_CHECKED_caterr_{type(e).__name__}"; rows.append(rec); continue
    catd = cat[cat.det == det]
    near = catd[np.hypot(catd.x_psf-x, catd.y_psf-y) <= 4.5]
    rec["present_in_best_cat"] = bool(len(near))
    if not len(near):
        rec["pixel_status"] = "FAIL_absent_in_best_cat"; rows.append(rec); log(f"{rec['source_id']} absent"); continue
    candf = float(near.sort_values("psf_flux", ascending=False).iloc[0].psf_flux)
    try:
        arr = get_cal(exp, det)
    except Exception as e:
        rec["pixel_status"] = f"PIXEL_NOT_CHECKED_calerr_{type(e).__name__}"; rows.append(rec); log(f"{rec['source_id']} cal fail {e}"); continue
    gg = catd.copy(); gg["mag"] = 31.4 - 2.5*np.log10(np.where(gg.psf_flux.values > 0, gg.psf_flux.values, np.nan))
    gg = gg[(gg.mag >= 16.5) & (gg.mag <= 19.5)].sort_values("psf_flux", ascending=False)
    ref = None; swap = False; gstar = np.nan
    for _, b in gg.head(40).iterrows():
        if np.hypot(b.x_psf-x, b.y_psf-y) <= 200 or not (500 < b.x_psf < 3600 and 500 < b.y_psf < 3600): continue
        oyx = peak_offset(arr, b.x_psf, b.y_psf, False); oxy = peak_offset(arr, b.x_psf, b.y_psf, True)
        sw = oxy < oyx; off = oxy if sw else oyx
        if off > 4: continue
        mref = measure(arr, float(b.x_psf), float(b.y_psf), sw)
        if np.isfinite(mref["growth"]) and 0.5 <= mref["growth"] <= 6.0 and mref["centroid_off_arcsec"] <= 0.30:
            ref = b; swap = sw; gstar = mref["growth"]; break
    mm = measure(arr, x, y, swap)
    rec.update(swap=bool(swap), growth=mm["growth"], growth_star=gstar,
               centroid_off_arcsec=mm["centroid_off_arcsec"], f03=mm["f03"],
               ref_x=float(ref.x_psf) if ref is not None else np.nan,
               ref_y=float(ref.y_psf) if ref is not None else np.nan)
    p_growth = np.isfinite(gstar) and np.isfinite(mm["growth"]) and mm["growth"] >= 0.60*gstar
    if cand.tier == "HIGH-QSO":
        p_growth = p_growth and (mm["growth"] <= 1.30*gstar)
    p_cent = mm["centroid_off_arcsec"] <= 0.30
    br = catd[(np.hypot(catd.x_psf-x, catd.y_psf-y) < 272) & (np.hypot(catd.x_psf-x, catd.y_psf-y) > 5) & (catd.psf_flux > candf)]
    p_spike = True; wt = wo = np.nan
    if len(br):
        b = br.sort_values("psf_flux", ascending=False).iloc[0]
        wt, wo = wedge_toward(arr, x, y, b.x_psf, b.y_psf, swap)
        if np.isfinite(wt) and np.isfinite(wo) and wt > 3*max(abs(wo), 1e-12) and wt > 0: p_spike = False
    nb = catd[(np.hypot(catd.x_psf-x, catd.y_psf-y) <= 11) & (np.hypot(catd.x_psf-x, catd.y_psf-y) > 4.5) & (catd.psf_flux > abs(candf)/6.3)]
    rec.update(wedge_toward=wt, wedge_opp=wo, nospike=bool(p_spike), n_neighbour_1p2as=int(len(nb)))
    ok = bool(rec["present_in_best_cat"] and p_cent and p_growth and p_spike and len(nb) == 0)
    rec["pixel_pass"] = ok; rec["pixel_status"] = "PASS" if ok else "FAIL"
    xi, yi = int(round(x)), int(round(y)); R = 55
    sub = (arr[yi-R:yi+R+1, xi-R:xi+R+1] if not swap else arr[xi-R:xi+R+1, yi-R:yi+R+1]).astype(float) - mm["sky"]
    stamps.append((str(cand.source_id), cand.tier, sub.copy(), rec["pixel_status"]))
    rows.append(rec)
    log(f"{rec['source_id']} {cand.tier} {rec['pixel_status']} g={mm['growth']:.2f}/{gstar:.2f} off={mm['centroid_off_arcsec']:.2f} nb={len(nb)} spike={p_spike}")

R = pd.DataFrame(rows)
R.to_csv(os.path.join(WORK, "pixel_verdicts.csv"), index=False)
# contact sheet (viewed before drafting)
if stamps:
    npc = min(6, len(stamps)); nrow = int(np.ceil(len(stamps)/npc))
    fig, axes = plt.subplots(nrow, npc, figsize=(3.2*npc, 3.2*nrow), squeeze=False)
    for ax in axes.ravel(): ax.axis("off")
    for ax, (sid, tier, sub, st) in zip(axes.ravel(), stamps):
        peak = np.nanpercentile(sub, 99.9) if np.isfinite(sub).any() else 1.0
        ax.imshow(np.arcsinh(sub/max(peak*0.05, 1e-9)), origin="lower", cmap="viridis")
        ax.plot(sub.shape[1]//2, sub.shape[0]//2, "r+", ms=12)
        ax.set_title(f"{sid}\n{tier} {st}", fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(os.path.join(WORK, "pixel_contact.png"), dpi=90); plt.close(fig)
    log(f"contact sheet {len(stamps)} stamps")
log(f"pixel verdicts: {R.pixel_status.value_counts().to_dict() if len(R) else {}}")
open(os.path.join(WORK, "04_pixel.log"), "w").write("\n".join(lines) + "\n")
print("DONE04")
