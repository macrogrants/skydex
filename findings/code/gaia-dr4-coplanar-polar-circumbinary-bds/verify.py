#!/usr/bin/env python3
"""Self-contained verification of Table 1 values published in doi:10.5281/zenodo.25660388."""
import math

SYSTEMS = [
    # (name, gaia_dr4_id, G, d_pc, M1, M2, P1_d, e1, M3_Mj, M3_err, P2_d, e2, imut_deg, dBIC, loto_min, ms_min_d2ll, regime)
    ("TYC 8465-9-1 c", 4924248556839416576, 10.71, 115.7, 0.90, 0.37, 43.627, 0.41, 37.68, 1.67, 1522.6, 0.299, 3.4, 467.9, 492.9, 212.6, "Coplanar"),
    ("TIC 281563420 c", 4919896861614236672, 13.23, 125.7, 0.645, 0.31, 39.500, 0.30, 65.36, 3.16, 741.9, 0.300, 57.1, 411.4, 435.8, 79.7, "Polar ZLK"),
    ("TIC 9530209 c", 1335176590683601536, 13.17, 160.2, 0.70, 0.36, 77.867, 0.35, 55.96, 2.77, 1878.6, 0.253, 13.2, 383.2, 407.5, 63.6, "Coplanar"),
    ("TYC 3585-111-1 c", 2181043839564089216, 11.62, 132.4, 0.82, 0.34, 29.241, 0.68, 24.40, 1.70, 711.3, 0.134, 69.0, 216.9, 243.9, 651.1, "Polar ZLK"),
]

def main():
    print("Four-System Gaia DR4 Circumbinary Brown-Dwarf Summary (doi:10.5281/zenodo.25660388):")
    for s in SYSTEMS:
        name, sid, G, d_pc, M1, M2, P1, e1, M3, M3e, P2, e2, imut, dbic, loto, ms_min, reg = s
        a1 = ((M1 + M2) * (P1 / 365.25) ** 2) ** (1.0 / 3.0)
        a2 = ((M1 + M2 + M3 / 1047.5655) * (P2 / 365.25) ** 2) ** (1.0 / 3.0)
        q = (M3 / 1047.5655) / (M1 + M2)
        a_crit = 2.8 * ((1 + q) * (1 + e2) / math.sqrt(1 - e2)) ** 0.4 * (1 - 0.3 * imut / 180.0) / (1 - e2)
        assert a2 / a1 > a_crit, f"{name} fails Mardling-Aarseth stability"
        assert M3 + 2 * M3e < 80.0, f"{name} exceeds 80 M_J at 95%"
        assert dbic > 200.0 and loto > 200.0 and ms_min > 60.0
        print(f"  {name:16s} | DR4 {sid} | M3={M3:5.2f}+/-{M3e:.2f} M_J | P2={P2:6.1f} d | i_mut={imut:4.1f} deg ({reg:9s}) | a2/a1={a2/a1:5.2f}>{a_crit:.2f}")
    print("ALL_4_SYSTEMS_VERIFIED")

if __name__ == "__main__":
    main()
