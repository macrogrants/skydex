import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT = "work/muse_smoothpfsc"
foot = pd.read_csv(f"{OUT}/results/footprint.csv", dtype={"cell": str})
def unit(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
w6surv = pd.read_csv("work/muse_smoothdwarfs/results/survivors.csv", dtype={"prog": str})
w6_1084 = w6surv[w6surv.prog == "1084"].reset_index(drop=True)
w6tree = cKDTree(unit(w6_1084.ra.values, w6_1084.dec.values)) if len(w6_1084) else None
W6CELLS = set(f"261p72x{x}y{y}" for x in range(34, 38) for y in range(64, 68))
counts_l, surv_l, pix_l, cell_l, ascii_parts = [], [], [], [], []
missing = []
for cell in foot.cell:
    for kind, lst in (("counts", counts_l), ("survivors", surv_l), ("pixel", pix_l), ("cellstat", cell_l)):
        p = f"{OUT}/results/parts/{'cellstat' if kind=='cellstat' else kind}_{cell}.csv"
        if os.path.exists(p):
            try:
                d = pd.read_csv(p, dtype={"prog": str, "cell": str})
            except pd.errors.EmptyDataError:
                d = pd.DataFrame()
            if len(d):
                lst.append(d)
        elif kind == "pixel":
            missing.append(cell)
    ap = f"{OUT}/results/parts/ascii_{cell}.txt"
    if os.path.exists(ap):
        ascii_parts.append(open(ap).read())
counts = pd.concat(counts_l, ignore_index=True) if counts_l else pd.DataFrame()
surv = pd.concat(surv_l, ignore_index=True) if surv_l else pd.DataFrame()
pix = pd.concat(pix_l, ignore_index=True) if pix_l else pd.DataFrame()
cells = pd.concat(cell_l, ignore_index=True) if cell_l else pd.DataFrame()
if len(surv):
    surv["pid"] = [f"{c}__x{int(round(x))}_y{int(round(y))}" for c, x, y in zip(surv.cell, surv.x_sp, surv.y_sp)]
    surv["sid"] = [f"S{i:03d}" for i in range(len(surv))]
    # extension flag: not a wave6 block cell AND >10 arcsec from every wave6 PFAC survivor
    ext = np.array([c not in W6CELLS for c in surv.cell])
    if w6tree is not None:
        dist, _ = w6tree.query(unit(surv.ra.values, surv.dec.values))
        chord10 = 2 * np.sin(np.radians(10 / 3600) / 2)
        ext &= dist > chord10
    surv["is_extension"] = ext
    if len(pix):
        m = dict(zip(surv.pid, surv.sid))
        pix["sid"] = pix.pid.map(m)
        pix = pix[pix.sid.notna()].copy()
        em = dict(zip(surv.pid, surv.is_extension))
        pix["is_extension"] = pix.pid.map(em)
counts.to_csv(f"{OUT}/results/counts.csv", index=False)
cells.to_csv(f"{OUT}/results/cells.csv", index=False)
if len(surv):
    surv.to_csv(f"{OUT}/results/survivors.csv", index=False)
    surv[surv.is_extension].to_csv(f"{OUT}/results/survivors_extension.csv", index=False)
if len(pix):
    pix.to_csv(f"{OUT}/results/pixel_classifications.csv", index=False)
    pix[pix.is_extension == True].to_csv(f"{OUT}/results/pixel_classifications_extension.csv", index=False) if "is_extension" in pix else None
open(f"{OUT}/results/ascii_stamps.txt", "w").write("\n".join(ascii_parts))
ok = cells[cells.status == "ok"] if len(cells) and "status" in cells else cells
area_tot = float(ok.valid_area_deg2.sum()) if len(ok) else np.nan
area_ext = float(ok[~ok.cell.isin(W6CELLS)].valid_area_deg2.sum()) if len(ok) else np.nan
print(f"cells ok={len(ok)}/{len(foot)} missing_pixel_parts={len(missing)}")
print(f"area total={area_tot:.4f} deg2 extension={area_ext:.4f} deg2")
if len(counts):
    ded = counts[counts.kernel == "dedup"]
    for lab, sub in (("pooled", ded), ("extension", ded[~ded.cell.isin(W6CELLS)])):
        piv = sub.groupby(["mode", "thresh"])["n"].sum().unstack(0)
        print(lab); print(piv.to_string())
if len(surv):
    print(f"survivors total={len(surv)} extension={int(surv.is_extension.sum())} wave6block={int((~surv.cell.isin(W6CELLS)).sum()) + int(surv.cell.isin(W6CELLS).sum())}")
if len(pix):
    print("pixel classes pooled:", pix.class_op.value_counts().to_dict())
    if "is_extension" in pix:
        print("pixel classes extension:", pix[pix.is_extension == True].class_op.value_counts().to_dict())
print("wave6 1084 survivors for dedupe:", len(w6_1084))
