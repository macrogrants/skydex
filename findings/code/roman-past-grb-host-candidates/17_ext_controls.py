"""Random-position controls restricted to EXTENDED candidates (amendment R2a: candidate hosts must be extended;
compact sources are flagged, not used).  Re-reads the outputs of 12_measure.py; no new measurement.
Per burst: real = smallest P_cc_ext among extended sources (S/N >= 5) within r_search; 500 random positions (same
rules as 12_measure.py: > 12 arcsec from the burst, inside the valid stack area, 60 px from the edge) give the fraction
with an extended candidate of P_cc_ext < 0.05 and the fraction with one at least as small as the real one.
Outputs: work/grb/trackB_summary.csv
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/17_ext_controls.py
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
PIX = 0.055; rows = []
for d in sorted(glob.glob(os.path.join(W, "meas", "*", "summary.json"))):
    od = os.path.dirname(d); s = json.load(open(d)); S = pd.read_csv(os.path.join(od, "sources.csv"))
    st = np.load(os.path.join(od, "stack_%s.npz" % s["ref_filter"]))["data"]; valid = np.isfinite(st); ny, nx = st.shape
    area = s["area_arcmin2"] * 3600.0; S = S[np.isfinite(S.mref)]
    ext = S[S.extended.astype(bool) & (S.snr_det >= 5)]; ms = np.sort(ext.mref.values)
    rerr, rs, px, py = s["r_err_used"], s["r_search"], s["x"], s["y"]

    def best(x, y):
        dd = np.hypot(ext.x - x, ext.y - y) * PIX; n = ext[dd < rs]
        if not len(n): return 1.0, None
        re_ = np.maximum(2 * rerr / 1.5, np.sqrt(dd[n.index] ** 2 + 4 * n.rh_det ** 2)); p = 1 - np.exp(-np.pi * re_ ** 2 * np.searchsorted(ms, n.mref.values, side="right") / area)
        k = int(np.argmin(p.values)); return float(p.values[k]), n.iloc[k]
    preal, src = best(px, py); rng = np.random.default_rng(20261212); pr = []
    while len(pr) < 500:
        x = rng.uniform(60, nx - 60); y = rng.uniform(60, ny - 60)
        if not valid[int(y), int(x)] or np.hypot(x - px, y - py) * PIX < 12: continue
        pr.append(best(x, y)[0])
    pr = np.array(pr)
    rec = dict(grb=s["name"], filters=" ".join(s["filters"]), err90=s["err90_arcsec"], r_search=rs, gaia_tie_n=s["tie"].get("n", 0), gaia_tie_rms_mas=s["tie"].get("rms_mas", np.nan), n_ext=len(ext),
               best_ext_Pcc=preal, frac_random_ext_lt005=float(np.mean(pr < 0.05)), frac_random_ext_le_real=float(np.mean(pr <= preal)) if src is not None else np.nan)
    if src is not None:
        rec.update(label=int(src.label), ra=src.ra, dec=src.dec, offset_as=float(np.hypot(src.x - px, src.y - py) * PIX), rh_as=src.rh_det, mref=src.mref, snr_det=src.snr_det)
        for f in s["filters"]: rec["mag_" + f] = src.get("mag_" + f, np.nan)
    F = pd.read_csv(os.path.join(od, "forced.csv"))
    for r in F.itertuples(): rec["forced_" + r.filt] = ("%.2f" % r.mag) if np.isfinite(r.mag) else (">%.2f" % r.lim3)
    rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(os.path.join(W, "trackB_summary.csv"), index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60)
print(R[["grb", "err90", "gaia_tie_n", "n_ext", "label", "offset_as", "rh_as", "mref", "best_ext_Pcc", "frac_random_ext_lt005", "frac_random_ext_le_real"]].round(3).to_string(index=False))
