"""Every number quoted in the entry, taken from the tables of the analysis (work/ucd/final and the per-field outputs).
Writes numbers.json (front-matter text and the values) and body.md (body_template.md with the values filled in).
usage (from the project root): python skydex/ucd/roman-wfi-t-dwarf-candidates/entry_numbers.py"""
import json, re, os, glob
import numpy as np, pandas as pd
D = "skydex/ucd/roman-wfi-t-dwarf-candidates/"; W = "work/ucd/"; Fn = W + "final/"
C = pd.read_csv(Fn + "catalog.csv"); FT = pd.read_csv(Fn + "fields.csv"); SA = pd.read_csv(Fn + "stageA_all.csv"); CM = pd.read_csv(Fn + "completeness_all.csv")
new = C[C.status != "known"].copy(); kn = C[C.status == "known"]; pix = FT[FT.pixel_stage == "yes"]; nop = FT[FT.pixel_stage != "yes"]
K = {}
f1 = lambda v: "%.1f" % v
f2 = lambda v: "%.2f" % v
num = lambda v: "{:,}".format(int(v))
K.update(n_new=len(new), n_known=len(kn), n_kept=len(C), n_fields=len(pix), area="%.2f" % pix.area_unique_deg2.sum(), n_stageA=num(pix.n_stageA.sum()), noise_expect="%.0f" % pix.noise_expect.sum(),
         n_passB=int(pix.n_stageB_pass.sum()), n_eye=int(pix.n_rejected_by_eye.sum()), blank_n=num(pix.blank_positions.sum()), blank_b1=int(pix.blank_pass_B1.sum()), blank_all=int(pix.blank_pass_all.sum()),
         m_min=f2(new.m_f129.min()), m_max=f2(new.m_f129.max()), m_med=f2(new.m_f129.median()), d_min="%.0f" % new.d_pc.min(), d_max="%.0f" % new.d_pc.max(), d_med="%.0f" % new.d_pc.median(),
         n_lt23=int((new.m_f129 < 23).sum()), n_lt24=int((new.m_f129 < 24).sum()), n_lt25=int((new.m_f129 < 25).sum()), n_ge25=int((new.m_f129 >= 25).sum()),
         dchi_min=f1(new.roman_dchi2.min()), dchi_med=f1(new.roman_dchi2.median()), n_dchi_lt25=int((new.roman_dchi2 < 25).sum()),
         dchi_gal_min=f1(new[["roman_dchi2_gal", "roman_dchi2_qso"]].min(axis=1).min()), dchi_gal_med=f1(new[["roman_dchi2_gal", "roman_dchi2_qso"]].min(axis=1).median()),
         dchi_red_min=f1(new.roman_dchi2_redstar.min()),
         n_hard_L=int((new.roman_hardest == "L").sum()), n_hard_M=int((new.roman_hardest == "M").sum()), n_hard_other=int((~new.roman_hardest.isin(["L", "M"])).sum()), n_hard_LM=int(new.roman_hardest.isin(["L", "M"]).sum()),
         n_point=int((new.morph == "point-like").sum()), n_undet=int((new.morph == "undetermined").sum()), n_noted=int(new.note.notna().sum()))
# type counts: best type floor
bt = new.type_best.astype(str); isnum = bt.str.match(r"^T[\d.]+$"); tnum = bt[isnum].str[1:].astype(float)
K.update(n_T3=int((tnum < 4).sum()), n_T4_5=int(((tnum >= 4) & (tnum < 6)).sum()), n_T6_7=int(((tnum >= 6) & (tnum < 8)).sum()), n_T8_9=int((tnum >= 8).sum()), n_model=int((~isnum).sum()))
# per-field lines
lab = lambda f: {"edfs1062": "Euclid Deep Field South (program 1062)", "n1089_p00": "program 1089 field at 03h42m -47.3 deg (it contains the galaxy NGC 1433)", "nep_p00": "north ecliptic pole field 1 (programs 1012 and 1015)", "nep_p01": "north ecliptic pole field 2 (programs 1012 and 1015)"}.get(f, "program 1020 pointing %s" % f[-2:])
rows = []
for _, r in pix.iterrows():
    rows.append("| %s | %.3f, %+.3f | %+.0f | %.3f | %s | %d | %.1f | %d | %d | %d | %d | %s | %s |" % (lab(r.field), r.ra, r.dec, r.b, r.area_deg2, r.exposures.replace(":", " x").replace(" x", " ×", 0), r.n_stageA, r.noise_expect, r.n_stageB_pass, r.n_rejected_by_eye, r.n_known, r.n_new,
                ("%.2f" % r.comp_m50_T5) if "comp_m50_T5" in r and np.isfinite(r.get("comp_m50_T5", np.nan)) else "n/a", ("%.1f to %.1f" % (r.expect_T4T8_H175_direct, r.expect_T4T8_H324_scaled)) if "expect_T4T8_H175_direct" in r and np.isfinite(r.get("expect_T4T8_H175_direct", np.nan)) else "n/a"))
