"""Known-Cepheid blind recovery + disposition of K1-K6 passers (on-disk only).
Usage: 05_known.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import cep_lib as R
W = os.path.join(ROOT, "work/muse_bulgeceph")
EXT = os.path.join(ROOT, "work/bulge/ext")
C0 = np.cos(np.radians(-29.4))
CEP_VSX = {"CEP", "DCEP", "DCEPS", "DCEPS(B)", "CWA", "CWB"}
CEP_VIV = {"CEP", "T2CEP"}

def vsx_all():
    dd = []
    for f in sorted(glob.glob(os.path.join(EXT, "vsx_f?.tsv"))):
        d = pd.read_csv(f, sep="\t", comment="#", header=None, dtype=str,
                        names=["OID", "Name", "V", "Type", "ra", "dec", "max", "n_max", "min", "n_min", "Period"])
        d = d[pd.to_numeric(d.ra, errors="coerce").notna()]; dd.append(d)
    d = pd.concat(dd).drop_duplicates("OID")
    for c in ("ra", "dec", "max", "min", "Period"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["cls"] = d.Type.fillna("").str.replace(r"[:|/].*", "", regex=True).str.strip()
    d["amp"] = np.where(d["min"] < d["max"], d["min"], d["min"] - d["max"])
    return d.reset_index(drop=True)

def vivace_all():
    dd = []
    for f in sorted(glob.glob(os.path.join(EXT, "vivace_f?.tsv"))):
        d = pd.read_csv(f, sep="\t", comment="#", header=None, dtype=str,
                        names=["VIVACE", "Class", "Prob", "Period", "ra", "dec"])
        d = d[pd.to_numeric(d.ra, errors="coerce").notna()]; dd.append(d)
    d = pd.concat(dd).drop_duplicates("VIVACE")
    for c in ("ra", "dec", "Period"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.reset_index(drop=True)

def match_to(ra, dec, cra, cdec, off, radius_as):
    tree = cKDTree(np.c_[cra * C0, cdec])
    q = np.c_[(ra + off[0]) * C0, dec + off[1]]
    dd, j = tree.query(q, distance_upper_bound=radius_as / 3600)
    return np.isfinite(dd), j, dd * 3600

def main():
    offs = json.load(open(os.path.join(ROOT, "work/muse_bulgecross/match_offsets.json")))
    # triggered universe keys
    keys = {}; trig_by_key = {}
    trend = pd.read_csv(os.path.join(W, "results/trend_real.csv"))
    for _, r in trend.iterrows():
        keys[(int(r.field), int(r.unit2), int(r.sid2))] = r
    harm_p = os.path.join(W, "results/harmonic_real.csv")
    harm = pd.read_csv(harm_p) if os.path.exists(harm_p) else pd.DataFrame()
    harm_idx = {}
    if len(harm):
        for _, r in harm.iterrows():
            harm_idx[(int(r.field), int(r.unit2), int(r.sid2))] = r
    scr_p = os.path.join(W, "results/screen_real.csv")
    scr = pd.read_csv(scr_p); scr_idx = {}
    for _, r in scr.iterrows():
        scr_idx[(int(r.field), int(r.unit2), int(r.sid2))] = r
    # --- blind known Cepheid recovery from bulgecross matched tables
    rows = []
    for fn, clscol, catname, idcol in [("matched_VSX.csv", "cls", "VSX", "cat_id"),
                                       ("matched_VIVACE.csv", "Class", "VIVACE", "cat_id"),
                                       ("matched_OGLE_OCVS.csv", "cls", "OGLE-OCVS", "cat_id")]:
        M = pd.read_csv(os.path.join(ROOT, "work/muse_bulgecross", fn), low_memory=False)
        mv = M[M.match_varindex.astype(str).isin(["True", "true", "1"]) | (M.match_varindex == True)]
        cls_clean = mv[clscol].astype(str).str.strip()
        if catname == "VSX":
            sub = mv[cls_clean.isin(CEP_VSX)]
        elif catname == "VIVACE":
            sub = mv[cls_clean.isin(CEP_VIV)]
        else:
            sub = mv[cls_clean.str.lower().isin(["cep", "t2cep"])]
        for _, r in sub.iterrows():
            unit = str(r.unit)
            try:
                F = int(unit.split("_")[0][1:]); det = int(unit.split("wfi")[1]) - 1; sid = int(r.star)
            except Exception:
                continue
            key = (F, det, sid)
            tr = keys.get(key)
            rec = dict(catalogue=catname, cat_id=str(r[idcol]), cls=str(r[clscol]).strip(),
                       cat_period=float(r.Period) if ("Period" in r and pd.notna(r.Period)) else np.nan,
                       roman_mag=float(r.roman_mag) if pd.notna(r.roman_mag) else np.nan,
                       roman_vchi2=float(r.roman_vchi2) if ("roman_vchi2" in r and pd.notna(r.roman_vchi2)) else np.nan,
                       roman_sindchi=float(r.roman_sin_dchi) if ("roman_sin_dchi" in r and pd.notna(r.roman_sin_dchi)) else np.nan,
                       field=F, unit2=det, sid2=sid, in_triggered_joined=int(key in keys))
            if tr is not None:
                rec.update(z_dm=float(tr.z_dm), z_slope2=float(tr.z_slope2), dm_mag=float(tr.dm_mag),
                           detectable=int((np.isfinite(tr.z_dm) and abs(tr.z_dm) >= 5) or
                                          (np.isfinite(tr.z_slope2) and abs(tr.z_slope2) >= 5)))
            h = harm_idx.get(key); s = scr_idx.get(key)
            if s is not None:
                rec.update(S_screen=float(s.S_screen), screen_period=float(s.best_period))
            if h is not None:
                rec.update(in_harmonic=1, period_best=float(h.period_best), passK1K6=int(h.passK1K6),
                           dchi_harm=float(h.dchi_harm), amp_mag=float(h.amp_mag), alias_margin=float(h.alias_margin))
                if np.isfinite(rec["cat_period"]) and rec["cat_period"] > 0:
                    tb = 14.13
                    rec["alias_period_ok"] = int(abs(1.0 / rec["period_best"] - 1.0 / rec["cat_period"]) <= 1.5 / tb)
                    rec["exact_period_ok"] = int(abs(rec["period_best"] - rec["cat_period"]) / rec["cat_period"] <= 0.01)
            else:
                rec.update(in_harmonic=0, passK1K6=0)
            # catalogue-period fit (2-harmonic at f_cat) if in universe and P_cat in 1-50
            if key in keys and np.isfinite(rec.get("cat_period", np.nan)) and 0.5 <= rec["cat_period"] <= 60:
                d = np.load(os.path.join(ROOT, f"work/muse_bulgerrl/joined/f{F}_triggered.npz"))
                # locate row index in triggered array via trend idx
                i = int(tr.idx)
                y = np.array(d["Y"][i], "f8"); dy = np.array(d["DY"][i], "f8"); mk = np.array(d["MASK"][i])
                t = np.array(d["t"], "f8"); seg = np.array(d["seg"])
                try:
                    coef, chi2, chi0, nv = R.fit_at(y, dy, mk, t, seg, 1.0 / rec["cat_period"])
                    rec["dchi_at_catP"] = float(chi0 - chi2)
                    rec["amp_at_catP"] = float(R.amp_mag_of(coef))
                except Exception:
                    rec["dchi_at_catP"] = np.nan; rec["amp_at_catP"] = np.nan
            rows.append(rec)
    KR = pd.DataFrame(rows)
    KR.to_csv(os.path.join(W, "results/known_ceph_recovery.csv"), index=False)
    lines = [f"known Cepheid matched-to-varindex rows parsed={len(KR)}"]
    if len(KR):
        lines.append(f"in triggered joined universe={int(KR.in_triggered_joined.sum())} detectable(trend)={int(KR.detectable.fillna(0).sum()) if 'detectable' in KR else 0} in_harmonic={int(KR.in_harmonic.sum())} passK1K6={int(KR.passK1K6.sum())}")
        for (cat, cls), g in KR.groupby(["catalogue", "cls"]):
            hh = g[g.in_harmonic == 1]
            lines.append(f"{cat} {cls}: n={len(g)} trig={int(g.in_triggered_joined.sum())} harm={int(g.in_harmonic.sum())} passK={int(g.passK1K6.sum())} alias_ok={int(hh.alias_period_ok.sum()) if 'alias_period_ok' in hh else 0} exact_ok={int(hh.exact_period_ok.sum()) if 'exact_period_ok' in hh else 0}")
    if len(KR) and "roman_vchi2" in KR:
        tp = int((((KR.roman_vchi2 > 564.2447512495442) | (KR.roman_sindchi > 5604.486511431431)) & (KR.roman_mag >= 15.5) & (KR.roman_mag <= 19.0)).sum())
        lines.append(f"of {len(KR)} matched known Cepheids, {tp} pass varindex trigger+bulgecross-mag window; the rest fail the within-night trigger (long-period Cepheids vary little within night 2). Trigger-passers not in joined universe fail joined-universe cuts (lc median mag <15.5 checked on kurn for the 3 VIVACE T2CEP trigger-passers).")
    open(os.path.join(W, "results/known_summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    # --- disposition of K1-K6 passers vs ALL on-disk catalogues
    V = vsx_all(); VV = vivace_all()
    OG = pd.read_csv(os.path.join(ROOT, "work/muse_bulgecross/matched_OGLE_OCVS.csv"), low_memory=False)
    disp = []
    if len(harm) and "passK1K6" in harm:
        pas = harm[harm.passK1K6 == 1].copy()
        for _, r in pas.iterrows():
            rec = dict(field=int(r.field), idx=int(r.idx), ra=float(r.ra), dec=float(r.dec), mag=float(r.mag),
                       unit2=int(r.unit2), sid2=int(r.sid2), unit1=int(r.unit1), sid1=int(r.sid1),
                       period_best=float(r.period_best), amp_mag=float(r.amp_mag), dchi_harm=float(r.dchi_harm),
                       S_screen=float(r.S_screen))
            for name, cat, offsrc, idcol, clscol in (("VSX", V, offs["VSX"], "OID", "cls"),
                                                     ("VIVACE", VV, offs["VIVACE"], "VIVACE", "Class")):
                off = (offsrc["ora_deg"], offsrc["ode_deg"])
                m, j, sep = match_to(rec["ra"], rec["dec"], cat.ra.values.astype(float), cat.dec.values.astype(float), off, 1.0)
                rec[f"known_{name}"] = int(m)
                if m:
                    rec[f"{name}_id"] = str(cat[idcol].values[j]); rec[f"{name}_cls"] = str(cat[clscol].values[j])
                    rec[f"{name}_sep"] = float(sep); rec[f"{name}_period"] = float(cat.Period.values[j]) if "Period" in cat else np.nan
                    rec[f"{name}_isCep"] = int(str(cat[clscol].values[j]).strip() in (CEP_VSX | CEP_VIV))
            off = (offs["OGLE-OCVS"]["ora_deg"], offs["OGLE-OCVS"]["ode_deg"])
            m, j, sep = match_to(rec["ra"], rec["dec"], OG.ra.values.astype(float), OG.dec.values.astype(float), off, 1.0)
            rec["known_OGLE"] = int(m)
            if m:
                rec["OGLE_id"] = str(OG.Name.values[j]); rec["OGLE_cls"] = str(OG.cls.values[j]); rec["OGLE_sep"] = float(sep)
                rec["OGLE_isCep"] = int(str(OG.cls.values[j]).strip().lower() in ("cep", "t2cep"))
            rec["known_any"] = int(rec["known_VSX"] or rec["known_VIVACE"] or rec["known_OGLE"])
            rec["known_cep"] = int(rec.get("VSX_isCep", 0) or rec.get("VIVACE_isCep", 0) or rec.get("OGLE_isCep", 0))
            disp.append(rec)
    DP = pd.DataFrame(disp)
    DP.to_csv(os.path.join(W, "results/disposition.csv"), index=False)
    if len(DP):
        print(f"K1K6 passers dispositioned={len(DP)} known_any={int(DP.known_any.sum())} known_cep={int(DP.known_cep.sum())} not-known={int((1-DP.known_any).sum())}")
    else:
        print("K1K6 passers: 0")
    # candidates prefilter: passK1K6 and not known_any
    cand = DP[(DP.known_any == 0)] if len(DP) else pd.DataFrame()
    cand.to_csv(os.path.join(W, "results/candidate_prefilter.csv"), index=False)
    print(f"candidate prefilter (K1-K6 + not-known): {len(cand)}")

if __name__ == "__main__":
    main()
