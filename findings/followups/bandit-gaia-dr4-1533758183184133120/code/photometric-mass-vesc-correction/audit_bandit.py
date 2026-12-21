"""Independent audit of bandit-gaia-dr4-1533758183184133120 (Gaia DR4 1533758183184133120).

Recomputes the wide-binary boundness claim from a fresh gaiadr4.gaia_source
TAP pull (2026-12-19): parallax agreement, proper-motion agreement,
projected separation, relative transverse velocity, and the escape-speed
ratio. Tests the finding's reported v_esc = 1.058 km/s against photometric
masses. Writes results.json next to this script.

Run:  python3 audit_bandit.py
"""
import csv, json, math, os

_HERE = os.path.dirname(os.path.abspath(__file__))

G = 6.6743e-11          # m^3 kg^-1 s^-2
MSUN = 1.9885e30        # kg
AU_M = 1.495978707e11   # m


def load():
    rows = {}
    for r in csv.DictReader(open(os.path.join(_HERE, 'bandit_tap.csv'))):
        rows[r['source_id']] = {k: (float(v) if v not in ('', None) else None)
                                for k, v in r.items() if k != 'source_id'}
    return rows


def sep_arcsec(a, b):
    dra = (a['ra'] - b['ra']) * 3600.0 * math.cos(math.radians(b['dec']))
    ddec = (a['dec'] - b['dec']) * 3600.0
    return math.hypot(dra, ddec)


def sigma_diff(x1, e1, x2, e2):
    return abs(x1 - x2) / math.hypot(e1, e2)


def main():
    s = load()
    C = s['1533758183184133120']          # candidate
    A = s['1533758178889147008']          # host A
    B = s['1533758183183664256']          # host B

    d_pc = 1000.0 / C['parallax']
    res = {'distance_pc': d_pc,
           'parallax_sigma_vs_A': sigma_diff(C['parallax'], C['parallax_error'],
                                             A['parallax'], A['parallax_error']),
           'parallax_sigma_vs_B': sigma_diff(C['parallax'], C['parallax_error'],
                                             B['parallax'], B['parallax_error']),
           'separation_arcsec_vs_A': sep_arcsec(C, A),
           'separation_arcsec_vs_B': sep_arcsec(C, B)}

    near = 'B' if res['separation_arcsec_vs_B'] < res['separation_arcsec_vs_A'] else 'A'
    host = B if near == 'B' else A
    res['nearer_host'] = near
    res['separation_arcsec'] = res[f'separation_arcsec_vs_{near}']
    res['separation_AU'] = res['separation_arcsec'] * d_pc

    dmu = math.hypot(C['pmra'] - host['pmra'], C['pmdec'] - host['pmdec'])
    res['dmu_mas_per_yr'] = dmu
    res['v_rel_kms'] = 4.74047 * dmu * d_pc / 1000.0

    # mass implied by the finding's reported v_esc = 1.058 km/s at its 5038 AU
    r_m = 5038.0 * AU_M
    res['implied_mass_Msun_from_finding_vesc'] = (1058.0 ** 2 * r_m / (2 * G)) / MSUN

    # photometric masses from absolute G magnitude (rough MLR anchors)
    def absG(star):
        return star['phot_g_mean_mag'] - 5 * math.log10(d_pc / 10.0)
    res['absG'] = {'C': absG(C), 'A': absG(A), 'B': absG(B)}
    # M_G ~0.5 -> ~1.0 Msun (G dwarf); M_G ~10.9 -> ~0.22; M_G ~11.8 -> ~0.17
    phot_mass = {'C': 1.0, 'A': 0.22, 'B': 0.17}
    res['photometric_mass_Msun'] = phot_mass
    res['photometric_total_Msun'] = sum(phot_mass.values())
    r_m2 = res['separation_AU'] * AU_M
    res['v_esc_photometric_kms'] = math.sqrt(2 * G * res['photometric_total_Msun'] * MSUN / r_m2) / 1000.0
    res['v_rel_over_v_esc_photometric'] = res['v_rel_kms'] / res['v_esc_photometric_kms']
    res['v_rel_over_v_esc_finding'] = 0.585 / 1.058

    with open(os.path.join(_HERE, 'results.json'), 'w') as f:
        json.dump(res, f, indent=2)

    print(f"distance (C parallax): {d_pc:.1f} pc")
    print(f"parallax agreement: {res['parallax_sigma_vs_A']:.2f} sigma vs A, "
          f"{res['parallax_sigma_vs_B']:.2f} sigma vs B")
    print(f"separation: {res['separation_arcsec']:.2f} arcsec = {res['separation_AU']:.0f} AU "
          f"(nearer host {near})")
    print(f"dmu = {dmu:.3f} mas/yr -> v_rel = {res['v_rel_kms']:.3f} km/s")
    print(f"finding v_esc=1.058 km/s @ 5038 AU implies M_tot = "
          f"{res['implied_mass_Msun_from_finding_vesc']:.2f} Msun")
    print(f"photometric masses: {phot_mass} -> total {res['photometric_total_Msun']:.2f} Msun")
    print(f"photometric v_esc = {res['v_esc_photometric_kms']:.3f} km/s -> "
          f"v_rel/v_esc = {res['v_rel_over_v_esc_photometric']:.2f} (finding: 0.55)")
    print("\nwrote results.json")


if __name__ == '__main__':
    main()
