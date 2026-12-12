"""Channel A: main-sample bookkeeping after amendment A9 (CLEAN region and |b| >= 11 deg). Reads the outputs of a05 and
writes: cutflow_main.csv (real and control counts at each cut for MAIN and LOWLAT), control_counts_main.json,
excess_main.csv (the excess stars of the main sample) and cand.csv for the vetting steps."""
import sys, json, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord; import astropy.units as u
sys.path.insert(0, "code/dyson"); from a_lib import OUT; import a05_excess as A
def gb(ra, dec): return SkyCoord(np.asarray(ra) * u.deg, np.asarray(dec) * u.deg).galactic.b.deg
T = pd.read_parquet(OUT + "/matched.parquet"); T["b"] = gb(T.ra, T.dec); T["zone"] = np.where(T.region != "CLEAN", T.region, np.where(np.abs(T.b) >= 11, "MAIN", "LOWLAT"))
P = pd.read_parquet(OUT + "/parent.parquet", columns=["ra", "dec", "region"]); P["b"] = gb(P.ra, P.dec); P["zone"] = np.where(P.region != "CLEAN", P.region, np.where(np.abs(P.b) >= 11, "MAIN", "LOWLAT"))
print("parent stars by zone:", P.zone.value_counts().to_dict()); print("matched to AllWISE (one star per source):", T.zone.value_counts().to_dict())
cf = []
for z in ("MAIN", "LOWLAT", "ORION", "SMC"): cf += A.cutflow(T[T.zone == z], "real " + z)
out = {"parent": P.zone.value_counts().to_dict(), "matched": T.zone.value_counts().to_dict()}
for z in ("MAIN", "LOWLAT"):
    Tz = T[T.zone == z]; neg = {}
    for b, thr, rr, q in (("3", 5, 1.3, "q3"), ("4", 4, 2.0, "q4")):
        qq = Tz[q]; S = Tz["S" + b]; F = Tz["F" + b]; Fp = Tz["F" + b + "p"]
        neg["W" + b] = dict(n_quality=int(qq.sum()), pos=int((qq & (S >= thr)).sum()), neg=int((qq & (S <= -thr)).sum()), pos_absdiff=int((qq & (S >= thr) & (F - Fp >= (rr - 1) * Fp)).sum()), neg_absdiff=int((qq & (S <= -thr) & (Fp - F >= (rr - 1) * Fp)).sum()))
        cf.append(("N " + z, "W" + b, "Sigma <= -%d (quality)" % thr, neg["W" + b]["neg"])); cf.append(("N " + z, "W" + b, "Sigma <= -%d and deficit >= %.1f Fp" % (thr, rr - 1), neg["W" + b]["neg_absdiff"]))
    out["negative_tail_" + z] = neg
    for nm, fn in (("C1", "control_C1_selected.csv"), ("C2", "control_C2_selected.csv"), ("C2b", "control_C2b_selected.csv")):
        C = pd.read_csv(OUT + "/" + fn, usecols=["ra", "dec", "offset", "ex3", "ex4"]); C["b"] = gb(C.ra, C.dec); C = C[(np.abs(C.b) >= 11) if z == "MAIN" else (np.abs(C.b) < 11)]
        n = C.groupby("offset").size().reindex(["%+d,%+d" % o for o in A.OFFS], fill_value=0); out["%s_%s" % (nm, z)] = n.tolist(); out["%s_%s_W3" % (nm, z)] = C[C.ex3].groupby("offset").size().reindex(n.index, fill_value=0).tolist(); out["%s_%s_W4" % (nm, z)] = C[C.ex4].groupby("offset").size().reindex(n.index, fill_value=0).tolist()
        for o, v in n.items(): cf.append(("%s %s offset %s" % (nm, z, o), "any", "selected", int(v)))
    sel = Tz[Tz.ex3 | Tz.ex4]; out["real_" + z] = dict(total=int(len(sel)), W3=int(sel.ex3.sum()), W4=int(sel.ex4.sum()), both=int((sel.ex3 & sel.ex4).sum()))
    print(z, "real", out["real_" + z], "| N", neg, "| C1 (with Ks cut) mean %.1f | C2 mean %.1f sd %.1f | C2b mean %.1f sd %.1f" % (np.mean(out["C1_" + z]), np.mean(out["C2_" + z]), np.std(out["C2_" + z]), np.mean(out["C2b_" + z]), np.std(out["C2b_" + z])))
pd.DataFrame(cf, columns=["sample", "band", "cut", "n"]).to_csv(OUT + "/cutflow_main.csv", index=False); json.dump(out, open(OUT + "/control_counts_main.json", "w"), indent=1)
S = pd.read_csv(OUT + "/excess_selected.csv", dtype={"source_id": str}); S["b"] = gb(S.ra, S.dec); S["zone"] = np.where(S.region != "CLEAN", S.region, np.where(np.abs(S.b) >= 11, "MAIN", "LOWLAT")); S.to_csv(OUT + "/excess_selected.csv", index=False)
M = S[S.zone == "MAIN"].copy(); M.to_csv(OUT + "/excess_main.csv", index=False); M["id"] = M.source_id
M[["id", "ra", "dec", "pmra", "pmdec", "b", "cls", "phot_g_mean_mag", "bp_rp", "w1mpro", "w3mpro", "w4mpro", "R3", "S3", "R4", "S4"]].to_csv(OUT + "/cand.csv", index=False)
print("main-sample excess stars:", len(M), M.cls.value_counts().to_dict(), "dyson_like label:", int(M.dyson_like.sum()), "giants:", int(M.giant.sum()))
