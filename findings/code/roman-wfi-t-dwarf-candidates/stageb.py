"""Stage B rules B1-B6 applied to the forced photometry of one position (shared by 21_assess.py and 22_completeness.py)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ucdlib import *
import json, sedfit
R = json.load(open(W + "/RULES.json"))["stageB"]
AB = pd.read_csv(W + "/synth/absmag_by_type.csv").set_index("sptn")


def assess(g, FILT, exclude=None):
    """g: forced rows of one target (all filters, exposures)"""
    rec = {}; fl = []; er = []
    g = g[np.isfinite(g.f02) & np.isfinite(g.e02) & (g.e02 > 0) & np.isfinite(g.k02)]
    X = 0.0; VX = 0.0; F4 = 0.0
    for f in FILT:
        q = g[g.filt == f]
        if not len(q): fl.append(np.nan); er.append(np.nan); rec["nexp_" + f] = 0; continue
        w = 1 / q.e02.values ** 2; m = (w * q.f02.values).sum() / w.sum(); e = 1 / np.sqrt(w.sum())
        fl.append(m); er.append(e); rec["nexp_" + f] = len(q); rec["f_" + f] = m; rec["e_" + f] = e; rec["sn_" + f] = m / e
        rec["chi2exp_" + f] = float((((q.f02.values - m) / q.e02.values) ** 2).sum())
        if f in ("f106", "f129", "f158"):
            q4 = q[np.isfinite(q.f04) & np.isfinite(q.e04)]
            if len(q4):
                w4 = 1 / q4.e04.values ** 2
                va2 = (q4.e02.values / q4.k02.values) ** 2; vann = np.clip((q4.e04.values / q4.k04.values) ** 2 - va2, 0, None)
                vx = (q4.k04.values - q4.k02.values) ** 2 * va2 + q4.k04.values ** 2 * vann
                X += float((w4 * (q4.f04.values - q4.f02.values)).sum() / w4.sum()); VX += float((w4 ** 2 * vx).sum() / w4.sum() ** 2)
                F4 += float((w4 * q4.f04.values).sum() / w4.sum())
    fl = np.array(fl); er = np.array(er)
    rec["B1"] = bool(rec.get("sn_f129", 0) >= R["sn129_min"])
    d = g[g.filt.isin(["f106", "f129", "f158"]) & (g.f02 / g.e02 >= R["sn_exp_min"])]
    cells = set(zip(d.det, (d.x // 16).astype(int), (d.y // 16).astype(int)))
    rec["n_exp_sig"] = len(d); rec["n_cells"] = len(cells); rec["n_filt_sig"] = d.filt.nunique()
    rec["B2"] = bool(len(d) >= R["n_exp_min"] and len(cells) >= 2 and d.filt.nunique() >= 2)
    # B3 (amendment 2): rejected only if F062 is detected AND too bright for a T dwarf: the excess of the F062 flux over the
    # flux of an object with F062-F106 = c_062_106_min must be below sn062_max sigma (a bright T dwarf is itself detected in F062)
    if np.isfinite(rec.get("sn_f062", np.nan)):
        lim = 10 ** (-0.4 * R["c_062_106_min"]) * max(rec.get("f_f106", 0.0), 0.0)
        rec["B3"] = bool((rec["f_f062"] - lim) / rec["e_f062"] < R["sn062_max"])
    else: rec["B3"] = True
    best, chi2, nb = sedfit.fit(FILT, fl, er, floor=R["sys_floor"], extra_mask=exclude)
    T = sedfit.templates()
    rec["nband"] = nb
    for c in ("TY", "L", "M", "redstar", "gal", "qso"):
        if c in best: rec["chi2_" + c] = round(best[c][0], 2); rec["best_" + c] = T.name.values[best[c][1]] if c != "TY" and c != "L" and c != "M" else T.label.values[best[c][1]] + " (" + str(T.name.values[best[c][1]])[:28] + ")"
    oth = {c: best[c][0] for c in best if c != "TY"}
    if "TY" in best and oth:
        cb = min(oth, key=oth.get); rec["hardest"] = cb; rec["dchi2"] = round(oth[cb] - best["TY"][0], 2)
        rec["chi2red_TY"] = round(best["TY"][0] / max(nb - 1, 1), 2)
        rec["B4"] = bool(best["TY"][0] <= min(oth.values()) and rec["chi2red_TY"] <= R["chi2red_max"])
        rec["B5"] = bool(rec["dchi2"] >= R["dchi2_min"])
        tr = sedfit.type_range(np.where(np.isin(T.cls.values, ["TY"]), chi2, np.inf))
        if tr:
            rec.update(type_best=tr["best"], spt_lo=tr["spt_lo"], spt_hi=tr["spt_hi"], teff_lo=tr["teff_lo"], teff_hi=tr["teff_hi"])
            # photometric distance range from M_F129 over the allowed SpeX type range (+/- the relation's scatter)
            if np.isfinite(tr["spt_lo"]) and rec.get("f_f129", 0) > 0:
                m129 = 31.4 - 2.5 * np.log10(rec["f_f129"]); ks = [k for k in AB.index if np.floor(tr["spt_lo"]) <= k <= np.floor(tr["spt_hi"]) and np.isfinite(AB.loc[k, "M_F129"])]
                if ks:
                    dlo = min(10 ** ((m129 - (AB.loc[k, "M_F129"] + AB.loc[k, "M_F129_sd"]) + 5) / 5) for k in ks); dhi = max(10 ** ((m129 - (AB.loc[k, "M_F129"] - AB.loc[k, "M_F129_sd"]) + 5) / 5) for k in ks)
                    kb = np.floor(tr["best_sptn"]) if np.isfinite(tr["best_sptn"]) else ks[len(ks) // 2]
                    kb = kb if kb in AB.index and np.isfinite(AB.loc[kb, "M_F129"]) else ks[len(ks) // 2]
                    rec.update(d_pc=round(10 ** ((m129 - AB.loc[kb, "M_F129"] + 5) / 5)), d_lo=round(dlo), d_hi=round(dhi))
    else:
        rec["B4"] = False; rec["B5"] = False
    if F4 > 0:
        rec["conc"] = 1 - X / F4; rec["conc_err"] = np.sqrt(VX) / F4
        rec["B6"] = bool(rec["conc"] >= 1 - max(R["conc_nsigma"] * rec["conc_err"], R["conc_floor"]))
        rec["morph"] = "undetermined" if rec["conc_err"] > 0.10 else ("point-like" if rec["B6"] else "extended")
    else:
        rec["B6"] = True; rec["morph"] = "undetermined"
    rec["on_catalogued"] = bool("cat_psf" in g and np.isfinite(g.cat_psf).any())
    c = g[np.isfinite(g.get("cat_dx", pd.Series(np.nan, index=g.index)))] if "cat_dx" in g else g.iloc[:0]
    rec["ncat"] = len(c); rec["pos_rms_mas"] = round(float(np.sqrt(np.mean(c.cat_dx ** 2 + c.cat_dy ** 2)) * 110), 1) if len(c) else np.nan
    rec["pass_B"] = bool(rec["B1"] and rec["B2"] and rec["B3"] and rec["B4"] and rec["B5"] and rec["B6"])
    return rec, fl, er


