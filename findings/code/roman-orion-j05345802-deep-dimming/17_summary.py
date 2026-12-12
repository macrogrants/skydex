"""Field summary: numbers for the report and the draft entry, and the final candidate table with classes.
usage: 17_summary.py <field> <survey1,survey2,...>
Writes work/irvar/cand/<field>_summary.json and <field>_final.csv (carried channel A and D candidates with the
consensus label of 12_epochs.py, the split check of 15_dcheck.py, the latent verdict of 13_latent.py when present, the
SIMBAD / VSX names within 2 arcsec, and an automatic class)."""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, arch
from scipy.spatial import cKDTree
field = sys.argv[1]; surveys = sys.argv[2].split(","); CD = os.path.join(W, "cand"); S = dict(field=field, surveys={})
for sv in surveys:
    o = {}
    pc = os.path.join(W, "calib", "%s_%s_calib.json" % (field, sv))
    if os.path.exists(pc):
        c = json.load(open(pc)); o["bands"] = {}
        for b, cb in c["bands"].items():
            sc = cb.get("scatter"); fl = None
            try:
                vals = [x for x in (pd.DataFrame(sc)["sig"].values if isinstance(sc, list) else []) if np.isfinite(x)]
                fl = float(np.min(vals)) if len(vals) else None
            except Exception: fl = None
            o["bands"][b] = dict(m_bright=cb.get("m_bright"), single_filter=cb.get("one", {}).get("f"), single_filter_scatter=cb.get("one", {}).get("sig"), n_cal=cb.get("one", {}).get("ncal"), scatter_floor=fl)
    for tag in ("real", "inj1", "inj2"):
        p = os.path.join(W, "sel", "%s_%s_%s_cutflow.json" % (field, sv, tag))
        if os.path.exists(p):
            cf = json.load(open(p))
            if tag == "real": o["real"] = {k: cf[k] for k in cf if k in ("bands", "A", "B", "C", "D", "n_arch")}
            else: o[tag] = dict(A=cf.get("inj_A"), B=cf.get("inj_B"), C=cf.get("inj_C"))
    S["surveys"][sv] = o
pf = os.path.join(CD, field + "_cutflow.json")
if os.path.exists(pf): S["section7"] = json.load(open(pf))
for ch in ("B", "C"):
    p = os.path.join(CD, "%s_%s_triage.csv" % (field, ch))
    if os.path.exists(p):
        t = pd.read_csv(p, low_memory=False); col = "B_pix_ok" if ch == "B" else next((c for c in t.columns if c in ("C_img_ok", "stay")), None)
        S["triage_" + ch] = dict(measured=int(len(t)), stay=int((t[col] == True).sum()) if col else None, by_survey=t.groupby("survey")[col].apply(lambda s: int((s == True).sum())).to_dict() if col else None)
# ---------- final table
E_ = pd.read_csv(os.path.join(CD, field + "_epochs.csv")) if os.path.exists(os.path.join(CD, field + "_epochs.csv")) else None
if E_ is not None:
    T = E_[E_.ch.isin(["A", "D"])].copy()
    pD = os.path.join(CD, field + "_D_checked.csv")
    if os.path.exists(pD):
        D = pd.read_csv(pD, low_memory=False); key = dict(zip(D.survey.astype(str) + "|" + D.id.astype(str), D.split))
        T["split"] = [bool(key.get("%s|%s" % (s, i), False)) if c == "D" else False for c, s, i in zip(T.ch, T.survey, T.id)]
    else: T["split"] = False
    lat = {}
    for f in glob.glob(os.path.join(CD, field + "_latent_*_summary.csv")):
        L = pd.read_csv(f); lat.update(dict(zip(L.cid.astype(str), L.verdict)))
    T["latent"] = [lat.get("%s|%s|%s" % (c, s, i), "not applicable (dimming)" if sg > 0 else "NOT RUN") for c, s, i, sg in zip(T.ch, T.survey, T.id, T.sign)]
    cd = np.cos(np.radians(T.dec.median())); xy = np.c_[T.ra.values * cd * 3600, T.dec.values * 3600]
    names = [""] * len(T)
    for nm, f, rc, dc, col in (("SIMBAD", os.path.join(W, "known", field + "_simbad.parquet"), "ra", "dec", "main_id"), ("VSX", os.path.join(W, "arch", field, "vsx.parquet"), "_RAJ2000", "_DEJ2000", "Name")):
        if not os.path.exists(f): continue
        X = pd.read_parquet(f); r_ = pd.to_numeric(X[rc], errors="coerce").values; d_ = pd.to_numeric(X[dc], errors="coerce").values; g = np.isfinite(r_) & np.isfinite(d_)
        t = cKDTree(np.c_[r_[g] * cd * 3600, d_[g] * 3600]); dd, ii = t.query(xy, distance_upper_bound=2.0)
        extra = X["otype"].astype(str).values[g] if "otype" in X else (X["Type"].astype(str).values[g] if "Type" in X else None)
        for n in range(len(T)):
            if np.isfinite(dd[n]): names[n] += "%s: %s%s; " % (nm, str(X[col].values[g][ii[n]]).strip(), " [%s]" % extra[ii[n]].strip() if extra is not None else "")
    T["known_as"] = names
    def cls(r):
        if r.ch == "D" and r.split: return "artefact: saturated star split into two master sources"
        if r.survey == "gcs" and r.consensus in ("one-archive", "mixed"): return "not inspected: UKIDSS GCS only (amendment 7.2)"
        if r.consensus == "archival-epoch": return "archival-epoch excursion or catalogue error (Roman agrees with another archive)" + (" ; known variable" if "VSX" in r.known_as else "")
        if r.consensus == "roman-epoch": return "change at the Roman epoch, " + ("known variable" if ("VSX" in r.known_as or "V*" in r.known_as) else "not a catalogued variable")
        if r.consensus == "one-archive": return "unconfirmed: one archival survey only" + (" ; known variable" if "VSX" in r.known_as else "")
        return "mixed evidence between archives"
    T["class_auto"] = [cls(r) for r in T.itertuples()]
    T.to_csv(os.path.join(CD, field + "_final.csv"), index=False)
    S["final_counts"] = T.groupby(["ch", "class_auto"]).size().reset_index(name="n").to_dict("records")
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 400)
    print(T.groupby(["ch", "survey", "class_auto"]).size().to_string())
for nm, fn in (("C_class", field + "_C_class.csv"), ("B_class", field + "_B_class.csv")):
    pc = os.path.join(CD, fn)
    if os.path.exists(pc):
        Cc = pd.read_csv(pc, low_memory=False); col = "C_class" if "C_class" in Cc else next((c for c in Cc.columns if c.lower() in ("b_class", "class")), None)
        if col is not None and "survey" in Cc: S[nm] = Cc.groupby(["survey", col]).size().reset_index(name="n").to_dict("records")
pl = os.path.join(CD, field + "_latent_control.csv")
if os.path.exists(pl): S["latent_control_rows"] = int(len(pd.read_csv(pl)))
json.dump(S, open(os.path.join(CD, field + "_summary.json"), "w"), indent=1, default=str)
