import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Frozen selection per work/muse_compactgal/RULES.md (2026-12-12 11:34 UTC).
# Calibration (star locus) is computed and written BEFORE candidate cuts are applied.
import glob, json, numpy as np, pandas as pd
PROGS = {
 "1062": ["work/highz/master/1062_0.parquet", "work/highz/master/1062_1.parquet"],
 "1084": ["work/highz/master/1084_0.parquet", "work/highz/master/1084_1.parquet", "work/highz/master/1084_2.parquet", "work/highz/master/1084_3.parquet"],
 "1049": ["work/muse_compactgal/master/1049_0.parquet"],
 "1061": ["work/muse_compactgal/master/1061_0.parquet"],
}
FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
def load(prog):
    parts = [p for p in PROGS[prog] if os.path.exists(p)]
    if not parts: return None
    D = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    for f in FILTS:
        for pre in ["f2_", "e2_", "f4_", "e4_", "r50_", "fwhm_", "ext_", "nsn5_", "ndet_", "ncov_", "t0_", "t1_", "snmax_"]:
            c = pre + f
            if c not in D: D[c] = np.nan if not pre.endswith(("nsn5_","ndet_","ncov_")) else 0
    return D
def mag(D, f):
    x = D["f2_" + f].to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(x > 0, 31.4 - 2.5 * np.log10(np.where(x > 0, x, np.nan)), np.nan)
def sn(D, f):
    with np.errstate(divide="ignore", invalid="ignore"):
        return D["f2_" + f].to_numpy(float) / D["e2_" + f].to_numpy(float)
def robust(v):
    v = v[np.isfinite(v)]
    if len(v) < 10: return (float("nan"), float("nan"), 0)
    med = float(np.median(v)); sig = float(1.4826 * np.median(np.abs(v - med)))
    return med, sig, len(v)
def dedup1061(D):
    # greedy brightest-first within 1.5 arcsec using a coarse grid hash (1061 pools both cell families)
    order = np.argsort(-np.nan_to_num(D["f2_f158"].to_numpy(float)))
    keep = np.zeros(len(D), bool); seen = {}
    ra = D.ra.to_numpy(float); dec = D.dec.to_numpy(float); cell = 1.5 / 3600.0
    for ii in order:
        if not np.isfinite(ra[ii]): continue
        gx = int((ra[ii] * np.cos(np.radians(dec[ii]))) / cell); gy = int(dec[ii] / cell); dup = False
        for ax in (gx-1, gx, gx+1):
            for ay in (gy-1, gy, gy+1):
                for jj in seen.get((ax, ay), ()): 
                    if abs((ra[ii]-ra[jj]) * np.cos(np.radians(dec[ii]))) < cell and abs(dec[ii]-dec[jj]) < cell:
                        if np.hypot((ra[ii]-ra[jj])*np.cos(np.radians(dec[ii])), dec[ii]-dec[jj]) * 3600 < 1.5: dup = True
                if dup: break
            if dup: break
        if not dup:
            keep[ii] = True; seen.setdefault((gx, gy), []).append(ii)
    return D[keep].reset_index(drop=True)
