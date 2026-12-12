"""Synthetic AB magnitudes of Koester pure-hydrogen white-dwarf models (surface flux, arbitrary distance) in Roman, Gaia, 2MASS, VISTA, Pan-STARRS and WISE bands,
plus the same for blackbodies. -> work/wd/model_grid.csv (teff, logg, band magnitudes relative to Gaia G in AB), work/wd/filters_meta.csv
Sanity checks printed: Vega-to-AB offsets from the SVO zero points; model G-RP and BP-RP (Vega) along logg 8."""
import sys; sys.path.insert(0, "code/wd")
from wdsyn import *
import pandas as pd, glob
B = list(SVO); rows = []
meta = pd.DataFrame([dict(band=b, svo=SVO[b], **load_filter(b)[2], vega_to_ab=vega_to_ab(b)) for b in B]); meta.to_csv("work/wd/filters_meta.csv", index=False); print(meta.to_string())
for f in sorted(glob.glob("work/wd/svo/koester/*.txt")):
    t, g = os.path.basename(f)[:-4].split("_"); a = np.loadtxt(f); lam, fl = a[:, 0], a[:, 1]
    lam2 = np.r_[lam, np.geomspace(lam[-1] * 1.01, 6e4, 60)]; fl2 = np.r_[fl, fl[-1] * (lam2[len(lam):] / lam[-1]) ** -4]     # Rayleigh-Jeans extension beyond 3 micron (for WISE only)
    r = dict(teff=float(t), logg=float(g), kind="DA")
    for b in B: r[b] = abmag_from_fnu(synth_fnu(lam2, fl2, b))
    r["fbol"] = float(np.trapezoid(fl2, lam2)); r["fbol_over_sigT4"] = r["fbol"] / (5.670374e-5 * float(t) ** 4)     # integral of the tabulated flux; its ratio to sigma T^4 fixes the flux convention
    rows.append(r)
lam = np.geomspace(900, 6e4, 6000)
for t in np.r_[np.arange(3000, 10000, 250), np.arange(10000, 20000, 1000), np.arange(20000, 100001, 5000)]:
    r = dict(teff=float(t), logg=0.0, kind="BB"); fl = np.pi * planck_flam(lam, t)
    for b in B: r[b] = abmag_from_fnu(synth_fnu(lam, fl, b))
    r["fbol"] = 5.670374e-5 * float(t) ** 4; r["fbol_over_sigT4"] = float(np.trapezoid(fl, lam)) / r["fbol"]
    rows.append(r)
g = pd.DataFrame(rows).sort_values(["kind", "logg", "teff"]); g.to_csv("work/wd/model_grid.csv", index=False)
print("integral of tabulated model flux / sigma T^4: median %.4f, min %.4f, max %.4f (DA); blackbody check %.4f" % (g[g.kind == "DA"].fbol_over_sigT4.median(), g[g.kind == "DA"].fbol_over_sigT4.min(), g[g.kind == "DA"].fbol_over_sigT4.max(), g[g.kind == "BB"].fbol_over_sigT4.median()))
print("models", (g.kind == "DA").sum(), "blackbodies", (g.kind == "BB").sum())
v = {b: vega_to_ab(b) for b in ("G", "BP", "RP", "J2", "H2", "K2")}
s = g[(g.kind == "DA") & (g.logg == 8.0)]
for t in (5000, 6000, 8000, 10000, 15000, 20000, 40000):
    r = s[s.teff == t].iloc[0]
    print("DA %6d K logg 8: BP-RP(Vega) %.3f  G-RP(Vega) %.3f  G-J(Vega) %.3f  J-H %.3f  H-Ks %.3f | AB: G-F062 %.3f G-F087 %.3f G-F106 %.3f G-F129 %.3f G-F158 %.3f G-F184 %.3f G-F213 %.3f G-F146 %.3f" % (
        t, (r.BP - v["BP"]) - (r.RP - v["RP"]), (r.G - v["G"]) - (r.RP - v["RP"]), (r.G - v["G"]) - (r.J2 - v["J2"]), (r.J2 - v["J2"]) - (r.H2 - v["H2"]), (r.H2 - v["H2"]) - (r.K2 - v["K2"]),
        r.G - r.F062, r.G - r.F087, r.G - r.F106, r.G - r.F129, r.G - r.F158, r.G - r.F184, r.G - r.F213, r.G - r.F146))
