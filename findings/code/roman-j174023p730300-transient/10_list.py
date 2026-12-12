"""List the amended real candidates of a field (after 07_post.py and 07b_amend.py) and write <field>/<tag>/cat_candidates.csv.
usage: 10_list.py <field> <tag>"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
field, tag = sys.argv[1], sys.argv[2]; out = "work/transients2/%s/%s/" % (field, tag)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
kn = pd.read_csv("work/transients2/known/known_transients.csv"); E = pd.read_csv(out + "exposures.csv"); epd = E.groupby("epoch").date.first().to_dict()
def known(o):
    r = []
    for a, b in zip(o.ra, o.dec):
        d = T.sep_arcsec(a, b, kn.ra.values, kn.dec.values); j = np.argmin(d); r.append(kn.id[j] if d[j] < 1 else "")
    return r
def pair(c):
    import re
    m = re.match(r"(appear|disappear)_(\d+)_vs_(\d+)", c); return "%s>%s" % (epd[int(m[3])], epd[int(m[2])]) if m[1] == "appear" else "%s>%s" % (epd[int(m[2])], epd[int(m[3])])
parts = []
if os.path.exists(out + "posA_T.csv"):
    t = pd.read_csv(out + "posA_T.csv"); t = t[(t.kind == "real") & t.keep].copy()
    if len(t):
        t["chan"] = "T"; t["sense"] = np.where(t.comparison.str.startswith("appear"), "+", "-"); t["pair"] = t.comparison.map(pair); t["mag"] = t.mag_on; t["dmag"] = np.nan; parts.append(t)
if os.path.exists(out + "posA_F.csv"):
    f = pd.read_csv(out + "posA_F.csv"); f = f[(f.kind == "real") & f.consistent & f.clean_cls.isin(["C1", "C0"])].copy()
    if len(f):
        f["chan"] = "F"; f["sense"] = np.where(f.sig > 0, "+", "-"); f["pair"] = f.comparison.map(pair); f["mag"] = f.mag4_S; parts.append(f)
if not parts: print(field, "no candidates"); pd.DataFrame().to_csv(out + "cat_candidates.csv"); sys.exit()
c = pd.concat(parts, ignore_index=True); c["known"] = known(c)
# merge the same sky position found in several comparisons (0.3 arcsec)
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pr = cKDTree(c[["xi", "eta"]].values).query_pairs(0.3, output_type="ndarray"); c["pos"] = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(c), len(c))), directed=False)[1]
rows = []
for p, g in c.groupby("pos"):
    b = g.sort_values(["tier", "nfilt"], ascending=[True, False]).iloc[0]
    rows.append(dict(ra=g.ra.mean(), dec=g.dec.mean(), chan="".join(sorted(set(g.chan))), tier=int(g.tier.min()), ncomp=len(g), nfilt=int(g.nfilt.max()), filters=b.filters, sense="".join(sorted(set(g.sense))), pairs=";".join(sorted(set(g.pair))[:4]),
                     mag=b.mag, dmag=b.dmag, sn_med=b.sn_med, ext=b.ext, fwhm=b.fwhm, gaia_star=bool(g.gaia_star.any()), d_gaia=b.d_gaia, known=b.known, clean=b.get("clean_cls", ""), dm_all=b.get("dm_all", ""), dm_clean=b.get("dm_clean", "")))
o = pd.DataFrame(rows).sort_values(["chan", "tier", "nfilt"], ascending=[True, True, False]).reset_index(drop=True); o["id"] = ["%s_%s%02d" % (field[:1].upper() + field[-4:], ch[0], i) for i, ch in enumerate(o.chan)]
o[["id", "ra", "dec", "chan", "tier", "sense", "filters", "pairs", "mag", "dmag", "gaia_star", "known", "clean"]].to_csv(out + "cat_candidates.csv", index=False, float_format="%.6f")
print(field, len(o), "positions (T: %d, F: %d; known %d; Gaia stars %d)" % ((o.chan.str.contains("T")).sum(), (o.chan == "F").sum(), (o.known != "").sum(), o.gaia_star.sum()))
print(o[["id", "ra", "dec", "chan", "tier", "ncomp", "nfilt", "sense", "pairs", "mag", "dmag", "sn_med", "ext", "fwhm", "gaia_star", "d_gaia", "known", "clean", "dm_all", "dm_clean"]].round({"ra": 6, "dec": 6, "mag": 2, "dmag": 2, "sn_med": 0, "ext": 2, "fwhm": 2, "d_gaia": 1}).to_string(index=False))
