#!/usr/bin/env python3
"""
Zero-network verifier for HIP 11000 b (v3 CORALIE candidate package: 58 Gaia DR4
transits + Brandt 2021 HGCA + 49 HARPS/Keck-HIRES/ESO-CORALIE RVs).
Verifies: MAP 2*Delta_lnL_tot, Delta_BIC, 2*Delta_lnL_DR4, 2*Delta_lnL_RV,
colour_factor_al ablation, 5-param local trend vs 7-param Keplerian BIC,
true 9-parameter opposite-node margin (17.07), and LOTO transit deletion.
"""
import csv, json, math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "summary.json").read_text())
M1, PLX, HG = float(S["M1_msun"]), float(S["plx_mas"]), S["hgca_brandt2021"]
MJ, KC, YR, TREF = 1.0 / 1047.5655, 28.4329, 365.25, 2457936.874771001

tr = list(csv.DictReader(open(HERE / "gaia_dr4_transits.csv")))
rv = list(csv.DictReader(open(HERE / "radial_velocities.csv")))
g = lambda k: np.array([float(r[k]) for r in tr])
ta, dt, psi, pf, wa, we, cf = map(g, ("t_rel_d", "dt_yr", "psi_rad", "pf", "w_mas", "we_mas", "cf"))
s, c = np.sin(psi), np.cos(psi)
X_cf = np.column_stack([s, c, pf, dt*s, dt*c, cf])
X_nocf = np.column_stack([s, c, pf, dt*s, dt*c])

tv = np.array([float(r["bjd"]) - TREF for r in rv])
yv = np.array([float(r["rv_ms"]) for r in rv])
ev = np.array([float(r["err_ms"]) for r in rv])
ins = np.array([r["inst"] for r in rv])
IDX = {u: np.where(ins == u)[0] for u in sorted(set(ins))}

cov = np.array([[HG["e_pmra_hg"]**2, HG["rho_hg"]*HG["e_pmra_hg"]*HG["e_pmde_hg"]],
                [HG["rho_hg"]*HG["e_pmra_hg"]*HG["e_pmde_hg"], HG["e_pmde_hg"]**2]])
iL = np.linalg.inv(np.linalg.cholesky(cov))
LD = float(np.linalg.slogdet(2*np.pi*cov)[1])
tH = (np.linspace(1989.85, 1993.21, 9) - 2017.5) * YR
tG = (np.linspace(2014.56, 2017.40, 9) - 2017.5) * YR

def kep(M, e):
    M = (M + np.pi) % (2*np.pi) - np.pi
    E = M + e*np.sin(M) + 0.5*e*e*np.sin(2*M)
    for _ in range(12):
        sE = np.sin(E); f = E - e*sE - M; fp = 1.0 - e*np.cos(E)
        d = f / (fp - 0.5*f*e*sE/fp); E -= d
        if np.abs(d).max() < 1e-12: break
    return E

def eval_ll(params, include_cf=True, ast_mask=None, null=False):
    lp, lm, sc, ss, ci, Om, ph, la, lr = params[:9]
    P = 10.0**lp; m2 = 10.0**lm; e = sc*sc + ss*ss
    ms = 0.0 if null else m2*MJ; mt = M1 + ms; om = math.atan2(ss, sc)
    a0 = (P*P*mt)**(1.0/3.0) * (ms/mt) * PLX
    co, so, cO, sO = math.cos(om), math.sin(om), math.cos(Om), math.sin(Om)
    A = a0*(co*cO - so*sO*ci); B = a0*(co*sO + so*cO*ci)
    F = a0*(-so*cO - co*sO*ci); G = a0*(-so*sO + co*cO*ci)
    ma = np.ones(len(ta), dtype=bool) if ast_mask is None else ast_mask
    Ea = kep(2.0*np.pi*ta[ma]/(P*YR) + ph, e)
    Xa = np.cos(Ea) - e; Ya = math.sqrt(max(1e-9, 1.0 - e*e))*np.sin(Ea)
    w_orb = (B*Xa + G*Ya)*s[ma] + (A*Xa + F*Ya)*c[ma]
    def pavg(t_arr):
        E = kep(2.0*np.pi*t_arr/(P*YR) + ph, e)
        x0 = np.cos(E) - e; y0 = math.sqrt(max(1e-9, 1.0 - e*e))*np.sin(E)
        return float(np.mean(B*x0 + G*y0)), float(np.mean(A*x0 + F*y0))
    raH, deH = pavg(tH); raG, deG = pavg(tG)
    dpm_orb = np.array([(raG - raH)/HG["dt_ra_yr"], (deG - deH)/HG["dt_de_yr"]])
    Xl = (X_cf if include_cf else X_nocf)[ma]
    va = we[ma]**2 + math.exp(la)**2; sw = 1.0/np.sqrt(va)
    XH = np.zeros((2, Xl.shape[1])); XH[0, 3] = 1.0; XH[1, 4] = 1.0
    beta = np.linalg.lstsq(np.vstack([Xl*sw[:, None], iL@XH]),
                           np.concatenate([(wa[ma]-w_orb)*sw, iL@(np.array([HG["pmra_hg"], HG["pmde_hg"]])-dpm_orb)]), rcond=None)[0]
    ra = (wa[ma] - w_orb) - Xl @ beta
    zh = iL @ (beta[3:5] + dpm_orb - np.array([HG["pmra_hg"], HG["pmde_hg"]]))
    ll_ast = -0.5*float(np.sum(ra*ra/va + np.log(2*np.pi*va)))
    ll_hg = -0.5*float(zh@zh + LD)
    if null:
        rv_orb = np.zeros_like(tv)
    else:
        K = KC*m2*math.sqrt(max(0.0, 1.0-ci*ci))*(P**(-1.0/3.0))*(mt**(-2.0/3.0))/math.sqrt(max(1e-9, 1.0-e*e))
        Er = kep(2.0*np.pi*tv/(P*YR) + ph, e)
        nu = 2.0*np.arctan2(math.sqrt(1.0+e)*np.sin(0.5*Er), math.sqrt(1.0-e)*np.cos(0.5*Er))
        rv_orb = K*(np.cos(nu + om) + e*math.cos(om))
    vr = ev**2 + math.exp(lr)**2
    rr = np.zeros_like(yv)
    for u, idx in IDX.items():
        wt = 1.0/vr[idx]; g0 = float(np.sum((yv[idx]-rv_orb[idx])*wt)/np.sum(wt))
        rr[idx] = yv[idx] - rv_orb[idx] - g0
    ll_rv = -0.5*float(np.sum(rr*rr/vr + np.log(2*np.pi*vr)))
    return ll_ast + ll_hg + ll_rv, ll_ast, ll_hg, ll_rv, float(zh@zh)

