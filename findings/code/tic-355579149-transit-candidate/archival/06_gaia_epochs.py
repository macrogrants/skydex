"""D11 step 6: Gaia DR4 epoch photometry (ESA archive data server, RETRIEVAL_TYPE=EPOCH_PHOTOMETRY, files gaia/ep_<tag>.csv
fetched with g5.py) of the target and, separately, of its resolved neighbour, folded on the TESS ephemeris.
Gaia times are barycentric TCB days since 2010-01-01 (JD 2455197.5); they are converted to BJD_TDB.
For every field-of-view transit the TESS transit model (best fit of 02_fit.py) gives the expected fractional dip m(t) in the
combined TESS light. A single scale s is fitted to each Gaia light curve: flux/median = 1 - s * m(t).
  target:    s ~ 1/(1 - neighbour's share of the TESS light) if the dip is on the target, s = 0 if it is on the neighbour;
  neighbour: s ~ 1/(neighbour's share) if the dip is on the neighbour, s = 0 if it is on the target.
Errors: robust scatter of each light curve; null distribution of s from 400 random phase offsets of the ephemeris.
Usage: 06_gaia_epochs.py <tic>"""
import sys, json, csv, os, numpy as np
sys.path.insert(0, "pylib")
import batman
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); fp = F["density_prior"]; ST = json.load(open(f"stellar_{tic}.json"))
P, eP = fp["P_d"]; T0, eT0 = fp["T0_btjd"]; T14 = fp["T14_h"][0] / 24; rng = np.random.default_rng(6)
pm = batman.TransitParams(); pm.t0 = 0.0; pm.per = P; pm.rp = fp["best"]["k"]; a = 4.2066 * (fp["best"]["rho"] * P ** 2) ** (1 / 3); pm.a = a; pm.inc = float(np.degrees(np.arccos(fp["best"]["b"] / a))); pm.ecc = 0.0; pm.w = 90.0; pm.u = list(C.get("ld", (0.28, 0.35))); pm.limb_dark = "quadratic"
def mdl(dt): return 1.0 - batman.TransitModel(pm, np.asarray(dt, float)).light_curve(pm)
def btjd(tcb_days):
    jd = np.asarray(tcb_days, float) + 2455197.5; return jd - 1.550519768e-8 * (jd - 2443144.5003725) - 2457000.0
out = dict(tic=tic, P=P, T0=T0, T14_h=round(24 * T14, 2), model_mid_depth_ppt=round(1e3 * float(mdl([0.0])[0]), 2), sources={})
tag = {"201816114": "201", "24978854": "249", "154844593": "154", "219329329": "219", "355579149": "355"}[tic]
for who in ("T", "N"):
    fn = f"gaia/ep_{tag}{who}.csv"
    if not os.path.exists(fn): continue
    rows = list(csv.DictReader(open(fn))); o = dict(source_id=rows[0]["source_id"], n_transits=len(rows), bands={})
    for band in ("g", "bp", "rp"):
        ok = [r for r in rows if r[f"{band}_flux"] not in ("", "NaN", "nan") and r[f"{band}_obs_time"] not in ("", "NaN", "nan")]
        if len(ok) < 8: o["bands"][band] = dict(n=len(ok)); continue
        t = btjd([float(r[f"{band}_obs_time"]) for r in ok]); f = np.array([float(r[f"{band}_flux"]) for r in ok]); e = np.array([float(r[f"{band}_flux_error"] or "nan") for r in ok])
        n = np.round((t - T0) / P); dt = t - T0 - n * P; et = np.hypot(eT0, n * eP); m = mdl(dt); oot = np.abs(dt) > 0.5 * T14 + 3 * et + 0.02
        med = np.median(f[oot]); y = f / med - 1; sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot]))); good = np.abs(y) < 0.6          # keep deep dips, drop wild outliers
        def scale(mm):
            w = mm > 0
            if w.sum() == 0: return np.nan, np.nan
            return float(-(y[good & w] * mm[good & w]).sum() / (mm[good & w] ** 2).sum()), float(sig / np.sqrt((mm[good & w] ** 2).sum()))
        s, es = scale(m); null = []
        for _ in range(400):
            sh = rng.uniform(0.05, 0.95) * P; d2 = (t - T0 - sh + 0.5 * P) % P - 0.5 * P; v = scale(mdl(d2))[0]
            if v == v: null.append(v)
        null = np.array(null); inn = np.where(m > 0.25 * m.max() if m.max() > 0 else np.zeros(len(m), bool))[0]; near = np.where((np.abs(dt) < 0.5 * T14 + 2 * et + 0.02) & ~(m > 0.25 * (m.max() if m.max() > 0 else 1)))[0]
        def loc(i):                                    # dip against the same-band points within 1.5 d (removes rotation and long-term trends)
            w = (np.abs(t - t[i]) < 1.5) & oot & good
            return (None, 0) if w.sum() < 2 else (round(-1e3 * float(y[i] - np.median(y[w])), 1), int(w.sum()))
        rec = lambda i: dict(obs_dip_local_ppt=loc(i)[0], n_local=loc(i)[1], btjd=round(float(t[i]), 4), cycle=int(n[i]), dt_h=round(24 * float(dt[i]), 2), ephem_err_h=round(24 * float(et[i]), 2), model_dip_ppt=round(1e3 * float(m[i]), 1), obs_dip_ppt=round(-1e3 * float(y[i]), 1), err_ppt=round(1e3 * float(max(sig, e[i] / med)), 1))
        o["bands"][band] = dict(n=len(ok), btjd_range=[round(float(t.min()), 1), round(float(t.max()), 1)], robust_scatter_ppt=round(1e3 * float(sig), 1), median_formal_err_ppt=round(1e3 * float(np.nanmedian(e / med)), 1), n_in_transit=int(len(inn)), in_transit=[rec(i) for i in inn], near_transit=[rec(i) for i in near][:6],
                                scale=[None if s != s else round(s, 2), None if es != es else round(es, 2)], null_scale_p16_p50_p84=[round(float(x), 2) for x in np.percentile(null, [16, 50, 84])] if len(null) > 20 else None, null_n=int(len(null)), frac_null_abs_ge_obs=(round(float(np.mean(np.abs(null) >= abs(s))), 3) if len(null) > 20 and s == s else None),
                                deepest_points=[rec(i) for i in np.argsort(y)[:3]])
    out["sources"]["target" if who == "T" else "neighbour"] = o
if "tess_dilution_bracket" in ST:
    lo, hi = ST["tess_dilution_bracket"]; out["expected_scale"] = dict(target_if_on_target=[round(1 / (1 - lo), 2), round(1 / (1 - hi), 2)], neighbour_if_on_neighbour=[round(1 / hi, 1), round(1 / lo, 1)])
json.dump(out, open(f"gaia_epochs_{tic}.json", "w"), indent=1)
for k, v in out["sources"].items():
    for b_, d in v["bands"].items(): print(k, b_, d.get("n"), d.get("n_in_transit"), d.get("scale"), d.get("robust_scatter_ppt"), json.dumps(d.get("in_transit"))[:900])
print(out.get("expected_scale"))
