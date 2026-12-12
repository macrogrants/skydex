"""Expected number of tidal disruption events this search could have detected, from the luminosity function of Yao et al. 2023
(numbers as fetched, in work/tde/literature.txt) and the measured injection efficiency of each field.
usage: 09_expected.py <field> [<field> ...]         Output: work/tde/expected/expected.csv, expected.txt, expected_z_<field>.csv
Calculation (grid integration, no random numbers):
  N = area x sum_z [dV/dz dOmega / (1+z)] x sum_L [phi(L_g) dlog10 L_g] x sum_t0 [P_det(z, L_g, t0) dt0]
  - flat LCDM, H0 = 70 km/s/Mpc, Omega_m = 0.3; the rate per comoving volume is taken as constant with redshift (assumption)
  - phi(L_g) = N0 / [(L_g/L_bk)^g1 + (L_g/L_bk)^g2], integrated over 10^42.5 - 10^45 erg/s (the range of the Yao et al. sample is 42.47 - 44.68)
  - spectrum: blackbody of constant temperature T; L_g = nu L_nu at 0.48 micron rest frame (the paper's exact g-band wavelength was not fetched; assumption)
  - light curve (rest frame): Gaussian rise with half-maximum rise time t_r, exponential decline with half-maximum decline time t_d
  - baseline T = 20,000 K, t_r = 15 d, t_d = 30 d; brackets: T = 12,000 and 30,000 K; (t_r, t_d) = (6.4, 5.2) and (51.8, 86.5) d (extremes of their sample)
  - peak dates t0 from 500 d before the first epoch to 100 d after the last, step 2 d
  - P_det from the field's own injections (eff_filter.csv): p_f(m) = fraction passing the per-filter cuts at the difference magnitude m, q_f(m) the same with
    |z| >= z2min; for one epoch pair P = 1 - (1 - p_1 p_2)(1 - q_1)(1 - q_2) (tier 1 or tier 2); the field's P_det is the largest P over its epoch pairs.
    Brighter than the brightest injected bin the plateau value is used; fainter than the faintest, zero.
  - area: 30-arcsec cells occupied by sample objects outside the bright-star mask that have a two-epoch comparison in the reference filter
  - the host is assumed to be in the galaxy sample (this makes the number an upper bound); the split by redshift is given so that the reader can discount high z"""
import sys, tdelib as L
from tdelib import np, pd, os, json
os.makedirs(L.WORK + "/expected", exist_ok=True)
H0, OM = 70.0, 0.3; CKM = 299792.458; MPC = 3.0857e24
N0, LBK, G1, G2 = 2.87e-7, 1.36e43, 0.26, 2.58
LAM = {"f062": 0.62, "f087": 0.87, "f106": 1.06, "f129": 1.29, "f158": 1.58, "f184": 1.84}
hk = 6.62607e-27 / 1.380649e-16; cc = 2.99792458e10
def planck(nu, T): return nu ** 3 / np.expm1(hk * nu / T)
zg = np.arange(0.01, 2.0001, 0.02); zz = np.linspace(0, 2.02, 4041); Ez = np.sqrt(OM * (1 + zz) ** 3 + 1 - OM); dc = np.concatenate([[0], np.cumsum((1 / Ez[1:] + 1 / Ez[:-1]) / 2 * np.diff(zz))]) * CKM / H0
DC = np.interp(zg, zz, dc); DL = DC * (1 + zg); dVdz = CKM / H0 * DC ** 2 / np.sqrt(OM * (1 + zg) ** 3 + 1 - OM) * (np.pi / 180) ** 2       # Mpc^3 per unit z per deg^2
lg = np.arange(42.55, 45.0, 0.1); phi = N0 / ((10 ** lg / LBK) ** G1 + (10 ** lg / LBK) ** G2)
print("check: integral of phi over 42.5-45 = %.3g Mpc^-3 yr^-1 ; comoving volume to z=1 per deg^2 = %.3g Mpc^3" % (phi.sum() * 0.1, (dVdz * 0.02)[zg < 1].sum()))
def area_of(field):
    OUT = L.field_dir(field); F = L.FIELDS[field]; S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid"); G = pd.read_parquet(OUT + "/sample_gaia.parquet").set_index("oid")
    R = pd.read_parquet(OUT + "/pairs.parquet", columns=["oid", "kind", "filt", "ext"]); R = R[(R.kind == "real") & (R.filt == F["ref"])]
    o = np.unique(R.oid); allc = set(zip(np.floor(S.xi[o] / 30).astype(int), np.floor(S.eta[o] / 30).astype(int)))
    frac_unmasked = float((~G.masked.reindex(o)).mean()); ngal = int(((R.ext > 0.5) & ~G.masked.reindex(R.oid).values).groupby(R.oid).first().sum())
    return len(allc) * (30 / 3600) ** 2, frac_unmasked, ngal
def eff_fun(E, f, col):
    e = E[E.filt == f].sort_values("mag_lo"); x = ((e.mag_lo + e.mag_hi) / 2).values; y = e[col].values
    return lambda m: np.where(m > x[-1] + 0.25, 0.0, np.interp(m, x, y, left=y[:3].mean()))