K["field_table"] = "| Field | RA, Dec (deg) | b (deg) | Area (deg2) | Exposures per filter | Stage A | Expected from noise | Pass stage B | Rejected by eye | Known | New | F129 at half completeness (T5) | Expected T4 to T8 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows)
K["nop_fields"] = "; ".join("%s: %d stage-A candidates against %.0f expected from noise" % (lab(r.field) if r.field != "p1084_p00" else "program 1084 field at 17h36m +73.1 deg", r.n_stageA, r.noise_expect) for _, r in nop.iterrows()) or "none"
# expected numbers (fields with an injection test)
ec = [c for c in FT.columns if c.startswith("expect_")]; he = pix[pix[ec[0]].notna()] if ec else pix.iloc[:0]
K.update(n_fields_inj=len(he), area_inj="%.2f" % he.area_unique_deg2.sum(), n_kept_inj=int(C.field.isin(he.field).sum()))
for c in ec: K[c] = f1(he[c].sum())
EB = pd.read_csv(W + "expected/expected_by_mag.csv") if os.path.exists(W + "expected/expected_by_mag.csv") else None
if EB is not None:
    q = C[C.field.isin(he.field)]; rows = []; BV = []
    for lo in np.arange(22.0, 26.5, 0.5):
        e = EB[(EB.m_lo == lo) & EB.field.isin(he.field)].copy(); e["n_scaled"] = e.n_scaled * e.field.map(FT.set_index("field").unique_factor)
        rows.append("| %.1f to %.1f | %d | %.1f | %.1f | %.1f |" % (lo, lo + 0.5, int(((q.m_f129 >= lo) & (q.m_f129 < lo + 0.5)).sum()), e[e.H_pc == 119].n_scaled.sum(), e[e.H_pc == 175].n_scaled.sum(), e[e.H_pc == 324].n_scaled.sum()))
        BV.append((lo, int(((q.m_f129 >= lo) & (q.m_f129 < lo + 0.5)).sum()), round(e[e.H_pc == 119].n_scaled.sum(), 1), round(e[e.H_pc == 175].n_scaled.sum(), 1), round(e[e.H_pc == 324].n_scaled.sum(), 1)))
    K["mag_table"] = "| F129 (AB) | Kept candidates | Expected, H = 119 pc | H = 175 pc | H = 324 pc |\n|---|---|---|---|---|\n" + "\n".join(rows)
    K["n_bright22"] = int((q.m_f129 < 22.0).sum())
    # added 2026-12-12 on resume: the comparison sentence is computed from the table, not fixed wording
    btw = [b for b in BV if b[3] <= b[1] <= b[4]]; oth = [b for b in BV if not (b[3] <= b[1] <= b[4])]
    K["counts_vs_model"] = ("In %d of the %d magnitude bins the number kept lies between the 175 pc and 324 pc columns%s; summed over the table, %d were kept against %.0f, %.0f and %.0f expected for 119, 175 and 324 pc."
        % (len(btw), len(BV), ("" if not oth else " (outside that range: " + "; ".join("%.1f to %.1f, %d kept" % (b[0], b[0] + 0.5, b[1]) for b in oth) + ")"), sum(b[1] for b in BV), sum(b[2] for b in BV), sum(b[3] for b in BV), sum(b[4] for b in BV)))
