"""muse_1061skyflat 01_manifest: frozen sample from exposures_1061.csv only.

Imaging filters only (GRISM excluded). Pointing groups: per filter in
start order, a new group when target separation from the previous
exposure exceeds 0.01 deg. Select the SECOND exposure of each group.
Writes work/muse_1061skyflat/sample.csv (date column = pointing label
P01..P09) and manifest_report.txt. Metadata only; no pixel values.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

W = "work/muse_1061skyflat"
FILTERS = ["F062", "F106", "F146", "F158", "F213"]


def sep_arcsec(r1, r2):
    dra = (float(r2["target_ra"]) - float(r1["target_ra"])) * np.cos(np.radians(float(r1["target_dec"])))
    ddec = float(r2["target_dec"]) - float(r1["target_dec"])
    return float(np.hypot(dra, ddec) * 3600.0)


def main():
    os.makedirs(W, exist_ok=True)
    idx = pd.read_csv("data/index/exposures_1061.csv", dtype={"exp": str})
    img = idx[idx.filt.isin(FILTERS) & (idx.quality == "OK")].copy()
    img = img.sort_values(["filt", "start"]).reset_index(drop=True)
    rows = []
    lines = [f"muse_1061skyflat 01_manifest {pd.Timestamp.utcnow().isoformat()}",
             f"imaging exposures in index: {len(img)}",
             f"filters: {sorted(img.filt.unique())}"]
    all_steps = []
    for filt in FILTERS:
        sub = img[img.filt == filt].reset_index(drop=True)
        groups = []
        cur = [0]
        for i in range(1, len(sub)):
            if sep_arcsec(sub.iloc[i - 1], sub.iloc[i]) > 36.0:  # 0.01 deg
                groups.append(cur); cur = [i]
            else:
                cur.append(i)
        groups.append(cur)
        steps = [sep_arcsec(sub.iloc[g[0]], sub.iloc[pg[0]]) for pg, g in zip(groups[:-1], groups[1:])]
        all_steps += steps
        lines.append(f"{filt}: {len(sub)} exposures, {len(groups)} pointing groups, "
                     f"group sizes {[len(g) for g in groups]}, steps(arcsec) {[round(s) for s in steps]}")
        assert len(groups) == 9, f"{filt}: expected 9 pointing groups, got {len(groups)}"
        for pi, g in enumerate(groups, start=1):
            sel = sub.iloc[g[1]]  # SECOND exposure in group
            rows.append(dict(prog=1061, filt=filt, date=f"P{pi:02d}", pointing_index=pi,
                             exp=str(sel["exp"]), start=str(sel["start"]),
                             mjd_mid=float(sel["mjd_mid"]), exptime=float(sel["exptime"]),
                             roll_ref=float(sel["roll_ref"]), dither=str(sel["dither"]),
                             target_ra=float(sel["target_ra"]), target_dec=float(sel["target_dec"]),
                             source="new"))
    S = pd.DataFrame(rows)
    assert len(S) == 45, f"expected 45 selected exposures, got {len(S)}"
    steps = np.array(all_steps)
    lines.append(f"selected exposures: {len(S)} (5 filters x 9 pointings)")
    lines.append(f"pointing steps arcsec: min {steps.min():.1f} median {np.median(steps):.1f} max {steps.max():.1f}")
    lines.append(f"roll_ref range deg: {S.roll_ref.min():.3f} .. {S.roll_ref.max():.3f} "
                 f"(span {S.roll_ref.max()-S.roll_ref.min():.3f})")
    lines.append(f"dates (UTC): {S.start.min()} .. {S.start.max()}")
    lines.append(f"exptimes by filter: {S.groupby('filt').exptime.unique().to_dict()}")
    lines.append("detector-exposures expected: 45 x 18 = 810")
    S.to_csv(f"{W}/sample.csv", index=False)
    open(f"{W}/manifest_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