rows = []; txt = []
for field in sys.argv[1:]:
    OUT = L.field_dir(field); F = L.FIELDS[field]; f1, f2 = F["filts"]; E = pd.read_csv(OUT + "/eff_filter.csv"); ep = pd.read_csv(OUT + "/epochs.csv")
    cells, fu, ngal = area_of(field); area = cells * fu
    p = {f: eff_fun(E, f, "eff") for f in (f1, f2)}; q = {f: eff_fun(E, f, "eff_z2") for f in (f1, f2)}
    mj = {(r.filt, int(r.epoch)): r.mjd for r in ep.itertuples()}; eps = {f: sorted(e for (ff, e) in mj if ff == f) for f in (f1, f2)}
    pairs = sorted(set((a, b) for f in (f1, f2) for i, a in enumerate(eps[f]) for b in eps[f][i + 1:]))
    t0 = np.arange(min(mj.values()) - 500, max(mj.values()) + 100.1, 2.0)
    for name, T, tr, td in (("baseline T=20000K rise 15d decline 30d", 2e4, 15.0, 30.0), ("cool T=12000K", 1.2e4, 15.0, 30.0), ("hot T=30000K", 3e4, 15.0, 30.0), ("fast rise 6.4d decline 5.2d", 2e4, 6.4, 5.2), ("slow rise 51.8d decline 86.5d", 2e4, 51.8, 86.5)):
        Z, LG, T0 = np.meshgrid(zg, lg, t0, indexing="ij"); nug = cc / 0.48e-4
        def flux(f, mjd):
            tau = (mjd - T0) / (1 + Z); lc = np.where(tau < 0, np.exp(-tau ** 2 * np.log(2) / tr ** 2), np.exp(-tau * np.log(2) / td)); nue = cc / (LAM[f] * 1e-4) * (1 + Z)
            Lnu = 10 ** LG / nug * planck(nue, T) / planck(nug, T) * lc
            return (1 + Z) * Lnu / (4 * np.pi * (np.interp(Z, zg, DL) * MPC) ** 2) / 1e-32          # nJy
        fl = {k: flux(k[0], v) for k, v in mj.items()}; best = np.zeros(Z.shape)
        for a, b in pairs:
            pr = {}
            for f in (f1, f2):
                if (f, a) in fl and (f, b) in fl:
                    with np.errstate(all="ignore"): m = 31.4 - 2.5 * np.log10(np.abs(fl[(f, b)] - fl[(f, a)]))
                    pr[f] = (p[f](m), q[f](m))
            if not pr: continue
            P1 = pr[f1][0] * pr[f2][0] if len(pr) == 2 else 0.0; nq = 1.0
            for f in pr: nq = nq * (1 - pr[f][1])
            best = np.maximum(best, 1 - (1 - P1) * nq)
        w = (dVdz * 0.02 / (1 + zg))[:, None, None] * (phi * 0.1)[None, :, None] * (2.0 / 365.25)
        Nz = (best * w).sum(axis=(1, 2)) * area; N = Nz.sum(); Nall = (w.sum(axis=(1, 2)) * area * len(t0))
        rows.append(dict(field=field, model=name, area_deg2=area, cells_deg2=cells, unmasked_frac=fu, n_galaxies=ngal, N_expected=N, N_z_lt_0p5=Nz[zg < 0.5].sum(), N_z_lt_1=Nz[zg < 1].sum(),
                         median_z=float(zg[np.searchsorted(np.cumsum(Nz) / max(N, 1e-30), 0.5)]), window_days=float(t0[-1] - t0[0]), N_occurring_z_lt_1_in_window=Nall[zg < 1].sum(),
                         control_time_days_Lg43_z0p3=float(best[np.argmin(abs(zg - 0.3)), np.argmin(abs(lg - 43.05))].sum() * 2.0), control_time_days_Lg44_z0p5=float(best[np.argmin(abs(zg - 0.5)), np.argmin(abs(lg - 44.05))].sum() * 2.0)))
        if name.startswith("baseline"): pd.DataFrame(dict(z=zg, N_per_bin=Nz, occurring_per_bin=Nall)).to_csv(L.WORK + "/expected/expected_z_%s.csv" % field, index=False)
    # per-galaxy cross-check (Yao et al.: 3.2e-5 per galaxy per year at 1e10 Msun), with the baseline control time at z = 0.3, L_g = 1e43
    b = rows[-5]; txt.append("%s: per-galaxy cross-check: %d galaxies x 3.2e-5 /yr x %.0f d control time (L_g 1e43 at z 0.3; baseline) = %.3f  [loose upper bound: it gives every sample galaxy, most of which are fainter, less massive and more distant, the 1e10 Msun rate and the z = 0.3 control time]" % (field, ngal, b["control_time_days_Lg43_z0p3"], ngal * 3.2e-5 * b["control_time_days_Lg43_z0p3"] / 365.25))
X = pd.DataFrame(rows); X.to_csv(L.WORK + "/expected/expected.csv", index=False)
with open(L.WORK + "/expected/expected.txt", "w") as fo:
    def w(s): print(s); fo.write(s + "\n")
    w(__doc__.split("Calculation")[1]); w(X.round(4).to_string(index=False))
    w("\nsum over fields, by model:"); w(X.groupby("model", sort=False)[["area_deg2", "n_galaxies", "N_expected", "N_z_lt_0p5", "N_z_lt_1"]].sum().round(4).to_string())
    for t in txt: w(t)
