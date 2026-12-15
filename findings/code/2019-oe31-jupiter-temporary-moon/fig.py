"""Figure: 2019 OE31's 2094-2107 temporary capture by Jupiter.
usage: fig.py OE31_SBDB GV28_SBDB RESULTS_DIR OUT_PNG"""
import sys, os, json, numpy as np, rebound, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hz
GM_SUN = 1.32712440041279419e11
GM = {'1': 22031.868551, '2': 324858.592, '3': 403503.235625, '4': 42828.375816,
      '5': 126712764.1, '6': 37940584.8418, '7': 5794556.4, '8': 6836527.10058}
MUJ = 2.9591220828559115e-4 * GM['5'] / GM_SUN
RH = 0.35483
BLUE, ORANGE, AQUA, GREY = '#257de0', '#f47230', '#00b894', '#9c9c9c'
TXT, TXT2 = '#191919', '#666666'
y2jd = lambda y: 2451545 + (y - 2000) * 365.25
jd2y = lambda j: 2000 + (np.asarray(j) - 2451545) / 365.25


def path(src, jup_off_at=None, y0=2090.0, y1=2112.0):
    d = json.load(open(src)); cov = d['orbit']['covariance']
    el = {k: float(e['value']) for k, e in zip(cov['labels'], cov['elements'])}; ep = float(cov['epoch'])
    sim = rebound.Simulation(); sim.units = ('day', 'AU', 'Msun')
    for j, pid in enumerate(['10'] + list('12345678')):
        x = hz.vec(pid, ep)
        sim.add(m=1.0 if j == 0 else GM[pid] / GM_SUN, x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5])
    sim.N_active = 9; sim.testparticle_type = 0; sim.t = ep
    a = el['q'] / (1 - el['e'])
    sim.add(primary=sim.particles[0], m=0., a=a, e=el['e'], inc=np.radians(el['i']), Omega=np.radians(el['node']),
            omega=np.radians(el['peri']), M=np.sqrt(sim.G / a ** 3) * (ep - el['tp']))
    sim.integrator = 'ias15'
    t = y2jd(y0) if jup_off_at is None else y2jd(jup_off_at)
    sim.integrate(t, exact_finish_time=1)
    if jup_off_at is not None:
        sim.particles[5].m = 0.0
    T, X, V, S = [], [], [], []
    while t < y2jd(y1):
        t += 2.0; sim.integrate(t, exact_finish_time=1)
        p, J, Sun = sim.particles[9], sim.particles[5], sim.particles[0]
        T.append(t); X.append([p.x - J.x, p.y - J.y, p.z - J.z]); V.append([p.vx - J.vx, p.vy - J.vy, p.vz - J.vz])
        S.append([Sun.x - J.x, Sun.y - J.y])
    return np.array(T), np.array(X), np.array(V), np.array(S)


def rot(X, S):
    # rotating frame: Sun on the -x axis, Jupiter at origin
    ang = np.arctan2(S[:, 1], S[:, 0]) - np.pi
    c, s = np.cos(-ang), np.sin(-ang)
    return c * X[:, 0] - s * X[:, 1], s * X[:, 0] + c * X[:, 1]


oe31, gv28, res, out = sys.argv[1:5]
T, X, V, S = path(oe31)
Tc, Xc, Vc, Sc = path(oe31, jup_off_at=2093.5)
Tg, Xg, Vg, Sg = path(gv28)

plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c8c8c8', 'axes.labelcolor': TXT2, 'xtick.color': TXT2,
                     'ytick.color': TXT2, 'axes.spines.top': False, 'axes.spines.right': False})
fig = plt.figure(figsize=(11, 8.2))
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.25], height_ratios=[1, 0.8], hspace=0.42, wspace=0.28)
a0 = fig.add_subplot(gs[0, 0]); a1 = fig.add_subplot(gs[0, 1]); a2 = fig.add_subplot(gs[1, 1], sharex=a1)
a3 = fig.add_subplot(gs[1, 0])

