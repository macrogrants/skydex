# Why was a published companion not returned? For every in-footprint truth entry: is it in the CatWISE download, and
# which pre-set cut does it fail. usage: 06b_recall_reasons.py <recall.csv> <truth.csv> <prim.fits> <cone_dir> <out.csv>
import sys, glob, numpy as np
from astropy.table import Table, vstack
rec = Table.read(sys.argv[1]); truth = Table.read(sys.argv[2]); prim = Table.read(sys.argv[3])
cw = vstack([Table.read(f) for f in sorted(glob.glob(sys.argv[4] + "/chunk_*.fits"))], metadata_conflicts="silent")
P = {int(p): r for p, r in zip(prim["pid"], prim)}; tr = {str(n): r for n, r in zip(truth["name"], truth)}
out = []
for r in rec:
    if str(r["cone_downloaded"]) != "True": continue
    why = "recovered" if str(r["recovered"]) == "True" else ""
    t = tr[str(r["name"])]; p = P[int(r["pid"])]; mu = float(np.hypot(p["pmra"], p["pmdec"])); tol = 4 + mu * 1e-3 * 17
    c = cw[np.array(cw["pid"]) == int(r["pid"])]
    d = np.hypot((np.array(c["ra"]) - t["ra"]) * np.cos(np.radians(t["dec"])), np.array(c["dec"]) - t["dec"]) * 3600 if len(c) else np.array([99.])
    row = dict(ref=str(r["ref"]), name=str(r["name"]), spt=str(r["spt"]), mu_prim=round(mu, 1), plx=round(float(p["plx"]), 2), recovered=str(r["recovered"]) == "True")
    if d.min() > tol:
        why = why or "not in CatWISE download (no source with sigpm < 60 mas/yr at the position)"
    else:
        x = c[int(np.argmin(d))]; f = lambda k: float(np.ma.filled(x[k], np.nan))
        w1, w2 = f("w1mpro_pm"), f("w2mpro_pm"); MW2 = w2 + 5 * np.log10(p["plx"] / 100); col = w1 - w2
        sig = np.hypot(1.5 * (f("sigpmra") + f("sigpmdec")) / 2 * 1000, 20.0)
        row.update(w2=w2, w1w2=round(col, 2), M_W2=round(MW2, 2), sigma_pm=round(sig, 1))
        if not why:
            fails = []
            w1det = f("w1snr_pm") >= 3
            ph = ((col >= 0.17) and ((col < 0.8 and 9.6 <= MW2 <= 12.8) or (col >= 0.8 and 11.5 <= MW2 <= 15.5))) if w1det else (11.5 <= MW2 <= 15.5)
            if not ph: fails.append("WISE colour/absolute-magnitude window (M_W2 < 9.6 means earlier than about M9)" if MW2 < 9.6 else "WISE colour/absolute-magnitude window")
            if sig > mu / 4: fails.append("CatWISE motion error too large for a 4-sigma test")
            if f("w2snr_pm") < 5 or str(x["ab_flags"]).strip() != "00": fails.append("W2 S/N or artefact flag")
            cc = "" if x["cc_flags"] is np.ma.masked else str(x["cc_flags"]).strip()
            cc = "" if cc in ("--", "nan") else cc
            if len(cc) >= 2 and cc[:2] != "00": fails.append("contamination flag")
            if d.min() < 99 and r["sep_pub"] < 6: fails.append("closer than 6 arcsec")
            why = "; ".join(fails) or "proper-motion difference outside tolerance"
    row["reason"] = why; out.append(row)
keys = ["ref", "name", "spt", "mu_prim", "plx", "recovered", "w2", "w1w2", "M_W2", "sigma_pm", "reason"]
for o in out:
    for k in keys: o.setdefault(k, np.nan)
T = Table(rows=out, names=keys); T.write(sys.argv[5], overwrite=True)
import collections
print(len(T)); [print(f"{n:3d}  {k}") for k, n in collections.Counter(T["reason"]).most_common()]
