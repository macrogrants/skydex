"""Reproduce every number in the note from eclipse_times.csv and gaia_orbits.csv.
Needs only numpy (and matplotlib for the figure).  python check.py [--fig]
Model tested: light travel time across Gaia's outer orbit, with NO orbital parameter fitted.
Only the pair's own period and reference time are refitted. Primary eclipses only."""
import csv, sys, math, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent

C_KMS = 299792.458
T = {}
for r in csv.DictReader(open(HERE / 'eclipse_times.csv')):
    T.setdefault(r['tic'], []).append((float(r['time_btjd']), float(r['error_min']) / 1440, r['eclipse_type'] == 'secondary'))
G = {r['tic']: r for r in csv.DictReader(open(HERE / 'catalog.csv'))}

def shape(t, P, Tp, e, w):
    """z/c of the eclipsing pair along the line of sight, for unit a1*sin(i)/c: (1-e^2)/(1+e cos v) sin(v+w)."""
    M = 2 * np.pi * (t - Tp) / P; E = M.copy()
    for _ in range(50): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    v = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return (1 - e * e) / (1 + e * np.cos(v)) * np.sin(v + w)

def chi2(t, err, X, model):
    W = 1 / err; q = np.linalg.lstsq(X * W[:, None], (t - model) * W, rcond=None)[0]
    return float(np.sum(((t - model - X @ q) * W) ** 2)), t - X @ q

out = {}
for tic, rows in T.items():
    g = G[tic]; t = np.array([a for a, _, _ in rows]); err = np.array([b for _, b, _ in rows]); sec = np.array([c for _, _, c in rows], float)
    Pin = float(g['eclipse_period_d']); P = float(g['outer_period_d']); Tp = float(g['t_periastron_btjd'])
    e = float(g['eccentricity']); w = math.radians(float(g['arg_periastron_deg'])); K = float(g['semi_amplitude_kms'])
    amp = K * P * 86400 * math.sqrt(1 - e * e) / (2 * math.pi * C_KMS) / 86400          # a1 sin i / c, days
    n = np.round((t - np.where(sec > 0, t[sec > 0].min() if sec.any() else 0, t[sec == 0].min())) / Pin)
    X = np.column_stack([np.ones(len(t)), n] + ([sec] if sec.any() else []))
    c0, _ = chi2(t, err, X, 0 * t)
    s = shape(t, P, Tp, e, w)
    res = {sg: chi2(t, err, X, sg * amp * s)[0] for sg in (1, -1)}
    sg = min(res, key=res.get); cg = res[sg]
    cfree, _ = chi2(t, err, np.column_stack([X, s]), 0 * t)
    cquad, _ = chi2(t, err, np.column_stack([X, n * n]), 0 * t)   # constant period change (quadratic ephemeris), for comparison
    qf = np.linalg.lstsq(np.column_stack([X, s]) / err[:, None], t / err, rcond=None)[0]
    # phase test: move Gaia's periastron time through the whole orbit, same amplitude, either sign
    shifts = np.arange(0.01, 1.0, 0.01)
    cs = np.array([min(chi2(t, err, X, k * amp * shape(t, P, Tp + f * P, e, w))[0] for k in (1, -1)) for f in shifts])
    # leave one TESS season out (seasons = groups separated by more than 100 days)
    grp = np.cumsum(np.r_[0, np.diff(np.sort(t)) > 100]); order = np.argsort(t); season = np.empty(len(t), int); season[order] = grp
    jack = []
    for k in np.unique(season):
        m = season != k
        Xm = X[m][:, np.ptp(X[m], 0) > 0] if m.sum() else X[m]; Xm = np.column_stack([np.ones(m.sum()), Xm])
        jack.append((int(k), int((~m).sum()), round(chi2(t[m], err[m], Xm, 0 * t[m])[0]), round(chi2(t[m], err[m], Xm, sg * amp * s[m])[0])))
    dof = len(t) - X.shape[1]
    out[tic] = dict(n=len(t), n_secondary=int(sec.sum()), seasons=int(season.max() + 1), span_d=round(float(np.ptp(t))),
                    outer_cycles=round(float(np.ptp(t)) / P, 2), pred_amp_min=round(amp * 1440, 1), sign=sg,
                    chi2_constant=round(c0), chi2_quadratic=round(cquad), chi2_gaia=round(cg), chi2_gaia_free_amp=round(cfree), dof=dof,
                    fitted_amp_min=round(float(qf[-1]) * 1440, 1),
                    shifted_phase_best=round(float(cs.min())), shifted_phase_median=round(float(np.median(cs))),
                    frac_shifts_as_good=round(float(np.mean(cs <= cg)), 2),
                    best_shift_frac=float(shifts[cs.argmin()]), leave_one_season_out=jack)
    print(f"TIC {tic}: {len(t)} eclipse times ({int(sec.sum())} secondary) in {season.max()+1} seasons over {np.ptp(t):.0f} d "
          f"= {np.ptp(t)/P:.2f} outer orbits")
    print(f"   predicted light-time semi-amplitude {amp*1440:.1f} min (sign {sg:+d}); free fit {qf[-1]*1440:+.1f} min")
    print(f"   chi2: constant period {c0:.0f} | steady period change {cquad:.0f} | Gaia orbit, nothing fitted {cg:.0f} | free amplitude {cfree:.0f} | dof {dof}")
    print(f"   Gaia orbit moved to 99 other phases: best {cs.min():.0f}, median {np.median(cs):.0f}; "
          f"fraction as good as Gaia's own phase {np.mean(cs <= cg):.2f}")
    print(f"   leave one season out (season, n dropped, chi2 constant, chi2 Gaia): {jack}")

