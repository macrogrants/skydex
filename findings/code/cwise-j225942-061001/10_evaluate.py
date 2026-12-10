# Evaluate survivors (and control survivors, identically): near-IR colour vs absolute magnitude on the ultracool
# sequence (F1) and a motion check that uses non-WISE positions (F2).
# usage: 10_evaluate.py <surv.csv> <followup_dir> <ucd_sequence.json> <out.csv>
import sys, json, os, numpy as np
from astropy.table import Table
t = Table.read(sys.argv[1]); fdir = sys.argv[2]; seq = json.load(open(sys.argv[3]))
POSERR = {"2MASS": 0.25, "PS1": 0.08, "VHS": 0.12, "UKIDSS-LAS": 0.12, "UHS": 0.12}; CW_ERR = 0.25
def good(x): return x is not None and np.isfinite(x) and -5 < x < 30
def pick(ents, name):
    """sources inside R = 1.5 + 1.2 x expected shift of the CatWISE position; return the one nearest the co-moving track"""
    c = [e for e in ents if e["d_static"] <= 1.5 + 1.2 * e["shift_expected"]]
    if not c: return None, 0
    return min(c, key=lambda e: e["d_track"]), len(c)
def jmag(name, e):
    if name == "2MASS":
        try:
            j = float(e["Jmag"]); ej = float(e["e_Jmag"]) if e["e_Jmag"].strip() else np.nan
            return (j, ej) if (np.isfinite(ej) and e["Qflg"][0] in "ABCD") else (None, None)
        except Exception: return None, None
    k = {"VHS": "jAperMag3", "UKIDSS-LAS": "j_1AperMag3", "UHS": "jAperMag3"}[name]
    j = e.get(k); ej = e.get(k + "Err")
    return (j, ej) if good(j) and j > 5 else (None, None)
def expected(jw2, w1w2, w1det):
    if w1det and w1w2 >= 0.8 or not w1det:
        if not w1det: return None
        for b in seq["w1w2_T"]:
            if b["lo"] <= w1w2 < b["hi"]: return b, "W1-W2 (T sequence)"
        return None
    if jw2 is None: return None
    for b in seq["jw2_ML"]:
        if b["lo"] <= jw2 < b["hi"]: return b, "J-W2 (M/L sequence)"
    return None
