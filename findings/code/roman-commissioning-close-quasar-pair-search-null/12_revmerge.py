"""Reverse search, step 2: per field, merge the single-exposure L4 catalogues of F062, F106, F158, F213 (F158 list,
psf S/N >= 20, matched within 0.15 arcsec), attach Gaia DR3 astrometry (0.3 arcsec after moving Gaia to the Roman
epoch) and the spectroscopic quasar / star labels used to define the colour cut.
Output: work/qsopair/rev/merged.parquet"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
from scipy.spatial import cKDTree
os.chdir(ROOT)
R = WORK + "/rev/"; FL = ["F062", "F106", "F158", "F213"]
fields = sorted({os.path.basename(f)[:3] for f in glob.glob(R + "F??_F158.parquet")})
ch = lambda a: 2 * np.sin(np.radians(a / 3600) / 2)
out = []
for f in fields:
    if not all(os.path.exists(R + "%s_%s.parquet" % (f, x)) for x in FL):
        continue
    T = {x: pd.read_parquet(R + "%s_%s.parquet" % (f, x)) for x in FL}
    t = T["F158"]; t = t[(t.psf_flux / t.psf_flux_err >= 20) & np.isfinite(t.ra_psf)].reset_index(drop=True)
    m = pd.DataFrame(dict(field=f, ra=t.ra_psf.values, dec=t.dec_psf.values, det=t.det.values, x=t.x_psf.values, y=t.y_psf.values, epoch=pd.to_datetime(t.start.iloc[0]).year + pd.to_datetime(t.start.iloc[0]).dayofyear / 365.25))
    u = unit(m.ra.values, m.dec.values)
    for x in FL:
        s = T[x]; s = s[np.isfinite(s.ra_psf)].reset_index(drop=True)
        d, i = cKDTree(unit(s.ra_psf.values, s.dec_psf.values)).query(u)
        ok = d <= ch(0.15)
        for c in ("psf_flux", "psf_flux_err", "aper04_flux", "is_extended", "psf_flags", "image_flags", "sharpness", "fwhm", "nn_distance", "fluxfrac_radius_50"):
            v = s[c].values[i].astype(float); v[~ok] = np.nan; m[c + "_" + x] = v
    # Gaia
    gfn = WORK + "/cat/%s_gaia.csv" % f
    for c in ("G", "pmsig", "plxsig", "gaia_qso", "gaia_id"):
        m[c] = np.nan
    if os.path.exists(gfn) and os.path.getsize(gfn) > 5:
        g = pd.read_csv(gfn)
        dt = m.epoch.iloc[0] - 2016.0
        gra = g.RA_ICRS + (g.pmRA.fillna(0) * dt / 3.6e6) / np.cos(np.radians(g.DE_ICRS)); gde = g.DE_ICRS + g.pmDE.fillna(0) * dt / 3.6e6
        d, i = cKDTree(unit(gra.values, gde.values)).query(u); ok = d <= ch(0.3)
        pms = np.hypot(g.pmRA / g.e_pmRA, g.pmDE / g.e_pmDE).values; pls = (g.Plx / g.e_Plx).values
        m.loc[ok, "G"] = g.Gmag.values[i[ok]]; m.loc[ok, "pmsig"] = pms[i[ok]]; m.loc[ok, "plxsig"] = pls[i[ok]]; m.loc[ok, "gaia_qso"] = g.QSO.values[i[ok]]
        m["gaia_id"] = np.where(ok, g.Source.values[i].astype(str), "")
    # spectroscopic labels
    m["zq"] = np.nan; m["speclab"] = ""
    for cat, zc, sel_ in (("dr16q", "z", None), ("desi", "z", "QSO")):
        fn = WORK + "/cat/%s_%s.csv" % (f, cat)
        if not os.path.exists(fn) or os.path.getsize(fn) < 5: continue
        q = pd.read_csv(fn)
        if cat == "desi":
            q = q[(q.ZWARN == 0)]
            for typ in ("QSO", "STAR", "GALAXY"):
                qq = q[q.OType == typ]
                if not len(qq): continue
                d, i = cKDTree(unit(qq._RAJ2000.values, qq._DEJ2000.values)).query(u); ok = d <= ch(0.5)
                m.loc[ok & (m.speclab == ""), "speclab"] = "desi_" + typ
                if typ == "QSO": m.loc[ok, "zq"] = qq.z.values[i[ok]]
        else:
            if not len(q): continue
            d, i = cKDTree(unit(q._RAJ2000.values, q._DEJ2000.values)).query(u); ok = d <= ch(0.5)
            m.loc[ok, "speclab"] = "dr16q"; m.loc[ok, "zq"] = q.z.values[i[ok]]
    out.append(m); print(f, len(m), "gaia", int(m.G.notna().sum()), m.speclab.value_counts().to_dict(), flush=True)
M = pd.concat(out, ignore_index=True)
for x in FL:
    M["m_" + x] = 31.4 - 2.5 * np.log10(M["psf_flux_" + x].clip(lower=1e-3)); M["sn_" + x] = M["psf_flux_" + x] / M["psf_flux_err_" + x]
M.to_parquet(R + "merged.parquet"); print(len(M))
