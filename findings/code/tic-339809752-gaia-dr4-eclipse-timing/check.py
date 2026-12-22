"""Reproduces every number and figure of the note from the files in this folder:
gaia_orbits.csv, tess_eclipse_times.csv, gaia_epoch_photometry.csv.
Needs numpy, scipy, matplotlib. Takes a few minutes.

Tests, for each star:
 A. TESS primary-eclipse times: constant period, steady period change (quadratic),
    and Gaia's outer orbit (period, eccentricity, periastron time and argument
    fixed; size of the light-time curve, alpha, free); phase test with 99 shifts.
 B. Gaia DR4 epoch photometry alone (2014-2020): size of the timing change alpha,
    with offset and period difference free; phase test with 19 shifts.
 C. TESS and Gaia together: eclipse times measured in four stretches of Gaia data
    added to the TESS times; models compared over 2014-2025; phase test with 99 shifts.
alpha is in units of the light-time curve computed from Gaia's velocity
semi-amplitude K (|alpha| = 1 would mean the velocities are those of the
eclipsing pair's centre of mass, unblended).
"""
import csv, json, math, pathlib
import numpy as np
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
C_KMS = 299792.458
GAIA_TO_BTJD = 2455197.5 - 2457000.0


def kepler_nu(t, P, Tp, e):
    M = 2 * np.pi * (t - Tp) / P
    E = M.copy()
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def ltt_shape(t, P, Tp, e, w):
    v = kepler_nu(t, P, Tp, e)
    return (1 - e * e) / (1 + e * np.cos(v)) * np.sin(v + w)


def lsq(X, y, err):
    q = np.linalg.lstsq(X / err[:, None], y / err, rcond=None)[0]
    r = (y - X @ q) / err
    return float(r @ r), q


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding='utf-8')))


orbits = read('gaia_orbits.csv')
tess, phot = {}, {}
for r in read('tess_eclipse_times.csv'):
    tess.setdefault(r['tic'], []).append((float(r['time_btjd']), float(r['error_min']) / 1440))
for r in read('gaia_epoch_photometry.csv'):
    if r['g_flux'] not in ('', 'nan'):
        phot.setdefault(r['tic'], []).append((float(r['g_obs_time']) + GAIA_TO_BTJD, float(r['g_flux'])))

