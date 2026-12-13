import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = "the project root"; OUT = ROOT + "/work/muse_satbleed/"
rng = np.random.default_rng(20261213)

PLAN = [("1049", ["f062","f158"], [2,2], "f158"),
        ("1062", ["f062","f158"], [2,2], "f158"),
        ("1084", ["f158","f184","f106"], [2,1,1], "f158")]
BINS = [(-99,15),(15,16),(16,17),(17,18),(18,19),(19,20)]
COLS_OK = ["label","det","x_psf","y_psf","ra","dec","ra_psf","dec_psf","kron_flux","psf_flux",
           "aper02_flux","aper04_flux","image_flags","psf_flags","sharpness","is_extended","nn_distance"]

def ab_of(flux):
    return np.where((flux>0)&np.isfinite(flux), 31.4-2.5*np.log10(np.where(flux>0,flux,np.nan)), np.nan)

def load_exposures(prog):
    E = pd.read_csv(f"{ROOT}/data/index/exposures_{prog}.csv", dtype={"exp":str})
    E["filtl"] = E["filt"].astype(str).str.lower()
    E = E.sort_values("start").reset_index(drop=True)
    return E

def catpath(prog, exp, filt):
    return f"{ROOT}/work/transients/cat/{prog}/{exp}_{filt}.parquet"

def targets_for(prog, exp, filt, exptime):
    f = catpath(prog, exp, filt)
    if not os.path.exists(f): return None
    import pyarrow.parquet as pq
    have = set(pq.read_schema(f).names)
    t = pd.read_parquet(f, columns=[c for c in COLS_OK if c in have])
    rows = []
    for det, p in t.groupby("det"):
        p = p.copy()
        p = p[np.isfinite(p.x_psf)&np.isfinite(p.y_psf)&(p.kron_flux>0)]
        if not len(p): continue
        p["ab"] = ab_of(p.kron_flux.to_numpy())
        p = p[(p.ab<20)&(p.x_psf>=270)&(p.x_psf<=3818)&(p.y_psf>=270)&(p.y_psf<=3818)]
        if not len(p): continue
        xy = np.c_[p.x_psf.to_numpy(), p.y_psf.to_numpy()]; kron = p.kron_flux.to_numpy()
        tree = cKDTree(xy)
        idxs = tree.query_ball_point(xy, 15.0)
        iso = np.ones(len(p), bool)
        for k, m in enumerate(idxs):
            for j in m:
                if j!=k and kron[j] > 0.10*kron[k]: iso[k]=False; break
        p = p[iso].reset_index(drop=True)
        if not len(p): continue
        p["sat"] = (p.image_flags.fillna(0).astype(int) & 2) != 0
        p["ab_bin"] = ""
        for lo,hi in BINS:
            lab = "<15" if lo==-99 else f"{lo}-{hi}"
            p.loc[(p.ab>=lo)&(p.ab<hi), "ab_bin"] = lab
        p = p[p.ab_bin!=""]
        # cap 6 per (det handled by loop, ab_bin, sat): seeded shuffle within group
        keep_idx = []
        for (b,s), q in p.groupby(["ab_bin","sat"], sort=False):
            idx = q.index.to_numpy()
            if len(idx) > 6: idx = rng.permutation(idx)[:6]
            keep_idx.extend(list(idx))
        p = p.loc[sorted(keep_idx)].reset_index(drop=True)
        for r in p.itertuples():
            rows.append(dict(prog=prog, exp=exp, filt=filt, exptime=float(exptime), det=int(r.det),
                x=float(r.x_psf), y=float(r.y_psf),
                ra=float(r.ra_psf) if np.isfinite(getattr(r,"ra_psf",np.nan)) else float(getattr(r,"ra",np.nan)),
                dec=float(r.dec_psf) if np.isfinite(getattr(r,"dec_psf",np.nan)) else float(getattr(r,"dec",np.nan)),
                label=int(r.label) if hasattr(r,"label") and np.isfinite(r.label) else -1,
                kron=float(r.kron_flux), psf_flux=float(r.psf_flux),
                aper02=float(r.aper02_flux), aper04=float(r.aper04_flux),
                ab=float(r.ab), ab_psf=float(ab_of(np.array([r.psf_flux]))[0]),
                sat=bool(r.sat), ab_bin=str(r.ab_bin),
                image_flags=int(r.image_flags), psf_flags=int(r.psf_flags),
                sharpness=float(r.sharpness), is_extended=bool(r.is_extended)))
    return pd.DataFrame(rows)

