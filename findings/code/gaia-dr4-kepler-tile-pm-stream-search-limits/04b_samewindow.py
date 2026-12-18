import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"


def strip_S(u, v, pmra, pmdec, r):
    u0 = K.GRID_MIN + int(r["u0_bin"]) * K.BIN
    v0 = K.GRID_MIN + int(r["v0_bin"]) * K.BIN
    L = float(r["L_deg"]); W = float(r["W_deg"])
    inu = (u >= u0) & (u < u0 + L)
    main = inu & (v >= v0) & (v < v0 + W)
    left = inu & (v >= v0 - W) & (v < v0)
    right = inu & (v >= v0 + W) & (v < v0 + 2 * W)
    pmbox = ((pmra >= float(r["pmra_c"]) - 2) & (pmra < float(r["pmra_c"]) + 2)
             & (pmdec >= float(r["pmdec_c"]) - 2) & (pmdec < float(r["pmdec_c"]) + 2))
    N = int((main & pmbox).sum())
    nl = int((left & pmbox).sum()); nr = int((right & pmbox).sum())
    mu = 0.5 * (nl + nr)
    S = (N - mu) / np.sqrt(max(mu, 1.0))
    return dict(N=N, mu=float(mu), S=float(S), Ntot_main=int(main.sum()),
                Ntot_left=int(left.sum()), Ntot_right=int(right.sum()),
                pmfrac_main=float(N / max(main.sum(), 1)))


def main():
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    cand = pd.read_csv(os.path.join(OUT, "candidates.csv"))
    G = pd.read_parquet(os.path.join(OUT, "sample.parquet"),
                        columns=["source_id", "ra", "dec", "pmra", "pmdec", "phot_g_mean_mag"])
    x, y = K.tangent(G["ra"].values, G["dec"].values, ra0, dec0)
    pmra0 = G["pmra"].values.astype(float)
    pmdec0 = G["pmdec"].values.astype(float)

    # Roman sample completeness audit (independent of candidates)
    R = pd.read_parquet("work/muse_kepgaia4new/sample_1087.parquet", columns=["ra", "dec"])
    rx, ry = K.tangent(R["ra"].values, R["dec"].values, ra0, dec0)
    audit_txt = ("roman_sample_n=%d gaia_sample_n=%d" % (len(R), len(G)))
    print(audit_txt, flush=True)

    shuffles = []
    for k in range(5):
        a, b, _, _ = K.shuffle_pm(x, y, pmra0, pmdec0, 20261214 + k)
        shuffles.append((a, b))
        print("shuffle pm ready", k, flush=True)

    rows = []
    for _, r in cand.iterrows():
        u, v = K.rotate(x, y, float(r["theta_deg"]))
        real = strip_S(u, v, pmra0, pmdec0, r)
        sh_S = []
        for a, b in shuffles:
            sh_S.append(strip_S(u, v, a, b, r)["S"])
        sh_S = np.array(sh_S)
        # expected Roman-sample fraction in this strip (completeness audit)
        ru, rv = K.rotate(rx, ry, float(r["theta_deg"]))
        u0 = K.GRID_MIN + int(r["u0_bin"]) * K.BIN
        v0 = K.GRID_MIN + int(r["v0_bin"]) * K.BIN
        nrom_strip = int(((ru >= u0) & (ru < u0 + float(r["L_deg"]))
                          & (rv >= v0) & (rv < v0 + float(r["W_deg"]))).sum())
        ntot_side = 0.5 * (real["Ntot_left"] + real["Ntot_right"])
        rec = dict(peak_rank=int(r["peak_rank"]), S_real=float(r["S"]),
                   N_real=int(r["N"]), mu_real=float(r["mu"]),
                   S_samewindow_real_recomputed=real["S"],
                   shuffle_S_samewindow_max=float(sh_S.max()),
                   shuffle_S_samewindow_median=float(np.median(sh_S)),
                   shuffle_S_samewindow_all="/".join("%.2f" % v for v in sh_S),
                   total_density_ratio_strip_vs_sidebands=float(real["Ntot_main"] / max(ntot_side, 1)),
                   pmbox_ratio_N_over_mu=float(r["N"] / r["mu"]) if r["mu"] else np.nan,
                   n_roman_sample_in_strip=nrom_strip,
                   refuted_samewindow=bool(real["S"] <= sh_S.max()))
        rows.append(rec)
        print(rec, flush=True)
    D = pd.DataFrame(rows)
    D.to_csv(os.path.join(OUT, "samewindow_diag.csv"), index=False)
    with open(os.path.join(OUT, "roman_completeness_audit.txt"), "w") as f:
        f.write(audit_txt + "\n")
        f.write("sample_1087 requires >=3 Roman detections (F146<=20); it is a sparse subset of the "
                "Gaia G<=20 bulk, so a matched fraction near the global density ratio is expected "
                "even for genuine stars. Per-strip Roman counts are in samewindow_diag.csv.\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
