"""orbit.py: tilt of the 15.9-hour orbit of Gaia DR4 3719202126535830912 and the mass of its companion.
Reads positions.csv, velocities.csv and control_visits.csv; prints every step, writes numbers.json and the three small tables behind the figure.
Needs numpy only; takes about a minute.   uv run --with numpy python orbit.py"""
import csv, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)) + '/'
rng = np.random.default_rng(20261224)
PLX = 25.8425            # mas, Gaia DR4 (gaia_source)
P_DR4 = 0.6616053350     # days, DR4 velocity orbit
AU = 1.495978707e8       # km
OUT = {}

def table(name): return list(csv.DictReader(open(H + name)))
def col(R, k): return np.array([float(r[k]) for r in R])
def q5(x): return [float(v) for v in np.quantile(x, [.5, .16, .84, .025, .975])]
def show(name, x, f='%.3f'):
    v = q5(x); OUT[name] = dict(median=round(v[0], 4), range68=[round(v[1], 4), round(v[2], 4)], range95=[round(v[3], 4), round(v[4], 4)])
    print(f'  {name}: ' + (f + '  (68%% ' + f + ' to ' + f + ', 95%% ' + f + ' to ' + f + ')') % tuple(v))

# ---------- models: Gaia measures one coordinate w along the scan direction (angle th from north through east)
def straight(v, order=1):
    """position, parallax, proper motion; order 3 adds acceleration and its change (jerk)"""
    s, c, t = np.sin(v['th']), np.cos(v['th']), v['yr']
    X = [s, c, v['pf'], s*t, c*t]
    if order == 3: X += [s*t*t/2, c*t*t/2, s*t**3/6, c*t**3/6]
    return np.column_stack(X)
def orbit(v, P, T0):
    """circular orbit with free size, tilt and direction: four linear numbers. T0 = moment of fastest recession"""
    u = 2*np.pi*(v['day'] - T0)/P; s, c = np.sin(v['th']), np.cos(v['th'])
    return np.column_stack([c*np.cos(u), c*np.sin(u), s*np.cos(u), s*np.sin(u)])
def solve(X, y, e):
    A = X/e[:, None]; p = np.linalg.lstsq(A, y/e, rcond=None)[0]; r = y - X@p
    return p, float(((r/e)**2).sum()), r, np.linalg.pinv(A.T@A)
def extra(X, y, e):
    """extra error that brings chi-squared down to the number of degrees of freedom (0 if none is needed)"""
    dof = len(y) - X.shape[1]
    if solve(X, y, e)[1] <= dof: return 0.
    lo, hi = 0., 5.
    for _ in range(45):
        m = (lo + hi)/2; lo, hi = (m, hi) if solve(X, y, np.hypot(e, m))[1] > dof else (lo, m)
    return hi
def size_tilt(p):
    """semi-axis (mas) and tilt (deg) of the ellipse from the four linear numbers"""
    sv = np.linalg.svd(np.array([[p[0], p[1]], [p[2], p[3]]]), compute_uv=False); return sv[0], np.degrees(np.arccos(sv[1]/sv[0]))
def phase(p):
    """by how much of a cycle the orbit runs late against the velocities; the positions alone cannot tell half a cycle"""
    return float(((np.arctan2(2*(p[0]*p[1] + p[2]*p[3]), p[0]**2 + p[2]**2 - p[1]**2 - p[3]**2)/4/np.pi) + .25) % .5 - .25)
def companion(f, m1, sini):
    """solves (m2 sin i)^3/(m1+m2)^2 = f"""
    f, m1, sini = np.broadcast_arrays(np.asarray(f, float), m1, sini); lo, hi = np.full(f.shape, .01), np.full(f.shape, 30.)
    for _ in range(60): x = (lo + hi)/2; g = (x*sini)**3/(m1 + x)**2 < f; lo = np.where(g, x, lo); hi = np.where(g, hi, x)
    return x

