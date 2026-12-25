"""Two-planet gravity model of TIC 456769317, checked against the 14 measured transits.

Reads transits.csv (same folder). Needs only numpy. Run: python3 two_planet_model.py

The parameters below are the best fit to the TESS light curves. That fit is not
repeated here: this script follows the star and both planets under gravity, finds
every transit, and compares the times and lengths with the table.
"""
import csv, datetime, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = 2.959122082855911e-4        # au^3 / (solar mass day^2)
M_JUP, R_SUN = 9.546e-4, 0.00465047   # solar masses, au
M_STAR = 0.95                   # assumed; the planet masses scale with it
R_STAR = 0.8723662789917126     # solar radii
START, END, STEP = 1490.0, 4800.0, 0.25   # BJD - 2457000, days

# period (d), first transit time, e cos w, e sin w, crossing distance b (stellar radii),
# node angle (deg), log10 mass (Jupiters), planet/star radius
INNER = (16.90394503892564, 1499.6002947825361, 0.03299027827053271, -0.12386400689108637,
         -0.3425424951659961, 0.0, -0.21995332257793154, 0.12197321607078324)
OUTER = (37.66254372189449, 1493.6087360785396, 8.593063512440893e-05, 0.07959474836544908,
         -0.9833117713026365, -1.9909997921558198, -0.08564732189338925, 0.11972407004366245)


def inclination(p):
    P, _, ec, es, b = p[:5]
    a = (G * M_STAR * (P / 2 / math.pi) ** 2) ** (1 / 3)
    return math.acos(b * R_STAR * R_SUN / a * (1 + es) / (1 - ec * ec - es * es))


def orbit_to_xyz(mu, p, t):
    """Position and velocity at time t. x, y on the sky, z towards us."""
    P, tc, ec, es = p[:4]
    e, w, n = math.hypot(ec, es), math.atan2(es, ec), 2 * math.pi / P
    a = (mu / n ** 2) ** (1 / 3)
    f = math.pi / 2 - w         # true anomaly at transit
    E = 2 * math.atan2(math.sqrt(1 - e) * math.sin(f / 2), math.sqrt(1 + e) * math.cos(f / 2))
    M = E - e * math.sin(E) + n * (t - tc)
    E = M
    for _ in range(50):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    q, rate = math.sqrt(1 - e * e), n / (1 - e * math.cos(E))
    pos = (a * (math.cos(E) - e), a * q * math.sin(E))
    vel = (-a * math.sin(E) * rate, a * q * math.cos(E) * rate)
    i, om = inclination(p), math.radians(p[5])

    def turn(v):
        u = math.cos(w) * v[0] - math.sin(w) * v[1]
        s = math.sin(w) * v[0] + math.cos(w) * v[1]
        return np.array([math.cos(om) * u - math.sin(om) * s * math.cos(i),
                         math.sin(om) * u + math.cos(om) * s * math.cos(i), s * math.sin(i)])
    return turn(pos), turn(vel)


def pull(x, m):
    a = np.zeros((3, 3))
    for i, j in ((0, 1), (0, 2), (1, 2)):
        d = x[j] - x[i]
        g = G * d / (d @ d) ** 1.5
        a[i] += m[j] * g
        a[j] -= m[i] * g
    return a


W = (0.784513610477560, 0.235573213359357, -1.17767998417887)
W = W + (1 - 2 * sum(W),) + W[::-1]     # Yoshida 6th-order steps


def advance(x, v, m, h):
    for w in W:
        x = x + 0.5 * w * h * v
        v = v + w * h * pull(x, m)
        x = x + 0.5 * w * h * v
    return x, v


