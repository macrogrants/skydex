#!/usr/bin/env python3
"""Lensing-rate check for the Skydex candidate Roman J052226.92-692032.8 (follow-up, December 2026).

Run from the root of the Skydex repository:

    python3 findings/followups/roman-j052226-692032-hour-long-brightening/code/lensing-rate-check/rate_check.py

Needs numpy, scipy and pandas; about 15 minutes on a few cores (a uniform-disk magnification table, three 30000-step
Metropolis chains, rate integrals for four source solutions and two kinematic variants).  Reads two files of the parent entry,
findings/code/roman-j052226-692032-hour-long-brightening/{lightcurve.csv, eff_summary.csv}, and the attached
pbh_envelope_microlensing.csv.  Writes the numbers to --out (default: rate_check_rerun.json in the current directory);
results.json next to this script is the reference output.

1. Fit.  Point lens, linearly limb-darkened source (I(r) = 1 - G (1 - 1.5 sqrt(1 - r^2))), source flux fraction 1,
   constant baseline, PSF flux ratios with the empirical 1.415 % error, the exposures used by the parent's search within
   +-6 h of the pulse.  Parameters t0, t* = theta_*/mu_rel, rho = theta_*/theta_E, b = u0/rho, G, F0; flat priors.
2. Rates.  "Events like this one": a lens crossing the source disk with b <= b_max, rho and t* inside the 95 %
   intervals of the fit.  For one source star,
       Gamma = int dD_L n(D_L) 2 b_max theta_* D_L < v_perp 1[mu_rel in window] > 1[rho(M, D_L) in window],
   v_perp = v_L - (1 - x) v_obs - x v_src (x = D_L/D_S), projected on the sky.  Expected number = Gamma x T_eff,
   T_eff = (21.2 - 1.7) + (7.0 - 1.7) h (the two time series, minus the event length).
   Lenses: (halo) compact dark matter of one mass M, NFW halo with 0.4 GeV/cm^3 at the Sun, isotropic Maxwellian
   sigma = 156 km/s in the Galactic rest frame, fraction f = 1 or f = the microlensing envelope;
   (disk) unbound bodies that follow the disk stars (Zheng et al. 2001 disk shape, 0.05 Msun/pc^3 at the Sun, mean
   stellar mass 0.2237 Msun from a Kroupa 0.01-1 Msun IMF plus remnants of a 10 Gyr population), old-thin-disk
   kinematics (asymmetric drift 15 km/s, dispersions 35/25/20 km/s), mass function per star per dex
   (a) Sumi et al. 2023, 2.18 (M / 8 M_E)^-0.96, extrapolated below 0.33 M_E, (b) the same, flat per dex below
   0.33 M_E, (c) 1 per star per dex; (self) a white-dwarf companion: F x p_tr x T_eff / P with the parent's
   p_tr = 5.9e-4 to 9.2e-4 and P = 165-477 d.
   Sources: the parent's dwarf solutions (L0 0.102 Rsun at 733 pc, L1 0.0995 Rsun at 632 pc, M9 0.102 Rsun at
   808 pc; thin-disk kinematics) and an LMC star of the same angular radius (6.95 Rsun at 49.97 kpc, LMC proper motion
   (1.910, 0.229) mas/yr from Kallivayalil et al. 2013, internal dispersion 20 km/s).
3. Aside.  The parent's own efficiency table (eff_summary.csv, selection E, point-lens injections) gives the expected
   number of halo events on LMC stars for f = 1 per t_E bin; f95 = 3 / N if none of the survivors is LMC-star lensing;
   masses from t_E ~ 70 d sqrt(M / Msun) (a rough standard-halo scaling).
"""
import os, sys, json, csv, argparse, tempfile
import numpy as np, pandas as pd
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = "roman-j052226-692032-hour-long-brightening"

G_CGS = 6.674e-8; C_CGS = 2.998e10; MSUN = 1.989e33; RSUN = 6.957e10; PC = 3.0857e18
MEARTH = 3.0035e-6
KMS_TO_PC_PER_H = 1e5 * 3600.0 / PC
MASYR_PER_KMS_KPC = 1.0 / 4.74047
RA, DEC = 80.612182, -69.342433
T_EFF_H = (21.2 - 1.7) + (7.0 - 1.7)
SOURCES = [("L0 dwarf", 0.102, 733.0, "dwarf"), ("L1 dwarf", 0.0995, 632.0, "dwarf"), ("M9 dwarf", 0.102, 808.0, "dwarf"),
           ("LMC star with the same angular radius", None, 49970.0, "lmc")]
