"""Object sample of a field from the per-exposure L4 catalogues of the reference filter (all dates).
usage: 01_sample.py <field>
Objects = catalogue rows (psf S/N >= 5 or 0.4-arcsec-aperture S/N >= 5, PSF-fit position not within 15 px of the detector edge) linked within 0.15 arcsec
(friends of friends on the PSF-fit position, centroid where the fit failed).  Kept: >= 2 exposures and median 0.4-arcsec aperture AB <= the
field's limit.  Position = median PSF-fit position (tracks the brightness peak); the median centroid is kept as well.
Class label (not a veto):  ext = fraction of rows with is_extended > 0.5 ; star = compact and Gaia-like (label set later from Gaia).
Output: work/tde/<field>/sample.parquet, sample_meta.json"""
import sys, tdelib as L
from tdelib import np, pd, T, json
field = sys.argv[1]; F = L.FIELDS[field]; OUT = L.field_dir(field)
E, FP = L.exposures(field); ra0, dec0 = L.field_centre(E)
e = E[E.filt == F["ref"]]; rows = []
for r in e.itertuples():
    c = L.read_cat(r.prog, r.exp, F["ref"])
    if c is None: continue
    ok = np.isfinite(c.ra_psf.values) & np.isfinite(c.dec_psf.values)
    c["rap"] = np.where(ok, c.ra_psf.values, c.ra.values); c["decp"] = np.where(ok, c.dec_psf.values, c.dec.values)
    sn = np.fmax(c.psf_flux / c.psf_flux_err, c.aper04_flux / c.aper04_flux_err)
    edge = ~((c.x_psf < 15) | (c.x_psf > 4072) | (c.y_psf < 15) | (c.y_psf > 4072))
    c = c[(sn >= 5) & edge & np.isfinite(c.rap)].copy(); c["exp"] = r.exp; c["mjd"] = r.mjd; c["epoch"] = r.epoch; rows.append(c)
d = pd.concat(rows, ignore_index=True)
d["xi"], d["eta"] = T.tan_project(d.rap, d.decp, ra0, dec0); d["xic"], d["etac"] = T.tan_project(d.ra, d.dec, ra0, dec0)
d["obj"] = L.associate(d.xi.values, d.eta.values, 0.15)
g = d.groupby("obj")
S = g.agg(xi=("xi", "median"), eta=("eta", "median"), xic=("xic", "median"), etac=("etac", "median"), n=("exp", "nunique"), nrow=("exp", "size"),
          nep=("epoch", "nunique"), f04=("aper04_flux", "median"), f02=("aper02_flux", "median"), f08=("aper08_flux", "median"), fkron=("kron_flux", "median"),
          fpsf=("psf_flux", "median"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"),
          sharp=("sharpness", "median"), nn=("nn_distance", "median"), area=("segment_area", "median"),
          sxi=("xi", "std"), seta=("eta", "std")).reset_index(drop=True)
S["ra"], S["dec"] = T.tan_deproject(S.xi, S.eta, ra0, dec0); S["rac"], S["decc"] = T.tan_deproject(S.xic, S.etac, ra0, dec0)
S["m04"] = L.abmag(S.f04); S["mkron"] = L.abmag(S.fkron)
ntot = len(S)
S = S[(S.n >= 2) & (S.nrow <= 2 * S.n) & (S.m04 <= F["maglim"])].reset_index(drop=True)
S["conc"] = S.f02 / S.f08                       # light concentration: flux within 0.2 arcsec / within 0.8 arcsec
S["cen_off"] = np.hypot(S.xi - S.xic, S.eta - S.etac)
S.insert(0, "oid", np.arange(len(S)))
S.to_parquet(OUT + "/sample.parquet", index=False)
json.dump(dict(field=field, ra0=ra0, dec0=dec0, ref=F["ref"], maglim=F["maglim"], n_objects_all=int(ntot), n_sample=int(len(S)),
               n_ext=int((S.ext > 0.5).sum()), n_exposures_ref=int(len(e))), open(OUT + "/sample_meta.json", "w"), indent=1)
print(field, "objects linked:", ntot, " sample:", len(S), " extended:", int((S.ext > 0.5).sum()), " compact:", int((S.ext <= 0.5).sum()))
print(S[["m04", "mkron", "fwhm", "conc", "cen_off", "n", "nep"]].describe().T.to_string())
print("by magnitude:", np.histogram(S.m04, bins=np.arange(16, 25.01, 1.0)))