def transits(inner=INNER, outer=OUTER, end=END):
    """[(time, b in stellar radii, length in hours)] for each planet."""
    m = (M_STAR, 10 ** inner[6] * M_JUP, 10 ** outer[6] * M_JUP)
    x, v = np.zeros((3, 3)), np.zeros((3, 3))
    x[1], v[1] = orbit_to_xyz(G * (m[0] + m[1]), inner, START)
    x2, v2 = orbit_to_xyz(G * sum(m), outer, START)
    x[2] = x2 + x[1] * m[1] / (m[0] + m[1])
    v[2] = v2 + v[1] * m[1] / (m[0] + m[1])
    mm = np.array(m)
    x, v = x - mm @ x / mm.sum(), v - mm @ v / mm.sum()
    along = lambda x, v, i: (x[i] - x[0])[:2] @ (v[i] - v[0])[:2]   # zero at mid-transit
    out, old, t = ([], []), [along(x, v, 1), along(x, v, 2)], START
    while t < end:
        x0, v0 = x, v
        x, v = advance(x, v, m, STEP)
        for i in (1, 2):
            new = along(x, v, i)
            if old[i - 1] < 0 <= new and x[i][2] > x[0][2]:
                lo, hi = 0.0, STEP
                while hi - lo > 1e-6:
                    mid = (lo + hi) / 2
                    if along(*advance(x0, v0, m, mid), i) < 0:
                        lo = mid
                    else:
                        hi = mid
                xs, vs = advance(x0, v0, m, lo)
                b = math.hypot(*(xs[i] - xs[0])[:2]) / (R_STAR * R_SUN)
                speed = math.hypot(*(vs[i] - vs[0])[:2]) / (R_STAR * R_SUN)
                k = (inner, outer)[i - 1][7]
                out[i - 1].append((t + lo, b, 48 * math.sqrt(max((1 + k) ** 2 - b * b, 0)) / speed))
            old[i - 1] = new
        t += STEP
    return [np.array(o) for o in out]


def date(t):
    return (datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=t + 2457000 - 2451545)).strftime('%Y-%m-%d %H:%M')


if __name__ == '__main__':
    with open(os.path.join(HERE, 'transits.csv')) as f:
        rows = list(csv.DictReader(f))
    model = transits()
    i1, i2 = inclination(INNER), inclination(OUTER)
    tilt = math.acos(math.cos(i1) * math.cos(i2) + math.sin(i1) * math.sin(i2) * math.cos(math.radians(OUTER[5] - INNER[5])))
    print('Masses %.2f and %.2f Jupiters (star: %.2f Suns); orbits tilted by %.1f degrees'
          % (10 ** INNER[6], 10 ** OUTER[6], M_STAR, math.degrees(tilt)))
    print('\nplanet  orbit  measured time  model-measured  measured length  model length')
    for name, mod in zip(('inner', 'outer'), model):
        r = [q for q in rows if q['planet'] == name]
        n = np.array([int(q['orbit']) for q in r])
        t = np.array([float(q['mid_time_BJD_minus_2457000']) for q in r])
        e = np.array([float(q['time_error_min']) for q in r])
        near = np.array([mod[abs(mod[:, 0] - x).argmin()] for x in t])
        miss = (near[:, 0] - t) * 1440
        for q, x, d, m in zip(r, t, miss, near):
            print('%-6s %5s %13.4f %+11.1f min %11s h %13.2f h' % (name, q['orbit'], x, d, q['length_h'], m[2]))
        steady = (t - np.polyval(np.polyfit(n, t, 1, w=1 / e), n)) * 1440
        print('  %s: worst miss %.1f min with the gravity model, %.0f min with a steady period\n'
              % (name, abs(miss).max(), abs(steady).max()))
    print('Lengths are not defined identically: the model gives first to last contact, while the')
    print('table comes from fitting one fixed transit shape, so differences of up to a few tenths')
    print('of an hour are expected. Compare the trends.\n')
    print('Next transits from this single best fit (BJD/TDB clock, about a minute from UTC).')
    print('transits_2027.csv uses the middle of many fits, so it differs by up to about 15 minutes:')
    for name, mod in zip(('inner', 'outer'), model):
        print(' ', name, ', '.join(date(x) for x in mod[mod[:, 0] > 4400][:3, 0]))