rows = []
for r in t:
    name = str(r["source_name"]); fn = f"{fdir}/{name}.json"
    out = dict(source_name=name, pid=int(r["pid"]), cone_pid=int(r["cone_pid"]), weight=float(r["weight"]))
    if not os.path.exists(fn): out["status"] = "no follow-up file"; rows.append(out); continue
    rec = json.load(open(fn)); t0 = rec["epoch_cw"]; ra0, dec0 = rec["ra"], rec["dec"]; cd = np.cos(np.radians(dec0))
    mura, mude = float(r["pmra_prim"]), float(r["pmdec_prim"]); mu = np.hypot(mura, mude)
    out["failed_lookups"] = ",".join(rec["failed"])
    J = None; eps = []
    for cname in ("VHS", "UKIDSS-LAS", "UHS", "2MASS", "PS1"):
        ents = rec["cats"].get(cname, [])
        if cname == "PS1": ents = [e for e in ents if e.get("nDetections", 0) >= 3]
        e, n = pick(ents, cname)
        out[f"n_{cname}"] = n
        if e is None: continue
        out[f"{cname}_dtrack"] = round(e["d_track"], 2); out[f"{cname}_dstatic"] = round(e["d_static"], 2); out[f"{cname}_epoch"] = round(e["epoch"], 2)
        eps.append((cname, e["epoch"], (e["ra"] - ra0) * cd * 3600, (e["dec"] - dec0) * 3600, POSERR[cname]))
        if cname != "PS1" and J is None:
            j, ej = jmag(cname, e)
            if j is not None: J = (j, ej, cname)
        if cname == "PS1":
            for b in "izy":
                v = e.get(f"{b}MeanPSFMag", -999); out[f"ps1_{b}"] = v if v > 0 else np.nan
        if cname in ("VHS", "UKIDSS-LAS", "UHS"):
            out[f"{cname}_class"] = e.get("mergedClass", np.nan)
            kk = e.get("ksAperMag3", e.get("kAperMag3", np.nan)); out["K"] = kk if good(kk) and kk > 5 else out.get("K", np.nan)
        if cname == "2MASS":
            try: out["K"] = out.get("K", float(e["Kmag"]) if e["Qflg"][2] in "ABCD" else np.nan)
            except Exception: pass
    w1, w2 = float(r["w1"]), float(r["w2"]); w1det = float(r["w1snr"]) >= 3 and np.isfinite(w1); w1w2 = w1 - w2
    MW2 = float(r["M_W2"]); out.update(w1=w1, w2=w2, w1w2=round(w1w2, 3), M_W2=round(MW2, 2), plx=float(r["plx"]), sep_arcsec=float(r["sep_arcsec"]), sep_au=float(r["sep_au"]), mu_prim=mu)
    jw2 = None
    if J: out.update(J=J[0], eJ=J[1], J_src=J[2], JW2=round(J[0] - w2, 3), M_J=round(J[0] + 5 * np.log10(float(r["plx"]) / 100), 2)); jw2 = J[0] - w2
    ex = expected(jw2, w1w2, w1det)
    if ex:
        b, how = ex
        out.update(seq_used=how, M_W2_expected=round(b["M_W2_med"], 2), M_W2_lo=round(b["M_W2_p16"] - 0.5, 2), M_W2_hi=round(b["M_W2_p84"] + 0.5, 2), sptnum_est=b["sptnum_med"])
        out["F1_colour_mag"] = bool(b["M_W2_p16"] - 0.5 <= MW2 <= b["M_W2_p84"] + 0.5)
    else:
        out["F1_colour_mag"] = False; out["seq_used"] = "none (no usable colour, or colour off the M6+ sequence)"
    # motion fit: offsets (arcsec) from the CatWISE position vs time; CatWISE point at (t0, 0, 0)
    def fit(points):
        tt = np.array([p[1] for p in points]); x = np.array([p[2] for p in points]); y = np.array([p[3] for p in points]); s = np.array([p[4] for p in points])
        w = 1 / s ** 2; tm = np.sum(w * tt) / np.sum(w); den = np.sum(w * (tt - tm) ** 2)
        if den <= 0: return None
        px = np.sum(w * (tt - tm) * x) / den * 1000; py = np.sum(w * (tt - tm) * y) / den * 1000; e = 1000 / np.sqrt(den)
        return px, py, e, tt.max() - tt.min()
    allp = [("CatWISE", t0, 0.0, 0.0, CW_ERR)] + eps
    non = [p for p in eps]
    out["n_nonwise_epochs"] = len(non)
    f = fit(allp) if len(non) >= 1 else None
    out["F2_motion"] = False
    if f and f[3] >= 3.0:
        px, py, e, span = f; e2 = np.hypot(e, 5.0)
        out.update(pm_fit_ra=round(px, 1), pm_fit_dec=round(py, 1), pm_fit_err=round(e, 1), fit_span_yr=round(span, 1), pm_prim_ra=mura, pm_prim_dec=mude)
        agree = abs(px - mura) <= 2.5 * e2 and abs(py - mude) <= 2.5 * e2
        moving = np.hypot(px, py) >= 3 * e
        out["F2_motion"] = bool(agree and moving); out["F2_agree"] = bool(agree); out["F2_moving_3sig"] = bool(moving)
    fw = fit(non) if len(non) >= 2 else None
    if fw and fw[3] >= 4.0:
        out.update(pm_wisefree_ra=round(fw[0], 1), pm_wisefree_dec=round(fw[1], 1), pm_wisefree_err=round(fw[2], 1), wisefree_span_yr=round(fw[3], 1))
    out["gaia_g"] = float(r["gaia_g"]); out["gaia_plx"] = float(r["gaia_plx"]); out["gaia_pmra"] = float(r["gaia_pmra"]); out["gaia_pmdec"] = float(r["gaia_pmdec"])
    out["status"] = "ok"; out["PASS"] = bool(out["F1_colour_mag"] and out["F2_motion"])
    rows.append(out)
keys = []
for o in rows:
    for k in o:
        if k not in keys: keys.append(k)
for o in rows:
    for k in keys: o.setdefault(k, "" if k in ("seq_used", "J_src", "failed_lookups", "status") else (False if k in ("F1_colour_mag", "F2_motion", "F2_agree", "F2_moving_3sig", "PASS") else np.nan))
T = Table(rows=rows, names=keys); T.write(sys.argv[4], overwrite=True)
ok = T[T["status"] == "ok"]
f1 = np.array([str(x) == "True" for x in ok["F1_colour_mag"]]); f2 = np.array([str(x) == "True" for x in ok["F2_motion"]]); w = np.array(ok["weight"], float)
print(f"evaluated {len(ok)} (weighted {w.sum():.1f}) | F1 colour-magnitude pass {f1.sum()} (w {w[f1].sum():.1f}) | F2 motion pass {f2.sum()} (w {w[f2].sum():.1f}) | both {int((f1 & f2).sum())} (w {w[f1 & f2].sum():.1f})")