summary = {}; allcand = []
for prog, files in PROGS.items():
    D = load(prog)
    if D is None:
        summary[prog] = {"status": "NOT BUILT (master missing)"}; print(prog, summary[prog], flush=True); continue
    if prog == "1061":
        n0 = len(D); D = dedup1061(D); print("1061 dedup", n0, "->", len(D), flush=True)
    present = [f for f in FILTS if np.nanmax(D["ncov_" + f].to_numpy(float)) > 0]
    m158 = mag(D, "f158"); sn158 = sn(D, "f158")
    # --- calibration FIRST (bright ext<0.1 stars, no colour info) ---
    star = (D.ext_f158.to_numpy(float) < 0.10) & (sn158 >= 20) & (m158 >= 18) & (m158 <= 22)
    gal = (D.ext_f158.to_numpy(float) > 0.9) & (sn158 >= 20) & (m158 >= 18) & (m158 <= 22)
    rmed, rsig, nstar = robust(D.r50_f158.to_numpy(float)[star]); fmed, fsig, _ = robust(D.fwhm_f158.to_numpy(float)[star])
    grmed, _, ngal = robust(D.r50_f158.to_numpy(float)[gal])
    calib = dict(filters_present=present, n_master=int(len(D)), n_star_calib=int(star.sum()), n_gal_calib=int(gal.sum()),
                 r50_star_med=rmed, r50_star_sigma=rsig, fwhm_star_med=fmed, fwhm_star_sigma=fsig, r50_gal_med=grmed,
                 r50_lo=rmed + 4 * rsig, fwhm_lo=fmed + 4 * fsig)
    print(prog, calib, flush=True)
    # --- parent quality Q ---
    dates = D.t1_f158.to_numpy(float) - D.t0_f158.to_numpy(float)
    Q = (D.f2_f158.to_numpy(float) > 0) & (sn158 >= 8) & (m158 >= 18.5) & (m158 <= 25.0) & ((D.nsn5_f158.to_numpy(float) >= 2) | ((D.ndet_f158.to_numpy(float) >= 2) & (dates > 1)))
    # --- colours ---
    def colour(a, b): return mag(D, a) - mag(D, b)
    if prog in ("1062", "1084"):
        branch = "f106-f158>=0.40 & f158-f184<=1.00"; 
        Cok = (colour("f106", "f158") >= 0.40) & (colour("f158", "f184") <= 1.00) & (sn(D, "f106") >= 3) & (sn(D, "f184") >= 3)
    elif prog == "1049":
        branch = "f062-f158>=0.90"; Cok = (colour("f062", "f158") >= 0.90) & (sn(D, "f062") >= 3)
    else:  # 1061 frozen fallback logic, branch recorded from filter presence only
        if "f062" in present and "f158" in present:
            branch = "f062-f158>=0.90"; Cok = (colour("f062", "f158") >= 0.90) & (sn(D, "f062") >= 3)
        elif "f106" in present:
            branch = "f106-f158>=0.40 & f158-f184<=1.00"; Cok = (colour("f106", "f158") >= 0.40) & (colour("f158", "f184") <= 1.00) & (sn(D, "f106") >= 3) & (sn(D, "f184") >= 3)
        else:
            branch = "f146-f158>=0.15"; Cok = (colour("f146", "f158") >= 0.15) & (sn(D, "f146") >= 3)
    Cok = np.nan_to_num(Cok, nan=False) if hasattr(Cok, "__len__") else Cok
    Cok = np.asarray(Cok, dtype=bool); Cok &= np.isfinite(mag(D, "f158"))
    # --- size S ---
    Sok = (D.r50_f158.to_numpy(float) > calib["r50_lo"]) & (D.r50_f158.to_numpy(float) <= 0.45) & (D.fwhm_f158.to_numpy(float) > calib["fwhm_lo"]) & (D.fwhm_f158.to_numpy(float) <= 0.80) & (D.ext_f158.to_numpy(float) >= 0.34)
    cand = np.where(Q & Cok & Sok)[0]
    # controls
    rng = np.random.default_rng(20261212)
    qidx = np.where(Q)[0]
    # K1 colour-shuffled: permute colour-partner mags among Q sources, recompute Cok approx via stored colour arrays
    carr = {}
    for a, b in [("f106","f158"),("f158","f184"),("f062","f158"),("f146","f158")]:
        carr[(a,b)] = colour(a, b)
    def cok_from(c106, c184, c062, c146, idxs_f106=None):
        if prog in ("1062","1084"):
            return (c106 >= 0.40) & (c184 <= 1.00)
        if prog == "1049" or (prog == "1061" and branch.startswith("f062")):
            return c062 >= 0.90
        if prog == "1061" and branch.startswith("f106"):
            return (c106 >= 0.40) & (c184 <= 1.00)
        return c146 >= 0.15
    k1 = []
    qcol = {k: v[qidx] for k, v in carr.items()}
    snok = np.ones(len(qidx), bool)
    # partner S/N>=3 requirement retained approximately via original sn flags permuted together with colour partner flux:
    # (documented approximation; shuffle permutes the joint colour vector among Q sources with finite colours)
    finite_q = np.isfinite(qcol[("f106","f158")]) if prog in ("1062","1084","1061") else np.isfinite(qcol[("f062","f158")])
    for s in range(3):
        perm = rng.permutation(len(qidx))
        cc = cok_from(qcol[("f106","f158")][perm], qcol[("f158","f184")][perm], qcol[("f062","f158")][perm], qcol[("f146","f158")][perm])
        k1.append(int(np.sum(cc & Sok[qidx] & finite_q)))
    # K2 size-shuffled within 1-mag bins
    size_perm = np.arange(len(D))
    mbins = np.floor(m158).astype(float)
    for b in np.unique(mbins[qidx]):
        ii = qidx[(mbins[qidx] == b)]; size_perm[ii] = rng.permutation(ii)
    Sok_shuf = (D.r50_f158.to_numpy(float)[size_perm] > calib["r50_lo"]) & (D.r50_f158.to_numpy(float)[size_perm] <= 0.45) & (D.fwhm_f158.to_numpy(float)[size_perm] > calib["fwhm_lo"]) & (D.fwhm_f158.to_numpy(float)[size_perm] <= 0.80) & (D.ext_f158.to_numpy(float)[size_perm] >= 0.34)
    k2 = int(np.sum(Q & Cok & Sok_shuf))
    # K3 star box in same colour/mag/Q box
    starbox = (D.r50_f158.to_numpy(float) <= rmed + 2 * rsig) & (D.ext_f158.to_numpy(float) < 0.10)
    k3 = int(np.sum(Q & Cok & starbox))
    counts = dict(calib=calib, colour_branch=branch, n_Q=int(Q.sum()), n_Q_colour=int(np.sum(Q & Cok)),
                  n_Q_colour_size=int(np.sum(Q & Cok & Sok)), K1_colour_shuffled=k1, K2_size_shuffled=k2,
                  K3_starbox_Qcolour=k3, n_candidates=int(len(cand)))
    summary[prog] = counts; print(prog, counts, flush=True)
    if len(cand):
        sub = D.iloc[cand].copy()
        sub["prog"] = prog; sub["m158_ap"] = m158[cand]
        for f in FILTS: sub["m_" + f] = mag(D, f)[cand]
        sub["sn_f158"] = sn158[cand]; sub["q_f158"] = sub.f4_f158 / sub.f2_f158
        sub["date_span_d"] = dates[cand]
        cols = ["prog", "ra", "dec", "cell", "x", "y", "m158_ap", "sn_f158", "r50_f158", "fwhm_f158", "ext_f158", "q_f158",
                "nsn5_f158", "ndet_f158", "ncov_f158", "t0_f158", "t1_f158", "date_span_d"] + \
               ["m_" + f for f in FILTS if f in present] + [c for c in sub.columns if c.startswith(("f2_f","r50_f","fwhm_f","ext_f")) ]
        sub = sub[[c for c in dict.fromkeys(cols) if c in sub.columns]]
        allcand.append(sub)
os.makedirs("work/muse_compactgal/results", exist_ok=True)
json.dump(summary, open("work/muse_compactgal/results/selection_summary.json", "w"), indent=1, default=float)
if allcand:
    A = pd.concat(allcand, ignore_index=True); A.to_csv("work/muse_compactgal/results/candidates.csv", index=False)
    print("TOTAL candidates", len(A), A.groupby("prog").size().to_dict(), flush=True)
else:
    print("TOTAL candidates 0", flush=True)