selected = []   # dicts prog,exp,filt,exptime,start
all_targets = []
expansion_log = []
for prog, filts, quotas, primary in PLAN:
    E = load_exposures(prog)
    taken = set()
    prog_frames = []
    for filt, q in zip(filts, quotas):
        cand = E[(E.filtl==filt)&(E.quality.astype(str)=="OK")] if "quality" in E else E[E.filtl==filt]
        n_taken = 0
        for r in cand.itertuples():
            if n_taken >= q: break
            if not os.path.exists(catpath(prog, str(r.exp), filt)): continue
            df = targets_for(prog, str(r.exp), filt, float(r.exptime))
            if df is None or not len(df): continue
            selected.append(dict(prog=prog, exp=str(r.exp), filt=filt, exptime=float(r.exptime), start=str(r.start)))
            taken.add(str(r.exp)); prog_frames.append(df); n_taken += 1
    if prog_frames:
        T0 = pd.concat(prog_frames, ignore_index=True); all_targets.append(T0)
    else:
        T0 = pd.DataFrame()
    # predeclared catalogue-only expansion (RULES): any prog x bin(<15,15-16,16-17) sat count <15
    def sat_counts(T):
        if not len(T): return {}
        s = T[(T.sat)&(T.ab_bin.isin(["<15","15-16","16-17"]))]
        return s.groupby("ab_bin").size().to_dict()
    counts = sat_counts(T0)
    need = [b for b in ["<15","15-16","16-17"] if counts.get(b,0) < 15]
    added = 0
    if need and added < 2:
        cand = E[(E.filtl==primary)]
        for r in cand.itertuples():
            if added >= 2: break
            if str(r.exp) in taken: continue
            if not os.path.exists(catpath(prog, str(r.exp), primary)): continue
            df = targets_for(prog, str(r.exp), primary, float(r.exptime))
            if df is None or not len(df): continue
            selected.append(dict(prog=prog, exp=str(r.exp), filt=primary, exptime=float(r.exptime), start=str(r.start)))
            taken.add(str(r.exp)); all_targets.append(df); added += 1
            expansion_log.append(f"{prog}: expansion for bins {need} added {r.exp} {primary} (catalogue-only, pre-pixel)")
            T0 = pd.concat(all_targets, ignore_index=True) if all_targets else T0
            counts = sat_counts(T0); need = [b for b in ["<15","15-16","16-17"] if counts.get(b,0) < 15]
            if not need: break

T = pd.concat(all_targets, ignore_index=True) if all_targets else pd.DataFrame()
# deterministic target_id by sorted key order (stable for resume in 02)
if len(T):
    T = T.sort_values(["prog","exp","filt","det","ab","x","y"]).reset_index(drop=True)
    T.insert(0, "target_id", np.arange(len(T)))
S = pd.DataFrame(selected).sort_values(["prog","start","exp"]).reset_index(drop=True) if selected else pd.DataFrame()
S.to_csv(OUT+"exposures_selected.csv", index=False)
T.to_csv(OUT+"targets.csv", index=False)
lines = []
lines.append(f"selected exposures: {len(S)}")
lines.append(S.to_string() if len(S) else "none")
lines.append(f"targets: {len(T)}")
if len(T):
    lines.append("\nby prog/filt/ab_bin/sat:")
    lines.append(T.groupby(["prog","filt","ab_bin","sat"]).size().to_string())
    lines.append("\nby prog/ab_bin (sat only):")
    lines.append(T[T.sat].groupby(["prog","ab_bin"]).size().to_string())
    lines.append(f"\ndetectors covered: {sorted(T.det.unique())}")
    lines.append(f"det-exposure images to read: {T.groupby(['prog','exp','filt','det']).ngroups}")
lines.append("\nexpansion log:")
lines.extend(expansion_log if expansion_log else ["none (no bin triggered the predeclared expansion)"])
open(OUT+"select_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