# (a) rotating-frame path
m = (jd2y(T) >= 2093.5) & (jd2y(T) <= 2109)
x, y = rot(X[m], S[m]); a0.plot(x, y, color=BLUE, lw=2, label='2019 OE31, with Jupiter')
mc = (jd2y(Tc) <= 2101)
xc, yc = rot(Xc[mc], Sc[mc]); a0.plot(xc, yc, '--', color=ORANGE, lw=1.6, label='same, Jupiter switched off in 2093.5')
mg = (jd2y(Tg) >= 2094) & (jd2y(Tg) <= 2109)
xg, yg = rot(Xg[mg], Sg[mg]); a0.plot(xg, yg, color=AQUA, lw=1.0, alpha=0.8, label='2002 GV28 (published capture)')
th = np.linspace(0, 2 * np.pi, 300)
a0.plot(RH * np.cos(th), RH * np.sin(th), color=GREY, lw=1); a0.text(0, RH + 0.03, 'Hill sphere', color=TXT2, ha='center', fontsize=8.5)
a0.plot(3 * RH * np.cos(th), 3 * RH * np.sin(th), ':', color=GREY, lw=0.8)
a0.plot(0, 0, 'o', color=TXT, ms=5); a0.annotate('Jupiter', (0, 0), (0.45, -0.55), fontsize=8.5, color=TXT2, arrowprops=dict(arrowstyle='-', color=GREY, lw=0.6))
a0.annotate('enters 2093', (x[0], y[0]), (x[0] + 0.05, y[0] + 0.12), fontsize=8.5, color=TXT2, arrowprops=dict(arrowstyle='-', color=GREY, lw=0.6))
a0.text(-0.52, 1.05, 'leaves 2109', fontsize=8.5, color=TXT2)
a0.text(1.1, 1.05, '← Sun direction', fontsize=8.5, color=TXT2, ha='right')
a0.set_aspect('equal'); a0.set_xlim(-1.15, 1.15); a0.set_ylim(-1.15, 1.15)
a0.set_xlabel('au (Sun–Jupiter rotating frame)'); a0.set_ylabel('au')
a0.legend(loc='lower left', frameon=False, fontsize=8, bbox_to_anchor=(-0.02, -0.02))
a0.set_title('Path around Jupiter, 2093.5–2109 (Jupiter fixed)', loc='left', fontsize=10.5, color=TXT)

# (b) distance: nominal + clone band
P = np.loadtxt(os.path.join(res, 'oe31_fwd_r_percentiles.csv'), delimiter=',', skiprows=1)
a1.fill_between(P[:, 0], P[:, 2], P[:, 4], color=BLUE, alpha=0.25, lw=0, label='1,000 clones, 5–95% (narrower than the line)')
a1.plot(P[:, 0], P[:, 1], color=BLUE, lw=1.6, label='2019 OE31, nominal')
Pc = np.loadtxt(os.path.join(res, 'oe31_ctl2_r_percentiles.csv'), delimiter=',', skiprows=1)
a1.plot(Pc[:, 0], Pc[:, 1], '--', color=ORANGE, lw=1.4, label='Jupiter switched off in 2093.5')
a1.axhline(RH, color=GREY, lw=1); a1.text(2111.8, RH + 0.03, 'Hill radius', color=TXT2, fontsize=8.5, ha='right')
a1.axhline(3 * RH, color=GREY, lw=0.8, ls=':'); a1.text(2111.8, 3 * RH + 0.03, '3 Hill radii', color=TXT2, fontsize=8.5, ha='right')
a1.axvspan(2094.807, 2107.253, color='#efefef', zorder=0); a1.text(2100.9, 2.32, 'bound to Jupiter\n2094.81–2107.25', color=TXT2, fontsize=8.5, ha='center', va='top')
a1.set_xlim(2090, 2112); a1.set_xticks(range(2090, 2115, 5)); a1.set_ylim(0, 2.4); a1.set_ylabel('distance from Jupiter, au')
a1.legend(loc='upper left', frameon=False, fontsize=8, bbox_to_anchor=(0, 0.83))
a1.set_title('Distance from Jupiter', loc='left', fontsize=10.5, color=TXT)

# (c) Jovicentric eccentricity
def ecc(X, V):
    r = np.linalg.norm(X, axis=1); h = np.cross(X, V)
    ev = np.cross(V, h) / MUJ - X / r[:, None]
    return np.linalg.norm(ev, axis=1)
a2.plot(jd2y(T), ecc(X, V), color=BLUE, lw=1.6, label='2019 OE31')
a2.plot(jd2y(Tg), ecc(Xg, Vg), color=AQUA, lw=1.0, label='2002 GV28')
a2.axhline(1, color=GREY, lw=1); a2.text(2090.3, 1.05, 'e = 1: unbound above, bound below', color=TXT2, fontsize=8.5)
a2.set_ylim(0, 3); a2.set_ylabel('eccentricity of orbit\naround Jupiter'); a2.set_xlabel('year')
a2.legend(loc='upper right', frameon=False, fontsize=8)

# (d) clone result summary
cats = ['clones bound,\nwith Jupiter', 'clones with ≥ 2 loops\ninside 3 Hill radii', '≥ 2 loops, Jupiter\nswitched off in 2093.5']
vals = [100.0, 100.0, 0.0]
a3.barh(cats, vals, color=[BLUE, BLUE, ORANGE], height=0.5)
for i, v in enumerate(vals):
    a3.text(v + 2 if v < 90 else v - 2, i, f'{v:.0f}%', va='center', ha='left' if v < 90 else 'right', color=TXT if v < 90 else 'white', fontsize=9)
a3.set_xlim(0, 100); a3.invert_yaxis(); a3.set_xlabel('share of covariance clones (1,000; control 500)')
a3.set_title('Clones of the JPL orbit', loc='left', fontsize=10.5, color=TXT)
fig.savefig(out, dpi=130, bbox_inches='tight')
print('wrote', out)
