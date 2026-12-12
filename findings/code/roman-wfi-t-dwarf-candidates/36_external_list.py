"""Positions handed over by another search of this project, checked under the frozen rules of this one (nothing relaxed).
For each position: the fields whose master catalogue has an object within 1.0 arcsec; for that object every stage-A rule
it fails (all of them, not only the first), whether it is in the stage-A list, its stage-B outcome with the rules failed,
the visual verdict, and whether it is in the final catalogue. Fields without a pixel stage are labelled as such.
usage: 36_external_list.py <label> <csv with name-or-cid, ra, dec> [<label> <csv> ...]
Output: work/ucd/known/external_lists.csv, external_lists.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json
R = json.load(open(W + "/RULES.json"))["stageA"]; Fd = pd.read_csv(W + "/fields.csv")
V = pd.read_csv(W + "/visual_b1.csv"); CAT = pd.read_csv(W + "/final/catalog.csv") if os.path.exists(W + "/final/catalog.csv") else pd.DataFrame(dict(name=[], ra=[], dec=[]))
L = []
for lab, f in zip(sys.argv[1::2], sys.argv[2::2]):
    d = pd.read_csv(f); d["list"] = lab; d["ext_id"] = d["name"] if "name" in d else d["cid"]; L.append(d[["list", "ext_id", "ra", "dec"] + [c for c in ("status", "visual", "cutouts_inspected", "dwarf_best", "mag_ref", "ref") if c in d]])
L = pd.concat(L, ignore_index=True); rows = []; mcache = {}
for _, o in L.iterrows():
    hit = False
    for _, fd in Fd.iterrows():
        if sep_arcsec(fd.ra, fd.dec, o.ra, o.dec) > (fd.radius_deg + 0.3) * 3600 or not os.path.exists(W + "/%s/master.parquet" % fd.field): continue
        if fd.field not in mcache: mcache[fd.field] = pd.read_parquet(W + "/%s/master.parquet" % fd.field)
        M = mcache[fd.field]; k = np.where(np.abs(M.dec.values - o.dec) < 0.001)[0]
        if not len(k): continue
        s = sep_arcsec(M.ra.values[k], M.dec.values[k], o.ra, o.dec)
        rec = dict(list=o["list"], ext_id=o.ext_id, ra=o.ra, dec=o.dec, their_note="; ".join(str(o[c]) for c in ("status", "cutouts_inspected", "visual", "dwarf_best") if c in o and str(o[c]) != "nan"), field=fd.field)
        if s.min() > 1.0:
            if s.min() < 30: rec.update(stageA="no master-catalogue object within 1.0 arcsec (nearest %.1f arcsec)" % s.min()); rows.append(rec); hit = True
            continue
        hit = True; m = M.iloc[k[np.argmin(s)]]; filts = [f for f in RFILT if "f_" + f in M]
        g = lambda f: float(m.get("f_" + f, np.nan)); nd = lambda f: int(m.get("n_" + f, 0) or 0)
        with np.errstate(all="ignore"): mag = {f: 31.4 - 2.5 * np.log10(g(f)) if g(f) > 0 else np.nan for f in filts}
        c = lambda a, b: mag.get(a, np.nan) - mag.get(b, np.nan); fails = []
        if not (nd("f106") and nd("f129") and nd("f158")): fails.append("P1 (catalogue detections in F106, F129, F158: %d, %d, %d)" % (nd("f106"), nd("f129"), nd("f158")))
        if m.ndpos < R["ndpos_min"]: fails.append("P2 (%d detector positions)" % m.ndpos)
        if not g("f129") / m.e_f129 >= R["sn129_min"]: fails.append("P3 (S/N F129 = %.1f)" % (g("f129") / m.e_f129))
        if m.n != m.nexp: fails.append("P4 (two catalogue rows in one exposure)")
        if m.edge_min < R["edge_min"]: fails.append("P5 (edge)")
        if not c("f129", "f158") < R["c_129_158_max"]: fails.append("K1 (F129-F158 = %.2f)" % c("f129", "f158"))
        elif R.get("k1_nsig", 0) and (R["c_129_158_max"] - c("f129", "f158")) < R["k1_nsig"] * 1.0857 * np.hypot(m.e_f129 / g("f129"), m.e_f158 / g("f158")): fails.append("K1s (F129-F158 = %.2f, below the cut by less than 2 sigma)" % c("f129", "f158"))
        if not (R["c_106_129_min"] < c("f106", "f129") < R["c_106_129_max"]): fails.append("K2 (F106-F129 = %.2f)" % c("f106", "f129"))
        if nd("f087") and c("f087", "f106") < R["c_087_106_min"]: fails.append("V1 (F087-F106 = %.2f)" % c("f087", "f106"))
        if nd("f062") and c("f062", "f106") < R["c_062_106_min"]: fails.append("V2 (F062-F106 = %.2f)" % c("f062", "f106"))
        if nd("f184") and c("f129", "f184") > R["c_129_184_max"]: fails.append("V3 (F129-F184 = %.2f)" % c("f129", "f184"))
        rec.update(sep=round(float(s.min()), 2), rid=int(m.rid), nexp=int(m.nexp), ndpos=int(m.ndpos), m_f129=round(mag.get("f129", np.nan), 2), sn_f129=round(g("f129") / m.e_f129, 1) if g("f129") > 0 else np.nan,
                   c_106_129=round(c("f106", "f129"), 2), c_129_158=round(c("f129", "f158"), 2), stageA="passes" if not fails else "fails " + "; ".join(fails))
        sa = W + "/%s/stageA_candidates.csv" % fd.field; A = pd.read_csv(sa) if os.path.exists(sa) else pd.DataFrame(dict(rid=[], name=[]))
        a = A[A.rid == m.rid]; rec["in_stageA_list"] = bool(len(a))
        if len(a):
            rec["name"] = a.name.values[0]; sb = W + "/%s/stageB_b1.csv" % fd.field
            if not os.path.exists(sb): rec["stageB"] = "no pixel stage in this field (cost limit of amendment 4): not verified, not rejected"
            else:
                S = pd.read_csv(sb); b = S[S.name == rec["name"]]
                if not len(b): rec["stageB"] = "not measured"
                else:
                    b = b.iloc[0]; fb = [r for r in ("B1", "B2", "B3", "B4", "B5", "B6") if not b[r]]
                    rec.update(stageB="passes" if b.pass_B else "fails " + "+".join(fb), sn_f129_forced=round(float(b.sn_f129), 1), type_best=b.type_best, chi2_red_TY=round(float(b.chi2_TY) / max(float(b.nband) - 1, 1), 2) if "chi2_TY" in b and "nband" in b else np.nan, dchi2=round(float(b.dchi2), 1), hardest=b.get("hardest", ""), morph=b.get("morph", ""))
                    v = V[V.name == rec["name"]]; rec["visual"] = ("%s: %s" % (v.verdict.values[0], v.note.values[0])) if len(v) else ""
        if len(CAT):
            sc = sep_arcsec(CAT.ra.values, CAT.dec.values, o.ra, o.dec); rec["in_final_catalogue"] = "no. %d %s (%s)" % (CAT.no.values[np.argmin(sc)], CAT.name.values[np.argmin(sc)], CAT.status.values[np.argmin(sc)]) if sc.min() < 1.0 else "no"
        rows.append(rec)
    if not hit: rows.append(dict(list=o["list"], ext_id=o.ext_id, ra=o.ra, dec=o.dec, stageA="outside every field of this search"))
X = pd.DataFrame(rows); X.to_csv(W + "/known/external_lists.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 140); pd.set_option("display.max_columns", 40)
txt = "\n\n".join("\n".join("%-20s %s" % (k, v) for k, v in r.items() if str(v) != "nan") for _, r in X.iterrows())
open(W + "/known/external_lists.txt", "w").write(txt + "\n"); print(txt)
