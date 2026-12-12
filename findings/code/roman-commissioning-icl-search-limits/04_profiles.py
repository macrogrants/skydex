import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, pickle, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_icl")
from icl_lib import centre_profile

# usage: 04_profiles.py <prog> <f158|second>
prog = str(sys.argv[1]); tag = sys.argv[2] if len(sys.argv) > 2 else "f158"
centres = pd.read_csv(f"work/muse_icl/results/centres_{prog}_{tag}.csv")
profs = {}
for _, c in centres.iterrows():
    with open(f"work/muse_icl/results/accum_{prog}_{tag}_{int(c.ci):03d}.pkl", "rb") as f:
        a = pickle.load(f)
    profs[int(c.ci)] = centre_profile(a)

rows = []
for _, c in centres.iterrows():
    p = profs[int(c.ci)]
    for i in range(len(p["edges"]) - 1):
        rows.append(dict(prog=prog, filt=tag, cid=c.cid, kind=c.kind, ci=int(c.ci),
                         bin=i, r_in=float(p["edges"][i]), r_out=float(p["edges"][i + 1]),
                         sb=float(p["sb"][i]), bg=p["bg"], bg_fallback=p["bg_fallback"],
                         excess=float(p["sb"][i] - p["bg"]), cov=float(p["cov"][i]),
                         masked_frac=float(p["masked"][i]), cov_ann=p["cov_ann"],
                         n_fin_sp=float(p["n_fin_sp"][i])))
prof_df = pd.DataFrame(rows)
prof_df.to_csv(f"work/muse_icl/results/profiles_{prog}_{tag}.csv", index=False)

if tag != "f158":
    print(prog, tag, "profiles written", len(prof_df)); sys.exit(0)

