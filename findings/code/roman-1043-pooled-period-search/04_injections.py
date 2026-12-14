import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Injections per RULES (300 quiet hosts, 900 injections, full cadence + C3 3x4 cadence).
Outputs injections.csv, counts_inj.json, efficiency tables."""
import sys, json, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

W = "work/muse_1043deepvar"
d = np.load(f"{W}/matrices.npz", allow_pickle=True)
rc, sig, z = d["rc"].astype(float), d["sig"].astype(float), d["z"].astype(float)
sig_star, sids, t, filt, date = d["sig_star"], d["sids"], d["t"], d["filt"].astype(str), d["date"].astype(str)
sig_eff = np.maximum(sig, 0.005)
vs = pd.read_csv(f"{W}/varstats.csv")
quiet = np.where(~((vs.chi2red.values >= 3.0) | (vs.p90p10.values >= 0.10)))[0]
rng = np.random.default_rng(1043)
stride_idx = quiet[np.linspace(0, len(quiet) - 1, 300).astype(int)] if len(quiet) >= 300 else quiet
print("quiet", len(quiet), "hosts", len(stride_idx), flush=True)
PERIODS = [0.11, 0.31, 0.97, 3.1, 9.7, 27.0]; AMPS = [0.02, 0.05, 0.15]

def ls_batch(zz, td, fmin=0.02, fmax=20.0, oversample=5, block=1000):
    n, ne = zz.shape; T = td.max() - td.min(); df = 1.0 / (oversample * T)
    f = np.arange(fmin, fmax, df); arg = 2 * np.pi * np.outer(td - td.mean(), f)
    Cm = np.cos(arg).astype("f4"); Sm = np.sin(arg).astype("f4")
    pf = np.zeros(n); pp = np.zeros(n)
    for s0 in range(0, n, block):
        zb = zz[s0:s0 + block]; w = np.isfinite(zb).astype("f4"); y = np.nan_to_num(zb).astype("f4")
        nv = np.maximum(w.sum(1, keepdims=True), 1); y = (y - y.sum(1, keepdims=True) / nv) * w
        var = np.maximum((y * y).sum(1) / nv[:, 0], 1e-12)
        c = y @ Cm; sn = y @ Sm; cc = w @ (Cm * Cm); ss = w @ (Sm * Sm)
        P = 0.5 * (c * c / np.maximum(cc, 1e-6) + sn * sn / np.maximum(ss, 1e-6)) / var[:, None]
        j = P.argmax(1); pf[s0:s0 + block] = f[j]; pp[s0:s0 + block] = P[np.arange(len(j)), j]
    return pf, pp

def wfit_amp(y, s, td, f0):
    ph = 2 * np.pi * f0 * td
    X = np.column_stack([np.cos(ph), np.sin(ph), np.ones_like(td)])
    ok = np.isfinite(y) & np.isfinite(s); X, y, s = X[ok], y[ok], s[ok]
    w = 1.0 / s**2; XtW = X.T * w
    try: cov = np.linalg.inv(XtW @ X); coef = cov @ (XtW @ y)
    except np.linalg.LinAlgError: return np.nan, np.inf
    a, b = coef[0], coef[1]; amp = float(np.hypot(a, b))
    var = (a*a*cov[0,0] + b*b*cov[1,1] + 2*a*b*cov[0,1]) / max(amp*amp, 1e-18)
    return amp, float(np.sqrt(max(var, 0)))

def classify(prec, pinj):
    if abs(prec - pinj) / pinj <= 0.01: return "exact"
    if abs(abs(1/prec - 1/pinj) - 1.0) <= 0.02: return "alias1d"
    if abs(prec - pinj/2) / (pinj/2) <= 0.01 or abs(prec - 2*pinj) / (2*pinj) <= 0.01: return "harmonic"
    return "other"

# build injected rc and z
inj_rows_meta = []
NINJ = 900  # 300 hosts x 3 rotations, 50 per (period, amplitude) cell
Zinj = np.empty((NINJ, rc.shape[1]), dtype=np.float32)
RCinj = np.empty_like(Zinj)
for k in range(NINJ):
    i = stride_idx[k % len(stride_idx)]
    per = PERIODS[k % len(PERIODS)]; amp = AMPS[(k // len(PERIODS)) % len(AMPS)]
    phase = rng.uniform(0, 2 * np.pi)
    sigl = amp * np.sin(2 * np.pi * t / per + phase)
    rci = rc[i] + sigl
    # sigma_star recomputed on injected rc (same recipe)
    m = np.nanmedian(rci); ss = 1.4826 * np.nanmedian(np.abs(rci - m))
    ss = max(ss, np.nanmedian(sig_eff[i]))
    Zinj[k] = (rci / ss).astype(np.float32); RCinj[k] = rci.astype(np.float32)
    inj_rows_meta.append(dict(host_row=int(i), sid=int(sids[i]), per_inj=per, amp_inj=amp))
meta = pd.DataFrame(inj_rows_meta)
pf, pp = ls_batch(Zinj, t)
meta["freq_rec"] = pf; meta["per_rec"] = 1 / pf; meta["pow"] = pp
amps = []
for k in range(len(meta)):
    a, ea = wfit_amp(RCinj[k].astype(float), sig_eff[int(meta.host_row.iloc[k])], t, pf[k]); amps.append((a, ea))
meta["amp_rec"] = [a for a, e in amps]; meta["eamp_rec"] = [e for a, e in amps]
meta["L1"] = meta["pow"] >= 18.0
meta["L2"] = (meta.amp_rec >= 0.03) & (meta.amp_rec >= 4 * meta.eamp_rec)
meta["cls"] = [classify(pr, pi) for pr, pi in zip(meta.per_rec, meta.per_inj)]
meta["recovered_period"] = meta.L1 & meta.L2 & meta.cls.isin(["exact", "alias1d", "harmonic"])
meta["recovered_any"] = meta.L1 & meta.L2
meta.to_csv(f"{W}/injections_full.csv", index=False)
eff = meta.groupby(["per_inj", "amp_inj"]).agg(n=("sid", "size"), rec_period=("recovered_period", "mean"), rec_any=("recovered_any", "mean"), L1=("L1", "mean")).reset_index()
eff.to_csv(f"{W}/efficiency_full.csv", index=False); print(eff.to_string(), flush=True)

# C3 cadence: per host, first 3 dates with both filters, first 4 pooled points per date
uniq_dates = []
for dt in date:
    if dt not in uniq_dates: uniq_dates.append(dt)
def cadence_cols(i):
    cols = []
    for dt in uniq_dates:
        c = np.where((date == dt) & np.isfinite(Zinj[list(stride_idx).index(i)] if False else rc[i]))[0]
        if len(np.unique(filt[c])) < 2: continue
        c = np.sort(c)[:4]; cols.extend(c.tolist())
        if len(set(date[x] for x in cols)) >= 3: break
    return cols[:12]
# vector is same cadence columns per host (dates are global; missing points are NaN in z)
# global first-3-dates-with-both-filters cadence:
cols3 = []
for dt in uniq_dates:
    c = np.where(date == dt)[0]
    if len(set(filt[c])) < 2: continue
    for f_ in ("f062", "f158"):
        cols3.extend(np.sort(c[filt[c] == f_])[:2].tolist())  # 2 per filter = 4 pooled points per date
    if len(set(date[x] for x in cols3)) >= 3: break
cols3 = np.array(cols3); t3 = t[cols3]
print("C3 cols", len(cols3), cols3, [date[c] for c in cols3], flush=True)
pf3, pp3 = ls_batch(Zinj[:, cols3], t3)
meta["per_rec3"] = 1 / pf3; meta["pow3"] = pp3
amps3 = []
for k in range(len(meta)):
    a, ea = wfit_amp(RCinj[k, cols3].astype(float), sig_eff[int(meta.host_row.iloc[k]), cols3], t3, pf3[k]); amps3.append((a, ea))
meta["amp_rec3"] = [a for a, e in amps3]; meta["eamp_rec3"] = [e for a, e in amps3]
meta["L1_3"] = meta.pow3 >= 18.0; meta["L2_3"] = (meta.amp_rec3 >= 0.03) & (meta.amp_rec3 >= 4 * meta.eamp_rec3)
meta["cls3"] = [classify(pr, pi) for pr, pi in zip(meta.per_rec3, meta.per_inj)]
meta["recovered_period3"] = meta.L1_3 & meta.L2_3 & meta.cls3.isin(["exact", "alias1d", "harmonic"])
meta["recovered_any3"] = meta.L1_3 & meta.L2_3
meta.to_csv(f"{W}/injections_full.csv", index=False)
eff3 = meta.groupby(["per_inj", "amp_inj"]).agg(n=("sid", "size"), rec_period=("recovered_period3", "mean"), rec_any=("recovered_any3", "mean"), L1=("L1_3", "mean")).reset_index()
eff3.to_csv(f"{W}/efficiency_3x4.csv", index=False); print(eff3.to_string(), flush=True)
json.dump(dict(n_hosts=int(len(meta)), cols3=[int(c) for c in cols3], dates3=sorted(set(date[c] for c in cols3)),
               rec_full=float(meta.recovered_period.mean()), rec_any_full=float(meta.recovered_any.mean()),
               rec_3x4=float(meta.recovered_period3.mean()), rec_any_3x4=float(meta.recovered_any3.mean())),
          open(f"{W}/counts_inj.json", "w"), indent=1)
print("done")
