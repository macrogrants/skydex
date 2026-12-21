#!/usr/bin/env python3
"""Recompute the numbers quoted in the Fairall 0867 entry's claim and summary rows from the bundled CSVs.

Standard library only, no network. Inputs (this folder):
  neowise_w1w2.csv     WISE 2010 single epoch + 20 NEOWISE-R visits (3-star differential W1, W2)
  xray_fluxes.csv      XMM-Newton Slew (XMMSL1/2/3) and eROSITA DR1/DR2 0.2-2.3 keV fluxes
  spectral_inputs.csv  published 6dFGS (2004) / OzSSy1 (2023) line measurements as quoted in the program notes
Run from anywhere:  python3 -I findings/code/fairall-0867-changing-look-sy19-to-sy12/verify.py
Exit 0 and "ALL CHECKS PASS" only if every check passes.
"""
import csv
import datetime
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILS = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (("  " + detail) if detail else ""))
    if not ok:
        FAILS.append(name)


def rows(fn):
    with open(HERE / fn, newline="") as f:
        return list(csv.DictReader(f))


def mjd_date(m):
    return datetime.date(1858, 11, 17) + datetime.timedelta(days=int(math.floor(m)))


# Planck18 (flat LCDM, H0 = 67.66, Om0 = 0.30966, Tcmb0 = 2.7255 K, Neff = 3.046, one 0.06 eV neutrino)
H0, OM0, TCMB0, NEFF, M_NU_EV = 67.66, 0.30966, 2.7255, 3.046, 0.06
C_KM_S, G_SI, SIGMA_SB, C_SI, K_B, EV_J, MPC_M = 299792.458, 6.67430e-11, 5.670374419e-8, 299792458.0, 1.380649e-23, 1.602176634e-19, 3.0856775814913673e22


def dl_mpc(z, n=4000):
    h0_si = H0 * 1e3 / MPC_M
    rho_c = 3 * h0_si ** 2 / (8 * math.pi * G_SI)
    og0 = 4 * SIGMA_SB / C_SI ** 3 * TCMB0 ** 4 / rho_c
    nu_y = M_NU_EV * EV_J / (K_B * 0.7137658555036082 * TCMB0)

    def nu_rel(zz):
        y = nu_y / (1 + zz)
        return 0.22710731766 * NEFF / 3 * ((1 + (0.3173 * y) ** 1.83) ** (1 / 1.83) + 2)

    ode0 = 1 - OM0 - og0 * (1 + nu_rel(0.0))

    def ef(zz):
        zp = 1 + zz
        return math.sqrt(zp ** 3 * (og0 * (1 + nu_rel(zz)) * zp + OM0) + ode0)

    hs = z / n
    s = 1 / ef(0) + 1 / ef(z) + sum((4 if i % 2 else 2) / ef(i * hs) for i in range(1, n))
    return (1 + z) * C_KM_S / H0 * s * hs / 3


spec = {(r["quantity"], r["epoch"]): r for r in rows("spectral_inputs.csv")}
sv = lambda q, e, col="value": float(spec[(q, e)][col])

# --- summary row: redshift 0.0592, d_L = 274 Mpc
z = sv("redshift", "2004")
check("redshift rounds to 0.0592", f"{z:.4f}" == "0.0592", f"z={z}")
dl = dl_mpc(z)
check("d_L = 274 Mpc (Planck18)", round(dl) == 274, f"d_L={dl:.1f} Mpc")

# --- summary row: spectral shift 2004 -> 2023
d04, d23 = mjd_date(sv("mjd_6dFGS", "2004")), mjd_date(sv("mjd_WiFeS", "2023"))
check("6dFGS epoch is 2004-09-04", d04.isoformat() == "2004-09-04", d04.isoformat())
check("WiFeS/OzSSy1 epoch is 2023-08-09", d23.isoformat() == "2023-08-09", d23.isoformat())
span = (d23 - d04).days / 365.25
check("baseline is 18.9 yr", round(span, 1) == 18.9, f"{span:.2f} yr")

# --- Halpha_br/Halpha_nr 2.16 -> 21.7 (~10x)
r04 = sv("EW_Halpha_broad", "2004") / sv("EW_Halpha_narrow", "2004")
r23 = sv("EW_Halpha_broad", "2023") / sv("EW_Halpha_narrow", "2023")
e04 = r04 * math.hypot(sv("EW_Halpha_broad", "2004", "error") / sv("EW_Halpha_broad", "2004"),
                       sv("EW_Halpha_narrow", "2004", "error") / sv("EW_Halpha_narrow", "2004"))
check("Halpha_br/Halpha_nr 2004 = 2.16", f"{r04:.2f}" == "2.16", f"{r04:.3f} +/- {e04:.2f}")
check("Halpha_br/Halpha_nr 2023 = 21.7", f"{r23:.1f}" == "21.7", f"{r23:.2f}")
check("ratio change is ~10x", round(r23 / r04) == 10, f"{r23 / r04:.2f}x")

# --- broad Halpha luminosity rise ~8.3x (claim). Recomputed from the two quoted log L values.
dex = sv("logL_Halpha_broad", "2023") - sv("logL_Halpha_broad", "2004")
lum = 10 ** dex
check("broad Halpha luminosity rise is ~8.3x (+0.92 dex)", f"{lum:.1f}" == "8.3" and f"{dex:.2f}" == "0.92",
      f"{dex:.3f} dex = {lum:.2f}x (2004 value is approximate, +/-{sv('logL_Halpha_broad', '2004', 'error'):.2f} dex)")

