"""Control 6b for the default channel, done properly. A full shift of the ACS catalogue (cutflow_sh*.txt) removes every true
counterpart and so gives an upper bound (about 53 'clean significant stars' per shift). In the real configuration a chance
pairing can only happen to a Roman object WITHOUT a true ACS counterpart. Those are the Roman point-like orphans (no ACS
source within 1.0"); here they are paired against the shifted ACS catalogue with the default-channel rules, and the count
is scaled by 1/(1-p_any), p_any = fraction of orphans that get any shifted ACS source within 1.0"."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *
O = W + "/cosmos"
F = pd.read_parquet(O + "/first_acs.parquet"); RO = pd.read_parquet(O + "/roman_orphans.parquet")
ra0, dec0 = RO.ra0.iloc[0], RO.dec0.iloc[0]
fx, fy = tan_project(F.ra.values, F.dec.values, ra0, dec0)
P = np.c_[RO.xi.values, RO.eta.values]
lines = ["Roman point-like orphans inside ACS coverage: %d" % len(RO)]
tot = []
for nm, (sx, sy) in dict(E=(20, 0), W=(-20, 0), N=(0, 20), S=(0, -20), NE=(14, 14), SW=(-14, -14), NW=(-14, 14), SE=(14, -14)).items():
    t = cKDTree(np.c_[fx + sx, fy + sy])
    d, j = t.query(P, k=2)
    anyw = d[:, 0] < R_DEF
    star = anyw & F.star.values[j[:, 0]]
    # R1: no second ACS source within 1.5" of the Roman position or of the ACS position, flags = 0; Roman neighbour; R3; R4
    d2 = t.query(np.c_[fx[j[:, 0]] + sx, fy[j[:, 0]] + sy], k=2)[0][:, 1]
    clean = star & (d[:, 1] >= R_BLEND) & (d2 >= R_BLEND) & ~F.flagbad.values[j[:, 0]] & (RO.r_nn.values >= R_BLEND) & ~RO.R4.values & ~F.edgebad.values[j[:, 0]] & (F.mag.values[j[:, 0]] >= 16.5)
    c = F.mag.values[j[:, 0]] - RO.mag_f158.values
    ucd = clean & (c >= 2.8)
    pm = 1e3 * d[:, 0] / 22.6
    sc = 1 / (1 - anyw.mean())
    lines.append("shift %-2s: any ACS source within 1.0\": %d (p_any %.3f); star class: %d; clean star pairs: %d (of which colour >= 2.8: %d; pm<22: %d, 22-45: %d); scaled clean: %.1f" % (
        nm, anyw.sum(), anyw.mean(), star.sum(), clean.sum(), ucd.sum(), (clean & (pm < 22)).sum(), (clean & (pm >= 22)).sum(), clean.sum() * sc))
    tot.append((clean.sum() * sc, ucd.sum() * sc, (clean & (pm < 22)).sum() * sc))
tot = np.array(tot)
lines.append("MEAN expected chance pairings among clean stars in the real default channel: %.1f +/- %.1f (colour >= 2.8, i.e. UCD class: %.1f; with pm < 22 mas/yr: %.1f)" % (tot[:, 0].mean(), tot[:, 0].std(), tot[:, 1].mean(), tot[:, 2].mean()))
open(O + "/chance_default.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
