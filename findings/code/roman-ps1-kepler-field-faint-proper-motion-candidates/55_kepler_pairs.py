"""Field C: common-proper-motion pairs among the confirmed objects (all classes, >= 20 mas/yr) and between a confirmed object
and a Gaia star with a Gaia motion: separation 2" to 20", motion difference below max(3 sigma, 15% of the motion).
Control: the same search with one member list displaced by 2' in declination (chance pairs).
usage: 55_kepler_pairs.py     out: work/pm/kepler1087/cpm_pairs.csv, cpm_pairs.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); AS = np.radians(1 / 3600.)
def xyz(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
A = pd.read_csv(OUT + "/products/kepler_confirmed_all.csv"); A["src"] = "confirmed"; A["e"] = np.hypot(A.sE, A.sN) / np.sqrt(2)
S = pd.read_parquet(OUT + "/sel_all.parquet", columns=["idx", "rra", "rdec", "clean", "gclass", "g_pmra", "g_pmdec", "g_epmra", "G", "mag", "g_id"])
g = S[S.clean & (S.gclass == 2) & (np.hypot(S.g_pmra, S.g_pmdec) >= 20)].rename(columns={"g_pmra": "pmE", "g_pmdec": "pmN", "g_epmra": "e"}); g["src"] = "Gaia"; g["class"] = "Gaia star"
B = pd.concat([A[["idx", "rra", "rdec", "pmE", "pmN", "e", "mag", "class", "src"]], g[["idx", "rra", "rdec", "pmE", "pmN", "e", "mag", "class", "src", "g_id"]]], ignore_index=True)
def search(shift):
    t = cKDTree(xyz(B.rra.values, B.rdec.values + shift / 3600.)); out = []
    for a, lst in enumerate(t.query_ball_point(xyz(A.rra.values, A.rdec.values), 20 * AS)):
        for b in lst:
            if B.idx.values[b] == A.idx.values[a] or (B.src.values[b] == "confirmed" and B.idx.values[b] < A.idx.values[a]): continue
            sep = np.hypot((B.rra.values[b] - A.rra.values[a]) * np.cos(np.radians(A.rdec.values[a])), B.rdec.values[b] + shift / 3600. - A.rdec.values[a]) * 3600
            d = np.hypot(B.pmE.values[b] - A.pmE.values[a], B.pmN.values[b] - A.pmN.values[a]); mu = np.hypot(A.pmE.values[a], A.pmN.values[a]); sg = np.hypot(A.e.values[a], B.e.values[b]) * np.sqrt(2)
            if sep >= 2 and d < max(3 * sg, 0.15 * mu): out.append((a, b, sep, d, mu))
    return out
real = search(0.0); ctl = [len(search(s)) for s in (120.0, -120.0, 240.0, -240.0)]
rows = [dict(idx_a=A.idx.values[a], ra_a=A.rra.values[a], dec_a=A.rdec.values[a], pmE_a=A.pmE.values[a], pmN_a=A.pmN.values[a], F146_a=A.mag.values[a], class_a=A["class"].values[a], member_b=B.src.values[b], idx_b=B.idx.values[b],
             gaia_id_b=B.g_id.values[b] if B.src.values[b] == "Gaia" else 0, ra_b=B.rra.values[b], dec_b=B.rdec.values[b], pmE_b=B.pmE.values[b], pmN_b=B.pmN.values[b], F146_b=B.mag.values[b], class_b=B["class"].values[b], sep_arcsec=sep, pm_diff=d, pm=mu) for a, b, sep, d, mu in real]
R = pd.DataFrame(rows).round({"ra_a": 7, "dec_a": 7, "ra_b": 7, "dec_b": 7, "pmE_a": 2, "pmN_a": 2, "pmE_b": 2, "pmN_b": 2, "F146_a": 2, "F146_b": 2, "sep_arcsec": 2, "pm_diff": 2, "pm": 2}); R.to_csv(OUT + "/cpm_pairs.csv", index=False)
txt = ["common-proper-motion pairs: %d confirmed objects, %d Gaia stars above 20 mas/yr as possible companions" % (len(A), len(g)),
       "pairs at 2\" to 20\" with consistent motions: %d (both members from this search: %d; companion is a Gaia star: %d)" % (len(R), (R.member_b == "confirmed").sum() if len(R) else 0, (R.member_b == "Gaia").sum() if len(R) else 0),
       "control (companion list displaced by 2' and 4' north and south): %s pairs; mean %.1f" % (ctl, np.mean(ctl)),
       "by separation: 2-5\": %d, 5-10\": %d, 10-20\": %d" % tuple(((R.sep_arcsec >= a) & (R.sep_arcsec < b)).sum() if len(R) else 0 for a, b in ((2, 5), (5, 10), (10, 20)))]
open(OUT + "/cpm_pairs.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
