"""Compare the survivors of the program-1020 stares with the tracks already published on Skydex (roman-1020-kbo-candidates:
catalog.csv, 53 candidates + 4 known objects), positive control P3 of the pre-registration, and list survivors that are in neither
that list nor the Skydex position index.
usage: 08_external.py [tier=S5]
-> work/movers/external_1020_recovery.csv (one row per published track: recovered or not, which survivor, grade)
   work/movers/survivors_all.csv (every survivor of every stare with: published match, Skydex-index match within 5")
Match rule: published position propagated with its published rate to the survivor's time, within 2" and 0.5 arcsec/h."""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from scipy.spatial import cKDTree
tier = sys.argv[1] if len(sys.argv) > 1 else "S5"; CFG = mlib.stares()
PUB = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/catalog.csv"); rows = []; allsv = []
SX = pd.read_csv("work/skydex_index/positions.csv"); unit = lambda ra, dec: np.c_[np.cos(np.radians(dec)) * np.cos(np.radians(ra)), np.cos(np.radians(dec)) * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
sxt = cKDTree(unit(SX.ra_deg.values, SX.dec_deg.values))
for stare, cfg in CFG.items():
    f = "%s/search/%s_%s_summary.json" % (mlib.W, stare, tier)
    if not os.path.exists(f): continue
    S = json.load(open(f)); sf = "%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier); SV = pd.read_csv(sf) if os.path.exists(sf) and os.path.getsize(sf) > 5 else pd.DataFrame()
    TR = pd.read_csv("%s/search/%s_%s_tracklets.csv" % (mlib.W, stare, tier)); TR = TR[TR.pass_M & TR.pass_B] if len(TR) else TR
    mjd0 = min(e["mjd"] for e in cfg["exps"]); mjd1 = max(e["mjd"] for e in cfg["exps"])
    px, py = mlib.tan_project(PUB.ra_mid_deg.values, PUB.dec_mid_deg.values, cfg["ra0"], cfg["dec0"]); inq = (np.hypot(px, py) < 0.75 * 3600) & (PUB.mjd_mid_utc.values > mjd0 - 0.02) & (PUB.mjd_mid_utc.values < mjd1 + 0.02)
    if len(SV): SV["stare"] = stare; SV["published"] = ""; SV["mjd"] = mjd0 + SV.t_h / 24.0; SV["ecl_lat"] = cfg["ecl_lat"]; SV["elong"] = cfg["elong"]
    for i in np.where(inq)[0]:
        p = PUB.iloc[i]; r = dict(pub_id=p.id, status=p.status, known=p.known_name, stare=stare, pub_mag=p.median_ab_mag, pub_rate=p.speed_arcsec_h, pub_n=p.n_detections, recovered="", grade="", n=0, dpos=np.nan, drate=np.nan, any_tracklet_n=0)
        for T, lab in ((SV, "surv"), (TR, "trk")):
            if not len(T): continue
            dt = T.t_h.values - (p.mjd_mid_utc - mjd0) * 24.0; d = np.hypot(T.xi.values - (px[i] + p.rate_east_arcsec_h * dt), T.eta.values - (py[i] + p.rate_north_arcsec_h * dt)); dr = np.hypot(T.rateE.values - p.rate_east_arcsec_h, T.rateN.values - p.rate_north_arcsec_h)
            ok = np.where((d < 2.0) & (dr < 0.5))[0]
            if len(ok):
                j = ok[np.argmax(T.n.values[ok])]
                if lab == "surv": r.update(recovered=T.sid.values[j], grade=T.grade.values[j], n=int(T.n.values[j]), dpos=round(float(d[j]), 3), drate=round(float(dr[j]), 3)); SV.loc[SV.index[j], "published"] = p.id
                else: r["any_tracklet_n"] = int(T.n.values[j])
        rows.append(r)
    if len(SV):
        hits = sxt.query_ball_point(unit(SV.ra.values, SV.dec.values), 2 * np.sin(np.radians(5.0 / 3600) / 2)); SV["skydex_5arcsec"] = [";".join(sorted(set(SX.finding_id.values[h]))) for h in hits]; allsv.append(SV)
    print("%-16s beta %6.1f elong %5.1f NMIN %s  survivors A %d  B %d (expected false B %.2f)  published tracks in field %d" % (stare, cfg["ecl_lat"], cfg["elong"], S["NMIN"], S["n_survivors"], S.get("n_gradeB", 0), S.get("gradeB_expected_false", np.nan), inq.sum()))
R = pd.DataFrame(rows); R.to_csv(mlib.W + "/external_1020_recovery.csv", index=False)
A = pd.concat(allsv, ignore_index=True) if allsv else pd.DataFrame(); A.to_csv(mlib.W + "/survivors_all.csv", index=False)
if len(R):
    R["rec"] = R.recovered != ""; R["mbin"] = pd.cut(R.pub_mag, [0, 23, 24, 24.5, 25, 25.5, 26, 30])
    print("\npublished tracks (Skydex roman-1020-kbo-candidates) recovered as survivors (grade A or B): %d of %d; as grade A: %d; present as any n>=4 tracklet passing T,M,B: %d" % (R.rec.sum(), len(R), (R.grade == "A").sum(), (R.any_tracklet_n > 0).sum()))
    print(R.groupby("mbin", observed=True).agg(n=("rec", "size"), recovered=("rec", "sum"), gradeA=("grade", lambda s: (s == "A").sum())).to_string())
    print(R.groupby("stare").agg(n=("rec", "size"), recovered=("rec", "sum")).to_string())
if len(A):
    new = A[(A.published == "") & (A.skydex_5arcsec == "")]
    print("\nsurvivors: %d; matched to a published 1020 track: %d; other Skydex index match within 5 arcsec: %d; unmatched: %d" % (len(A), (A.published != "").sum(), ((A.published == "") & (A.skydex_5arcsec != "")).sum(), len(new)))
    print(new.groupby(["stare", "grade"]).size().unstack(fill_value=0).to_string())
