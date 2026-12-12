"""Stage B: selection on the forced pixel photometry (06_forced.py); the same code for the real list and the controls.
Rules: work/highz/RULES_2026-12-12.md, parameters in work/highz/RULES_stageB.json (written before any candidate was looked at).
Fluxes are r = 0.2 arcsec sums divided by the catalogue's point-source encircled-energy fraction of the TRUE filter; for the controls the
filter labels are then replaced as recorded by stage A (column relabel).
  B1 detection : S/N >= sn_det in two filters redward of D; or in one filter stack S/N >= sn_one and S/N >= sn_set in each of two visit sets
  B2 break     : m(D) - m(R) >= break_min[D][R], R = first filter redward of D with S/N >= sn_det (or the single filter of B1);
                 the D flux is replaced by 2 sigma when below it
  B3 blue      : every covered filter blueward of D: S/N < sn_blue (r = 0.2) and < sn_blue4 (r = 0.4); if none is covered, D itself
  B4 red       : m(F129)-m(F158) <= red_max_129_158[D] (D = F087 always; D = F106 only without F184); m(F158)-m(F184) <= red_max_158_184
                 (applied when both filters of the colour are redward of D and have S/N >= 3)
  B5 constancy : every red filter with >= 2 visits has chi-square probability of constant flux > p_const
The classes are tried in the order of `drops`; the first class passing B1-B3 is kept (B4, B5 are then recorded as pass/fail for it).
usage: 08_select.py <phot tag> <stage-A csv> [label]
outputs: work/highz/sel/<label>_all.csv (every source: measurements, class, first failed rule) ; cut-flow printed and appended to work/highz/sel/cutflow.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, json, numpy as np, pandas as pd
from scipy.stats import chi2 as chi2dist
RU = json.load(open("work/highz/RULES_stageB.json")); EE = json.load(open("work/highz/ee_fractions.json"))
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
def ab(f): return 31.4 - 2.5 * np.log10(f) if f > 0 else np.nan
def classify(ph, drops):
    """ph: dict label -> dict(f, e, f4, e4, fA, eA, fB, eB, nvis, nv, chi2v) with fluxes already EE-corrected (r=0.2) ; returns result dict"""
    have = [f for f in ORDER if f in ph]; sn = {f: ph[f]["f"] / ph[f]["e"] for f in have}
    sn4 = {f: (ph[f]["f4"] / ph[f]["e4"] if np.isfinite(ph[f]["f4"]) and ph[f]["e4"] > 0 else np.nan) for f in have}
    r = {}; fails = []
    for D in drops:
        if D not in have: fails.append("%s:not covered" % D); continue
        d = ORDER.index(D); red = [f for f in have if ORDER.index(f) > d]; blue = [f for f in have if ORDER.index(f) < d]
        det = [f for f in red if sn[f] >= RU["sn_det"]]
        one = [f for f in red if sn[f] >= RU["sn_one"] and ph[f]["nvis"] >= 2 and np.isfinite(ph[f]["fB"]) and ph[f]["fA"] / ph[f]["eA"] >= RU["sn_set"] and ph[f]["fB"] / ph[f]["eB"] >= RU["sn_set"]]
        if len(det) < 2 and not one: fails.append("%s:B1" % D); continue
        R = det[0] if det else one[0]
        brk = -2.5 * np.log10(max(ph[D]["f"], 2 * ph[D]["e"]) / ph[R]["f"])
        if brk < RU["break_min"][D].get(R, 9e9): fails.append("%s:B2" % D); continue
        chk = blue if blue else [D]
        bad = [f for f in chk if sn[f] >= RU["sn_blue"] or (np.isfinite(sn4[f]) and sn4[f] >= RU["sn_blue4"])]
        if bad: fails.append("%s:B3" % D); continue
        def col(a, b):
            if a in red and b in red and sn[a] >= 3 and sn[b] >= 3: return -2.5 * np.log10(ph[a]["f"] / ph[b]["f"])
            return np.nan
        c1, c2 = col("f129", "f158"), col("f158", "f184"); b4 = True
        if D in RU["red_max_129_158"] and np.isfinite(c1) and (D == "f087" or not np.isfinite(c2)) and c1 > RU["red_max_129_158"][D]: b4 = False
        if np.isfinite(c2) and c2 > RU["red_max_158_184"]: b4 = False
        pmin = 1.0
        for f in red:
            if ph[f]["nv"] >= 2: pmin = min(pmin, chi2dist.sf(ph[f]["chi2v"], ph[f]["nv"] - 1))
        b5 = pmin > RU["p_const"]
        r = dict(drop=D, ref=R, ndates_ref=int(ph[R].get("ndates", 0)), brk=round(brk, 2), brk_is_limit=bool(ph[D]["f"] < 2 * ph[D]["e"]), n_det5=len(det), two_sets=bool(one), c129_158=round(c1, 2) if np.isfinite(c1) else np.nan,
                 c158_184=round(c2, 2) if np.isfinite(c2) else np.nan, B4=b4, B5=b5, p_const_min=float("%.3g" % pmin), mag_ref=round(ab(ph[R]["f"]), 2), sn_ref=round(sn[R], 1),
                 status="pass" if (b4 and b5) else ("B1-B3 pass, fails " + ("B4 " if not b4 else "") + ("B5" if not b5 else "")).strip())
        return r
    return dict(status="fail", fail=" ".join(fails))
def load(tag, acsv):
    S = pd.read_parquet("work/highz/phot/%s_stack.parquet" % tag)
    A = pd.read_csv(acsv, dtype={"prog": str}).set_index("cid")
    return S, A
def phot_dict(g, relabel=None):
    ph = {}
    for t in g.itertuples():
        if not (np.isfinite(t.f2) and t.e2 > 0): continue
        ee = EE[t.filt][1]; ee4 = EE[t.filt][2]; lab = relabel.get(t.filt, t.filt) if relabel else t.filt
        gv = lambda k: getattr(t, k, np.nan)
        ph[lab] = dict(true=t.filt, f=t.f2 / ee, e=t.e2 / ee, f4=gv("f4") / ee4, e4=gv("e4") / ee4, fA=gv("f2A") / ee, eA=gv("e2A") / ee, fB=gv("f2B") / ee, eB=gv("e2B") / ee,
                       nvis=int(t.nvis), nv=int(gv("nv2")) if np.isfinite(gv("nv2")) else 1, chi2v=gv("chi2v2"), ndates=int(gv("ndates")) if np.isfinite(gv("ndates")) else 0)
    return ph
def run(tag, acsv, label):
    S, A = load(tag, acsv); rows = []
    for cid, g in S.groupby("cid", sort=False):
        if cid not in A.index: continue
        a = A.loc[cid]; rl = dict(x.split(">") for x in str(a.get("relabel", "")).split(";") if ">" in x)
        drops = RU.get("drops_by_prog", {}).get(str(a.prog), RU["drops"])
        ph = phot_dict(g, rl); r = dict(cid=cid, prog=a.prog, cell=a.cell, ra=a.ra, dec=a.dec, x=a.x, y=a.y, stageA_drop=a.get("drop", ""))
        for f in ORDER:
            if f in ph: r.update({"f_" + f: round(ph[f]["f"], 2), "e_" + f: round(ph[f]["e"], 2), "sn_" + f: round(ph[f]["f"] / ph[f]["e"], 2), "nvis_" + f: ph[f]["nvis"]})
        r.update(classify(ph, drops)); rows.append(r)
    T = pd.DataFrame(rows); os.makedirs("work/highz/sel", exist_ok=True); T.to_csv("work/highz/sel/%s_all.csv" % label, index=False)
    n13 = (T.status != "fail").sum() if len(T) else 0; npass = (T.status == "pass").sum() if len(T) else 0
    lastfail = T[T.status == "fail"].fail.str.split().str[-1].str.split(":").str[1].value_counts().to_dict() if len(T) and (T.status == "fail").any() else {}
    cf = dict(label=label, n_stageA=len(A), n_measured=len(T), n_B1_B3=int(n13), n_pass=int(npass), by_drop=json.dumps(T[T.status == "pass"]["drop"].value_counts().to_dict() if npass else {}), last_fail_of_reddest_class=json.dumps(lastfail))
    print(cf); p = "work/highz/sel/cutflow.csv"
    C = pd.DataFrame([cf])
    if os.path.exists(p): C = pd.concat([pd.read_csv(p), C]).drop_duplicates("label", keep="last")
    C.to_csv(p, index=False); return T
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else sys.argv[1])