# ---------- 1. velocities
R = table('velocities.csv'); tr, vr, er = col(R, 'day'), col(R, 'velocity_km_s'), col(R, 'error_km_s')
def vfit(P, e): A = np.column_stack([np.ones(len(tr)), np.cos(2*np.pi*tr/P), np.sin(2*np.pi*tr/P)]); return solve(A, vr, e)
Ps = 1/np.arange(.05, 6, .000025); c2 = np.array([vfit(P, er)[1] for P in Ps]); k = c2.argmin(); away = abs(1/Ps - 1/Ps[k]) > .003
fine = np.linspace(Ps[k]*(1 - 2e-5), Ps[k]*(1 + 2e-5), 4001); P0 = fine[np.argmin([vfit(P, er)[1] for P in fine])]
p, x2, r, _ = vfit(P0, er); K0 = np.hypot(p[1], p[2]); T0 = np.arctan2(p[2], p[1])/2/np.pi*P0; T0 = (T0 + P0/2) % P0 - P0/2
a1 = K0*86400*P0/2/np.pi/AU
print('1. VELOCITIES (18): P %.7f d, half-swing %.1f km/s, chi2 %.0f; next best period %.4f d, chi2 %.0f' % (P0, K0, x2, Ps[away][c2[away].argmin()], c2[away].min()))
print('   smallest possible orbit of the visible star (edge-on): %.5f au = %.3f mas' % (a1, a1*PLX))
OUT['velocity_period_d'] = round(P0, 7); OUT['velocity_half_swing_km_s'] = round(float(K0), 1); OUT['smallest_orbit_mas'] = round(float(a1*PLX), 3)

# ---------- 2. positions, one mean per visit
R = table('positions.csv'); ccd = dict(visit=col(R, 'visit').astype(int), yr=col(R, 'year'), day=col(R, 'day'), th=np.radians(col(R, 'scan_deg')), pf=col(R, 'parallax_factor'), w=col(R, 'position_mas'), e=col(R, 'error_mas'))
def visit_means(d):
    o = []
    for n in np.unique(d['visit']):
        m = d['visit'] == n; W = 1/d['e'][m]**2; g = lambda k: (d[k][m]*W).sum()/W.sum()
        o.append([g('yr'), g('day'), g('th'), g('pf'), g('w'), max(W.sum()**-.5, d['w'][m].std(ddof=1)/m.sum()**.5)])
    return dict(zip(('yr', 'day', 'th', 'pf', 'w', 'e'), np.array(o).T))
v = visit_means(ccd); X, O = straight(v), orbit(v, P_DR4, T0)
j0 = extra(X, v['w'], v['e']); _, _, r0, _ = solve(X, v['w'], np.hypot(v['e'], j0))
XO = np.column_stack([X, O]); j1 = extra(XO, v['w'], v['e']); e1 = np.hypot(v['e'], j1); p, x1, r1, C = solve(XO, v['w'], e1); gain = solve(X, v['w'], e1)[1] - x1
a, tilt = size_tilt(p[5:]); draws = np.array([size_tilt(z) for z in rng.multivariate_normal(p[5:], C[5:, 5:], 4000)])
nv = len(v['w']); boot = []; late = []
for _ in range(1000):
    k = rng.integers(0, nv, nv); z = solve(XO[k], v['w'][k], e1[k])[0][5:]; boot.append(size_tilt(z)[0]); late.append(phase(z))
