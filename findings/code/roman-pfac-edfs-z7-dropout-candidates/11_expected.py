"""Expected number of z >= 6.5 galaxies above the bright limit, from published UV luminosity functions (parameters parsed from the fetched
papers by lflib.parse()): Bouwens et al. 2021 Schechter fits (z ~ 6.8, 7.9, 8.9; Oesch et al. 2018 at 10.2), and the double power laws of
Harikane et al. 2022 (z ~ 7) and Bowler et al. 2020 (z = 8, 9), each interpolated linearly in redshift (log phi*) and clamped at the ends.
Calculation, per square degree:   N = sum over z  dV/dz/dOmega * dz * integral dM phi(M, z) C(m(M, z), z)
with m = M + DM(z) - 2.5 log10(1 + z) (flat f_nu continuum redward of the break, so the magnitude in the first band redward of the break
equals the rest-UV magnitude), flat LCDM with H0 = 70, Omega_m = 0.3 (the cosmology of the LF papers), C = completeness (1 if no file).
usage: 11_expected.py                       -> surface densities for magnitude limits (no completeness)
       11_expected.py <completeness.csv> <area_deg2> <label>   completeness.csv: columns z, mag, C (grid); -> expected number
output: work/highz/sel/expected_density.csv, work/highz/sel/expected_<label>.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
from astropy.cosmology import FlatLambdaCDM
import astropy.units as u
sys.path.insert(0, "code/highz"); import lflib
cosmo = FlatLambdaCDM(H0=70, Om0=0.3); P = lflib.parse()
for k in [k for k in P if k[0] in ("H22 DPL", "Bo20 DPL")]: P[("DPL H22+Bo20", k[1])] = P[k]
FAM = ["B21 Schechter", "DPL H22+Bo20"]; ZG = np.arange(6.5, 10.0001, 0.05); MG = np.arange(-25.0, -17.0, 0.02)
dV = np.array([cosmo.differential_comoving_volume(z).to(u.Mpc ** 3 / u.deg ** 2).value for z in ZG]) * 0.05       # Mpc^3 per deg^2 per z step
DM = np.array([cosmo.distmod(z).value - 2.5 * np.log10(1 + z) for z in ZG])
def number(fam, comp):
    """comp(z, m_array) -> completeness array; returns array of N per deg^2 per z step"""
    out = []
    for z, dv, dm in zip(ZG, dV, DM):
        p = lflib.interp_params(P, fam, z); m = MG + dm
        out.append(dv * np.sum(lflib.phi(MG, p) * comp(z, m)) * 0.02)
    return np.array(out)
os.makedirs("work/highz/sel", exist_ok=True)
if len(sys.argv) < 3:
    rows = []
    for fam in FAM:
        for ml in (24.0, 24.5, 25.0, 25.5, 26.0):
            n = number(fam, lambda z, m: (m <= ml).astype(float))
            rows.append(dict(lf=fam, mag_limit=ml, **{"N_deg2_z%.1f_%.1f" % (a, b): round(float(n[(ZG >= a - 1e-9) & (ZG < b - 1e-9)].sum()), 4) for a, b in ((6.5, 7.0), (7.0, 7.5), (7.5, 8.5), (8.5, 10.0))}, N_deg2_all=round(float(n.sum()), 4)))
    T = pd.DataFrame(rows); T.to_csv("work/highz/sel/expected_density.csv", index=False); print(T.to_string(index=False))
    print("LF parameters used:"); [print("  ", k, v) for k, v in sorted(P.items()) if k[0] != "DPL H22+Bo20"]
else:
    Cc = pd.read_csv(sys.argv[1]); area = float(sys.argv[2]); label = sys.argv[3]
    zs = np.sort(Cc.z.unique()); ms = np.sort(Cc.mag.unique()); G = Cc.pivot(index="z", columns="mag", values="C").reindex(index=zs, columns=ms).to_numpy()
    def comp(z, m):
        iz = int(np.argmin(np.abs(zs - z)))
        if abs(zs[iz] - z) > 0.26: return np.zeros_like(m)
        return np.interp(m, ms, G[iz], left=G[iz][0], right=0.0)
    rows = []
    for fam in FAM:
        n = number(fam, comp) * area; n1 = number(fam, lambda z, m: ((m <= ms.max()) & (z >= zs.min() - 0.03) & (z <= zs.max() + 0.03)).astype(float)) * area
        rows.append(dict(label=label, lf=fam, area_deg2=area, N_expected=round(float(n.sum()), 3), N_if_complete=round(float(n1.sum()), 3),
                         **{"N_z%.1f_%.1f" % (a, b): round(float(n[(ZG >= a - 1e-9) & (ZG < b - 1e-9)].sum()), 3) for a, b in ((6.5, 7.0), (7.0, 7.5), (7.5, 8.5), (8.5, 10.0))}))
    T = pd.DataFrame(rows); T.to_csv("work/highz/sel/expected_%s.csv" % label, index=False); print(T.to_string(index=False))
