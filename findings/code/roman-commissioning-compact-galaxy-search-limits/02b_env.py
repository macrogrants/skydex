import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Amendment A2 environment association on v2 catalogue passers.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
A = pd.read_csv("work/muse_compactgal/results/candidates_v2.csv")
print("v2 passers", len(A), A.groupby("prog").size().to_dict(), flush=True)
def mag(D, f):
    x = D["f2_" + f].to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(x > 0, 31.4 - 2.5 * np.log10(np.where(x > 0, x, np.nan)), np.nan)
def load_master(prog):
    if prog == "1062": fs = ["work/highz/master/1062_0.parquet", "work/highz/master/1062_1.parquet"]
    elif prog == "1084": fs = [f"work/highz/master/1084_{i}.parquet" for i in range(4)]
    elif prog == "1049": fs = ["work/muse_compactgal/master/1049_0.parquet"]
    else: fs = ["work/muse_compactgal/master/1061_0.parquet"]
    return pd.concat([pd.read_parquet(p) for p in fs], ignore_index=True)
out = []
summary = {}
for prog_i, sub in A.groupby("prog"):
    prog = str(prog_i)
    D = load_master(prog)
    m158 = mag(D, "f158"); sn158 = D.f2_f158.to_numpy(float) / D.e2_f158.to_numpy(float)
    dates = D.t1_f158.to_numpy(float) - D.t0_f158.to_numpy(float) if "t1_f158" in D else np.zeros(len(D))
    nsn_all = np.zeros(len(D)); nsn_filt = np.zeros(len(D))
    for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
        if "nsn5_" + f in D:
            nsn_all += D["nsn5_" + f].to_numpy(float); nsn_filt += (D["nsn5_" + f].to_numpy(float) >= 1)
    Q = (D.f2_f158.to_numpy(float) > 0) & (sn158 >= 8) & (m158 >= 19.0) & (m158 <= 24.5) & \
        ((D.nsn5_f158.to_numpy(float) >= 2) | ((D.ndet_f158.to_numpy(float) >= 2) & (dates > 1)) | ((nsn_all >= 3) & (nsn_filt >= 3)))
    host = Q & (m158 <= 19.5) & (D.ext_f158.to_numpy(float) >= 0.50) & (D.r50_f158.to_numpy(float) >= 0.60)
    H = D[host]; print(prog, "hosts", int(host.sum()), flush=True)
    def xy(ra, dec, dec0): return np.c_[ra * np.cos(np.radians(dec0)), dec] * 3600.0
    dec0 = float(sub.dec.mean())
    tree_h = cKDTree(xy(H.ra.to_numpy(float), H.dec.to_numpy(float), dec0)) if len(H) else None
    # cluster centres wave-1
    cen = []
    try:
        C = pd.read_csv("work/muse_clusters/results/real_all_matched.csv", dtype={"prog": str})
        C = C[(C["prog"] == prog) & (C["nearest_name"].astype(str).str.strip().isin(["", "[]"]) == False)]
        cen = list(zip(C.ra.to_numpy(float), C.dec.to_numpy(float)))
        print(prog, "known-cluster centres", len(cen), flush=True)
    except Exception as e:
        print(prog, "no matched centres", repr(e))
    centres = np.array(cen) if cen else np.zeros((0, 2))
    tree_c = cKDTree(xy(centres[:, 0], centres[:, 1], dec0)) if len(centres) else None
    s = sub.copy()
    pra, pdec = s.ra.to_numpy(float), s.dec.to_numpy(float)
    pts = xy(pra, pdec, dec0)
    s["dist_host_arcsec"] = tree_h.query(pts)[0] if tree_h else np.nan
    s["dist_cluster_arcsec"] = tree_c.query(pts)[0] if tree_c else np.nan
    s["E2_host60"] = s.dist_host_arcsec <= 60
    s["E1_cluster180"] = s.dist_cluster_arcsec <= 180
    if prog == "1061":
        d_ab = np.hypot((pra - 52.725) * np.cos(np.radians(pdec)), pdec + 52.39) * 3600
        s["dist_abell3128_arcsec"] = d_ab; s["E1_cluster180"] = s["E1_cluster180"] | (d_ab <= 600)
    else:
        s["dist_abell3128_arcsec"] = np.nan
    s["env_pass"] = s["E1_cluster180"] | s["E2_host60"]
    summary[prog] = dict(n_v2=int(len(s)), n_E1=int(s.E1_cluster180.sum()), n_E2=int(s.E2_host60.sum()),
                         n_both=int((s.E1_cluster180 & s.E2_host60).sum()), n_env=int(s.env_pass.sum()),
                         n_hosts=int(host.sum()), n_wave1_centres=int(len(centres)))
    print(prog, summary[prog], flush=True)
    out.append(s)
B = pd.concat(out, ignore_index=True)
B.to_csv("work/muse_compactgal/results/candidates_v2_env.csv", index=False)
json.dump(summary, open("work/muse_compactgal/results/env_summary.json", "w"), indent=1)
E = B[B.env_pass]
print("ENV passers total", len(E), E.groupby("prog").size().to_dict() if len(E) else {}, flush=True)
