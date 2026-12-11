"""Summary products for the moving candidate's recovery and linkage work (read by 19_final_table.py):
 followup/<id>_<epoch>_forced_summary.csv  forced photometry of the recovered-epoch detections (each track position in its own
                                           exposure) and limits at the same sky position at the other epochs
 followup/<id>_linkage_named.csv           one row per designation tested with 32_linkage.py (12-08 arc only), incl. controls
usage: 36_ct1_summary.py <field> <id> <forced tag> <recovered epoch>"""
import sys, os, json, glob, numpy as np, pandas as pd
field, cid, tag, ep = sys.argv[1:5]; out = "work/transients/followup"; W = "work/transients/%s" % field
f = pd.read_csv("%s/forced_%s/forced.csv" % (W, tag)); c = pd.read_csv("%s/cands_%s.csv" % (W, tag)); own = {r.id: r.comparison.split()[3] for r in c.itertuples()}
f["own"] = [own[i] == e for i, e in zip(f.id, f.exp)]; rows = []
def wm(g): w = 1 / g.E_ap02 ** 2; m = (g.F_ap02 * w).sum() / w.sum(); return m, w.sum() ** -0.5
for flt, g in f[f.own].groupby("filt"):
    m, e = wm(g); rows.append(dict(what="detection, %s, each track position in its own exposure" % ep, filt=flt, n=len(g), flux_nJy=round(m, 1), err_nJy=round(e, 1), sn=round(m / e, 1), AB=round(31.4 - 2.5 * np.log10(m), 2), AB_err=round(1.0857 * e / m, 2),
                           detector_xy=";".join("wfi%02d(%.0f,%.0f)" % (r.det, r.x, r.y) for r in g.itertuples()), dq_or=int(np.bitwise_or.reduce(g.dqor_ap02.values.astype("int64")))))
mid = c.id.iloc[len(c) // 2 - 1]
for (e_, flt), g in f[(f.id == mid) & (f.epoch != ep)].groupby(["epoch", "filt"]):
    m, e = wm(g); rows.append(dict(what="same sky position at %s" % e_, filt=flt, n=len(g), flux_nJy=round(m, 1), err_nJy=round(e, 1), sn=round(m / e, 1), AB=np.nan, AB_err=np.nan, limit3sig_AB=round(31.4 - 2.5 * np.log10(3 * e), 2)))
S = pd.DataFrame(rows); S.to_csv("%s/%s_%s_forced_summary.csv" % (out, cid, ep), index=False); pd.set_option("display.width", 250); print(S.to_string(index=False))
rows = []
for fn in sorted(glob.glob("%s/linkage_%s_*.json" % (out, cid))):
    j = json.load(open(fn)); t = os.path.basename(fn)[len("linkage_%s_" % cid):-5]
    rows.append(dict(tag=t, desig=j["desig"], n_obs=j["n_obs"], arc_d=round(j["arc_d"], 1), rms_own=round(j["rms_own"], 3), family_RA=("%.3f..%.3f" % tuple(j["fam_ra"])), family_Dec=("%.3f..%.3f" % tuple(j["fam_dec"])),
                     family_rateE=("%.2f..%.2f" % tuple(j["fam_rateE"])), family_rateN=("%.2f..%.2f" % tuple(j["fam_rateN"])), family_min_sep_arcsec=round(j["family_min_sep"]), cand_side_min_rms_arcsec=j.get("cand_family_min_rms_arcsec"),
                     dchi2=round(j["dchi2"], 1), joint_rms_own=round(j["rms_own_joint"], 3), verdict=j["verdict"], guard_n=j.get("guard_n"), guard_n_rejected=j.get("guard_n_dchi2_ge30"), mags=json.dumps(j.get("mags")), dmag_geometry=round(j.get("dmag_geometry", np.nan), 2)))
Lk = pd.DataFrame(rows); Lk.to_csv("%s/%s_linkage_named.csv" % (out, cid), index=False); print(Lk.drop(columns=["mags"]).to_string(index=False))
# post-hoc calibration of the orbit-match cost with the additional rotated controls (29_ct1_search.py --rot-controls)
fs = glob.glob("%s/search_%s_%s_rotcontrols_*.csv" % (out, cid, ep)); fs = [x for x in fs if not x.endswith("_matches.csv") and not x.endswith("_summary.csv")]
if fs:
    d = pd.concat([pd.read_csv(x) for x in fs], ignore_index=True); m = d[d.ok == True]; real = m[m.case == "rot 0"]; ctrl = m[m.case != "rot 0"]; ctrl.to_csv("%s/search_%s_%s_rotcontrols_matches.csv" % (out, cid, ep), index=False)
    first = pd.read_csv("%s/search_%s_%s_tracklets.csv" % (out, cid, ep)); first = first[(first.ok == True) & (first.case != "real")]
    sm = dict(real_cost=float(real.cost.min()) if len(real) else np.nan, n_control_cases=int(d[d.case != "rot 0"].case.nunique()), n_control_matches=len(ctrl), control_cost_min=float(ctrl.cost.min()), control_cost_median=float(ctrl.cost.median()),
              n_control_cost_le1=int((ctrl.cost <= 1).sum()), first_batch_control_cases=int(first.case.nunique()), first_batch_control_matches=len(first))
    pd.DataFrame([sm]).to_csv("%s/search_%s_%s_rotcontrols_summary.csv" % (out, cid, ep), index=False); print(sm)
