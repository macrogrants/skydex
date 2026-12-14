"""muse_bulgecrosstalk 03_fit: frozen per-pair coefficients, gates, secondaries.
Per ordered pair (ca->cv, kind): clipped-origin fit of d on x_agg (primary),
of ctrl_mean on x_agg (control), of vic on x_agg (diagnostic), unsaturated-only
refit (sensitivity). DETECTED iff frozen gates 1-4; split-half retention for
detected pairs. Secondary: kind, channel-distance bins, detector."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_bulgecrosstalk")
import numpy as np, pandas as pd
from xtalk_lib import clipped_origin

W = "work/muse_bulgecrosstalk"


def fit_group(g, ycol):
    return clipped_origin(g.x_agg.to_numpy(float), g[ycol].to_numpy(float))


def main():
    m = pd.read_csv(f"{W}/measurements.csv")
    man = pd.read_csv(f"{W}/sample_exposures.csv", dtype={"exp": str})
    exp_order = list(man.exp.astype(str))
    first_half = set(exp_order[:3]); second_half = set(exp_order[3:])
    print(f"rows={len(m)} exposures={m.exp.nunique()} detectors={m.det.nunique()} "
          f"aggressors(exp,det,agg_i)={m.groupby(['exp','det','agg_i']).ngroups}", flush=True)

    def pair_row(g):
        c, se, nk, nt = fit_group(g, "d")
        cc, sec, _, _ = fit_group(g, "ctrl_mean")
        cv_, sev, _, _ = fit_group(g, "vic")
        gu = g[g.sat_peak == 0]
        cu, seu, nku, _ = fit_group(gu, "d")
        det = bool(np.isfinite(c) and np.isfinite(se) and nk >= 200 and se > 0
                   and abs(c) >= 5 * se
                   and np.isfinite(cc) and np.isfinite(sec)
                   and abs(c - cc) > 5 * np.hypot(se, sec)
                   and abs(c) <= 0.01)
        return dict(c=c, se=se, n_kept=nk, n_total=nt, c_ctrl=cc, se_ctrl=sec,
                    c_rawvic=cv_, se_rawvic=sev, c_unsat=cu, se_unsat=seu, n_unsat=nku,
                    limit_abs=float(abs(c) + 2 * se) if np.isfinite(c) and np.isfinite(se) else np.nan,
                    detected=det)

    rows = []
    for (ca, cv, kind), g in m.groupby(["ca", "cv", "kind"]):
        r = pair_row(g)
        r.update(dict(ca=int(ca), cv=int(cv), kind=kind, dist=int(abs(int(cv) - int(ca)))))
        rows.append(r)
    P = pd.DataFrame(rows).sort_values(["kind", "ca", "cv"]).reset_index(drop=True)
    # all 1984 ordered pairs present?
    full = pd.MultiIndex.from_product([range(32), range(32), ["same", "mirror"]], names=["ca", "cv", "kind"])
    full = full[full.get_level_values(0) != full.get_level_values(1)]
    P = full.to_frame(index=False).merge(P, on=["ca", "cv", "kind"], how="left")
    P["dist"] = (P.cv - P.ca).abs()
    P.to_csv(f"{W}/pair_summary.csv", index=False)

    det_pairs = P[P.detected == True]
    print(f"pairs={len(P)} detected_full={len(det_pairs)}", flush=True)

    # split-half for detected pairs
    sh_rows = []
    for r in det_pairs.itertuples():
        g = m[(m.ca == r.ca) & (m.cv == r.cv) & (m.kind == r.kind)]
        c1, se1, n1, _ = fit_group(g[g.exp.astype(str).isin(first_half)], "d")
        c2, se2, n2, _ = fit_group(g[g.exp.astype(str).isin(second_half)], "d")
        same_sign = bool(np.isfinite(c1) and np.isfinite(c2) and np.sign(c1) == np.sign(r.c) and np.sign(c2) == np.sign(r.c))
        sh_rows.append(dict(ca=r.ca, cv=r.cv, kind=r.kind, c_full=r.c, se_full=r.se,
                            c_half1=c1, se_half1=se1, n_half1=n1, c_half2=c2, se_half2=se2, n_half2=n2,
                            split_half_pass=same_sign))
    SH = pd.DataFrame(sh_rows)
    SH.to_csv(f"{W}/split_half.csv", index=False)
    n_split_pass = int(SH.split_half_pass.sum()) if len(SH) else 0
    # demote in pair table copy for entry headline
    if len(SH):
        key = set(zip(SH[SH.split_half_pass].ca, SH[SH.split_half_pass].cv, SH[SH.split_half_pass].kind))
        P["split_half_pass"] = [((int(a), int(b), k) in key) if d else False for a, b, k, d in zip(P.ca, P.cv, P.kind, P.detected == True)]
        P.to_csv(f"{W}/pair_summary.csv", index=False)
    print(f"detected split-half pass={n_split_pass}", flush=True)

    # secondary summaries (identical estimator on pooled rows)
    sec = []
    def add_sec(label, g):
        c, se, nk, nt = fit_group(g, "d")
        cc, sec_, _, _ = fit_group(g, "ctrl_mean")
        sec.append(dict(group=label, c=c, se=se, n_kept=nk, n_total=nt, c_ctrl=cc, se_ctrl=sec_,
                        n_aggressors=int(g.groupby(['exp', 'det', 'agg_i']).ngroups)))
    for kind, g in m.groupby("kind"):
        add_sec(f"kind={kind}", g)
    bins = [(1, 1), (2, 2), (3, 4), (5, 8), (9, 16), (17, 31)]
    for lo, hi in bins:
        add_sec(f"dist={lo}-{hi}", m[(m.dist >= lo) & (m.dist <= hi)])
    for det, g in sorted(m.groupby("det")):
        add_sec(f"det={det}", g)
    add_sec("ALL", m)
    add_sec("unsat-only ALL", m[m.sat_peak == 0])
    add_sec("sat-only ALL", m[m.sat_peak == 1])
    SEC = pd.DataFrame(sec)
    SEC.to_csv(f"{W}/secondary_summary.csv", index=False)

    # control-coefficient spread over pairs with enough points (the null floor)
    pp = P[(P.n_kept >= 200) & np.isfinite(P.c_ctrl)]
    ctrl_p99 = float(np.nanpercentile(np.abs(pp.c_ctrl), 99)) if len(pp) else np.nan
    real_p99 = float(np.nanpercentile(np.abs(pp.c.dropna()), 99)) if len(pp) else np.nan
    with open(f"{W}/fit_summary.txt", "w") as f:
        f.write(f"measurement rows={len(m)} pairs_fitted={len(P)} pairs_n>=200={len(pp)}\n")
        f.write(f"detected_full={len(det_pairs)} split_half_pass={n_split_pass}\n")
        f.write(f"|c_ctrl| p99 over pairs (n>=200) = {ctrl_p99:.3g}\n")
        f.write(f"|c_real| p99 over pairs (n>=200) = {real_p99:.3g}\n")
        f.write(f"median |c| = {float(np.nanmedian(np.abs(P.c))):.3g}, median SE = {float(np.nanmedian(P.se)):.3g}\n")
        f.write("detected pairs (full gates):\n")
        if len(det_pairs):
            f.write(det_pairs[["ca", "cv", "kind", "c", "se", "c_ctrl", "se_ctrl", "n_kept"]].to_string(index=False) + "\n")
        else:
            f.write("(none)\n")
    print(open(f"{W}/fit_summary.txt").read())


if __name__ == "__main__":
    main()
