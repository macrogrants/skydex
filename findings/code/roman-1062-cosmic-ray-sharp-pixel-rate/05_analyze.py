#!/usr/bin/env python3
"""Analysis (RULES.md): static unions, clean counts, rates per filter /
(filter,date) / (filter,detector) / (filter,date,detector) / detector(ref) /
exposure, DQ, sig bins, pair constancy within (filter,date)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import numpy as np
import pandas as pd
from scipy import stats
sys.path.insert(0, "code/muse_edfcosmic")
from unions import build, clean_mask

WORK = "work/muse_edfcosmic"
data, union, ustats = build(WORK)
print("chunk files", len(data), flush=True)
assert len(data) == 432, f"expected 432, found {len(data)}"
udf = pd.DataFrame(ustats)
udf.to_csv(f"{WORK}/static_unions.csv", index=False)
print(udf.groupby(["filt", "date"])[["union", "pooled_union", "persistent_pool", "persistent_pair", "staticdnu", "hotwarm_union"]].median(), flush=True)

def sigbins_str(z, keep, pre):
    v = z[pre + "_sigN"][keep]
    return ";".join(str(int(((v >= lo) & (v < hi)).sum())) for lo, hi in [(12, 20), (20, 40), (40, 100), (100, 1e18)])

rows = []; clean_rows = []
for fpath, z in data.items():
    filt = str(z["filt"]); date = str(z["date"]); d = int(z["det"]); key = (filt, date, d)
    area = int(z["valid_count"] - union[key].sum())
    kr = clean_mask(z, "r", union[key]); ki = clean_mask(z, "i", union[key])
    dqpk = z["r_dq_peak"][kr].astype(np.uint64)
    rows.append(dict(file=os.path.basename(fpath), filt=filt, date=date, exp=str(z["exp"]), det=d,
                     exptime=float(z["exptime"]), area_pix=area,
                     n_real_clean=int(kr.sum()), n_inv_clean=int(ki.sum()),
                     n_real_raw=int(z["n_real"]), n_inv_raw=int(z["n_inv"]),
                     jump_any=int(z["r_dq_any_jump"][kr].sum()),
                     jump_peak=int(((dqpk & 4) != 0).sum()), dnu_peak=int(((dqpk & 1) != 0).sum()),
                     outlier_peak=int(((dqpk & 128) != 0).sum()),
                     persistence_peak=int(((dqpk & 32) != 0).sum()),
                     inv_jump_any=int(z["i_dq_any_jump"][ki].sum()),
                     inv_jump_peak=int(((z["i_dq_peak"][ki].astype(np.uint64) & 4) != 0).sum()),
                     sig_bins=sigbins_str(z, kr, "r"), inv_sig_bins=sigbins_str(z, ki, "i"),
                     npix_dist=";".join(str(int((z["r_npix"][kr] == kk).sum())) for kk in [1, 2, 3, 4, 5, 6]),
                     fetch_mode=str(z["mode"])))
    for i in np.nonzero(kr)[0]:
        clean_rows.append(dict(filt=filt, date=date, exp=str(z["exp"]), det=d, y=int(z["r_y"][i]),
                               x=int(z["r_x"][i]), sigN=float(z["r_sigN"][i]),
                               sigB=float(z["r_sigB"][i]), npix=int(z["r_npix"][i])))
df = pd.DataFrame(rows).sort_values(["filt", "date", "exp", "det"]).reset_index(drop=True)
df.to_csv(f"{WORK}/per_detexp.csv", index=False)
pd.DataFrame(clean_rows).to_csv(f"{WORK}/clean_clusters.csv", index=False)

def rate(g):
    N = int(g.n_real_clean.sum()); I = int(g.n_inv_clean.sum())
    A = float((g.area_pix * g.exptime).sum())
    net = N - I; err = np.sqrt(N + I)
    return dict(n_detexp=len(g), N=N, I=I, net=net, net_rate=net / A * 1e6 if A else np.nan,
                err_rate=err / A * 1e6 if A else np.nan, raw_rate=N / A * 1e6 if A else np.nan,
                A_pixs=A, jump_any=int(g.jump_any.sum()))

summ = []
for filt, g in df.groupby("filt"):
    r = rate(g); r.update(level="filter", filt=filt, date="", det=np.nan, exp=""); summ.append(r)
for (filt, date), g in df.groupby(["filt", "date"]):
    r = rate(g); r.update(level="filter_date", filt=filt, date=date, det=np.nan, exp=""); summ.append(r)
for (filt, det), g in df.groupby(["filt", "det"]):
    r = rate(g); r.update(level="filter_det", filt=filt, date="", det=int(det), exp=""); summ.append(r)
for (filt, date, det), g in df.groupby(["filt", "date", "det"]):
    r = rate(g); r.update(level="filter_date_det", filt=filt, date=date, det=int(det), exp=""); summ.append(r)
for det, g in df.groupby("det"):
    r = rate(g); r.update(level="det_pooled_ref", filt="", date="", det=int(det), exp=""); summ.append(r)
for (filt, date, exp), g in df.groupby(["filt", "date", "exp"]):
    r = rate(g); r.update(level="exposure", filt=filt, date=date, det=np.nan, exp=exp); summ.append(r)
rall = rate(df); rall.update(level="all_ref", filt="", date="", det=np.nan, exp=""); summ.append(rall)
rdf = pd.DataFrame(summ)
rdf.to_csv(f"{WORK}/rates.csv", index=False)

lines = []
for filt, g in df.groupby("filt"):
    r = rate(g)
    line = (f"filter {filt.upper()}: detexp={r['n_detexp']} exptime_med={g.exptime.median():.5f} "
            f"N={r['N']} Inv={r['I']} net={r['net']} net/1e6pixs={r['net_rate']:.4f} +- {r['err_rate']:.4f} "
            f"raw={r['raw_rate']:.4f} jump_any={g.jump_any.sum()/max(r['N'],1):.3f} "
            f"jump_peak={g.jump_peak.sum()/max(r['N'],1):.3f} dnu_peak={g.dnu_peak.sum()/max(r['N'],1):.3f} "
            f"outlier_peak={int(g.outlier_peak.sum())} persist_peak={int(g.persistence_peak.sum())} "
            f"inv_jump_any={g.inv_jump_any.sum()/max(r['I'],1):.3f}")
    print(line, flush=True); lines.append(line)
    sb = np.array([list(map(int, s.split(";"))) for s in g.sig_bins]).sum(axis=0)
    ib = np.array([list(map(int, s.split(";"))) for s in g.inv_sig_bins]).sum(axis=0)
    nb = np.array([list(map(int, s.split(";"))) for s in g.npix_dist]).sum(axis=0)
    lines.append(f" sigbins {filt}: real {sb.tolist()} inv {ib.tolist()} net {(sb-ib).tolist()}; npix {nb.tolist()}")
    print(lines[-1], flush=True)
    for date, gg in g.groupby("date"):
        r2 = rate(gg)
        lines.append(f" filter_date {filt.upper()} {date}: detexp={r2['n_detexp']} N={r2['N']} Inv={r2['I']} net={r2['net']} net_rate={r2['net_rate']:.4f} +- {r2['err_rate']:.4f} raw={r2['raw_rate']:.4f}")
        print(lines[-1], flush=True)
        exps = sorted(gg.exp.unique())
        if len(exps) == 2:
            c1 = gg[gg.exp == exps[0]].groupby("det").n_real_clean.sum()
            c2 = gg[gg.exp == exps[1]].groupby("det").n_real_clean.sum()
            chi2 = 0.0; dof = 0
            for det in c1.index:
                lam = (c1[det] + c2[det]) / 2.0
                if lam > 0:
                    chi2 += float(((c1[det] - lam) ** 2 / lam) + ((c2[det] - lam) ** 2 / lam)); dof += 1
            p = stats.chi2.sf(chi2, dof) if dof else np.nan
            lines.append(f" pair constancy (real, det-paired) {filt} {date}: chi2={chi2:.1f} dof={dof} p={p:.3g} counts {int(c1.sum())} vs {int(c2.sum())}")
            print(lines[-1], flush=True)
print("per (filter,detector) net rates:", flush=True)
for (filt, det), g in df.groupby(["filt", "det"]):
    r = rate(g)
    print(f" {filt} det{int(det):02d} N={r['N']} I={r['I']} net={r['net']} rate={r['net_rate']:.4f} +- {r['err_rate']:.4f} jump_any={g.jump_any.sum()/max(r['N'],1):.3f}", flush=True)
lines.append(f"ALL (reference pooled over filters, not headline): N={rall['N']} I={rall['I']} net={rall['net']} rate={rall['net_rate']:.4f} +- {rall['err_rate']:.4f}")
lines.append(f"DQ overall real kept: jump_any {int(df.jump_any.sum())}/{int(df.n_real_clean.sum())}={df.jump_any.sum()/max(df.n_real_clean.sum(),1):.3f} "
             f"jump_peak={df.jump_peak.sum()/max(df.n_real_clean.sum(),1):.3f} dnu_peak={df.dnu_peak.sum()/max(df.n_real_clean.sum(),1):.3f}")
with open(f"{WORK}/summary_numbers.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("ANALYZE_DONE", flush=True)
