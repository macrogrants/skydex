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
sys.path.insert(0, "code/muse_intragroupstars")
from igs_lib import load_morph_dedup, primary_tier, xy_deg

PROGS = sys.argv[1:] or ["1049", "1061", "1062", "1084"]
os.makedirs("work/muse_intragroupstars/sample", exist_ok=True)
for prog in PROGS:
    S = pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    Md = load_morph_dedup(prog)
    dec0 = np.radians(np.median(S.dec.values))
    tr = cKDTree(xy_deg(Md.ra.values, Md.dec.values, dec0))
    d, idx = tr.query(xy_deg(S.ra.values, S.dec.values, dec0), k=1)
    ok = d <= 0.5 / 3600.0
    g = Md.iloc[idx[ok]].reset_index(drop=True)
    s = S[ok].reset_index(drop=True)
    pt = (~g.is_extended.values.astype(bool)) & (g.fluxfrac_radius_50.values <= 0.22) & \
         (np.abs(g.sharpness.values) <= 2.0) & (g.ellipticity.values <= 0.5) & (g.nn_distance.values >= 0.8)
    pt = np.nan_to_num(pt.astype(float), nan=0) > 0
    s = s[pt].reset_index(drop=True)
    prim = (s.sn158.values >= 8) & (s.snshort.values >= 5) & (s.m158.values >= 20) & (s.m158.values <= 26.5) & np.isfinite(s.C1.values)
    s = s[prim].reset_index(drop=True)
    s["tier"] = primary_tier(s.C1.values, prog)
    # galaxy-body masking: extended sources
    E = Md[Md.is_extended.values.astype(bool)].reset_index(drop=True)
    rmask = np.clip(4.0 * E.semimajor.values.astype(float), 1.5, 12.0)
    rmask = np.where(np.isfinite(rmask), rmask, 1.5)
    etr = cKDTree(xy_deg(E.ra.values, E.dec.values, dec0) * 3600.0)
    balls = etr.query_ball_point(xy_deg(s.ra.values, s.dec.values, dec0) * 3600.0, r=12.0)
    exy = xy_deg(E.ra.values, E.dec.values, dec0) * 3600.0
    sxy = xy_deg(s.ra.values, s.dec.values, dec0) * 3600.0
    masked = np.zeros(len(s), bool)
    for i, b in enumerate(balls):
        if b:
            dd = np.hypot(exy[b, 0] - sxy[i, 0], exy[b, 1] - sxy[i, 1])
            if np.any(dd <= rmask[b]):
                masked[i] = True
    print(prog, "primary point", len(s), "masked out", int(masked.sum()), flush=True)
    s = s[~masked].reset_index(drop=True)
    out = s[["ra", "dec", "m158", "C1", "sn158", "snshort", "tier"]].copy()
    out.to_parquet(f"work/muse_intragroupstars/sample/point_{prog}.parquet", index=False)
    # extended catalogue (masked positions + radii), subsample columns
    ext = pd.DataFrame(dict(ra=E.ra.values, dec=E.dec.values, semimajor=E.semimajor.values, rmask=rmask))
    ext.to_parquet(f"work/muse_intragroupstars/sample/extended_{prog}.parquet", index=False)
    mg = pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet", columns=["ra", "dec"])
    mg.to_parquet(f"work/muse_intragroupstars/sample/mergedpos_{prog}.parquet", index=False)
    print(prog, "saved point", len(out), "tier counts", out.tier.value_counts().to_dict(),
          "extended", len(ext), "mergedpos", len(mg), flush=True)
print("done")
