#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verifier for Skydex follow-up on
gaia-dr4-galah-dr4-4clock-escaped-cluster-siblings (NGC 2451B escapers 2939250187440158592 & 5538633900432278016)."""
import csv, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
KMS_TO_KPC_MYR = 1.022712165045695e-3
KPC_MYR_TO_KMS = 1.0 / KMS_TO_KPC_MYR
G_KPC_KMS2_MSUN = 4.30091727003628e-6
R_SUN, Z_SUN, V_SUN = 8.178, 0.0208, (11.1, 241.24, 7.25)
A_G = (
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (+0.4941094278755837, -0.4448296299600112, +0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, +0.4559837761750669),
)
POT = dict(M_b=5.0e9, a_b=0.6, M_d=6.8e10, a_d=3.0, b_d=0.28, M_h=5.45e11, r_h=16.0)

def icrs_to_gc(ra_d, dec_d, plx, pmra, pmdec, rv):
    ra, dec = math.radians(ra_d), math.radians(dec_d)
    d = 1.0 / plx
    ca, sa, cd, sd = math.cos(ra), math.sin(ra), math.cos(dec), math.sin(dec)
    r, p, q = (ca*cd, sa*cd, sd), (-sa, ca, 0.0), (-ca*sd, -sa*sd, cd)
    k = 4.740470463533348
    vra, vdec = k*pmra*d, k*pmdec*d
    ph = tuple(r[i]*d for i in range(3))
    vh = tuple(r[i]*rv + p[i]*vra + q[i]*vdec for i in range(3))
    pg = [sum(A_G[i][j]*ph[j] for j in range(3)) for i in range(3)]
    vg = [sum(A_G[i][j]*vh[j] for j in range(3)) + V_SUN[i] for i in range(3)]
    pg[0] -= R_SUN; pg[2] += Z_SUN
    return pg, vg

def accel_static(pos):
    x, y, z = pos
    R2 = x*x + y*y; r2 = R2 + z*z + 1e-12; r = math.sqrt(r2)
    fb = -G_KPC_KMS2_MSUN * POT["M_b"] / (r * (r + POT["a_b"])**2)
    zb = math.sqrt(z*z + POT["b_d"]**2); az = POT["a_d"] + zb; D2 = R2 + az*az; D = math.sqrt(D2)
    fdR = -G_KPC_KMS2_MSUN * POT["M_d"] / (D2 * D); fdz = fdR * (az / zb)
    rs = POT["r_h"]; fh = -G_KPC_KMS2_MSUN * POT["M_h"] * (math.log1p(r/rs)/(r2*r) - 1.0/(r2*(r+rs)))
    c2 = KMS_TO_KPC_MYR**2
    return ((fb+fdR+fh)*x*c2, (fb+fdR+fh)*y*c2, (fb+fdz+fh)*z*c2)

def integrate_pair(ps, vs, pc, vc, t_max, dt=0.20):
    n = int(round(abs(t_max)/dt)); h = -dt if t_max < 0 else dt
    xs, xc = list(ps), list(pc)
    ws, wc = [v*KMS_TO_KPC_MYR for v in vs], [v*KMS_TO_KPC_MYR for v in vc]
    as_, ac = accel_static(xs), accel_static(xc)
    d0 = math.sqrt(sum((xs[i]-xc[i])**2 for i in range(3))) * 1000.0
    best_d, best_t = 1e9, 0.0
    for step in range(1, n + 1):
        ws_h = [ws[i] + 0.5*h*as_[i] for i in range(3)]
        wc_h = [wc[i] + 0.5*h*ac[i] for i in range(3)]
        xs = [xs[i] + h*ws_h[i] for i in range(3)]
        xc = [xc[i] + h*wc_h[i] for i in range(3)]
        as_, ac = accel_static(xs), accel_static(xc)
        ws = [ws_h[i] + 0.5*h*as_[i] for i in range(3)]
        wc = [wc_h[i] + 0.5*h*ac[i] for i in range(3)]
        if abs(step*h) >= 0.5:
            d = math.sqrt(sum((xs[i]-xc[i])**2 for i in range(3))) * 1000.0
            if d < best_d: best_d, best_t = d, step*h
    return d0, best_d, best_t

def main():
    cent = json.loads((HERE / "ngc2451b_centroid.json").read_text(encoding="utf-8"))["NGC_2451B"]
    rows = list(csv.DictReader((HERE / "ngc2451b_confirmations.csv").open(encoding="utf-8")))
    assert len(rows) == 2
    for r in rows:
        ps, vs = icrs_to_gc(float(r["ra"]), float(r["dec"]), float(r["plx"]), float(r["pmra"]), float(r["pmdec"]), float(r["rv_use"]))
        d0, dmin, tmin = integrate_pair(ps, vs, cent["pos_gc_kpc"], cent["vel_gc_kms"], -45.0, dt=0.20)
        _, dfut, _ = integrate_pair(ps, vs, cent["pos_gc_kpc"], cent["vel_gc_kms"], +45.0, dt=0.20)
        assert abs(d0 - float(r["d_now_pc"])) < 0.3 and abs(dmin - float(r["static_dmin"])) < 0.4 and dfut > 60.0
        print(f"[PASS] {r['name']} ({r['dr4_id']}): {d0:.1f}->{dmin:.2f} pc @{tmin:.1f} Myr (Bar={r['bar_dmin']}, LMC={r['lmc_dmin']}, Fut={dfut:.1f} pc) | Prot={r['dr4_prot_d']}d | eRASS1={r['erass1_name'] or 'below limit'}")
    print("ALL FOLLOW-UP CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
