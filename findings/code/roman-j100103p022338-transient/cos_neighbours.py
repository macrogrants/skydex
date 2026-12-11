"""Roman catalogue neighbourhood of the COSMOS candidates: per-exposure L4 catalogue rows saved by cls_lightcurve.py (near/, within about
6 arcsec), merged over exposures per filter and epoch (0.2 arcsec cells).  Reports the candidate's own rows (shape against other compact
rows of the same exposures) and every source within 3 arcsec seen in >= 2 exposures of an epoch.
usage: cos_neighbours.py  -> work/transients2/cosmos_t/<id>_neighbours.txt   (no network)"""
import glob, os, numpy as np, pandas as pd
EP = lambda n: {"01": "2026-10-24", "02": "2026-11-12", "03": "2026-12-08"}[n[6:8]]
for cid, (RA, DEC) in {"C1049_T07": (149.940998, 2.395029), "C1049_T08": (150.264663, 2.394148)}.items():
    rows = []; L = []; P = lambda s: (L.append(s), print(s))
    for p in glob.glob("work/transients2/cls/cosmos_t/near/%s/*.parquet" % cid):
        n = os.path.basename(p)[:-8]; d = pd.read_parquet(p); d["name"] = n; d["filt"] = n.split("_")[-1]; d["ep"] = EP(n); rows.append(d)
    d = pd.concat(rows); d["dE"] = (d.ra_psf.fillna(d.ra) - RA) * np.cos(np.radians(DEC)) * 3600; d["dN"] = (d.dec_psf.fillna(d.dec) - DEC) * 3600; d["r"] = np.hypot(d.dE, d.dN); d["sn"] = d.psf_flux / d.psf_flux_err
    d["mag"] = 31.4 - 2.5 * np.log10(d.psf_flux.clip(lower=1)); d["kmag"] = 31.4 - 2.5 * np.log10(d.kron_flux.clip(lower=1)) if "kron_flux" in d.columns else np.nan
    P("%s: exposures with a saved neighbourhood: %s" % (cid, d.groupby(["ep", "filt"]).name.nunique().to_dict()))
    for (ep, f), g in d.groupby(["ep", "filt"]):
        own = g[g.r < 0.15]; P("  %s %s: catalogue rows within 0.15 arcsec: %d of %d exposures; within 0.3: %d; within 1.0: %d%s" % (ep, f, len(own), g.name.nunique(), (g.r < 0.3).sum(), (g.r < 1).sum(),
          "" if not len(own) else " ; own rows: PSF mag %.2f, S/N %s, fwhm %.2f, sharpness %.2f, is_extended in %d, flags %s" % (own.mag.median(), "/".join("%.0f" % x for x in own.sn), own.fwhm.median(), own.sharpness.median(), int(own.is_extended.sum()), "/".join(str(int(x)) for x in own.image_flags))))
        oth = g[(g.r > 0.5) & (g.sn > 8) & (g.fwhm < 0.45)]
        if len(own) and len(oth): P("      other compact rows of the same exposures (S/N > 8, fwhm < 0.45): fwhm median %.2f, sharpness median %.2f (n=%d)" % (oth.fwhm.median(), oth.sharpness.median(), len(oth)))
    for ep in ("2026-10-24", "2026-11-12", "2026-12-08"):
        g = d[(d.ep == ep) & (d.r < 3.2)].copy()
        if not len(g): P("  %s: no catalogue row within 3.2 arcsec" % ep); continue
        g["k"] = (g.dE / 0.25).round().astype(int).astype(str) + "_" + (g.dN / 0.25).round().astype(int).astype(str) + g.filt
        m = g.groupby("k").agg(filt=("filt", "first"), dE=("dE", "median"), dN=("dN", "median"), r=("r", "median"), n=("r", "size"), psf_mag=("mag", "median"), kron_mag=("kmag", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median")).query("n >= 2").sort_values(["r", "filt"])
        P("  %s: sources within 3.2 arcsec seen in >= 2 exposures:" % ep); P("    " + m.round(2).to_string(index=False).replace("\n", "\n    "))
    open("work/transients2/cosmos_t/%s_neighbours.txt" % cid, "w").write("\n".join(L) + "\n")
