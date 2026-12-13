import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import glob
import numpy as np, pandas as pd
sys.path.insert(0, "code")
import s3util, asdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

OUT = "work/muse_tdenuc"; TMP = f"{OUT}/tmp_px"; os.makedirs(TMP, exist_ok=True); os.makedirs(f"{OUT}/stamps", exist_ok=True)
def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]

T = pd.read_csv(f"{OUT}/targets.csv")
CAND = pd.read_csv(f"{OUT}/candidates.csv") if os.path.exists(f"{OUT}/candidates.csv") else pd.DataFrame()
SCR = pd.read_csv(f"{OUT}/scrambles.csv") if os.path.exists(f"{OUT}/scrambles.csv") else pd.DataFrame()
DP = pd.read_parquet(f"{OUT}/datepoints.parquet")
PTS = pd.read_parquet(f"{OUT}/points.parquet", columns=["prog", "tid", "kind", "filt", "visit", "date"])
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

# ---------- dedupe lists ----------
lists = {}
try:
    v = pd.read_csv("skydex/tde/roman-commissioning-variable-nuclei/variable_nuclei.csv", usecols=["id", "ra", "dec"])
    lists["PR787_variable_nuclei"] = v
except Exception as e: log("PR787 list failed", repr(e)[:120])
try:
    v = pd.read_csv("skydex/tde/roman-commissioning-tde-search-null/all_objects.csv", usecols=["id", "ra", "dec", "verdict"])
    lists["PR612_tde_all_objects"] = v
except Exception as e: log("PR612 list failed", repr(e)[:120])
try:
    agn = pd.read_csv("work/muse_agnexpoch/agn_targets_infield.csv")
    cr = pd.read_csv("work/muse_agnexpoch/candidates_raw.csv")
    m = cr.merge(agn.reset_index().rename(columns={"index": "tid"}), on="tid", how="inner")
    m = m[m.candidate == 1] if "candidate" in m else m
    lists["agnexpoch_candidates"] = pd.DataFrame(dict(id="tid" + m.tid.astype(str), ra=m.ra_roman, dec=m.dec_roman))
    lists["agnexpoch_tid709"] = pd.DataFrame([dict(id="tid709", ra=58.79215, dec=-49.36079)])
except Exception as e: log("agnexpoch list failed", repr(e)[:120])
try:
    v = pd.read_csv("work/muse_deepvar/results/sample.csv", usecols=["rid", "ra", "dec"])
    lists["deepvar_star_sample"] = v.rename(columns=dict(rid="id"))
except Exception as e: log("deepvar list failed", repr(e)[:120])

def nearest(ra, dec, df):
    if df is None or not len(df): return np.nan, ""
    tree = cKDTree(unit(df.ra, df.dec))
    d, i = tree.query(unit([ra], [dec]))
    sep = float(2 * np.arcsin(min(1.0, d[0] / 2)) * 206265)
    return sep, str(df.id.iloc[int(i[0])]) if "id" in df else ""

# ---------- pixel helpers (adapted from muse_agnexpoch 03_pixel.py, read-only source) ----------
def open_image(path):
    with asdf.open(path) as af:
        tree = af.tree
        node = tree.get("roman", tree)  # L3 coadd: tree['roman'].data / .meta.wcs (verified 2026-12-13)
        d = node["data"]
        arr = np.asarray(d.data if hasattr(d, "data") else d, dtype=float)
        wcs = None
        meta = node.get("meta", {}) if hasattr(node, "get") else {}
        for cand in [meta.get("wcs") if hasattr(meta, "get") else None, tree.get("wcs")]:
            if cand is not None: wcs = cand; break
        return arr, wcs

def sky_to_pix(wcs, ra, dec):
    try:
        from astropy.coordinates import SkyCoord
        import astropy.units as u
        sc = SkyCoord(ra * u.deg, dec * u.deg, frame="icrs")
        x, y = wcs.world_to_pixel(sc)
        return float(np.atleast_1d(x)[0]), float(np.atleast_1d(y)[0])
    except Exception:
        x, y = wcs(ra, dec)
        return float(np.atleast_1d(x)[0]), float(np.atleast_1d(y)[0])