# completeness summary
pl = CM[(CM.m_hi <= 23.6)].groupby(["field", "sptn"]).comp.median().unstack("sptn")
K.update(comp_lo=f2(pl.min().min()), comp_hi=f2(pl.max().max()), comp_T5_med=f2(pl[25].median()), comp_T4_med=f2(pl[24].median()),
         m50_min=f2(pix.comp_m50_T5.min()), m50_max=f2(pix.comp_m50_T5.max()))
pa = CM[(CM.m_hi <= 23.6)].groupby(["field", "sptn"]).comp_A.median().unstack("sptn"); K.update(compA_T5_med=f2(pa[25].median()), compA_T4_med=f2(pa[24].median()))
tm = new[~isnum].type_best.astype(str).str.extract(r"T(\d+)")[0].dropna().astype(int); K["teff_models"] = ("%d to %d K" % (tm.min(), tm.max())) if len(tm) else "n/a"
# the brightest candidates table
rows = []
for _, r in new.sort_values("m_f129").head(25).iterrows():
    col = lambda a, b: ("%+.2f" % (r["m_" + a] - r["m_" + b])) if np.isfinite(r.get("m_" + a, np.nan)) and np.isfinite(r.get("m_" + b, np.nan)) else "n/a"
    rows.append("| %d | %s | %.5f | %+.5f | %.2f | %s | %s | %s | %s | %s (T%g to T%g) | %.0f (%.0f to %.0f) | %.0f (%s) |" % (r.no, r["name"], r.ra, r.dec, r.m_f129, col("f087", "f106"), col("f106", "f129"), col("f129", "f158"), col("f158", "f184"),
                str(r.type_best) if str(r.type_best).startswith("T") else "model fit", r.spt_lo - 20, r.spt_hi - 20, r.d_pc, r.d_lo, r.d_hi, r.roman_dchi2, r.roman_hardest))
K["bright_table"] = "| No. | Name | RA (deg) | Dec (deg) | F129 | F087−F106 | F106−F129 | F129−F158 | F158−F184 | Type (range) | Distance, pc (range) | Chi-square margin (next class) |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows)
lead = new.sort_values("m_f129").iloc[0]
K.update(lead_name=lead["name"], lead_m=f2(lead.m_f129), lead_type=str(lead.type_best), lead_d="%.0f" % lead.d_pc, lead_dlo="%.0f" % lead.d_lo, lead_dhi="%.0f" % lead.d_hi, lead_field=lab(lead.field), lead_known=str(lead.get("catalogued_as", "")),
         lead_cw=str(lead.get("known_catwise2020_4as", "")), lead_simbad=str(lead.get("known_simbad_5as", "")), lead_gaia=str(lead.get("known_gaia_dr3_2as", "")))
# colours of the sample
cc = lambda a, b: (new["m_" + a] - new["m_" + b]).dropna()
K.update(c_106_129="%.2f to %.2f (median %.2f)" % (cc("f106", "f129").min(), cc("f106", "f129").max(), cc("f106", "f129").median()), c_129_158="%.2f to %.2f (median %.2f)" % (cc("f129", "f158").min(), cc("f129", "f158").max(), cc("f129", "f158").median()),
         c_158_184="%.2f to %.2f (median %.2f, %d objects detected in F184)" % (cc("f158", "f184").min(), cc("f158", "f184").max(), cc("f158", "f184").median(), len(cc("f158", "f184"))),
         c_087_106="%.2f to %.2f (median %.2f, %d objects detected in F087)" % (cc("f087", "f106").min(), cc("f087", "f106").max(), cc("f087", "f106").median(), len(cc("f087", "f106"))))
# Euclid
e = new[new.euclid_sn_comb.notna()] if "euclid_sn_comb" in new else new.iloc[:0]
K.update(n_euclid=len(e), n_euclid5=int((e.euclid_sn_comb >= 5).sum()), n_euclid3=int((e.euclid_sn_comb >= 3).sum()), euclid_chi_med=f1(e.euclid_pred_chi2.median()) if len(e) else "n/a", n_euclid_chi_hi=int((e.euclid_pred_chi2 > 11.3).sum()) if len(e) else 0,
         n_in_euclid_fields=int(new.field.isin(["edfs1062", "nep_p00", "nep_p01", "n1089_p00"]).sum()), n_euclid_none=int(new.field.isin(["edfs1062", "nep_p00", "nep_p01", "n1089_p00"]).sum()) - len(e),
         joint_dchi_min=f1(e.joint_dchi2.min()) if len(e) else "n/a", n_vis=int((e.sn_euclid_vis > 5).sum()) if "sn_euclid_vis" in e else 0)
