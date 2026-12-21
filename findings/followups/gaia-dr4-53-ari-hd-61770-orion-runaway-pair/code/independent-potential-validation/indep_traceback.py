"""Independent validation of gaia-dr4-53-ari-hd-61770-orion-runaway-pair.

Re-derives the 53 Arietis + HD 61770 traceback convergence in a different
Milky Way potential (Miyamoto-Nagai disk + spherical logarithmic halo,
calibrated to v_c(8 kpc) = 232.3 km/s, nu(8) = 74 km/s/kpc) and with a
DOP853 integrator, independent of the parent finding's potential/integrator.
Inputs are the parent's candidate_and_controls.csv (verified against a fresh
Gaia DR4 TAP pull on 2026-12-19). Writes results.json next to this script.

Dependencies: numpy, scipy, galpy (pure-Python wheel; transform only).
Run:  python3 indep_traceback.py
"""
import csv, json, os, sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import numpy as np
from galpy.orbit import Orbit
from mwpot import calibrate, integrate_back, VEL

GALPY_KW = dict(radec=True, ro=8.0, vo=232.3, zo=0.020,
                solarmotion=[11.1, 12.24, 7.25])


def to_6d(ra, dec, plx, pmra, pmdec, rv):
    ra, dec, plx, pmra, pmdec, rv = map(float, (ra, dec, plx, pmra, pmdec, rv))
    o = Orbit([ra, dec, 1.0 / plx, pmra, pmdec, rv], **GALPY_KW)
    return np.array([float(o.x()), float(o.y()), float(o.z()),
                     float(o.vx()) * VEL, float(o.vy()) * VEL, float(o.vz()) * VEL])


def pair_traceback(pot, a, b, tmax=-12.0, nsteps=1201):
    sa = to_6d(a['ra_deg'], a['dec_deg'], a['parallax_mas'],
               a['pmra_masyr'], a['pmdec_masyr'], a['rv_kms'])
    sb = to_6d(b['ra_deg'], b['dec_deg'], b['parallax_mas'],
               b['pmra_masyr'], b['pmdec_masyr'], b['rv_kms'])
    ta, traja = integrate_back(pot, sa, tmax, nsteps=nsteps)
    tb, trajb = integrate_back(pot, sb, tmax, nsteps=nsteps)
    sep = np.linalg.norm(traja[:, :3] - trajb[:, :3], axis=1) * 1000.0
    i = int(np.argmin(sep))
    return sep[0], sep[i], ta[i], ta, sep


def main():
    rows = list(csv.DictReader(open(os.path.join(_HERE, 'candidate_and_controls.csv'))))
    by_pair = {}
    for r in rows:
        by_pair.setdefault(r['pair_id'], []).append(r)

    pot, ok, _ = calibrate()
    print(f"my potential: Md={pot.Md:.3e} vh={pot.vh:.1f} vc8={pot.vcirc(8.0):.1f} "
          f"nu8={pot.nu(8.0):.1f} ok={ok}\n")

    results = {'potential': {'Md_Msun': pot.Md, 'vh_kms': pot.vh,
                             'vc_8kpc_kms': pot.vcirc(8.0), 'nu_8kpc': pot.nu(8.0),
                             'a_kpc': pot.a, 'b_kpc': pot.b, 'rc_kpc': pot.rc},
               'pairs': {}}
    for pid, pair in by_pair.items():
        dnow, dmin, tmin, _, _ = pair_traceback(pot, pair[0], pair[1])
        print(f"{pid}: d_now={dnow:7.1f} pc  d_min={dmin:6.2f} pc @ t={tmin:6.2f} Myr")
        results['pairs'][pid] = {'d_now_pc': dnow, 'd_min_pc': dmin, 't_min_Myr': tmin}
        # forward-time null: minimum separation over +12 Myr
        _, fmin, ftmin, _, _ = pair_traceback(pot, pair[0], pair[1], tmax=+12.0)
        results['pairs'][pid]['forward_d_min_pc'] = fmin
        results['pairs'][pid]['forward_t_min_Myr'] = ftmin
        print(f"    forward: d_min={fmin:7.1f} pc @ t=+{ftmin:5.2f} Myr (no future convergence)")

    # MC for the candidate pair: sample parallax/pmra/pmdec/rv from quoted errors
    print("\nMC (candidate pair, independent errors, 300 draws):")
    rng = np.random.default_rng(20261218)
    cand = by_pair['53_Ari+HD_61770']
    dmins = []
    for _ in range(300):
        draw = []
        for r in cand:
            d = dict(r)
            d['parallax_mas'] = rng.normal(float(r['parallax_mas']), float(r['parallax_error_mas']))
            d['pmra_masyr'] = rng.normal(float(r['pmra_masyr']), float(r['pmra_error_masyr']))
            d['pmdec_masyr'] = rng.normal(float(r['pmdec_masyr']), float(r['pmdec_error_masyr']))
            d['rv_kms'] = rng.normal(float(r['rv_kms']), float(r['rv_error_kms']))
            draw.append(d)
        _, dm, _, _, _ = pair_traceback(pot, draw[0], draw[1], nsteps=601)
        dmins.append(dm)
    dmins = np.array(dmins)
    mc = {'n_draws': 300, 'd_min_median_pc': float(np.median(dmins)),
          'P_lt_5pc': float(np.mean(dmins < 5)), 'P_lt_10pc': float(np.mean(dmins < 10)),
          'P_lt_15pc': float(np.mean(dmins < 15))}
    print(f"  d_min median={mc['d_min_median_pc']:.2f} pc  P(<5)={mc['P_lt_5pc']*100:.1f}%  "
          f"P(<10)={mc['P_lt_10pc']*100:.1f}%  P(<15)={mc['P_lt_15pc']*100:.1f}%")
    results['mc_candidate'] = mc

    with open(os.path.join(_HERE, 'results.json'), 'w') as f:
        json.dump(results, f, indent=2)
    print("\nwrote results.json")


if __name__ == '__main__':
    main()
