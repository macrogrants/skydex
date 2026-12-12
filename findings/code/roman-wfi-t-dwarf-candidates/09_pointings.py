"""Split a multi-pointing program into pointings (exposures whose footprint centres lie within 0.6 deg of each other) and
write one catalogue-file list per pointing. usage: 09_pointings.py <tag> <catdir>  ->  work/ucd/lists/<tag>_pNN.txt, <tag>_pointings.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re
from astropy.coordinates import SkyCoord
import astropy.units as u
tag, cdir = sys.argv[1:3]; os.makedirs(W + "/lists", exist_ok=True)
fp = pd.read_csv(cdir + "/footprints.csv")
def cen(s):
    v = np.array(re.findall(r"-?\d+\.\d+", s), float).reshape(-1, 2); return v[:, 0].mean(), v[:, 1].mean()
c = np.array([cen(s) for s in fp.s_region]); fp["ra"] = c[:, 0]; fp["dec"] = c[:, 1]
if "exptime" not in fp: fp["exptime"] = np.nan
e = fp.groupby(["exp", "filt"]).agg(ra=("ra", "median"), dec=("dec", "median"), t0=("t0", "first"), exptime=("exptime", "first"), ndet=("det", "nunique")).reset_index()
cents = []; lab = []
for _, r in e.iterrows():
    for k, (a, d) in enumerate(cents):
        if sep_arcsec(r.ra, r.dec, a, d) < 0.6 * 3600: lab.append(k); break
    else:
        cents.append((r.ra, r.dec)); lab.append(len(cents) - 1)
e["p"] = lab; out = []
for k, g in e.groupby("p"):
    files = [cdir + "/%s_%s.parquet" % (a, b) for a, b in zip(g.exp, g.filt)]; files = [f for f in files if os.path.exists(f)]
    open(W + "/lists/%s_p%02d.txt" % (tag, k), "w").write("\n".join(files) + "\n")
    gc = SkyCoord(g.ra.median() * u.deg, g.dec.median() * u.deg).galactic
    out.append(dict(field="%s_p%02d" % (tag, k), ra=round(g.ra.median(), 4), dec=round(g.dec.median(), 4), l=round(gc.l.deg, 2), b=round(gc.b.deg, 2), nexp=len(files),
                    filters=" ".join("%s:%d" % (f, n) for f, n in g.filt.value_counts().sort_index().items()), exptime=g.exptime.median(), t_first=g.t0.min(), t_last=g.t0.max()))
P = pd.DataFrame(out); P.to_csv(W + "/lists/%s_pointings.csv" % tag, index=False)
pd.set_option("display.width", 250); print(P.to_string())
