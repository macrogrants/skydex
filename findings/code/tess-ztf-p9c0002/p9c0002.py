"""P9c0002: rebuild the orbit fit and the stacked ZTF detections from public data.

  python3 p9c0002.py fit astrometry.csv
      N-body orbit fit (Sun + Jupiter..Neptune, test particle) to the CFHT position and the ZTF stack positions;
      prints elements and residuals.
  python3 p9c0002.py eph 2026-12-11T06:00 [more UTC dates]
      Astrometric position seen from Palomar (ICRF), geocentric distance and heliocentric distance.
  python3 p9c0002.py stack 2020-11-20 2021-03-05 [workdir]
      Lists ZTF r-band exposures covering the predicted track (IRSA), downloads 100" difference-image cutouts,
      and co-adds their matched-filter maps along the orbit. Prints the S/N at the predicted position, an
      odd/even split, and a control in which every image is shifted by a random 9-20" before stacking.

Needs numpy, scipy, astropy and rebound. Network: JPL Horizons API (planet and Earth vectors), IRSA IBE (ZTF).
The object is about r = 22.2, so it is invisible in single ZTF exposures (per-image S/N about 2)."""
import sys, os, time, urllib.request, urllib.parse
import numpy as np

K2 = 0.01720209895**2
GM = {"10": 1.0+1/6023600.+1/408523.71+1/328900.56+1/3098708., "5": 1/1047.3486, "6": 1/3497.898, "7": 1/22902.98, "8": 1/19412.24}
# fitted barycentric state (ICRF, au and au/day) at T0 (JD TDB), from the fit to astrometry.csv
T0 = 2458855.71225
X0 = np.array([-13.361792196777492, 18.236062341047727, 24.103980000499913, -0.0031180964207197185, -0.0005601201706521882, -0.0006372749128900232])
SITES = {"I41": (-116.8597, 33.3564, 1700.0), "568": (-155.4688, 19.8253, 4204.0)}   # Palomar (ZTF), Mauna Kea (CFHT): lon, lat (deg), height (m)
_cache = {}


def horizons_vec(cmd, jd):
    """barycentric position and velocity (au, au/day, ICRF) of a body at JD TDB, interpolated from 2-hour tables"""
    jd = np.atleast_1d(jd).astype(float); out = np.zeros((len(jd), 6)); lo = jd.min()
    while lo <= jd.max():
        hi = lo+3000; m = (jd >= lo) & (jd < hi)
        if m.any():
            p = dict(format="text", COMMAND=f"'{cmd}'", EPHEM_TYPE="VECTORS", CENTER="'500@0'", REF_PLANE="FRAME", START_TIME=f"'JD{jd[m].min()-0.3:.5f}'",
                     STOP_TIME=f"'JD{jd[m].max()+0.3:.5f}'", STEP_SIZE="'2h'", VEC_TABLE="2", OUT_UNITS="AU-D", CSV_FORMAT="YES")
            for att in range(4):
                try:
                    txt = urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?"+urllib.parse.urlencode(p), timeout=180).read().decode()
                    rows = np.array([[float(l.split(",")[0])]+[float(x) for x in l.split(",")[2:8]] for l in txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()]); break
                except Exception:
                    if att == 3: raise
            out[m] = np.array([np.interp(jd[m], rows[:, 0], rows[:, i]) for i in range(1, 7)]).T
        lo = hi
    return out


def integrate(x, times):
    """barycentric state of the test particle at the JD TDB times, starting from state x at T0"""
    import rebound
    if "pl" not in _cache: _cache["pl"] = {b: horizons_vec(b, [T0])[0] for b in GM}
    times = np.atleast_1d(times).astype(float); out = np.zeros((len(times), 6))
    for idx in (np.where(times > T0)[0], np.where(times <= T0)[0]):
        if not len(idx): continue
        sim = rebound.Simulation(); sim.G = K2
        for b, mass in GM.items(): v = _cache["pl"][b]; sim.add(m=mass, x=v[0], y=v[1], z=v[2], vx=v[3], vy=v[4], vz=v[5])
        sim.add(m=0, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5]); sim.N_active = 5; sim.integrator = "ias15"
        for i in idx[np.argsort(np.abs(times[idx]-T0))]:
            sim.integrate(times[i]-T0); q = sim.particles[5]; out[i] = [q.x, q.y, q.z, q.vx, q.vy, q.vz]
    return out


