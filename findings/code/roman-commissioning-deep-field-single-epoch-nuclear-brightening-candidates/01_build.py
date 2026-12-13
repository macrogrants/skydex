import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import glob, json, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT = "work/muse_tdenuc"; os.makedirs(OUT, exist_ok=True)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]

def dedupe(df, fluxcol, rad_arcsec=1.0):
    df = df.sort_values(fluxcol, ascending=False).reset_index(drop=True)
    tree = cKDTree(unit(df.ra, df.dec)); keep = np.ones(len(df), bool)
    r = 2 * np.sin(np.radians(rad_arcsec / 3600) / 2)
    pairs = tree.query_pairs(r)
    parent = list(range(len(df)))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for i, j in pairs:
        ri, rj = find(i), find(j)
        if ri != rj: parent[max(ri, rj)] = min(ri, rj)
    roots = np.array([find(i) for i in range(len(df))])
    keep = ~pd.Series(roots).duplicated(keep=False).to_numpy() if False else np.array([r == i for i, r in enumerate(roots)])
    # brightest-first order: root is min index = brightest in its cluster
    return df[keep].reset_index(drop=True)

def ab(flux):
    return 31.4 - 2.5 * np.log10(np.where(np.asarray(flux, float) > 0, flux, np.nan))

targets_all = []
meta_by_prog = {}
for prog in ("1062", "1084"):
    chunks = sorted(glob.glob(f"work/highz/master/{prog}_*.parquet"))
    M = pd.concat([pd.read_parquet(c) for c in chunks], ignore_index=True)
    log(f"{prog} master pooled rows {len(M)} chunks {[os.path.basename(c) for c in chunks]}")
    ref = "f158" if "f4_f158" in M else "f184"
    f4 = pd.to_numeric(M[f"f4_{ref}"], errors="coerce"); f2 = pd.to_numeric(M[f"f2_{ref}"], errors="coerce")
    e2 = pd.to_numeric(M[f"e2_{ref}"], errors="coerce"); ext = pd.to_numeric(M[f"ext_{ref}"], errors="coerce")
    ndet = pd.to_numeric(M[f"ndet_{ref}"], errors="coerce"); psf = pd.to_numeric(M[f"psf_{ref}"], errors="coerce")
    gal = pd.DataFrame(dict(prog=prog, ra=M.ra, dec=M.dec, refflux=f4, refext=ext))[
        (ext >= 0.5) & (ab(f4) >= 17.5) & (ab(f4) <= 22.5) & (f2 / e2 >= 20) & (ndet >= 4) & np.isfinite(f4)]
    gal["kind"] = "galaxy"; gal = gal[np.isfinite(gal.ra) & np.isfinite(gal.dec)]
    before = len(gal); gal = dedupe(gal, "refflux"); log(f"{prog} galaxy parent {before} -> deduped {len(gal)}")
    star = pd.DataFrame(dict(prog=prog, ra=M.ra, dec=M.dec, refflux=psf, refext=ext))[
        (ext <= 0.2) & (ab(psf) >= 17.0) & (ab(psf) <= 22.0) & (psf / np.where(e2 > 0, e2, np.nan) >= 20) & (ndet >= 4) & np.isfinite(psf)]
    star["kind"] = "star"; star = star[np.isfinite(star.ra) & np.isfinite(star.dec)]
    star = dedupe(star, "refflux")
    if len(star) > 5000: star = star.sort_values("refflux", ascending=False).head(5000).reset_index(drop=True)
    log(f"{prog} star ensemble {len(star)} (SNR proxy frozen: psf_f158/e2_f158>=20)")
    targets_all += [gal, star]

# 1049 parent/stars from tde sample (read-only)
S = pd.read_parquet("work/tde/cosmos1049/sample.parquet")
log("1049 tde sample rows", len(S), "ext distinct:", sorted(pd.Series(S.ext).dropna().unique())[:10], "columns used: ra,dec,ext,f04,f02,fpsf,nrow")
f04 = pd.to_numeric(S.f04, errors="coerce")
gal = pd.DataFrame(dict(prog="1049", ra=S.ra, dec=S.dec, refflux=f04, refext=S.ext))[
    (pd.to_numeric(S.ext, errors="coerce") >= 0.5) & (ab(f04) >= 17.5) & (ab(f04) <= 22.5) & (pd.to_numeric(S.nrow, errors="coerce") >= 4) & np.isfinite(f04)]
gal["kind"] = "galaxy"; before = len(gal); gal = dedupe(gal, "refflux"); log(f"1049 galaxy parent {before} -> deduped {len(gal)}")
fpsf = pd.to_numeric(S.fpsf, errors="coerce")
star = pd.DataFrame(dict(prog="1049", ra=S.ra, dec=S.dec, refflux=fpsf, refext=S.ext))[
    (pd.to_numeric(S.ext, errors="coerce") <= 0.2) & (ab(fpsf) >= 17.0) & (ab(fpsf) <= 22.0) & (pd.to_numeric(S.nrow, errors="coerce") >= 4) & np.isfinite(fpsf)]
