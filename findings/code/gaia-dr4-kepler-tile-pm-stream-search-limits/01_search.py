import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"


def load_mode(mode):
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    if mode == "inject":
        G = pd.read_parquet(os.path.join(OUT, "inject_sample.parquet"))
    else:
        G = pd.read_parquet(os.path.join(OUT, "sample.parquet"))
    x, y = K.tangent(G["ra"].values, G["dec"].values, ra0, dec0)
    pmra = G["pmra"].values.astype(float)
    pmdec = G["pmdec"].values.astype(float)
    nsmall = 0
    if mode.startswith("shuffle"):
        k = int(mode.replace("shuffle", ""))
        pmra, pmdec, nsmall, nstrat = K.shuffle_pm(x, y, pmra, pmdec, 20261214 + k)
        print("shuffle", k, "small-strata stars kept PM:", nsmall, "strata", nstrat, flush=True)
    return G, x, y, pmra, pmdec, ra0, dec0


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "real"
    t0 = time.time()
    G, x, y, pmra, pmdec, ra0, dec0 = load_mode(mode)
    n = len(G)
    print("mode", mode, "n", n, flush=True)

    # Coverage per (theta, L, W), computed once from positions (unchanged by PM controls)
    cov = {}
    for th in K.ANGLES:
        u, v = K.rotate(x, y, float(th))
        occ = (K.grid_hist(u, v) > 0).astype(np.int64)
        oii = K.integral(occ)
        for L in K.LENGTHS:
            for W in K.WIDTHS:
                cov[(float(th), L, W)] = K.coverage_arrays(oii, int(round(L / K.BIN)), int(round(W / K.BIN)))
        print("coverage theta", th, "elapsed %.1fs" % (time.time() - t0), flush=True)

    sidx, starts = K.pm_bin_indices(pmra, pmdec)
    nbins_total = len(K.PM_CENTRES) ** 2
    used = []
    for b in range(nbins_total):
        cnt = int(starts[b + 1] - starts[b])
        if cnt >= 250:
            used.append(b)
    print("PM bins used (>=250):", len(used), "of", nbins_total,
          "assignments", int(starts[-1]), flush=True)

    peak_rows = []
    conf_rows = []
    for bi, b in enumerate(used):
        idx = sidx[starts[b]:starts[b + 1]]
        bra = b // len(K.PM_CENTRES)
        bdec = b % len(K.PM_CENTRES)
        pmc_ra = float(K.PM_CENTRES[bra])
        pmc_dec = float(K.PM_CENTRES[bdec])
        xs = x[idx]
        ys = y[idx]
        for th in K.ANGLES:
            u, v = K.rotate(xs, ys, float(th))
            h = K.grid_hist(u, v)
            ii = K.integral(h.astype(np.int64))
            for L in K.LENGTHS:
                lb = int(round(L / K.BIN))
                for W in K.WIDTHS:
                    wb = int(round(W / K.BIN))
                    main_arr, left_arr, right_arr = K.strip_arrays(ii, lb, wb)
                    mu = 0.5 * (left_arr + right_arr)
                    cm, cl, cr = cov[(float(th), L, W)]
                    with np.errstate(invalid="ignore", divide="ignore"):
                        S = np.where((cm >= 0.90) & (cl >= 0.80) & (cr >= 0.80) & (mu >= 5),
                                     (main_arr - mu) / np.sqrt(np.maximum(mu, 1.0)), -np.inf)
                    if not np.isfinite(S).any():
                        continue
                    flat = S.ravel()
                    imax = int(np.argmax(flat))
                    smax = float(flat[imax])
                    iu, iv = np.unravel_index(imax, S.shape)
                    # v origin bin = iv + wb (strip_arrays offset), u origin = iu
                    v0b = int(iv + wb)
                    u0b = int(iu)
                    def rec(iu_, iv_, s_):
                        v0 = int(iv_ + wb)
                        cu = K.GRID_MIN + (iu_ + lb / 2.0) * K.BIN
                        cv = K.GRID_MIN + (v0 + wb / 2.0) * K.BIN
                        cx, cy = K.unrotate(np.array([cu]), np.array([cv]), float(th))
                        cra, cdec = K.untangent(cx, cy, ra0, dec0)
                        return dict(mode=mode, pmra_c=pmc_ra, pmdec_c=pmc_dec,
                                    theta_deg=float(th), L_deg=float(L), W_deg=float(W),
                                    u0_bin=int(iu_), v0_bin=int(v0),
                                    centre_x=float(cx[0]), centre_y=float(cy[0]),
                                    centre_ra=float(cra[0]) % 360.0, centre_dec=float(cdec[0]),
                                    N=int(main_arr[iu_, iv_]), mu=float(mu[iu_, iv_]),
                                    S=float(s_), cov_main=float(cm[iu_, iv_]),
                                    cov_left=float(cl[iu_, iv_]), cov_right=float(cr[iu_, iv_]))
                    conf_rows.append(rec(int(iu), int(iv), smax))
                    if smax >= 6.0:
                        k5 = min(5, flat.size)
                        top = np.argpartition(flat, -k5)[-k5:]
                        for t in top:
                            s_ = float(flat[t])
                            if s_ >= 6.0:
                                a_, b_ = np.unravel_index(int(t), S.shape)
                                peak_rows.append(rec(int(a_), int(b_), s_))
        if bi % 25 == 0:
            print("bin", bi, "/", len(used), "pmc", pmc_ra, pmc_dec,
                  "elapsed %.1fs" % (time.time() - t0), flush=True)

    peaks = pd.DataFrame(peak_rows)
    conf = pd.DataFrame(conf_rows)
    peaks.to_csv(os.path.join(OUT, "peaks_raw_%s.csv" % mode), index=False)
    conf.to_csv(os.path.join(OUT, "config_maxima_%s.csv" % mode), index=False)
    gmax = float(conf["S"].max()) if len(conf) else None
    summary = dict(mode=mode, n=int(n), bins_used=int(len(used)),
                   n_peaks_raw=int(len(peaks)), n_configs=int(len(conf)),
                   config_max_S=gmax, runtime_s=float(time.time() - t0))
    with open(os.path.join(OUT, "summary_%s.json" % mode), "w") as f:
        json.dump(summary, f, indent=1)
    print("DONE", json.dumps(summary), flush=True)
    if len(conf):
        r = conf.loc[conf["S"].idxmax()]
        print("global max row:", r.to_dict(), flush=True)


if __name__ == "__main__":
    main()
