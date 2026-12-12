"""Catalogue neighbourhood and shape of a program-1084 candidate, from the per-exposure L4 catalogue rows saved by cls_lightcurve.py
(work/transients2/cls/p1084_t/near/<id>/, within 12 arcsec), merged over exposures on a 0.25 arcsec grid.
Reports (a) the candidate's own catalogue rows (within 0.2 arcsec) per date and filter with FWHM, sharpness and the extended flag,
against the same quantities for compact rows of similar signal-to-noise in the same exposures; (b) whether any row exists at the
position on the reference dates (before 2026-10-29); (c) every neighbour within 6 arcsec with offset, magnitudes and extendedness.
usage: p1084_neighbours.py <id>  -> work/transients2/p1084_t/<id>/neighbours.txt, neighbours.csv   (no network)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, numpy as np, pandas as pd
CID = sys.argv[1]; RA, DEC = {"P1084_T57": (265.096375, 73.050169), "P1084_T60": (264.882793, 72.960745)}[CID]; W = "work/transients2/p1084_t/%s/" % CID; TAG = "work/transients2/cls/p1084_t/"
F = pd.read_csv(TAG + "forced.csv", low_memory=False); F = F[F.id == CID]; meta = F.set_index("name")[["mjd", "start"]]
rows = []
for p in glob.glob(TAG + "near/%s/*.parquet" % CID):
    n = os.path.basename(p)[:-8]
    if n not in meta.index: continue
    d = pd.read_parquet(p); d["name"] = n; d["filt"] = n.split("_")[-1]; d["mjd"] = float(meta.mjd[n]); d["date"] = str(meta.start[n])[:10]; rows.append(d)
d = pd.concat(rows).drop_duplicates(["name", "ra_psf", "dec_psf"]); ok = np.isfinite(d.ra_psf); d["rr"] = np.where(ok, d.ra_psf, d.ra); d["dd"] = np.where(ok, d.dec_psf, d.dec)
d["dE"] = (d.rr - RA) * np.cos(np.radians(DEC)) * 3600; d["dN"] = (d.dd - DEC) * 3600; d["r"] = np.hypot(d.dE, d.dN); d["sn"] = d.psf_flux / d.psf_flux_err
d["mag"] = 31.4 - 2.5 * np.log10(d.psf_flux.clip(lower=1e-3)); d["kmag"] = 31.4 - 2.5 * np.log10(d.kron_flux.clip(lower=1e-3)); d["ref"] = d.mjd < 61342.0
L = []; P = lambda s: (L.append(s), print(s)); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
P("%s: exposures with a saved neighbourhood: %d (reference dates %d, later dates %d)" % (CID, d.name.nunique(), d[d.ref].name.nunique(), d[~d.ref].name.nunique()))
own = d[d.r < 0.2]
P("catalogue rows within 0.2 arcsec: reference dates %d (in %d exposures); later dates %d (in %d of %d exposures)" % (own.ref.sum(), own[own.ref].name.nunique(), (~own.ref).sum(), own[~own.ref].name.nunique(), d[~d.ref].name.nunique()))
if len(own): P(own.sort_values(["mjd", "filt"])[["date", "filt", "name", "r", "dE", "dN", "sn", "mag", "kmag", "fwhm", "sharpness", "is_extended", "image_flags", "psf_flags"]].round(3).to_string(index=False))
o2 = own[(~own.ref) & (own.sn > 5)]
if len(o2):
    P(""); P("candidate position from its own catalogue rows (S/N > 5, later dates, n = %d): mean offset from the quoted position dE %+.3f dN %+.3f arcsec; rms %.3f, %.3f" % (len(o2), o2.dE.mean(), o2.dN.mean(), o2.dE.std(), o2.dN.std()))
# shape against compact rows of similar S/N in the star lists of the same exposures is not available here (only rows within 12 arcsec are saved);
# compare instead with all non-extended rows within 12 arcsec of S/N 5-40 in the same exposures
cmp_ = d[(d.r > 0.5) & (d.sn > 5) & (d.sn < 40) & (~d.is_extended.astype(bool))]
if len(o2): P("own rows (later dates): median FWHM %.3f, sharpness %.3f, extended flag set in %d of %d; non-extended rows of S/N 5-40 within 12 arcsec in the same exposures (n = %d): median FWHM %.3f (16-84%%: %.3f-%.3f), sharpness %.3f"
              % (o2.fwhm.median(), o2.sharpness.median(), int(o2.is_extended.sum()), len(o2), len(cmp_), cmp_.fwhm.median(), cmp_.fwhm.quantile(0.16), cmp_.fwhm.quantile(0.84), cmp_.sharpness.median()))
# neighbours within 6 arcsec
n6 = d[(d.r < 6) & (d.r >= 0.2)].copy(); n6["k"] = (n6.dE / 0.25).round().astype(int).astype(str) + "_" + (n6.dN / 0.25).round().astype(int).astype(str)
m = n6.groupby("k").agg(dE=("dE", "median"), dN=("dN", "median"), n=("r", "size"), n_ref=("ref", "sum"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"), semimajor=("semimajor", "median"), r50=("fluxfrac_radius_50", "median"), ell=("ellipticity", "median")).reset_index()
m["sep"] = np.hypot(m.dE, m.dN); m["pa_deg"] = np.degrees(np.arctan2(m.dE, m.dN)) % 360
for filt in sorted(n6.filt.unique()):
    q = n6[n6.filt == filt].groupby("k").agg(**{"kron_" + filt: ("kmag", "median"), "psf_" + filt: ("mag", "median")}); m = m.join(q, on="k")
m = m[m.n >= max(3, 0.15 * d.name.nunique())].sort_values("sep"); m["ra"] = RA + m.dE / 3600 / np.cos(np.radians(DEC)); m["dec"] = DEC + m.dN / 3600
m.to_csv(W + "neighbours.csv", index=False, float_format="%.4f")
P(""); P("merged neighbours within 6 arcsec seen in at least %d exposures (offsets in arcsec from the candidate; ext = fraction of rows flagged extended; fwhm, semimajor and r50 in arcsec as given by the catalogue; Kron and PSF AB magnitudes):" % max(3, 0.15 * d.name.nunique()))
P(m.drop(columns=["k"]).round(3).to_string(index=False))
open(W + "neighbours.txt", "w").write("\n".join(L) + "\n")
