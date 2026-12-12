"""Part A: thresholds from the pooled fake singles, candidate rule, injection limits (rules: work/satellite/RULES_A_2026-12-11.txt with amendments).
usage: A6_summarise.py [A3 directory]  -> work/satellite/A6_{summary,candidates,limits_per_target,limits_aggregate}.csv, A6_summary.txt"""
import sys, glob, numpy as np, pandas as pd
W = "work/satellite"; D = sys.argv[1] if len(sys.argv) > 1 else W + "/A3"; out = open(W + "/A6_summary.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.write(s + "\n")
cat = lambda pat: pd.concat([pd.read_csv(f) for f in sorted(glob.glob("%s/%s_*.csv" % (D, pat)))], ignore_index=True)
S = cat("summary"); F = cat("fakes"); I = cat("inject")
S["prog"] = S.sid.str[:4] + np.where(S.drift_radius < 0.15, " slow (no veto)", np.where(S.drift_radius <= 1.2, " veto", " fast (no veto)"))          # group = program x drift class (amendment 6)
_n = S.groupby("prog").sid.transform("size"); S.loc[_n < 5, "prog"] = S.sid.str[:4] + " veto"          # amendment 8: groups of fewer than 5 targets are merged into their program's main group
_big = S.groupby(S.sid.str[:4]).prog.agg(lambda v: v.value_counts().index[0]); _n = S.groupby("prog").sid.transform("size"); S.loc[_n < 5, "prog"] = S.sid.str[:4].map(_big)
S.loc[S.sid.str.startswith("1049"), "prog"] = "1049 (all drift classes)" if S[S.sid.str.startswith("1049")].prog.nunique() == 1 else S.loc[S.sid.str.startswith("1049"), "prog"]
F = F.merge(S[["sid", "prog"]], on="sid", how="inner"); I = I.merge(S[["sid", "prog"]], on="sid", how="inner")
mad = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
# zones (amendment 7): highest kept S/N in the inner (0.15-0.5 arcsec) and outer (0.5 arcsec - search radius) zone, from the saved maps (vetoed pixels are NaN)
NH = 60; PIX = 0.055; gy, gx = np.mgrid[-NH:NH + 1, -NH:NH + 1]; RR = np.hypot(gx, gy) * PIX; Z = []
for r in S.itertuples():
    z = np.load("%s/%s.npz" % (D, r.sid)); SN = z["SN"].astype(float); row = dict(sid=r.sid)
    for nm, m in (("in", (RR >= 0.15) & (RR < 0.5)), ("out", (RR >= 0.5) & (RR <= r.rmax))):
        v = np.where(m & np.isfinite(SN), SN, -np.inf); j = np.unravel_index(np.argmax(v), v.shape); ok = np.isfinite(v[j]); j = j if ok else (NH, NH + 10); y, x = j
        row.update({"sn_" + nm: float(v[j]) if ok else 0.0, "sep_" + nm: float(RR[j]), "dE_" + nm: float(-gx[j] * PIX), "dN_" + nm: float(gy[j] * PIX), "fr_" + nm: float(z["D"][j]),
                    "h1_" + nm: float(np.nanmax(np.nan_to_num(z["SN1"][y - 2:y + 3, x - 2:x + 3], nan=-9))), "h2_" + nm: float(np.nanmax(np.nan_to_num(z["SN2"][y - 2:y + 3, x - 2:x + 3], nan=-9)))})
    Z.append(row)
S = S.merge(pd.DataFrame(Z), on="sid")
g = F.groupby("sid").Q.agg(fq_med="median", fq_mad=mad, fq_max="max", nf="size").reset_index(); gh = F.groupby("sid")[["Qh1", "Qh2"]].max().reset_index().rename(columns={"Qh1": "fQh1_max", "Qh2": "fQh2_max"})
S = S.merge(g, on="sid", how="left").merge(gh, on="sid", how="left"); F = F.merge(g, on="sid", how="left"); S["zQ"] = (S.Q - S.fq_med) / S.fq_mad.clip(lower=0.01); F["zQ"] = (F.Q - F.fq_med) / F.fq_mad.clip(lower=0.01)
say("targets analysed: %d (program 1020: %d, program 1049: %d); fake singles: %d over %d targets, %d displaced positions" % (len(S), S.sid.str.startswith("1020").sum(), S.sid.str.startswith("1049").sum(), len(F), F.sid.nunique(), len(F.drop_duplicates(["sid", "key"]))))
TH = {}
for prog, f in F.groupby("prog"):
    T1 = max(5.0, float(np.quantile(f.sn1, 0.999))); T2 = float(np.quantile(f.zQ.dropna(), 0.999)); s = S[S.prog == prog]; zmed = float(s.zQ.median()); zsig = float(mad(s.zQ.dropna().values))
    inref = float(s.sn_in.median() + 5 * mad(s.sn_in.values)); TH[prog] = (T1, T2, zmed, zsig, inref); fin = f[f.sep < 0.5]; fout = f[f.sep >= 0.5]
    say("\ngroup %s: %d targets, %d fakes%s" % (prog, len(s), len(f), " (fewer than 1000 fakes: the 1-in-1000 level is the group maximum)" if len(f) < 1000 else ""))
    say("  fake statistic 1: median %.2f, 99%% %.2f, 99.9%% %.2f, max %.2f (before the fixed-source veto: median %.1f, max %.1f)  -> T1 = %.2f" % (f.sn1.median(), f.sn1.quantile(0.99), f.sn1.quantile(0.999), f.sn1.max(), f.sn1_raw.median(), f.sn1_raw.max(), T1))
    say("  target statistic 1: median %.2f, max %.2f (before veto: median %.1f, max %.1f); targets above T1: %d" % (s.sn1.median(), s.sn1.max(), s.sn1_raw.median(), s.sn1_raw.max(), (s.sn1 > T1).sum()))
    say("  fake zQ: 99%% %.1f, 99.9%% %.1f, max %.1f -> T2 = %.1f ; target zQ: median %.2f, robust sigma %.2f, max %.1f; second reference (median + 5 sigma of targets) %.1f" % (f.zQ.quantile(0.99), f.zQ.quantile(0.999), f.zQ.max(), T2, zmed, zsig, s.zQ.max(), zmed + 5 * zsig))
    say("  zones: targets inner (0.15-0.5 arcsec) median %.2f, 90%% %.2f, max %.2f; outer median %.2f, 90%% %.2f, max %.2f; fakes whose highest value is inner: %d (median %.2f, max %.2f), outer: %d (median %.2f, max %.2f)" % (
        s.sn_in.median(), s.sn_in.quantile(0.9), s.sn_in.max(), s.sn_out.median(), s.sn_out.quantile(0.9), s.sn_out.max(), len(fin), fin.sn1.median() if len(fin) else np.nan, fin.sn1.max() if len(fin) else np.nan, len(fout), fout.sn1.median() if len(fout) else np.nan, fout.sn1.max() if len(fout) else np.nan))
    say("  inner-zone second reference (median + 5 robust sigma of the targets' inner values): %.2f; targets with inner value above T1: %d of %d" % (inref, (s.sn_in > T1).sum(), len(s)))
    say("  raw Q: targets median %.3f, their fakes median %.3f; ratio target/fake median %.3f (a value above 1 for the whole population is a bias of the control)" % (s.Q.median(), s.fq_med.median(), (s.Q / s.fq_med).median()))
S["T1in"] = S.prog.map(lambda p: max(TH[p][0], TH[p][4])); S["T1"] = S.prog.map(lambda p: TH[p][0]); S["T2"] = S.prog.map(lambda p: TH[p][1]); S["zref"] = S.prog.map(lambda p: TH[p][2] + 5 * TH[p][3])
S["c1out"] = (S.sn_out > S.T1) & (S.h1_out >= 3) & (S.h2_out >= 3); S["c1in"] = (S.sn_in > S.T1in) & (S.h1_in >= 3) & (S.h2_in >= 3); S["c1"] = S.c1out | S.c1in          # the flux agreement of the halves is checked in A7_vet.py
S["c2"] = (S.zQ > S.T2) & (S.zQ > S.zref) & (S.h1_Q > S.fQh1_max) & (S.h2_Q > S.fQh2_max)
S["c2_fail"] = np.where(S.zQ <= S.T2, "below T2", np.where(S.zQ <= S.zref, "within target population", np.where(S.c2, "", "half test")))
S.to_csv(W + "/A6_summary.csv", index=False); C = S[S.c1 | S.c2]; C.to_csv(W + "/A6_candidates.csv", index=False)
cols = ["sid", "nexp", "snr_stack", "rate", "drift_radius", "sn1_raw", "T1", "sn_out", "sep_out", "dE_out", "dN_out", "fr_out", "h1_out", "h2_out", "T1in", "sn_in", "sep_in", "dE_in", "dN_in", "fr_in", "h1_in", "h2_in", "halfmode", "Q", "fq_med", "fq_max", "zQ", "T2", "zref", "h1_Q", "h2_Q", "c1out", "c1in", "c2"]
say("\nstatistic 1, outer zone: above T1 %d, also passing the half test %d; inner zone: above T1 %d, above T1 and the population reference %d, also passing the half test %d" % ((S.sn_out > S.T1).sum(), S.c1out.sum(), (S.sn_in > S.T1).sum(), (S.sn_in > S.T1in).sum(), S.c1in.sum()))
m = (S.sn_out > S.T1) | (S.sn_in > S.T1in); say(S[m][cols].round(3).to_string(index=False) if m.any() else "  none above threshold")
say("\nstatistic 2: zQ above T2: %d; also above the target-population reference: %d; passing the half test: %d" % ((S.zQ > S.T2).sum(), ((S.zQ > S.T2) & (S.zQ > S.zref)).sum(), S.c2.sum()))
say(S[(S.zQ > S.T2)].sort_values("zQ", ascending=False)[cols].head(25).round(3).to_string(index=False) if (S.zQ > S.T2).any() else "  none")
# injection limits
I = I.merge(S[["sid", "T1", "T1in", "T2", "zref", "fq_med", "fq_mad", "snr_stack"]], on="sid", how="inner"); I["rec"] = np.where(I.kind == "wide", I.sn_at >= np.where(I.sep < 0.5, I.T1in, I.T1), (I.Q - I.fq_med) / I.fq_mad.clip(lower=0.01) > np.maximum(I.T2, I.zref))
L = I.groupby(["sid", "kind", "sep", "dm"]).rec.mean().reset_index(); L["ok"] = L.rec >= 0.5
def limit(g):
    g = g.sort_values("dm"); ok = g.ok.values; dm = g.dm.values; k = -1
    for j in range(len(ok)):                      # largest magnitude difference such that it and every brighter one is recovered in >= 50% of trials
        if ok[j]: k = j
        else: break
    return dm[k] if k >= 0 else np.nan
LT = L.groupby(["sid", "kind", "sep"]).apply(limit).reset_index(name="dm_limit").merge(S[["sid", "prog", "snr_stack", "mag_med", "nexp", "drift_radius", "frac_vetoed"]], on="sid"); LT.to_csv(W + "/A6_limits_per_target.csv", index=False)
AG = LT.groupby(["prog", "kind", "sep"]).agg(n=("dm_limit", "size"), n_no_limit=("dm_limit", lambda v: int(v.isna().sum())), dm_median=("dm_limit", "median"), dm_best=("dm_limit", "max"),
                                           n_dm0=("dm_limit", lambda v: int((v >= 0).sum())), n_dm1=("dm_limit", lambda v: int((v >= 1).sum())), n_dm2=("dm_limit", lambda v: int((v >= 2).sum()))).reset_index(); AG.to_csv(W + "/A6_limits_aggregate.csv", index=False)
say("\ninjection limits: largest magnitude difference recovered in >= 50% of trials (wide: S/N at the injected position after the veto >= T1, or >= the larger of T1 and the population reference inside 0.5 arcsec; close: zQ above both T2 and the target-population reference)")
say("n = targets; n_no_limit = targets where even an equal-brightness companion is not recovered; n_dm0/1/2 = targets reaching 0/1/2 mag"); say(AG.round(2).to_string(index=False))
ct = S[S.sid.isin(["1049_1208_r150_S35_000", "1049_1112_r150_S35_001"])]
if len(ct):
    say("\nCT1 (two nights):"); say(ct[cols + ["mag_med", "fake_sn1_med", "fake_sn1_max", "flux", "flux_sn", "filts", "span_h", "trail_arcsec"]].round(3).to_string(index=False))
    say(LT[LT.sid.isin(ct.sid)].pivot_table(index=["kind", "sep"], columns="sid", values="dm_limit").to_string())
    say("recovered fraction by separation and magnitude difference:"); say(L[L.sid.isin(ct.sid)].pivot_table(index=["sid", "kind", "sep"], columns="dm", values="rec").round(2).to_string())
