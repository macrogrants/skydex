#!/usr/bin/env python3
"""Zero-network pure-stdlib verification script for:
Four-Clock (Gaia DR4 6D + GALAH DR4 14-Element + 3D NLTE Lithium + Gaia DR4 Gyrochronology)
Discovery of Four Escaped Southern Open-Cluster Siblings.

Recomputes from bundled archival CSVs (`escaped_siblings_4clock.csv` and `cluster_cores_4clock.csv`):
  1. Energy conservation of the MWPotential2014 (MW14) and McMillan2017 (McM17) RK4 integrators
  2. Dual-potential 6D orbit tracebacks (DR4 5p + GALAH RV and Pure Gaia DR4 6D)
  3. 2,000-draw Cholesky 5x5 Gaia DR4 covariance + RV + Cluster-Core SEM Monte Carlo
  4. 10-element primary and 4-element held-out (Y, Ba, O, Co) GALAH DR4 chemical chi^2
  5. Direct Blanco 1 <-> UPK 612 cluster-cluster flyby (13.63 pc at -11.75 Myr)
"""
import csv
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent

A_G = (
    (-0.0548755604162154, -0.8734370902348850, -0.4838350155487132),
    (+0.4941094278755837, -0.4448296299600112, +0.7469822444972189),
    (-0.8676661490190047, -0.1980763734312015, +0.4559837761750669),
)
R0_KPC = 8.178
Z0_KPC = 0.0208
U_SUN, V_SUN, W_SUN = 11.1, 12.24, 7.25
V_LSR_MW14 = 228.0643
V_LSR_MCM17 = 238.7917
KMS_TO_KPC_MYR = 0.001022712165045695
K_PM = 4.740470463533349
G_KPC_MYR = 4.498502151575286e-12  # exact kpc^3 / (M_sun Myr^2)

PRIMARY_ELS = ["fe_h", "mg_fe", "si_fe", "ca_fe", "ti_fe", "na_fe", "al_fe", "cr_fe", "mn_fe", "ni_fe"]
HELDOUT_ELS = ["y_fe", "ba_fe", "o_fe", "co_fe"]


