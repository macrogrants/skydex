"""Area searched twice: overlap of the searchable footprints (same definition as in 40_expected.py) of every pair of fields
whose centres are closer than 1.5 deg. Monte-Carlo, 200,000 points over the union box of the pair.
usage: 41_overlap.py      Output: work/ucd/expected/overlap.csv (empty table if no pair overlaps)"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re
from pixlib import in_quad
Fd = pd.read_csv(W + "/fields.csv"); rng = np.random.default_rng(11); rows = []


def polys_of(f):
    FP = pd.read_csv(W + "/%s/footprints.csv" % f); return FP.filt.values, [np.array(re.findall(r"-?\d+\.\d+", s), float).reshape(-1, 2) for s in FP.s_region]


def ok_of(filt, polys, ra, dec):
    cnt = {fl: np.zeros(len(ra), int) for fl in set(filt)}
    for k, p in enumerate(polys): cnt[filt[k]] += in_quad(p, ra, dec, margin_arcsec=4.0)
    g = lambda fl: cnt.get(fl, np.zeros(len(ra), int))
    return (g("f087") >= 1) & (g("f106") >= 1) & (g("f129") >= 1) & (g("f158") >= 1) & (g("f184") >= 1) & (g("f106") + g("f129") + g("f158") >= 2)


F = [f for f in Fd.field if os.path.exists(W + "/%s/footprints.csv" % f)]
for i, a in enumerate(F):
    for b in F[i + 1:]:
        fa = Fd[Fd.field == a].iloc[0]; fb = Fd[Fd.field == b].iloc[0]
        if sep_arcsec(fa.ra, fa.dec, fb.ra, fb.dec) > 1.5 * 3600: continue
        (ta, pa), (tb, pb) = polys_of(a), polys_of(b); allp = np.vstack(pa + pb); ra0, ra1 = allp[:, 0].min(), allp[:, 0].max(); d0, d1 = allp[:, 1].min(), allp[:, 1].max()
        N = 200000; dec = np.degrees(np.arcsin(rng.uniform(np.sin(np.radians(d0)), np.sin(np.radians(d1)), N))); ra = rng.uniform(ra0, ra1, N)
        box = (ra1 - ra0) * (np.degrees(np.sin(np.radians(d1)) - np.sin(np.radians(d0))))
        oa = ok_of(ta, pa, ra, dec); ob = ok_of(tb, pb, ra, dec)
        rows.append(dict(field_a=a, field_b=b, area_a_deg2=round(box * oa.mean(), 4), area_b_deg2=round(box * ob.mean(), 4), overlap_deg2=round(box * (oa & ob).mean(), 4), n_points=N)); print(rows[-1], flush=True)
pd.DataFrame(rows, columns=["field_a", "field_b", "area_a_deg2", "area_b_deg2", "overlap_deg2", "n_points"]).to_csv(W + "/expected/overlap.csv", index=False)