def aperture(arr, wcs, ra, dec, diam_arcsec=0.4):
    x, y = sky_to_pix(wcs, ra, dec); ps = 0.11
    r_ap = (diam_arcsec / 2) / ps; r_in, r_out = 0.8 / ps, 1.2 / ps
    x0, x1 = int(max(0, x - 20)), int(min(arr.shape[1], x + 21)); y0, y1 = int(max(0, y - 20)), int(min(arr.shape[0], y + 21))
    sub = arr[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); m = np.isfinite(sub)
    bgm = m & (d >= r_in) & (d <= r_out)
    bg = float(np.median(sub[bgm])) if bgm.sum() > 10 else 0.0
    return float(np.nansum(sub[m & (d <= r_ap)] - bg))

def stamp_png(arr, wcs, ra, dec, path, title):
    try:
        x, y = sky_to_pix(wcs, ra, dec)
        x0, x1 = int(max(0, x - 15)), int(min(arr.shape[1], x + 16)); y0, y1 = int(max(0, y - 15)), int(min(arr.shape[0], y + 16))
        sub = arr[y0:y1, x0:x1]
        fig, ax = plt.subplots(figsize=(3, 3))
        v = np.nanpercentile(sub, 99.5) if np.isfinite(sub).any() else 1
        ax.imshow(np.clip(sub, -0.2 * v, v), origin="lower", cmap="viridis")
        ax.plot(x - x0, y - y0, "r+", ms=12); ax.set_title(title, fontsize=8); ax.set_xticks([]); ax.set_yticks([])
        fig.tight_layout(); fig.savefig(path, dpi=90); plt.close(fig)
    except Exception as e:
        log("stamp failed", repr(e)[:100])

