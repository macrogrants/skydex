"""Roman-catalogue view of each of the thirteen positions (no network): the pipeline catalogue rows saved by cls_lightcurve.py
within 12 arcsec (near/<id>/ of the screening tags and of p1084_b), merged over exposures on a 0.25 arcsec grid.
(a) the source at the position (rows within 0.25 arcsec) on the reference dates and on the change dates: number of exposures with a
    row, median FWHM, semi-major axis, half-light radius, extended-flag fraction, Kron and PSF AB per filter, against the median FWHM
    and semi-major axis of non-extended rows of S/N > 20 within 12 arcsec in the same exposures (point-source comparison);
(b) every other merged source within 6 arcsec: offset, position angle, extended fraction, semi-major axis, dA = sep / semi-major axis,
    Kron AB per filter.
usage: p1084b_host.py -> work/transients2/p1084_b/<id>/roman_neighbours.csv, roman_self.json; work/transients2/p1084_b/host_roman.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
C = B.cands(); L = []; P = lambda s: (L.append(s), print(s)); pd.set_option("display.width", 250)
def ab(f): return round(float(31.4 - 2.5 * np.log10(f)), 2) if f > 0 else None
for cid in B.IDS:
    ra, dec = C.loc[cid, "ra"], C.loc[cid, "dec"]; sense, rr, cr = B.CFG[cid]; F = B.forced(cid).set_index("name"); rows = []
    for t in B.TAGS:
        for p in glob.glob(B.W + "cls/%s/near/%s/*.parquet" % (t, cid)):
            n = os.path.basename(p)[:-8]
            if n not in F.index: continue
            d = pd.read_parquet(p)
            if not len(d): continue
            d["name"] = n; d["filt"] = n.split("_")[-1]; d["epoch"] = str(F.epoch[n]); rows.append(d)
    if not rows: P("%s: no catalogue rows saved" % cid); continue
    d = pd.concat(rows).drop_duplicates(["name", "ra", "dec"]); ok = np.isfinite(d.ra_psf); d["rr"] = np.where(ok, d.ra_psf, d.ra); d["dd"] = np.where(ok, d.dec_psf, d.dec)
    d["dE"] = (d.rr - ra) * np.cos(np.radians(dec)) * 3600; d["dN"] = (d.dd - dec) * 3600; d["r"] = np.hypot(d.dE, d.dN); d["sn"] = d.psf_flux / d.psf_flux_err
    d["ref"] = B.in_range(d.epoch, rr); d["chg"] = B.in_range(d.epoch, cr); nex = d.name.nunique(); nref = d[d.ref].name.nunique(); nchg = d[d.chg].name.nunique()
    stars = d[(d.r > 0.5) & (d.sn > 20) & (~d.is_extended.astype(bool))]; me = {}
    for lab, m in (("reference", d.ref), ("change", d.chg)):
        o = d[(d.r < 0.25) & m]
        if not len(o): me[lab] = dict(n_rows=0, n_exposures=int(d[m].name.nunique())); continue
        e = dict(n_rows=len(o), n_exposures_with_row=int(o.name.nunique()), n_exposures=int(d[m].name.nunique()), fwhm=round(float(o.fwhm.median()), 3), semimajor=round(float(o.semimajor.median()), 3), r50=round(float(o.fluxfrac_radius_50.median()), 3),
                 ellipticity=round(float(o.ellipticity.median()), 2), extended_fraction=round(float(o.is_extended.mean()), 2), dE=round(float(o.dE.median()), 3), dN=round(float(o.dN.median()), 3))
        for f, g in o.groupby("filt"): e["kron_" + f] = ab(g.kron_flux.median()); e["psf_" + f] = ab(g.psf_flux.median())
        me[lab] = e
    me["point_source_comparison"] = dict(n=len(stars), fwhm=round(float(stars.fwhm.median()), 3) if len(stars) else None, semimajor=round(float(stars.semimajor.median()), 3) if len(stars) else None)
    n6 = d[(d.r < 6) & (d.r >= 0.25)].copy(); n6["k"] = (n6.dE / 0.25).round().astype(int).astype(str) + "_" + (n6.dN / 0.25).round().astype(int).astype(str)
    m = n6.groupby("k").agg(dE=("dE", "median"), dN=("dN", "median"), n=("r", "size"), ext=("is_extended", "mean"), fwhm=("fwhm", "median"), semimajor=("semimajor", "median"), r50=("fluxfrac_radius_50", "median")).reset_index()
    m["sep"] = np.hypot(m.dE, m.dN); m["pa_deg"] = np.degrees(np.arctan2(m.dE, m.dN)) % 360; m["dA"] = m.sep / m.semimajor.clip(lower=0.05)
    for filt in sorted(n6.filt.unique()):
        q = n6[n6.filt == filt].groupby("k").agg(**{"kron_" + filt: ("kron_flux", "median")}); q["kron_" + filt] = [ab(x) for x in q["kron_" + filt]]; m = m.join(q, on="k")
    m = m[m.n >= max(3, 0.15 * nex)].sort_values("sep"); m["ra"] = ra + m.dE / 3600 / np.cos(np.radians(dec)); m["dec"] = dec + m.dN / 3600
    os.makedirs(B.OUT + cid, exist_ok=True); m.drop(columns="k").round(4).to_csv(B.OUT + cid + "/roman_neighbours.csv", index=False); json.dump(me, open(B.OUT + cid + "/roman_self.json", "w"), indent=1)
    P("\n%s  exposures with saved rows %d (reference %d, change %d)" % (cid, nex, nref, nchg)); P("  at the position, reference dates: %s" % json.dumps(me["reference"])); P("  at the position, change dates:    %s" % json.dumps(me["change"]))
    P("  point-source comparison: %s" % json.dumps(me["point_source_comparison"]))
    if len(m): P(m.drop(columns=["k", "ra", "dec"]).head(6).round(2).to_string(index=False))
open(B.OUT + "host_roman.txt", "w").write("\n".join(L) + "\n")