print('2. POSITIONS (%d visits, %d CCD readings): scatter around straight motion %.3f mas, with the orbit %.3f mas; chi2 gain %.0f for 4 numbers' % (nv, len(ccd['w']), r0.std(), r1.std(), gain))
print('   free orbit at the velocity period: size %.3f mas (bootstrap over visits %.3f to %.3f), tilt from its shape alone %.0f deg' % (a, *np.quantile(boot, [.16, .84]), tilt))
OUT.update(visits=nv, scatter_without_orbit_mas=round(float(r0.std()), 3), scatter_with_orbit_mas=round(float(r1.std()), 3), free_orbit_mas=round(float(a), 3), free_orbit_bootstrap68=[round(float(z), 3) for z in np.quantile(boot, [.16, .84])])
print('   phase of the free orbit against the velocities: %+.3f +- %.3f cycles' % (phase(p[5:]), np.std(late))); OUT['phase_against_velocities_cycles'] = [round(phase(p[5:]), 3), round(float(np.std(late)), 3)]
# size and phase taken from the velocities (companion dark); only the tilt and the direction on the sky are fitted
def dark(ci, Om): s = a1*PLX/np.sqrt(1 - ci*ci); return s*np.array([np.cos(Om), -ci*np.sin(Om), np.sin(Om), ci*np.cos(Om)])
Qv = np.linalg.qr(X/e1[:, None])[0]; yv = v['w']/e1; yv = yv - Qv@(Qv.T@yv); Zv = O/e1[:, None]; Zv = Zv - Qv@(Qv.T@Zv)
def scan(cis, Oms):
    c = np.array([[((yv - Zv@dark(ci, Om))**2).sum() for Om in Oms] for ci in cis]); i, k = np.unravel_index(c.argmin(), c.shape); return cis[i], Oms[k], c[i, k]
ci, Om, x2f = scan(np.linspace(-.98, .98, 99), np.radians(np.arange(0, 360, 3.))); ci, Om, x2f = scan(np.linspace(ci - .02, ci + .02, 41), Om + np.radians(np.linspace(-3, 3, 61)))
pd_ = dark(ci, Om); ps = solve(X, v['w'] - O@pd_, e1)[0]
print('   size and phase fixed by the velocities, only tilt and direction fitted: chi2 %.1f for %d visits (%.0f without an orbit), tilt %.0f deg, direction %.0f deg' % (x2f, nv, yv@yv, np.degrees(np.arccos(abs(ci))), np.degrees(Om) % 360))
OUT['size_and_phase_from_velocities'] = dict(chi2=round(float(x2f), 1), chi2_without_orbit=round(float(yv@yv), 1), tilt_deg=round(float(np.degrees(np.arccos(abs(ci)))), 1))
np.savetxt(H + 'orbit_measured.csv', np.column_stack([v['day'], O@pd_, v['w'] - X@ps, e1]), delimiter=',', fmt='%.5f', header='day,orbit_mas,measured_mas,error_mas', comments='')

# ---------- 3. the same fit on single stars
R = table('control_visits.csv'); S = {}
for r in R: S.setdefault(r['source_id'], []).append(r)
def stars():
    for i, r in S.items(): yield i, dict(yr=col(r, 'year'), day=col(r, 'day'), th=np.radians(col(r, 'scan_deg')), pf=col(r, 'parallax_factor'), w=col(r, 'position_mas'), e=np.maximum(col(r, 'error_mas'), .02))
A, G, B = [], [], []
for i, d in stars():
    Xc, Oc = straight(d), orbit(d, P_DR4, T0); XOc = np.column_stack([Xc, Oc]); e = np.hypot(d['e'], extra(XOc, d['w'], d['e'])); pc, x, _, _ = solve(XOc, d['w'], e); A.append(size_tilt(pc[5:])[0]); G.append(solve(Xc, d['w'], e)[1] - x)
    ci, Om = np.cos(np.radians(79)), rng.uniform(0, 2*np.pi); fake = .246*np.array([np.cos(Om), -ci*np.sin(Om), np.sin(Om), ci*np.cos(Om)]); B.append(size_tilt(solve(XOc, d['w'] + Oc@fake, e)[0][5:])[0])