# --- per-cluster prelim: Rvalid, errors from controls, Fgal, Fexc
merged = pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet")
summ = []
for cid, g in centres.groupby("cid"):
    cl = g[g.kind == "cluster"].iloc[0]
    p = profs[int(cl.ci)]
    ctrls = [profs[int(r.ci)] for _, r in g[g.kind == "control"].iterrows()]
    nb = len(p["edges"]) - 1
    # control validity per bin
    nctrl_valid = np.zeros(nb, int)
    ctrl_excess = []
    for cp in ctrls:
        ex = cp["sb"] - cp["bg"]
        ctrl_excess.append(ex)
        nctrl_valid += (cp["cov"] >= 0.6).astype(int)
    ctrl_excess = np.array(ctrl_excess)  # nctrl x nb
    sigma_bin = np.full(nb, np.nan); ctrl_poor = np.zeros(nb, int)
    for i in range(nb):
        vals = [ctrl_excess[k, i] for k, cp in enumerate(ctrls)
                if cp["cov"][i] >= 0.6 and np.isfinite(ctrl_excess[k, i])]
        if len(vals) >= 2:
            sigma_bin[i] = float(np.std(vals, ddof=1))
        else:
            ctrl_poor[i] = 1
            ssp = p["sigma_sp"]
            sigma_bin[i] = float(ssp / np.sqrt(max(p["n_fin_sp"][i], 1) / 25.0)) if np.isfinite(ssp) else np.nan
    valid_bin = (p["cov"] >= 0.6) & (p["masked"] <= 0.7) & (nctrl_valid >= 2) & np.isfinite(p["sb"])
    # Rvalid: contiguous valid bins from centre (excluding bg_fallback outermost bin logic:
    # if bg_fallback, the bin supplying bg is excluded -- handled by marking that bin invalid)
    if p["bg_fallback"]:
        v = np.where(p["cov"] >= 0.5)[0]
        if len(v):
            valid_bin[v[-1]] = False
    # A5: allow skipping bin 0 (BCG-masked core)
    start = 0
    if nb > 1 and not valid_bin[0] and valid_bin[1]:
        start = 1
    nvalid = 0
    for i in range(start, nb):
        if valid_bin[i]:
            nvalid += 1
        else:
            break
    if nvalid == 0:
        start = 0
    Rvalid = float(p["edges"][start + nvalid]) if nvalid else 0.0
    Rstart = float(p["edges"][start]) if nvalid else 0.0
    areas = p["areas"]; excess = p["sb"] - p["bg"]
    if nvalid:
        sl = slice(start, start + nvalid)
        corr = 1.0 / np.maximum(1.0 - p["masked"][sl], 0.05)
        Fexc = float(np.nansum(excess[sl] * areas[sl] * corr))
        sigF = float(np.sqrt(np.nansum((sigma_bin[sl] * areas[sl] * corr) ** 2)))
    else:
        Fexc = np.nan; sigF = np.nan
    # Fgal within valid annulus Rstart-Rvalid
    if Rvalid > 0:
        dra = (merged.ra.values - cl.ra + 180) % 360 - 180
        dist = np.hypot(dra * np.cos(np.radians(cl.dec)), merged.dec.values - cl.dec) * 3600.0
        m = (dist >= Rstart) & (dist < Rvalid) & (merged.fl158.values > 0)
        Fgal = float(np.nansum(np.where(m, merged.fl158.values, 0)))
        ngal = int(m.sum())
    else:
        Fgal = 0.0; ngal = 0
    # quadrant integrated excess to Rvalid
    quads = []
    if nvalid and cl.kind == "cluster":
        for q in range(4):
            tot = 0.0; area_ok = 0.0; area_tot = float(np.sum(areas[start:start + nvalid] / 4.0))
            for i in range(start, start + nvalid):
                if p["q_cov"][q, i] >= 0.6 and np.isfinite(p["q_sb"][q, i]):
                    mk = p["q_masked"][q, i]
                    mk = 0.0 if not np.isfinite(mk) else mk
                    tot += (p["q_sb"][q, i] - p["bg"]) * (areas[i] / 4.0) / max(1.0 - mk, 0.05)
                    area_ok += areas[i] / 4.0
            quads.append((tot, area_ok / area_tot if area_tot else 0.0))
    nqpos = sum(1 for t, f in quads if f >= 0.5 and t > 0)
    nqvalid = sum(1 for t, f in quads if f >= 0.5)
    # bright star proximity (m<17)
    dra = (merged.ra.values - cl.ra + 180) % 360 - 180
    dist = np.hypot(dra * np.cos(np.radians(cl.dec)), merged.dec.values - cl.dec) * 3600.0
    bright = merged.m158.values < 17
    dbright = float(np.min(dist[bright])) if bright.any() else np.nan
    summ.append(dict(prog=prog, cid=cid, ra=float(cl.ra), dec=float(cl.dec), is_abell=bool(cl.is_abell),
                     bg=p["bg"], bg_fallback=p["bg_fallback"], cov_ann=p["cov_ann"],
                     nvalid_bins=nvalid, Rstart=Rstart, Rvalid=Rvalid, Fexc=Fexc, sigma_Fexc=sigF,
                     Fgal=Fgal, ngal_sources=ngal, d_bright17=dbright,
                     n_quad_positive=nqpos, n_quad_valid=nqvalid,
                     quad_fluxes=";".join(f"{t:.4g}" for t, f in quads),
                     quad_validfrac=";".join(f"{f:.3f}" for t, f in quads),
                     sigma_bin=";".join(f"{s:.4g}" for s in sigma_bin),
                     nctrl_valid=";".join(str(int(x)) for x in nctrl_valid)))
    print(cid, "Rvalid", Rvalid, "Fexc", Fexc, "sig", sigF, "Fgal", Fgal, "nq+", nqpos, "/", nqvalid, flush=True)

S = pd.DataFrame(summ)
S.to_csv(f"work/muse_icl/results/cluster_prelim_{prog}.csv", index=False)
print("saved prelim", prog, len(S))
