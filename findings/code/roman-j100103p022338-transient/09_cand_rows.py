"""Catalogue-level dossier for candidate positions: per filter and epoch, the catalogue rows near the position (count / covering
exposures, magnitude, S/N, offset, time span) and position drift between filters (moving-object check at catalogue level).
usage: 09_cand_rows.py <field> <cands.csv with id,ra,dec> [radius_arcsec=0.5]  -> prints; writes <cands>_rows.csv next to the input"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
from fields2 import FIELDS
from scipy.spatial import cKDTree
field, cf = sys.argv[1], sys.argv[2]; rad = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
cfg = FIELDS[field]; E, FP = T.load_exposures(cfg["progs"], cfg.get("box")); ra0, dec0 = float(E.cra.mean()), float(E.cdec.mean())
c = pd.read_csv(cf, dtype={"id": str}); cx, cy = T.tan_project(c.ra, c.dec, ra0, dec0); out = []
for filt in sorted(E.filt.unique()):
    d = T.load_filter(E, filt, ra0, dec0); cov = T.coverage_table(cx, cy, E, FP, filt, ra0, dec0, 5.0); tr = cKDTree(np.c_[d.xi.values, d.eta.values])
    for k in range(len(c)):
        r = d.iloc[tr.query_ball_point([cx[k], cy[k]], rad)]; cv = cov[cov.ip == k]
        for ie in sorted(set(cv.ie) | set(r.ie)):
            rr = r[r.ie == ie]; e = E.loc[ie]
            if len(rr) == 0: out.append(dict(id=c.id[k], filt=filt, date=e.date, mjd=e.mjd, exp=e.exp, pixset=e.pixset, n=0)); continue
            j = np.argmin(np.hypot(rr.xi - cx[k], rr.eta - cy[k])); q = rr.iloc[j]
            out.append(dict(id=c.id[k], filt=filt, date=e.date, mjd=e.mjd, exp=e.exp, pixset=e.pixset, n=len(rr), det=int(q.det), x=q.x_psf, y=q.y_psf, dxi=q.xi - cx[k], deta=q.eta - cy[k], sn=q.sn_psf,
                            mag=T.abmag(q.psf_flux), mag4=T.abmag(q.aper04_flux), ext=bool(q.is_extended), sharp=q.sharpness, fwhm=q.fwhm, flags=int(q.image_flags), kron=T.abmag(q.kron_flux)))
ut = lambda m: "%02d:%02d" % (int((m % 1) * 24), int(((m % 1) * 24 % 1) * 60))
o = pd.DataFrame(out); o.to_csv(cf.replace(".csv", "_rows.csv"), index=False); pd.set_option("display.width", 250)
for cid, g in o.groupby("id", sort=False):
    print("==", cid, "RA %.6f Dec %.6f" % (c.ra[c.id == cid].iloc[0], c.dec[c.id == cid].iloc[0]))
    for (dt, f), h in g.groupby(["date", "filt"]):
        k = h[h.n > 0]
        print("   %s %s  rows %d/%d  UT %s-%s" % (dt, f, len(k), len(h), ut(h.mjd.min()), ut(h.mjd.max())) +
              ("" if not len(k) else "  mag %.2f S/N %s  d(xi,eta) %+.3f %+.3f  det %s  x,y %s  sharp %.2f fwhm %.2f ext %d kron %.2f flags %s" % (k.mag.median(), "/".join("%.0f" % v for v in k.sn), k.dxi.median(), k.deta.median(),
               "/".join(str(int(v)) for v in k.det), "/".join("%d,%d" % (a, b) for a, b in zip(k.x, k.y)), k.sharp.median(), k.fwhm.median(), k.ext.sum(), k.kron.median(), "/".join(str(int(v)) for v in k["flags"]))))
