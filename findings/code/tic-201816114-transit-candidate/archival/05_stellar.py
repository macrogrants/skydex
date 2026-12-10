"""D11 step 5: stellar parameters from the Gaia DR4 parallax and 2MASS Ks (IRSA), with the neighbour's light removed.
 - Ks flux split between target and neighbour with an approximate G-Ks(M_G) main-sequence relation (Pecaut & Mamajek 2013 table
   values, interpolated); only the flux RATIO uses it.
 - Mass: Mann et al. 2019 (ApJ 871, 63), M_Ks relation, 5th order, no [Fe/H] term. Radius: Mann et al. 2015 (ApJ 804, 64), eq. 4.
 - Main-sequence check: M_G of the star against the Gaia DR3 50-pc sample (parallax > 20 mas, parallax_over_error > 20,
   RUWE < 1.2) in a +-0.05 mag BP-RP window: how many magnitudes above the median, and the percentile.
 - Dilution of the TESS depth by the neighbour, bracketed between its G flux ratio and its Ks flux ratio.
Usage: 05_stellar.py   (writes stellar_<tic>.json for every star)"""
import json, numpy as np, csv, io, sys
from g1 import q
G4 = {"201816114": dict(plx=4.792816, eplx=0.02683, G=15.560991, BP=16.81553, RP=14.2809515, nG=17.856262, nplx=4.754196, sep=1.07),
      "24978854": dict(plx=4.493432, eplx=0.019555, G=15.117828, BP=16.16452, RP=14.069327),
      "154844593": dict(plx=3.865842, eplx=0.021235, G=15.19637, BP=16.169132, RP=14.176039, nG=19.418705, nplx=3.571398, sep=1.64)}
gk = lambda MG: float(np.interp(MG, [7.0, 8.2, 9.4, 10.2, 11.6, 13.5, 15.0], [2.6, 3.0, 3.35, 3.55, 4.0, 4.6, 5.2]))
def mann_mass(MK): x = MK - 7.5; return 10 ** (-0.642 - 0.208 * x - 8.43e-4 * x ** 2 + 7.87e-3 * x ** 3 + 1.42e-4 * x ** 4 - 2.13e-4 * x ** 5)
def mann_rad(MK): return 1.9515 - 0.3520 * MK + 0.01680 * MK ** 2
s, txt = q("SELECT bp_rp, phot_g_mean_mag+5*log10(parallax)-10 AS mg FROM gaiadr3.gaia_source WHERE parallax>20 AND parallax_over_error>20 AND ruwe<1.2 AND bp_rp BETWEEN 1.5 AND 3.2")
MS = np.array([[float(r["bp_rp"]), float(r["mg"])] for r in csv.DictReader(io.StringIO(txt))]) if s == 200 else None
print("MS sample", s, None if MS is None else len(MS))
for tic, g in G4.items():
    K = float(json.load(open(f"irsa_{tic}.json"))["fp_psc"][0]["k_m"]); eK = float(json.load(open(f"irsa_{tic}.json"))["fp_psc"][0]["k_msigcom"]); DM = 5 * np.log10(1000 / g["plx"]) - 5; MG = g["G"] - DM; o = dict(tic=tic, dist_pc=round(1000 / g["plx"], 1), M_G=round(MG, 2), bp_rp=round(g["BP"] - g["RP"], 2), Ks_2mass=K)
    fK = fG = 0.0
    if "nG" in g:
        MGn = g["nG"] - DM; fG = 10 ** (-0.4 * (g["nG"] - g["G"])); fK = 10 ** (-0.4 * ((MGn - gk(MGn)) - (MG - gk(MG)))); o.update(neighbour_M_G=round(MGn, 2), neighbour_flux_ratio_G=round(fG, 4), neighbour_flux_ratio_Ks_est=round(fK, 3),
            neighbour_mass_est=round(float(mann_mass(MGn - gk(MGn))), 2), proj_sep_au=round(g["sep"] * 1000 / g["plx"]))
        o["tess_dilution_bracket"] = [round(fG / (1 + fG), 4), round(fK / (1 + fK), 3)]          # fraction of the TESS light that is the neighbour's
        o["depth_on_neighbour_factor"] = [round((1 + fK) / fK, 1), round((1 + fG) / fG, 1)]      # multiply the TESS depth by this if the dip is on the neighbour
    MK = K - DM + 2.5 * np.log10(1 + fK); M = float(mann_mass(MK)); R = float(mann_rad(MK)); eM = M * np.hypot(0.03, 0.2 * np.hypot(eK, 0.03)); eR = R * 0.04
    o.update(M_Ks_target=round(MK, 2), M=round(M, 3), M_err=round(eM, 3), R=round(R, 3), R_err=round(eR, 3), rho_solar=round(M / R ** 3, 2), log_rho_err_dex=round(float(np.hypot(eM / M, 3 * eR / R) / np.log(10)), 3))
    if MS is not None:
        w = np.abs(MS[:, 0] - o["bp_rp"]) < 0.05; mg = MS[w, 1]; o.update(ms_n=int(w.sum()), ms_median_M_G=round(float(np.median(mg)), 2), mag_above_ms_median=round(float(np.median(mg) - MG), 2), ms_frac_brighter=round(float(np.mean(mg < MG)), 3), ms_p05_p95_M_G=[round(float(x), 2) for x in np.percentile(mg, [5, 95])])
    json.dump(o, open(f"stellar_{tic}.json", "w"), indent=1); print(json.dumps(o))