# known T7 control
if len(kn):
    k = kn.iloc[0]; K.update(k_name=k["name"], k_m=f2(k.m_f129), k_type=str(k.type_best), k_range="T%g to T%g" % (k.spt_lo - 20, k.spt_hi - 20), k_d="%.0f" % k.d_pc, k_dlo="%.0f" % k.d_lo, k_dhi="%.0f" % k.d_hi, k_dchi="%.0f" % k.roman_dchi2,
                             k_pm="(%+.1f, %+.1f) ± %.1f" % (k.pmra, k.pmdec, k.pm_err_axis), k_S=f1(k.pm_S), k_062="%.2f" % k.m_f062 if np.isfinite(k.m_f062) else "n/a", k_sn062=f1(k.sn_f062), k_vtan="%.0f" % k.vtan if np.isfinite(k.get("vtan", np.nan)) else "n/a",
                             k_vlo="%.0f" % k.vtan_lo if np.isfinite(k.get("vtan_lo", np.nan)) else "n/a", k_vhi="%.0f" % k.vtan_hi if np.isfinite(k.get("vtan_hi", np.nan)) else "n/a")
# motions of the new candidates
pm = new[new.pm_S.notna()] if "pm_S" in new else new.iloc[:0]
K.update(n_pm=len(pm), n_pm3=int((pm.pm_S >= 3).sum()), pm_err_med=f1(pm.pm_err_axis.median()) if len(pm) else "n/a", pm_best=", ".join("%s (S = %.1f, null probability %.3f)" % (r["name"], r.pm_S, r.pm_p_null) for _, r in pm[pm.pm_S >= 3].iterrows()) or "none")
# motions from CatWISE2020 to Roman (35_catwise_motion.py), and the CatWISE sources near fainter candidates
def cwline(r):
    fr = "none of %d neighbouring CatWISE sources of similar brightness has an offset as large" % r.cw_n_neigh if r.cw_frac_neigh_larger == 0 else "%.0f%% of %d neighbouring CatWISE sources of similar brightness have an offset as large" % (100 * r.cw_frac_neigh_larger, r.cw_n_neigh)
    return ("%s (F129 = %.2f, type %s): CatWISE %s, W1 = %.2f, W2 = %.2f, lies %.2f arcsec from the Roman position; over %.1f years that is (%+.0f ± %.0f, %+.0f ± %.0f) mas/yr in RA and Dec, %.1f sigma, and %s. CatWISE's own fit gives (%+.0f ± %.0f, %+.0f ± %.0f). "
            "Tangential velocity %.0f km/s at the photometric distance (%.0f to %.0f over its range)") % (r["name"], r.m_f129, r.type_best, r.cw_name, r.cw_w1, r.cw_w2, r.cw_sep, r.cw_dt_yr, r.cw_pmra, r.cw_pm_err_ra, r.cw_pmdec, r.cw_pm_err_dec, r.cw_S, fr,
                                                                                                         r.cw_cat_pmra, r.cw_cat_sigpmra, r.cw_cat_pmdec, r.cw_cat_sigpmdec, r.cw_vtan, r.cw_vtan_lo, r.cw_vtan_hi)
cwn = new[new.cw_S.notna()].sort_values("m_f129") if "cw_S" in new else new.iloc[:0]; cwk = kn[kn.cw_S.notna()] if "cw_S" in kn else kn.iloc[:0]
K.update(n_cw=len(cwn), n_cw5=int((cwn.cw_S >= 5).sum()), cw_lines=" ".join("%s." % cwline(r) for _, r in cwn.iterrows()) or "none", n_bright_cw=int((new.m_f129 < 22.6).sum()), n_bright_nocw=int((new.m_f129 < 22.6).sum()) - len(cwn),
         cw_names=", ".join(cwn.name) or "none", k_cw=cwline(cwk.iloc[0]) if len(cwk) else "not measured", n_moving=int((cwn.cw_S >= 5).sum()))
