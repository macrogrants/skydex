"""Do white dwarfs of 0.75 to 1.05 solar masses with a brightness wave shorter than 3 hours move like old merged pairs?
Run: uv run --with numpy python check_speeds.py   (a few minutes). Reads the tables next to it and prints every number of the page.

Speed: Gaia DR4 proper motion and parallax, with the Sun's motion and the rotation of the Galaxy taken off, both directions on the sky.
Single star: total age = cooling age + life of the parent star. Merged pair: total age = cooling age + time from birth of the pair to the merger.
Older stars move faster: 25 km/s (rms, across the sky) at 1.5 billion years rising to 55 at 7 (Cheng et al. 2019, after Holmberg et al. 2009), at most 65."""
import csv, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
rng = np.random.default_rng(1)


def read(name):
    rows = list(csv.DictReader(open(HERE + name)))
    return {k: np.array([r[k] for r in rows]) for k in rows[0]}


def num(table, key):
    return np.array([float(x) if x else np.nan for x in table[key]])


S, Q, L, O = read('stars.csv'), read('quiet.csv'), read('delays.csv'), read('ordinary.csv')
n = len(S['name'])


# ---------- speeds ----------
def motion(t):
    """parallax, the two speeds across the sky (km/s) and their directions in the Galaxy (U, V, W)"""
    ra, de, plx = np.radians(num(t, 'ra')), np.radians(num(t, 'dec')), num(t, 'parallax')
    d = 1 / plx
    A = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]])
    r = A @ np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
    l, b = np.arctan2(r[1], r[0]), np.arcsin(r[2])
    el = np.array([-np.sin(l), np.cos(l), 0 * l])
    eb = np.array([-np.sin(b) * np.cos(l), -np.sin(b) * np.sin(l), np.cos(b)])
    ea = np.array([-np.sin(ra), np.cos(ra), 0 * ra])
    ed = np.array([-np.sin(de) * np.cos(ra), -np.sin(de) * np.sin(ra), np.cos(de)])
    V = A @ (4.74047 * (num(t, 'pmra') * ea + num(t, 'pmdec') * ed) / plx)
    sun = np.array([11.1, 12.24, 7.25])
    vl = (V * el).sum(0) + sun @ el - d * np.cos(b) * (15.3 * np.cos(2 * l) - 11.9)
    vb = (V * eb).sum(0) + sun @ eb + 15.3 * d * np.sin(2 * l) * np.sin(b) * np.cos(b)
    return plx, vl, vb, el, eb


plx, vl, vb, el, eb = motion(S)
v = np.hypot(vl, vb)
every, hyd = np.ones(n, bool), num(S, 'hydrogen') == 1


# ---------- quiet stars like each star ----------
def matched(t, parallax, pool):
    """speeds of the quiet stars like each star of t: mass within 0.05, temperature 7%, distance 25%, similar mass error; widened until there are 100"""
    m, T, e = num(t, 'mass_H'), num(t, 'teff_H'), num(t, 'mass_err')
    qm, qT, qe, qp, qv = (num(Q, k)[pool] for k in ('mass_H', 'teff_H', 'mass_err', 'parallax', 'speed'))
    out = []
    for i in range(len(m)):
        w = 1.
        while True:
            near = (qe < .06) if e[i] < .04 else (abs(np.log(qe / e[i])) < np.log(1.5))
            k = (abs(qm - m[i]) < .05 * w) & (abs(np.log(qT / T[i])) < .07 * w) & (abs(np.log(parallax[i] / qp)) < .25 * w) & near
            if k.sum() >= 100 or w > 3:
                break
            w *= 1.2
        out.append(np.sort(qv[k]))
    return out


all_quiet = np.ones(len(Q['speed']), bool)
hydrogen_quiet = np.nan_to_num(num(Q, 'p_hydrogen')) >= .5
twins, twins_h = matched(S, plx, all_quiet), matched(S, plx, hydrogen_quiet)


def rank(tw, x, k=every):
    """mean share of its quiet stars that each star outruns"""
    return np.mean([np.searchsorted(t, y) / len(t) for t, y, q in zip(tw, x, k) if q])


err = lambda k: 1 / np.sqrt(12 * k.sum())


# ---------- age-speed law, time from birth to merger ----------
PRINTED = (25 * 2 ** (np.log(55 / 25) / np.log(7 / 1.5)), np.log(55 / 25) / np.log(7 / 1.5))   # km/s at 3 billion years, power


def spread(t, law=PRINTED, scale=1.):
    """spread in U, V, W at total age t"""
    s = scale * np.minimum(law[0] * (np.maximum(t, .05) / 3) ** law[1], 65) / np.sqrt(2 / 3) / np.sqrt(1 + .64 ** 2 + .5 ** 2)
    return s, .64 * s, .5 * s