if '--fig' in sys.argv:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(len(T), 1, figsize=(7.4, 2.8 * len(T)))
    for a, tic in zip(ax, T):
        g = G[tic]; rows = T[tic]; t = np.array([x[0] for x in rows]); err = np.array([x[1] for x in rows]); sec = np.array([x[2] for x in rows], float)
        Pin = float(g['eclipse_period_d']); P = float(g['outer_period_d']); Tp = float(g['t_periastron_btjd']); e = float(g['eccentricity']); w = math.radians(float(g['arg_periastron_deg']))
        amp = float(g['semi_amplitude_kms']) * P * 86400 * math.sqrt(1 - e * e) / (2 * math.pi * C_KMS) / 86400; sg = out[tic]['sign']
        n = np.round((t - np.where(sec > 0, t[sec > 0].min() if sec.any() else 0, t[sec == 0].min())) / Pin); X = np.column_stack([np.ones(len(t)), n] + ([sec] if sec.any() else []))
        _, y = chi2(t, err, X, sg * amp * shape(t, P, Tp, e, w))
        tt = np.linspace(t.min() - 80, t.max() + 80, 4000); mm = sg * amp * shape(tt, P, Tp, e, w)
        a.plot(tt, mm * 1440, color='#0b0b0b', lw=1.5, label='Predicted from Gaia orbit (nothing fitted)')
        for k, col, lab in ((0, '#2a78d6', 'primary eclipses'), (1, '#e07b16', 'secondary eclipses')):
            m = sec == k
            if m.any(): a.errorbar(t[m], y[m] * 1440, err[m] * 1440, fmt='o', ms=3.2, color=col, ecolor=col, alpha=.75, elinewidth=.7, label=lab)
        o = out[tic]
        a.set_title(f"TIC {tic}   (eclipses every {Pin:.4f} d; Gaia outer orbit {P:.0f} d)", loc='left', fontsize=10)
        a.text(.99, .04, f"chi2: constant period {o['chi2_constant']} -> Gaia orbit {o['chi2_gaia']}  (dof {o['dof']})", transform=a.transAxes, ha='right', fontsize=8, color='#52514e')
        a.set_ylabel('Eclipse late by (min)'); a.legend(fontsize=7.5, loc='upper left', frameon=False)
    ax[-1].set_xlabel('Time (BTJD = BJD - 2457000)')
    plt.tight_layout(); plt.savefig(HERE / 'fig1_timings.png', dpi=200)
    print('figure written: fig1_timings.png')