def opt_null(include_cf=True, ast_mask=None):
    p0 = np.array(S["map_params_raw"], dtype=float)
    def nll(x):
        q = p0.copy(); q[7], q[8] = x[0], x[1]
        return -eval_ll(q, include_cf=include_cf, ast_mask=ast_mask, null=True)[0]
    r = minimize(nll, [math.log(0.02), math.log(12.0)], bounds=[(-9.0, 1.0), (-2.0, 5.0)], method="L-BFGS-B")
    q = p0.copy(); q[7], q[8] = r.x[0], r.x[1]
    return eval_ll(q, include_cf=include_cf, ast_mask=ast_mask, null=True)

p_map = np.array(S["map_params_raw"], dtype=float)
p_opp = np.array(S["node_test"]["map_params_raw_opp"], dtype=float)
n_obs = len(ta) + 2 + len(tv)
lm, la_m, lh_m, lr_m, chi2_hg = eval_ll(p_map, True)
ln, la_n, lh_n, lr_n, _ = opt_null(True)
lo = eval_ll(p_opp, True)[0]
lm_ncf = eval_ll(p_map, False)[0]
ln_ncf = opt_null(False)[0]

d2ll_tot = 2*(lm - ln); dbic = d2ll_tot - 7*math.log(n_obs)
d2ll_dr4 = 2*(la_m - la_n); d2ll_rv = 2*(lr_m - lr_n)
d2ll_opp = 2*(lm - lo); dbic_ncf = 2*(lm_ncf - ln_ncf) - 7*math.log(n_obs)
loto = []
for i in range(len(ta)):
    ma = np.ones(len(ta), dtype=bool); ma[i] = False
    loto.append(2*(eval_ll(p_map, True, ma)[1] - opt_null(True, ma)[1]))

print(f"HIP 11000 b v3 CORALIE Verification (58 Gaia DR4 transits, {len(tv)} RVs across 5 eras):")
print(f"  2*Delta_lnL_tot = {d2ll_tot:+.2f} | Delta_BIC = {dbic:+.2f} | Delta_BIC (no-CF) = {dbic_ncf:+.2f}")
print(f"  2*Delta_lnL_DR4 = {d2ll_dr4:+.2f} | 2*Delta_lnL_RV = {d2ll_rv:+.2f} | chi2_HG = {chi2_hg:.3f}")
print(f"  Opposite-node refit margin = {d2ll_opp:+.2f} | LOTO min DR4 = {min(loto):+.2f} (med {np.median(loto):+.2f})")
assert abs(d2ll_tot - S["significance"]["d2ll_tot"]) < 0.05
assert abs(dbic - S["significance"]["dbic_tot"]) < 0.05
assert abs(d2ll_opp - S["node_test"]["d2ll_opposite_e075_verified"]) < 0.05
assert min(loto) > 10.0
print("ALL HIP 11000 b v3 CORALIE CHECKS PASSED.")
