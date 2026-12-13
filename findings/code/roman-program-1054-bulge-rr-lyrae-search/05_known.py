"""Blind known-RR recovery and catalogue disposition of harmonic passers.
Usage: 05_known.py"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); W = os.path.join(ROOT, "work/muse_bulgerrl")
VI = os.path.join(ROOT, "work/bulge/varindex"); EXT = os.path.join(ROOT, "work/bulge/ext")
C0 = np.cos(np.radians(-29.4))


def vsx():
    dd = []
    for f in sorted(glob.glob(os.path.join(EXT, "vsx_f?.tsv"))):
        d = pd.read_csv(f, sep="\t", comment="#", header=None, dtype=str,
                        names=["OID", "Name", "V", "Type", "ra", "dec", "max", "n_max", "min", "n_min", "Period"])
        d = d[pd.to_numeric(d.ra, errors="coerce").notna()]; dd.append(d)
    d = pd.concat(dd).drop_duplicates("OID")
    for c in ("ra", "dec", "max", "min", "Period"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["cls"] = d.Type.fillna("").str.replace(r"[:|/].*", "", regex=True)
    d["amp"] = np.where(d["min"] < d["max"], d["min"], d["min"] - d["max"])
    return d.reset_index(drop=True)


def vivace():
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
    harm = pd.read_csv(os.path.join(W, "results/harmonic_real.csv")) if os.path.exists(os.path.join(W, "results/harmonic_real.csv")) else pd.DataFrame()
    # --- triggered universe keys (field, unit2, sid2) -> row position per field
    keys = {}
    for F in range(6):
        d = np.load(os.path.join(W, "joined", f"f{F}_triggered.npz"))
        for i in range(len(d["ra"])):
            keys[(F, int(d["unit2"][i]), int(d["sid2"][i]))] = (F, i)
    harm_idx = {}
    if len(harm):
        for _, r in harm.iterrows():
            harm_idx[(int(r.field), int(r.unit2), int(r.sid2))] = r
    # --- blind known RR recovery (VSX matched by bulgecross, read-only)
    M = pd.read_csv(os.path.join(ROOT, "work/muse_bulgecross/matched_VSX.csv"), low_memory=False)
    mv = M[M.match_varindex.astype(str).isin(["True", "true", "1"]) | (M.match_varindex == True)]  # noqa
    rr = mv[mv.cls.isin(["RRAB", "RRC", "RRD", "RR"])].copy()
    rows = []
    for _, r in rr.iterrows():
        unit = str(r.unit)
        try:
            F = int(unit.split("_")[0][1:]); det = int(unit.split("wfi")[1]) - 1; sid = int(r.star)
        except Exception:
            continue
        key = (F, det, sid)
        in_trig = key in keys
        h = harm_idx.get(key)
        rec = dict(cat_id=str(r.OID), Name=r.Name, cls=r.cls, cat_period=float(r.Period) if pd.notna(r.Period) else np.nan,
                   cat_amp=float(r.amp) if pd.notna(r.amp) else np.nan, roman_mag=float(r.roman_mag) if pd.notna(r.roman_mag) else np.nan,
                   field=F, unit2=det, sid2=sid, in_triggered_joined=int(in_trig))
        if h is not None:
            rec.update(in_harmonic=1, S_screen=float(h.S_screen), period_best=float(h.period_best),
                       dchi_harm=float(h.dchi_harm), amp_mag=float(h.amp_mag), passC1C6=int(h.passC1C6),
                       alias_margin=float(h.alias_margin))
            if np.isfinite(rec["cat_period"]) and rec["cat_period"] > 0:
                tb = 14.0
                rec["alias_period_ok"] = int(abs(1.0 / rec["period_best"] - 1.0 / rec["cat_period"]) <= 1.5 / tb)
                rec["exact_period_ok"] = int(abs(rec["period_best"] - rec["cat_period"]) / rec["cat_period"] <= 0.01)
        else:
            rec.update(in_harmonic=0, passC1C6=0)
        rows.append(rec)
    KR = pd.DataFrame(rows)
    KR.to_csv(os.path.join(W, "results/known_rr_recovery.csv"), index=False)
    # --- disposition of C1-C6 passers
    V = vsx(); VV = vivace()
    OG = pd.read_csv(os.path.join(ROOT, "work/muse_bulgecross/matched_OGLE_OCVS.csv"), low_memory=False)
    disp = []
    if len(harm):
        pas = harm[harm.passC1C6 == 1].copy()
        for _, r in pas.iterrows():
            rec = dict(field=int(r.field), idx=int(r.idx), ra=float(r.ra), dec=float(r.dec), mag=float(r.mag),
                       unit2=int(r.unit2), sid2=int(r.sid2), unit1=int(r.unit1), sid1=int(r.sid1),
                       period_best=float(r.period_best), amp_mag=float(r.amp_mag), dchi_harm=float(r.dchi_harm),
                       S_screen=float(r.S_screen), subclass=str(r.subclass))
            for name, cat, offsrc, idcol, clscol in (
                    ("VSX", V, offs["VSX"], "OID", "cls"), ("VIVACE", VV, offs["VIVACE"], "VIVACE", "Class")):
                off = (offsrc["ora_deg"], offsrc["ode_deg"])
                m, j, sep = match_to(rec["ra"], rec["dec"], cat.ra.values, cat.dec.values, off, 1.0)
                rec[f"known_{name}"] = int(m)
                if m:
                    rec[f"{name}_id"] = str(cat[idcol].values[j]); rec[f"{name}_cls"] = str(cat[clscol].values[j])
                    rec[f"{name}_sep"] = float(sep)
                    if "Period" in cat:
                        rec[f"{name}_period"] = float(cat.Period.values[j])
            off = (offs["OGLE-OCVS"]["ora_deg"], offs["OGLE-OCVS"]["ode_deg"])
            m, j, sep = match_to(rec["ra"], rec["dec"], OG.ra.values.astype(float), OG.dec.values.astype(float), off, 1.0)
            rec["known_OGLE"] = int(m)
            if m:
                rec["OGLE_id"] = str(OG.Name.values[j]); rec["OGLE_cls"] = str(OG.cls.values[j]); rec["OGLE_sep"] = float(sep)
            rec["known_any"] = int(rec["known_VSX"] or rec["known_VIVACE"] or rec["known_OGLE"])
            disp.append(rec)
    DP = pd.DataFrame(disp)
    DP.to_csv(os.path.join(W, "results/disposition.csv"), index=False)
    if len(DP):
        DP[DP.known_any == 0].to_csv(os.path.join(W, "results/candidate_prefilter.csv"), index=False)
    # summary
    lines = []
    lines.append(f"VSX RR matched-to-varindex rows parsed: {len(KR)}")
    if len(KR):
        lines.append(f"in triggered joined universe: {int(KR.in_triggered_joined.sum())} "
                     f"({KR.in_triggered_joined.mean():.3f} of matched)")
        sub = KR[KR.in_triggered_joined == 1]
        lines.append(f"of those, in harmonic stage (S>=S_min): {int(sub.in_harmonic.sum())}")
        lines.append(f"pass C1-C6: {int(sub.passC1C6.sum())}")
        hh = sub[sub.in_harmonic == 1]
        if len(hh) and "alias_period_ok" in hh:
            lines.append(f"harmonic stars with alias-family period success: {int(hh.alias_period_ok.sum())} of {int(hh.alias_period_ok.notna().sum())}")
            lines.append(f"exact (1%) period success: {int(hh.exact_period_ok.sum())}")
        for cls, g in sub.groupby("cls"):
            lines.append(f"  {cls}: matched={len(g)} trig={int(g.in_triggered_joined.sum())} harm={int(g.in_harmonic.sum())} passC1C6={int(g.passC1C6.sum())} "
                         f"alias_ok={int(g.alias_period_ok.sum()) if 'alias_period_ok' in g else 0} exact_ok={int(g.exact_period_ok.sum()) if 'exact_period_ok' in g else 0}")
    lines.append(f"C1C6 passers dispositioned: {len(DP)}; known_any={int(DP.known_any.sum()) if len(DP) else 0}; "
                 f"not-known prefilter: {int((DP.known_any==0).sum()) if len(DP) else 0}")
    open(os.path.join(W, "results/known_summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
