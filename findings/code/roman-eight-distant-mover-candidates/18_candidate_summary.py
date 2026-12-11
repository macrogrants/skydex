"""One row per candidate: measurements and the checks passed or failed.
usage: 18_candidate_summary.py -> work/movers/candidates/candidates_final.csv
Sources: candidates/summary.csv (09), orbits/fullfit_summary.csv (15; the last row of each track = dense grid), vet/<sid>_forced.csv
(06), vet/displaced.csv (14), candidates/itf_check.csv (13), known/known_<stare>.csv (05), the Skydex index positions."""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
W = mlib.W; S = pd.read_csv(W + "/candidates/summary.csv"); F = pd.read_csv(W + "/orbits/fullfit_summary.csv").drop_duplicates("sid", keep="last").set_index("sid")
D = pd.read_csv(W + "/vet/displaced.csv").drop_duplicates("sid", keep="last").set_index("sid"); I = pd.read_csv(W + "/candidates/itf_check.csv").set_index("id")
P = pd.read_csv("work/skydex_index/positions.csv"); rows = []
for s in S.itertuples():
    r = dict(id=s.id, sid=s.sid, stare=s.stare, grade=s.grade, n_catalogue_detections=s.n, utc_mid=s.utc_mid, ra=round(s.ra, 6), dec=round(s.dec, 6), rateE=round(s.rateE, 4), rateN=round(s.rateN, 4), rate=round(s.rate, 4), pa=round(s.pa, 2),
             sig_rate=round(s.sig_rate, 4), sig_pa_deg=round(s.sig_pa_deg, 2), span_min=round(s.span_min, 1), rms_mas=round(s.rms_mas, 1), ecl_lat=s.ecl_lat, elong=s.elong)
    for c in S.columns:
        if c.startswith("ab_"): r[c] = round(getattr(s, c), 2)
    vs = s.sid.replace("_S5_", "_S35_") if s.stare.startswith("1049") else s.sid; f = "%s/vet/%s_forced.csv" % (W, vs)
    if os.path.exists(f):
        v = pd.read_csv(f); tr = v[v.kind == "track"]; nar = tr[tr.filt != "f213"]; rf = v[v.kind == "ref"]
        r.update(n_cover=len(tr), n_cover_no_f213=len(nar), forced_ge3_no_f213=int((nar.sn >= 3).sum()), forced_sn_min_no_f213=round(float(nar.sn.min()), 1), forced_sn_max=round(float(tr.sn.max()), 1), ref_sn_max=round(float(rf.sn.max()), 1) if len(rf) else np.nan, detectors="|".join(str(int(x)) for x in sorted(tr.det.unique())))
    if vs in D.index: d = D.loc[vs]; r.update(on_track_stack_sn=round(float(d.on_track_stack_sn), 1), displaced_stack_max=round(float(d.displaced_stack_max), 1), n_displaced_ge_on=int(d.n_displaced_ge_on))
    if s.sid in F.index:
        q = F.loc[s.sid]; r.update(fit_chi2=round(float(q.chi2_min), 1), fit_dof=int(q.dof), bound_au=q.allowed_bound_au, prograde_i40_q4_au=q.allowed_prograde_i40_q4_au, tno_au=q.allowed_tno_au, centaur_au=q.allowed_centaur_au, retrograde_au=q.allowed_retrograde_au,
                                   mainbelt_au=q.allowed_mainbelt_au, hilda_au=q.allowed_hilda_au, trojan_consistent=q.trojan_consistent if isinstance(q.trojan_consistent, str) else "")
    kf = "%s/known/known_%s.csv" % (W, s.stare)
    if os.path.exists(kf):
        k = pd.read_csv(kf)
        if len(k):
            sep = np.hypot((k.ra - s.ra) * np.cos(np.radians(s.dec)), k.dec - s.dec) * 3600; dv = np.hypot(k.ra_rate - s.rateE, k.dec_rate - s.rateN); j = dv.idxmin()
            r.update(sbident_objects_in_box=len(k), sbident_within_600arcsec_and_0p5arcsec_h=int(((sep < 600) & (dv < 0.5)).sum()), sbident_closest_rate=k.name[j], sbident_closest_rate_dv=round(float(dv[j]), 2), sbident_closest_rate_sep_arcsec=round(float(sep[j])))
        else: r.update(sbident_objects_in_box=0, sbident_within_600arcsec_and_0p5arcsec_h=0)
    else: r["sbident_objects_in_box"] = "not checked"
    if s.id in I.index: r.update(itf_obs_within_1p5deg_30d=int(I.loc[s.id].itf_obs_1p5deg_30d), itf_last_date_within_1p5deg=I.loc[s.id].itf_last_date_1p5deg)
    sp = np.hypot((P.ra_deg - s.ra) * np.cos(np.radians(s.dec)), P.dec_deg - s.dec) * 3600; m = sp < 60
    r.update(skydex_within_60arcsec="|".join(sorted(set(P.finding_id[m].astype(str)))) if m.any() else "", skydex_nearest_arcsec=round(float(sp.min())))
    rows.append(r)
C = pd.DataFrame(rows); C.to_csv(W + "/candidates/candidates_final.csv", index=False); pd.set_option("display.width", 330); pd.set_option("display.max_columns", 80); pd.set_option("display.max_colwidth", 40)
print(C.T.to_string())