CN = pd.read_csv(W + "pm/catwise_neighbours.csv") if os.path.exists(W + "pm/catwise_neighbours.csv") else pd.DataFrame(dict(name=[], verdict=[]))
CN = CN[CN.name.isin(new.name)]; K.update(n_cwn=CN.name.nunique(), n_cwn_self=int((CN.verdict == "candidate itself").sum()), n_cwn_neigh=int((CN.verdict == "neighbour").sum()), n_cwn_unclear=int((CN.verdict == "unclear").sum()),
                                         cwn_unclear="; ".join("%s (%s at %.1f arcsec)" % (r["name"], r.catwise, r.sep_candidate_arcsec) for _, r in CN[CN.verdict == "unclear"].iterrows()) or "none")
OVn = pd.read_csv(W + "expected/overlap.csv") if os.path.exists(W + "expected/overlap.csv") else pd.DataFrame(dict(field_a=[], field_b=[], overlap_deg2=[]))
OVn = OVn[OVn.field_a.isin(pix.field) & OVn.field_b.isin(pix.field) & (OVn.overlap_deg2 > 0)]
K.update(overlap_txt="; ".join("%s and %s share %.3f deg2" % (lab(o.field_a), lab(o.field_b), o.overlap_deg2) for _, o in OVn.iterrows()) or "no two fields overlap", n_dup=int((C.also_selected_in.fillna("") != "").sum()) if "also_selected_in" in C else 0,
         dup_names=", ".join(C[C.also_selected_in.fillna("") != ""].name) if "also_selected_in" in C else "")
# latent-image test (37_latent.py, 38_exposure_consistency.py)
ctl = [pd.read_csv(W + f + "/latent_b1_control.csv") for f in pix.field if os.path.exists(W + f + "/latent_b1_control.csv")]; ctl = pd.concat(ctl, ignore_index=True) if ctl else pd.DataFrame(dict(flagged=[], cat_ab_8px=[]))
LP = pd.concat([pd.read_csv(W + f + "/latent_b1.csv").assign(field=f) for f in pix.field if os.path.exists(W + f + "/latent_b1.csv")], ignore_index=True)
nck = LP[LP.status.astype(str).str.startswith("not checkable")]
LR = pd.read_csv(Fn + "latent_rejected_b1.csv") if os.path.exists(Fn + "latent_rejected_b1.csv") else pd.DataFrame(dict(name=[], latent=[]))
LR = LR[LR.field.isin(pix.field)] if len(LR) else LR
EC = pd.read_csv(Fn + "exposure_consistency_b1.csv"); EC = EC[EC.name.isin(C.name)].drop_duplicates(["name", "field"])
K.update(lat_pairs=num(pix.latent_pairs.sum()), lat_checked=num(pix.latent_pairs_checked.sum()), lat_notcheck=num(pix.latent_pairs_not_checkable.sum()), lat_flag_pairs=int(pix.latent_pairs_flagged.sum()), lat_flag_cands=int(pix.latent_candidates_flagged.sum()),
         lat_rejected=int(pix.n_rejected_latent.sum()), lat_rejected_names="; ".join("%s (%s)" % (r["name"], r.latent_detail if str(r.latent_detail) != "nan" and r.latent_detail else "%d pairs without a readable earlier catalogue" % r.latent_uncheckable_pairs) for _, r in LR[LR.latent == "fail"].iterrows()) or "none",
         lat_notcheck_why="; ".join("%s: %d" % (k.replace("not checkable: ", ""), v) for k, v in nck.status.value_counts().items()) or "none", lat_prev_programs=", ".join(str(v) for v in sorted(set(LP.prev_prog.astype(int)))),
         lat_ctl_n=len(ctl), lat_ctl_flag=int((ctl.flagged == True).sum()), lat_ctl_cat=int(ctl.cat_ab_8px.notna().sum()), ec_n=num(EC.n_expected.sum()), ec_missing=int(EC.n_missing.sum()), ec_obj=int((EC.n_missing > 0).sum()),
         lat_kept_with_flag=int((C.latent_flagged_pairs > 0).sum()) if "latent_flagged_pairs" in C else 0, lat_kept_with_unchk=int((C.latent_uncheckable_pairs > 0).sum()) if "latent_uncheckable_pairs" in C else 0)
