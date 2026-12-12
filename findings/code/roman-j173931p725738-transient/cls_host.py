"""Host identification in the Roman per-exposure catalogues (task 7).
Input: work/transients2/cls/<tag>/near/<id>/<exposure>.parquet (catalogue rows within 12 arcsec of each position, written by
cls_lightcurve.py).  Sources are merged across exposures (0.25 arcsec), and for every merged source the median separation,
half-light radius (fluxfrac_radius_50, arcsec), semi-major axis, extended fraction and Kron magnitudes per filter are listed.
Host candidate = extended source (flagged extended in at least half of its detections, seen in >= 2 exposures) with the
smallest separation in units of its semi-major axis (second-moment size), dA = sep / semimajor: the usual directional-light-
radius measure without the direction term, because the catalogue rows kept here carry no position angle.  A point-like source
within 0.2 arcsec (not flagged extended, or semi-major axis < 0.19 arcsec) is taken to be the transient itself and skipped;
merged sources seen in fewer than a quarter of the exposures are ignored.  When the light curve has "quiet" dates (flux below
30 per cent of the filter's maximum or within 2 sigma of its minimum), only the exposures of those dates are used, sources
are used (column quiet_dates_only); if then no resolved galaxy has dA < 4 but an unresolved source sits at the position, that
source is adopted and flagged as unresolved (compact host, or transient light still present).  The three best candidates are written; 'host_rank' 1 is
adopted as host when dA < 4 (the threshold in common use for d_DLR); d50 = sep / half-light radius is given as well.
usage: cls_host.py <tag> [id,id,...]    ->  work/transients2/cls/<tag>/hosts.csv"""
import sys, os, glob, numpy as np, pandas as pd
def ab(f): return 31.4 - 2.5 * np.log10(f) if f > 0 else np.nan
def run(tag, ids=None):
    OUT = "work/transients2/cls/" + tag; plan = pd.read_csv(OUT + "/plan.csv"); rows = []
    for d in sorted(glob.glob(OUT + "/near/*")):
        oid = os.path.basename(d)
        if ids and oid not in ids: continue
        fs = sorted(glob.glob(d + "/*.parquet"))
        if not fs: continue
        t = []
        for f in fs:
            n = pd.read_parquet(f)
            if len(n) == 0: continue
            name = os.path.basename(f)[:-8]; n["name"] = name; n["filt"] = name.split("_")[-1]; t.append(n)
        if not t: rows.append(dict(id=oid, host_rank=0, note="no catalogue source within 12 arcsec")); continue
        t = pd.concat(t, ignore_index=True); p = plan[plan.id.astype(str) == oid]; ra0 = dec0 = None; quiet = False
        # prefer the exposures of "quiet" dates (forced flux below 30 per cent of the filter's maximum, or within 2 sigma of its minimum):
        # there a source at the position is the underlying galaxy, not the transient
        lcf = "%s/lc_%s.csv" % (OUT, oid)
        if os.path.exists(lcf) and "epoch" in p.columns:
            lc = pd.read_csv(lcf); mx = lc.groupby("filt").flux_nJy.transform("max"); mn = lc.groupby("filt").flux_nJy.transform("min")
            q = lc[((lc.flux_nJy < 0.3 * mx) | (lc.flux_nJy < mn + 2 * lc.err_nJy)) & (mx > 5 * lc.err_nJy) & (lc.groupby("filt").flux_nJy.transform("size") > 1) & (lc.flux_nJy < 0.6 * mx)]
            p = p.assign(name=p.exp.astype(str) + "_wfi" + p.det.astype(int).astype(str).str.zfill(2) + "_" + p.filt.astype(str))
            names = set(p.merge(q[["epoch", "filt"]], on=["epoch", "filt"]).name) if len(q) else set()
            if len(names) >= 2 and t.name.isin(names).sum() > 0: t = t[t.name.isin(names)].reset_index(drop=True); quiet = True
        # tangent offsets relative to the mean of all rows (small field)
        ra_m, dec_m = t.ra.median(), t.dec.median(); x = (t.ra - ra_m) * np.cos(np.radians(dec_m)) * 3600; y = (t.dec - dec_m) * 3600
        lab = -np.ones(len(t), int); k = 0; order = np.argsort(-t.kron_flux.fillna(0).values)
        for i in order:
            if lab[i] >= 0: continue
            m = (lab < 0) & (np.hypot(x - x[i], y - y[i]) < 0.25); lab[m.values if hasattr(m, "values") else m] = k; k += 1
        t["lab"] = lab; nexp = t.name.nunique(); cl = []
        for l, g in t.groupby("lab"):
            c = dict(id=oid, n_exp=g.name.nunique(), n_exp_total=nexp, ra=g.ra.median(), dec=g.dec.median(), sep=g.sep.median(), r50=g.fluxfrac_radius_50.median(), semimajor=g.semimajor.median(),
                     ellip=g.ellipticity.median(), ext_frac=g.is_extended.mean(), filters=",".join(sorted(set(g.filt))))
            for f, gg in g.groupby("filt"): c["kron_" + f] = round(ab(gg.kron_flux.median()), 2); c["psf_" + f] = round(ab(gg.psf_flux.median()), 2)
            c["d50"] = c["sep"] / max(c["r50"], 0.05); c["dA"] = c["sep"] / max(c["semimajor"], 0.05); cl.append(c)
        cl = pd.DataFrame(cl); cl["self"] = (cl.sep < 0.2) & ((cl.ext_frac < 0.5) | ((cl.semimajor < 0.19) & (not quiet)))      # point sources here have semimajor 0.12-0.18 arcsec
        cl["quiet_dates_only"] = quiet
        ok = cl[(~cl.self) & (cl.ext_frac >= 0.5) & (cl.n_exp >= max(min(2, nexp), 0.25 * nexp))].sort_values("dA").head(3).copy()
        me = cl[cl.self]
        if quiet and len(me) and (len(ok) == 0 or ok.dA.iloc[0] >= 4) and me.n_exp.max() >= max(2, 0.25 * nexp):
            # no resolved host: an unresolved source sits at the position on the quiet dates (compact host, or transient light still present)
            u = me.sort_values("n_exp", ascending=False).head(1).copy(); u["unresolved_at_position"] = True; ok = pd.concat([u, ok.head(2)], ignore_index=True)
        if len(ok) == 0: rows.append(dict(id=oid, host_rank=0, note="no extended source within 12 arcsec", n_exp_total=nexp)); continue
        ok["host_rank"] = np.arange(1, len(ok) + 1); ok["note"] = ["adopted" if (r == 1 and d < 4) else ("nearest, dA>=4: association not secure (hostless or host undetected)" if r == 1 else "") for r, d in zip(ok.host_rank, ok.dA)]
        if "unresolved_at_position" in ok.columns and bool(ok.unresolved_at_position.iloc[0] is True): ok.loc[ok.index[0], "note"] = "adopted: unresolved source at the position on quiet dates (compact host, or transient light still present)"
        ok["transient_in_cat"] = len(me) > 0; rows += ok.drop(columns=["self"]).to_dict("records")
    h = pd.DataFrame(rows); h.to_csv(OUT + "/hosts.csv", index=False); return h
if __name__ == "__main__":
    h = run(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None); pd.set_option("display.width", 250)
    c = [x for x in ("id", "host_rank", "n_exp", "n_exp_total", "sep", "r50", "semimajor", "d50", "dA", "ext_frac", "quiet_dates_only", "ra", "dec", "kron_f062", "kron_f106", "kron_f129", "kron_f158", "kron_f146", "kron_f184", "note") if x in h.columns]
    print(h[c].round(3).to_string(index=False))