GAL = dict(R0=8.2, zsun=0.02, vsun=(11.1, 12.24 + 233.0, 7.25), rho_local_gev=0.4, rs=20.0, sigma_dm=156.0,
           rho_disk_local=0.05, hR=2.75, h1=0.156, h2=0.439, beta_disk=0.565, Rhole=1.0, mean_mass=0.2237,
           vc=233.0, v_asym=15.0, sig_disk=(35.0, 25.0, 20.0), mu_lmc=(1.910, 0.229), sig_lmc=20.0)
SUMI_Z, SUMI_A, SUMI_MMIN = 2.18, 0.96, 0.33 * MEARTH
SELF = dict(p_tr=(5.9e-4, 9.2e-4), P_d=(165.0, 477.0))


# ---------------------------------------------------------------- finite-source magnification (uniform disk)
def A_ps(u):
    u = np.asarray(u, float)
    return (u * u + 2.0) / (u * np.sqrt(u * u + 4.0))


def _arc_inside(r, u, rho):
    out = np.zeros_like(r)
    full = r <= rho - u
    out[full] = 2 * np.pi * r[full]
    part = (r > abs(u - rho)) & (r < u + rho)
    if u > 0:
        c = (r[part] ** 2 + u * u - rho * rho) / (2 * r[part] * u)
        out[part] = 2 * r[part] * np.arccos(np.clip(c, -1.0, 1.0))
    return out


def A_fs(u, rho, n=3000):
    """uniform-disk point-lens magnification: (1 / pi rho^2) int A_ps(r) L(r) dr over circles centred on the lens"""
    u = float(u); rho = float(rho)
    lo, hi = abs(u - rho), u + rho
    s = np.linspace(0, 1, n)
    r = lo + (hi - lo) * (0.5 - 0.5 * np.cos(np.pi * s))
    inner = 0.0
    if u < rho:
        r0 = (rho - u) * (0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, n)))[1:]
        inner = np.trapezoid(A_ps(r0) * 2 * np.pi * r0, r0) + 2 * np.pi * r0[0]
    rr = r[r > 0]
    return (inner + np.trapezoid(A_ps(rr) * _arc_inside(rr, u, rho), rr)) / (np.pi * rho * rho)


class Table:
    """bilinear table of log(A_fs - 1) on log10 rho in [-3, log10 30] (181) x log10 u in [-3, log10 60] (601)"""
    def __init__(self):
        path = os.path.join(tempfile.gettempdir(), "j052226_fs_table_181x601.npz")
        if os.path.exists(path):
            z = np.load(path); self.lr, self.lu, self.T = z["lr"], z["lu"], z["T"]; return
        print("building the uniform-disk table (about 2 minutes) ...", flush=True)
        self.lr = np.linspace(-3.0, np.log10(30.0), 181); self.lu = np.linspace(-3.0, np.log10(60.0), 601)
        T = np.empty((self.lr.size, self.lu.size))
        for i, l in enumerate(self.lr):
            rho = 10 ** l
            for j, m in enumerate(self.lu):
                u = 10 ** m
                T[i, j] = np.log(A_ps(u) - 1.0) if (u > rho + 60 and u > 30 * max(rho, 1.0)) else np.log(max(A_fs(u, rho) - 1.0, 1e-300))
        self.T = T; np.savez(path, lr=self.lr, lu=self.lu, T=T)

    def excess(self, u, rho):
        u, rho = np.broadcast_arrays(np.asarray(u, float), np.asarray(rho, float))
        lu = np.log10(np.clip(u, 1e-4, 1e4)); lr = np.log10(np.clip(rho, 10 ** self.lr[0], 10 ** self.lr[-1]))
        fi = (lr - self.lr[0]) / (self.lr[1] - self.lr[0]); fj = (lu - self.lu[0]) / (self.lu[1] - self.lu[0])
        i = np.clip(fi.astype(int), 0, self.lr.size - 2); j = np.clip(fj.astype(int), 0, self.lu.size - 2)
        a = fi - i; b = fj - j
        z = ((1 - a) * (1 - b) * self.T[i, j] + a * (1 - b) * self.T[i + 1, j] + (1 - a) * b * self.T[i, j + 1] + a * b * self.T[i + 1, j + 1])
        out = np.exp(z)
        small = rho < 10 ** self.lr[0]
        return np.where(small, A_ps(np.maximum(u, 1e-12)) - 1.0, out) if np.any(small) else out