def meta_maps(prog):
    metas = sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))
    Me = pd.concat([pd.read_csv(m, dtype={"visit": str}) for m in metas], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
    Me["date"] = pd.to_datetime(Me.t_mean).dt.date.astype(str)
    return Me

rows = []
_done = set()
if os.path.exists(f"{OUT}/vet_partial.csv"):  # resume after timeout kill (stdout-salvaged rows)
    _P = pd.read_csv(f"{OUT}/vet_partial.csv")
    rows = _P.to_dict("records")
    _done = {(str(r["prog"]), int(r["tid"])) for r in rows}
    log("resume: salvaged", len(rows), "rows")
LOO = pd.read_csv(f"{OUT}/loo_galaxies.csv") if os.path.exists(f"{OUT}/loo_galaxies.csv") else pd.DataFrame()
pix_count = {}
for _r in rows:
    if isinstance(_r.get("pixel_notes"), str) and _r["pixel_notes"]:
        pix_count[str(_r["prog"])] = pix_count.get(str(_r["prog"]), 0) + 1
if len(CAND):
    cand = CAND[CAND.cls == "bright-single-date"].sort_values("maxz", ascending=False)
    log("single-date candidates", len(cand), "multi-date", int((CAND.cls.str.contains("multi")).sum()) if len(CAND) else 0)
    for r in cand.itertuples():
        if (str(r.prog), int(r.tid)) in _done: continue
        t = T[(T.prog.astype(str) == str(r.prog)) & (T.tid.astype(int) == int(r.tid))]
        if not len(t): continue
        t = t.iloc[0]; ra, dec = float(t.ra), float(t.dec); cell = str(t.cell)
        dd = {}
        for nm, df in lists.items():
            sep, oid = nearest(ra, dec, df); dd[nm] = (sep, oid)
        ded = ";".join(f"{nm}:{oid}@{sep:.2f}" for nm, (sep, oid) in dd.items() if np.isfinite(sep) and sep <= 2.0)
        # scramble p (passer rows)
        pscr = np.nan
        if len(SCR):
            s = SCR[(SCR.src == "passer") & (SCR.prog.astype(str) == str(r.prog)) & (SCR.tid == int(r.tid))]
            if len(s): pscr = float(s.p.iloc[0])
        # catalogue excess per passing filter-date
        lp = LOO[(LOO.prog.astype(str) == str(r.prog)) & (LOO.tid == int(r.tid)) & (LOO.passed) & (LOO.gate04)] if len(LOO) else LOO
        rec = dict(prog=str(r.prog), tid=int(r.tid), ra=ra, dec=dec, cell=cell, best_date=str(r.best_date),
                   best_filt=str(r.best_filt), maxz=float(r.maxz), maxfrac=float(r.maxfrac),
                   scramble_p=pscr, dedupe=ded, field_class=str(r.field_class))
        pixel_ok = None; pix_notes = []
        _capkey = str(r.prog)
        _overcap = pix_count.get(_capkey, 0) >= 40
        # Amendment A2 (2026-12-13): scramble p is a diagnostic, not a gate
        if ded == "" and _overcap:
            pix_notes.append("above frozen 40/field pixel cap (sorted by maxz); catalogue-level only")
        if ded == "" and not _overcap:
            pix_count[_capkey] = pix_count.get(_capkey, 0) + 1
            # pixel check on best passing filter
            Me = meta_maps(str(r.prog))
            lp = lp.sort_values("z", ascending=False).head(1)  # Amendment A3: best passing filter only
            for lp_r in lp.itertuples():
                filt = str(lp_r.filt); bdate = str(lp_r.date)
                # baseline date: first other date in datepoints for this series
                gdates = sorted(DP[(DP.prog.astype(str) == str(r.prog)) & (DP.tid == int(r.tid)) & (DP.filt == filt)].date.astype(str))
                others = [d for d in gdates if d != bdate]
                if not others: continue
                base_date = others[0]
                def visit_for(date):
                    mm = Me[(Me.cell == cell) & (Me.filt == filt) & (Me.date == date)]
                    return str(mm.visit.iloc[0]) if len(mm) else ""
                vb, v0 = visit_for(bdate), visit_for(base_date)
                if not vb or not v0:
                    pix_notes.append(f"{filt}:no-meta-visit b={vb} base={v0}"); continue
                vals = {}
                for tag, vv in (("bright", vb), ("base", v0)):
                    key = f"roman/public/{r.prog}/L3/r0{r.prog}_p_v{vv}_{cell}_{filt}_coadd.asdf"
                    dest = f"{TMP}/{cell}_{filt}_{vv}.asdf"
                    try:
                        s3util.get(key, dest)
                        arr, wcs = open_image(dest)
                        cosd = np.cos(np.radians(dec))
                        offs = dict(centre=(ra, dec), E=(ra + 2 / 3600 / cosd, dec), W=(ra - 2 / 3600 / cosd, dec),
                                    N=(ra, dec + 2 / 3600), S=(ra, dec - 2 / 3600))
                        vals[tag] = {k: aperture(arr, wcs, a, b) for k, (a, b) in offs.items()}
                        if tag == "bright":
                            stamp_png(arr, wcs, ra, dec, f"{OUT}/stamps/{r.prog}_{int(r.tid)}_{filt}_bright.png", f"{r.prog} tid{int(r.tid)} {filt} bright {bdate}")
                        else:
                            stamp_png(arr, wcs, ra, dec, f"{OUT}/stamps/{r.prog}_{int(r.tid)}_{filt}_base.png", f"{r.prog} tid{int(r.tid)} {filt} base {base_date}")
                    except Exception as e:
                        pix_notes.append(f"{filt}:{tag}:FAIL {repr(e)[:120]}")
                    finally:
                        if os.path.exists(dest): os.remove(dest)
                if "bright" in vals and "base" in vals:
                    cex = vals["bright"]["centre"] - vals["base"]["centre"]
                    cfrac = cex / vals["base"]["centre"] if vals["base"]["centre"] != 0 else np.nan
                    disp_ok = all((vals["bright"][k] - vals["base"][k]) < 0.5 * cex for k in ("E", "W", "N", "S") if cex > 0)
                    catfrac04 = float(lp_r.frac04)
                    ok = bool(cex > 0 and np.isfinite(cfrac) and cfrac >= 0.5 * catfrac04 and disp_ok)
                    pix_notes.append(f"{filt}:cex={cex:.4g} cfrac={cfrac:.3f} catfrac04={catfrac04:.3f} disp_ok={disp_ok} ok={ok}")
                    pixel_ok = ok if pixel_ok is None else (pixel_ok and ok)
            if pixel_ok is None: pixel_ok = False
        rec["pixel_pass"] = pixel_ok; rec["pixel_notes"] = " | ".join(pix_notes)
        rec["claim_ready_pre_latent"] = bool(pixel_ok and ded == "")
        rows.append(rec)
        log(rec)
        pd.DataFrame(rows).to_csv(f"{OUT}/vet.csv", index=False)  # incremental (timeout-safe)
V = pd.DataFrame(rows); V.to_csv(f"{OUT}/vet.csv", index=False)
open(f"{OUT}/03_log.txt", "w").write("\n".join(LOG) + "\n")
print("DONE03", len(V))