g = np.arange(.05, 14, .1)                                        # billion years


def delays(times, mass):
    if times == 'Cheng':
        return np.array([np.interp(g, num(L, 'delay_gyr'), num(L, '0.8-0.9' if x < .9 else '0.9-1.0' if x < 1 else '1.0-1.14')) for x in mass]).T
    return np.repeat(np.where((g >= times[0]) & (g <= times[1]), 1 / g, 0.)[:, None], len(mass), 1)


def like(t, vl, vb, E, N, law=PRINTED, scale=1.):
    """chance of the two speeds of each star at total age t"""
    a, c, h = spread(t, law, scale)
    mean = -a ** 2 / 80
    x, y = vl - mean * E[1], vb - mean * N[1]
    p = (E[0] * a) ** 2 + (E[1] * c) ** 2 + (E[2] * h) ** 2 + 1
    q = (N[0] * a) ** 2 + (N[1] * c) ** 2 + (N[2] * h) ** 2 + 1
    o = E[0] * N[0] * a ** 2 + E[1] * N[1] * c ** 2 + E[2] * N[2] * h ** 2
    det = p * q - o * o
    return np.exp(-.5 * (q * x * x + p * y * y - 2 * o * x * y) / det) / (2 * np.pi * np.sqrt(det))


def share(times, t=S, mot=(vl, vb, el, eb), k=every, model='H', law=PRINTED, scale=1.):
    """share of old merged pairs: best value, both ends of the 95% range, how much worse "all merged" fits (chi-square)"""
    a, b, E, N = mot[0][k], mot[1][k], mot[2][:, k], mot[3][:, k]
    tc, life, mass = num(t, 'cool_' + model)[k], num(t, 'life_' + model)[k], num(t, 'mass_' + model)[k]
    w = delays(times, mass) * (g[:, None] + tc < 11.5)
    p = lambda age: like(age, a, b, E, N, law, scale)
    one, two = p(tc + life), (w * np.array([p(tc + x) for x in g])).sum(0) / w.sum(0)
    halo = np.exp(-.5 * (a ** 2 + b ** 2) / 6400) / (2 * np.pi * 6400)   # 1% thick-disc or halo stars in both
    one, two = .99 * one + .01 * halo, .99 * two + .01 * halo
    s = np.linspace(0, 1, 501)
    lnL = np.array([np.log((1 - x) * one + x * two).sum() for x in s])
    q = np.exp(lnL - lnL.max())
    c = np.cumsum(q) / q.sum()
    return s[lnL.argmax()], s[np.searchsorted(c, .025)], s[np.searchsorted(c, .975)], 2 * (lnL.max() - lnL[-1])


def fit_law(lo=.66, hi=.95):
    """age-speed law fitted to the ordinary hydrogen white dwarfs (speed at 3 billion years, power)"""
    _, a, b, E, N = motion(O)
    age = num(O, 'total_age_gyr')
    k = (age < 9) & (num(O, 'mass_H') >= lo) & (num(O, 'mass_H') < hi)
    halo = np.exp(-.5 * (a ** 2 + b ** 2) / 6400) / (2 * np.pi * 6400)
    grid = [(x, y) for x in np.arange(26, 44, .5) for y in np.arange(.1, .8, .02)]
    val = [np.log(.99 * like(age[k], a[k], b[k], E[:, k], N[:, k], q) + .01 * halo[k]).sum() for q in grid]
    return grid[int(np.argmax(val))], k.sum()


# ---------- made-up samples ----------
tc, life, mass = num(S, 'cool_H'), num(S, 'life_H'), num(S, 'mass_H')


def ages(times):
    if times is None:
        return tc + life
    w = delays(times, mass) * (g[:, None] + tc < 11.5)
    w = np.cumsum(w / w.sum(0), 0)
    return tc + g[np.minimum((w < rng.random(n)).sum(0), len(g) - 1)]


def made(times, law=PRINTED, scale=1.):
    """the two speeds of one made-up sample with these masses, ages and places on the sky, from the speed law"""
    a, c, h = spread(ages(times), law, scale)
    U = np.array([a * rng.standard_normal(n), c * rng.standard_normal(n) - a ** 2 / 80, h * rng.standard_normal(n)])
    return (U * el).sum(0), (U * eb).sum(0)


def draw(times, runs=2000, law=PRINTED, scale=1.):
    """speeds of many made-up samples"""
    return np.array([np.hypot(*made(times, law, scale)) for _ in range(runs)])


