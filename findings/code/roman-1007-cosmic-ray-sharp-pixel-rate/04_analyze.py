#!/usr/bin/env python3
"""Analysis (RULES.md): per-(pointing,filter,detector) static unions over the
4 repeats (HOT/WARM union, static-DNU >=3 of 4, persistent-seed >=3 of 4),
clean counts, net rates per cell / pointing / filter / detector /
cell-detector / exposure, DQ recovery, sig bins. Mirrors PR923 12_analyze.py
with the >=3-of-4 window on this program's subpixel repeats."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import glob

import numpy as np
import pandas as pd
from scipy import stats

WORK = "work/muse_1007cosmic"
files = sorted(glob.glob(f"{WORK}/chunks/*.npz"))
print("chunk files", len(files), flush=True)
assert len(files) == 144, f"expected 144 chunk files, found {len(files)}"

H = W = 4088
data = {}
cells = {}
for f in files:
    z = np.load(f)
    data[f] = z
    k = (int(z["pointing"]), str(z["filt"]), int(z["det"]))
    cells.setdefault(k, []).append(f)
print("cells (pointing,filter,det):", len(cells), "repeats per cell:", {len(v) for v in cells.values()}, flush=True)

union = {}
union_stats = []
for k, fs in sorted(cells.items()):
    seedcnt = np.zeros((H, W), dtype=np.uint8)
    dnucnt = np.zeros((H, W), dtype=np.uint8)
    hw = set()
    for f in fs:
        z = data[f]
        s = np.zeros((H, W), bool); s[z["seed_y"], z["seed_x"]] = True
        seedcnt += s.astype(np.uint8)
        t = np.zeros((H, W), bool); t[z["dn_y"], z["dn_x"]] = True
        dnucnt += t.astype(np.uint8)
        hw.update(zip(z["hw_y"].tolist(), z["hw_x"].tolist()))
    pers = seedcnt >= 3
    sdnu = dnucnt >= 3
    m = pers.copy(); m |= sdnu
    if hw:
        yy = np.array([p[0] for p in hw]); xx = np.array([p[1] for p in hw])
        m[yy, xx] = True
    union[k] = m
    union_stats.append(dict(pointing=k[0], filt=k[1], det=k[2], nrep=len(fs),
                            union=int(m.sum()), persistent=int(pers.sum()),
                            staticdnu=int(sdnu.sum()), hotwarm_union=len(hw)))
pd.DataFrame(union_stats).to_csv(f"{WORK}/static_unions.csv", index=False)
print(pd.DataFrame(union_stats).groupby(["pointing", "filt"])[["union", "persistent", "staticdnu", "hotwarm_union"]].median(), flush=True)


def clean_mask(z, prefix, key):
    hu = union[key]
    starts = z[prefix + "_pix_start"]; py = z[prefix + "_pix_y"]; px = z[prefix + "_pix_x"]
    keep = np.ones(len(z[prefix + "_y"]), bool)
    for i in range(len(keep)):
        a, b = int(starts[i]), int(starts[i + 1])
        if hu[py[a:b], px[a:b]].any():
            keep[i] = False
    return keep


rows = []
clean_rows = []
for f, z in data.items():
    pointing = int(z["pointing"]); filt = str(z["filt"]); d = int(z["det"]); key = (pointing, filt, d)
    area = int(z["valid_count"] - union[key].sum())
    kr = clean_mask(z, "r", key); ki = clean_mask(z, "i", key)
    dqpk = z["r_dq_peak"][kr].astype(np.uint64)
    rows.append(dict(file=os.path.basename(f), pointing=pointing, filt=filt, exp=str(z["exp"]),
                     repeat=str(z["exp"]).rsplit("_", 1)[1], det=d,
                     exptime=float(z["exptime"]), area_pix=area,
                     n_real_clean=int(kr.sum()), n_inv_clean=int(ki.sum()),
                     n_real_raw=int(z["n_real"]), n_inv_raw=int(z["n_inv"]),
                     jump_any=int(z["r_dq_any_jump"][kr].sum()),
                     jump_peak=int(((dqpk & 4) != 0).sum()), dnu_peak=int(((dqpk & 1) != 0).sum()),
                     outlier_peak=int(((dqpk & 128) != 0).sum()),
                     persistence_peak=int(((dqpk & 32) != 0).sum()),
                     inv_jump_any=int(z["i_dq_any_jump"][ki].sum()),
                     inv_jump_peak=int(((z["i_dq_peak"][ki].astype(np.uint64) & 4) != 0).sum()),
                     sig_bins=";".join(str(int(((z["r_sigN"][kr] >= lo) & (z["r_sigN"][kr] < hi)).sum()))
                                      for lo, hi in [(12, 20), (20, 40), (40, 100), (100, 1e18)]),
                     inv_sig_bins=";".join(str(int(((z["i_sigN"][ki] >= lo) & (z["i_sigN"][ki] < hi)).sum()))
                                           for lo, hi in [(12, 20), (20, 40), (40, 100), (100, 1e18)]),
                     npix_dist=";".join(str(int((z["r_npix"][kr] == kk).sum())) for kk in [1, 2, 3, 4, 5, 6]),
                     fetch_mode=str(z["mode"])))
    for i in np.nonzero(kr)[0]:
        clean_rows.append(dict(pointing=pointing, filt=filt, exp=str(z["exp"]), det=d,
                               y=int(z["r_y"][i]), x=int(z["r_x"][i]),
                               sigN=float(z["r_sigN"][i]), sigB=float(z["r_sigB"][i]),
                               npix=int(z["r_npix"][i])))
df = pd.DataFrame(rows).sort_values(["pointing", "filt", "exp", "det"]).reset_index(drop=True)
df.to_csv(f"{WORK}/per_detexp.csv", index=False)
pd.DataFrame(clean_rows).to_csv(f"{WORK}/clean_clusters.csv", index=False)
print(df.groupby(["pointing", "filt"])[["n_real_clean", "n_inv_clean", "n_real_raw", "n_inv_raw"]].sum(), flush=True)


def rate(g):
    N = int(g.n_real_clean.sum()); I = int(g.n_inv_clean.sum())
    A = float((g.area_pix * g.exptime).sum())
    net = N - I; err = np.sqrt(N + I)
    return dict(n_detexp=len(g), N=N, I=I, net=net, net_rate=net / A * 1e6,
                err_rate=err / A * 1e6, raw_rate=N / A * 1e6, A_pixs=A)


summ = []
def add(group, g, **kw):
    r = rate(g); r["group"] = group; r.update(kw); summ.append(r); return r

for (p, f), g in df.groupby(["pointing", "filt"]):
    r = add("cell", g, pointing=int(p), filt=f)
    print(f"CELL p{p:02d} {f}: detexp={r['n_detexp']} N={r['N']} Inv={r['I']} net={r['net']} "
          f"net/1e6pixs={r['net_rate']:.4f} +- {r['err_rate']:.4f} raw={r['raw_rate']:.4f} "
          f"jump_any={g.jump_any.sum()/max(r['N'],1):.3f} exptime_med={g.exptime.median():.5f}", flush=True)
for p, g in df.groupby("pointing"):
    r = add("pointing", g, pointing=int(p))
    print(f"POINTING p{p:02d}: N={r['N']} I={r['I']} net={r['net']} rate={r['net_rate']:.4f} +- {r['err_rate']:.4f}", flush=True)
for f, g in df.groupby("filt"):
    r = add("filter", g, filt=f)
    print(f"FILTER {f}: N={r['N']} I={r['I']} net={r['net']} rate={r['net_rate']:.4f} +- {r['err_rate']:.4f}", flush=True)
for d, g in df.groupby("det"):
    r = add("detector", g, det=int(d))
    print(f"DET wfi{d:02d}: N={r['N']} I={r['I']} net={r['net']} rate={r['net_rate']:.4f} +- {r['err_rate']:.4f} "
          f"jump_any={g.jump_any.sum()/max(r['N'],1):.3f}", flush=True)
for (p, f, d), g in df.groupby(["pointing", "filt", "det"]):
    add("celldet", g, pointing=int(p), filt=f, det=int(d))
add("pooled", df)
S = pd.DataFrame(summ)
S.to_csv(f"{WORK}/rates.csv", index=False)

print("per exposure:", flush=True)
for (p, f, e), g in df.groupby(["pointing", "filt", "exp"]):
    r = rate(g)
    print(f" p{p:02d} {f} {e} ndets={len(g)} N={r['N']} I={r['I']} rate={r['net_rate']:.4f} +- {r['err_rate']:.4f}", flush=True)
for (p, f), g in df.groupby(["pointing", "filt"]):
    N = g.n_real_clean.sum()
    print(f"DQ cell p{p:02d} {f}: jump_any {g.jump_any.sum()}/{N}={g.jump_any.sum()/max(N,1):.3f} "
          f"jump_peak={g.jump_peak.sum()/max(N,1):.3f} dnu_peak={g.dnu_peak.sum()/max(N,1):.3f} "
          f"outlier={g.outlier_peak.sum()} persistence={g.persistence_peak.sum()} "
          f"inv_jump_any={g.inv_jump_any.sum()/max(g.n_inv_clean.sum(),1):.3f}", flush=True)
    sb = np.array([list(map(int, s.split(";"))) for s in g.sig_bins]).sum(axis=0)
    ib = np.array([list(map(int, s.split(";"))) for s in g.inv_sig_bins]).sum(axis=0)
    print(f" sigbins cell p{p:02d} {f}: real {sb.tolist()} inv {ib.tolist()} net {(sb-ib).tolist()}", flush=True)
    nb = np.array([list(map(int, s.split(";"))) for s in g.npix_dist]).sum(axis=0)
    print(f" npix cell p{p:02d} {f}: {nb.tolist()}", flush=True)
    chi2 = 0.0; dof = 0
    for det, gd in g.groupby("det"):
        lam = gd.n_real_clean.mean()
        if lam > 0:
            chi2 += float(((gd.n_real_clean - lam) ** 2 / lam).sum()); dof += len(gd) - 1
    print(f" constancy(real,det-paired) cell p{p:02d} {f}: chi2={chi2:.1f} dof={dof} p={stats.chi2.sf(chi2, dof):.3g}", flush=True)

# summary_numbers.txt for the entry builder / HANDOFF
lines = []
for _, r in S.iterrows():
    lab = r["group"]
    if lab == "cell":
        lab = f"cell p{int(r.pointing):02d} {r.filt}"
    elif lab == "pointing":
        lab = f"pointing p{int(r.pointing):02d}"
    elif lab == "filter":
        lab = f"filter {r.filt}"
    elif lab == "detector":
        lab = f"detector wfi{int(r.det):02d}"
    elif lab == "pooled":
        lab = "pooled(reference)"
    else:
        continue
    lines.append(f"{lab}: detexp={int(r.n_detexp)} N={int(r.N)} I={int(r.I)} net={int(r.net)} "
                 f"net_rate={r.net_rate:.4f} err={r.err_rate:.4f} raw_rate={r.raw_rate:.4f} per 1e6 pix-s")
with open(f"{WORK}/summary_numbers.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("ANALYZE_DONE", flush=True)
