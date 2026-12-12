#!/usr/bin/env python
"""Step 9 (LMC): expected number of events in this search for stated lens populations (INFERRED from models,
not measured).  Inputs: the efficiency table eff_E_star_hours.csv (catalogue-level efficiency, u0 uniform in
[0, 1]) and, if present, the image-level correction factor (imginj_summary.json).

Populations and assumptions, each from a paper that was opened (see LITERATURE.txt in the entry):
  H   Milky Way dark halo made of compact objects of one mass M, fraction f of the halo.
      Model S of Alcock et al. 2000 (ApJ 542, 281; astro-ph/0001272): rho(r) = rho0 (R0^2 + a^2) / (r^2 + a^2),
      rho0 = 0.0079 Msun/pc3, R0 = 8.5 kpc, a = 5 kpc, isotropic Maxwellian velocities of 155 km/s (1-D rms).
      Source at 50 kpc towards l = 280.5, b = -32.9.  Motion of the observer and of the source is neglected.
      Checks against the literature: the optical depth must come out near 4.7e-7 (Alcock et al. 2000; Tisserand
      et al. 2007, A&A 469, 387, eq. 2) and the mean Einstein-diameter crossing time near 130 sqrt(M/Msun) days
      (Alcock et al. 1998, ApJ 499, L9, eq. 1, quoting Griest 1991).
  S   Known stellar lenses (Milky Way disc and the LMC itself): measured optical depth (0.121 +- 0.037)e-7 and
      event rate (0.74 +- 0.25)e-7 per star per year (Mroz et al. 2024, ApJS 273, 4; arXiv:2403.02398); their
      events last tens to hundreds of days, far outside the window of this search, so the number is given as an
      upper bound at efficiency 1.
For H: dGamma = (f rho / M) 2 rE v_perp Ds dx, rE^2 = 4 G M Ds x (1 - x) / c^2 (Tisserand et al. 2007, eq. 1 and
the text above it), v_perp from the two-dimensional Maxwellian, tE = rE / v_perp; the expected number is
sum over (x, v) of dGamma x efficiency(tE) x searched star-hours.  The efficiency is interpolated in log tE
between the bin centres of the measured table and is zero outside 0.02 to 30 h.
Finite source: rho_s = R_star x / rE (source radius projected on the lens plane over the Einstein radius); the
point-source efficiency is used where rho_s <= 1 and set to ZERO where rho_s > 1 (conservative), for an assumed
source radius of 1.5 solar radii (and 1.0, 3.0 for comparison).
Outputs (work/lmcshort/results/): lens_expect.csv, lens_expect.txt
"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK
RES = os.path.join(WORK, "results")
if os.environ.get("LMCSHORT_RES"): RES = os.environ["LMCSHORT_RES"]
G = 6.674e-11; c = 2.998e8; MS = 1.989e30; PC = 3.0857e16; RS = 6.957e8; ME = 5.972e24; MMOON = 7.342e22; MJ = 1.898e27
DS = 50000.0; L, B = np.radians(280.5), np.radians(-32.9); R0 = 8500.0; A = 5000.0; RHO0 = 0.0079; SIG = 155.0

T = pd.read_csv(os.path.join(RES, "eff_E_star_hours.csv"))
lo = T.tE_h.str.split("-").str[0].astype(float); hi = T.tE_h.str.split("-").str[1].astype(float); T["tE_mid_h"] = np.sqrt(lo * hi)
SC = pd.read_csv(os.path.join(RES, "star_counts.csv"))
E_raw = float(SC.star_hours.sum())
corr = 1.0; corr_note = "no image-level correction applied"
fj = os.path.join(RES, "imginj_summary.json")
if os.path.exists(fj):
    J = json.load(open(fj)); corr = float(J["image_over_catalogue_including_vetting"]); corr_note = f"multiplied by the image-level / catalogue-level factor {corr:.3f} (selection and pixel vetting, {J['n_events']} paired events)"
# efficiency-weighted star-hours per star-hour, as a function of log tE
eff_frac = (T.eff_star_hours / E_raw).values * corr
def eff(tE_h):
    lt = np.log10(np.clip(tE_h, 1e-9, None))
    e = np.interp(lt, np.log10(T.tE_mid_h.values), eff_frac, left=0.0, right=0.0)
    return np.where((tE_h >= lo.min()) & (tE_h <= hi.max()), np.interp(lt, np.log10(T.tE_mid_h.values), eff_frac), 0.0)

x = (np.arange(4000) + 0.5) / 4000; dx = 1.0 / 4000
d = x * DS
X = R0 - d * np.cos(B) * np.cos(L); Y = d * np.cos(B) * np.sin(L); Z = d * np.sin(B)
rho = RHO0 * (R0 ** 2 + A ** 2) / (X ** 2 + Y ** 2 + Z ** 2 + A ** 2)                 # Msun / pc3
tau = float(4 * np.pi * G * MS / c ** 2 / PC * DS ** 2 * (rho * x * (1 - x)).sum() * dx)
# transverse speed: 2-D Maxwellian with 1-D rms SIG; rate weights v p(v) dv
v = (np.arange(600) + 0.5) / 600 * 6 * SIG; dv = v[1] - v[0]
pv = v / SIG ** 2 * np.exp(-v ** 2 / (2 * SIG ** 2)) * dv


def halo(M, Rstar=1.5):
    """per-star rate (per year), mean Einstein time (h), expected events for f = 1 (point source; finite-source cut)."""
    rE = np.sqrt(4 * G * M * MS * DS * PC * x * (1 - x)) / c                      # m
    dG = (rho[:, None] / (M * MS) * MS / PC ** 3) * 2 * rE[:, None] * (v[None, :] * 1e3) * pv[None, :] * DS * PC * dx      # events / s per (x, v) cell
    tE = rE[:, None] / (v[None, :] * 1e3) / 3600.0                                # h
    rate = dG.sum() * 3.156e7
    e = eff(tE)
    rho_s = (Rstar * RS * x / rE)[:, None] * np.ones_like(tE)
    n_pt = float((dG * 3600.0 * e).sum() * E_raw)
    n_fs = float((dG * 3600.0 * e * (rho_s <= 1.0)).sum() * E_raw)
    return rate, float((dG * tE).sum() / dG.sum()), n_pt, n_fs, float((dG * (rho_s <= 1.0)).sum() / dG.sum())


rows = []
for M in 10 ** np.arange(-11.0, -1.75, 0.25):
    rate, tEm, n_pt, n_fs, f_ok = halo(M)
    r = dict(M_Msun=M, M_Mearth=M * MS / ME, rate_per_star_per_yr_f1=rate, mean_tE_h=tEm, mean_that_over_sqrtM_days=2 * tEm / 24 / np.sqrt(M),
             frac_rate_rho_below_1_R1p5=f_ok, N_point_source_f1=n_pt, N_finite_cut_R1p5_f1=n_fs)
    for R in (1.0, 3.0): r[f"N_finite_cut_R{R:g}_f1"] = halo(M, R)[3]
    r["f_95_point_source"] = 3.0 / n_pt if n_pt > 0 else np.inf
    r["f_95_finite_cut_R1p5"] = 3.0 / n_fs if n_fs > 0 else np.inf
    rows.append(r)
H = pd.DataFrame(rows); H.to_csv(os.path.join(RES, "lens_expect.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda q: f"{q:.3g}")
gam_s = 0.74e-7; e_gam = 0.25e-7
out = [__doc__.split("Outputs")[0],
       f"raw exposure {E_raw:.4g} star-hours = {E_raw / 8766:.0f} star-years; efficiency: {corr_note}",
       f"CHECK optical depth of model S towards the LMC computed here: {tau:.3g} (literature 4.7e-7)",
       f"CHECK mean Einstein-diameter crossing time computed here: {H.mean_that_over_sqrtM_days.iloc[0]:.0f} sqrt(M/Msun) days (literature about 130)",
       "", "Population H, halo entirely of objects of mass M (f = 1): expected events in this search, and the halo fraction excluded at 95 percent (3.0 events) IF the search is a null:",
       H.to_string(index=False), "",
       f"best mass: {H.M_Msun[H.N_finite_cut_R1p5_f1.idxmax()]:.2g} Msun with {H.N_finite_cut_R1p5_f1.max():.2f} expected events (finite-source cut, 1.5 Rsun); point source {H.N_point_source_f1.max():.2f} at {H.M_Msun[H.N_point_source_f1.idxmax()]:.2g} Msun",
       "", f"Population S, known stellar lenses: rate {gam_s:.2e} +- {e_gam:.1e} per star per year x {E_raw / 8766:.0f} star-years = {gam_s * E_raw / 8766:.1e} events even at efficiency 1; "
       "their Einstein times (tens to hundreds of days) are outside the search window, so the expected number is below this bound.",
       f"for scale: Moon {MMOON / MS:.2e} Msun, Earth {ME / MS:.2e} Msun, Jupiter {MJ / MS:.2e} Msun"]
open(os.path.join(RES, "lens_expect.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out[1:]))