def observer(jd_utc, codes=None):
    """barycentric positions of the observing sites (default Palomar) and the TDB times"""
    from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
    tt = Time(np.atleast_1d(jd_utc).astype(float), format="jd", scale="utc"); tdb = tt.tdb.jd; E = horizons_vec("399", tdb)[:, :3]
    codes = np.array(["I41"]*len(tdb) if codes is None else codes)
    for c in set(codes):
        m = codes == c; lon, lat, h = SITES[c]; p, _ = EarthLocation(lon=lon*u.deg, lat=lat*u.deg, height=h*u.m).get_gcrs_posvel(tt[m]); E[m] += p.xyz.to(u.au).value.T
    return E, tdb


def eph(jd_utc, x=None, obs=None):
    E, tdb = obs if obs is not None else observer(jd_utc)
    s = integrate(X0 if x is None else x, tdb); uv = s[:, :3]-E; lt = np.linalg.norm(uv, axis=1)*0.0057755183; uv = s[:, :3]-s[:, 3:]*lt[:, None]-E
    d = np.linalg.norm(uv, axis=1); return np.degrees(np.arctan2(uv[:, 1], uv[:, 0])) % 360, np.degrees(np.arcsin(uv[:, 2]/d)), d, s


def elements(s, sun):
    """heliocentric osculating elements (ecliptic J2000) from barycentric states of the object and the Sun"""
    eps = np.radians(23.4392911); M = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r = M@(s[:3]-sun[:3]); v = M@(s[3:]-sun[3:]); h = np.cross(r, v); rn = np.linalg.norm(r); a = 1/(2/rn-v@v/K2); ev = np.cross(v, h)/K2-r/rn; e = np.linalg.norm(ev)
    inc = np.arccos(h[2]/np.linalg.norm(h)); nd = np.cross([0, 0, 1], h); Om = np.arctan2(nd[1], nd[0]) % (2*np.pi); w = np.arccos(nd@ev/np.linalg.norm(nd)/e); w = 2*np.pi-w if ev[2] < 0 else w
    nu = np.arccos(np.clip(ev@r/e/rn, -1, 1)); nu = 2*np.pi-nu if r@v < 0 else nu; Ec = 2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(nu/2)); Ma = (Ec-e*np.sin(Ec)) % (2*np.pi)
    return np.array([a, e, np.degrees(inc), np.degrees(Om), np.degrees(w), np.degrees(Ma), a*(1-e), rn])


def cmd_fit(path):
    import scipy.optimize as so
    rows = [l.strip().split(",") for l in open(path) if l.strip() and not l.startswith(("#", "jd"))]
    jd = np.array([float(r[0]) for r in rows]); ra = np.array([float(r[2]) for r in rows]); dec = np.array([float(r[3]) for r in rows]); n = len(jd)
    codes = np.array([r[4] for r in rows]); sig = np.array([float(r[5]) for r in rows]); s2 = np.r_[sig, sig]
    obs = observer(jd, codes); sc = np.r_[np.ones(3), np.ones(3)*1e-3]
    def res(q):
        a, d, _, _ = eph(jd, q*sc, obs); return np.r_[(a-ra)*np.cos(np.radians(dec))*3600, (d-dec)*3600]/s2
    sol = so.least_squares(res, X0/sc, method="lm", diff_step=1e-7); x = sol.x*sc; r = sol.fun*s2; cov = np.linalg.pinv(sol.jac.T@sol.jac)*np.outer(sc, sc)
    print(f"N-body fit to {n} positions: rms {np.sqrt(np.mean(r**2)):.2f}\" (RA {np.sqrt(np.mean(r[:n]**2)):.2f}\", Dec {np.sqrt(np.mean(r[n:]**2)):.2f}\"), largest {np.abs(r).max():.2f}\"; chi2/dof {np.sum((r/s2)**2)/(2*n-6):.2f} with the errors given in the file")
    print("barycentric state at JD TDB", T0, ":", x.tolist())
    ep = 2461000.5; sun = horizons_vec("10", [ep])[0]; rng = np.random.default_rng(2)
    E = np.array([elements(integrate(q, [ep])[0], sun) for q in np.vstack([x, rng.multivariate_normal(x, cov, 60)])])
    print(f"heliocentric osculating elements, ecliptic J2000, epoch JD {ep} TDB (errors from the per-position errors in the file):")
    for nm, v, s_ in zip(["a (au)", "e", "i (deg)", "node (deg)", "peri (deg)", "M (deg)", "q (au)", "r (au)"], E[0], E[1:].std(0)): print(f"  {nm:10s} = {v:.5f} +- {s_:.5f}")
    for j, c_, a_, d_ in zip(jd, codes, r[:n], r[n:]): print(f"  {j:.5f} {c_}  O-C RA {-a_:+.2f}\"  Dec {-d_:+.2f}\"")


