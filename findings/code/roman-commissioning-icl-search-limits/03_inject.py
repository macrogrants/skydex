import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, pickle, warnings, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_icl")
from icl_lib import *
from scipy.spatial import cKDTree

prog = str(sys.argv[1])
centres = pd.read_csv(f"work/muse_icl/results/centres_{prog}_f158.csv")
tiles = pd.read_csv(f"work/muse_icl/results/tiles_{prog}.csv", dtype={"prog": str})
prelim = pd.read_csv(f"work/muse_icl/results/cluster_prelim_{prog}.csv", dtype={"prog": str})
ra0 = float(tiles.ra0.iloc[0]); dec0 = float(tiles.dec0.iloc[0])
tiles["TX"], tiles["TY"] = tangent(tiles.ra_c.values, tiles.dec_c.values, ra0, dec0)
tree = cKDTree(np.column_stack([tiles.TX.values, tiles.TY.values]))

# control Rvalid from profiles file
prof = pd.read_csv(f"work/muse_icl/results/profiles_{prog}_f158.csv")

def contig_valid(df_c):
    df_c = df_c.sort_values("bin")
    valid = ((df_c["cov"].values >= 0.6) & (df_c["masked_frac"].values <= 0.7) & np.isfinite(df_c["sb"].values))
    start = 1 if (len(valid) > 1 and not valid[0] and valid[1]) else 0
    n = 0
    for i in range(start, len(valid)):
        if valid[i]:
            n += 1
        else:
            break
    if not n:
        return 0.0, 0.0
    return float(df_c.r_in.iloc[start]), float(df_c.r_out.iloc[start + n - 1])

pre = {r.cid: r for r in prelim.itertuples()}
FRACS = [0.05, 0.15, 0.40]
# accumulators per (control ci, frac idx): reuse Accum but only need bin sums + ann vals
ctrls = centres[centres.kind == "control"].copy()
work = {}
for _, c in ctrls.iterrows():
    pr = pre[c.cid]
    if not (np.isfinite(pr.Fgal) and pr.Fgal > 0 and pr.Rvalid > 0):
        continue
    cdf = prof[(prof.ci == int(c.ci)) & (prof.kind == "control")]
    Rstart_c, Rvc = contig_valid(cdf)
    if Rvc <= 0:
        continue
    h = 150.0 if bool(c.is_abell) else 60.0
    work[int(c.ci)] = dict(cid=c.cid, ra=float(c.ra), dec=float(c.dec), is_abell=bool(c.is_abell),
                           Rvc=Rvc, Rstart_c=Rstart_c, h=h, Fgal=float(pr.Fgal),
                           accs=[Accum(bool(c.is_abell)) for _ in FRACS],
                           SB0=[])
    norm = 2 * np.pi * h * h * (1 - (1 + Rvc / h) * np.exp(-Rvc / h))
    for fr in FRACS:
        work[int(c.ci)]["SB0"].append(fr * float(pr.Fgal) / norm)
    work[int(c.ci)]["X"], work[int(c.ci)]["Y"] = tangent(float(c.ra), float(c.dec), ra0, dec0)
    work[int(c.ci)]["X"] = float(work[int(c.ci)]["X"]); work[int(c.ci)]["Y"] = float(work[int(c.ci)]["Y"])
    edges, ann = bins_ann(bool(c.is_abell))
    work[int(c.ci)]["need"] = ann[1]

cache_dir = f"work/muse_icl/cache/{prog}"
t0 = time.time()
for ti, t in enumerate(tiles.itertuples()):
    path = f"{cache_dir}/tile_{ti:04d}_f158.npz"
    if not os.path.exists(path):
        print("MISSING CACHE", prog, ti, t.cell, flush=True); continue
    z = np.load(path)
    sb = z["sb"].ravel(); fin = z["fin"].ravel(); mk = z["maskf"].ravel()
    Xsp, Ysp = tangent(z["ra"].ravel(), z["dec"].ravel(), ra0, dec0)
    _, nearest = tree.query(np.column_stack([Xsp, Ysp]), k=1, workers=1)
    mine = (nearest == ti)
    if not mine.any():
        continue
    for ci, w in work.items():
        if np.hypot(t.TX - w["X"], t.TY - w["Y"]) > w["need"] + 250:
            continue
        dx = Xsp - w["X"]; dy = Ysp - w["Y"]
        r = np.hypot(dx, dy)
        sel = mine & (r < w["need"])
        if not sel.any():
            continue
        rs = r[sel]
        inj_base = np.exp(-rs / w["h"])
        inj_base[rs > w["Rvc"]] = 0.0
        for j, SB0 in enumerate(w["SB0"]):
            sb_inj = sb[sel] + SB0 * inj_base
            w["accs"][j].add(dx[sel], dy[sel], sb_inj, fin[sel], mk[sel], want_quad=False)
    if (ti + 1) % 20 == 0 or ti == len(tiles) - 1:
        print(prog, "inject tiles", ti + 1, "/", len(tiles), round(time.time() - t0, 1), flush=True)

rows = []
for ci, w in work.items():
    # masked frac / areas from uninjected profile rows
    cdf = prof[prof.ci == ci].sort_values("bin")
    areas = np.pi * (cdf.r_out.values ** 2 - cdf.r_in.values ** 2)
    masked = cdf.masked_frac.values
    base_excess = cdf.excess.values
    sel_bins = (cdf.r_out.values <= w["Rvc"] + 1e-9) & (cdf.r_in.values >= w["Rstart_c"] - 1e-9)
    corr = 1.0 / np.maximum(1.0 - masked, 0.05)
    Fbase = float(np.nansum(base_excess[sel_bins] * areas[sel_bins] * corr[sel_bins]))
    for j, fr in enumerate(FRACS):
        p = centre_profile(w["accs"][j])
        excess = p["sb"] - p["bg"]
        Frec = float(np.nansum(excess[sel_bins] * areas[sel_bins] * corr[sel_bins]))
        Finj = fr * w["Fgal"]
        rows.append(dict(prog=prog, cid=w["cid"], ci=ci, frac_in=fr, F_inj=Finj,
                         F_rec=Frec, F_base=Fbase, F_rec_sub=Frec - Fbase,
                         recovery=(Frec - Fbase) / Finj if Finj else np.nan,
                         recovery_raw=Frec / Finj if Finj else np.nan,
                         Rvc=w["Rvc"], is_abell=w["is_abell"]))
R = pd.DataFrame(rows)
R.to_csv(f"work/muse_icl/results/injections_{prog}.csv", index=False)
print(prog, "injections", len(R), "controls", len(work))
if len(R):
    print(R.groupby("frac_in").recovery.agg(["count", "median", "mean"]).to_string())