results, plots = {}, {}
for g in orbits:
    tic = g['tic']
    Pin = float(g['eclipse_period_d']); P = float(g['outer_period_d']); Tp = float(g['t_periastron_btjd'])
    e = float(g['eccentricity']); w = math.radians(float(g['arg_periastron_deg'])); K = float(g['semi_amplitude_kms'])
    A = K * P * 86400 * math.sqrt(1 - e * e) / (2 * math.pi * C_KMS) / 86400
    out = dict(gaia_source_id=g['gaia_dr4_source_id'], light_time_for_K_min=round(A * 1440, 2))

    # ---------------- A. TESS
    t = np.array([x[0] for x in tess[tic]]); er = np.array([x[1] for x in tess[tic]])
    n = np.round((t - t[0]) / Pin); one = np.ones_like(t); sT = A * ltt_shape(t, P, Tp, e, w)
    c_const, _ = lsq(np.column_stack([one, n]), t, er)
    c_quad, _ = lsq(np.column_stack([one, n, n * n]), t, er)
    c_orb, q = lsq(np.column_stack([one, n, sT]), t, er)
    aT = q[2]; T0, Pe = lsq(np.column_stack([one, n]), t - aT * sT, er)[1]
    shifts = [lsq(np.column_stack([one, n, A * ltt_shape(t, P, Tp + f * P, e, w)]), t, er)[0] for f in np.arange(0.01, 1.0, 0.01)]
    out['tess'] = dict(n=len(t), first=round(t.min(), 1), last=round(t.max(), 1), outer_cycles=round(np.ptp(t) / P, 2), dof_orbit=len(t) - 3,
                       chi2_constant=round(c_const), chi2_quadratic=round(c_quad), chi2_gaia_orbit=round(c_orb), alpha=round(float(aT), 2),
                       shifted_as_good_pct=round(100 * float(np.mean(np.array(shifts) <= c_orb))))
    sgn = float(np.sign(aT))

    # ---------------- B. Gaia photometry alone
    tg = np.array([x[0] for x in phot[tic]]); fl = np.array([x[1] for x in phot[tic]]); fl /= np.median(fl); tm = np.median(tg)

    def model(p, a, sg):
        c, D1, w1, D2, w2, ph2, dt, dP = p
        ph = ((tg - T0 - dt - dP * (tg - tm) / Pe - a * sg) / Pe) % 1
        ph = np.where(ph > 0.5, ph - 1, ph); p2 = ((ph - ph2 + 0.5) % 1) - 0.5
        return c - D1 * np.exp(-0.5 * (ph / w1) ** 2) - D2 * np.exp(-0.5 * (p2 / w2) ** 2)

    lb = [0.5, 0, 0.005, 0, 0.005, 0.3, -0.05, -0.05 * Pe / 365]; ub = [1.5, 1, 0.2, 1, 0.2, 0.7, 0.05, 0.05 * Pe / 365]
    keep = np.ones(len(tg), bool)

    def fit(a, sg):
        best = None
        for w0 in (0.03, 0.05):
            for dt0 in (-0.02, 0.0, 0.02):
                x0 = np.clip([1, 0.3, w0, 0.1, w0, 0.5, dt0, 0], np.array(lb) + 1e-12, np.array(ub) - 1e-12)
                o = least_squares(lambda p: (fl - model(p, a, sg))[keep] / 0.005, x0, bounds=(lb, ub))
                if best is None or o.cost < best.cost:
                    best = o
        return best

    sg = A * ltt_shape(tg, P, Tp, e, w)
    o = fit(aT, sg); r = fl - model(o.x, aT, sg); sd = 1.4826 * np.median(np.abs(r - np.median(r))); keep = np.abs(r) < 5 * sd
    al = np.linspace(-3, 3, 121); c2 = np.array([2 * fit(a, sg).cost for a in al]); dof = int(keep.sum()) - 9; c2 = c2 / (c2.min() / dof)
    ib = int(c2.argmin()); ok = al[c2 <= c2.min() + 1]
    base = 2 * fit(al[ib], sg).cost
    worse = int(sum(min(2 * fit(a, A * ltt_shape(tg, P, Tp + k * P / 20, e, w)).cost for a in (al[ib], -al[ib])) > base for k in range(1, 20)))
    out['gaia_photometry'] = dict(n=int(keep.sum()), of=len(tg), alpha=round(float(al[ib]), 2), alpha_1sigma=[round(float(ok.min()), 2), round(float(ok.max()), 2)],
                                  dchi2_no_timing_change=round(float(c2[np.argmin(abs(al))] - c2.min()), 1),
                                  dchi2_at_tess_alpha=round(float(np.interp(aT, al, c2) - c2.min()), 1), shifted_orbits_worse_of_19=worse)

    # ---------------- C. TESS + Gaia stretches, all on the TESS ephemeris
    def gmodel(p, dts):
        c, D1, w1, D2, w2, ph2 = p
        ph = ((tg - T0 - dts) / Pe) % 1; ph = np.where(ph > 0.5, ph - 1, ph); p2 = ((ph - ph2 + 0.5) % 1) - 0.5
        return c - D1 * np.exp(-0.5 * (ph / w1) ** 2) - D2 * np.exp(-0.5 * (p2 / w2) ** 2)
    edges = np.quantile(tg, [0, 0.25, 0.5, 0.75, 1.0]); edges[-1] += 1; lab = np.digitize(tg, edges[1:-1])
    lb2 = [0.5, 0, 0.005, 0, 0.005, 0.3] + [-0.2] * 4; ub2 = [1.5, 1, 0.2, 1, 0.2, 0.7] + [0.2] * 4
    best = None
    for w0 in (0.03, 0.05):
        for g0 in np.linspace(-0.1, 0.1, 9):
            x0 = np.clip([1, 0.3, w0, 0.1, w0, 0.5] + [g0] * 4, np.array(lb2) + 1e-9, np.array(ub2) - 1e-9)
            ob = least_squares(lambda p: (fl - gmodel(p[:6], p[6:][lab]))[keep] / 0.005, x0, bounds=(lb2, ub2))
            if best is None or ob.cost < best.cost:
                best = ob
    shp = best.x[:6]; grid = np.linspace(-0.2, 0.2, 2001); gt, ge, gm = [], [], []
    for k in range(4):
        m = (lab == k) & keep
        def cc(x):
            d = np.zeros_like(tg); d[m] = x
            return np.sum(((fl - gmodel(shp, d))[m]) ** 2)
        c = np.array([cc(x) for x in grid]); i = int(c.argmin()); c = c / (c.min() / max(m.sum() - 7, 1)); inside = grid[c <= c.min() + 1]
        tmid = float(np.mean(tg[m])); cyc = np.round((tmid - T0) / Pe)
        gt.append(T0 + cyc * Pe + grid[i]); ge.append(max((inside.max() - inside.min()) / 2, 0.5 / 1440)); gm.append(tmid)
    gt = np.array(gt); ge = np.array(ge)
    pred = {}
    for name, f in [('constant', lambda tt, nn: [np.ones_like(tt), nn]), ('quadratic', lambda tt, nn: [np.ones_like(tt), nn, nn * nn]),
                    ('gaia_orbit', lambda tt, nn: [np.ones_like(tt), nn, A * ltt_shape(tt, P, Tp, e, w)])]:
        q = lsq(np.column_stack(f(t, n)), t, er)[1]
        ng = np.round((gt - t[0]) / Pin); pr = np.column_stack(f(gt, ng)) @ q
        pred[name] = dict(chi2_4pts=round(float(np.sum(((gt - pr) / ge) ** 2)), 1), resid_min=[round(float(x), 1) for x in (gt - pr) * 1440])
    tt = np.concatenate([t, gt]); ee = np.concatenate([er, ge]); nn = np.round((tt - t[0]) / Pin); o1 = np.ones_like(tt); sh = A * ltt_shape(tt, P, Tp, e, w)
    joint = dict(n=len(tt), dof_orbit=len(tt) - 3,
                 chi2_constant=round(lsq(np.column_stack([o1, nn]), tt, ee)[0]), chi2_quadratic=round(lsq(np.column_stack([o1, nn, nn * nn]), tt, ee)[0]),
                 chi2_cubic=round(lsq(np.column_stack([o1, nn, nn * nn, nn ** 3]), tt, ee)[0]))
    cj, qj = lsq(np.column_stack([o1, nn, sh]), tt, ee); joint.update(chi2_gaia_orbit=round(cj), alpha=round(float(qj[2]), 2))
    js = [lsq(np.column_stack([o1, nn, A * ltt_shape(tt, P, Tp + f * P, e, w)]), tt, ee)[0] for f in np.arange(0.01, 1.0, 0.01)]
    joint['shifted_as_good_pct'] = round(100 * float(np.mean(np.array(js) <= cj)))
    fs = np.arange(-0.5, 0.5, 0.005)
    scan = np.array([lsq(np.column_stack([o1, nn, A * ltt_shape(tt, P, Tp + f * P, e, w)]), tt, ee)[0] for f in fs])
    joint['best_shift_d'] = round(float(fs[int(scan.argmin())] * P), 1); joint['gaia_t_periastron_err_d'] = round(float(g['t_periastron_err_d']), 1)
    joint['best_shift_chi2'] = round(min(js))
    joint['chi2_gaia_orbit_plus_quadratic'] = round(lsq(np.column_stack([o1, nn, nn * nn, sh]), tt, ee)[0])
    out['tess_only_prediction_of_gaia_stretches'] = pred; out['joint'] = joint
    out['gaia_stretch_times'] = [[round(float(a), 2), round(float(b), 5), round(float(c) * 1440, 2)] for a, b, c in zip(gm, gt, ge)]
    results[tic] = out
    plots[tic] = dict(fs=fs * P, scan=scan - scan.min(), t=t, oc=(t - (T0 + Pe * n)) * 1440, gm=np.array(gm), goc=(gt - (T0 + Pe * np.round((gt - t[0]) / Pin))) * 1440, ge=ge * 1440,
                      curve=lambda x, aT=aT, A=A, P=P, Tp=Tp, e=e, w=w: aT * A * ltt_shape(x, P, Tp, e, w) * 1440, al=al, c2=c2 - c2.min(), aT=aT)
    print(tic, json.dumps(out, indent=1), flush=True)

