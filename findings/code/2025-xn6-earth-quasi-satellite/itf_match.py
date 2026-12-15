"""Find ITF observations near the predicted track of an object (geocentric pre-filter).
usage: itf_match.py HORIZONS_CSV ITF_OBS80 CROSS_DEG
Offsets are measured in the frame of Horizons' 3-sigma ellipse (major axis = line of variations)."""
import sys, numpy as np
hz = open(sys.argv[1]).read().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
from datetime import datetime
def jd_of(s):
    d = datetime.strptime(s.strip(), '%Y-%b-%d %H:%M')
    return 2440587.5 + (d - datetime(1970, 1, 1)).total_seconds() / 86400
H = []
for l in hz:
    f = [x.strip() for x in l.split(',')]
    H.append([jd_of(f[0]), float(f[3]), float(f[4]), float(f[11]), float(f[12]), float(f[13])])
H = np.array(H)
cross = float(sys.argv[3])
def obs80(l):
    y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32])
    jd = 2440587.5 + (datetime(y, m, 1) - datetime(1970, 1, 1)).total_seconds() / 86400 + d - 1
    ra = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600)
    sg = -1 if l[44] == '-' else 1
    de = sg * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
    return jd, ra, de
n = 0
for l in open(sys.argv[2]):
    if len(l) < 80: continue
    try: jd, ra, de = obs80(l)
    except Exception: continue
    if jd < H[0, 0] or jd > H[-1, 0]: continue
    pr = np.interp(jd, H[:, 0], H[:, 1]); pd = np.interp(jd, H[:, 0], H[:, 2])
    smaa = np.interp(jd, H[:, 0], H[:, 3]) / 3600; th = np.radians(np.interp(jd, H[:, 0], H[:, 5]))
    dx = (ra - pr) * np.cos(np.radians(pd)); dy = de - pd
    if abs(dx) > 10 or abs(dy) > 10: continue
    # major axis direction: theta east of north
    ux, uy = np.sin(th), np.cos(th)
    along = dx * ux + dy * uy; perp = -dx * uy + dy * ux
    if abs(perp) < cross and abs(along) < 1.3 * smaa + cross:
        n += 1
        print(f'{l.rstrip()} | along {along:+.3f} deg (3sig {smaa:.3f}) perp {perp*3600:+.0f}"')
print('matches', n, file=sys.stderr)
