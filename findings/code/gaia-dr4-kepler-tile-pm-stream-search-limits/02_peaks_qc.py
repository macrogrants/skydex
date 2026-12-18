import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"


def suppress(peaks):
    p = peaks.sort_values("S", ascending=False).reset_index(drop=True)
    acc = []
    for _, r in p.iterrows():
        dup = False
        for a in acc:
            dth = abs(float(r["theta_deg"]) - float(a["theta_deg"])) % 180.0
            dth = min(dth, 180.0 - dth)
            dcen = float(np.hypot(r["centre_x"] - a["centre_x"], r["centre_y"] - a["centre_y"]))
            dpm = float(np.hypot(r["pmra_c"] - a["pmra_c"], r["pmdec_c"] - a["pmdec_c"]))
            if dth < 20.0 and dcen < 1.0 and dpm < 6.0:
                dup = True
                break
        if not dup:
            acc.append(r.to_dict())
    return pd.DataFrame(acc)


def main():
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    ctrl_max = -np.inf
    ctrl_rows = []
    for fn in sorted(glob.glob(os.path.join(OUT, "summary_shuffle*.json"))):
        with open(fn) as f:
            s = json.load(f)
        ctrl_rows.append(s)
        ctrl_max = max(ctrl_max, float(s["config_max_S"]))
    print("control global max S:", ctrl_max, ctrl_rows, flush=True)

    peaks = pd.read_csv(os.path.join(OUT, "peaks_raw_real.csv"))
    print("real raw peaks S>=6:", len(peaks), flush=True)
    sup = suppress(peaks)
    sup = sup.reset_index(drop=True)
    sup.insert(0, "peak_rank", np.arange(1, len(sup) + 1))
    sup.to_csv(os.path.join(OUT, "peaks_suppressed.csv"), index=False)
    print("suppressed peaks:", len(sup), flush=True)

    G = pd.read_parquet(os.path.join(OUT, "sample.parquet"))
    x, y = K.tangent(G["ra"].values, G["dec"].values, ra0, dec0)
    pmra = G["pmra"].values.astype(float)
    pmdec = G["pmdec"].values.astype(float)
    sid = G["source_id"].values

    os.makedirs(os.path.join(OUT, "peak_members"), exist_ok=True)
    rows = []
    qc = sup[sup["S"] >= 6.5].head(100).copy()
    print("QC peaks S>=6.5 (cap 100):", len(qc), flush=True)
    for _, r in qc.iterrows():
        m = ((pmra >= r["pmra_c"] - 2) & (pmra < r["pmra_c"] + 2)
             & (pmdec >= r["pmdec_c"] - 2) & (pmdec < r["pmdec_c"] + 2))
        idx = np.flatnonzero(m)
        u, v = K.rotate(x[idx], y[idx], float(r["theta_deg"]))
        lb = int(round(r["L_deg"] / K.BIN))
        wb = int(round(r["W_deg"] / K.BIN))
        u0 = K.GRID_MIN + int(r["u0_bin"]) * K.BIN
        v0 = K.GRID_MIN + int(r["v0_bin"]) * K.BIN
        sel = (u >= u0) & (u < u0 + r["L_deg"]) & (v >= v0) & (v < v0 + r["W_deg"])
        midx = idx[sel]
        uu = u[sel] - u0
        vv = v[sel] - v0
        rank = int(r["peak_rank"])
        pd.DataFrame(dict(source_id=sid[midx], ra=G["ra"].values[midx],
                          dec=G["dec"].values[midx],
                          pmra=pmra[midx], pmdec=pmdec[midx],
                          phot_g=G["phot_g_mean_mag"].values[midx],
                          u_along=uu, v_across=vv)).to_csv(
            os.path.join(OUT, "peak_members", "peak_%03d.csv" % rank), index=False)
        if len(midx) >= 3:
            su = np.sort(uu)
            span = float(su[-1] - su[0]) / float(r["L_deg"])
            gaps = np.diff(su)
            maxgap = float(gaps.max()) / float(r["L_deg"]) if len(gaps) else 1.0
            midfrac = float(np.mean((uu >= r["L_deg"] / 3) & (uu < 2 * r["L_deg"] / 3)))
            rms_along = float(np.sqrt(np.mean((uu - uu.mean()) ** 2)))
            rms_across = float(np.sqrt(np.mean((vv - vv.mean()) ** 2)))
            elong = rms_along / rms_across if rms_across > 0 else np.inf
            def mad(v):
                return float(1.4826 * np.median(np.abs(v - np.median(v))))
            sc_ra = mad(pmra[midx])
            sc_dec = mad(pmdec[midx])
        else:
            span = maxgap = midfrac = elong = sc_ra = sc_dec = np.nan
        gates = dict(
            g_S8=bool(r["S"] >= 8.0),
            g_N30=bool(r["N"] >= 30),
            g_excess25=bool(r["N"] - r["mu"] >= 25),
            g_ratio=bool(r["mu"] > 0 and r["N"] / r["mu"] >= 1.35),
            g_above_controls=bool(r["S"] > ctrl_max),
            g_span=bool(span >= 0.65),
            g_gap=bool(maxgap <= 0.40),
            g_midthird=bool(midfrac >= 0.18),
            g_pmscatter=bool(sc_ra <= 2.5 and sc_dec <= 2.5),
            g_elong=bool(elong >= 3.0),
        )
        rec = dict(r)
        rec.update(dict(n_members=int(len(midx)), span_frac=span, max_gap_frac=maxgap,
                        mid_third_frac=midfrac, rms_along=rms_along if len(midx) >= 3 else np.nan,
                        rms_across=rms_across if len(midx) >= 3 else np.nan,
                        elong=elong, pm_scatter_ra=sc_ra, pm_scatter_dec=sc_dec,
                        control_global_max_S=float(ctrl_max),
                        all_gates=bool(all(gates.values()))))
        rec.update(gates)
        rows.append(rec)
    Q = pd.DataFrame(rows)
    Q.to_csv(os.path.join(OUT, "peaks_qc.csv"), index=False)
    cand = Q[Q["all_gates"]].copy() if len(Q) else Q
    cand.to_csv(os.path.join(OUT, "candidates.csv"), index=False)
    print("gate-passing candidates:", len(cand), flush=True)
    print(Q.head(15).to_string(index=False) if len(Q) else "no QC peaks", flush=True)

    # Positive controls: config maxima near known clusters
    conf = pd.read_csv(os.path.join(OUT, "config_maxima_real.csv"))
    pos = []
    for name, cra, cdec in [("NGC6791", 290.22083, 37.77806), ("NGC6811", 292.59, 46.25),
                            ("NGC6819", 294.28, 38.53)]:
        cx, cy = K.tangent(np.array([cra]), np.array([cdec]), ra0, dec0)
        d = np.hypot(conf["centre_x"].values - cx[0], conf["centre_y"].values - cy[0])
        near = conf.loc[d < 0.3]
        if len(near):
            br = near.loc[near["S"].idxmax()]
            pos.append(dict(cluster=name, ra=cra, dec=cdec, max_S_near=float(br["S"]),
                            N=int(br["N"]), mu=float(br["mu"]), L=float(br["L_deg"]),
                            W=float(br["W_deg"]), theta=float(br["theta_deg"]),
                            pmra_c=float(br["pmra_c"]), pmdec_c=float(br["pmdec_c"]),
                            n_configs_near=int(len(near))))
        else:
            pos.append(dict(cluster=name, ra=cra, dec=cdec, max_S_near=np.nan))
    pd.DataFrame(pos).to_csv(os.path.join(OUT, "positive_controls.csv"), index=False)
    print(pd.DataFrame(pos).to_string(index=False), flush=True)

    # Injection recovery, if injected peaks exist
    ipath = os.path.join(OUT, "peaks_raw_inject.csv")
    if os.path.exists(ipath):
        inj = pd.read_csv(ipath)
        truth = pd.read_csv(os.path.join(OUT, "inject_truth.csv"))
        rows = []
        for _, t in truth.iterrows():
            dx = inj["centre_x"].values - t["centre_x"]
            dy = inj["centre_y"].values - t["centre_y"]
            # perpendicular / along offsets in the truth frame
            th = np.radians(t["theta_deg"])
            perp = np.abs(-dx * np.sin(th) + dy * np.cos(th))
            along = np.abs(dx * np.cos(th) + dy * np.sin(th))
            dth = np.abs(inj["theta_deg"].values % 180 - t["theta_deg"] % 180)
            dth = np.minimum(dth, 180 - dth)
            dpm = np.hypot(inj["pmra_c"].values - t["pmra_c"],
                           inj["pmdec_c"].values - t["pmdec_c"])
            ok = (inj["S"].values >= 8) & (perp < 0.2) & (along < 1.5) & (dth <= 20) & (dpm < 3)
            rows.append(dict(stream_id=int(t["stream_id"]), N_inj=int(t["N_inj"]),
                             recovered=bool(ok.any()),
                             best_S_near=float(inj.loc[ok, "S"].max()) if ok.any() else np.nan))
        R = pd.DataFrame(rows)
        R.to_csv(os.path.join(OUT, "injection_recovery.csv"), index=False)
        print(R.groupby("N_inj")["recovered"].agg(["sum", "count", "mean"]).to_string(), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
