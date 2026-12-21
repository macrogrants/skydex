"""Fit supernova templates to the ATLAS and ZTF photometry. Needs numpy, scipy, astropy, iminuit and sncosmo.

sncosmo downloads the templates on first use. Writes optical_fit.json and optical_model.csv.
"""
import csv, json, os, warnings
import numpy as np
import sncosmo
from astropy.table import Table

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
EBV = 0.0622
rows = [r for r in csv.DictReader(open(os.path.join(HERE, "optical_nightly.csv"))) if 59245 < float(r["mjd"]) < 59362]
t = Table(rows=[(float(r["mjd"]), ("ztf" if r["survey"] == "ZTF" else "atlas") + r["band"], float(r["flux_uJy"]),
                 float(np.hypot(float(r["err_uJy"]), 0.05 * abs(float(r["flux_uJy"])))), 23.9, "ab") for r in rows],
          names=["time", "band", "flux", "fluxerr", "zp", "zpsys"])
w = 1 / np.array(t["fluxerr"]) ** 2
out = {"points": len(t), "flux_error_floor": 0.05, "ebv_milky_way": EBV, "core_collapse": {}, "type_ia": {}}


def fit(source, z):
    best = None
    for eb in (0.0, 0.05, 0.1, 0.2):
        m = sncosmo.Model(source=source, effects=[sncosmo.CCM89Dust(), sncosmo.CCM89Dust()], effect_names=["host", "mw"], effect_frames=["rest", "obs"])
        m.set(z=z, mwebv=EBV, hostebv=eb)
        for t0 in np.arange(59278, 59297, 0.5):
            m.set(t0=t0, amplitude=1.0)
            f = np.zeros(len(t))
            for b in np.unique(t["band"]):
                k = t["band"] == b
                f[k] = m.bandflux(str(b), t["time"][k], zp=23.9, zpsys="ab")
            a = (w * f * t["flux"]).sum() / (w * f**2).sum()
            c = (w * (t["flux"] - a * f) ** 2).sum()
            if a > 0 and (best is None or c < best[0]):
                best = (c, eb, t0, a, m)
    c, eb, t0, a, m = best
    m.set(hostebv=eb, t0=t0, amplitude=a)
    return c, eb, t0, m


for s in ("v19-1998bw-corr", "v19-2009bb-corr", "v19-2007gr-corr", "v19-2007ru-corr"):
    for z in (0.05, 0.1, 0.15, 0.2, 0.3):
        c, eb, t0, m = fit(s, z)
        out["core_collapse"][f"{s} z={z}"] = dict(chi2=round(float(c), 1), host_ebv=eb, b_max_mjd=float(t0), explosion_mjd=round(float(t0 - 15.1 * (1 + z)), 1) if "1998bw" in s else None)
        if s.startswith("v19-1998bw") and z == 0.1:
            g = np.arange(59262, 59362, 1.0)
            with open(os.path.join(HERE, "optical_model.csv"), "w", newline="") as f:
                v = csv.writer(f, lineterminator="\n")
                v.writerow(["mjd", "ztfg", "ztfr", "atlasc", "atlaso"])
                cols = [m.bandflux(b, g, zp=23.9, zpsys="ab") for b in ("ztfg", "ztfr", "atlasc", "atlaso")]
                v.writerows([[x] + [f"{q[i]:.2f}" for q in cols] for i, x in enumerate(g)])
for z in (0.05, 0.08, 0.1, 0.12, 0.15, 0.2, 0.3):
    m = sncosmo.Model(source="salt3", effects=[sncosmo.CCM89Dust()], effect_names=["mw"], effect_frames=["obs"])
    m.set(z=z, mwebv=EBV)
    r, g = sncosmo.fit_lc(t, m, ["t0", "x0", "x1", "c"], bounds={"x1": (-3, 3), "c": (-0.3, 0.5), "t0": (59278, 59300)})
    out["type_ia"][f"z={z}"] = dict(chi2=round(float(r.chisq), 1), x1=round(float(g.get("x1")), 2), c=round(float(g.get("c")), 2),
                                     M_B=round(float(g.source_peakabsmag("bessellb", "ab")), 2))
col = {}
for lo, hi in ((59290, 59293), (59309, 59313)):
    f = {b: np.average([float(r["flux_uJy"]) for r in rows if r["survey"] == "ZTF" and r["band"] == b and lo < float(r["mjd"]) < hi],
                       weights=[float(r["err_uJy"]) ** -2 for r in rows if r["survey"] == "ZTF" and r["band"] == b and lo < float(r["mjd"]) < hi]) for b in "gr"}
    col[f"{lo}-{hi}"] = round(float(2.5 * np.log10(f["r"] / f["g"]) - 1.1 * EBV), 2)
out["g_minus_r_dereddened"] = col
json.dump(out, open(os.path.join(HERE, "optical_fit.json"), "w"), indent=1)
print(json.dumps(out))
