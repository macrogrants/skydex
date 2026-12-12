import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# v2 selection per RULES.md Amendment A1 (2026-12-12 11:41 UTC).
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
            if c not in D: D[c] = np.nan if pre in ("f2_","e2_","f4_","e4_","r50_","fwhm_","ext_","t0_","t1_","snmax_") else 0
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
    if len(v) < 20: return (np.nan, np.nan, int(len(v)))
    med = float(np.median(v)); return med, float(1.4826 * np.median(np.abs(v - med))), int(len(v))
def dedup1061(D):
    order = np.argsort(-np.nan_to_num(D["f2_f158"].to_numpy(float)))
    keep = np.zeros(len(D), bool); seen = {}
    ra = D.ra.to_numpy(float); dec = D.dec.to_numpy(float); cell = 1.5 / 3600.0
    for ii in order:
        if not np.isfinite(ra[ii]): continue
        gx = int((ra[ii] * np.cos(np.radians(dec[ii]))) / cell); gy = int(dec[ii] / cell); dup = False
        for ax in (gx-1, gx, gx+1):
            for ay in (gy-1, gy, gy+1):
                for jj in seen.get((ax, ay), ()):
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
        summary[prog] = {"status": "NOT BUILT"}; print(prog, summary[prog], flush=True); continue
    if prog == "1061":
        n0 = len(D); D = dedup1061(D); print("1061 dedup", n0, "->", len(D), flush=True)
    present = [f for f in FILTS if np.nanmax(D["ncov_" + f].to_numpy(float)) > 0]
    m158 = mag(D, "f158"); sn158 = sn(D, "f158")
    dates = D.t1_f158.to_numpy(float) - D.t0_f158.to_numpy(float)
    nsn_all = sum(D["nsn5_" + f].to_numpy(float) for f in present)
    nsn_filt = sum((D["nsn5_" + f].to_numpy(float) >= 1).astype(float) for f in present)
    Q = (D.f2_f158.to_numpy(float) > 0) & (sn158 >= 8) & (m158 >= 19.0) & (m158 <= 24.5) & \
        ((D.nsn5_f158.to_numpy(float) >= 2) | ((D.ndet_f158.to_numpy(float) >= 2) & (dates > 1)) | ((nsn_all >= 3) & (nsn_filt >= 3)))
    single_date = ~((D.nsn5_f158.to_numpy(float) >= 2) | ((D.ndet_f158.to_numpy(float) >= 2) & (dates > 1)))
    q = D.f4_f158.to_numpy(float) / D.f2_f158.to_numpy(float)
    r50 = D.r50_f158.to_numpy(float); ext = D.ext_f158.to_numpy(float)
    bins = np.clip(np.floor(m158).astype(int), 18, 24)
    # per-bin star locus from Q & ext<0.1 (calibration before candidate cuts)
    star_stats = {}; last = None
    for b in range(18, 25):
        sel = Q & (ext < 0.10) & (bins == b)
        rm, rs, n = robust(r50[sel]); qm, qs, _ = robust(q[sel]); fm, fs, _ = robust(D.fwhm_f158.to_numpy(float)[sel])
        gm, gs, ng = robust(r50[Q & (ext > 0.9) & (bins == b)])
        if n >= 50 and np.isfinite(rm):
            last = (rm, rs, qm, qs); star_stats[b] = dict(n=n, r50_med=rm, r50_sig=rs, q_med=qm, q_sig=qs, fwhm_med=fm, fwhm_sig=fs, gal_r50_med=gm, gal_n=ng, inherited=False)
        elif last is not None:
            rm, rs, qm, qs = last; star_stats[b] = dict(n=n, r50_med=rm, r50_sig=rs, q_med=qm, q_sig=qs, fwhm_med=fm, fwhm_sig=fs, gal_r50_med=gm, gal_n=ng, inherited=True)
        else:
            star_stats[b] = dict(n=n, r50_med=np.nan, r50_sig=np.nan, q_med=np.nan, q_sig=np.nan, fwhm_med=fm, fwhm_sig=fs, gal_r50_med=gm, gal_n=ng, inherited=False)
    rlo = np.array([star_stats[b]["r50_med"] + 4 * star_stats[b]["r50_sig"] if np.isfinite(star_stats[b]["r50_med"]) else np.nan for b in bins])
    qlo = np.array([star_stats[b]["q_med"] + 4 * star_stats[b]["q_sig"] if np.isfinite(star_stats[b]["q_med"]) else np.nan for b in bins])
    def colour(a, b): return mag(D, a) - mag(D, b)
    if prog in ("1062", "1084"):
        branch = "f106-f158>=0.40 & f158-f184<=1.00"
        Cok = (colour("f106", "f158") >= 0.40) & (colour("f158", "f184") <= 1.00) & (sn(D, "f106") >= 3) & (sn(D, "f184") >= 3)
    elif prog == "1049":
        branch = "f062-f158>=0.90"; Cok = (colour("f062", "f158") >= 0.90) & (sn(D, "f062") >= 3)
    else:
        if "f062" in present and "f158" in present:
            branch = "f062-f158>=0.90"; Cok = (colour("f062", "f158") >= 0.90) & (sn(D, "f062") >= 3)
        elif "f106" in present:
            branch = "f106-f158>=0.40 & f158-f184<=1.00"; Cok = (colour("f106", "f158") >= 0.40) & (colour("f158", "f184") <= 1.00) & (sn(D, "f106") >= 3) & (sn(D, "f184") >= 3)
        else:
            branch = "f146-f158>=0.15"; Cok = (colour("f146", "f158") >= 0.15) & (sn(D, "f146") >= 3)
    Cok = np.asarray(Cok, dtype=bool)
    Sok = (r50 > rlo) & (r50 <= 0.30) & (q > qlo) & (q <= 2.45) & (ext >= 0.50)
    cand = np.where(Q & Cok & Sok)[0]
    # K1: permute joint (colours, partner-SN flags) among Q; S thresholds fixed
    rng = np.random.default_rng(20261212); qidx = np.where(Q)[0]
    def cok_vec(c106, c184, c062, c146, s106, s184, s062):
        if prog in ("1062", "1084") or branch.startswith("f106"):
            return (c106 >= 0.40) & (c184 <= 1.00) & (s106 >= 3) & (s184 >= 3)
        if branch.startswith("f062"):
            return (c062 >= 0.90) & (s062 >= 3)
        return (c146 >= 0.15)
    cols = dict(c106=colour("f106","f158"), c184=colour("f158","f184"), c062=colour("f062","f158"), c146=colour("f146","f158"),
                s106=sn(D,"f106"), s184=sn(D,"f184"), s062=sn(D,"f062"))
    k1 = []
    for s in range(3):
        perm = rng.permutation(len(qidx)); ii = qidx[perm]
        cc = cok_vec(*[cols[k][ii] for k in ["c106","c184","c062","c146","s106","s184","s062"]])
        k1.append(int(np.sum(cc & Sok[qidx])))
    # K2: permute (r50,q,ext) within mag bins among Q
    perm_all = np.arange(len(D))
    for b in range(18, 25):
        ii = qidx[bins[qidx] == b]
        if len(ii): perm_all[ii] = rng.permutation(ii)
    Sok2 = (r50[perm_all] > rlo) & (r50[perm_all] <= 0.30) & (q[perm_all] > qlo) & (q[perm_all] <= 2.45) & (ext[perm_all] >= 0.50)
    k2 = int(np.sum(Q & Cok & Sok2))
    rmed_b = np.array([star_stats[b]["r50_med"] for b in bins]); rsig_b = np.array([star_stats[b]["r50_sig"] for b in bins])
    qmed_b = np.array([star_stats[b]["q_med"] for b in bins]); qsig_b = np.array([star_stats[b]["q_sig"] for b in bins])
    starbox = (r50 <= rmed_b + 2 * rsig_b) & (q <= qmed_b + 2 * qsig_b) & (ext < 0.10)
    k3 = int(np.sum(Q & Cok & starbox))
    counts = dict(version="v2", filters_present=present, n_master=int(len(D)), star_stats={str(k): v for k, v in star_stats.items()},
                  colour_branch=branch, n_Q=int(Q.sum()), n_Q_single_date=int(np.sum(Q & single_date)),
                  n_Q_colour=int(np.sum(Q & Cok)), K1=k1, K2=k2, K3_starbox=k3, n_candidates=int(len(cand)),
                  n_cand_single_date=int(np.sum(single_date[cand])) if len(cand) else 0)
    summary[prog] = counts; print(prog, {k: counts[k] for k in ["colour_branch","n_Q","n_Q_single_date","n_Q_colour","K1","K2","K3_starbox","n_candidates","n_cand_single_date"]}, flush=True)
    for b in range(18, 25): print("  bin", b, star_stats[b], flush=True)
    if len(cand):
        sub = D.iloc[cand].copy(); sub["prog"] = prog; sub["m158_ap"] = m158[cand]; sub["q_f158"] = q[cand]
        sub["r50_lo_bin"] = rlo[cand]; sub["q_lo_bin"] = qlo[cand]; sub["sn_f158"] = sn158[cand]
        sub["date_span_d"] = dates[cand]; sub["single_date"] = single_date[cand]
        for f in FILTS: sub["m_" + f] = mag(D, f)[cand]
        cols_keep = ["prog","ra","dec","cell","x","y","m158_ap","sn_f158","r50_f158","r50_lo_bin","q_f158","q_lo_bin","fwhm_f158","ext_f158",
                     "nsn5_f158","ndet_f158","ncov_f158","t0_f158","t1_f158","date_span_d","single_date"] + ["m_" + f for f in present] + \
                    [c for c in sub.columns if c.startswith(("f2_f","r50_f","fwhm_f","ext_f","nsn5_f","ndet_f"))]
        sub = sub[[c for c in dict.fromkeys(cols_keep) if c in sub.columns]]
        allcand.append(sub)
os.makedirs("work/muse_compactgal/results", exist_ok=True)
json.dump(summary, open("work/muse_compactgal/results/selection_summary_v2.json", "w"), indent=1, default=float)
if allcand:
    A = pd.concat(allcand, ignore_index=True); A.to_csv("work/muse_compactgal/results/candidates_v2.csv", index=False)
    print("TOTAL v2 candidates", len(A), A.groupby("prog").size().to_dict(), flush=True)
else:
    print("TOTAL v2 candidates 0", flush=True)
