"""Tables and figures of the result, from the per-field outputs (no new measurement).
usage: 60_products.py <tag>
Reads  work/ucd/final/candidates_<tag>.csv (31_characterise.py final), work/ucd/<field>/stageA_*.{csv,txt},
       stageB_<tag>*.csv, completeness_<tag>.csv, work/ucd/expected/*.csv, work/ucd/visual_<tag>.csv
Writes work/ucd/final/: catalog.csv            one row per surviving candidate (new and known), numbered
                        stageA_all.csv         every stage-A candidate of every field with its outcome at each stage-B rule
                        fields.csv, fields.txt per field: area, exposures, depth, stage-A count, noise control, stage-B survivors, expected
                        completeness_all.csv   injection completeness of all fields
                        plot_series.json       colour-colour data for the entry's plot
                        colour_colour.png, counts.png"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob, json, re
tag = sys.argv[1]; O = W + "/final"
X = pd.read_csv(O + "/candidates_%s.csv" % tag); V = pd.read_csv(W + "/visual_%s.csv" % tag)
Fd = pd.read_csv(W + "/fields.csv").set_index("field"); AR = pd.read_csv(W + "/expected/area.csv").set_index("field")
RF = [f for f in RFILT if "m_" + f in X]
known_cols = [c for c in X.columns if c.startswith("known_")]


def is_known(r):
    hit = []
    for c in ("known_simbad_5as", "known_ultracoolsheet_10as", "known_vizier_zerjal26_3as", "known_vizier_dalponte23_3as", "known_vizier_carnero19_3as", "known_vizier_mohandasan26_3as", "known_skydex_index_10as", "known_pm_search_lists_2as"):
        v = str(r.get(c, "none"))
        if v in ("none", "nan", "NOT CHECKED") or v.startswith("NOT CHECKED"): continue
        if c == "known_skydex_index_10as":       # the index is searched to 10 arcsec; only an indexed position within 2 arcsec is the same object
            v = "; ".join(x for x in v.split("; ") if float(re.search(r"\(([\d.]+)\"\)", x).group(1)) <= 2.0)
            if not v: continue
        hit.append("%s: %s" % (c[6:], v))
    return "; ".join(hit)


if "dup_of_field" not in X: X["dup_of_field"] = ""
X["dup_of_field"] = X.dup_of_field.fillna("")
# novelty checks were run once per object: copy them to the secondary row of an object selected in two overlapping fields
for i in X.index[X.dup_of_field != ""]:
    j = X.index[(X.dup_of_field == "") & (sep_arcsec(X.ra.values, X.dec.values, X.ra[i], X.dec[i]) < 1.0)]
    if len(j):
        for c in known_cols: X.loc[i, c] = X.loc[j[0], c]
X["catalogued_as"] = X.apply(is_known, axis=1); X["status"] = np.where(X.catalogued_as != "", "known", "new candidate")
cwf = W + "/pm/catwise_motion.csv"
if os.path.exists(cwf):                                                  # motion from CatWISE2020 to Roman (35_catwise_motion.py)
    cw = pd.read_csv(cwf); cw = cw[cw.status == "measured"].drop_duplicates("name")
    cw = cw.rename(columns=dict(catwise="cw_name", sep_arcsec="cw_sep", w1="cw_w1", w2="cw_w2", w1snr="cw_w1snr", w2snr="cw_w2snr", dt_yr="cw_dt_yr", pmra="cw_pmra", pmdec="cw_pmdec", pm="cw_pm", pm_err_ra="cw_pm_err_ra", pm_err_dec="cw_pm_err_dec",
                                S="cw_S", n_neigh="cw_n_neigh", frac_neigh_larger="cw_frac_neigh_larger", catwise_pmra="cw_cat_pmra", catwise_pmdec="cw_cat_pmdec", catwise_sigpmra="cw_cat_sigpmra", catwise_sigpmdec="cw_cat_sigpmdec"))
    X = X.merge(cw[["name"] + [c for c in cw.columns if c.startswith("cw_")]], on="name", how="left")
    for k, dcol in (("cw_vtan", "d_pc"), ("cw_vtan_lo", "d_lo"), ("cw_vtan_hi", "d_hi")): X[k] = 4.74 * X.cw_pm / 1e3 * X[dcol]
XA = X.copy()                                                            # all rows, for the per-field counts
also = {(r["name"], r.dup_of_field): r.field for _, r in X[X.dup_of_field != ""].iterrows()}
X = X[X.dup_of_field == ""].copy(); X["also_selected_in"] = [also.get((n, f), "") for n, f in zip(X.name, X.field)]
X = X.sort_values(["status", "m_f129"], ascending=[False, True]).reset_index(drop=True); X.insert(0, "no", np.arange(1, len(X) + 1))
keep = ["no", "name", "status", "field", "also_selected_in", "ra", "dec", "mjd"] + sum([["m_" + f, "sn_" + f, "lim2_" + f] for f in RF], []) + \
       ["type_best", "spt_lo", "spt_hi", "teff_lo", "teff_hi", "d_pc", "d_lo", "d_hi", "roman_chi2_TY", "roman_nband", "roman_hardest", "roman_dchi2", "roman_dchi2_L", "roman_dchi2_M", "roman_dchi2_redstar", "roman_dchi2_gal", "roman_dchi2_qso",
        "morph", "conc", "conc_err", "note", "euclid_release", "euclid_sep", "m_euclid_y", "sn_euclid_y", "m_euclid_j", "sn_euclid_j", "m_euclid_h", "sn_euclid_h", "sn_euclid_vis", "euclid_sn_comb", "euclid_pred_chi2",
        "joint_chi2_TY", "joint_nband", "joint_hardest", "joint_dchi2", "joint_spt_lo", "joint_spt_hi", "pmra", "pmdec", "pm_err_axis", "pm_S", "pm_p_null", "vtan", "vtan_lo", "vtan_hi", "latent_flagged_pairs", "latent_uncheckable_pairs",
        "cw_name", "cw_sep", "cw_w1", "cw_w2", "cw_w1snr", "cw_w2snr", "cw_dt_yr", "cw_pmra", "cw_pmdec", "cw_pm", "cw_pm_err_ra", "cw_pm_err_dec", "cw_S", "cw_n_neigh", "cw_frac_neigh_larger", "cw_cat_pmra", "cw_cat_pmdec", "cw_cat_sigpmra", "cw_cat_sigpmdec",
        "cw_vtan", "cw_vtan_lo", "cw_vtan_hi", "catalogued_as"] + known_cols
C = X[[c for c in keep if c in X]].copy()
for c in C.columns:
    if C[c].dtype == float and c not in ("ra", "dec"): C[c] = C[c].round(3)
C.to_csv(O + "/catalog.csv", index=False)

# ---------------- every stage-A candidate ----------------
rows = []; frows = []; comp = []
for field in Fd.index:
    D = W + "/" + field
    if not os.path.exists(D + "/stageA_candidates.csv"): continue
    A = pd.read_csv(D + "/stageA_candidates.csv"); cf = open(D + "/stageA_cutflow.txt").read()
    m = re.search(r"give ([\d.]+) \+/- ([\d.]+) passing", cf); noise = (float(m.group(1)), float(m.group(2))) if m else (np.nan, np.nan)
    E = pd.read_csv(D + "/exposures.csv"); nexp = E.filt.value_counts().sort_index()
    rec = dict(field=field, program=str(Fd.loc[field, "prog"]), ra=Fd.loc[field, "ra"], dec=Fd.loc[field, "dec"], l=AR.loc[field, "l"] if field in AR.index else np.nan, b=AR.loc[field, "b"] if field in AR.index else np.nan,
               area_deg2=AR.loc[field, "area_search_deg2"] if field in AR.index else np.nan, exposures=" ".join("%s:%d" % (k.upper(), v) for k, v in nexp.items()),
               dates="%s to %s" % (str(E.t0.min())[:10], str(E.t0.max())[:10]), exptime_s=round(float(E.exptime.median()), 1), lim5_f129_median=round(float(A.lim5_f129.median()), 2) if len(A) else np.nan,
               n_stageA=len(A), noise_expect=noise[0], noise_sd=noise[1])
    sb = D + "/stageB_%s.csv" % tag; lf = D + "/latent_%s_summary.csv" % tag
    if os.path.exists(sb) and os.path.exists(lf):          # a field counts as searched in pixels only if the latent-image test (rule B8) was run too
        S = pd.read_csv(sb).merge(V, on="name", how="left"); S["field"] = field; LT = pd.read_csv(lf).set_index("name")
        latfail = S.name.map(lambda n: (n in LT.index) and not bool(LT.loc[n, "B2_from_clean_detections"]))
        S["outcome"] = np.where(~S.pass_B, "fails " + S[["B1", "B2", "B3", "B4", "B5", "B6"]].apply(lambda r: "+".join(k for k in r.index if not r[k]), axis=1),
                                np.where(S.verdict.astype(str).str.startswith("reject"), "rejected by eye", np.where(latfail, "rejected by the latent-image test (B8)", "kept")))
        S["note"] = np.where(latfail, S.name.map(lambda n: ("latent test: " + str(LT.loc[n, "flagged_pairs"])) if n in LT.index else ""), S.note)
        A2 = A.merge(S[["name", "pass_B", "B1", "B2", "B3", "B4", "B5", "B6", "outcome", "note", "type_best", "dchi2", "hardest", "morph"]], on="name", how="left"); A2["outcome"] = A2.outcome.fillna("not measured (no image read)")
        dc = D + "/stageB_%s_summary.txt" % tag; t = open(dc).read() if os.path.exists(dc) else ""
        m = re.search(r"displaced control: (\d+) blank positions measured; passing B1: (\d+); B1\+B2: (\d+); all of B1-B6: (\d+)", t)
        rec.update(pixel_stage="yes", n_stageB_pass=int(S.pass_B.sum()), n_rejected_by_eye=int((S.outcome == "rejected by eye").sum()), n_rejected_latent=int(S.outcome.str.startswith("rejected by the latent").sum()), latent_pairs=int(LT.n_pairs.sum()), latent_pairs_checked=int(LT.n_pairs_checked.sum()),
                   latent_pairs_not_checkable=int(LT.n_pairs_not_checkable.sum()), latent_pairs_flagged=int(LT.n_pairs_flagged.sum()), latent_candidates_flagged=int((LT.n_pairs_flagged > 0).sum()), n_kept=int((S.outcome == "kept").sum()),
                   n_known=int(XA[(XA.field == field) & (XA.status == "known")].shape[0]), n_new=int(XA[(XA.field == field) & (XA.status != "known")].shape[0]), n_also_in_other_field=int(XA[(XA.field == field) & (XA.dup_of_field != "")].shape[0]),
                   blank_positions=int(m.group(1)) if m else np.nan, blank_pass_B1=int(m.group(2)) if m else np.nan, blank_pass_all=int(m.group(4)) if m else np.nan)
        for k in ("B1", "B2", "B3", "B4", "B5", "B6"): rec["fail_first_" + k] = int((S[["B1", "B2", "B3", "B4", "B5", "B6"]].apply(lambda r: next((j for j in r.index if not r[j]), ""), axis=1) == k).sum())
    else:
        A2 = A.copy(); A2["outcome"] = "stage A only (pixel stage not run or not complete: amendments 4 and 5)"; rec.update(pixel_stage="no")
    rows.append(A2[[c for c in ["name", "field", "ra", "dec", "m_f129", "sn_f129", "m_f087", "m_f106", "m_f158", "m_f184", "nexp", "ndpos", "outcome", "B1", "B2", "B3", "B4", "B5", "B6", "type_best", "dchi2", "hardest", "morph", "note"] if c in A2]])
    cc = D + "/completeness_%s.csv" % tag
    if os.path.exists(cc):
        q = pd.read_csv(cc); comp.append(q)
        for t_, g in q.groupby("sptn"):
            mm = 0.5 * (g.m_lo + g.m_hi).values; c_ = g.comp.values; k = np.where(c_ >= 0.5 * c_.max())[0]
            if t_ in (25, 27): rec.update({"comp_plateau_T%d" % (t_ - 20): round(float(np.median(c_[mm <= 23.5])), 2), "comp_m50_T%d" % (t_ - 20): float(mm[k.max()]) if len(k) else np.nan})
    frows.append(rec)
SA = pd.concat(rows, ignore_index=True); SA.to_csv(O + "/stageA_all.csv", index=False)
FT = pd.DataFrame(frows)
# area searched twice (41_overlap.py): the second field of an overlapping pair keeps only its own part in area_unique_deg2,
# and its expected numbers are scaled by the same factor, so that sums over fields count sky and objects once
FT["area_unique_deg2"] = FT.area_deg2
ovf = W + "/expected/overlap.csv"; OV = pd.read_csv(ovf) if os.path.exists(ovf) else pd.DataFrame(dict(field_a=[], field_b=[], overlap_deg2=[]))
pixf = set(FT.field[FT.pixel_stage == "yes"])
for _, o in OV.iterrows():
    if o.field_a in pixf and o.field_b in pixf and o.overlap_deg2 > 0: FT.loc[FT.field == o.field_b, "area_unique_deg2"] -= o.overlap_deg2
FT["unique_factor"] = (FT.area_unique_deg2 / FT.area_deg2).round(4)
if comp: pd.concat(comp, ignore_index=True).to_csv(O + "/completeness_all.csv", index=False)
ex = W + "/expected/expected_with_completeness.csv"
if os.path.exists(ex):
    Ex = pd.read_csv(ex)
    for H in (119.0, 175.0, 324.0):
        for col, lab in (("rho_ucs", "direct"), ("rho_scaled", "scaled")):
            q = Ex[(Ex.H_pc == H) & (Ex.density == col)].set_index("field").n_T4_T8; FT["expect_T4T8_H%d_%s" % (H, lab)] = FT.field.map(q) * FT.unique_factor
FT.to_csv(O + "/fields.csv", index=False)
pd.set_option("display.width", 400); pd.set_option("display.max_columns", 100); pd.set_option("display.max_colwidth", 60)
txt = [FT.T.to_string(), ""]
pix = FT[FT.pixel_stage == "yes"]
txt.append("area searched twice by overlapping fields: %s; unique area of the fields with a pixel stage %.3f deg2" % ("; ".join("%s and %s %.4f deg2" % (o.field_a, o.field_b, o.overlap_deg2) for _, o in OV.iterrows() if o.overlap_deg2 > 0) or "none", pix.area_unique_deg2.sum()))
txt.append("fields with a pixel stage: %d; area %.3f deg2; stage-A candidates %d (noise control expects %.1f); pass stage B %d; rejected by eye %d; rejected by the latent-image test %d; kept %d = %d known + %d new"
           % (len(pix), pix.area_deg2.sum(), pix.n_stageA.sum(), pix.noise_expect.sum(), pix.n_stageB_pass.sum(), pix.n_rejected_by_eye.sum(), pix.n_rejected_latent.sum(), pix.n_kept.sum(), pix.n_known.sum(), pix.n_new.sum()))
txt.append("objects selected in two overlapping fields (counted in each field above, listed once in the catalogue): %d; unique kept objects %d = %d known + %d new" % (int((XA.dup_of_field != "").sum()), len(C), int((C.status == "known").sum()), int((C.status != "known").sum())))
txt.append("latent-image test over those fields: %d exposure pairs, %d checked, %d not checkable, %d flagged (in %d candidates)" % (pix.latent_pairs.sum(), pix.latent_pairs_checked.sum(), pix.latent_pairs_not_checkable.sum(), pix.latent_pairs_flagged.sum(), pix.latent_candidates_flagged.sum()))
txt.append("displaced blank positions over those fields: %d measured, %d pass B1, %d pass all of B1-B6" % (pix.blank_positions.sum(), pix.blank_pass_B1.sum(), pix.blank_pass_all.sum()))
ec = [c for c in FT.columns if c.startswith("expect_")]
if ec:
    he = pix[pix[ec[0]].notna()]
    txt.append("fields with an injection test: %d, unique area %.3f deg2, kept objects (each once) %d; expected T4-T8 (overlap counted once): %s" % (len(he), he.area_unique_deg2.sum(), int(C.field.isin(he.field).sum()), "; ".join("%s %.1f" % (c[13:], he[c].sum()) for c in ec)))
new = C[C.status != "known"]
txt.append("new candidates: %d; F129 %.2f to %.2f (median %.2f); best types: %s" % (len(new), new.m_f129.min(), new.m_f129.max(), new.m_f129.median(), new.type_best.astype(str).str.replace(r"atmo.*", "model", regex=True).value_counts().sort_index().to_dict()))
txt.append("distance (best type) of the new candidates: %.0f to %.0f pc, median %.0f" % (new.d_pc.min(), new.d_pc.max(), new.d_pc.median()))
for lim in (23.0, 24.0, 25.0): txt.append("  new candidates brighter than F129 = %.1f: %d" % (lim, int((new.m_f129 < lim).sum())))
txt.append("smallest chi-square margin over the best contaminant among the new candidates: %.1f (%s); hardest contaminant class counts: %s" % (new.roman_dchi2.min(), new.name[new.roman_dchi2.idxmin()], new.roman_hardest.value_counts().to_dict()))
txt.append("morphology of the new candidates: %s" % new.morph.value_counts().to_dict())
open(O + "/fields.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt[1:]))

# ---------------- colour-colour data and figures ----------------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
col = lambda d, a, b: (d["m_" + a] - d["m_" + b])
M = pd.read_parquet(W + "/edfs1062/master.parquet", columns=["n", "nexp", "f_f106", "e_f106", "f_f129", "e_f129", "f_f158", "e_f158", "ext_f129", "nn"])
M = M[(M.n == M.nexp) & (M.nexp >= 6) & (M.ext_f129 < 0.5) & (M.nn > 2.0) & (M.f_f129 / M.e_f129 > 50) & (M.f_f106 / M.e_f106 > 30) & (M.f_f158 / M.e_f158 > 30)]
M = M[abmag(M.f_f129) > 19.5].sample(n=min(700, len(M)), random_state=3)
stars = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(abmag(M.f_f106) - abmag(M.f_f129), abmag(M.f_f129) - abmag(M.f_f158))]
DT = pd.read_csv(W + "/synth/dwarf_colours_by_type.csv"); DT = DT[(DT.sptn >= 6) & (DT.sptn <= 28) & DT["f106-f129"].notna() & DT["f129-f158"].notna()]
locus = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(DT["f106-f129"], DT["f129-f158"])]
ok = C.m_f106.notna() & C.m_f158.notna()
pts = lambda d: [[round(float(a), 3), round(float(b), 3)] for a, b in zip(col(d, "f106", "f129"), col(d, "f129", "f158"))]
series = [dict(label="Isolated point sources in the program-1062 field (%d shown)" % len(stars), style="points", color="#cbd5e1", points=stars),
          dict(label="Median colours of M6 to T8 dwarfs (SpeX spectra through the Roman filters)", style="line", color="#64748b", points=locus),
          dict(label="New T-dwarf candidates (%d)" % int((ok & (C.status != "known")).sum()), style="points", color="#dc2626", points=pts(C[ok & (C.status != "known")])),
          dict(label="Known T dwarfs recovered (%d)" % int((ok & (C.status == "known")).sum()), style="points", color="#2563eb", points=pts(C[ok & (C.status == "known")]))]
json.dump(series, open(O + "/plot_series.json", "w"))
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.6))
a = ax[0]; a.plot(*np.array(stars).T, ".", color="0.8", ms=3, label="point sources, program 1062"); a.plot(*np.array(locus).T, "-", color="0.4", lw=1, label="SpeX medians M6-T8")
for s_, t_ in zip(DT.spt, locus):
    if s_ in ("M6", "L0", "L5", "T0", "T2", "T4", "T5", "T6", "T7", "T8"): a.annotate(s_, t_, fontsize=6, color="0.3")
a.plot(*np.array(series[2]["points"]).T, "o", color="tab:red", ms=3.5, label=series[2]["label"])
if series[3]["points"]: a.plot(*np.array(series[3]["points"]).T, "s", color="tab:blue", ms=5, label=series[3]["label"])
a.axhline(-0.10, color="k", lw=0.5, ls=":"); a.set_xlabel("F106 - F129 (AB)"); a.set_ylabel("F129 - F158 (AB)"); a.legend(fontsize=6.5); a.set_xlim(-0.2, 1.3); a.set_ylim(-1.2, 1.0)
a = ax[1]
ok2 = C.m_f184.notna() if "m_f184" in C else np.zeros(len(C), bool)
a.plot(col(C[ok2 & (C.status != "known")], "f129", "f158"), col(C[ok2 & (C.status != "known")], "f158", "f184"), "o", color="tab:red", ms=3.5)
a.plot(col(C[ok2 & (C.status == "known")], "f129", "f158"), col(C[ok2 & (C.status == "known")], "f158", "f184"), "s", color="tab:blue", ms=5)
DT2 = DT[DT["f158-f184"].notna()]; a.plot(DT2["f129-f158"], DT2["f158-f184"], "-", color="0.4", lw=1)
for s_, x_, y_ in zip(DT2.spt, DT2["f129-f158"], DT2["f158-f184"]):
    if s_ in ("M6", "L0", "L5", "T0", "T2", "T4", "T5", "T6", "T7", "T8"): a.annotate(s_, (x_, y_), fontsize=6, color="0.3")
a.set_xlabel("F129 - F158 (AB)"); a.set_ylabel("F158 - F184 (AB)"); a.set_title("candidates detected in F184 at 2 sigma or more", fontsize=8)
fig.tight_layout(); fig.savefig(O + "/colour_colour.png", dpi=120); plt.close(fig)
# counts against expectation
if os.path.exists(O + "/completeness_all.csv") and ec:
    fig, a = plt.subplots(figsize=(6, 4)); he = FT[(FT.pixel_stage == "yes") & FT[ec[0]].notna()]
    q = C[C.field.isin(he.field)]; a.hist(q.m_f129, bins=np.arange(19, 27.01, 0.5), histtype="step", color="k", label="kept candidates in fields with an injection test (%d)" % len(q))
    a.set_xlabel("F129 (AB)"); a.set_ylabel("number per 0.5 mag"); a.legend(fontsize=7); a.set_title("expected T4-T8 in the same fields: " + ", ".join("%.0f" % he[c].sum() for c in ec), fontsize=7)
    fig.tight_layout(); fig.savefig(O + "/counts.png", dpi=120)
