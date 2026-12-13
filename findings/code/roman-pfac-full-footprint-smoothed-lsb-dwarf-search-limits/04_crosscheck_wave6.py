import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
OUT = "work/muse_smoothpfsc"
W6 = [f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68)]
lines = []
w6surv = pd.read_csv("work/muse_smoothdwarfs/results/survivors.csv", dtype={"prog": str})
w6surv = w6surv[w6surv.prog == "1084"]
w6pix = pd.read_csv("work/muse_smoothdwarfs/results/pixel_classifications.csv", dtype={"prog": str})
w6pix = w6pix[w6pix.prog == "1084"]
w6counts = pd.read_csv("work/muse_smoothdwarfs/results/counts.csv", dtype={"prog": str})
w6counts = w6counts[w6counts.prog == "1084"]
mine_counts, mine_surv, mine_pix = [], [], []
for cell in W6:
    for kind, lst in (("counts", mine_counts), ("survivors", mine_surv), ("pixel", mine_pix)):
        p = f"{OUT}/results/parts/{kind}_{cell}.csv"
        if os.path.exists(p):
            d = pd.read_csv(p, dtype={"prog": str, "cell": str})
            if len(d):
                lst.append(d)
        else:
            lines.append(f"MISSING part {kind} {cell}")
mc = pd.concat(mine_counts, ignore_index=True) if mine_counts else pd.DataFrame()
ms = pd.concat(mine_surv, ignore_index=True) if mine_surv else pd.DataFrame()
mp = pd.concat(mine_pix, ignore_index=True) if mine_pix else pd.DataFrame()
lines.append(f"counts rows mine={len(mc)} wave6(16cells,p1084)={len(w6counts[w6counts.cell.isin(W6)])}")
if len(mc):
    m = mc.merge(w6counts, on=["prog", "cell", "mode", "kernel", "thresh"], suffixes=("_mine", "_w6"), how="outer")
    both = m.dropna(subset=["n_mine", "n_w6"])
    lines.append(f"counts matched rows={len(both)} unequal={int((both.n_mine != both.n_w6).sum())}")
    if (both.n_mine != both.n_w6).any():
        lines.append(both[both.n_mine != both.n_w6].head(20).to_string())
lines.append(f"survivors mine={len(ms)} wave6={len(w6surv[w6surv.cell.isin(W6)])}")
if len(ms):
    # match by cell + rounded superpixel coords
    ms = ms.assign(kx=np.round(ms.x_sp).astype(int), ky=np.round(ms.y_sp).astype(int))
    w = w6surv.assign(kx=np.round(w6surv.x_sp).astype(int), ky=np.round(w6surv.y_sp).astype(int))
    j = ms.merge(w, on=["cell", "kx", "ky"], suffixes=("_mine", "_w6"), how="outer", indicator=True)
    lines.append("survivor join:\n" + j._merge.value_counts().to_string())
    b = j[j._merge == "both"]
    for col in ("sn_dedup", "sn15", "sn3", "sn6", "conn_r_best", "r0_3", "r6_12"):
        d = np.abs(b[col + "_mine"] - b[col + "_w6"])
        lines.append(f"{col}: maxabsdiff={d.max():.6g} mean={d.mean():.6g}")
    lines.append(f"C1 agree={int((b.C1_pass_mine == b.C1_pass_w6).sum())}/{len(b)} C3wing agree={int((b.C3_wing_reject_mine == b.C3_wing_reject_w6).sum())}/{len(b)}")
lines.append(f"pixel mine={len(mp)} wave6={len(w6pix)}")
if len(mp) and len(w6pix):
    # wave6 pixel file has no x_sp: match by nearest ra/dec within the same cell
    from scipy.spatial import cKDTree as _KD
    def _unit(ra, dec):
        r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
        return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
    pairs = []
    for cell in W6:
        a = mp[mp.cell == cell]; b_ = w6pix[w6pix.cell == cell]
        if not len(a) or not len(b_):
            continue
        tr = _KD(_unit(b_.ra.values, b_.dec.values))
        dist, idx = tr.query(_unit(a.ra.values, a.dec.values))
        chord2 = 2 * np.sin(np.radians(2 / 3600) / 2)
        for i, (dd, j) in enumerate(zip(dist, idx)):
            if dd <= chord2:
                pairs.append((a.iloc[i], b_.iloc[j]))
    lines.append(f"pixel matched within 2arcsec: {len(pairs)} / mine={len(mp)} wave6={len(w6pix)}")
    if pairs:
        agree = sum(1 for x, y in pairs if x.class_op == y.class_op05) if "class_op05" in w6pix.columns else sum(1 for x, y in pairs if x.class_op == y.class_op)
        lines.append(f"class_op (mine vs wave6 class_op05) agree={agree}/{len(pairs)}")
        bad = [(x.cell, x.ra, x.dec, x.class_op, (y.class_op05 if "class_op05" in w6pix.columns else y.class_op)) for x, y in pairs if x.class_op != (y.class_op05 if "class_op05" in w6pix.columns else y.class_op)]
        if bad:
            lines.append("class mismatches:\n" + "\n".join(str(t) for t in bad[:30]))
        for col in ("nat_r0_055", "nat_r055_1", "nat_r1_3", "nat_r3_6", "nat_r6_12", "grad_toward", "grad_opp", "spike_ratio", "hole_frac_12as"):
            d = np.array([abs(float(x[col]) - float(y[col])) for x, y in pairs], float)
            nn = sum(1 for x, y in pairs if (pd.isna(x[col]) != pd.isna(y[col])))
            lines.append(f"{col}: maxabsdiff={np.nanmax(d) if np.isfinite(d).any() else float('nan'):.6g} n_nan_mismatch={nn}")
open(f"{OUT}/results/crosscheck_wave6.txt", "w").write("\n".join(lines))
print("\n".join(lines))
