"""Clone integrations for one object from the JPL SBDB covariance.
Usage: clones.py "<designation>" target(V|E|M) nclones tmax_yr out.npz [--moon] [--dt days] [--seed s]
Integrates the nominal (index 0) and nclones clones from the covariance epoch, backward and forward tmax_yr,
with Sun, 8 planets (Earth and Moon separate with --moon), MERCURIUS. Saves phi, a/a_p, e, i, min distance.
"""
import sys, os, json, time, argparse, urllib.parse, urllib.request, numpy as np, rebound
sys.path.insert(0, os.path.dirname(__file__))
import eph

ap = argparse.ArgumentParser()
ap.add_argument("des"); ap.add_argument("target"); ap.add_argument("ncl", type=int); ap.add_argument("tmax", type=float)
ap.add_argument("out"); ap.add_argument("--moon", action="store_true"); ap.add_argument("--dt", type=float, default=1.0)
ap.add_argument("--seed", type=int, default=7); ap.add_argument("--samp", type=float, default=0.5)
ap.add_argument("--scale", type=float, default=1.0, help="covariance inflation factor (sigma multiplier)")
A = ap.parse_args()

cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"sbdb_{A.des.replace(' ', '_')}.json")
if not os.path.exists(cache):
    url = "https://ssd-api.jpl.nasa.gov/sbdb.api?" + urllib.parse.urlencode({"sstr": A.des, "cov": "mat", "full-prec": 1})
    open(cache, "wb").write(urllib.request.urlopen(url, timeout=60).read())
D = json.load(open(cache))
O = D["orbit"]; C = O["covariance"]
labels = C["labels"]
nom = {e["name"]: float(e["value"]) for e in C["elements"]}
x0 = np.array([nom["e"], nom["q"], nom["tp"], nom["om"], nom["w"], nom["i"]])
cov = np.array(C["data"], float)[:6, :6] * A.scale ** 2
assert labels[:6] == ["e", "q", "tp", "node", "peri", "i"], labels
jdc = float(C["epoch"])
rng = np.random.default_rng(A.seed)
X = np.vstack([x0, rng.multivariate_normal(x0, cov, A.ncl, method="eigh")])

res = {}
for sgn in (-1, 1):
    sim = rebound.Simulation(); sim.G = 1.0
    idx = eph.add_planets(sim, jdc, moon=A.moon)
    NP = len(idx)
    gm = sim.particles[0].m
    for e, q, tp, node, peri, inc in X:
        a = q / (1 - e)
        n = np.sqrt(gm / a ** 3)  # rad/yr
        M = n * (jdc - tp) / eph.YR
        sim.add(primary=sim.particles[0], a=a, e=e, inc=np.radians(inc), Omega=np.radians(node),
                omega=np.radians(peri), M=M)
    sim.N_active = NP; sim.testparticle_type = 0
    sim.integrator = "mercurius"; sim.dt = sgn * A.dt / eph.YR
    sim.integrator.r_crit_hill = 3.0
    pkey = {"V": "Venus", "E": "Earth" if A.moon else "EMB", "M": "Mars"}[A.target]
    pi = idx[pkey]
    # for Earth with Moon: planet longitude from the Earth-Moon barycentre
    times = np.arange(0, A.tmax + 1e-9, A.samp) * sgn
    nT, n = len(times), len(X)
    PHI = np.full((nT, n), np.nan, np.float32); AR = np.full((nT, n), np.nan, np.float32)
    E = np.full((nT, n), np.nan, np.float32); I = np.full((nT, n), np.nan, np.float32)
    DMIN = np.full(n, np.inf)
    mus = np.array([p.m for p in sim.particles])
    buf = np.zeros((sim.N, 3)); vb = np.zeros((sim.N, 3))
    t0 = time.time()
    for k, t in enumerate(times):
        sim.integrate(t, exact_finish_time=1)
        sim.serialize_particle_data(xyz=buf, vxvyvz=vb)
        if A.target == "E" and A.moon:
            ie, im = idx["Earth"], idx["Moon"]
            pp = (buf[ie] * mus[ie] + buf[im] * mus[im]) / (mus[ie] + mus[im])
            pv = (vb[ie] * mus[ie] + vb[im] * mus[im]) / (mus[ie] + mus[im])
            mp = mus[ie] + mus[im]
        else:
            pp, pv, mp = buf[pi], vb[pi], mus[pi]
        r = np.vstack([pp, buf[NP:]]) - buf[0]; v = np.vstack([pv, vb[NP:]]) - vb[0]
        mu = np.concatenate([[gm + mp], np.full(n, gm)])
        a_, e_, i_, Om, vp, lam = eph.elements(r, v, mu)
        phi = np.degrees(lam[1:] - lam[0])
        PHI[k] = np.mod(phi + 180, 360) - 180
        AR[k] = a_[1:] / a_[0]; E[k] = e_[1:]; I[k] = np.degrees(i_[1:])
        DMIN = np.minimum(DMIN, np.linalg.norm(buf[NP:] - pp, axis=1))
    res[sgn] = dict(t=times, PHI=PHI, A=AR, E=E, I=I, DMIN=DMIN)
    print(A.des, "dir", sgn, f"{time.time() - t0:.0f}s", flush=True)
t = np.concatenate([res[-1]["t"][::-1][:-1], res[1]["t"]])
out = {k: np.concatenate([res[-1][k][::-1][:-1], res[1][k]]) for k in ("PHI", "A", "E", "I")}
np.savez_compressed(A.out, t=t, jd_epoch=jdc, X=X, cov=cov, dmin=np.minimum(res[-1]["DMIN"], res[1]["DMIN"]),
                    orbit=json.dumps({k: O.get(k) for k in ("epoch", "n_obs_used", "data_arc", "condition_code", "first_obs", "last_obs", "soln_date", "orbit_id", "rms")}), **out)
