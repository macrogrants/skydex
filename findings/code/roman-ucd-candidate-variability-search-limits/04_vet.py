"""Pixel spot-checks + latent-predecessor test for screen passers (representatives).
Rules sec.5. L2 cutouts via copied calio range reads (no full downloads kept);
L4 predecessor catalogues downloaded to scratch, read, deleted.
Outputs: results/vet_pixel.csv, results/vet_latent.csv, results/vet_log.txt
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, io, shutil
import numpy as np, pandas as pd
sys.path.insert(0, "./code/muse_ucdvar")
import calio
import requests

ROOT = "."; OUT = f"{ROOT}/work/muse_ucdvar/results"
SCR = f"{ROOT}/work/muse_ucdvar/scratch_vet"; os.makedirs(SCR, exist_ok=True)
UA = {"User-Agent": "ucdvar-search/1.0"}
log = []
def say(s): print(s, flush=True); log.append(str(s))

lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")
tg = pd.read_csv(f"{OUT}/targets.csv").set_index("target_id")

ARC = 3600.0
def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float))
    a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0)*np.sin(dec) + np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi = np.cos(dec)*np.sin(ra-a0)/c
    eta = (np.cos(d0)*np.sin(dec) - np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC

def prog_of(exp): return str(int(exp[1:6]))

def get_xy(tid, exp_row):
    """x_psf,y_psf,det for target in a given LC row, from original L4 sources."""
    src = tg.loc[tid, "source"]; ra, dec = float(tg.loc[tid, "ra"]), float(tg.loc[tid, "dec"])
    if src == "ucd":
        f = exp_row.field
        mast = pd.read_parquet(f"{ROOT}/work/ucd/{f}/master.parquet", columns=["ra0", "dec0"])
        ra0, dec0 = float(mast.ra0.iloc[0]), float(mast.dec0.iloc[0])
        xi, eta = tan_project(ra, dec, ra0, dec0)
        det = pd.read_parquet(f"{ROOT}/work/ucd/{f}/det.parquet", columns=["ie", "det", "xi", "eta", "x_psf", "y_psf"])
        expdf = pd.read_csv(f"{ROOT}/work/ucd/{f}/exposures.csv")
        ie = int(expdf[expdf.exp == exp_row.exp].index[0])
        g = det[det.ie == ie]
        d = np.hypot(g.xi.values-xi, g.eta.values-eta); k = int(np.argmin(d))
        return float(g.x_psf.values[k]), float(g.y_psf.values[k]), int(g.det.values[k])
    elif src == "pm_kepler":
        t = pd.read_parquet(f"{ROOT}/work/pm/kepler1087/roman/{exp_row.exp}_f146.parquet",
                            columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "det"])
        t = t[np.isfinite(t.ra_psf.values)]
        d = np.hypot((t.ra_psf.values-ra)*np.cos(np.radians(dec))*3600, (t.dec_psf.values-dec)*3600)
        k = int(np.argmin(d)); return float(t.x_psf.values[k]), float(t.y_psf.values[k]), int(t.det.values[k])
    else:  # pm_edfs via roman_det lab linkage
        mast = pd.read_parquet(f"{ROOT}/work/pm/edfs1062/roman_master.parquet", columns=["rid", "ra", "dec"])
        d = np.hypot((mast.ra.values-ra)*np.cos(np.radians(dec))*3600, (mast.dec.values-dec)*3600)
        rid = int(mast.rid.values[int(np.argmin(d))])
        det = pd.read_parquet(f"{ROOT}/work/pm/edfs1062/roman_det.parquet", columns=["lab", "ie", "det", "x_psf", "y_psf", "filt"])
        expdf = pd.read_csv(f"{ROOT}/work/ucd/edfs1062/exposures.csv")
        ie = int(expdf[expdf.exp == exp_row.exp].index[0])
        g = det[(det.lab == rid) & (det.ie == ie)]
        if not len(g): return np.nan, np.nan, int(exp_row.det)
        return float(g.x_psf.iloc[0]), float(g.y_psf.iloc[0]), int(g.det.iloc[0])

def aperture(exp, det, filt, x, y):
    key = f"roman/public/{prog_of(exp)}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * meta["njy_per_pix"]
    xi, yi = int(round(x)), int(round(y))
    r = 4
    box = img[yi-r:yi+r+1, xi-r:xi+r+1]
    big = img[yi-12:yi+13, xi-12:xi+13]
    border = np.concatenate([big[:3].ravel(), big[-3:].ravel(), big[:, :3].ravel(), big[:, -3:].ravel()])
    bg = float(np.median(border))
    return float(np.sum(box - bg)), float(np.max(box - bg)), meta

def latent_check(exp, det, filt, x, y, predecessors):
    """predecessors: list of (exp, filt, mjd) in time order before exp (same program table)."""
    out = []
    for pexp, pfilt, pmjd in predecessors:
        dest = f"{SCR}/{pexp}_wfi{det:02d}_{pfilt}_cat.parquet"
        url = f"https://stpubdata.s3.amazonaws.com/roman/public/{prog_of(pexp)}/L4/{pexp}_wfi{det:02d}_{pfilt}_cat.parquet"
        try:
            r = requests.get(url, headers=UA, timeout=300); r.raise_for_status()
            open(dest, "wb").write(r.content)
            c = pd.read_parquet(dest)
            xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"
            d = np.hypot(c[xc].values-x, c[yc].values-y)
            fl = c["psf_flux"].values if "psf_flux" in c else c["kron_flux"].values
            n6 = d < 6
            bright6 = float(np.max(fl[n6])) if n6.any() else np.nan
            bright40 = float(np.max(fl[d < 40])) if (d < 40).any() else np.nan
            out.append(dict(prev_exp=pexp, prev_filt=pfilt, n_within6px=int(n6.sum()),
                            brightest_ab_6px=(31.4-2.5*np.log10(bright6)) if np.isfinite(bright6) and bright6 > 0 else np.nan,
                            brightest_ab_40px=(31.4-2.5*np.log10(bright40)) if np.isfinite(bright40) and bright40 > 0 else np.nan,
                            status="ok"))
        except Exception as e:
            out.append(dict(prev_exp=pexp, prev_filt=pfilt, n_within6px=np.nan, brightest_ab_6px=np.nan,
                            brightest_ab_40px=np.nan, status=f"FAILED {type(e).__name__}"))
        finally:
            if os.path.exists(dest): os.remove(dest)
    return out

def exposures_table(tid):
    src = tg.loc[tid, "source"]
    if src == "ucd":
        f = tg.loc[tid, "field"]; e = pd.read_csv(f"{ROOT}/work/ucd/{f}/exposures.csv")
        return e[["exp", "filt", "mjd"]].sort_values("mjd").reset_index(drop=True)
    elif src == "pm_kepler":
        foot = pd.read_csv(f"{ROOT}/work/pm/kepler1087/footprint_det.csv")
        e = foot.groupby("exp").agg(mjd=("mjd", "first")).reset_index(); e["filt"] = "f146"
        return e.sort_values("mjd").reset_index(drop=True)
    else:
        e = pd.read_csv(f"{ROOT}/work/ucd/edfs1062/exposures.csv")
        return e[["exp", "filt", "mjd"]].sort_values("mjd").reset_index(drop=True)

# targets/exposures to vet: B1 passers + representatives
VET = []
_filt_keep = {"ucd_RUC J151649.6-033615.7": ["f129", "f158"],
              "ucd_RUC J222636.4-082550.3": ["f158"],
              "kep_Roman J191922.36+505232.5": ["f146"],
              "edf_Roman J035511.91-491313.0": ["f062"]}
for tid in _filt_keep:
    g = lc[(lc.target_id == tid) & (lc.filt.isin(_filt_keep[tid]))]
    VET.append((tid, g))

pix_rows, lat_rows = [], []
for tid, g in VET:
    etab = exposures_table(tid)
    etab["k"] = np.arange(len(etab))
    say(f"VET {tid} tier={tg.loc[tid,'tier']} field={tg.loc[tid,'field']}")
    for _, r in g.iterrows():
        # only vet exposures in the passing filter(s) plus, for B1, all filters of dip sequence already in g
        x, y, det = get_xy(tid, r)
        try:
            ap, pk, meta = aperture(r.exp, int(det), str(r.filt), x, y)
        except Exception as e:
            say(f"  {r.exp} {r.filt} PIXEL FAILED {e}")
            ap, pk = np.nan, np.nan
        pix_rows.append(dict(target_id=tid, tier=r.tier, filt=r.filt, epoch=int(r.epoch), exp=r.exp, det=int(det),
                             x=x, y=y, cat_flux=float(r.flux), pixel_aper_nJy=ap, pixel_peak_nJy=pk))
        say(f"  {r.exp} {r.filt} det{det} x={x:.1f} y={y:.1f} cat={r.flux:.0f} aper={ap:.0f} peak={pk:.0f}")
        # latent predecessors: previous 2 exposures in program table
        mm = etab[etab.exp == r.exp]
        if len(mm):
            k = int(mm.k.iloc[0]); preds = []
            for back in (1, 2):
                if k-back >= 0:
                    p = etab.iloc[k-back]; preds.append((p.exp, str(p.filt), float(p.mjd)))
            for lo in latent_check(r.exp, int(det), str(r.filt), x, y, preds):
                lo.update(target_id=tid, tier=r.tier, filt=r.filt, exp=r.exp, det=int(det))
                lat_rows.append(lo)
                say(f"    latent prev={lo['prev_exp']} {lo['prev_filt']}: n6px={lo['n_within6px']} brightestAB6={lo['brightest_ab_6px']} status={lo['status']}")

pd.DataFrame(pix_rows).to_csv(f"{OUT}/vet_pixel.csv", index=False)
pd.DataFrame(lat_rows).to_csv(f"{OUT}/vet_latent.csv", index=False)
with open(f"{OUT}/vet_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE04")
