"""Control: the same selection applied to known contaminants in the program-1062 field.
 (1) Gaia DR3 sources (stars; file fetched for the proper-motion search of the same field, read only),
 (2) Euclid Q1 galaxies: VIS-detected, point_like_prob < 0.1, not flagged spurious, VIS < 24.5,
 (3) Euclid Q1 point-like sources: point_like_prob > 0.9, VIS < 24.5 (mostly stars of every type; VIS-detected, so no T dwarfs
     fainter than about J = 21).
Each list is matched (0.3 arcsec; 0.6 for Gaia, which has the larger motions) to the Roman master catalogue; counted are the
objects that pass the stage-A prerequisites P1-P5, the stage-A list (colour rules), and stage B.
usage: 25_contaminant_control.py      Output: work/ucd/known/contaminant_control.txt, contaminant_control.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
from scipy.spatial import cKDTree
import json
D = W + "/edfs1062"; R = json.load(open(W + "/RULES.json"))["stageA"]
M = pd.read_parquet(D + "/master.parquet", columns=["rid", "ra", "dec", "n", "nexp", "ndpos", "edge_min", "n_f106", "n_f129", "n_f158", "f_f106", "f_f129", "f_f158", "e_f129"])
A = pd.read_csv(D + "/stageA_candidates.csv"); B = pd.read_csv(D + "/stageB_b1.csv")
r0, d0 = 58.885, -49.244; mx, my = tan_project(M.ra.values, M.dec.values, r0, d0); tk = cKDTree(np.c_[mx, my])
pre = ((M.n_f106 >= 1) & (M.n_f129 >= 1) & (M.n_f158 >= 1) & (M.f_f106 > 0) & (M.f_f129 > 0) & (M.f_f158 > 0) & (M.ndpos >= R["ndpos_min"]) & (M.f_f129 / M.e_f129 >= R["sn129_min"]) & (M.n == M.nexp) & (M.edge_min >= R["edge_min"])).values
isA = M.rid.isin(A.rid).values; passB = set(A.rid[A.name.isin(B.name[B.pass_B])]); isB = M.rid.isin(passB).values
G = pd.read_csv(ROOT + "/work/pm/ext/gaia_edfs1062.csv"); E = pd.read_parquet(ROOT + "/work/pm/ext/euclid_q1_edfs1062.parquet")
with np.errstate(all="ignore"): E["mvis"] = 23.9 - 2.5 * np.log10(E.flux_vis_psf)
lists = [("Gaia DR3 sources", G.ra.values, G.dec.values, 0.6),
         ("Euclid Q1 galaxies (point_like_prob < 0.1, VIS < 24.5)", *[E[(E.vis_det == 1) & (E.point_like_prob < 0.1) & (E.spurious_flag == 0) & (E.mvis < 24.5)][c].values for c in ("ra", "dec")], 0.3),
         ("Euclid Q1 point-like sources (point_like_prob > 0.9, VIS < 24.5)", *[E[(E.vis_det == 1) & (E.point_like_prob > 0.9) & (E.spurious_flag == 0) & (E.mvis < 24.5)][c].values for c in ("ra", "dec")], 0.3)]
out = []; rows = []
known = "RUC J035232.0-491058.7"
for lab, ra, dec, rad in lists:
    x, y = tan_project(ra, dec, r0, d0); dd, ii = tk.query(np.c_[x, y]); ok = dd < rad; i = np.unique(ii[ok])
    na = int(isA[i].sum()); nb = int(isB[i].sum()); names = list(A.name[A.rid.isin(M.rid.values[i][isA[i]])])
    out.append("%s: %d in the list, %d matched to a Roman master object, %d pass P1-P5, %d are in the stage-A list, %d pass stage B%s"
               % (lab, len(ra), len(i), int(pre[i].sum()), na, nb, (" (" + ", ".join("%s: stage B %s" % (n, "pass" if bool(B.pass_B[B.name == n].iloc[0]) else "fail") for n in names) + ")") if names else ""))
    rows.append(dict(control=lab, n_list=len(ra), n_matched=len(i), n_P1_P5=int(pre[i].sum()), n_stageA=na, n_stageB=nb, stageA_names="; ".join(names)))
out.append("(the known T7 dwarf is %s; any other stage-B pass in these lists would be a contaminant or a catalogued star with T-dwarf colours)" % known)
open(W + "/known/contaminant_control.txt", "w").write("\n".join(out) + "\n"); pd.DataFrame(rows).to_csv(W + "/known/contaminant_control.csv", index=False); print("\n".join(out))
