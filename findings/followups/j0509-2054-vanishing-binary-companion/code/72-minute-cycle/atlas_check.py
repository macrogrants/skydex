"""When the star switched off, and whether it ever came back, from atlas.csv (numpy only, a few seconds).
Zero is the level after the switch-off, so the numbers are the star alone in microJy."""
import csv, datetime, numpy as np
P, T0 = 72.2855 / 1440, 2456800.0
R = list(csv.DictReader(open('atlas.csv'))); m, t, f, e = (np.array([float(r[k]) for r in R]) for k in ('mjd_start_utc', 'bjd_tdb', 'flux_uJy', 'flux_err_uJy')); b = np.array([r['band'] for r in R])
ph = ((t - T0) / P) % 1; day = lambda x: (datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(x))).strftime('%Y-%m-%d %H:%M')
on = m < 58024; mean = {c: f[on & (b == c)].mean() for c in 'oc'}
print('Average light when on:', {c: round(float(mean[c]), 1) for c in 'oc'}, 'microJy from', {c: int((on & (b == c)).sum()) for c in 'oc'}, 'exposures')
print('\nExposures around the switch-off. "usual" = median and lowest tenth when on, within 0.06 of the same phase')
for i in np.flatnonzero((m > 58021) & (m < 58044)):
    s = f[on & (b == b[i]) & (abs((ph - ph[i] + .5) % 1 - .5) < .06)]
    print(day(m[i]), b[i], f'{f[i]:6.0f} +/- {e[i]:2.0f}   phase {ph[i]:.2f}   usual {np.median(s):4.0f}, {np.quantile(s, .1):4.0f}')
def average(k): w = 1 / e[k] ** 2; return (f[k] * w).sum() / w.sum(), max(1 / np.sqrt(w.sum()), f[k].std(ddof=1) / np.sqrt(k.sum()))
for a, z, name in ((58023, 58024, '27 September 2017'), (58031, 58032, '5 October 2017')): v, u = average((m > a) & (m < z)); print(f'{name}: average {v:.0f} +/- {u:.0f} microJy')
print('\nMonthly averages after the switch-off, as a share of the old average (months with at least 6 exposures in a colour)')
S = []
for c in 'oc':
    for k in np.unique((m[~on] // 29.53).astype(int)):
        s = (~on) & (m > 58030) & (b == c) & ((m // 29.53).astype(int) == k)
        if s.sum() < 6: continue
        s[s] = abs(f[s] - np.median(f[s])) < 5 * np.maximum(e[s], 15); v, u = average(s); S.append((v / mean[c], u / mean[c], c, day(m[s].mean())[:7], int(s.sum())))
S.sort(); q = np.array([(x[0], x[1]) for x in S]); print(len(S), 'averages; highest:', [(x[2], x[3], round(float(x[0]), 3), round(float(x[1]), 3)) for x in S[-4:]]); print('most significant: %.1f sigma; median error %.3f; highest upper limit (2 sigma) %.2f; 9 in 10 are below %.2f' % ((q[:, 0] / q[:, 1]).max(), np.median(q[:, 1]), (q[:, 0] + 2 * q[:, 1]).max(), np.quantile(q[:, 0] + 2 * q[:, 1], .9)))
for a, z, name in ((61275, 61281.5, 'orange, 23 to 28 August 2026 (last SPHEREx visit)'), (61270, 61292, 'orange, 18 August to 8 September 2026'), (61340, 61400, 'orange, since 27 October 2026')):
    s = (m > a) & (m < z) & (b == 'o'); v, u = average(s); print(f'{name}: {v:.1f} +/- {u:.1f} microJy, {s.sum()} exposures, {v / mean["o"]:.3f} +/- {u / mean["o"]:.3f} of the old light')
print('last exposure', day(m.max()))
