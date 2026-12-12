"""Channel A step 6: blackbody temperature and fractional luminosity of the excess, with Monte Carlo uncertainties.
Excess fluxes E3 = F3 - F3p, E4 = F4 - F4p (Jy; W1-anchored photosphere). One blackbody: E_nu = Omega * B_nu(T).
T from E4/E3 (band-centre wavelengths 11.56 and 22.09 micron, no colour correction: stated limitation, about 10 percent
in flux for T < 200 K in W3). f = L_IR / L_star with L_IR = 4 pi d^2 * Omega * sigma T^4 / pi and L_star from Gaia:
M_G, a bolometric correction BC_G(Teff) (Teff from teff_gspphot, else from BP-RP with the Mamajek-like relation below),
no extinction correction (stated). If only one band has a >3 sigma excess the temperature is a limit and f is given for
T = 150, 300 and 600 K. Errors: 2000 draws of F3, F4 (catalogue errors), photosphere (s_cal) and parallax.
usage: a12_dustfit.py <table with source_id/name, F3,e3,F3p,F4,e4,F4p,parallax,parallax_over_error,phot_g_mean_mag,bp_rp,teff_gspphot> <out.csv>"""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT
h, c, kB, sig = 6.62607e-34, 2.99792e8, 1.380649e-23, 5.670374e-8; L3, L4 = 11.56e-6, 22.09e-6; PC = 3.0857e16; LSUN = 3.828e26
def B(lam, T): nu = c / lam; return 2 * h * nu ** 3 / c ** 2 / np.expm1(np.clip(h * nu / kB / T, 1e-9, 700))
Tg = np.geomspace(30, 2000, 600); ratio_g = B(L4, Tg) / B(L3, Tg)     # decreasing with T
def T_from_ratio(r): return np.interp(r, ratio_g[::-1], Tg[::-1], left=np.nan, right=np.nan)
def teff_from_color(x):   # rough dwarf relation, BP-RP -> Teff (K); used only when teff_gspphot is missing
    return np.interp(x, [0.0, 0.3, 0.6, 0.8, 1.0, 1.3, 1.8, 2.2, 2.6, 3.0, 3.6], [9700, 7500, 6300, 5800, 5300, 4700, 4000, 3700, 3450, 3250, 3000])
def bc_g(T):              # rough BC_G(Teff) for dwarfs/giants (mag); G-band bolometric correction
    return np.interp(T, [3000, 3250, 3500, 3750, 4000, 4500, 5000, 5800, 6500, 7500, 9700], [-2.6, -2.0, -1.5, -1.1, -0.8, -0.45, -0.25, 0.08, 0.1, 0.05, -0.2])
def fit(r, cal, n=2000, rng=np.random.default_rng(1)):
    F3 = r.F3 + rng.normal(0, r.e3, n); F4 = r.F4 + rng.normal(0, r.e4, n); p3 = r.F3p * (1 + rng.normal(0, cal["3"], n)); p4 = r.F4p * (1 + rng.normal(0, cal["4"], n))
    E3, E4 = F3 - p3, F4 - p4; plx = r.parallax * (1 + rng.normal(0, 1.0 / r.parallax_over_error, n)); d = 1000.0 / np.clip(plx, 1e-3, None) * PC
    Teff = r.teff_gspphot if np.isfinite(r.teff_gspphot) else float(teff_from_color(r.bp_rp)); MG = r.phot_g_mean_mag + 5 * np.log10(np.clip(plx, 1e-3, None) / 100.0); Ls = LSUN * 10 ** (-0.4 * (MG + bc_g(Teff) - 4.74))
    out = dict(Teff_used=Teff, Lstar_Lsun=float(np.median(Ls) / LSUN), E3_mJy=1e3 * (r.F3 - r.F3p), E3_err_mJy=1e3 * float(np.std(E3)), E4_mJy=1e3 * (r.F4 - r.F4p), E4_err_mJy=1e3 * float(np.std(E4)))
    s3 = out["E3_mJy"] / out["E3_err_mJy"]; s4 = out["E4_mJy"] / out["E4_err_mJy"]; out["E3_snr"] = s3; out["E4_snr"] = s4
    def fl(E, lam, T, dd=None, LL=None): dd = d if dd is None else dd; LL = Ls if LL is None else LL; Om = E * 1e-26 / B(lam, T); return 4 * np.pi * dd ** 2 * Om * sig * T ** 4 / np.pi / LL
    if s3 > 3 and s4 > 3:
        ok = (E3 > 0) & (E4 > 0); T = T_from_ratio(E4[ok] / E3[ok]); g = np.isfinite(T); f = fl(E4[ok][g], L4, T[g], d[ok][g], Ls[ok][g])
        if g.sum() > 200:
            q = np.percentile(T[g], [16, 50, 84]); out.update(T_bb=q[1], T_lo=q[0], T_hi=q[2]); q = np.percentile(f, [16, 50, 84]); out.update(f_IR=q[1], f_lo=q[0], f_hi=q[2], fit="two-band")
            return out
    if s3 > 3 and not s4 > 3:    # W4 limit: E4 < E4 + 3 sigma -> T > Tmin
        up = max(out["E4_mJy"], 0) + 3 * out["E4_err_mJy"]; out["T_lo"] = float(T_from_ratio(up / out["E3_mJy"])); out["fit"] = "W3 only (T lower limit from W4 3-sigma limit)"
        for T in (300, 600, 1000): out["f_IR_T%d" % T] = float(np.median(fl(E3, L3, T)))
    elif s4 > 3:
        up = max(out["E3_mJy"], 0) + 3 * out["E3_err_mJy"]; out["T_hi"] = float(T_from_ratio(out["E4_mJy"] / up)); out["fit"] = "W4 only (T upper limit from W3 3-sigma limit)"
        for T in (60, 100, 150): out["f_IR_T%d" % T] = float(np.median(fl(E4, L4, T)))
    else: out["fit"] = "no band above 3 sigma after Monte Carlo"
    return out
if __name__ == "__main__":
    T = pd.read_csv(sys.argv[1]); cal = json.load(open(OUT + "/calib.json"))["cal"]; R = []
    for r in T.itertuples():
        o = fit(r, cal); o["id"] = getattr(r, "name", None) or str(getattr(r, "source_id", "")); R.append(o)
    R = pd.DataFrame(R); R.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 300); print(R.round(4).to_string(index=False))