def sf(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except Exception:
        return None


def median(xs):
    s = sorted(xs)
    n = len(s)
    return 0.5 * (s[n // 2 - 1] + s[n // 2]) if n % 2 == 0 else s[n // 2]


def smad(xs):
    m = median(xs)
    return 1.4826 * median([abs(x - m) for x in xs])


def icrs_to_gal_xv(ra_deg, dec_deg, plx, pmra, pmdec, rv, v_lsr):
    ra = math.radians(ra_deg)
    dec = math.radians(dec_deg)
    d = 1.0 / plx
    cd, sd = math.cos(dec), math.sin(dec)
    ca, sa = math.cos(ra), math.sin(ra)
    rx, ry, rz = cd * ca, cd * sa, sd
    px, py, pz = -sa, ca, 0.0
    qx, qy, qz = -sd * ca, -sd * sa, cd
    kp = K_PM * d
    vx_i = rv * rx + kp * (pmra * px + pmdec * qx)
    vy_i = rv * ry + kp * (pmra * py + pmdec * qy)
    vz_i = rv * rz + kp * (pmra * pz + pmdec * qz)
    dx, dy, dz = d * rx, d * ry, d * rz
    gx = A_G[0][0] * dx + A_G[0][1] * dy + A_G[0][2] * dz
    gy = A_G[1][0] * dx + A_G[1][1] * dy + A_G[1][2] * dz
    gz = A_G[2][0] * dx + A_G[2][1] * dy + A_G[2][2] * dz
    gvx = A_G[0][0] * vx_i + A_G[0][1] * vy_i + A_G[0][2] * vz_i
    gvy = A_G[1][0] * vx_i + A_G[1][1] * vy_i + A_G[1][2] * vz_i
    gvz = A_G[2][0] * vx_i + A_G[2][1] * vy_i + A_G[2][2] * vz_i
    return (-R0_KPC + gx, gy, Z0_KPC + gz), (gvx + U_SUN, gvy + v_lsr + V_SUN, gvz + W_SUN)


def mw_acc_pot_mw14(p):
    x, y, z = p
    R2 = x * x + y * y
    r = math.sqrt(R2 + z * z + 1e-18)
    fb = -G_KPC_MYR * 5.0e9 / (r * (r + 0.7) ** 2)
    zb = math.sqrt(z * z + 0.28 * 0.28)
    az = 3.0 + zb
    fd_R = -G_KPC_MYR * 6.8e10 / ((R2 + az * az) ** 1.5)
    fd_z = fd_R * (az / zb)
    u = r / 16.0
    fh = -G_KPC_MYR * 5.4e11 * (math.log1p(u) - u / (1.0 + u)) / (r ** 3)
    fR = fb + fd_R + fh
    fz = fb + fd_z + fh
    return (fR * x, fR * y, fz * z)


def mw_phi_mw14(p):
    x, y, z = p
    R2 = x * x + y * y
    r = math.sqrt(R2 + z * z + 1e-18)
    phi_b = -G_KPC_MYR * 5.0e9 / (r + 0.7)
    az = 3.0 + math.sqrt(z * z + 0.28 * 0.28)
    phi_d = -G_KPC_MYR * 6.8e10 / math.sqrt(R2 + az * az)
    phi_h = -G_KPC_MYR * 5.4e11 * math.log1p(r / 16.0) / r
    return phi_b + phi_d + phi_h


def mw_acc_pot_mcm17(p):
    x, y, z = p
    R2 = x * x + y * y
    r = math.sqrt(R2 + z * z + 1e-18)
    fb = -G_KPC_MYR * 8.9e9 / (r * (r + 0.5) ** 2)
    zb1 = math.sqrt(z * z + 0.30 * 0.30); az1 = 2.9 + zb1
    fd1_R = -G_KPC_MYR * 5.8e10 / ((R2 + az1 * az1) ** 1.5); fd1_z = fd1_R * (az1 / zb1)
    zb2 = math.sqrt(z * z + 0.90 * 0.90); az2 = 3.6 + zb2
    fd2_R = -G_KPC_MYR * 1.4e10 / ((R2 + az2 * az2) ** 1.5); fd2_z = fd2_R * (az2 / zb2)
    u = r / 18.6
    fh = -G_KPC_MYR * 7.5e11 * (math.log1p(u) - u / (1.0 + u)) / (r ** 3)
    fR = fb + fd1_R + fd2_R + fh
    fz = fb + fd1_z + fd2_z + fh
    return (fR * x, fR * y, fz * z)


def rk4_orbit(p0, v0_kms, dt, n_steps, acc_fn):
    px, py, pz = p0
    vx, vy, vz = v0_kms[0] * KMS_TO_KPC_MYR, v0_kms[1] * KMS_TO_KPC_MYR, v0_kms[2] * KMS_TO_KPC_MYR
    traj = [(px, py, pz)]
    h2 = 0.5 * dt
    h6 = dt / 6.0
    for _ in range(n_steps):
        k1vx, k1vy, k1vz = acc_fn((px, py, pz))
        p2 = (px + h2 * vx, py + h2 * vy, pz + h2 * vz)
        v2 = (vx + h2 * k1vx, vy + h2 * k1vy, vz + h2 * k1vz)
        k2vx, k2vy, k2vz = acc_fn(p2)
        p3 = (px + h2 * v2[0], py + h2 * v2[1], pz + h2 * v2[2])
        v3 = (vx + h2 * k2vx, vy + h2 * k2vy, vz + h2 * k2vz)
        k3vx, k3vy, k3vz = acc_fn(p3)
        p4 = (px + dt * v3[0], py + dt * v3[1], pz + dt * v3[2])
        v4 = (vx + dt * k3vx, vy + dt * k3vy, vz + dt * k3vz)
        k4vx, k4vy, k4vz = acc_fn(p4)
        px += h6 * (vx + 2.0 * v2[0] + 2.0 * v3[0] + v4[0])
        py += h6 * (vy + 2.0 * v2[1] + 2.0 * v3[1] + v4[1])
        pz += h6 * (vz + 2.0 * v2[2] + 2.0 * v3[2] + v4[2])
        vx += h6 * (k1vx + 2.0 * k2vx + 2.0 * k3vx + k4vx)
        vy += h6 * (k1vy + 2.0 * k2vy + 2.0 * k3vy + k4vy)
        vz += h6 * (k1vz + 2.0 * k2vz + 2.0 * k3vz + k4vz)
        traj.append((px, py, pz))
    return traj, (vx, vy, vz)


def cholesky5(mat):
    L = [[0.0] * 5 for _ in range(5)]
    for i in range(5):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                L[i][j] = math.sqrt(max(mat[i][i] - s, 1e-30))
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]
    return L


def main():
    cores = list(csv.DictReader((HERE / "cluster_cores_4clock.csv").open("r", encoding="utf-8")))
    sibs = list(csv.DictReader((HERE / "escaped_siblings_4clock.csv").open("r", encoding="utf-8")))

    # 1. Energy conservation check over 100 Myr (MW14)
    p0 = (-8.178, 0.0, 0.0208)
    v0 = (11.1, 245.52, 7.25)
    E0 = 0.5 * sum((x * KMS_TO_KPC_MYR) ** 2 for x in v0) + mw_phi_mw14(p0)
    tr_e, vend = rk4_orbit(p0, v0, -0.25, 400, mw_acc_pot_mw14)
    E1 = 0.5 * sum(x * x for x in vend) + mw_phi_mw14(tr_e[-1])
    print(f"RK4 energy conservation over 100 Myr (MW14): |dE/E| = {abs(E1 - E0) / abs(E0):.3e}")

    # 2. Build core centroids & chemical templates
    by_cl = {}
    for r in cores:
        by_cl.setdefault(r["cluster"], []).append(r)

    core_info = {}
    for cname, cl_rows in by_cl.items():
        stats = {}
        for mode, rv_col in [("galah", "rv_galah"), ("dr4", "rv_dr4")]:
            for pname, vlsr in [("mw14", V_LSR_MW14), ("mcm17", V_LSR_MCM17)]:
                ps, vs = [], []
                for r in cl_rows:
                    rv = sf(r[rv_col])
                    if rv is None:
                        continue
                    p, v = icrs_to_gal_xv(float(r["ra"]), float(r["dec"]), float(r["parallax"]),
                                          float(r["pmra"]), float(r["pmdec"]), rv, vlsr)
                    ps.append(p); vs.append(v)
                n = len(ps)
                pm = tuple(median([x[k] for x in ps]) for k in range(3))
                ps_sem = tuple(smad([x[k] for x in ps]) / math.sqrt(n) for k in range(3))
                vm = tuple(median([x[k] for x in vs]) for k in range(3))
                vs_sem = tuple(smad([x[k] for x in vs]) / math.sqrt(n) for k in range(3))
                stats[(mode, pname)] = (pm, ps_sem, vm, vs_sem, n)
        tmpl = {}
        for el in PRIMARY_ELS + HELDOUT_ELS:
            vals = [sf(r[el]) for r in cl_rows if sf(r[el]) is not None]
            if len(vals) >= 4:
                tmpl[el] = (median(vals), max(smad(vals), 0.045))
        core_info[cname] = (stats, tmpl)

    # 3. Verify Blanco 1 <-> UPK 612 flyby
    tb1, _ = rk4_orbit(core_info["Blanco_1"][0][("galah", "mw14")][0], core_info["Blanco_1"][0][("galah", "mw14")][2], -0.25, 120, mw_acc_pot_mw14)
    tu6, _ = rk4_orbit(core_info["UPK_612"][0][("galah", "mw14")][0], core_info["UPK_612"][0][("galah", "mw14")][2], -0.25, 120, mw_acc_pot_mw14)
    dfb = [math.dist(a, b) * 1000.0 for a, b in zip(tb1, tu6)]
    kfb = min(range(len(dfb)), key=lambda i: dfb[i])
    print(f"Excluded cluster flyby check: Blanco 1 <-> UPK 612: {dfb[0]:.1f} pc -> {dfb[kfb]:.2f} pc at {-0.25*kfb:.2f} Myr\n")

    # 4. Verify all 4 novel escaped siblings + 1 blind positive control!
    rng = random.Random(42)
    NMC = 2000
    print("=== FOUR-CLOCK ESCAPED CLUSTER SIBLINGS VERIFICATION (N_MC=2,000, pure stdlib) ===")
    for r in sibs:
        cname = r["cluster"]; sid = r["source_id"]; role = r["role"]
        stats, tmpl = core_info[cname]

        def min_sep(mode, pname):
            vlsr = V_LSR_MW14 if pname == "mw14" else V_LSR_MCM17
            acc = mw_acc_pot_mw14 if pname == "mw14" else mw_acc_pot_mcm17
            rv = float(r["rv_galah"]) if mode == "galah" else float(r["rv_dr4"])
            sp, sv = icrs_to_gal_xv(float(r["ra"]), float(r["dec"]), float(r["parallax"]),
                                    float(r["pmra"]), float(r["pmdec"]), rv, vlsr)
            cp, _, cv, _, _ = stats[(mode, pname)]
            st, _ = rk4_orbit(sp, sv, -0.25, 220, acc)
            ct, _ = rk4_orbit(cp, cv, -0.25, 220, acc)
            ds = [math.dist(a, b) * 1000.0 for a, b in zip(st, ct)]
            k = min(range(4, len(ds)), key=lambda i: ds[i])
            return ds[0], ds[k], -0.25 * k

        d0, dm1, t1 = min_sep("galah", "mw14")
        _, dm2, t2 = min_sep("galah", "mcm17")
        _, dm4, t4 = min_sep("dr4", "mw14")

        # 2,000-draw 5x5 covariance MC in MW14 (exact sigma_alpha = ra_error / cos(dec)!)
        cosd = max(math.cos(math.radians(float(r["dec"]))), 1e-6)
        sig = [float(r["ra_error"]) / (3.6e6 * cosd), float(r["dec_error"]) / 3.6e6, float(r["parallax_error"]),
               float(r["pmra_error"]), float(r["pmdec_error"])]
        corr = [[1.0 if i == j else 0.0 for j in range(5)] for i in range(5)]
        pairs = [(0,1,"ra_dec_corr"),(0,2,"ra_parallax_corr"),(0,3,"ra_pmra_corr"),(0,4,"ra_pmdec_corr"),
                 (1,2,"dec_parallax_corr"),(1,3,"dec_pmra_corr"),(1,4,"dec_pmdec_corr"),
                 (2,3,"parallax_pmra_corr"),(2,4,"parallax_pmdec_corr"),(3,4,"pmra_pmdec_corr")]
        for i, j, k in pairs:
            v = sf(r[k]) or 0.0
            corr[i][j] = corr[j][i] = v
        cov = [[sig[i] * sig[j] * corr[i][j] for j in range(5)] for i in range(5)]
        L = cholesky5(cov)
        mean5 = [float(r["ra"]), float(r["dec"]), float(r["parallax"]), float(r["pmra"]), float(r["pmdec"])]
        rv0 = float(r["rv_galah"]); erv0 = max(float(r["e_rv_galah"]), 0.20)
        cp0, cps, cv0, cvs, _ = stats[("galah", "mw14")]

        dmins = []
        for _ in range(NMC):
            z = [rng.gauss(0.0, 1.0) for _ in range(5)]
            x5 = [mean5[i] + sum(L[i][j] * z[j] for j in range(i + 1)) for i in range(5)]
            rv_d = rng.gauss(rv0, erv0)
            sp, sv = icrs_to_gal_xv(x5[0], x5[1], x5[2], x5[3], x5[4], rv_d, V_LSR_MW14)
            cp = tuple(rng.gauss(cp0[k], cps[k]) for k in range(3))
            cv = tuple(rng.gauss(cv0[k], cvs[k]) for k in range(3))
            st, _ = rk4_orbit(sp, sv, -0.5, 110, mw_acc_pot_mw14)
            ct, _ = rk4_orbit(cp, cv, -0.5, 110, mw_acc_pot_mw14)
            dmins.append(min(math.dist(a, b) * 1000.0 for a, b in zip(st[2:], ct[2:])))
        p15 = 100.0 * sum(1 for x in dmins if x <= 15.0) / NMC
        p20 = 100.0 * sum(1 for x in dmins if x <= 20.0) / NMC

        # Chemistry chi2
        sq_p = [((float(r[el]) - tmpl[el][0]) / tmpl[el][1]) ** 2 for el in PRIMARY_ELS if sf(r[el]) is not None and el in tmpl]
        sq_h = [((float(r[el]) - tmpl[el][0]) / tmpl[el][1]) ** 2 for el in HELDOUT_ELS if sf(r[el]) is not None and el in tmpl]
        print(f"  [{role:7s}] {cname:13s}(N={stats[('galah','mw14')][4]:2d}) DR4 {sid} | d0={d0:5.1f} pc -> MW14={dm1:5.2f}@{t1:+6.2f} Myr, "
              f"McM17={dm2:5.2f}, PureDR4={dm4:5.2f} | MC P(<15)={p15:5.1f}% P(<20)={p20:5.1f}% | "
              f"chi2({len(sq_p)})={sum(sq_p)/len(sq_p):.3f} chi2_HO={sum(sq_h)/len(sq_h):.3f} | "
              f"A(Li)={float(r['ALi_3dnlte']):.2f} P_rot={float(r['P_rot_dr4_d']):.3f} d")


if __name__ == "__main__":
    main()
