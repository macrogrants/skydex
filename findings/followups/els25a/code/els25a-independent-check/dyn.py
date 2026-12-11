"""Clone integrations of ELS25A: is it in Neptune's 1:-1 retrograde co-orbital resonance, and for how long?

Sun (with Mercury-Mars and Moon masses added), Jupiter, Saturn, Uranus, Neptune from DE440s at the fit epoch;
clones drawn from our full-fit covariance (barycentric ICRF state), rotated to the J2000 ecliptic.
REBOUND MERCURIUS (WHFast + IAS15 inside 3 Hill radii), dt = 120 d. Output every 500 yr:
a, e, i, q of each clone, and the resonant angle phi* = lambda* - lambda_N - 2 varpi* with
lambda* = M + omega - Omega, varpi* = omega - Omega (Morais & Namouni 2013), i.e. phi* = M - omega + Omega - lambda_N.
Usage: dyn.py RESULTS OUT_NPZ N_CLONES YEARS(+/-) [seed]
"""
import sys
import numpy as np
import rebound
from jplephem.spk import SPK
from astropy.utils.data import download_file

res, outp, ncl, years = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
t0 = 2460671.29034
s_all = np.load(f"{res}/state_all.npy"); cov = np.load(f"{res}/cov_all.npy")
spk = SPK.open(download_file("https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp", cache=True))
AU = 149597870.7
eps = np.radians(84381.448 / 3600)
R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
GM = {10: 2.9591220828411951e-04 + 4.9125001948893182e-11 + 7.2434523326441187e-10 + 8.8876924467071022e-10
      + 1.0931894624024351e-11 + 9.5495488297258119e-11,
      5: 2.8253458252257917e-07, 6: 8.4597059933762903e-08, 7: 1.2920265649682399e-08, 8: 1.5243573478851939e-08}
sim = rebound.Simulation()
sim.G = 1.0
yr = 365.25
for code, gm in GM.items():
    p, v = spk[0, code].compute_and_differentiate(t0)
    # Sun: put the inner-planet masses at the Sun's place (small error, standard for outer-solar-system work)
    r, vv = R @ (p / AU), R @ (v / AU) * yr                    # AU, AU/yr
    sim.add(m=gm * yr * yr, x=r[0], y=r[1], z=r[2], vx=vv[0], vy=vv[1], vz=vv[2],
            r=1e-4)
    sim.particles[-1].hash = str(code)
sim.N_active = sim.N
rng = np.random.default_rng(seed)
clones = [s_all] + list(rng.multivariate_normal(s_all, cov, ncl - 1))
for j, c in enumerate(clones):
    r, v = R @ c[:3], R @ c[3:] * yr
    sim.add(x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
    sim.particles[-1].hash = f"c{j}"
sim.testparticle_type = 0
sim.integrator = "mercurius"
sim.dt = 120 / yr
sim.ri_mercurius.r_crit_hill = 3
sim.move_to_com()
sun, nep = sim.particles["10"], sim.particles["8"]
step = float(sys.argv[6]) * np.sign(years) if len(sys.argv) > 6 else 500.0 * np.sign(years)
nout = int(abs(years) / abs(step)) + 1
A = np.full((nout, ncl, 9), np.nan)
alive = np.ones(ncl, bool)
gone = {}
for k in range(nout):
    if k:
        sim.integrate(sim.t + step, exact_finish_time=0)
    sun, nep = sim.particles["10"], sim.particles["8"]
    lam_n = nep.orbit(primary=sun).l % (2 * np.pi)
    for j in range(ncl):
        if f"c{j}" in gone:
            continue
        p = sim.particles[f"c{j}"]
        o = p.orbit(primary=sun)
        d = np.sqrt((p.x - sun.x) ** 2 + (p.y - sun.y) ** 2 + (p.z - sun.z) ** 2)
        if not (0 <= o.e < 1) or o.a > 1000 or d < 1.0:
            gone[f"c{j}"] = float(sim.t)
            sim.remove(hash=f"c{j}")
            continue
        phi = (o.M - o.omega + o.Omega - lam_n) % (2 * np.pi)
        A[k, j] = (o.a, o.e, np.degrees(o.inc), o.a * (1 - o.e), np.degrees(phi), np.degrees(o.M), np.degrees(o.omega), np.degrees(o.Omega), np.degrees(lam_n))
    if k % 200 == 0:
        print(k * step, np.nanmedian(A[k, :, 0]), len(gone), flush=True)
np.savez(outp, A=A, t=np.arange(nout) * step, gone=np.array(list(gone.items()), dtype=object))
