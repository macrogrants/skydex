# Fits the velocity line of Yaqui to stars.csv: every star on the track with the published motion, whatever its velocity.
# velocity = v0 + slope * phi1, with a spread of its own, on top of a broad halo background. Then the same without parts of the data, and counts off the track.
# run: uv run --with numpy python fit_velocity.py
import csv, numpy as np
rng = np.random.default_rng(1)
S = list(csv.DictReader(open('stars.csv'))); F = list(csv.DictReader(open('off_track.csv')))
col = lambda T, k: np.array([float(r[k]) for r in T])
RRL = {'4427517206596350464', '4429057244429443840', '4430565946181543808'}       # RR Lyrae stars: their velocity changes over the cycle

def sun(ra, dec):                                          # part of a velocity that is the Sun's own motion (11.1, 245.2, 7.2 km/s)
    a, d = np.radians(ra), np.radians(dec); x = np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)])
    R = np.array([[-.0548755604, -.8734370902, -.4838350155], [.4941094279, -.4448296300, .7469822445], [-.8676661490, -.1980763734, .4559837762]])
    return np.array([11.1, 245.24, 7.25]) @ (R @ x)

def fit(T, n=30000):
    x, v, e = col(T, 'phi1_deg'), col(T, 'velocity'), col(T, 'velocity_error'); g = v + sun(col(T, 'ra_deg'), col(T, 'dec_deg'))
    N = lambda q, s: np.exp(-.5*(q/s)**2)/s/2.5066
    B = .6*N(g, 110) + .4*N(g, 60)
    def lp(p):
        v0, s, ls, f = p
        if not (-400 < v0 < 400 and abs(s) < 15 and -1 < ls < 3.5 and 0 < f < 1): return -1e99
        return np.log(f*N(v-v0-s*x, np.hypot(np.exp(ls), e)) + (1-f)*B).sum() + .5*ls
    p = max(([v0, s, 1.8, .4] for v0 in np.arange(-390, 391, 6.) for s in np.arange(-9, 9.1, 1.5)), key=lp); p = np.array(p); L = lp(p); C = []    # blind start: whole range of velocities
    for i in range(n):
        q = p + np.array([.8, .19, .11, .044])*rng.normal(size=4)*1.2; l = lp(q)
        if np.log(rng.random()) < l-L: p, L = q, l
        if i > n//6 and i % 5 == 0: C.append(p.copy())
    C = np.array(C); C[:, 2] = np.exp(C[:, 2]); return C

def show(name, T):
    C = fit(T); q = np.percentile(C, [16, 50, 84], axis=0)
    print(f'{name:42s} {len(T):4d} stars: v0 {q[1,0]:7.1f} (+{q[2,0]-q[1,0]:.1f} -{q[1,0]-q[0,0]:.1f}) km/s, slope {q[1,1]:5.2f} ({q[0,1]:.2f} to {q[2,1]:.2f}) km/s per deg, spread {q[1,2]:.1f} ({q[0,2]:.1f} to {q[2,2]:.1f}), 95% below {np.percentile(C[:,2],95):.1f}; stars in the line {q[1,3]*len(T):.0f}'); return q[1]

if __name__ == '__main__':
    b = show('all', S)
    show('DESI alone', [r for r in S if r['surveys'] == 'DESI'])
    show('without DESI', [r for r in S if 'DESI' not in r['surveys']])
    show('without the RR Lyrae stars', [r for r in S if r['gaia_dr4_source_id'] not in RRL])
    show('inside the published length', [r for r in S if abs(float(r['phi1_deg'])) < 8.2])
    near = lambda T, w=20: int((abs(col(T, 'velocity')-b[0]-b[1]*col(T, 'phi1_deg')) < w).sum())
    I = [r for r in S if abs(float(r['phi1_deg'])) < 8.2 and abs(float(r['offset_deg'])) < 2 and not (r['metallicity'] and float(r['metallicity']) > -1.2)]; J = [r for r in F if abs(float(r['phi1_deg'])) < 8.2]
    print(f'within 20 km/s of the line, published length: on the track (2 deg) {near(I)} of {len(I)}; 4 to 11 deg off it {near(J)} of {len(J)}, from 3.5 times the area')
