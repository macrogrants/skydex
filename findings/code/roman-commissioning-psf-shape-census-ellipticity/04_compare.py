import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Step 4: read-only comparison to muse_binaries PR708 locus (no re-adjudication).
import numpy as np, pandas as pd
from scipy.stats import spearmanr

def main():
    ours = pd.read_csv("work/muse_psfshape/per_detector.csv")
    path = "work/muse_binaries/locus_by_detector.csv"
    if not os.path.exists(path):
        open("work/muse_psfshape/binaries_compare.csv", "w").write("note\nbinaries locus file not present\n")
        print("binaries locus not found; wrote note"); return
    theirs = pd.read_csv(path)
    m = ours.merge(theirs, on=["prog", "filt", "det"], suffixes=("_ours", "_bin"))
    m["d_e_med_abs"] = m["e_med_abs"] - m["e_med_abs_med"]
    m["d_semi_med"] = m["semi_med_ours"] - m["semi_med_bin"]
    m["d_sharp_med"] = m["sharp_med_ours"] - m["sharp_med_bin"]
    m.to_csv("work/muse_psfshape/binaries_compare.csv", index=False)
    lines = [f"overlap groups (prog,filt,det): {len(m)}"]
    for (prog, filt), sub in m.groupby(["prog", "filt"]):
        if len(sub) >= 5:
            rho, _ = spearmanr(sub["e_med_abs"], sub["e_med_abs_med"])
        else:
            rho = np.nan
        lines.append(f"{prog} {filt}: n={len(sub)} spearman(|e_med| ours vs binaries)={rho:.3f} "
                     f"median d_e_med_abs={np.median(sub["d_e_med_abs"]):.5f} "
                     f"range ours [{sub["e_med_abs"].min():.5f},{sub["e_med_abs"].max():.5f}] "
                     f"binaries [{sub["e_med_abs_med"].min():.5f},{sub["e_med_abs_med"].max():.5f}] "
                     f"median d_semi={np.median(sub["d_semi_med"]):.5f} median d_sharp={np.nanmedian(sub["d_sharp_med"]):.4f}")
    lines.append("NOTE definitions differ: ours = |median vector e| pooled over exposures per (prog,filt,det);")
    lines.append("binaries locus_by_detector = median over rows of per-(exp,det,magbin,quadrant) |e_med| (v2).")
    open("work/muse_psfshape/binaries_compare.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
