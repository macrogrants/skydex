"""Rubin alert light curves of the leads, from the ALeRCE broker JSON stored by the transient search (work/transients2/xm/rubin, read-only).
Per UT night and band: weighted mean difference flux (alert detections and forced photometry separately), AB, and a colour table.
Output: work/tde/pilot/rubin/<id>_nightly.csv and a printed summary."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import json, numpy as np, pandas as pd
BAND = {6: "u", 1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}; W = "work/transients2/xm/rubin/"; O = "work/tde/pilot/rubin/"
ab = lambda f: 31.4 - 2.5 * np.log10(f)
for cid, oid, pos in (("H1062_F18", "171145616633626779", (59.083672, -49.217684)), ("C1049_F04", "171202835237044249", (149.882914, 2.379343))):
    lc = json.load(open(W + "%s_%s_lightcurve.json" % (cid, oid))); rows = []
    for src, key in (("alert", "detections"), ("forced", "forced_photometry")):
        t = pd.DataFrame(lc.get(key) or [])
        if not len(t): continue
        t["b"] = t.band.map(BAND); t["night"] = np.floor(t.mjd - 0.2).astype(int); t = t[np.isfinite(t.psfFlux.astype(float)) & (t.psfFluxErr.astype(float) > 0)]
        if src == "alert":
            dE = (t.ra - pos[0]) * np.cos(np.radians(pos[1])) * 3600; dN = (t.dec - pos[1]) * 3600; g = t.psfFlux / t.psfFluxErr > 5
            print("%s diaObject %s: %d alert detections, MJD %.2f - %.2f; mean position minus Roman position (S/N>5, n=%d): east %+.3f, north %+.3f arcsec (rms %.3f, %.3f)" % (cid, oid, len(t), t.mjd.min(), t.mjd.max(), g.sum(), dE[g].mean(), dN[g].mean(), dE[g].std(), dN[g].std()))
        for (n_, b_), q in t.groupby(["night", "b"]):
            f = q.psfFlux.values.astype(float); e = q.psfFluxErr.values.astype(float); w = 1 / e ** 2; m = (f * w).sum() / w.sum(); em = 1 / np.sqrt(w.sum())
            rows.append(dict(id=cid, source=src, night_mjd=n_, mjd=q.mjd.mean(), band=b_, n=len(q), flux_njy=m, err_njy=em, sn=m / em, ab=ab(m) if m > 0 else np.nan, ab_err=1.0857 * em / m if m > 0 else np.nan))
    N = pd.DataFrame(rows).sort_values(["source", "mjd"]); N.to_csv(O + cid + "_nightly.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 200)
    for src in ("alert", "forced"):
        q = N[N.source == src]
        if len(q): print(src); print(q.pivot_table(index="night_mjd", columns="band", values="flux_njy").round(0).to_string())
