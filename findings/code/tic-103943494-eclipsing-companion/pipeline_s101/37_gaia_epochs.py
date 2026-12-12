"""Step 37: Gaia DR4 epoch photometry (ESA archive data server, RETRIEVAL_TYPE=EPOCH_PHOTOMETRY, file gaia_ep/ep_<source_id>.bin)
folded on the TESS ephemeris (cand/timing_<tic>.json). Gaia times are TCB days since 2010-01-01 (JD 2455197.5), converted to
BTJD. Model: the trapezoid of deep/deep.csv (depth, T14, flat fraction). One scale s is fitted: flux/median = 1 - s * m(t)
(s = 1: the full TESS depth seen by Gaia). Error from the robust scatter; null distribution of s from 400 random ephemeris shifts.
Usage: 37_gaia_epochs.py <tic> <source_id> out.json"""
import sys, os, csv, json, numpy as np
tic, sid = sys.argv[1], sys.argv[2]; E = json.load(open("cand/timing_%s.json" % tic))["ephemeris"]; D = {r["tic"]: r for r in csv.DictReader(open("deep/deep.csv"))}[tic]
P, T0, eP, eT0 = E["P"], E["T0"], E["P_err"], E["T0_err"]; T14, ff, dep = float(D["trap_T14_d"]), float(D["trap_flat_fraction"]), float(D["depth"])
def m(dt):
    a = np.abs(dt); fl = 0.5 * T14 * ff; ed = 0.5 * T14
    return dep * np.clip((ed - a) / max(ed - fl, 1e-4), 0, 1)
def btjd(x):
    jd = np.asarray(x, float) + 2455197.5; return jd - 1.550519768e-8 * (jd - 2443144.5003725) - 2457000.0
fn = "gaia_ep/ep_%s.bin" % sid; out = dict(tic=int(tic), source_id=sid, file=fn, bands={})
rows = list(csv.DictReader(open(fn))) if os.path.exists(fn) and os.path.getsize(fn) > 0 else []
out["n_rows"] = len(rows); rng = np.random.default_rng(7)
for b in ("g", "bp", "rp"):
    ok = [r for r in rows if r.get(b + "_flux") not in (None, "", "NaN", "nan") and r.get(b + "_obs_time") not in (None, "", "NaN", "nan")]
    if len(ok) < 8: out["bands"][b] = dict(n=len(ok)); continue
    t = btjd([float(r[b + "_obs_time"]) for r in ok]); f = np.array([float(r[b + "_flux"]) for r in ok])
    n = np.round((t - T0) / P); dt = t - T0 - n * P; et = np.hypot(eT0, n * eP); mm = m(dt)
    oot = np.abs(dt) > 0.5 * T14 + 3 * et + 0.02; y = f / np.median(f[oot]) - 1; sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot]))); good = np.abs(y) < 0.3
    def scale(q):
        w = good & (q > 0)
        return (np.nan, np.nan) if w.sum() == 0 else (float(-(y[w] * q[w]).sum() / (q[w] ** 2).sum()), float(sig / np.sqrt((q[w] ** 2).sum())))
    s, es = scale(mm); null = []
    for _ in range(400):
        sh = rng.uniform(0.05, 0.95) * P; d2 = (t - T0 - sh + 0.5 * P) % P - 0.5 * P; v = scale(m(d2))[0]
        if v == v: null.append(v)
    null = np.array(null); inn = np.where(mm > 0)[0]
    out["bands"][b] = dict(n=len(ok), robust_scatter_ppt=round(1e3 * sig, 2), n_in_transit=int(len(inn)), scale=None if s != s else round(s, 2), scale_err=None if es != es else round(es, 2),
        null_frac_ge=None if (s != s or len(null) < 20) else round(float(np.mean(null >= s)), 3), ephem_err_at_gaia_h=round(24 * float(np.median(et)), 2),
        in_transit=[dict(btjd=round(float(t[i]), 4), dt_h=round(24 * float(dt[i]), 2), model_ppt=round(1e3 * float(mm[i]), 2), obs_dip_ppt=round(-1e3 * float(y[i]), 2)) for i in inn])
print(json.dumps(out)); json.dump(out, open(sys.argv[3], "w"), indent=1)