def draw_real(times, lo, hi, runs=2000):
    """the same without a speed law: every made-up star gets the measured speed of an ordinary hydrogen white dwarf of that total age (12% either way); beyond the oldest ones it is scaled up as age to the power 0.45"""
    k = (num(O, 'mass_H') >= lo) & (num(O, 'mass_H') < hi)
    age, sp = num(O, 'total_age_gyr')[k], num(O, 'speed')[k]
    cap, out = age[-25], []
    for _ in range(runs):
        t = ages(times)
        u = np.minimum(t, cap)
        i = np.searchsorted(age, u * .88)
        j = np.minimum(np.maximum(np.searchsorted(age, u * 1.12), i + 15), len(age))
        i = np.maximum(np.minimum(i, j - 15), 0)
        q = (i + rng.random(n) * (j - i)).astype(int)
        out.append(sp[q] * (np.clip(t, .05, 9) / age[q]) ** .45)
    return np.array(out)


TIMES = (('Cheng et al. 2020', 'Cheng'), ('1/t, 0.1 to 10 billion years', (.1, 10)), ('1/t, 0.1 to 3 billion years', (.1, 3)))

if __name__ == '__main__':
    print(f'{n} stars, {hyd.sum()} with a hydrogen type. Median speed {np.median(v):.1f} km/s, matched quiet stars {np.median([np.median(t) for t in twins]):.1f}')
    print(f'Mean speed rank (0.5 = no difference): all stars against all quiet stars {rank(twins, v):.3f} +- {err(every):.3f}')
    print(f'  {hyd.sum()} hydrogen stars against all quiet stars {rank(twins, v, hyd):.3f} +- {err(hyd):.3f}')
    print(f'  {hyd.sum()} hydrogen stars against quiet stars with a hydrogen class {rank(twins_h, v, hyd):.3f} +- {err(hyd):.3f} (medians {np.median(v[hyd]):.1f} and {np.median([np.median(t) for t, k in zip(twins_h, hyd) if k]):.1f} km/s)')

    print('\nMade-up samples: mean rank, median speed, and how often the rank is as low as observed')
    for label, times in (('all single stars', None), ('all merged, Cheng et al. 2020', 'Cheng'), ('all merged, 1/t, 0.1 to 10', (.1, 10))):
        sets = [('speed law', draw(times))]
        if times:
            sets += [(f'speeds of ordinary stars of {lo} to {min(hi, .95)}', draw_real(times, lo, hi)) for lo, hi in ((.66, .75), (.75, .96))]
        for how, x in sets:
            r, h = np.array([rank(twins, y) for y in x]), np.array([rank(twins_h, y, hyd) for y in x])
            print(f'  {label}, {how}: rank {r.mean():.2f} +- {r.std():.2f}, {np.median(x, 1).mean():.0f} km/s, {100 * (r <= rank(twins, v)).mean():.1f}%; hydrogen only: rank {h.mean():.2f} +- {h.std():.2f}, {100 * (h <= rank(twins_h, v, hyd)).mean():.1f}%')

    own, used = fit_law()
    print(f'\nSpeed law. Printed: {PRINTED[0]:.1f} km/s at 3 billion years, power {PRINTED[1]:.2f}. Fitted to {used} ordinary hydrogen white dwarfs: {own[0]:.1f} km/s, power {own[1]:.2f}')
    print('  fitted over printed at 1, 2, 5, 7 billion years: ' + ', '.join(f'{spread(t, own)[0] / spread(t)[0]:.2f}' for t in (1., 2., 5., 7.)))

    print('\nLargest share of old merged pairs (upper end of the 95% range), best value, how much worse "all merged" fits (chi-square)')
    show = lambda label, k, x: print(f'    {label:58s} n {k.sum():3d}: {x[2]:.2f}, best {x[0]:.2f}, {x[3]:.1f}')
    X = dict(S)                                                   # stars without a hydrogen type get the catalogue mass for a mixed atmosphere
    for c in ('mass', 'cool', 'life'):
        X[c + '_H'] = np.where(hyd, S[c + '_H'], S[c + '_mixed'])
    for label, times in TIMES:
        print('  ' + label)
        for name, k in (('all', every), ('hydrogen types only', hyd)):
            show(name, k, share(times, k=k))
            show(name + ', law fitted to ordinary stars', k, share(times, k=k, law=own))
            for sc in (.8, .9, 1.1):
                show(f'{name}, model speeds times {sc}', k, share(times, k=k, scale=sc))
        show(f'all, mixed-atmosphere masses for the {(~hyd).sum()} others', every, share(times, t=X))

    print('\nOther choices of stars (Cheng et al. 2020): rank against all quiet stars, largest share')
    doubtful = np.array([any(q in x for q in ('WDJ0722', 'WDJ1310', 'WDJ1257', 'WDJ0140')) for x in S['name']])
    paper = np.array([not x.startswith(('Skydex', 'Lin', 'Flanagan', 'Krone')) for x in S['reported_by']])
    for label, k in (('without four doubtful periods', ~doubtful), ('without WDJ0006+0755, full cycle 6.66 hours', np.array(['WDJ0006' not in x for x in S['name']])), ('period in a paper on single white dwarfs only', paper), ('waves under 65 minutes', num(S, 'wave_min') < 65), ('hydrogen in Gaia low-resolution spectra', num(S, 'p_hydrogen') >= .5)):
        print(f'  {label}: n {k.sum()}, rank {rank(twins, v, k):.2f} +- {err(k):.2f}, {share("Cheng", k=k)[2]:.2f}')

    q = read('quiet_sample.csv')
    mq = motion(q)[1:]
    kq = np.ones(len(q['ra']), bool)
    for label, times in TIMES[:2]:
        x = share(times, t=q, mot=mq, k=kq)
        print(f'  {len(kq)} of the matched quiet stars, {label}: best {x[0]:.2f}, 95% range {x[1]:.2f} to {x[2]:.2f}')

    A = read('second_analysis.csv')
    pa, *ma = motion(A)
    ka, va = np.ones(len(pa), bool), np.hypot(ma[0], ma[1])
    print(f'  {len(pa)} stars of the second analysis ({int(num(A, "among_the_52").sum())} shared), same fit as above: rank {rank(matched(A, pa, all_quiet), va, ka):.2f} +- {err(ka):.2f}, {share("Cheng", t=A, mot=ma, k=ka)[2]:.2f}')

    K = read('control_carbon.csv')
    print(f'\nControl: {len(K["name"])} warm carbon white dwarfs, rank {num(K, "rank").mean():.2f} +- {1 / np.sqrt(12 * len(K["name"])):.2f}, median speed {np.median(num(K, "speed")):.0f} km/s, matched quiet stars {np.median(num(K, "quiet_median_speed")):.0f}')
    print(f'Below 0.8 solar masses (outside the range of Cheng et al. 2020, given their 0.8 to 0.9 merger times): {(mass < .8).sum()} of {n}')
    t = num(L, 'delay_gyr')
    print('Share of mergers within 3 billion years of birth in delays.csv: ' + ', '.join(f'{k} {num(L, k)[t < 3].sum() / num(L, k).sum():.2f}' for k in ('0.8-0.9', '0.9-1.0', '1.0-1.14')))

    print('\nLargest share by the speed rank alone (merger times of Cheng et al. 2020): the share at which only 2.5% of made-up samples rank as low as observed; in brackets the share at which half of them do')
    f = np.arange(0, 1.001, .02)
    for how, law, sc in (('printed law', PRINTED, 1.), ('fitted law', own, 1.), ('printed law, speeds times 0.9', PRINTED, .9)):
        one, two = draw(None, 4000, law, sc), draw('Cheng', 4000, law, sc)
        for label, tw, k in (('all', twins, every), ('hydrogen types only', twins_h, hyd)):
            a, b = (np.array([np.searchsorted(t, x[:, i]) / len(t) for i, t in enumerate(tw)]).T for x in (one, two))
            low = np.array([(np.where(rng.random(a.shape) < x, b, a)[:, k].mean(1) <= rank(tw, v, k)).mean() for x in f])
            print(f'    {how}, {label}: ' + (f'{f[low < .025][0]:.2f}' if (low < .025).any() else 'no limit') + f' ({f[low < .5][0]:.2f}); only single stars reach the observed rank in {100 * (1 - low[0]):.0f}% of samples')

    print('\nThe fit of all speeds tried on 400 made-up samples (merger times of Cheng et al. 2020, printed law): true share, middle value of the largest share, how often it is 0.29 or less')
    for x in (0, .1, .2, .3, .5):
        top = []
        for _ in range(400):
            one, two, pick = made(None), made('Cheng'), rng.random(n) < x
            top.append(share('Cheng', mot=(np.where(pick, two[0], one[0]), np.where(pick, two[1], one[1]), el, eb))[2])
        print(f'    {x:.1f}: {np.median(top):.2f}, {100 * np.mean(np.array(top) <= share("Cheng")[2]):.0f}%')

    flat = (np.sqrt(2 / 3) * 36.69 * 3 ** .145, .145)   # their table 4, total speed of the thin-disc sample
    print(f'\nFlatter speed law of Caliskan et al. (2026), thin-disc white dwarfs of all masses: largest share {share("Cheng", law=flat)[2]:.2f}')
