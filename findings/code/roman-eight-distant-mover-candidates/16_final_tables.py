"""Merge everything known about every survivor into one table.
usage: 16_final_tables.py -> work/movers/survivors_final.csv, printed summaries
Sources: survivors_all.csv (08_external.py: published program-1020 track, Skydex index), trojans/classification_*.csv (class U,
Trojan consistency, orbit classes), orbits/fullfit_summary.csv, vet/<sid>_forced.csv (forced photometry on and off the track),
vet/displaced.csv, known/known_<stare>.csv (JPL sb_ident match)."""
import sys, os, glob, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
W = mlib.W; A = pd.read_csv(W + "/survivors_all.csv"); A["published"] = A.published.fillna(""); A["skydex_5arcsec"] = A.skydex_5arcsec.fillna("")
A = A[~A.stare.str.startswith("1049")]            # program 1049 is taken from the S35 lists below
for st in ("1049_1112_r150", "1049_1208_r150"):
    s = pd.read_csv("%s/search/%s_S35_survivors.csv" % (W, st)); s["stare"] = st; s["published"] = ""; s["skydex_5arcsec"] = ""; A = pd.concat([A, s], ignore_index=True)
C = pd.concat([pd.read_csv(f) for f in glob.glob(W + "/trojans/classification_*.csv")], ignore_index=True).drop_duplicates("sid", keep="last")
A = A.merge(C[["sid", "class_U", "trojan_consistent", "mainbelt_au", "hilda_au", "centaur_au", "tno_au", "detached_au", "any_bound_au"]], on="sid", how="left")
F = pd.read_csv(W + "/orbits/fullfit_summary.csv") if os.path.exists(W + "/orbits/fullfit_summary.csv") else pd.DataFrame(columns=["sid"])
F = F.rename(columns={"trojan_consistent": "fullfit_trojan"}); keep = [c for c in ["sid", "allowed_bound_au", "allowed_prograde_i40_q4_au", "allowed_retrograde_au", "allowed_centaur_au", "allowed_tno_au", "fullfit_trojan", "chi2_min", "dof", "dchi2_at_delta_le_10au", "dchi2_at_delta_le_20au"] if c in F]
F["sid"] = F.sid.str.replace("1049_1208_r150_S5_001", "1049_1208_r150_S35_001").str.replace("1049_1112_r150_S5_000", "1049_1112_r150_S35_000"); A = A.merge(F[keep].drop_duplicates("sid", keep="last"), on="sid", how="left")
rows = []
for sid in A.sid:
    f = "%s/vet/%s_forced.csv" % (W, sid); r = dict(sid=sid, vetted=os.path.exists(f))
    if r["vetted"]:
        v = pd.read_csv(f); tr = v[v.kind == "track"]; rf = v[v.kind == "ref"]; nar = tr[tr.filt != "f213"]
        r.update(n_cover=len(tr), n_forced_ge3=int((tr.sn >= 3).sum()), n_cover_no213=len(nar), n_forced_ge3_no213=int((nar.sn >= 3).sum()), forced_sn_median=float(tr.sn.median()), forced_sn_min_no213=float(nar.sn.min()) if len(nar) else np.nan,
                 n_ref=len(rf), ref_sn_max=float(rf.sn.max()) if len(rf) else np.nan, ref_sn_median=float(rf.sn.median()) if len(rf) else np.nan, forced_sn="|".join("%s:%.1f" % (a[1:], b) for a, b in zip(tr.filt, tr.sn)))
    rows.append(r)
A = A.merge(pd.DataFrame(rows), on="sid", how="left")
if os.path.exists(W + "/vet/displaced.csv"): A = A.merge(pd.read_csv(W + "/vet/displaced.csv")[["sid", "on_track_stack_sn", "displaced_stack_max", "n_displaced_ge_on"]], on="sid", how="left")
kn = []
for st in A.stare.unique():
    f = "%s/known/known_%s.csv" % (W, st)
    if os.path.exists(f):
        k = pd.read_csv(f); k = k[k.surv.fillna("") != ""]; kn += [dict(sid=r.surv.replace("_S5_", "_S35_") if st.startswith("1049") else r.surv, known_name=r.name, known_V=r.V, known_dpos=r.surv_dpos, known_drate=r.surv_drate) for r in k.itertuples()]
A = A.merge(pd.DataFrame(kn, columns=["sid", "known_name", "known_V", "known_dpos", "known_drate"]), on="sid", how="left"); A["sbident_checked"] = [os.path.exists("%s/known/known_%s.csv" % (W, s)) for s in A.stare]
def verdict(r):
    pre = "class U (no standard orbit); " if r.class_U is True else ""
    if not r.vetted: return pre + "not vetted"
    frac = r.n_forced_ge3_no213 / max(r.n_cover_no213, 1)
    if r.ref_sn_max >= 4: return pre + "rejected: static flux at the track position when the object is elsewhere (ref S/N %.1f)" % r.ref_sn_max
    if frac >= 0.85 and r.n_forced_ge3_no213 >= 4: return pre + "detected in pixels (%d of %d covering exposures >= 3 sigma, F213 excluded)" % (r.n_forced_ge3_no213, r.n_cover_no213)
    return pre + "not confirmed (%d of %d covering exposures >= 3 sigma, F213 excluded)" % (r.n_forced_ge3_no213, r.n_cover_no213)
A["verdict"] = [verdict(r) for r in A.itertuples()]; A.to_csv(W + "/survivors_final.csv", index=False); pd.set_option("display.width", 330); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 95)
print("survivors by stare: total / class U / non-U / non-U published / non-U unpublished / vetted / confirmed")
for st, g in A.groupby("stare", sort=False):
    nu = g[g.class_U != True]; print("  %-15s %3d %3d %3d %3d %3d %3d %3d" % (st, len(g), (g.class_U == True).sum(), len(nu), (nu.published != "").sum(), (nu.published == "").sum(), g.vetted.sum(), g.verdict.str.startswith("detected").sum()))
v = A[A.vetted == True]; print(v[["sid", "grade", "n", "rate", "pa", "mag_med", "published", "trojan_consistent", "fullfit_trojan", "known_name", "ref_sn_max", "on_track_stack_sn", "verdict"]].round(2).to_string(index=False))