# lists handed over by the high-redshift dropout search of this project (36_external_list.py)
EL = pd.read_csv(W + "known/external_lists.csv") if os.path.exists(W + "known/external_lists.csv") else None
if EL is not None:
    dl = EL[EL.list == "highz_dwarf_like"].drop_duplicates("ext_id"); isin = dl.in_final_catalogue.astype(str).str.startswith("no. "); out_ = dl[~isin]; p1 = out_.stageA.astype(str).str.contains("P1 "); k1 = ~p1 & out_.stageA.astype(str).str.contains("K1 ")
    rc = EL[(EL.list == "highz_reversed_controls") & EL.their_note.astype(str).str.contains("compact source")].drop_duplicates("ext_id")
    K.update(hz_n=len(dl), hz_in=int(isin.sum()), hz_in_names=" and ".join(dl[isin].in_final_catalogue.str.replace(r" \(.*", "", regex=True)), hz_not=len(out_), hz_p1=int(p1.sum()), hz_k1=int(k1.sum()), hz_other=int(len(out_) - p1.sum() - k1.sum()),
             hz_k1_range="%+.2f to %+.2f" % (out_[k1].c_129_158.min(), out_[k1].c_129_158.max()) if k1.sum() else "n/a", hz_rc=len(rc), hz_rc_pass=int((rc.stageA == "passes").sum()), hz_rc_in=int(rc.in_final_catalogue.astype(str).str.startswith("no. ").sum()))
# known-dwarf and contaminant controls
R = pd.read_csv(W + "known/recovery.csv"); inside = R[~R.status.str.startswith("no Roman object")]
ml = inside[inside.sptn < 20]; K.update(n_ml=len(ml), n_ml_pass=int(ml.status.str.startswith("passes").sum()), n_ml_k1=int(ml.status.str.contains("K1").sum()), n_et=int(((inside.sptn >= 20) & (inside.sptn < 24)).sum()),
                                        n_lt=int((inside.drop_duplicates("rid").sptn >= 24).sum()), n_untyped=int(inside.sptn.isna().sum()), n_untyped_pass=int(inside[inside.sptn.isna()].status.str.startswith("passes").sum()))
CCn = pd.read_csv(W + "known/contaminant_control.csv").set_index("control")
for k, key in (("Gaia DR3 sources", "gaia"), ("Euclid Q1 galaxies (point_like_prob < 0.1, VIS < 24.5)", "egal"), ("Euclid Q1 point-like sources (point_like_prob > 0.9, VIS < 24.5)", "epl")):
    K["cc_%s_n" % key] = num(CCn.loc[k, "n_P1_P5"]); K["cc_%s_a" % key] = int(CCn.loc[k, "n_stageA"]); K["cc_%s_b" % key] = int(CCn.loc[k, "n_stageB"])
# stage-B failures
fb = {k: int(pix["fail_first_" + k].sum()) for k in ("B1", "B2", "B3", "B4", "B5", "B6")}; K.update({"fail_" + k: v for k, v in fb.items()})
near = SA[(SA.outcome.astype(str).str.startswith("fails")) & (SA.dchi2 > 9) & SA.type_best.astype(str).str.startswith("T")]
K.update(n_near=len(near), eye_list="; ".join("%s (%s)" % (r["name"], r.note) for _, r in SA[SA.outcome == "rejected by eye"].iterrows()) or "none")
# position stability
rms = []
for f in pix.field:
    S = pd.read_csv(W + f + "/stageB_b1.csv"); rms += list(S[S.name.isin(C.name)].pos_rms_mas.dropna())
