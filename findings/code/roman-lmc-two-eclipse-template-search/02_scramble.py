import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""E5 aperture confirmation for Epreaper rows; F1 per-candidate scrambles
(cap 100 by dchi2); C1 global control (scrambled searched subsample)."""
import sys, json, time
sys.path.insert(0, "code/muse_lmcebls")
import numpy as np, pandas as pd
import blslib2 as B
from common2 import *

rng = np.random.default_rng(1018)
# ---- assemble exact results
parts = []
for det in DETS:
    fn = os.path.join(W, f"exact_{det}.parquet")
    if os.path.exists(fn):
        parts.append(pd.read_parquet(fn))
ex = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
print("exact rows", len(ex), flush=True)
fin = ex[ex.Epreaper].copy() if len(ex) else ex
print("Epreaper (E1+E2+E3+E6+E4)", len(fin), flush=True)

def aperture_gate_row(det, sid, f, q, startbin):
    ya, wa = ap_row_mag(det, int(sid))
    mjd, good = load_meta(det, 1)
    e = B.exact_single2(mjd.astype(float), ya, wa, float(f), float(q), float(startbin) / B.NB)
    ok = bool(e["D1"] >= 0.10 and e["D1"] / e["sigma_D1"] >= 3 and e["D2"] > 0)
    return ok, e

if len(fin):
    fin["E5"] = False; fin["D1a"] = np.nan; fin["sigma_D1a"] = np.nan; fin["D2a"] = np.nan
    for idxr, rec in fin.iterrows():
        ok, e = aperture_gate_row(str(rec.det), int(rec.sid), rec.f_best, rec.q, rec.startbin)
        fin.loc[idxr, ["E5", "D1a", "sigma_D1a", "D2a"]] = [ok, e["D1"], e["sigma_D1"], e["D2"]]
    fin["Epass"] = fin.Epreaper & fin.E5
else:
    fin["E5"] = False; fin["Epass"] = False
fin.to_csv(os.path.join(W, "finalists_E.csv"), index=False)
print("Epass (incl E5)", int(fin.Epass.sum()) if len(fin) else 0, flush=True)

# ---- F1 scrambles, cap 100 by dchi2
scr_rows = []
ep = fin[fin.Epass].sort_values(["dchi2", "sid"], ascending=[False, True]).copy() if len(fin) else fin
run100 = ep.head(100)
for rec in run100.itertuples():
    det = str(rec.det); sid = int(rec.sid)
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); t = mjd.astype(float)
    freqs, df, T = B.freq_grid(t)
    rmm = load_r(det, 1)
    Y = to_mag(np.asarray(rmm[sid], dtype=np.float64))
    valid = good & np.isfinite(Y)
    sigy = float(sigma_y(np.array([st.sig.values[sid]]))[0])
    wrow = np.where(valid, 1.0 / sigy ** 2, 0.0)
    base = np.where(valid, Y, np.nan)
    vidx = np.where(valid)[0]
    Ys = np.full((200, len(t)), np.nan)
    for i in range(200):
        Ys[i, vidx] = rng.permutation(base[vidx])
    Ws = np.tile(wrow, (200, 1))
    SRs, _, _, _, _ = B.batch_coarse2(Ys, Ws, t, freqs)
    p = float((1 + int((SRs >= float(rec.SR2)).sum())) / 201.0)
    scr_rows.append(dict(det=det, sid=sid, SR2_real=float(rec.SR2), p_emp=p, F1=bool(p <= 0.01),
                         scr_max=float(SRs.max()), scr_med=float(np.median(SRs))))
    print("F1", det, sid, scr_rows[-1], flush=True)
scr = pd.DataFrame(scr_rows)
scr.to_csv(os.path.join(W, "scramble_results.csv"), index=False)

# ---- C1 global control
ctrl = dict(searched=0, SRge20=0, E1=0, E1236=0, Epreaper=0, Epass=0)
for di, det in enumerate(DETS):
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); t = mjd.astype(float)
    freqs, df, T = B.freq_grid(t)
    rmm = load_r(det, 1)
    sidx = np.where(st.searched.values)[0]
    k = int(np.ceil(len(sidx) / 112.0))
    rows = sidx[::k][:112]
    ctrl["searched"] += len(rows)
    Yall = np.full((len(rows), len(t)), np.nan); Wall = np.zeros_like(Yall)
    sigy = sigma_y(st.sig.values.astype(float))
    for j, sid in enumerate(rows):
        Y = to_mag(np.asarray(rmm[sid], dtype=np.float64))
        valid = good & np.isfinite(Y)
        vidx = np.where(valid)[0]
        Yall[j, vidx] = rng.permutation(Y[vidx])
        Wall[j, valid] = 1.0 / sigy[sid] ** 2
    res = B.process_rows(Yall, Wall, t, freqs, df)
    trig = res["SR2"] >= 20
    ctrl["SRge20"] += int(trig.sum()); ctrl["E1"] += int(res["E1"].sum())
    gate1236 = res["E1"] & res["E2"] & res["E3"] & res["E6"]
    ctrl["E1236"] += int(gate1236.sum())
    npre = 0; npass = 0
    for j in np.where(gate1236)[0]:
        ok4, _ = B.split_gate(t, Yall[j], Wall[j], float(res["f_best"][j]), float(res["q"][j]), float(res["startbin"][j]) / B.NB)
        if ok4:
            npre += 1
            oka, _e = aperture_gate_row(det, int(rows[j]), float(res["f_best"][j]), float(res["q"][j]), float(res["startbin"][j]))
            # NOTE aperture gate uses the REAL aperture series of the control
            # host (the scramble is in PSF magnitudes only) — a stated
            # simplification: control Epass is an upper bound on the
            # aperture-confirmed rate.
            npass += int(oka)
    ctrl["Epreaper"] += npre; ctrl["Epass"] += npass
    print("control", det, dict(ctrl), flush=True)
json.dump(ctrl, open(os.path.join(W, "control_counts.json"), "w"), indent=1)
counts = json.load(open(os.path.join(W, "counts_bls.json"))) if os.path.exists(os.path.join(W, "counts_bls.json")) else {}
real = dict(searched=int(sum(c["searched"] for c in counts.values())),
            Epass=int(fin.Epass.sum()) if len(fin) else 0)
real["Epass_rate"] = real["Epass"] / max(real["searched"], 1)
ctrl["Epass_rate"] = ctrl["Epass"] / max(ctrl["searched"], 1)
S1 = bool(real["Epass_rate"] > ctrl["Epass_rate"])
json.dump(dict(real=real, control=ctrl, S1=S1), open(os.path.join(W, "s1.json"), "w"), indent=1)
print("S1", S1, real, ctrl, flush=True)
print("DONE02")
