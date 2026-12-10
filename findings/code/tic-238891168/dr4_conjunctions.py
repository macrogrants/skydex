"""TIC 238891168: do the two TESS eclipses fall at the conjunctions of the Gaia DR4 astrometric orbit?

Same test as oddball-worlds spikes/mdwarf_stack/cool/gaiaorbit.py (which used the Gaia DR3 orbit), run on the
Gaia DR4 NssTwoBodyOrbit 'Orbital' solution of Gaia DR3/DR4 4633052007552688000 (read from the open DR4 bucket
on 2026-12-10). Standard library only. Elements are drawn independently from their errors (DR4's covariance
matrix is not used), so the spreads are approximate.

Conjunctions (where eclipses can happen) are at true anomaly f = 90 deg - omega and 270 deg - omega.
DR4 t_periastron is in days from J2017.5 (JD 2457936.875); BTJD = BJD_TDB - 2457000 (TCB vs TDB < 1 min).

Usage: python3 tic238891168_dr4_conjunctions.py
"""

import math
import random

# Gaia DR4 NssTwoBodyOrbit, solution_type 'Orbital' (OrbitalAlternative: P 152.957 +- 0.224, e 0.516, omega 2.29)
P, EP = 152.9527969878, 0.2416678518
E, EE = 0.5177194828, 0.0692163557
W, EW = 2.142517556, 11.2804613113  # deg
TP, ETP = 936.875 - 42.5667087442, 4.1860246658  # BTJD
ECL = (1673.125, 3172.444)  # TESS eclipse centres, BTJD (oddball-worlds cool/deep.py)
P_TESS = (152.735, 152.823)  # periods within 4 sigma of Gaia DR3's allowed by all eight TESS sectors


def mean_anom(f, e):
    ea = 2 * math.atan2(math.sqrt(1 - e) * math.sin(f / 2), math.sqrt(1 + e) * math.cos(f / 2))
    return (ea - e * math.sin(ea)) % (2 * math.pi)


def conj(p, e, w, tp):
    """First conjunction of each kind (A: f = 90 - w, B: f = 270 - w) after periastron, BTJD."""
    return [tp + mean_anom(fc, e) / (2 * math.pi) * p for fc in (math.pi / 2 - w, 3 * math.pi / 2 - w)]


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, int(round(q / 100 * (len(xs) - 1)))))]


def main():
    rnd = random.Random(1)
    n = 20000
    seps, offs = [], {(i, k): [] for i in range(2) for k in range(2)}
    for _ in range(n):
        p = P + EP * rnd.gauss(0, 1)
        e = min(max(E + EE * rnd.gauss(0, 1), 0.0), 0.95)
        w = math.radians(W + EW * rnd.gauss(0, 1))
        tp = TP + ETP * rnd.gauss(0, 1)
        ta, tb = conj(p, e, w, tp)
        seps.append((tb - ta) % p)
        for i, t in enumerate(ECL):
            for k, tc in enumerate((ta, tb)):
                off = t - tc
                offs[(i, k)].append(off - round(off / p) * p)
    gap = ECL[1] - ECL[0]
    print(f"DR4 orbit: P = {P:.3f} +- {EP:.3f} d; TESS-allowed window {P_TESS[0]}-{P_TESS[1]} d is "
          f"{(P - P_TESS[1]) / EP:.2f}-{(P - P_TESS[0]) / EP:.2f} sigma below the DR4 period")
    print(f"eclipse gap {gap:.3f} d = 9 P + {gap - 9 * P:.1f} +- {9 * EP:.1f} d (DR4 P)")
    print(f"DR4-predicted spacing conjunction A -> B: median {pct(seps, 50):.1f} d "
          f"(68%: {pct(seps, 16):.1f}-{pct(seps, 84):.1f})")
    for i, t in enumerate(ECL):
        for k, lab in enumerate("AB"):
            o = offs[(i, k)]
            print(f"  eclipse {i + 1} (BTJD {t}) vs DR4 conjunction {lab}: offset median {pct(o, 50):+.1f} d, "
                  f"68% {pct(o, 16):+.1f} to {pct(o, 84):+.1f} d")


if __name__ == "__main__":
    main()