print('3. CONTROLS (%d single stars, same fit): size median %.3f, largest %.3f mas; chi2 gain at most %.0f; an orbit of 0.246 mas planted in them comes back as %.3f +- %.3f' % (len(A), np.median(A), max(A), max(G), np.mean(B), np.std(B)))
open(H + 'control_sizes.csv', 'w').write('source_id,size_mas\n' + ''.join('%s,%.4f\n' % (i, z) for (i, _), z in zip(stars(), A)))
OUT.update(control_stars=len(A), control_size_median_mas=round(float(np.median(A)), 3), control_size_largest_mas=round(max(A), 3), planted_246_found=[round(float(np.mean(B)), 3), round(float(np.std(B)), 3)])

# ---------- 4. period search in the positions alone
e0 = np.hypot(v['e'], j0); Q = np.linalg.qr(X/e0[:, None])[0]; y = v['w']/e0; y = y - Q@(Q.T@y)
def power(f):
    Z = orbit(v, 1/f, 0.)/e0[:, None]; Z = Z - Q@(Q.T@Z); z = np.linalg.qr(Z)[0].T@y; return z@z
F = np.arange(1/3, 1/.3, 1/span/12) if (span := np.ptp(v['day'])) else None
W = np.array([power(f) for f in F]); k = W.argmax(); f_ = np.linspace(F[k] - 2/span/12, F[k] + 2/span/12, 401); best = 1/f_[np.argmax([power(f) for f in f_])]; far = abs(F - 1/best) > .01
print('4. PERIOD SEARCH in the positions alone (%d periods, 0.3 to 3 d): highest peak at %.5f d (velocities %.5f d), chi2 drop %.1f of %.1f; next peak %.4f d, %.1f' % (len(F), best, P0, W[k], y@y, 1/F[far][W[far].argmax()], W[far].max()))
OUT['period_from_positions_d'] = round(float(best), 5)
n = 12*8; m = len(F)//n*n; top = W[:m].reshape(-1, n).argmax(1) + np.arange(m//n)*n     # highest point of each short stretch, for the figure
np.savetxt(H + 'period_search.csv', np.column_stack([1/F[top], W[top]]), delimiter=',', fmt=('%.6f', '%.2f'), header='period_d,chi2_drop', comments='')

# ---------- 5. positions and velocities together (Metropolis walk; straight motion solved exactly at each step)
Xs, sn, cs = X, np.sin(v['th']), np.cos(v['th'])
def lnp(q, light):
    dP, T, K, g, jr, ci, Om, ja = q[:8]; Fl = q[8] if light else 1.
    if not (0 < jr < 30 and abs(ci) < 1 and 0 <= ja < .3 and 0 < Fl < 2): return -np.inf
    P = P_DR4 + dP*1e-6; s2 = er**2 + jr**2; l = -.5*((vr - g - K*np.cos(2*np.pi*(tr - T)/P))**2/s2 + np.log(s2)).sum()
    a = Fl*K*86400*P/2/np.pi/AU*PLX/np.sqrt(1 - ci*ci); u = 2*np.pi*(v['day'] - T)/P; x, z = a*np.cos(u), a*np.sin(u)*ci
    d = v['w'] - (x*np.cos(Om) - z*np.sin(Om))*cs - (x*np.sin(Om) + z*np.cos(Om))*sn; w = 1/np.hypot(np.maximum(v['e'], .02), ja)
    q_, r_ = np.linalg.qr(Xs*w[:, None]); b = d*w; b = b - q_@(q_.T@b); return l - .5*(b@b) + np.log(w).sum() - np.log(abs(np.diag(r_))).sum()
