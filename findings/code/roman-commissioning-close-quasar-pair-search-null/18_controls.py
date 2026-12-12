"""Positive controls: how the catalogued pairs, dual-AGN candidates and lensed quasars inside the footprints score.
usage: 18_controls.py <seldir>
Systems are taken from work/qsopair/known/known_in_footprint.csv (09_known.py): every entry of the pair / dual-AGN
tables, and the lens-catalogue entries that come from the lensed-quasar database. The expected separation is the
distance to another member of the same table within 60 arcsec, or the separation the table lists.
For each system whose member is a parent (within 0.5 arcsec): exposures used, S/N, every confirmed companion, the one
nearest the expected offset, its grade; and the single-exposure detections at the expected separation, which show
whether a system that fails the two-exposure confirmation was seen at all. Writes <seldir>/positive_controls.csv and positive_controls_companions.csv."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd
os.chdir(ROOT)
seldir = sys.argv[1]
K = pd.read_csv(WORK + "/known/known_in_footprint.csv")
DESC = {"J_A_A_564_A117_table7": "Gattano+ 2014 binary-quasar candidates (LQAC-2)", "J_A_A_692_A154_golden": "DULAG dual/lensed AGN candidates, golden (Wu+ 2024)",
        "J_A_A_692_A154_superset": "DULAG superset (Wu+ 2024)", "J_A_A_707_A30_mgqpc": "Gaia quasar pairs, MGQPC (Chen+ 2026)",
        "J_A_A_710_A191_table6": "MGQPC high-probability pairs (Zhu+ 2026)", "J_ApJS_264_4_table1": "Gaia-WISE candidate double AGN, CDAGN (Makarov+ 2023)",
        "J_MNRAS_468_77_table5": "confirmed quasar pairs (Eftekharzadeh+ 2017)", "J_ApJS_265_46_table1": "SDSS DR16Q quasar pairs (Chen+ 2023), member 1",
        "J_ApJS_265_46_table2": "SDSS DR16Q quasar pairs (Chen+ 2023), member 2", "lenscat": "lensed-quasar database entry in lenscat", "literature": "literature search (see reference)"}
sel = K.src.isin([k for k in DESC if k != "lenscat"]) | ((K.src == "lenscat") & K["info"].astype(str).str.contains("lensedquasars"))
K = K[sel].reset_index(drop=True)
# systems added by hand from the literature search (name, position, expected separation, reference): matched to the parents here
if os.path.exists(WORK + "/known/extra_controls.csv"):
    X = pd.read_csv(WORK + "/known/extra_controls.csv"); PAx = pd.read_csv(WORK + "/parents.csv", low_memory=False)
    for x in X.itertuples():
        d = sep_arcsec(PAx.ra.values, PAx.dec.values, x.ra, x.dec); i = int(np.argmin(d)); p = PAx.iloc[i]
        K = pd.concat([K, pd.DataFrame([dict(src=x.src, name=x.name, ra=x.ra, dec=x.dec, field=p.field, info="sep=%g;%s" % (x.expected_sep, x.reference), kid="X%03d" % x.Index,
                                             n_cover=p.n_cover, filters=p.filters, psep=d[i], pid=p.pid, pcats=p.cats, psearched=bool(p.searched))])], ignore_index=True)
obj = pd.read_parquet(seldir + "/objects.parquet"); C = pd.read_parquet(seldir + "/companions.parquet")
G = pd.read_csv(seldir + "/parent_companions.csv") if os.path.exists(seldir + "/parent_companions.csv") else pd.DataFrame(columns=["oid", "dE", "dN", "grade", "why_not"])
MA = pd.read_parquet(seldir + "/meas_all.parquet", columns=["cid", "oid", "filt", "usable", "twopt", "dchi2", "c2n1", "sn"])
DET = pd.read_parquet(seldir + "/detections.parquet").merge(MA[["cid", "oid", "filt"]], on="cid")      # single-exposure detections (before the two-exposure confirmation)
rows, comp = [], []
for r in K.itertuples():
    # partner: another member of the same source family within 60 arcsec
    fam = r.src.rsplit("_table", 1)[0] if "265_46" in r.src else r.src
    o = K[(K.src.str.startswith(fam)) & (K.index != r.Index)]
    d = sep_arcsec(o.ra.values, o.dec.values, r.ra, r.dec) if len(o) else np.array([])
    exp_sep, eE, eN = np.nan, np.nan, np.nan
    if len(d) and (d > 0.05).any() and d[d > 0.05].min() < 60:
        j = np.argmin(np.where(d > 0.05, d, 1e9)); exp_sep = float(d[j])
        eE = (o.ra.values[j] - r.ra) * 3600 * np.cos(np.radians(r.dec)); eN = (o.dec.values[j] - r.dec) * 3600
    if "sep=" in str(r.info):
        s = float(str(r.info).split("sep=")[1].split(";")[0]); exp_sep = s if s > 0 else exp_sep
    if "theta=" in str(r.info): exp_sep = float(str(r.info).split("theta=")[1].split(";")[0])
    row = dict(src=r.src, table=DESC.get(r.src, r.src), name=r.name, field=r.field, ra=r.ra, dec=r.dec, kid=r.kid, expected_sep=exp_sep, filters=r.filters, n_cover=r.n_cover)
    isparent = r.psep <= 0.5 and bool(r.psearched)
    oid = r.pid if isparent else r.kid
    row.update(oid=oid, is_parent=isparent, parent_cats=r.pcats if isparent else "")
    ob = obj[(obj.oid == oid) & (obj.kind == "P")]
    if not len(ob):
        row["status"] = ("outside the 0.15-5 arcsec range; " if exp_sep > 5 else "") + "no usable exposure in the selection (field not harvested, below the S/N floor, or bad pixels)"
        rows.append(row); continue
    row["measured"] = "; ".join("%s: %d exposures, S/N %.0f, one-PSF chi2/n %.1f" % (t.filt, t.n_use, t.sn_med, t.c2n1_med) for t in ob.itertuples())
    m = MA[(MA.oid == oid) & MA.usable]
    row["close_two_point_fraction"] = float(m.twopt.mean()) if len(m) else np.nan       # exposures where two PSFs beat one resolved source
    row["usable_exposures"] = int(len(m))
    dd = DET[DET.oid == oid]
    if len(dd) and np.isfinite(exp_sep) and exp_sep <= 5.5:
        dd = dd[np.abs(dd.sep - exp_sep) <= max(0.3, 0.2 * exp_sep)]
        row["single_exposure_detections_at_expected_sep"] = "; ".join("%s %.2f arcsec q=%.2f (%s)" % (t.filt, t.sep, t.q, t.ch) for t in dd.sort_values("sep").itertuples())
        row["n_exposures_detected_at_expected_sep"] = int(dd.cid.nunique())
    c = C[(C.oid == oid) & (C.kind == "P") & C.confirmed].copy()
    row["n_confirmed_companions"] = int(len(c))
    if len(c):
        c["d_expected"] = np.hypot(c.dE - eE, c.dN - eN) if np.isfinite(eE) else np.abs(c.sep - exp_sep)
        for t in c.itertuples():
            g = G[(G.oid == oid) & (np.hypot(G.dE - t.dE, G.dN - t.dN) < 0.08)]
            comp.append(dict(name=r.name, src=r.src, oid=oid, filt=t.filt, sep=t.sep, pa=t.pa, q=t.q, n_det=t.n_det, n_use=t.n_use, channel=t.ch, dcol=t.dcol,
                             twofilter=t.twofilter, d_expected=t.d_expected, grade=int(g.grade.iloc[0]) if len(g) else -1, why_not=g.why_not.iloc[0] if len(g) else ""))
        b = c.sort_values("d_expected").iloc[0]
        tol = max(0.3, 0.2 * exp_sep) if np.isfinite(exp_sep) else np.inf
        if np.isfinite(exp_sep) and b.d_expected <= tol:
            g = G[(G.oid == oid) & (np.hypot(G.dE - b.dE, G.dN - b.dN) < 0.08)]
            row.update(recovered=True, rec_sep=b.sep, rec_q=b.q, rec_filt=b.filt, rec_ndet="%d/%d" % (b.n_det, b.n_use), rec_dcol=b.dcol,
                       grade=int(g.grade.iloc[0]) if len(g) else -1, why_not=g.why_not.iloc[0] if len(g) else "")
            row["status"] = "recovered"
        else:
            row.update(recovered=False)
            row["status"] = ("expected separation %.1f arcsec is outside the range" % exp_sep) if exp_sep > 5 else \
                            ("no listed separation; %d confirmed companion(s), see companions table" % len(c)) if not np.isfinite(exp_sep) else "not recovered at the expected offset"
    else:
        row.update(recovered=False)
        row["status"] = ("expected separation %.1f arcsec is outside the range" % exp_sep) if exp_sep > 5 else "no confirmed companion"
    rows.append(row)
R = pd.DataFrame(rows); R.to_csv(seldir + "/positive_controls.csv", index=False)
pd.DataFrame(comp).to_csv(seldir + "/positive_controls_companions.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 70); pd.set_option("display.max_rows", 200)
show = R[(R.expected_sep <= 5.5) | R.expected_sep.isna()]
print(show[[c for c in ["table", "name", "field", "oid", "expected_sep", "status", "rec_sep", "rec_q", "rec_filt", "rec_ndet", "grade", "close_two_point_fraction", "measured"] if c in show]].to_string())
print("\nsystems wider than 5.5 arcsec:", int((R.expected_sep > 5.5).sum()), " of", len(R))
if comp: print(pd.DataFrame(comp).round(3).to_string())
