"""Field C (program 1087, Kepler mega tile) step 1: footprint and query plan.
Detector polygons of all 988 exposures are predicted from the pointing table and detector layout made by the Dyson-sphere
agent (work/dyson/chanA/pointings.csv, wfi_layout.json; read only), and a hexagonal grid of 0.5-degree cones is laid over
the union for the first-epoch (Pan-STARRS1) and Gaia queries.
usage: 38_kepler_plan.py
out: work/pm/kepler1087/footprint_det.csv (exposure-detector polygons), cones.csv (cone centres), plan.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import json
OUT = W + "/kepler1087"; os.makedirs(OUT, exist_ok=True)
D = ROOT + "/work/dyson/chanA"
P = pd.read_csv(D + "/pointings.csv"); P = P[P.progs.astype(str) == "1087"].reset_index(drop=True)
L = json.load(open(D + "/wfi_layout.json")); L = L.get("layout", L)
def itp(xi, eta, ra0, dec0):
    xi, eta, a0, d0 = np.radians(xi), np.radians(eta), np.radians(ra0), np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0); ra = a0 + np.arctan2(xi, den); dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360, np.degrees(dec)
rows = []
for _, p in P.iterrows():
    t = np.radians(p.roll)
    for d, c in L.items():
        c = np.array(c); xi = c[:, 0] * np.cos(t) + c[:, 1] * np.sin(t); eta = -c[:, 0] * np.sin(t) + c[:, 1] * np.cos(t)
        ra, dec = itp(xi, eta, p.ra1, p.dec1)
        rows.append([p.exp_example, int(d), p.mjd_min] + list(np.round(ra, 6)) + list(np.round(dec, 6)))
F = pd.DataFrame(rows, columns=["exp", "det", "mjd", "ra1", "ra2", "ra3", "ra4", "dec1", "dec2", "dec3", "dec4"])
F.to_csv(OUT + "/footprint_det.csv", index=False)
# coverage map on a 1-arcmin grid (tangent plane about the field centre), by point-in-quadrilateral for every detector
ra0, dec0 = 290.7, 44.5
cx = np.c_[[tan_project(F["ra%d" % i].values, F["dec%d" % i].values, ra0, dec0)[0] for i in range(1, 5)]].T / 3600.   # deg
cy = np.c_[[tan_project(F["ra%d" % i].values, F["dec%d" % i].values, ra0, dec0)[1] for i in range(1, 5)]].T / 3600.
step = 1 / 60.; gx = np.arange(cx.min() - 0.1, cx.max() + 0.1, step); gy = np.arange(cy.min() - 0.1, cy.max() + 0.1, step)
cov = np.zeros((len(gy), len(gx)), np.int16)
for k in range(len(F)):
    x, y = cx[k], cy[k]; i0, i1 = np.searchsorted(gx, [x.min(), x.max()]); j0, j1 = np.searchsorted(gy, [y.min(), y.max()])
    X, Y = np.meshgrid(gx[i0:i1], gy[j0:j1]); s = np.zeros(X.shape, int)
    for a in range(4):
        b = (a + 1) % 4; s += np.sign((x[b] - x[a]) * (Y - y[a]) - (y[b] - y[a]) * (X - x[a])).astype(int)
    cov[j0:j1, i0:i1] += (np.abs(s) == 4)
area = (cov > 0).sum() * step ** 2; area2 = (cov > 1).sum() * step ** 2
np.save(OUT + "/coverage_1arcmin.npy", cov); json.dump(dict(ra0=ra0, dec0=dec0, gx0=float(gx[0]), gy0=float(gy[0]), step=step), open(OUT + "/coverage_grid.json", "w"))
# hexagonal cone grid, radius 0.5 deg, spacing 0.5*sqrt(3)
R = 0.5; s = R * np.sqrt(3); cones = []
Yc = np.arange(gy[0], gy[-1] + s, s * np.sqrt(3) / 2)
for j, yc in enumerate(Yc):
    for xc in np.arange(gx[0] + (s / 2 if j % 2 else 0), gx[-1] + s, s):
        X, Y = np.meshgrid(gx, gy); m = ((X - xc) ** 2 + (Y - yc) ** 2 < R ** 2) & (cov > 0)
        if m.any():
            ra, dec = tan_deproject(xc * 3600., yc * 3600., ra0, dec0); cones.append((len(cones), round(float(ra), 5), round(float(dec), 5), R, int(m.sum())))
pd.DataFrame(cones, columns=["cone", "ra", "dec", "radius", "ncov_arcmin2"]).to_csv(OUT + "/cones.csv", index=False)
from astropy.time import Time
txt = ["field C plan: program 1087, %d exposures, %d exposure-detector footprints" % (len(P), len(F)),
       "dates: " + ", ".join("%s (%d)" % (k, v) for k, v in sorted(pd.Series(Time(P.mjd_min.values, format="mjd").iso.astype("U10")).value_counts().items())),
       "area covered at least once: %.1f deg2; at least twice: %.1f deg2 (1-arcmin grid, predicted detector polygons)" % (area, area2),
       "cones of radius %.1f deg: %d" % (R, len(cones)),
       "note: the tangent-plane hex grid is distorted by up to a few per cent at the field edge; cones overlap by 21 per cent so no gaps result (checked: %s)" % "see coverage test in 39"]
open(OUT + "/plan.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
