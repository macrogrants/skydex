import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Planted two-eclipse injections (catalogue level, PSF+aperture), frozen grid:
D1 x D2/D1 x P x q = 3x2x3x2=36 cells x 100 quiet hosts. Recovery =
E1+E2+E3+E6 + aperture E5 (gate values) AND alias-family frequency match."""
import sys, json
sys.path.insert(0, "code/muse_lmcebls")
import numpy as np, pandas as pd
import blslib2 as B
from common2 import *

rng = np.random.default_rng(1018)
# --- hosts: deterministic sample of searched stars with real SR2 < 20
hosts = []  # (det, sid)
for det in DETS:
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); t = mjd.astype(float)
    freqs, df, T = B.freq_grid(t)
    sidx = np.where(st.searched.values)[0]
    k = max(1, len(sidx) // 60)
    cand = sidx[::k][:60]
    rmm = load_r(det, 1); sigy = sigma_y(st.sig.values.astype(float))
    Y = np.full((len(cand), len(t)), np.nan); Wm = np.zeros_like(Y)
    for j, sid in enumerate(cand):
        yy = to_mag(np.asarray(rmm[sid], dtype=np.float64))
        v = good & np.isfinite(yy); Y[j, v] = yy[v]; Wm[j, v] = 1.0 / sigy[sid] ** 2
    SR, _, _, _, _ = B.batch_coarse2(Y, Wm, t, freqs)
    for j, sid in enumerate(cand):
        if SR[j] < 20:
            hosts.append((det, int(sid)))
    print(det, "hosts pool", len(hosts), flush=True)
    if len(hosts) >= 100:
        break
hosts = hosts[:100]
json.dump(hosts, open(os.path.join(W, "inject_hosts.json"), "w"))
print("total hosts", len(hosts), flush=True)

cells = [(D1, r, P, q) for D1 in (0.15, 0.30, 0.60) for r in (0.3, 0.7) for P in (0.06, 0.15, 0.35) for q in (0.05, 0.12)]
# build injection rows grouped by det (common t per det identical anyway)
rows_out = []
for det in sorted(set(d for d, _ in hosts)):
    hs = [s for d, s in hosts if d == det]
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); t = mjd.astype(float)
    freqs, df, T = B.freq_grid(t)
    rmm = load_r(det, 1); sigy = sigma_y(st.sig.values.astype(float))
    Yin = []; Win = []; Aall = []
    for sid in hs:
        yy = to_mag(np.asarray(rmm[sid], dtype=np.float64))
        v = good & np.isfinite(yy)
        ya, wa = ap_row_mag(det, sid)
        for (D1, rr, P, q) in cells:
            f = 1.0 / P; ph = (t * f) % 1.0
            m1 = (((ph - 0.13) % 1.0) < q) & v
            m2 = (((ph - 0.13 - 0.5) % 1.0) < q) & v
            y2 = yy.copy(); y2[m1] += D1; y2[m2] += D1 * rr
            Yin.append(y2); Win.append(np.where(v, 1.0 / sigy[sid] ** 2, 0.0))
            ya2 = ya.copy(); ya2[m1] += D1; ya2[m2] += D1 * rr
            Aall.append((ya2, wa, sid, D1, rr, P, q))
    Yin = np.array(Yin); Win = np.array(Win)
    res = B.process_rows(Yin, Win, t, freqs, df)
    gate = res["E1"] & res["E2"] & res["E3"] & res["E6"]
    # aperture E5 per injection (single fits on injected aperture rows)
    E5 = np.zeros(len(Aall), bool)
    for i, (ya2, wa, sid, D1, rr, P, q) in enumerate(Aall):
        e = B.exact_single2(t, ya2, wa, float(res["f_best"][i]), float(res["q"][i]), float(res["startbin"][i]) / B.NB)
        E5[i] = bool(e["D1"] >= 0.10 and e["D1"] / e["sigma_D1"] >= 3 and e["D2"] > 0)
    ftrue = np.array([1.0 / c[2] for (_, _, _, _, _, _, _) in []] )  # placeholder
    meta = []
    for sid in hs:
        for (D1, rr, P, q) in cells:
            meta.append((sid, D1, rr, P, q))
    for i, (sid, D1, rr, P, q) in enumerate(meta):
        ft = 1.0 / P; fr = float(res["f_best"][i])
        alias = any(abs(fr - (ft + kk / 1.0 + mm / T)) <= 2 * df for kk in range(-5, 6) for mm in range(-3, 4))
        harm = abs(fr - 2 * ft) <= 2 * df or abs(fr - ft / 2) <= 2 * df
        rows_out.append(dict(det=det, sid=int(sid), D1_true=D1, ratio_true=rr, P_true=P, q_true=q,
                             gates=bool(gate[i] and E5[i]), E5=bool(E5[i]),
                             recovered_alias=bool(gate[i] and E5[i] and (alias or harm)),
                             f_rec=fr, P_rec=float(res["P_best"][i]), D1_rec=float(res["D1"][i]), D2_rec=float(res["D2"][i])))
    print(det, "injections done", len(hs) * len(cells), flush=True)
inj = pd.DataFrame(rows_out)
inj.to_csv(os.path.join(W, "injections.csv"), index=False)
eff = inj.groupby(["D1_true", "ratio_true", "P_true", "q_true"]).agg(
    n=("recovered_alias", "size"), rec=("recovered_alias", "sum"),
    gates_any=("gates", "sum")).reset_index()
eff["efficiency"] = eff.rec / eff.n
eff.to_csv(os.path.join(W, "efficiency.csv"), index=False)
print(eff.to_string(), flush=True)
print("DONE03")
