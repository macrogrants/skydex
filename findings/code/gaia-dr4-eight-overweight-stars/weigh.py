"""weigh.py: weighs both stars of each pair in pairs.csv from Gaia's single visits (visits.csv), and compares with their light. Needs numpy. Writes results.csv.
Each star gets a place, a steady motion and a steady bend (acceleration); both share one distance. The bend of one star gives the mass of the other:
mass >= bend x separation^2 / G, with equality if the pair lies flat on the sky. The ratio of the two bends is the mass ratio, whatever the distance or tilt.
Errors: the larger of (a) redrawing the visits 200 times, (b) leaving out one tenth of the time span after the other."""
import csv, numpy as np
rng = np.random.default_rng(1); GM = 4 * np.pi ** 2
V = {}
for r in csv.reader(open('visits.csv')):
    if r[0] != 'name': V.setdefault((r[0], r[1]), []).append([float(x) for x in r[2:]])
T = np.array([[float(x) for x in r[1:]] for r in csv.reader(open('dwarf_table.csv')) if r[0] != 'type'])      # M_G, M_J, M_H, M_K, mass of normal dwarfs
def mass(M, band):                                                     # mass of one normal star of that absolute magnitude
    o = np.argsort(T[:, band]); return float(np.interp(M, T[o, band], T[o, 4]))
def columns(d, sign, first, jerk, blend):
    t, a = d[:, 0], np.radians(d[:, 1]); s, c = np.sin(a), np.cos(a); X = [s, c, s * t, c * t, s * t * t / 2, c * t * t / 2]
    if jerk: X += [s * t ** 3 / 6, c * t ** 3 / 6]
    if blend is not None:                                              # a push toward or away from the partner that depends on their distance along the scan
        u = sign * ((blend[0] + blend[2] * t) * s + (blend[1] + blend[3] * t) * c) / 100; X += [u * np.exp(-u * u / 2 / w ** 2) for w in (.7, 1.4)]
    X = np.column_stack(X); Z = np.zeros_like(X); return np.column_stack([d[:, 2], *(X.T if first else Z.T), *(Z.T if first else X.T)])
def fit(A, B, jerk=False, blend=None, rounds=30):
    X = np.vstack([columns(A, 1, True, jerk, blend), columns(B, -1, False, jerk, blend)]); y, e = np.r_[A[:, 3], B[:, 3]], np.r_[A[:, 4], B[:, 4]]
    a = np.arange(len(y)) < len(A); k = (X.shape[1] - 1) // 2; j = np.array([.3, .3]); h = np.ones(len(y)); p = None
    w = 1 / np.hypot(e, .3); p = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    for n in range(12):                                                # robust start: a few visits were matched to the wrong star
        r = y - X @ p; q = 1.4826 * np.array([np.median(abs(r[a])), np.median(abs(r[~a]))]); w = 1 / np.hypot(e, .1) / np.sqrt(1 + (r / (2 * np.where(a, *q))) ** 2); p = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    r = y - X @ p; q = 1.4826 * np.array([np.median(abs(r[a])), np.median(abs(r[~a]))]); ok = abs(r) < np.maximum(6 * np.where(a, *q), 1.); j = np.maximum(q, .02)
    for n in range(rounds):                                            # extra scatter per star so that chi2 = 1, outliers pulled in
        s = np.hypot(e, np.where(a, *j)); w = np.sqrt(h) / s; p = np.linalg.lstsq((X * w[:, None])[ok], (y * w)[ok], rcond=None)[0]; r = y - X @ p; z = abs(r) / s; h = np.where(z > 2.5, 2.5 / np.maximum(z, 1e-9), 1.)
        for i, m in enumerate((a & ok, ~a & ok)): j[i] = max(j[i] * np.sqrt(np.clip((h[m] * (r[m] / s[m]) ** 2).sum() / max(m.sum() - k, 1), .3, 3)), .01)
    return p, k, j
def weigh(p, k):
    plx, a, b = p[0], p[1:1 + k], p[1 + k:1 + 2 * k]; d = b[:2] - a[:2]; sep = np.hypot(*d); u = d / sep; f = (sep / plx) ** 2 / plx / GM
    pa, pb = a[4:6] @ u, -(b[4:6] @ u); xa, xb = a[4] * u[1] - a[5] * u[0], -(b[4] * u[1] - b[5] * u[0])
    return np.array([plx, sep, pb * f, pa * f, pb / pa, np.degrees(np.arctan2(xa, pa)), np.degrees(np.arctan2(xb, pb)), pa, pb]), np.r_[d, b[2:4] - a[2:4]]      # A = heavy star, B = partner
