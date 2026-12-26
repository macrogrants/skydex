"""old_positions.py: total mass of HD 29125 and BD+70 720 WITHOUT the bends. Gaia gives place and motion of one star relative to the other in 2017.5;
older measures say where it stood before. Unknown are the depth and the speed along the line of sight. For each total mass the best orbit is searched and its misfit (chi2) printed.
Old places: Fourth Interferometric Catalog (HD 29125: 2007, 2014; BD+70 720: Hipparcos 1991, speckle 2004), Tokovinin et al. 2020 (HD 29125: 2019) and Washington Double Star Catalog (HD 29125: 2024; BD+70 720: 1905 and 2014; all rounded). The errors are our own estimates."""
import numpy as np
from weigh import V, fit, weigh, GM
def move(r0, v0, mu, t):                                               # two-body motion for time t (universal variable), arrays of trial orbits
    r = np.sqrt((r0 ** 2).sum(1)); vr = (r0 * v0).sum(1) / r; al = 2 / r - (v0 ** 2).sum(1) / mu; q = np.sqrt(mu); x = q * al * t
    for _ in range(35):
        z = np.maximum(al * x * x, 1e-9); s = np.sqrt(z); C, S = (1 - np.cos(s)) / z, (s - np.sin(s)) / s ** 3
        F = r * vr / q * x * x * C + (1 - al * r) * x ** 3 * S + r * x - q * t; D = r * vr / q * x * (1 - al * x * x * S) + (1 - al * r) * x * x * C + r; x = x - np.clip(F / D, -5, 5)
    z = np.maximum(al * x * x, 1e-9); s = np.sqrt(z); C, S = (1 - np.cos(s)) / z, (s - np.sin(s)) / s ** 3
    return (1 - x * x / r * C)[:, None] * r0 + (t - x ** 3 / q * S)[:, None] * v0
def run(name, old, swap, light):
    p, k, _ = fit(np.array(V[name, 'heavy']), np.array(V[name, 'partner'])); m, rel = weigh(p, k); x0, v0 = rel[:2] / m[0], rel[2:] / m[0]
    def misfit(M, z, u):                                               # u = line-of-sight speed as a share of the escape speed left
        r = np.sqrt(x0 @ x0 + z * z); left = 2 * GM * M / r - v0 @ v0; ok = left > 0; vz = u * np.sqrt(np.maximum(left, 0)); n = len(z)
        R, U = np.column_stack([np.full(n, x0[0]), np.full(n, x0[1]), z]), np.column_stack([np.full(n, v0[0]), np.full(n, v0[1]), vz]); c = np.where(ok, 0., 1e9)
        with np.errstate(all='ignore'):
            for t, pa, s, epa, es in old:
                q = move(R, U, GM * M, t - 2017.5)[:, :2] * m[0]; a = np.radians(pa); e, f = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
                c = c + np.min([((g * q @ e - s) / es) ** 2 + ((g * q @ f) / (s * np.radians(epa))) ** 2 for g in ((1, -1) if swap else (1,))], axis=0)
        return np.where(np.isfinite(c), c, 1e9)
    rng = np.random.default_rng(3); out = []
    for M in np.arange(1.5, 4.01, .1):
        z, u = rng.uniform(-60, 60, 4000), rng.uniform(-.995, .995, 4000); c = misfit(M, z, u)
        for w in np.geomspace(6, .002, 14):                            # close in on the best few
            b = np.argsort(c)[:20]; z2, u2 = np.repeat(z[b], 40) + rng.normal(0, w, 800), np.clip(np.repeat(u[b], 40) + rng.normal(0, w / 30, 800), -.999, .999); z, u, c = np.r_[z[b], z2], np.r_[u[b], u2], np.r_[c[b], misfit(M, z2, u2)]
        out.append((M, c.min()))
    o = np.array(out); lo = o[:, 1].min(); fits = o[o[:, 1] < lo + 9, 0]; print(f"{name}: two normal stars {light:.2f}; misfit < best + 9 for total mass {fits.min():.1f} to {fits.max():.1f} (search covers 1.5 to 4.0); sum of the two bend masses {m[2] + m[3]:.2f}"); print('   ', '  '.join(f'{M:.1f}:{c:.0f}' for M, c in out))
run('HD 29125 A', [(2007.8234, 276.0, 306, 1., 6), (2014.7584, 340.5, 287.6, .7, 4), (2019.9498, 21.4, 346.2, 1., 6), (2024., 47, 400, 3, 30)], False, 1.56)
run('BD+70 720 (one star of A 1092)', [(1991.25, 86, 215, 4, 20), (2004.1986, 213.0, 192, 1.5, 5)], True, 1.92)      # nearly equal stars: the old places may have the two swapped
print('The same with the first and last place in the Washington Double Star Catalog, 1905 and 2014, both rounded there:')
run('BD+70 720 (one star of A 1092)', [(1905.5, 157, 300, 6, 60), (1991.25, 86, 215, 4, 20), (2004.1986, 213.0, 192, 1.5, 5), (2014.5, 169, 300, 3, 50)], True, 1.92)
