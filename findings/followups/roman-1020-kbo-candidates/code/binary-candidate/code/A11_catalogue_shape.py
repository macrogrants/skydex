"""Independent check of a double source with the pipeline's own source catalogues (the copies made by the mover search, read-only): shape
columns of the catalogue row at the track position in every exposure (fwhm, ellipticity, semimajor, PSF goodness of fit) for the target
and for the other movers of the same stare, each expressed as a percentile among the point-like catalogue sources of the same exposure
and detector with PSF flux within a factor 1.5.  usage: A11_catalogue_shape.py [stare]  -> work/satellite/A11_catalogue_shape.csv, .txt"""
import sys, os, glob, numpy as np, pandas as pd
W = "work/satellite"; stare = sys.argv[1] if len(sys.argv) > 1 else "1020_1024_r156"; T = pd.read_csv(W + "/targets.csv"); K = pd.read_csv(W + "/A8_primary_drift.csv")
T = T[(T.stare == stare) & T.sid.isin(K[K.cls == "moving"].sid)]; rows = []; out = open(W + "/A11_catalogue_shape.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
for (exp, filt), g in T.groupby(["exp", "filt"]):
    f = "%s/%s_%s.parquet" % (g.catdir.iloc[0], exp, filt)
    if not os.path.exists(f): continue
    c = pd.read_parquet(f, columns=["x_psf", "y_psf", "det", "fwhm", "ellipticity", "semimajor", "semiminor", "psf_flux", "psf_flux_err", "psf_gof", "is_extended", "image_flags", "psf_flags", "sharpness", "nn_distance"])
    for r in g.itertuples():
        cd = c[c.det == r.det]; d = np.hypot(cd.x_psf - r.x, cd.y_psf - r.y)
        if not len(d) or d.min() > 2.0: continue
        o = cd.loc[d.idxmin()]; ref = cd[(cd.psf_flux > o.psf_flux / 1.5) & (cd.psf_flux < o.psf_flux * 1.5) & (cd.image_flags == 0) & (cd.psf_flags == 0) & (cd.nn_distance > 1.5) & (~cd.is_extended.astype(bool))]
        if len(ref) < 12: continue
        pct = lambda col: float((ref[col] < o[col]).mean() * 100)
        rows.append(dict(sid=r.sid, exp=exp, filt=filt, det=r.det, sn=o.psf_flux / o.psf_flux_err, fwhm=o.fwhm, ellipticity=o.ellipticity, semimajor=o.semimajor, semiminor=o.semiminor, psf_gof=o.psf_gof, is_extended=bool(o.is_extended), nref=len(ref),
                         fwhm_pct=pct("fwhm"), ell_pct=pct("ellipticity"), semimajor_pct=pct("semimajor"), semiminor_pct=pct("semiminor"), gof_pct=pct("psf_gof"), ref_fwhm_med=ref.fwhm.median(), ref_ell_med=ref.ellipticity.median(), ref_semimajor_med=ref.semimajor.median()))
D = pd.DataFrame(rows); D.to_csv(W + "/A11_catalogue_shape.csv", index=False)
S = D.groupby("sid").agg(n=("sn", "size"), sn=("sn", "median"), fwhm=("fwhm", "median"), ref_fwhm=("ref_fwhm_med", "median"), fwhm_pct=("fwhm_pct", "median"), ell=("ellipticity", "median"), ref_ell=("ref_ell_med", "median"), ell_pct=("ell_pct", "median"),
                         semimajor=("semimajor", "median"), ref_semimajor=("ref_semimajor_med", "median"), semimajor_pct=("semimajor_pct", "median"), semiminor_pct=("semiminor_pct", "median"), gof_pct=("gof_pct", "median"), extended=("is_extended", "mean")).reset_index()
S = S.merge(K[["sid", "rate", "snr_stack"]], on="sid"); say("stare %s: catalogue shape of the movers, median over exposures; *_pct = percentile among point-like catalogue sources of similar flux in the same exposure and detector" % stare)
say(S.sort_values("sn", ascending=False).round(2).to_string(index=False))
