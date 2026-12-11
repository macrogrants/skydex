"""Define the stares (units of search) of the given programs from the catalogue footprint tables.
A stare = exposures whose pointing centres are within 0.6 deg (friends-of-friends) and chained by gaps < 3 h.
Veto mode (rule S): 'i' if span >= 2.4 h; else 'x' if the same program has exposures of the field more than 12 h away; else none.
Roman's barycentric state at the stare mid-time comes from the release-wide visit index (nearest header of the same program,
moved linearly with its velocity).
usage: 03_define_stares.py <prog>[:catdir] ...   -> work/movers/stares_cfg.json (merged with existing entries of other programs)"""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from astropy.time import Time
from astropy.coordinates import SkyCoord, get_body_barycentric
import astropy.units as u
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
VI = pd.read_csv("work/transients/followup/third/roman_visit_index.csv", dtype={"prog": str}); VI = VI[VI.error.fillna("") == ""]
cfgf = mlib.W + "/stares_cfg.json"; CFG = json.load(open(cfgf)) if os.path.exists(cfgf) else {}
def cc(n, pairs): return connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)), directed=False)[1] if len(pairs) else np.arange(n)
for arg in sys.argv[1:]:
    prog, catdir = (arg.split(":") + [None])[:2]; catdir = catdir or "work/movers/cat/%s" % prog
    F = pd.read_csv(catdir + "/footprints.csv"); F["filt"] = F.filt.str.lower()
    v = np.array([np.array(s.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2).mean(0) for s in F.s_region]); F["cra"] = v[:, 0]; F["cdec"] = v[:, 1]
    F["mjd0"] = Time(list(F.t0), scale="utc").mjd; F["mjd1"] = Time(list(F.t1), scale="utc").mjd
    c3 = SkyCoord(F.cra.values * u.deg, F.cdec.values * u.deg).cartesian.xyz.value.T; F["cx"], F["cy"], F["cz"] = c3[:, 0], c3[:, 1], c3[:, 2]
    E = F.groupby(["exp", "filt"]).agg(mjd0=("mjd0", "first"), mjd1=("mjd1", "first"), cx=("cx", "mean"), cy=("cy", "mean"), cz=("cz", "mean"), ndet=("det", "nunique")).reset_index()
    E["mjd"] = 0.5 * (E.mjd0 + E.mjd1); E["exptime"] = (E.mjd1 - E.mjd0) * 86400; E = E.sort_values("mjd").reset_index(drop=True); xyz = E[["cx", "cy", "cz"]].values; xyz /= np.linalg.norm(xyz, axis=1)[:, None]
    pr = cKDTree(xyz).query_pairs(2 * np.sin(np.radians(0.6) / 2), output_type="ndarray"); fld = cc(len(E), pr); E["field"] = fld; st = np.zeros(len(E), int); ns = 0
    for f in np.unique(fld):
        i = np.where(fld == f)[0]; brk = np.r_[0, np.cumsum(np.diff(E.mjd.values[i]) > 3.0 / 24)]; st[i] = ns + brk; ns += brk.max() + 1
    E["st"] = st; names = {}
    for s, d in E.groupby("st"):
        c = d[["cx", "cy", "cz"]].mean().values; c /= np.linalg.norm(c); ra0 = float(np.degrees(np.arctan2(c[1], c[0])) % 360); dec0 = float(np.degrees(np.arcsin(c[2])))
        tm = d.mjd.mean(); span = (d.mjd.max() - d.mjd.min()) * 24; name = "%s_%s_r%03d" % (prog, Time(d.mjd.min(), format="mjd").isot[5:10].replace("-", ""), int(round(ra0)))
        while name in names: name += "b"
        names[name] = 1
        other = E[(E.field == d.field.iloc[0]) & (np.abs(E.mjd - tm) > 0.5) & ~E.index.isin(d.index)]
        veto = "i" if span >= 2.4 else ("x" if len(other) else "none")
        pg = cc(len(d), cKDTree(d[["cx", "cy", "cz"]].values).query_pairs(2 * np.sin(np.radians(0.15) / 2), output_type="ndarray"))
        vi = VI[VI.prog == prog]; k = vi.iloc[np.argmin(np.abs(vi.mjd_mid.values - tm))]; dt = (tm - k.eph_time) * 86400
        Rb = (np.array([k.rx, k.ry, k.rz]) + np.array([k.vx, k.vy, k.vz]) * dt).tolist(); Vb = [float(k.vx), float(k.vy), float(k.vz)]
        cs = SkyCoord(ra0 * u.deg, dec0 * u.deg); sun = get_body_barycentric("sun", Time(tm, format="mjd")).xyz.to_value("km") - np.array(Rb); sun /= np.linalg.norm(sun)
        CFG[name] = dict(prog=prog, catdir=catdir, ra0=ra0, dec0=dec0, mjd_mid=float(tm), span_h=float(span), veto=veto, ecl_lat=float(cs.barycentrictrueecliptic.lat.deg), ecl_lon=float(cs.barycentrictrueecliptic.lon.deg),
                         gal_lat=float(cs.galactic.b.deg), elong=float(np.degrees(np.arccos(sun @ cs.cartesian.xyz.value))), roman_bary_km=Rb, roman_vel_kms=Vb, roman_state_dt_s=float(dt),
                         exps=[dict(exp=r.exp, filt=r.filt, mjd=float(r.mjd), exptime=float(r.exptime), group=int(g)) for r, g in zip(d.itertuples(), pg)],
                         other=[dict(exp=r.exp, filt=r.filt, mjd=float(r.mjd)) for r in other.itertuples()])
        print("%-20s ra0 %8.4f dec0 %8.4f  beta %6.1f  b %6.1f  elong %5.1f  span %5.2f h  nexp %3d  filters %s  groups %d  veto %s  other-date exps %d" % (name, ra0, dec0, CFG[name]["ecl_lat"], CFG[name]["gal_lat"], CFG[name]["elong"],
              span, len(d), ",".join(sorted(set(d.filt))), pg.max() + 1, veto, len(other)), flush=True)
json.dump(CFG, open(cfgf, "w"), indent=0)