K.update(rms_med="%.0f" % np.median(rms), rms_max="%.0f" % np.max(rms))
# synthetic colours
DT = pd.read_csv(W + "synth/dwarf_colours_by_type.csv").set_index("spt"); KS = pd.read_csv(W + "synth/check_vs_sanghi2024.csv")
K.update(sanghi_max=f2(KS[[c for c in KS.columns if c.endswith("_diff")]].abs().max().max()))
for t in ("M8", "L5", "T2", "T5", "T8"): K["col_" + t] = "%+.2f, %+.2f, %+.2f" % (DT.loc[t, "f106-f129"], DT.loc[t, "f129-f158"], DT.loc[t, "f158-f184"])
# catalogue checks
ctl = open(Fn + "novelty_b1_controls.txt").read(); dts = sorted(set(re.findall(r"query date \(UTC\): ([\d\-]+ [\d:]+)", ctl)))
K["novelty_date"] = dts[0] + " to " + dts[-1][-5:] if len(dts) > 1 else dts[0]; K["skydex_ver"] = re.findall(r"Skydex index: (.*?);", ctl)[-1]
NV = pd.read_csv(Fn + "novelty_b1.csv"); still = int(sum(NV[c].astype(str).str.startswith("NOT CHECKED").sum() for c in NV.columns[1:]))
first_fail = sorted(set(re.findall(r"CONTROL (vizier_\w+): [^;\n]*?-> 0 rows -> FAILED", ctl))); re_ok = re.findall(r"RECHECK CONTROL (vizier_\w+):.*-> (pass|FAILED)", ctl)
K["ctl_failed"] = ("in the first run the VizieR mirror returned empty pages to two of four parallel processes (controls of %s failed there and their rows were written NOT CHECKED); those rows were repeated one request at a time with the control cone before and after: %d of %d repeated controls passed; rows still NOT CHECKED in any column: %d"
                   % (", ".join(first_fail), sum(1 for _, v in re_ok if v == "pass"), len(re_ok), still)) if first_fail else ("none; rows NOT CHECKED in any column: %d" % still)
kc = [c for c in C.columns if c.startswith("known_")]
hits = {c[6:]: int((~new[c].astype(str).isin(["none", "nan", "no coverage"]) & ~new[c].astype(str).str.startswith("NOT CHECKED")).sum()) for c in kc}; notc = {c[6:]: int(new[c].astype(str).str.startswith("NOT CHECKED").sum()) for c in kc}
K.update({"hit_" + k.replace(".", "_"): v for k, v in hits.items()}); K.update({"notchecked_" + k.replace(".", "_"): v for k, v in notc.items()})
K["catwise_hits"] = "; ".join("%s: %s" % (r["name"], r.known_catwise2020_4as) for _, r in new.iterrows() if str(r.known_catwise2020_4as) not in ("none", "nan") and not str(r.known_catwise2020_4as).startswith("NOT")) or "none"
K["gaia_hits"] = "; ".join("%s: %s" % (r["name"], r.known_gaia_dr3_2as) for _, r in new.iterrows() if str(r.known_gaia_dr3_2as) not in ("none", "nan") and not str(r.known_gaia_dr3_2as).startswith("NOT")) or "none"
K["simbad_hits"] = "; ".join("%s: %s" % (r["name"], r.known_simbad_5as) for _, r in new.iterrows() if str(r.known_simbad_5as) not in ("none", "nan") and not str(r.known_simbad_5as).startswith("NOT")) or "none"
K["skydex_hits"] = "; ".join("%s: %s" % (r["name"], str(r.known_skydex_index_10as).replace('"', " arcsec")) for _, r in C.iterrows() if str(r.known_skydex_index_10as) not in ("none", "nan")) or "none"
json.dump(K, open(D + "values.json", "w"), indent=1, default=str)
for k in sorted(K):
    if "table" not in k: print("%-22s %s" % (k, str(K[k])[:150]))
if os.path.exists(D + "body_template.md"):
    open(D + "body.md", "w").write(open(D + "body_template.md").read().format_map(K))
if os.path.exists(D + "front_template.json"):
    T = open(D + "front_template.json").read()
    for k, v in K.items(): T = T.replace("{" + k + "}", json.dumps(str(v), ensure_ascii=False)[1:-1])
    left = re.findall(r"\{[a-zA-Z_0-9]+\}", T)
    if left: raise SystemExit("unfilled keys in front_template.json: %s" % left)
    json.loads(T); open(D + "numbers.json", "w").write(T)