def walk(light, n=50000, walkers=4):
    q0 = np.array([0, T0, 154., -23, 4., .19, np.radians(344), .01, 1.])[:9 if light else 8]; st = .5*np.array([1.2, .0012, 1., .9, .7, .03, .03, .006, .03])[:len(q0)]; o = []
    for _ in range(walkers):
        q = q0 + .5*st*rng.normal(size=len(q0)); q[7] = abs(q[7]); l = lnp(q, light)
        for i in range(n):
            z = q + st*rng.normal(size=len(q)); z[7] = abs(z[7]); lz = lnp(z, light)
            if np.log(rng.uniform()) < lz - l: q, l = z, lz
            if i > n//5 and i % 10 == 0: o.append(q.copy())
    return np.array(o)
print('5. POSITIONS AND VELOCITIES TOGETHER')
D = walk(False); si = np.sqrt(1 - D[:, 5]**2); f = 1.036149e-7*D[:, 2]**3*(P_DR4 + D[:, 0]*1e-6)
show('tilt_deg', np.degrees(np.arcsin(si)), '%.1f'); show('mass_function_msun', f)
for m, s in ((.76, .04), (.73, .03), (.80, .04)): show('companion_msun_if_K_dwarf_%.2f+-%.2f' % (m, s), companion(f, np.abs(rng.normal(m, s, len(f))), si))
print('   smallest companion mass (edge-on): ' + ', '.join('%.3f for %.2f' % (companion(np.median(f), m, 1.), m) for m in (.73, .76, .80)))
D = walk(True); m1 = np.abs(rng.normal(.76, .04, len(D))); f = 1.036149e-7*D[:, 2]**3*P_DR4; m2 = companion(f, m1, np.sqrt(1 - D[:, 5]**2))
show('light_factor', D[:, 8]); show('companion_share_of_G_light', (1 - D[:, 8])/(1 + m1/m2))
l = 2*10**(-.4*(9.75 - 6.18)); l /= 1 + l; print('   two M dwarfs of 0.45 solar masses (M_G 9.75 each, the K dwarf 6.18) would give %.0f%% of the light and a light factor of %.2f' % (100*l, 1 - l*(1 + .76/.90)))

# ---------- 6. the DR4 acceleration, with and without the orbit in the model
print('6. ACCELERATION (DR4 lists a change of acceleration of 0.159 +- 0.028 mas/yr^3 in declination, significance 5.8)')
def jerk(d, with_orbit):
    M = straight(d, 3); M = np.column_stack([M, orbit(d, P_DR4, T0)]) if with_orbit else M; e = np.hypot(d['e'], extra(M, d['w'], d['e'])); p, _, _, C = solve(M, d['w'], e)
    return float(np.sqrt(p[7:9]@np.linalg.solve(C[7:9, 7:9], p[7:9]))), p[8], C[8, 8]**.5
for nm, d in (('nine_CCDs_counted_separately', ccd), ('one_error_per_visit', v)):
    a, b = jerk(d, False), jerk(d, True); print('   %s: without orbit %.1f sigma (%.3f +- %.3f in declination), with orbit %.1f sigma (%.3f +- %.3f)' % (nm.replace('_', ' '), *a, *b)); OUT['jerk_sigma_' + nm] = dict(without_orbit=round(a[0], 1), with_orbit=round(b[0], 1), dec_without=[round(float(a[1]), 3), round(float(a[2]), 3)], dec_with=[round(float(b[1]), 3), round(float(b[2]), 3)])
q = np.zeros(4); inc = np.radians(79.); Om = np.radians(344); q[:] = .246*np.array([np.cos(Om), -np.cos(inc)*np.sin(Om), np.sin(Om), np.cos(inc)*np.cos(Om)])
fake = dict(ccd); fake['w'] = orbit(ccd, P_DR4, T0)@q; M = straight(ccd, 3); pf = solve(M, fake['w'], np.hypot(ccd['e'], .11))[0]; print('   the orbit alone, without noise, seen at these moments and angles: %.3f mas/yr^3 in declination' % pf[8]); OUT['jerk_dec_faked_by_orbit_alone'] = round(float(pf[8]), 3)
json.dump(OUT, open(H + 'numbers.json', 'w'), indent=1)