# --- broad Hbeta / [O III]: 2004 3-sigma limit (program's own fixed-width Gaussian fit to the 6dFGS spectrum) vs 2023 (OzSSy1)
ul04 = sv("Hbeta_br_over_OIII", "2004") + 3 * sv("Hbeta_br_over_OIII", "2004", "error")
r23b = 10 ** (sv("logL_Hbeta_br", "2023") - sv("logL_OIII5007", "2023"))
check("2004 broad Hbeta/[O III] 3-sigma upper limit is 0.448", f"{ul04:.3f}" == "0.448", f"{ul04:.4f}")
check("2023 broad Hbeta/[O III] is 3.29", f"{r23b:.2f}" == "3.29", f"{r23b:.4f}")
check("Hbeta/[O III] rise is >7.3x vs the 3-sigma limit", f"{r23b / ul04:.1f}" == "7.3", f"{r23b / ul04:.2f}x")

# --- W2 surge, 2014-2024
nw = [r for r in rows("neowise_w1w2.csv") if r["instrument"] == "NEOWISE-R"]
check("20 NEOWISE-R visits", len(nw) == 20, str(len(nw)))
w2 = [(float(r["mjd"]), float(r["w2_mag"])) for r in nw]
faint, bright = max(w2, key=lambda t: t[1]), min(w2, key=lambda t: t[1])
check("faintest W2 is the Oct 2014 visit", mjd_date(faint[0]).isoformat()[:7] == "2014-10", f"{mjd_date(faint[0])} W2={faint[1]:.3f}")
check("brightest W2 is the Apr 2024 visit", mjd_date(bright[0]).isoformat()[:7] == "2024-04", f"{mjd_date(bright[0])} W2={bright[1]:.3f}")
surge = faint[1] - bright[1]
check("W2 surge 2014-2024 is 1.17 mag", f"{surge:.2f}" == "1.17", f"{surge:.3f} mag")
near = lambda lo, hi: [v for m, v in w2 if lo <= m <= hi]
check("W2 dip 2020-2022 is 11.32", f"{max(near(59600, 59900)):.2f}" in ("11.32",), f"{max(near(59600, 59900)):.3f}")
wise10 = [r for r in rows("neowise_w1w2.csv") if r["instrument"] == "WISE_2010"][0]
check("WISE 2010 W2 = 11.16", abs(float(wise10["w2_mag"]) - 11.16) < 0.006, wise10["w2_mag"])

# --- X-ray: eRASS:1 / XMMSL (2011) = 3.51x, 1.4-1.6x vs 2010
xr = {(r["instrument"], r["date_start"]): r for r in rows("xray_fluxes.csv")}
f = lambda k: float(xr[k]["flux_cgs"])
e = lambda k: float(xr[k]["flux_err_cgs"])
ero = ("eROSITA_DR1_eRASS1", "2020-04")
for k in xr:
    if xr[k]["mjd"]:
        dd = mjd_date(float(xr[k]["mjd"])).isoformat()
        check(f"date of {k[0]} {k[1]} matches MJD", dd.startswith(k[1]), dd)
x11 = ("XMMSL1/2/3", "2011-10-13")
ratio11 = f(ero) / f(x11)
sig11 = (f(ero) - f(x11)) / math.hypot(e(ero), e(x11))
check("eRASS:1 / XMMSL 2011 = 3.51x", f"{ratio11:.2f}" == "3.51", f"{ratio11:.3f}x ({sig11:.2f} sigma)")
r10 = [f(ero) / f(("XMMSL1/2/3", d)) for d in ("2010-04-02", "2010-09-21")]
check("eRASS:1 is 1.4-1.6x above 2010 XMMSL", f"{min(r10):.1f}" == "1.4" and f"{max(r10):.1f}" == "1.6",
      f"{min(r10):.2f}-{max(r10):.2f}x")
check("2010 XMMSL fluxes 1.50 and 1.76e-12", abs(f(("XMMSL1/2/3", "2010-04-02")) * 1e12 - 1.50) < 0.006 and abs(f(("XMMSL1/2/3", "2010-09-21")) * 1e12 - 1.76) < 0.006)
check("2010 XMMSL flux errors round to 0.51 and 0.56", f"{e(('XMMSL1/2/3', '2010-04-02')) * 1e12:.2f}" == "0.51" and f"{e(('XMMSL1/2/3', '2010-09-21')) * 1e12:.2f}" == "0.56",
      f"{e(('XMMSL1/2/3', '2010-04-02')) * 1e12:.3f}, {e(('XMMSL1/2/3', '2010-09-21')) * 1e12:.3f}")
# --- claim: X-ray variability spanning 2010-2021 (XMMSL 2010 ... end of the eROSITA DR2 window, 2021-06)
yr = [int(r["date_start"][:4]) for r in xr.values()] + [int(r["date_end"][:4]) for r in xr.values() if r["date_end"]]
check("X-ray coverage spans 2010-2021", (min(yr), max(yr)) == (2010, 2021), f"{min(yr)}-{max(yr)}")

print("ALL CHECKS PASS" if not FAILS else f"{len(FAILS)} CHECK(S) FAILED: {FAILS}")
sys.exit(1 if FAILS else 0)
