"""Controls (a) and (c): what the stage-A rules do to catalogued ultracool dwarfs inside the Roman footprints.
Known lists (fetched by 05_known.py): Zerjal+ 2026 (Euclid Q1 photometric UCD candidates), Mohandasan+ 2026 (Euclid Q1 spectra,
EDF-N), dal Ponte+ 2023 and Carnero Rosell+ 2019 (DES), SIMBAD objects with a spectral type M6 or later or a brown-dwarf
object type (program 1062: snapshot taken by the proper-motion search, work/pm/edfs1062/simbad_field.csv, read only).
T dwarfs of type T4 and later should pass; M and L dwarfs should be rejected (they are the commonest contaminant).
Each object is matched to the nearest master-catalogue object within 2.5 arcsec (the DES positions are ~11 years old).
Output: work/ucd/known/recovery.csv, recovery_summary.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json, re, glob
from scipy.spatial import cKDTree
R = json.load(open(W + "/RULES.json"))["stageA"]; K = W + "/known"


def spnum(s):
    """numeric type: 10 = L0, 20 = T0; from 'L3.0', 'T7.0', 'M8.0' or an already numeric value"""
    try:
        v = float(s); return v if v > 0 else np.nan
    except Exception: pass
    m = re.match(r"\s*(sd|esd|d)?([MLTY])\s*(\d+(\.\d+)?)", str(s))
    return {"M": 0, "L": 10, "T": 20, "Y": 30}[m.group(2)] + float(m.group(3)) if m else np.nan


def load_known(field):
    out = []
    for f in sorted(glob.glob(K + "/%s_viz_*.csv" % field)):
        cat = os.path.basename(f).split("_viz_")[1][:-4]; d = pd.read_csv(f, skipinitialspace=True, low_memory=False)
        rc = [c for c in d.columns if c in ("RAJ2000", "RA_ICRS")][0]; dc = [c for c in d.columns if c in ("DEJ2000", "DE_ICRS")][0]
        tc = [c for c in d.columns if c in ("SpTnum", "SPType", "SpTypePh", "SpType")]
        if cat == "zerjal26":
            # SpTnum is filled only for spectroscopically typed objects (as served by VizieR here); others are photometric candidates of unknown type
            # SpTnum runs M0 = 60, L0 = 70, T0 = 80 (checked against the SpType strings below); 0 = not typed
            t = pd.to_numeric(d.get("SpTnum"), errors="coerce"); t = (t - 60).where(t > 0)
            ts = d.get("SpType").map(spnum); both = t.notna() & ts.notna()
            if both.sum(): print("Zerjal+ type scale check: %d rows with both; max |SpTnum - 60 - type from string| = %.1f" % (both.sum(), np.abs(t[both] - ts[both]).max()))
        else: t = d[tc[0]].map(spnum)
        ic = d.columns[0] if cat != "mohandasan26" else "EUCLID"
        out.append(pd.DataFrame(dict(cat=cat, id=d[ic].astype(str).str.strip(), ra=pd.to_numeric(d[rc], errors="coerce"), dec=pd.to_numeric(d[dc], errors="coerce"), sptn=t)))
    if field == "edfs1062" and os.path.exists(ROOT + "/work/pm/edfs1062/simbad_field.csv"):
        s = pd.read_csv(ROOT + "/work/pm/edfs1062/simbad_field.csv"); s["sptn"] = s.sp_type.map(spnum)
        s = s[(s.sptn >= 6) | s.otype.isin(["BD*", "BD?"])]
        out.append(pd.DataFrame(dict(cat="simbad_snapshot", id=s.main_id, ra=s.ra, dec=s.dec, sptn=s.sptn)))
    return pd.concat(out, ignore_index=True) if out else None


rows = []
for field in pd.read_csv(W + "/fields.csv").field:
    if not os.path.exists(W + "/%s/master.parquet" % field): continue
    Kn = load_known(field)
    if Kn is None or not len(Kn): continue
    M = pd.read_parquet(W + "/%s/master.parquet" % field); filts = [f for f in RFILT if "f_" + f in M]
    ra0, dec0 = float(M.ra.median()), float(M.dec.median()); mx, my = tan_project(M.ra.values, M.dec.values, ra0, dec0)
    ok = np.isfinite(mx); tree = cKDTree(np.c_[mx[ok], my[ok]]); idx = np.where(ok)[0]
    kx, ky = tan_project(Kn.ra.values, Kn.dec.values, ra0, dec0)
    cand = pd.read_csv(W + "/%s/stageA_candidates.csv" % field) if os.path.exists(W + "/%s/stageA_candidates.csv" % field) else pd.DataFrame(dict(rid=[]))
    for i in range(len(Kn)):
        if not np.isfinite(kx[i]): continue
        near = tree.query_ball_point([kx[i], ky[i]], 2.5)
        rec = dict(field=field, cat=Kn.cat[i], id=Kn.id[i], ra=Kn.ra[i], dec=Kn.dec[i], sptn=Kn.sptn[i])
        if not near:
            rec["status"] = "no Roman object within 2.5 arcsec (outside the footprint, or saturated)"; rows.append(rec); continue
        # the brightest F129 (or any) object within 2.5 arcsec; nearest if within 0.5 arcsec
        j = idx[near]; d = np.hypot(mx[j] - kx[i], my[j] - ky[i])
        fb = np.nan_to_num(M.f_f129.values[j] if "f_f129" in M else M.nexp.values[j], nan=0.0)
        jj = j[np.argmin(d)] if d.min() < 0.5 else j[np.argmax(fb)]; m = M.iloc[jj]
        g = lambda f: float(m.get("f_" + f, np.nan)); nd = lambda f: int(m.get("n_" + f, 0) or 0)
        with np.errstate(all="ignore"):
            mag = {f: 31.4 - 2.5 * np.log10(g(f)) if g(f) > 0 else np.nan for f in filts}
        rec.update(sep=round(float(np.hypot(mx[jj] - kx[i], my[jj] - ky[i])), 2), rid=int(m.rid), nexp=int(m.nexp), m_f129=mag.get("f129"), c_087_106=mag.get("f087", np.nan) - mag.get("f106", np.nan),
                   c_106_129=mag.get("f106", np.nan) - mag.get("f129", np.nan), c_129_158=mag.get("f129", np.nan) - mag.get("f158", np.nan), c_129_184=mag.get("f129", np.nan) - mag.get("f184", np.nan))
        fail = None
        if not (nd("f106") and nd("f129") and nd("f158")): fail = "P1 (not detected in all of F106, F129, F158: n = %d, %d, %d)" % (nd("f106"), nd("f129"), nd("f158"))
        elif m.ndpos < R["ndpos_min"]: fail = "P2"
        elif g("f129") / m.e_f129 < R["sn129_min"]: fail = "P3"
        elif m.n != m.nexp: fail = "P4 (two catalogue rows in one exposure)"
        elif m.edge_min < R["edge_min"]: fail = "P5"
        elif not rec["c_129_158"] < R["c_129_158_max"]: fail = "K1 (F129-F158 = %.2f)" % rec["c_129_158"]
        elif R.get("k1_nsig", 0) and (R["c_129_158_max"] - rec["c_129_158"]) < R["k1_nsig"] * 1.0857 * np.hypot(m.e_f129 / g("f129"), m.e_f158 / g("f158")): fail = "K1s"
        elif not (R["c_106_129_min"] < rec["c_106_129"] < R["c_106_129_max"]): fail = "K2 (F106-F129 = %.2f)" % rec["c_106_129"]
        elif nd("f087") and rec["c_087_106"] < R["c_087_106_min"]: fail = "V1 (F087-F106 = %.2f)" % rec["c_087_106"]
        elif nd("f062") and mag["f062"] - mag["f106"] < R["c_062_106_min"]: fail = "V2"
        elif nd("f184") and rec["c_129_184"] > R["c_129_184_max"]: fail = "V3 (F129-F184 = %.2f)" % rec["c_129_184"]
        rec["status"] = "passes stage A" if fail is None else "rejected at " + fail
        rec["in_candidates"] = bool((cand.rid == m.rid).any()) if len(cand) else False
        rows.append(rec)
X = pd.DataFrame(rows); X.to_csv(K + "/recovery.csv", index=False)
X["cls"] = np.where(X.sptn >= 24, "T4 and later", np.where(X.sptn >= 20, "T0-T3", np.where(X.sptn >= 15, "L5-L9", np.where(X.sptn >= 10, "L0-L4", np.where(X.sptn > 0, "M", "untyped candidate")))))
X["st"] = X.status.str.replace(r" \(.*", "", regex=True)
lines = ["known ultracool dwarfs and candidates against stage A (rows = list and type class, columns = outcome)"]
lines.append(pd.crosstab([X.cat, X.cls], X.st).to_string())
t = X[X.sptn >= 20]
lines.append("\nall catalogued T dwarfs in the footprints:\n" + (t.drop(columns=["cls", "st", "ra", "dec", "rid"]).round(2).to_string() if len(t) else "none"))
open(K + "/recovery_summary.txt", "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
