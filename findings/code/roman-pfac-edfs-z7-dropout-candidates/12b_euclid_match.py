"""Euclid Q1 optical veto for the stage-A list of program 1062 (amendment 5 of the rules file).
Each stage-A source is matched to the nearest Euclid MER source within 0.3 arcsec (after removing the median Roman-Euclid offset measured
on all matches).  A source with a Euclid counterpart whose VIS flux has S/N >= 3 (PSF-fit flux or the 1-FWHM aperture flux, whichever is
larger) is detected in the optical (I_E, 0.53-0.92 micron) and is removed: no z >= 6.6 object has flux there.  Sources with a counterpart
and no VIS flux, and sources with no counterpart, are kept for the pixel photometry.
usage: 12b_euclid_match.py <stage-A csv> <out csv>   (out = kept rows, with the Euclid columns; a summary line is printed and logged)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
A = pd.read_csv(sys.argv[1], dtype={"prog": str})
E = pd.concat([pd.read_parquet(f) for f in glob.glob("work/highz/ext/euclid/*.parquet")], ignore_index=True).drop_duplicates("object_id")
d0 = np.radians(A.dec.median()); cd = np.cos(d0)
t = cKDTree(np.c_[E.ra * cd, E.dec]); d, i = t.query(np.c_[A.ra * cd, A.dec]); d *= 3600
k = d < 0.5; dra = np.median((A.ra.values[k] - E.ra.values[i[k]]) * cd) * 3600; ddec = np.median(A.dec.values[k] - E.dec.values[i[k]]) * 3600
d, i = t.query(np.c_[(A.ra - dra / 3600 / cd) * cd, A.dec - ddec / 3600]); d *= 3600; m = d < 0.3
e = E.iloc[i].reset_index(drop=True)
with np.errstate(invalid="ignore", divide="ignore"):
    sn = np.fmax(e.flux_vis_psf / e.fluxerr_vis_psf, e.flux_vis_1fwhm_aper / e.fluxerr_vis_1fwhm_aper).to_numpy()
A["eu_sep"] = np.where(m, d, np.nan); A["eu_id"] = np.where(m, e.object_id, 0); A["eu_vis_sn"] = np.where(m, sn, np.nan)
for b in ("vis_psf", "y_templfit", "j_templfit", "h_templfit"):
    A["eu_f_" + b] = np.where(m, e["flux_" + b] * 1000, np.nan); A["eu_e_" + b] = np.where(m, e["fluxerr_" + b] * 1000, np.nan)      # nJy
kill = m & (A.eu_vis_sn >= 3); K = A[~kill]; K.to_csv(sys.argv[2], index=False)
msg = "%s: stage A %d | Euclid sources %d | median offset Roman-Euclid %.3f, %.3f arcsec (dRA cos dec, dDec; %d pairs) | matched within 0.3 arcsec %d | VIS S/N >= 3 (removed) %d | matched without VIS flux %d | unmatched %d | kept %d %s" % (
    sys.argv[1], len(A), len(E), dra, ddec, k.sum(), m.sum(), kill.sum(), (m & ~kill).sum(), (~m).sum(), len(K), K["drop"].value_counts().to_dict())
print(msg); open("work/highz/sel/euclid_veto_log.txt", "a").write(msg + "\n")
