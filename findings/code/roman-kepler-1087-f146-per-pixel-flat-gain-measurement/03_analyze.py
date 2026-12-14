"""muse_kepflatpix 03_analyze: frozen verdicts from 02_measure summaries
(RULES.md). Cross-detector correlations from the frozen subsample,
block-grid identity pilot vs the published kepskyflat wfi18 values."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_kepflatpix")
import numpy as np, pandas as pd
import pixlib

W = "work/muse_kepflatpix"
PROD = f"{W}/detprod"


def block_pilot_wfi18():
    """Recompute kepskyflat-style A8/r_split for wfi18 from stored grids."""
    z = np.load(f"{PROD}/wfi18.npz")
    G = np.asarray(z["block_grids"], dtype=np.float64)  # (36,32,32) SB units
    F = np.full_like(G, np.nan)
    for i in range(G.shape[0]):
        a, bx, by, nb = pixlib.plane_from_grid(G[i])
        if np.isfinite(a) and a != 0:
            ys, xs = np.where(np.isfinite(G[i]))
            u = (xs * 128.0 + 64.0 - 2043.5) / 2043.5
            v = (ys * 128.0 + 64.0 - 2043.5) / 2043.5
            F[i, ys, xs] = (G[i, ys, xs] - (a + bx * u + by * v)) / a
    # arcminute 8x8 bins: median of 4x4 sub-blocks, valid if >=4 finite
    B = np.full((G.shape[0], 8, 8), np.nan)
    for i in range(G.shape[0]):
        for by_ in range(8):
            for bx_ in range(8):
                sub = F[i, by_ * 4:(by_ + 1) * 4, bx_ * 4:(bx_ + 1) * 4]
                if np.isfinite(sub).sum() >= 4:
                    B[i, by_, bx_] = float(np.nanmedian(sub))
    valid_frac = np.isfinite(B).mean(axis=0)
    cross = valid_frac >= 0.80
    with np.errstate(invalid="ignore"):
        mean_map = np.nanmean(np.where(cross[None], B, np.nan), axis=0)
        h1 = np.nanmean(np.where(cross[None], B[:18], np.nan), axis=0)
        h2 = np.nanmean(np.where(cross[None], B[18:], np.nan), axis=0)
    A8 = float(np.sqrt(np.nanmean(mean_map[cross] ** 2))) if cross.any() else np.nan
    r = pixlib.pearson(h1[cross], h2[cross])
    return A8 * 1e3, r, int(cross.sum())


def main():
    S = pd.read_csv(f"{W}/summary_partial.csv")
    S = S[S["status"] == "DONE"].copy()
    # cross-detector from frozen subsample
    subs = {}
    for det in S["det"]:
        z = np.load(f"{PROD}/{det}.npz")
        subs[det] = (np.asarray(z["sub_Hall"], dtype=float), np.asarray(z["sub_valid"], dtype=bool))
    rx = {}
    for det in S["det"]:
        vals, val = subs[det]
        rs = []
        for other in S["det"]:
            if other == det:
                continue
            v2, val2 = subs[other]
            m = val & val2 & np.isfinite(vals) & np.isfinite(v2)
            if m.sum() >= 1000:
                rs.append(pixlib.pearson(vals[m], v2[m]))
        rx[det] = float(np.nanmedian(rs)) if rs else np.nan
    S["r_xdet"] = S["det"].map(rx)
    S["measurable"] = (S["valid_frac"] >= 0.80) & (S["n_ok_A"] >= 12) & (S["n_ok_B"] >= 12)
    S["gate_amp"] = S["A_pix_1e3"] > 2.0 * S["noise_rms_1e3"]
    S["gate_epoch"] = (S["r_epoch"] >= 0.5) & (S["r_epoch"] > S["r_shuffle_p95"])
    S["gate_rand"] = S["r_rand"] >= 0.5
    S["gate_bright"] = (S["A_pix_bright_1e3"] / S["A_pix_1e3"] >= 0.5) & (S["r_epoch_bright"] >= 0.5)
    def verdict(r):
        if not r["measurable"]:
            return "UNMEASURABLE"
        if r["gate_amp"] and r["gate_epoch"] and r["gate_rand"] and r["gate_bright"]:
            return "REPRODUCIBLE-PER-PIXEL-FLAT"
        return "NO-REPRODUCIBLE-PER-PIXEL-FLAT"
    S["verdict"] = S.apply(verdict, axis=1)
    def classify(r):
        if r["verdict"] != "REPRODUCIBLE-PER-PIXEL-FLAT":
            return ""
        if r["r_epoch"] - r["r_xdet"] >= 0.2:
            return "DETECTOR-SPECIFIC"
        if r["r_xdet"] >= r["r_epoch"] - 0.05:
            return "FIELD-COMMON"
        return "ORIGIN-UNRESOLVED"
    S["classification"] = S.apply(classify, axis=1)
    S["symmetric"] = (S["verdict"] == "REPRODUCIBLE-PER-PIXEL-FLAT") & (S["r_rot"] >= S["r_epoch"])
    cols = ["det", "n_ok_A", "n_ok_B", "n_err", "n_badq", "valid_frac", "measurable",
            "A_pix_1e3", "noise_rms_1e3", "excess_rms_1e3", "A_pix_unclipped_1e3",
            "robust_sigma_1e3", "sig_frame", "r_epoch", "r_shuffle_med", "r_shuffle_p95",
            "r_rand", "r_epoch_bright", "A_pix_bright_1e3", "r_xdet", "r_rot",
            "rms_raw_1e3", "r_epoch_raw", "frac_gt5sig", "frac_gt10sig",
            "gate_amp", "gate_epoch", "gate_rand", "gate_bright", "verdict",
            "classification", "symmetric"]
    S[cols].to_csv(f"{W}/maps_summary.csv", index=False)
    A8p, rp, nbin = block_pilot_wfi18()
    pilot_ok = np.isfinite(A8p) and abs(A8p - 30.98) <= 2.0 and np.isfinite(rp) and abs(rp - 0.833) <= 0.05
    mm = S[S["measurable"]]
    rep = S[S["verdict"] == "REPRODUCIBLE-PER-PIXEL-FLAT"]
    lines = [
        f"analyze {pd.Timestamp.utcnow().isoformat()}",
        f"detectors done {len(S)}; measurable {int(S.measurable.sum())}; reproducible {len(rep)}: {', '.join(rep.det) if len(rep) else 'none'}",
        f"median A_pix {np.nanmedian(mm.A_pix_1e3) if len(mm) else np.nan:.3f}e-3; median noise floor "
        f"{np.nanmedian(mm.noise_rms_1e3) if len(mm) else np.nan:.3f}e-3; median excess "
        f"{np.nanmedian(mm.excess_rms_1e3) if len(mm) else np.nan:.3f}e-3",
        f"median r_epoch {np.nanmedian(mm.r_epoch) if len(mm) else np.nan:.3f}; median r_rand "
        f"{np.nanmedian(mm.r_rand) if len(mm) else np.nan:.3f}; median r_epoch_raw "
        f"{np.nanmedian(mm.r_epoch_raw) if len(mm) else np.nan:.3f}",
        f"median robust sigma {np.nanmedian(mm.robust_sigma_1e3) if len(mm) else np.nan:.3f}e-3; "
        f"median sig_frame {np.nanmedian(mm.sig_frame) if len(mm) else np.nan:.3f}",
        f"gate counts (measurable): amp {int(mm.gate_amp.sum())}/{len(mm)} epoch {int(mm.gate_epoch.sum())} "
        f"rand {int(mm.gate_rand.sum())} bright {int(mm.gate_bright.sum())}",
        f"block-grid pilot wfi18: A8 {A8p:.3f}e-3 (published 30.98e-3), r_split {rp:.3f} (published 0.833), "
        f"cross-valid bins {nbin}/64; identity {'PASS' if pilot_ok else 'FAIL'}",
        "per-detector verdicts:",
    ]
    for r in S.sort_values("det").itertuples():
        lines.append(f" {r.det} meas={r.measurable} A={r.A_pix_1e3:.3f} noise={r.noise_rms_1e3:.3f} "
                     f"excess={r.excess_rms_1e3:.3f} r_ep={r.r_epoch:.3f} r_sh95={r.r_shuffle_p95:.3f} "
                     f"r_rand={r.r_rand:.3f} r_br={r.r_epoch_bright:.3f} r_xd={r.r_xdet:.3f} "
                     f"r_rot={r.r_rot:.3f} verdict={r.verdict} class={r.classification}")
    open(f"{W}/controls_summary.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
