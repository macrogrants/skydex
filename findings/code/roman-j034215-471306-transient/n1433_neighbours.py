"""Catalogue neighbourhood of G1089_T01: per-exposure L4 catalogue rows saved by cls_lightcurve.py (near/, within ~6 arcsec), merged over
exposures per filter and epoch (0.15 arcsec).  Reports sources within 1, 3 and 6 arcsec at each epoch, the shape of the candidate's own
rows against the other compact rows of the same exposures, and the nearest neighbours.   usage: n1433_neighbours.py (no network)"""
import glob, os, numpy as np, pandas as pd
RA, DEC = 55.566163, -47.218395; rows = []
for run in ("n1433t1", "g1089_t01"):
    for p in glob.glob("work/transients2/cls/%s/near/G1089_T01/*.parquet" % run):
        n = os.path.basename(p)[:-8]; d = pd.read_parquet(p); d["name"] = n; d["filt"] = n.split("_")[-1]; d["ep"] = 1 if n[:12] < "r01089050" else 2; rows.append(d)
d = pd.concat(rows).drop_duplicates(["name", "ra_psf", "dec_psf"]); d["dE"] = (d.ra_psf - RA) * np.cos(np.radians(DEC)) * 3600; d["dN"] = (d.dec_psf - DEC) * 3600; d["r"] = np.hypot(d.dE, d.dN)
d["mag"] = 31.4 - 2.5 * np.log10(d.psf_flux.clip(lower=1)); L = []; P = lambda s: (L.append(s), print(s))
P("exposures with a saved neighbourhood: %d (epoch 1: %d, epoch 2: %d)" % (d.name.nunique(), d[d.ep == 1].name.nunique(), d[d.ep == 2].name.nunique()))
for ep in (1, 2):
    g = d[d.ep == ep]; P("epoch %d: catalogue rows within 0.3 arcsec: %d ; within 1 arcsec: %d ; rows per exposure within 3 arcsec: median %.0f ; within 6 arcsec: median %.0f" % (ep, (g.r < 0.3).sum(), (g.r < 1).sum(), g[g.r < 3].groupby("name").size().reindex(g.name.unique(), fill_value=0).median(), g[g.r < 6].groupby("name").size().reindex(g.name.unique(), fill_value=0).median()))
own = d[(d.ep == 2) & (d.r < 0.15)]; oth = d[(d.r > 0.5) & (d.psf_flux / d.psf_flux_err > 8)]
P("candidate's own rows (epoch 2): %d ; fwhm median %.2f (range %.2f-%.2f) arcsec, sharpness median %.2f, is_extended in %d ; kron/psf flux median %.2f" % (len(own), own.fwhm.median(), own.fwhm.min(), own.fwhm.max(), own.sharpness.median(), int(own.is_extended.sum()), (own.kron_flux / own.psf_flux).median()))
for f in ("f062", "f087", "f106", "f129"):
    o = own[own.filt == f]; q = oth[oth.filt == f]
    if len(o): P("  %s: candidate fwhm %.2f sharp %.2f (n=%d) ; other rows of the same exposures with S/N>8 within 6 arcsec: fwhm median %.2f, sharp median %.2f (n=%d)" % (f, o.fwhm.median(), o.sharpness.median(), len(o), q.fwhm.median(), q.sharpness.median(), len(q)))
# neighbours: merge f158 rows of epoch 1
g = d[(d.filt == "f158")].copy(); g["k"] = (g.dE / 0.2).round().astype(int).astype(str) + "_" + (g.dN / 0.2).round().astype(int).astype(str)
m = g.groupby("k").agg(dE=("dE", "median"), dN=("dN", "median"), r=("r", "median"), n=("r", "size"), mag=("mag", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median")).query("n >= 3 and r < 6").sort_values("r")
P("F158 catalogue sources within 6 arcsec seen in >= 3 exposures (either epoch): %d ; within 3 arcsec: %d ; F158 PSF mag range %.1f-%.1f" % (len(m), (m.r < 3).sum(), m.mag.min(), m.mag.max()))
P(m.head(12).round(2).to_string())
open("work/transients2/n1433t1/neighbours.txt", "w").write("\n".join(L) + "\n")