json.dump(results, open(HERE / 'results.json', 'w'), indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
tic = '339809752'; p = plots[tic]; x = np.linspace(-250, 4300, 2000)
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(x, p['curve'](x), color='#c0392b', lw=1.3, label="Gaia DR4 outer orbit (size fitted to TESS only)")
ax.plot(p['t'], p['oc'], '.', ms=3, color='#2a5caa', alpha=0.7, label='TESS primary eclipses (2021-2024)')
ax.errorbar(p['gm'], p['goc'], yerr=p['ge'], fmt='s', ms=6, color='#e67e22', label='Gaia photometry, four stretches (not used in the fit)')
ax.axvspan(-130, 1870, color='#999', alpha=0.08)
ax.set_xlabel('BTJD (BJD - 2457000); shaded: Gaia DR4 observing period'); ax.set_ylabel('eclipse early (-) / late (+), min')
ax.set_title('TIC 339809752', fontsize=10); ax.legend(fontsize=7.5, loc='lower left')
fig.tight_layout(); fig.savefig(HERE / 'fig1_timing.png', dpi=150)

fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
for ax, tic in zip(axs, ['339809752', '207959642']):
    p = plots[tic]; o = np.argsort(p['fs'])
    ax.plot(p['fs'][o], p['scan'][o], color='#2a5caa', lw=1.4); ax.axvline(0, color='#c0392b', ls='--', lw=1.1)
    err = float([g for g in orbits if g['tic'] == tic][0]['t_periastron_err_d']); ax.axvspan(-err, err, color='#c0392b', alpha=0.1)
    ax.set_title(f'TIC {tic}', fontsize=10); ax.set_xlabel("shift of Gaia's orbit (days)"); ax.set_ylim(0, None)
axs[0].set_ylabel('chi-squared above best\n(TESS + Gaia eclipse times)')
fig.text(0.5, 0.005, "dashed: Gaia's published phase; shaded: its 1-sigma uncertainty", ha='center', fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(HERE / 'fig2_phase.png', dpi=150)
