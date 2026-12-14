"""muse_eclipticskyflat 04_planted: frozen injection recovery (RULES.md).

Quadrupole P=1e-3*(u^2-v^2)/2 added to f grids of ALL units of the first
measurable group in sorted (prog,texp,filt,det) order; identical
aggregation rerun. PASS iff corr>=0.9 and RMS ratio in [0.5,2.0].
Null plant P=0 on the second measurable group.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import importlib.util
import numpy as np, pandas as pd

spec = importlib.util.spec_from_file_location("a03", "code/muse_eclipticskyflat/03_analyze.py")
a03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a03)

W = "work/muse_eclipticskyflat"
P32 = 1e-3 * (a03.Ug ** 2 - a03.Vg ** 2) / 2.0
P8 = a03.arcmin_map(P32)


def group_maps(gk, plant):
    prog, texp, filt, det = gk
    f = pd.read_csv(f"{W}/frames_new.csv", dtype={"exp": str})
    f["prog"] = f["prog"].astype(int)
    f["badq_s"] = f["badq"].fillna("").astype(str).str.strip()
    sel = f[(f.prog == prog) & (f.texp_class == texp) & (f.filt == filt) & (f.det == det) &
            (f.status == "OK") & (f["badq_s"] != "BADQ")].sort_values("unit_id")
    maps32, maps8 = [], []
    for r in sel.itertuples():
        p = f"{W}/grids/{r.exp}_{r.det}_{str(r.filt).lower()}.npz"
        if not os.path.exists(p):
            continue
        z = np.load(p)
        fg = a03.fgrid(z["G"])
        if plant:
            fg = fg + P32
        maps32.append(fg); maps8.append(a03.arcmin_map(fg))
    if not maps8:
        return None
    A8 = np.stack(maps8)
    valid = np.all(np.isfinite(A8), axis=0)
    mean8 = np.nanmean(A8, axis=0); mean8[~valid] = np.nan
    return mean8, valid, len(maps8)


def main():
    M = pd.read_csv(f"{W}/maps_summary.csv")
    meas = M[M.measurable == True].sort_values(["prog", "texp_class", "filt", "det"]).reset_index(drop=True)
    if len(meas) < 2:
        open(f"{W}/planted_report.txt", "w").write("NOT RUN: fewer than 2 measurable groups\n")
        pd.DataFrame().to_csv(f"{W}/planted.csv", index=False)
        print("NOT RUN: fewer than 2 measurable groups"); return
    rows = []
    for label, idx, plant in (("planted-quadrupole", 0, True), ("null-plant-P0", 1, False)):
        r = meas.iloc[idx]
        gk = (int(r.prog), str(r.texp_class), str(r.filt), str(r.det))
        base = group_maps(gk, False)
        if base is None:
            rows.append(dict(case=label, prog=gk[0], texp_class=gk[1], filt=gk[2], det=gk[3], status="NOT-MEASURABLE"))
            continue
        mean0, valid, nu = base
        if plant:
            mean1, _, _ = group_maps(gk, True)
            diff = mean1 - mean0
            c = a03.pear(diff, P8)
            rd = a03.rms(diff); rp = a03.rms(P8)
            ratio = rd / rp if rp and np.isfinite(rp) else np.nan
            ok = bool(np.isfinite(c) and c >= 0.9 and np.isfinite(ratio) and 0.5 <= ratio <= 2.0)
            rows.append(dict(case=label, prog=gk[0], texp_class=gk[1], filt=gk[2], det=gk[3],
                             n_units=nu, n_bins=int(valid.sum()), corr_recovered=c,
                             rms_diff_1e3=rd * 1e3, rms_P_1e3=rp * 1e3, amplitude_ratio=ratio,
                             status=("PASS" if ok else "FAIL")))
        else:
            rows.append(dict(case=label, prog=gk[0], texp_class=gk[1], filt=gk[2], det=gk[3],
                             n_units=nu, n_bins=int(valid.sum()), corr_recovered=np.nan,
                             rms_diff_1e3=0.0, rms_P_1e3=a03.rms(P8) * 1e3, amplitude_ratio=0.0,
                             status="NULL (differential RMS 0 by construction)"))
    out = pd.DataFrame(rows)
    out.to_csv(f"{W}/planted.csv", index=False)
    txt = out.to_string(index=False)
    open(f"{W}/planted_report.txt", "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