# ---------------------------------------------------------------- fit
_S = np.linspace(0.0, 1.0, 49)
R_EDGE = np.sin(0.5 * np.pi * _S); R_MID = 0.5 * (R_EDGE[1:] + R_EDGE[:-1]); DR2 = np.diff(R_EDGE ** 2)


def A_ld(TAB, u, rho, G):
    I = 1.0 - G * (1.0 - 1.5 * np.sqrt(np.clip(1.0 - R_MID ** 2, 0.0, 1.0)))
    e = TAB.excess(u[:, None], (rho * R_EDGE[1:])[None, :])
    g = np.concatenate([np.zeros((u.size, 1)), R_EDGE[1:] ** 2 * (1.0 + e)], axis=1)
    return (np.diff(g, axis=1) * I).sum(axis=1) / (I * DR2).sum()


def model(TAB, p, t):
    t0, tstar_min, rho, b, G, F0 = p[:6]
    fs = p[6] if len(p) > 6 else 1.0
    tE = tstar_min / 60.0 / rho
    A = A_ld(TAB, np.sqrt((rho * b) ** 2 + ((t - t0) / tE) ** 2), rho, G)
    return F0 * (fs * A + 1.0 - fs)


def fit(TAB, lc_path, series="psf", fs_free=False, nstep=30000, seed=3):
    d = pd.read_csv(lc_path)
    d = d[(d.used_by_search == 1) & ((d.hours_since_first - 11.75).abs() < 6.0)]
    t = d.hours_since_first.values
    y = (d.psf_flux_ratio if series == "psf" else d.aper_flux_ratio).values
    s = (d.psf_err_empirical if series == "psf" else d.aper_err_empirical).values
    ok = np.isfinite(y); t, y, s = t[ok], y[ok], s[ok]
    def lnp(p):
        t0, ts, rho, b, G, F0 = p[:6]
        if not (10.5 < t0 < 13.0 and 5.0 < ts < 200.0 and 1.0 < rho < 20.0 and 0.0 <= b < 1.5 and 0.0 <= G <= 1.0):
            return -np.inf
        if fs_free and not (0.05 <= p[6] <= 1.0):
            return -np.inf
        r = (y - model(TAB, p, t)) / s
        return -0.5 * float(r @ r)
    p0 = np.array([11.75, 43.0, 4.4, 0.5, 0.5, 1.0] + ([0.8] if fs_free else []))
    lo = [10.5, 5, 1, 0, 0, 0.9] + ([0.05] if fs_free else []); hi = [13, 200, 20, 1.49, 1, 1.1] + ([1.0] if fs_free else [])
    best = least_squares(lambda p: (y - model(TAB, p, t)) / s, p0, bounds=(lo, hi), x_scale="jac")
    rng = np.random.default_rng(seed); p = best.x.copy(); k = p.size
    cov = np.diag((0.02 * np.maximum(np.abs(p), 0.05)) ** 2); lp = lnp(p); chain = np.empty((nstep, k)); acc = 0
    for i in range(nstep):
        if i > 2000 and i % 500 == 0:
            cov = np.cov(chain[i // 2:i].T) * (2.38 ** 2 / k) + 1e-12 * np.eye(k)
        q = rng.multivariate_normal(p, cov); lq = lnp(q)
        if np.log(rng.random()) < lq - lp:
            p, lp = q, lq; acc += 1
        chain[i] = p
    burn = chain[nstep // 4:]
    names = ["t0_h", "tstar_min", "rho", "b", "G_limb", "F0"] + (["fs"] if fs_free else [])
    q = [2.5, 16, 50, 84, 97.5]
    pct = {n: [float(x) for x in np.percentile(burn[:, j], q)] for j, n in enumerate(names)}
    pct["tE_min"] = [float(x) for x in np.percentile(burn[:, 1] / burn[:, 2], q)]
    tt = np.linspace(9.5, 14.0, 1801); pk, fw = [], []
    for j in rng.choice(len(burn), 400, replace=False):
        m = model(TAB, burn[j], tt) / burn[j, 5] - 1.0
        pk.append(m.max()); above = tt[m >= 0.5 * m.max()]; fw.append(above.max() - above.min())
    pct["peak_excess"] = [float(x) for x in np.percentile(pk, q)]
    pct["fwhm_h"] = [float(x) for x in np.percentile(fw, q)]
    const = float((((y - np.average(y, weights=s ** -2)) / s) ** 2).sum())
    return dict(series=series, fs_free=fs_free, n=int(t.size), chi2_best=float((best.fun ** 2).sum()), chi2_constant=const,
                acceptance=acc / nstep, percentiles_2p5_16_50_84_97p5=pct)


# ---------------------------------------------------------------- Galaxy
def radec_to_lb(ra, dec):
    R = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
                  [0.4941094278755837, -0.4448296299600112, 0.7469822444972189],
                  [-0.8676661490190047, -0.1980763734312015, 0.4559837761750669]])
    a, d = np.radians(ra), np.radians(dec)
    x = R @ np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
    return float(np.degrees(np.arctan2(x[1], x[0])) % 360), float(np.degrees(np.arcsin(x[2])))


class LOS:
    def __init__(self, l, b, n=200000, seed=11):
        self.l, self.b = np.radians(l), np.radians(b)
        L, B = self.l, self.b
        self.el = np.array([-np.sin(L), np.cos(L), 0.0]); self.eb = np.array([-np.sin(B) * np.cos(L), -np.sin(B) * np.sin(L), np.cos(B)])
        rng = np.random.default_rng(seed); self.ZL = rng.standard_normal((n, 3)); self.ZS = rng.standard_normal((n, 3))
        self.vO = np.array(GAL["vsun"]); self.dmean = np.array([0.0, GAL["vc"] - GAL["v_asym"], 0.0]); self.dsig = np.array(GAL["sig_disk"])

    def xyz(self, D_kpc):
        return (-GAL["R0"] + D_kpc * np.cos(self.b) * np.cos(self.l), D_kpc * np.cos(self.b) * np.sin(self.l), GAL["zsun"] + D_kpc * np.sin(self.b))

    def rho_dm(self, D_pc):       # Msun / pc^3
        x, y, z = self.xyz(D_pc / 1e3); r = np.sqrt(x * x + y * y + z * z)
        s = lambda r: 1.0 / ((r / GAL["rs"]) * (1 + r / GAL["rs"]) ** 2)
        return GAL["rho_local_gev"] * 0.02633 * s(np.maximum(r, 1e-3)) / s(GAL["R0"])

    def n_star(self, D_pc):       # stars / pc^3
        x, y, z = self.xyz(D_pc / 1e3); R = np.sqrt(x * x + y * y)
        vert = (1 - GAL["beta_disk"]) / np.cosh(z / GAL["h1"]) ** 2 + GAL["beta_disk"] * np.exp(-np.abs(z) / GAL["h2"])
        rad = np.exp(-(R - GAL["R0"]) / GAL["hR"]) * (R > GAL["Rhole"])
        return GAL["rho_disk_local"] * rad * vert / GAL["mean_mass"]

    def set_lmc(self, DS_pc):
        eps = 1e-3
        l0, b0 = radec_to_lb(RA, DEC)
        l1, b1 = radec_to_lb(RA + GAL["mu_lmc"][0] * eps / np.cos(np.radians(DEC)), DEC + GAL["mu_lmc"][1] * eps)
        mul = ((l1 - l0 + 180) % 360 - 180) * np.cos(np.radians(b0)) / eps; mub = (b1 - b0) / eps
        self.v_lmc = self.vO + 4.74047 * DS_pc / 1e3 * (mul * self.el + mub * self.eb)

    def vperp(self, x, lens, src):
        vS = (self.v_lmc + GAL["sig_lmc"] * self.ZS) if src == "lmc" else (self.dmean + self.dsig * self.ZS)
        vL = GAL["sigma_dm"] * self.ZL if lens == "halo" else self.dmean + self.dsig * self.ZL
        v = vL - (1 - x) * self.vO - x * vS
        return np.hypot(v @ self.el, v @ self.eb)


def theta_E(M, DL, DS):
    return np.sqrt(4 * G_CGS * M * MSUN / C_CGS ** 2 * (1.0 / DL - 1.0 / DS) / PC)


def mass_for_rho(rho, th, DL, DS):
    return (th / rho) ** 2 * C_CGS ** 2 / (4 * G_CGS * (1.0 / DL - 1.0 / DS) / PC) / MSUN


def n_per_star(Mlo, Mhi, kind):
    if kind == "unit":
        return np.log10(Mhi / Mlo)
    M8 = 8 * MEARTH
    pl = lambda a, b: SUMI_Z / (SUMI_A * np.log(10)) * ((a / M8) ** -SUMI_A - (b / M8) ** -SUMI_A)
    if kind == "sumi_extrapolated":
        return pl(Mlo, Mhi)
    phi0 = SUMI_Z * (SUMI_MMIN / M8) ** -SUMI_A
    return phi0 * np.log10(np.clip(np.minimum(Mhi, SUMI_MMIN) / Mlo, 1.0, None)) + np.where(Mhi > SUMI_MMIN, pl(np.maximum(Mlo, SUMI_MMIN), Mhi), 0.0)


def envelope(M, env):
    m, f = env
    return float(np.exp(np.interp(np.log(M), np.log(m), np.log(f)))) if m.min() <= M <= m.max() else 1.0


def rates(los, name, R, DS, src, W, env):
    if R is None:
        R = 0.102 * DS / 733.0
    nD = 1500 if src == "lmc" else 600
    if src == "lmc":
        los.set_lmc(DS)
    th = R * RSUN / (DS * PC)
    mu_lo = th * 206264.806e3 / (W["tstar_min"][1] / 525960.0); mu_hi = th * 206264.806e3 / (W["tstar_min"][0] / 525960.0)
    D = np.linspace(DS / nD, DS * (1 - 0.5 / nD), nD); dD = D[1] - D[0]
    width = 2 * W["b_max"] * th * D
    vw = {"halo": np.empty(nD), "disk": np.empty(nD)}
    for i, DL in enumerate(D):
        for lens in vw:
            v = los.vperp(DL / DS, lens, src); mu = v * MASYR_PER_KMS_KPC / (DL / 1e3)
            vw[lens][i] = np.mean(v * ((mu >= mu_lo) & (mu <= mu_hi)))
    vmed = np.array([np.median(los.vperp(DL / DS, "halo", src)) * MASYR_PER_KMS_KPC / (DL / 1e3) for DL in (100.0, DS / 2)])
    Mg = np.geomspace(1e-12, 1e-6, 241); Nh = np.empty(Mg.size)
    for j, M in enumerate(Mg):
        rho = th / theta_E(M, D, DS); sel = (rho >= W["rho"][0]) & (rho <= W["rho"][1])
        Nh[j] = T_EFF_H * KMS_TO_PC_PER_H * np.sum(los.rho_dm(D) / M * dD * width * vw["halo"] * sel)
    fm = np.array([min(1.0, envelope(M, env)) for M in Mg])
    Mlo = mass_for_rho(W["rho"][1], th, D, DS); Mhi = mass_for_rho(W["rho"][0], th, D, DS)
    out = dict(source=name, R_rsun=R, D_S_pc=DS, theta_star_uas=th * 206264.806e6, mu_window_masyr=[mu_lo, mu_hi],
               halo_median_mu_masyr_at_100pc_and_half_DS=[float(v) for v in vmed],
               halo_f1_max=float(Nh.max()), halo_f1_argmax_Msun=float(Mg[Nh.argmax()]),
               halo_envelope_max=float((Nh * fm).max()), halo_envelope_argmax_Msun=float(Mg[(Nh * fm).argmax()]),
               halo_curve_M_Nf1_fmax=[[float(a), float(b), float(c)] for a, b, c in zip(Mg[::8], Nh[::8], fm[::8])])
    for kind in ("sumi_extrapolated", "sumi_flat_below_0.33ME", "unit"):
        nps = n_per_star(Mlo, Mhi, "sumi_flat" if kind.startswith("sumi_flat") else kind)
        out[f"disk_{kind}"] = float((T_EFF_H * KMS_TO_PC_PER_H * los.n_star(D) * nps * dD * width * vw["disk"]).sum())
    out["disk_needed_per_star_per_dex_for_N1"] = 1.0 / out["disk_unit"]
    out["self_lensing_per_unit_F"] = [SELF["p_tr"][0] * T_EFF_H / (SELF["P_d"][1] * 24), SELF["p_tr"][1] * T_EFF_H / (SELF["P_d"][0] * 24)]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="rate_check_rerun.json"); ap.add_argument("--nstep", type=int, default=30000)
    a = ap.parse_args()
    code = os.path.join("findings", "code", PARENT)
    TAB = Table()
    lc = os.path.join(code, "lightcurve.csv")
    fits = {"psf_fs1": fit(TAB, lc, "psf", False, a.nstep), "aper_fs1": fit(TAB, lc, "aper", False, a.nstep), "psf_fsfree": fit(TAB, lc, "psf", True, a.nstep)}
    for k, v in fits.items():
        Q = v["percentiles_2p5_16_50_84_97p5"]
        print(f"  {k}: rho {Q['rho'][2]:.2f} [{Q['rho'][0]:.2f}, {Q['rho'][4]:.2f}], t* {Q['tstar_min'][2]:.1f} min"
              + (f", fs {Q['fs'][2]:.2f} [{Q['fs'][0]:.2f}, {Q['fs'][4]:.2f}]" if "fs" in Q else ""), flush=True)
    f = fits["psf_fs1"]
    P = f["percentiles_2p5_16_50_84_97p5"]
    print(f"fit: chi2 {f['chi2_best']:.1f} / {f['n']} (constant {f['chi2_constant']:.1f}); rho {P['rho'][2]:.2f} [{P['rho'][0]:.2f}, {P['rho'][4]:.2f}], "
          f"t* {P['tstar_min'][2]:.1f} [{P['tstar_min'][0]:.1f}, {P['tstar_min'][4]:.1f}] min, b <= {P['b'][4]:.2f}", flush=True)
    W = dict(rho=(P["rho"][0], P["rho"][4]), tstar_min=(P["tstar_min"][0], P["tstar_min"][4]), b_max=P["b"][4])
    d = np.loadtxt(os.path.join(HERE, "pbh_envelope_microlensing.csv"), delimiter=",", comments="#", skiprows=6)
    env = (d[:, 0], d[:, 1])
    l, b = radec_to_lb(RA, DEC); los = LOS(l, b)
    res = dict(l_deg=l, b_deg=b, T_eff_h=T_EFF_H, fit=f, fit_variants=fits, windows=W, sources=[])
    th0 = 0.102 * RSUN / (733.0 * PC); mu0 = th0 * 206264.806e3 / (P["tstar_min"][2] / 525960.0)
    res["implied_L0"] = dict(theta_star_uas=th0 * 206264.806e6, theta_E_uas=th0 * 206264.806e6 / P["rho"][2], mu_rel_masyr=mu0,
                             lens=[dict(D_L_pc=DL, M_Msun=float(mass_for_rho(P["rho"][2], th0, DL, 733.0)),
                                        v_perp_kms=float(mu0 * DL / 1e3 / MASYR_PER_KMS_KPC)) for DL in (37.0, 100.0, 366.0, 660.0)])
    for name, R, DS, src in SOURCES:
        r = rates(los, name, R, DS, src, W, env); res["sources"].append(r)
        print(f"{name}: halo f=1 {r['halo_f1_max']:.1e} (M {r['halo_f1_argmax_Msun']:.1e}); halo f<=envelope {r['halo_envelope_max']:.1e}; "
              f"disk (Sumi extrapolated) {r['disk_sumi_extrapolated']:.1e}; N=1 needs {r['disk_needed_per_star_per_dex_for_N1']:.1e} bodies per star per dex; "
              f"self-lensing {r['self_lensing_per_unit_F'][0]:.1e}-{r['self_lensing_per_unit_F'][1]:.1e} x F", flush=True)
    sens = {}
    for tag, scale in (("dispersions_and_drift_x2", 2.0), ("dispersions_and_drift_x0.5", 0.5)):
        keep = (GAL["sig_disk"], GAL["v_asym"])
        GAL["sig_disk"] = tuple(scale * x for x in keep[0]); GAL["v_asym"] = scale * keep[1]
        los_s = LOS(l, b)
        r = rates(los_s, "L0 dwarf", 0.102, 733.0, "dwarf", W, env)
        sens[tag] = dict(disk_sumi_extrapolated=r["disk_sumi_extrapolated"], halo_envelope_max=r["halo_envelope_max"])
        GAL["sig_disk"], GAL["v_asym"] = keep
        print(f"kinematics {tag}: disk {r['disk_sumi_extrapolated']:.1e}, halo at envelope {r['halo_envelope_max']:.1e}", flush=True)
    res["kinematics_sensitivity_L0"] = sens
    aside = []
    for row in csv.DictReader(open(os.path.join(code, "eff_summary.csv"))):
        N = float(row["N_expected_f1_E"])
        if N > 0:
            lo, hi = map(float, row["tE_hours"].split("-")); M = (np.sqrt(lo * hi) / (70.0 * 24.0)) ** 2
            aside.append(dict(tE_h=row["tE_hours"], M_Msun=M, N_f1=N, f95_if_none=3.0 / N, envelope=envelope(M, env)))
    res["parent_efficiency_aside"] = aside
    json.dump(res, open(a.out, "w"), indent=1)
    print("written", a.out)


if __name__ == "__main__":
    main()
