import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
try:
    import pyarrow as pa; pa.set_cpu_count(1); pa.set_io_thread_count(1)
except Exception:
    pass

PROGS = ["1049", "1061", "1062", "1084"]
COLS = ["ra", "dec", "semimajor", "semiminor", "fwhm", "ellipticity", "nn_distance",
        "sharpness", "fluxfrac_radius_50", "is_extended", "filt"]

def morph_files(prog):
    f1 = sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    if f1:
        return f1, "highz"
    return sorted(glob.glob(f"work/muse_clusters/catraw/{prog}/*.parquet")), "catraw"

def load_morph(prog):
    files, src = morph_files(prog)
    parts = []
    for f in files:
        try:
            d = pd.read_parquet(f, columns=COLS)
        except Exception as e:
            print(prog, "skip", f, e, flush=True); continue
        d["filt"] = d["filt"].astype(str).str.lower()
        d = d[d.filt == "f158"]
        if len(d):
            parts.append(d)
    M = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    print(prog, "morph source", src, "files", len(files), "f158 rows", len(M), flush=True)
    return M

lines = []
for prog in PROGS:
    S = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    M = load_morph(prog)
    lines.append(f"== {prog} short={S.short_filt.iloc[0] if len(S) else '?'} sample2={len(S)} ==")
    if not len(M):
        lines.append(" no morphology"); continue
    # dedup morph by 0.5 arcsec grid keeping first
    key = (np.round(M.ra.values * 7200).astype(np.int64) * 1000003 +
           np.round(M.dec.values * 7200).astype(np.int64))
    Md = M.assign(k=key).drop_duplicates("k")
    lines.append(f" morph dedup05={len(Md)} is_extended_frac={Md.is_extended.mean():.3f}")
    lines.append(f" semimajor(arcsec?) percentiles extended: " +
                 ", ".join(f"p{q}={np.percentile(Md.loc[Md.is_extended,'semimajor'].dropna(),q):.3f}" for q in (10,50,90,99)) if Md.is_extended.any() else "")
    dec0 = np.radians(np.median(S.dec.values))
    def xy(ra, dec): return np.column_stack([ra * np.cos(dec0), dec])
    tr = cKDTree(xy(Md.ra.values, Md.dec.values))
    d, idx = tr.query(xy(S.ra.values, S.dec.values), k=1)
    ok = d <= 0.5 / 3600.0
    lines.append(f" sample2 matched<=0.5as: {ok.sum()}/{len(S)} ({ok.mean():.3f})")
    g = Md.iloc[idx[ok]].reset_index(drop=True)
    s = S[ok].reset_index(drop=True)
    pt = (~g.is_extended.values.astype(bool)) & (g.fluxfrac_radius_50.values <= 0.22) & \
         (np.abs(g.sharpness.values) <= 2.0) & (g.ellipticity.values <= 0.5) & (g.nn_distance.values >= 0.8)
    pt = np.nan_to_num(pt.astype(float), nan=0) > 0
    lines.append(f" point-cut pass among matched: {pt.sum()} ({pt.mean():.3f})")
    s2 = s[pt]
    lines.append(f" C1 all point: " + ", ".join(f"p{q}={np.percentile(s2.C1.dropna(),q):.3f}" for q in (5,16,50,84,95)) if len(s2) else "")
    b = s2[(s2.m158 >= 17) & (s2.m158 <= 20) & (s2.sn158 >= 20)]
    lines.append(f" bright point (17-20,sn>=20) n={len(b)} C1: " +
                 (", ".join(f"p{q}={np.percentile(b.C1.dropna(),q):.3f}" for q in (5,16,50,84,95)) if len(b) >= 20 else "n<20"))
    for lo, hi in [(19, 22), (22, 24), (24, 26.5)]:
        bb = s2[(s2.m158 >= lo) & (s2.m158 < hi)]
        lines.append(f" point m158 {lo}-{hi}: n={len(bb)} C1 med={bb.C1.median():.3f} p16={bb.C1.quantile(.16):.3f} p84={bb.C1.quantile(.84):.3f}" if len(bb) else f" point m158 {lo}-{hi}: n=0")
    # sn cuts effect
    lines.append(f" point sn158>=8 & snshort>=5: {int(((s2.sn158>=8)&(s2.snshort>=5)).sum())}")
    for c in ["fluxfrac_radius_50", "sharpness", "ellipticity", "semimajor"]:
        v = g[c].dropna().values
        lines.append(f" matched {c}: p16={np.percentile(v,16):.3f} med={np.percentile(v,50):.3f} p84={np.percentile(v,84):.3f}")
    print("\n".join(lines[-12:]), flush=True)
open("work/muse_intragroupstars/results/calibration.txt", "w").write("\n".join(lines) + "\n")
print("done")
