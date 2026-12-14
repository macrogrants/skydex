"""muse_bulgecrosstalk 05_pixelcheck: frozen pixel-level verification for DETECTED pairs.
Independent observable: 3x3 aperture sums (vic_ap3 on agg_ap3, both
background-subtracted; stored during measurement). PASS iff same sign as the
primary coefficient AND aperture coefficient within factor [0.3, 3.0] of it.
Cap 20 pairs by |c|/SE. Split-half status is merged from 03_fit output."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_bulgecrosstalk")
import numpy as np, pandas as pd
from xtalk_lib import clipped_origin

W = "work/muse_bulgecrosstalk"


def main():
    P = pd.read_csv(f"{W}/pair_summary.csv")
    det = P[P.detected == True].copy()
    det["snr"] = (det.c / det.se).abs()
    det = det.sort_values("snr", ascending=False).head(20)
    SH = pd.read_csv(f"{W}/split_half.csv") if os.path.exists(f"{W}/split_half.csv") and os.path.getsize(f"{W}/split_half.csv") > 2 else pd.DataFrame(columns=["ca", "cv", "kind", "split_half_pass"])
    shmap = {}
    if len(SH):
        for r in SH.itertuples():
            shmap[(int(r.ca), int(r.cv), r.kind)] = bool(r.split_half_pass)
    if len(det) == 0:
        pd.DataFrame([dict(status="n/a", note="no pairs passed frozen gates 1-4; pixel check not triggered")]).to_csv(f"{W}/pixelcheck.csv", index=False)
        print("no detected pairs; pixelcheck n/a")
        return
    m = pd.read_csv(f"{W}/measurements.csv")
    rows = []
    for r in det.itertuples():
        g = m[(m.ca == r.ca) & (m.cv == r.cv) & (m.kind == r.kind)]
        cap_, seap, nkap, _ = clipped_origin(g.agg_ap3.to_numpy(float), g.vic_ap3.to_numpy(float))
        ratio = cap_ / r.c if (np.isfinite(cap_) and r.c != 0) else np.nan
        passed = bool(np.isfinite(cap_) and np.sign(cap_) == np.sign(r.c) and 0.3 <= ratio <= 3.0)
        rows.append(dict(ca=int(r.ca), cv=int(r.cv), kind=r.kind, c_primary=r.c, se_primary=r.se,
                         c_ap3=cap_, se_ap3=seap, ratio_ap3=ratio, n_kept=nkap,
                         split_half_pass=shmap.get((int(r.ca), int(r.cv), r.kind), False),
                         status=("PASS" if passed else "FAIL")))
    out = pd.DataFrame(rows)
    out.to_csv(f"{W}/pixelcheck.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
