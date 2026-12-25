"""Pure-stdlib verification of Gaia DR4 halo structure member tables and summary stats."""
import csv
import statistics
from pathlib import Path

DATA = Path(__file__).resolve().parent


def read_csv(name):
    with (DATA / name).open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    L19 = read_csv("L_rrl_members.csv")
    L36 = read_csv("L_orbit36_members.csv")
    L3g = read_csv("L_3giants_dr4.csv")
    Q10 = read_csv("Q_rrl_members.csv")
    Q18 = read_csv("Q_box_rrl.csv")
    S = read_csv("S_targets.csv")
    A = read_csv("A_targets.csv")
    B = read_csv("B_targets.csv")
    C = read_csv("C_targets.csv")
    D = read_csv("D_rrl_members.csv")

    assert len(L19) == 19, f"Expected 19 L core RRL, got {len(L19)}"
    assert len(L36) == 36, f"Expected 36 L orbit RRL, got {len(L36)}"
    assert len(L3g) == 3, f"Expected 3 L RV giants, got {len(L3g)}"
    assert len(Q10) == 10, f"Expected 10 tight Q RRL, got {len(Q10)}"
    assert len(Q18) == 18, f"Expected 18 box Q RRL, got {len(Q18)}"
    assert len(S) == 99, f"Expected 99 S targets, got {len(S)}"
    assert len(A) == 21, f"Expected 21 A targets, got {len(A)}"
    assert len(B) == 17, f"Expected 17 B targets, got {len(B)}"
    assert len(C) == 28, f"Expected 28 C targets, got {len(C)}"
    assert len(D) == 3, f"Expected 3 D RRL, got {len(D)}"

    q_g0 = [float(r["G0"]) for r in Q10]
    l_g0 = [float(r["G0_230"]) for r in L19]
    l_fe = [float(r["metallicity"]) for r in L19 if r.get("metallicity")]
    q_fe = [float(r["metallicity"]) for r in Q10 if r.get("metallicity")]

    def d_kpc(g0, mg=0.47):
        return 10 ** ((g0 - mg + 5.0) / 5.0) / 1000.0

    print("=== Gaia DR4 Halo Structures Verification ===")
    print(f"L core RRL: n={len(L19)}, G0_230={min(l_g0):.3f}..{max(l_g0):.3f}, med={statistics.median(l_g0):.3f} (~{d_kpc(statistics.median(l_g0)):.1f} kpc), med [Fe/H]={statistics.median(l_fe):.2f} (N={len(l_fe)})")
    print(f"L orbit sample: n={len(L36)}; L 3 RV giants (withdrawn pending spectra): n={len(L3g)}")
    print(f"Q tight RRL: n={len(Q10)} (box n={len(Q18)}), G0={min(q_g0):.3f}..{max(q_g0):.3f}, med={statistics.median(q_g0):.3f} (~{d_kpc(statistics.median(q_g0)):.1f} kpc), sd={statistics.pstdev(q_g0):.3f}, med [Fe/H]={statistics.median(q_fe):.2f} (N={len(q_fe)})")
    print(f"S target list: n={len(S)}, RA={min(float(r['ra']) for r in S):.2f}..{max(float(r['ra']) for r in S):.2f}, Dec={min(float(r['dec']) for r in S):.2f}..{max(float(r['dec']) for r in S):.2f}")
    print(f"Satellites: A n={len(A)}, B (CCATS_2923) n={len(B)}, C (CCATS_825) n={len(C)}, D (CCATS_2992) RRL n={len(D)}")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
