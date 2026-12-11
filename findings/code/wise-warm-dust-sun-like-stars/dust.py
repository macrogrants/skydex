"""Dust amount, collision time and steady-state limit for each star, from the blackbody fit in excess.py.

Per star, with T the dust temperature, f = L_dust / L*, r the blackbody radius, L* and M* (Gaia FLAME mass):
- grain cross-section sigma = f 4 pi r^2, and the mass of that cross-section in grains of 10 um radius at
  3000 kg/m3, M = (4/3) rho a sigma, with the diameter of one body of that mass;
- optical depth of a ring of width dr = 0.5 r, tau = 2 f / (dr/r), and the collision time of its grains,
  t_c = t_orb / (4 pi tau) (Wyatt et al. 1999), with t_orb = r^1.5 M*^-0.5 yr;
- the steady-state limit of Wyatt et al. 2007 (ApJ 658, 569) eq. 20 with their fiducial belt
  (D_c = 2000 km, Q_D* = 200 J/kg, e = 0.05, dr/r = 0.5):
  f_max = 0.58e-9 r^(7/3) (dr/r) D_c^0.5 Q_D*^(5/6) e^(-5/3) M*^(-5/6) L*^(-0.5) / t_age[Myr],
  at the youngest age each star allows: the lower end of the FLAME range, the GALAH chemical-clock age minus
  its error, whichever is younger, and 10 Myr for a star with neither.

usage: python3 dust.py [RUN]    needs RUN/excess.json; writes RUN/dust.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import inputs

OUT = inputs.run_dir()
excess = json.loads((OUT / "excess.json").read_text())
AU, MOON, RHO, GRAIN = 1.495978707e11, 7.342e22, 3000.0, 10e-6
DR_R, D_C, Q_D, ECC = 0.5, 2000.0, 200.0, 0.05


def youngest_age_myr(e):
    g, clock = e["gaia_dr3"], ((e.get("galah") or {}).get("chemical_clock") or {})
    ages = [1000 * g["age_flame_lower"]] if g.get("age_flame_lower") else []
    if clock.get("Age") is not None:
        ages.append(1000 * (clock["Age"] - clock["e_Age"]))
    return (min(ages), "FLAME lower bound or GALAH clock minus 1 sigma") if ages else (10.0, "no age; 10 Myr floor")


result = {}
for sid in inputs.STARS:
    e = excess[sid]
    f, r, lum, mass = e["l_dust_over_l_star"], e["r_blackbody_au"], e["l_star_lsun"], e["gaia_dr3"]["mass_flame"]
    sigma = f * 4 * np.pi * (r * AU) ** 2
    m_grains = 4 / 3 * RHO * GRAIN * sigma
    tau = 2 * f / DR_R
    t_orb = r ** 1.5 / mass ** 0.5
    age, age_rule = youngest_age_myr(e)
    f_max = (0.58e-9 * r ** (7 / 3) * DR_R * D_C ** 0.5 * Q_D ** (5 / 6) * ECC ** (-5 / 3)
             * mass ** (-5 / 6) * lum ** -0.5 / age)
    result[sid] = {
        "label": e["label"], "t_dust_k": e["t_dust_k"], "f": f, "r_bb_au": r, "l_star_lsun": lum, "m_star_msun": round(mass, 3),
        "cross_section_au2": round(sigma / AU ** 2, 4), "mass_10um_grains_kg": float(f"{m_grains:.3g}"),
        "mass_10um_grains_moon": round(m_grains / MOON, 4),
        "equivalent_body_km": round((6 * m_grains / (np.pi * RHO)) ** (1 / 3) / 1e3),
        "tau_ring": round(tau, 4), "t_orbit_yr": round(t_orb, 3), "t_collision_yr": round(t_orb / (4 * np.pi * tau), 3),
        "age_used_myr": round(age, 1), "age_rule": age_rule, "f_max_wyatt2007": float(f"{f_max:.3g}"),
        "f_over_f_max": float(f"{f / f_max:.3g}")}
    print(sid, result[sid], flush=True)
(OUT / "dust.json").write_text(json.dumps(result, indent=1))
