"""Catalogue neighbourhood of a program-1020 candidate: per-exposure L4 catalogue rows saved by cls_lightcurve.py (vet4/near/<id>/, within
~6 arcsec), merged over exposures (0.2 arcsec grid).  Reports rows within 0.3 and 1 arcsec at each epoch, the candidate's own rows and
their shape against other compact rows, and every neighbour within 6 arcsec with its offset, per-filter PSF and Kron magnitudes and
extendedness.    usage: c1020_neighbours.py <id>  -> work/transients2/c1020_t/<id>/neighbours.txt, neighbours.csv  (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np, pandas as pd
CID = sys.argv[1]; RA, DEC = {"C1020_T16": (140.951956, 26.979311), "C1020_T14": (140.911679, 26.927392)}[CID]; W = "work/transients2/c1020_t/%s/" % CID; rows = []
for p in glob.glob("work/transients2/cls/vet4/near/%s/*.parquet" % CID):
    n = os.path.basename(p)[:-8]; d = pd.read_parquet(p); d["name"] = n; d["filt"] = n.split("_")[-1]; d["ep"] = 1 if n[:9] == "r01020030" else 2; rows.append(d)
d = pd.concat(rows).drop_duplicates(["name", "ra_psf", "dec_psf"]); ok = np.isfinite(d.ra_psf); d["rr"] = np.where(ok, d.ra_psf, d.ra); d["dd"] = np.where(ok, d.dec_psf, d.dec)
d["dE"] = (d.rr - RA) * np.cos(np.radians(DEC)) * 3600; d["dN"] = (d.dd - DEC) * 3600; d["r"] = np.hypot(d.dE, d.dN); d["sn"] = d.psf_flux / d.psf_flux_err
d["mag"] = 31.4 - 2.5 * np.log10(d.psf_flux.clip(lower=1)); d["kmag"] = 31.4 - 2.5 * np.log10(d.kron_flux.clip(lower=1)); L = []; P = lambda s: (L.append(s), print(s))
P("%s: exposures with a saved neighbourhood: %d (epoch 1: %d, epoch 2: %d); columns %s" % (CID, d.name.nunique(), d[d.ep == 1].name.nunique(), d[d.ep == 2].name.nunique(), [c for c in d.columns if "ext" in c or "fwhm" in c or "sharp" in c]))
for ep in (1, 2):
    g = d[d.ep == ep]; P("epoch %d: catalogue rows within 0.3 arcsec: %d (filters %s); within 1 arcsec: %d; rows per exposure within 6 arcsec: median %.0f" % (ep, (g.r < 0.3).sum(), sorted(g[g.r < 0.3].filt.unique()), (g.r < 1).sum(), g[g.r < 6].groupby("name").size().reindex(g.name.unique(), fill_value=0).median()))
own = d[d.r < 0.2]
if len(own):
    P("rows within 0.2 arcsec:"); P(own.sort_values(["ep", "filt"])[["ep", "filt", "name", "r", "sn", "mag", "kmag", "fwhm", "sharpness", "is_extended", "image_flags"]].round(3).to_string(index=False))
    oth = d[(d.r > 0.5) & (d.sn > 8) & (d.fwhm < 0.45)]; P("other compact rows (fwhm < 0.45, S/N > 8) in the same cutouts: fwhm median %.2f, sharpness median %.2f (n=%d)" % (oth.fwhm.median(), oth.sharpness.median(), len(oth)))
d["k"] = (d.dE / 0.25).round().astype(int).astype(str) + "_" + (d.dN / 0.25).round().astype(int).astype(str)
m = d.groupby("k").agg(dE=("dE", "median"), dN=("dN", "median"), n=("r", "size"), n1=("ep", lambda s: (s == 1).sum()), n2=("ep", lambda s: (s == 2).sum()), ext=("is_extended", "mean"), fwhm=("fwhm", "median"))
m["r"] = np.hypot(m.dE, m.dN); m["pa"] = np.degrees(np.arctan2(m.dE, m.dN)) % 360
for f in ("f062", "f087", "f106", "f129", "f158", "f184", "f213"):
    m["psf_" + f] = d[d.filt == f].groupby("k").mag.median(); m["kron_" + f] = d[d.filt == f].groupby("k").kmag.median()
m = m[(m.n >= 3) & (m.r < 6)].sort_values("r"); m.to_csv(W + "neighbours.csv", float_format="%.3f")
P("catalogue sources within 6 arcsec seen in >= 3 exposures: %d" % len(m)); pd.set_option("display.width", 300)
P(m[["dE", "dN", "r", "pa", "n1", "n2", "ext", "fwhm", "kron_f062", "kron_f087", "kron_f106", "kron_f129", "kron_f158", "kron_f184", "psf_f062", "psf_f158"]].round(2).to_string())
open(W + "neighbours.txt", "w").write("\n".join(L) + "\n")
