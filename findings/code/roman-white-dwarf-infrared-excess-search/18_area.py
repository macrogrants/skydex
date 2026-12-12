"""Which programs have which filters over what area, and how many sample white dwarfs fall there.
Area: union of the detector footprints of all imaging exposures of a program and filter, counted on an equal-area grid of 20 x 20 arcsec cells
(cell centre inside a detector polygon; detector polygons from work/wd/geometry.json placed with each exposure's WFI01 pointing and roll).
-> work/wd/program_filter.csv (prog, filt, n_visits, n_exposures, n_detector_catalogues, area_deg2, exptime median, date range, field centre,
   n white dwarfs planned (Pwd >= 0.5), primary (Pwd >= 0.75))"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
CELL = 20.0
p = pd.read_csv(W + "/pointings_cen.csv"); e = pd.read_parquet(W + "/exposures.parquet"); have = {k: set(v) for k, v in e.groupby("exp").det}; geom = geometry()
ncat = e.groupby(["prog", "filt"]).size(); pl = pd.read_parquet(W + "/plan.parquet"); S = pd.read_csv(W + "/sample_parent.csv", low_memory=False).set_index("iwd")
pl["primary"] = S["sample"].reindex(pl.iwd.values).values == "primary"; nw = pl.groupby(["prog", "filt"]).iwd.nunique(); nwp = pl[pl.primary].groupby(["prog", "filt"]).iwd.nunique()
rows = []
for (prog, filt), t in p.groupby(["prog", "filt"]):
    cells = set(); seen = set()
    for r in t.itertuples():
        k = (round(r.ra_ref * 3600 / 5), round(r.dec_ref * 3600 / 5), round(r.roll_ref * 10))
        if k in seen: continue      # repeated pointing (within 5 arcsec and 0.1 deg of roll): same cells
        seen.add(k); polys = det_polys(r.ra_ref, r.dec_ref, r.roll_ref, geom)
        for d, (ra, dec) in polys.items():
            if d not in have.get(r.exp, ()): continue
            # grid in (dec band, ra step) equal-area cells
            dlo, dhi = dec.min(), dec.max(); j = np.arange(np.floor((dlo + 90) * 3600 / CELL), np.ceil((dhi + 90) * 3600 / CELL) + 1); dc = (j + 0.5) * CELL / 3600 - 90
            ra0 = ra[0]; dra = ((ra - ra0 + 180) % 360) - 180
            for jj, dcc in zip(j, dc):
                st = CELL / 3600 / max(np.cos(np.radians(dcc)), 1e-6); i = np.arange(np.floor((ra0 + dra.min()) / st), np.ceil((ra0 + dra.max()) / st) + 1); rc = (i + 0.5) * st
                u, v = to_uv(rc, np.full(len(rc), dcc), r.ra_ref, r.dec_ref, r.roll_ref); m = inside_poly(u, v, geom[d], 0.0)
                cells.update(zip(np.full(m.sum(), int(jj)), i[m].astype(np.int64)))
    rows.append(dict(prog=prog, filt=filt, n_visits=t.visit.nunique(), n_exposures=len(t), n_detector_catalogues=int(ncat.get((prog, filt), 0)), area_deg2=len(cells) * (CELL / 3600) ** 2, exptime_median=float(t.exptime.median()),
                     first=t.start.min()[:10], last=t.start.max()[:10], ra_med=float(t.ra_cen.median()), dec_med=float(t.dec_cen.median()), n_wd=int(nw.get((prog, filt), 0)), n_wd_primary=int(nwp.get((prog, filt), 0))))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(W + "/program_filter.csv", index=False)