def cmd_eph(dates):
    from astropy.time import Time
    jd = np.array([Time(d, scale="utc").jd for d in dates]); ra, dec, dist, s = eph(jd); tdb = observer(jd)[1]; sun = horizons_vec("10", tdb)
    for d, a, b, c, q, sn in zip(dates, ra, dec, dist, s, sun): print(f"{d}  RA {a:.5f}  Dec {b:+.5f} deg   delta {c:.3f} au   r {np.linalg.norm(q[:3]-sn[:3]):.3f} au")


def cmd_stack(d0, d1, work="ztf_p9c0002"):
    import scipy.ndimage as ni
    from astropy.time import Time; from astropy.io import fits; from astropy.wcs import WCS
    import warnings; warnings.simplefilter("ignore")
    os.makedirs(work, exist_ok=True); j0, j1 = Time(d0, scale="utc").jd, Time(d1, scale="utc").jd
    grid = np.arange(j0, j1+0.1, 4.0); gra, gdec, _, _ = eph(grid); rows = {}; nfail = 0
    for t, a, d in zip(grid, gra, gdec):
        u = (f"https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS={a:.5f},{d:.5f}&WHERE=obsjd>{t-2:.4f}+AND+obsjd<{t+2:.4f}"
             "&COLUMNS=obsjd,filtercode,field,ccdid,qid,filefracday,maglimit,seeing&ct=csv")
        L = []
        for att in range(4):
            try: L = urllib.request.urlopen(u, timeout=120).read().decode().strip().splitlines(); break
            except Exception: L = []
        if not L or "obsjd" not in L[0]: nfail += 1; continue
        hd = L[0].split(","); ix = [hd.index(k) for k in ("obsjd", "filtercode", "field", "ccdid", "qid", "filefracday", "maglimit", "seeing")]
        for l in L[1:]:
            c = [l.split(",")[i] for i in ix]
            if c[1] == "zr" and float(c[6]) >= 20.3: rows[c[5]] = c
    rows = sorted(rows.values(), key=lambda c: float(c[0])); print(f"ZTF r exposures with limiting magnitude >= 20.3 on the track: {len(rows)} ({nfail} of {len(grid)} IRSA list queries failed)", flush=True)
    jd = np.array([float(c[0]) for c in rows])+15/86400; ra, dec, _, _ = eph(jd); H = 30; yy, xx = np.mgrid[-H:H+1, -H:H+1]; C = []; F = []; T = []
    for c, t, a, d in zip(rows, jd, ra, dec):
        ffd = c[5]; fn = os.path.join(work, f"diff_{ffd}.fits")
        base = f"https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{ffd[:4]}/{ffd[4:8]}/{ffd[8:]}/ztf_{ffd}_{int(c[2]):06d}_zr_c{int(c[3]):02d}_o_q{int(c[4])}_"
        if not os.path.exists(fn):
            dat = None
            for att in range(4):
                try: dat = urllib.request.urlopen(base+f"scimrefdiffimg.fits.fz?center={a:.6f},{d:.6f}&size=100arcsec&gzip=false", timeout=120).read(); break
                except Exception as ex: err = ex; time.sleep(5)
            if dat is None: print("  no cutout for", ffd, err); continue
            open(fn, "wb").write(dat)
        try: hd = [x for x in fits.open(fn) if x.data is not None][0]; im = hd.data.astype(float)*10**(-0.4*(float(hd.header["MAGZP"])-27.0)); w = WCS(hd.header)
        except Exception: continue
        med = np.nanmedian(im); sig = 1.4826*np.nanmedian(np.abs(im-med)); im = im-med
        if not np.isfinite(sig) or sig <= 0: continue
        bad = ~np.isfinite(im) | (np.abs(im) > 8*sig); s = float(c[7])/2.355/1.01; kn = 1/np.sqrt(4*np.pi*s*s)
        fm = ni.gaussian_filter(np.where(bad, 0, im), s)/kn**2; fm[ni.gaussian_filter(bad.astype(float), s) > 0.3] = np.nan      # matched-filter flux map, zero point 27
        x, y = w.all_world2pix(a, d, 0); xe, ye = w.all_world2pix(a+10/3600/np.cos(np.radians(d)), d, 0); xn, yn = w.all_world2pix(a, d+10/3600, 0)
        C.append(ni.map_coordinates(fm, [y+xx*(ye-y)/10+yy*(yn-y)/10, x+xx*(xe-x)/10+yy*(xn-x)/10], order=1, cval=np.nan)); F.append(sig/kn); T.append(t)   # +x east, +y north, 1"/pixel
    C = np.array(C); F = np.array(F); keep = (F > 0.4*np.nanmedian(F)) & (F < 4*np.nanmedian(F)); C, F = C[keep], F[keep]
    def stack(c, f):
        ok = np.isfinite(c); num = np.where(ok, c/f[:, None, None]**2, 0).sum(0); den = np.where(ok, 1/f[:, None, None]**2, 0).sum(0); return num/np.sqrt(np.maximum(den, 1e-30)), num/np.maximum(den, 1e-30)
    def shift(c, dx, dy):
        o = np.full_like(c, np.nan); h, w_ = c.shape
        o[max(dy, 0):h+min(dy, 0), max(dx, 0):w_+min(dx, 0)] = c[max(-dy, 0):h+min(-dy, 0), max(-dx, 0):w_+min(-dx, 0)]; return o
    Z, Fl = stack(C, F); R = 6; b = Z[H-R:H+R+1, H-R:H+R+1]; j, i = np.unravel_index(np.nanargmax(b), b.shape); j += H-R; i += H-R
    per = C[:, j, i]/F; per = per[np.isfinite(per)]; rng = np.random.default_rng(7); cm = []
    for it in range(200):
        ang = rng.uniform(0, 2*np.pi, len(C)); rr = rng.uniform(9, 20, len(C))
        cm.append(np.nanmax(stack(np.array([shift(ci, int(round(r_*np.cos(a_))), int(round(r_*np.sin(a_)))) for ci, r_, a_ in zip(C, rr, ang)]), F)[0][H-R:H+R+1, H-R:H+R+1]))
    far = np.hypot(yy-(j-H), xx-(i-H)) > 8
    print(f"images stacked: {len(C)} (rejected for anomalous noise: {int((~keep).sum())})")
    print(f"S/N at the predicted position: {Z[H, H]:.1f}; peak within 6\": {Z[j, i]:.1f} at dE={i-H:+d}\" dN={j-H:+d}\"; r = {27-2.5*np.log10(max(Fl[j, i], 1e-9)):.2f}")
    print(f"odd/even images: {stack(C[0::2], F[0::2])[0][j, i]:.1f} / {stack(C[1::2], F[1::2])[0][j, i]:.1f}; per-image S/N mean {per.mean():+.2f}, {100*(per > 0).mean():.0f}% positive")
    print(f"largest S/N elsewhere in the 61\" map: {np.nanmax(Z[far]):.1f}; scrambled-offset control (200 runs): largest {np.max(cm):.1f}, median {np.median(cm):.1f}")
    np.save(os.path.join(work, f"stack_{d0}_{d1}.npy"), Z); print("S/N map saved (61x61 pixels of 1\", +x east, +y north):", os.path.join(work, f"stack_{d0}_{d1}.npy"))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "fit": cmd_fit(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "eph": cmd_eph(sys.argv[2:])
    elif len(sys.argv) >= 4 and sys.argv[1] == "stack": cmd_stack(*sys.argv[2:5])
    else: print(__doc__)
