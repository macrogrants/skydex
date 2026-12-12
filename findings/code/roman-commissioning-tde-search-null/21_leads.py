"""Cross-check of the leads passed on by the general transient search (its table is read only) against this search, under this search's own rules.
For every row of the transient search's table in a field searched here: the matched sample object (0.3 arcsec), whether it is star-masked, its largest |z| in each filter over all date pairs (with the 0.3-arcsec flux difference and its error from the noise model),
whether it reached tier 1 or 2 and the verdict it was given.  usage: 21_leads.py <candidates_all.csv>   Output: work/tde/summary/leads_recovery.csv"""
import sys, tdelib as L
from tdelib import np, pd, os
T = pd.read_csv(sys.argv[1]); T["f"] = T.field.str.split().str[0]; out = []
T = T[T.f.isin(["cosmos1049", "c1020", "hltds1062", "pfac1084"])]      # every row of the table in a field searched here, whatever its verdict
for f, t in T.groupby("f"):
    D = L.field_dir(f); S = pd.read_parquet(D + "/sample.parquet").merge(pd.read_parquet(D + "/sample_gaia.parquet")[["oid", "masked"]], on="oid", how="left"); R = pd.read_parquet(D + "/pairs.parquet", columns=["oid", "filt", "ea", "eb", "z", "D03", "sD", "kind"]); R = R[R.kind == "real"]
    RS = pd.read_parquet(D + "/rows.parquet"); RS = RS[(RS.kind == "real") & RS.passed]
    C = pd.read_csv(D + "/classification.csv").set_index("oid"); cd = np.cos(np.deg2rad(S.dec.median()))
    for r in t.itertuples():
        sep = 3600 * np.hypot((S.ra - r.ra) * cd, S.dec - r.dec); j = sep.idxmin(); d = dict(field=f, lead=r.id, ra=r.ra, dec=r.dec, lead_verdict=r.verdict, lead_known=r.known, sep_arcsec=float(sep[j]))
        if sep[j] <= 0.3:
            s = S.loc[j]; q = R[R.oid == s.oid]; d.update(oid=int(s.oid), galaxy=bool(s.ext >= 0.5), m04=float(s.m04), star_masked=bool(s.masked), n_pairs_measured=len(q))
            for fl, g in q.groupby("filt"): k = g.z.abs().idxmax(); d["zmax_" + fl] = float(g.z[k]); d["D_" + fl] = float(g.D03[k]); d["eD_" + fl] = float(g.sD[k]); d["pair_" + fl] = "%d-%d" % (g.ea[k], g.eb[k]); d["passes_cuts_S1_S7_" + fl] = bool(((RS.oid == s.oid) & (RS.filt == fl)).any())
            d["tier_1_or_2"] = bool(s.oid in C.index); d["verdict_here"] = C.verdict.get(s.oid, "below the selection thresholds" if len(q) else "not measured on two dates outside the star mask")
        else: d["verdict_here"] = "not a sample object (nearest %.2f arcsec)" % sep[j]
        out.append(d)
O = pd.DataFrame(out); os.makedirs(L.WORK + "/summary", exist_ok=True); O.to_csv(L.WORK + "/summary/leads_recovery.csv", index=False)
pd.set_option("display.width", 330); pd.set_option("display.max_columns", 60); pd.set_option("display.max_colwidth", 70); pd.set_option("display.max_rows", 300)
print(O.assign(g=O.galaxy == True, m=O.n_pairs_measured > 0, t=O.tier_1_or_2 == True).groupby("field").agg(rows=("lead", "size"), sample_objects=("oid", "count"), galaxies=("g", "sum"), measured_on_two_dates=("m", "sum"), tier_1_or_2=("t", "sum")).to_string())
print(O[O.tier_1_or_2 == True][["field", "lead", "lead_verdict", "oid", "galaxy", "verdict_here"]].assign(verdict_here=lambda d: d.verdict_here.str[:90]).to_string(index=False))
n = O[O.lead_verdict.str.contains("nuclear brightening")]; print("\n'nuclear brightening' leads: %d; sample objects %d; measured on two dates %d; tier 1 or 2 here %d" % (len(n), n.oid.notna().sum(), (n.n_pairs_measured > 0).sum(), (n.tier_1_or_2 == True).sum()))