if __name__ == '__main__':
    OUT = []
    for q in csv.DictReader(open('pairs.csv')):
        A, B = np.array(V[q['name'], 'heavy']), np.array(V[q['name'], 'partner']); p, k, jit = fit(A, B); m, rel = weigh(p, k)
        boot = np.array([weigh(*fit(A[rng.integers(0, len(A), len(A))], B[rng.integers(0, len(B), len(B))], rounds=8)[:2])[0] for _ in range(200)])
        cut = np.quantile(np.r_[A[:, 0], B[:, 0]], np.linspace(0, 1, 11)); cut[0] -= 1; cut[-1] += 1
        jack = np.array([weigh(*fit(A[(A[:, 0] < lo) | (A[:, 0] >= hi)], B[(B[:, 0] < lo) | (B[:, 0] >= hi)], rounds=12)[:2])[0] for lo, hi in zip(cut, cut[1:])])
        e = np.maximum(1.4826 * np.median(abs(boot - np.median(boot, 0)), 0), np.sqrt(.9 * ((jack - jack.mean(0)) ** 2).sum(0)))
        far = lambda d: abs((rel[0] + rel[2] * d[:, 0]) * np.sin(np.radians(d[:, 1])) + (rel[1] + rel[3] * d[:, 0]) * np.cos(np.radians(d[:, 1]))) > 150
        alt = [weigh(*fit(A, B, jerk=True)[:2])[0], weigh(*fit(A, B, blend=rel)[:2])[0], weigh(*fit(A[far(A)], B[far(B)])[:2])[0]]
        dm = 5 * np.log10(100 / m[0]); G, J, H, K = [float(q[x + '_pair']) - dm for x in 'GJHK']; own, oth = [mass(float(q['G_' + x]) - dm, 0) for x in ('heavy', 'partner')]
        twin = 2 * mass(float(q['G_heavy']) - dm + .7526, 0); one = [mass(x, i) for i, x in enumerate((G, J, H, K))]; two = [2 * mass(x + .7526, i) for i, x in enumerate((G, J, H, K))]
        OUT.append(dict(name=q['name'], group=q['group'], distance_pc=1000 / m[0], separation_mas=m[1], separation_au=m[1] / m[0], visits_heavy=len(A), visits_partner=len(B), visits_far_heavy=int(far(A).sum()), visits_far_partner=int(far(B).sum()), extra_scatter_heavy=jit[0], extra_scatter_partner=jit[1], mass_heavy=m[2], mass_heavy_err=e[2], mass_heavy_jerk=alt[0][2], mass_heavy_blend=alt[1][2], mass_heavy_far=alt[2][2],
            mass_partner=m[3], mass_partner_err=e[3], ratio=m[4], ratio_err=e[4], light_heavy=own, light_partner=oth, light_ratio=own / oth, off_axis_partner_bend=m[6], off_axis_partner_bend_err=e[6], off_axis_heavy_bend=m[5], off_axis_heavy_bend_err=e[5], bend_heavy=m[7], bend_heavy_err=e[7], bend_partner=m[8], bend_partner_err=e[8],
            one_star_G=one[0], one_star_J=one[1], one_star_H=one[2], one_star_K=one[3], two_stars_own_light=twin, sigma_two_own=(m[2] - twin) / np.hypot(e[2], .07 * twin), two_stars_G=two[0], two_stars_K=two[3], mass_from_ratio=m[4] * oth, mass_from_ratio_err=m[4] * oth * np.hypot(e[4] / m[4], .07), sigma_G=(m[2] - one[0]) / np.hypot(e[2], .07 * one[0]), sigma_K=(m[2] - one[3]) / np.hypot(e[2], .07 * one[3])))
        o = OUT[-1]; print(f"{o['name']:30s} {o['distance_pc']:4.0f} pc {o['separation_au']:4.1f} au | heavy >= {m[2]:.2f}+-{e[2]:.2f} (jerk {alt[0][2]:.2f}, blend {alt[1][2]:.2f}, far apart {alt[2][2]:.2f}) partner >= {m[3]:.2f}+-{e[3]:.2f} | ratio {m[4]:.2f}+-{e[4]:.2f}, light {own/oth:.2f} | one star G {one[0]:.2f} J {one[1]:.2f} H {one[2]:.2f} K {one[3]:.2f}; two equal stars, own light {twin:.2f} ({o['sigma_two_own']:+.1f}), all G {two[0]:.2f} K {two[3]:.2f} | from ratio {o['mass_from_ratio']:.2f}+-{o['mass_from_ratio_err']:.2f} | sigma {o['sigma_G']:.1f} {o['sigma_K']:.1f} | off axis {m[5]:.0f}+-{e[5]:.0f} {m[6]:.0f}+-{e[6]:.0f} deg", flush=True)
    with open('results.csv', 'w', newline='') as f: w = csv.DictWriter(f, OUT[0]); w.writeheader(); w.writerows([{k: round(v, 4) if isinstance(v, float) else v for k, v in o.items()} for o in OUT])