star["kind"] = "star"; star = dedupe(star, "refflux")
if len(star) > 5000: star = star.sort_values("refflux", ascending=False).head(5000).reset_index(drop=True)
log(f"1049 star ensemble {len(star)} (tde sample fpsf AB[17,22], ext<=0.2)")
targets_all += [gal, star]

T = pd.concat(targets_all, ignore_index=True)
T["tid"] = T.groupby("prog").cumcount()
T = T.reset_index(drop=True)
T.to_csv(f"{OUT}/targets.csv", index=False)
log("targets total", len(T), T.groupby(["prog", "kind"]).size().to_dict())

# meta: cell centres + (visit,filt)->date
points = []
COLS = ["ra", "dec", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err", "image_flags", "visit", "filt"]
for prog in ("1049", "1062", "1084"):
    metas = sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))
    Me = pd.concat([pd.read_csv(m, dtype={"visit": str}) for m in metas], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
    Me["date"] = pd.to_datetime(Me.t_mean).dt.date.astype(str)
    vmap = Me.groupby(["visit", "filt"])["date"].agg(lambda s: s.mode().iloc[0]).to_dict()
    nu = Me.groupby(["visit", "filt"])["date"].nunique()
    log(f"{prog} meta (visit,filt) with >1 date: {int((nu>1).sum())} of {len(nu)}")
    centres = Me.drop_duplicates("cell")[["cell", "ra_c", "dec_c"]].reset_index(drop=True)
    meta_by_prog[prog] = (centres, vmap)
    Tp = T[T.prog == prog].reset_index(drop=True)
    ctree = cKDTree(unit(centres.ra_c, centres.dec_c))
    _, cidx = ctree.query(unit(Tp.ra, Tp.dec))
    Tp = Tp.assign(cell=centres.cell.to_numpy()[cidx])
    T.loc[T.prog == prog, "cell"] = Tp.cell.to_numpy()
    cells = sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    log(f"{prog}: {len(Tp)} targets, {len(cells)} cell files")
    by_cell = {c: g for c, g in Tp.groupby("cell")}
    npts = 0
    for ci, cf in enumerate(cells):
        cell = os.path.basename(cf)[:-8]
        g = by_cell.get(cell)
        if g is None: continue
        D = pd.read_parquet(cf, columns=COLS)
        D = D[np.isfinite(D.ra) & np.isfinite(D.dec)]
        if not len(D): continue
        tree = cKDTree(unit(D.ra, D.dec))
        r = 2 * np.sin(np.radians(0.5 / 3600) / 2)
        hits = tree.query_ball_point(unit(g.ra, g.dec), r)
        rows = []
        for gi, idxs in enumerate(hits):
            if not idxs: continue
            sub = D.iloc[idxs]
            sep = np.hypot((sub.ra.to_numpy() - g.ra.iloc[gi]) * np.cos(np.radians(g.dec.iloc[gi])) * 3600,
                           (sub.dec.to_numpy() - g.dec.iloc[gi]) * 3600)
            sub = sub.assign(_sep=sep, _tid=int(g.tid.iloc[gi]), _kind=g.kind.iloc[gi])
            rows.append(sub)
        if not rows: continue
        R = pd.concat(rows, ignore_index=True)
        R = R[np.isfinite(R.aper02_flux) & np.isfinite(R.aper02_flux_err) & (R.aper02_flux_err > 0)]
        R = R[(R.aper02_flux / R.aper02_flux_err) >= 3]
        # dedupe same target/visit/filt: keep nearest (smallest sep)
        R = R.sort_values("_sep").drop_duplicates(["_tid", "visit", "filt"], keep="first")
        R["prog"] = prog; R["cellname"] = cell
        R["date"] = [vmap.get((str(v), str(f)), "") for v, f in zip(R.visit, R.filt)]
        keep = R[R.date != ""]
        points.append(keep)
        npts += len(keep)
        if ci % 200 == 0: log(f"  {prog} cell {ci}/{len(cells)} points so far {npts}")
    log(f"{prog} done points {npts}")

P = pd.concat(points, ignore_index=True)
P = P.rename(columns=dict(aper02_flux="f02", aper02_flux_err="e02", aper04_flux="f04", aper04_flux_err="e04", _tid="tid", _kind="kind", _sep="sep"))
P = P[["prog", "tid", "kind", "cellname", "filt", "visit", "date", "ra", "dec", "f02", "e02", "f04", "e04", "image_flags", "sep"]]
P.to_parquet(f"{OUT}/points.parquet", index=False)
T.to_csv(f"{OUT}/targets.csv", index=False)
log("points total", len(P)); log(P.groupby(["prog", "kind"]).size().to_dict())
log("bit30 fraction:", float((((P.image_flags.to_numpy("int64") >> 30) & 1).mean())) if len(P) else None)
open(f"{OUT}/build_log.txt", "w").write("\n".join(LOG) + "\n")
print("DONE")
