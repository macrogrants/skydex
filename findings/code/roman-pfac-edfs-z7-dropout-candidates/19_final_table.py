"""Final tables: the vetted candidates with every measurement, the dwarf-like dropouts, and the rejections by cause.
Reads only files produced by the earlier steps.  Cosmology for M_UV: flat LCDM, H0 = 70, Omega_m = 0.3.
outputs (work/highz/sel/): candidates_final.csv, dwarf_like.csv, rejections_by_cause.csv, controls_summary.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, glob, numpy as np, pandas as pd
from astropy.cosmology import FlatLambdaCDM
from astropy.coordinates import SkyCoord
import astropy.units as u
cosmo = FlatLambdaCDM(H0=70, Om0=0.3); D = "work/highz/sel/"; EE = json.load(open("work/highz/ee_fractions.json"))
F = pd.read_csv(D + "final_input.csv", dtype={"prog": str}); Z = pd.read_csv("work/highz/photoz/final_photoz.csv").drop(columns=["resolved"])
L = pd.read_csv(D + "l2_summary.csv"); EQ = pd.read_csv(D + "cand_euclid.csv"); ED = pd.read_csv(D + "cand_euclid_dr1.csv")
T = F.merge(Z, on="cid").merge(L, on="cid", how="left")
def name(ra, dec):
    c = SkyCoord(ra * u.deg, dec * u.deg); h = c.ra.hms; d = c.dec.signed_dms
    return "Roman J%02d%02d%04.1f%s%02d%02d%02d" % (h.h, h.m, np.floor(h.s * 10) / 10, "+" if d.sign >= 0 else "-", d.d, d.m, int(d.s))
T["name"] = [name(a, b) for a, b in zip(T.ra, T.dec)]; T["field"] = T.prog.map({"1084": "PFAC deep field (program 1084)", "1062": "Euclid Deep Field South (program 1062)"})
FILT = ["f062", "f087", "f106", "f129", "f158", "f184"]
for f in FILT:
    if "f_" + f not in T: continue
    T["flux_%s_nJy" % f] = T["f_" + f].round(1); T["err_%s_nJy" % f] = T["e_" + f].round(1)
    T["mag_" + f] = [("%.2f" % (31.4 - 2.5 * np.log10(a))) if a >= 2 * b else ((">%.2f" % (31.4 - 2.5 * np.log10(2 * b))) if b == b else "") for a, b in zip(T["f_" + f], T["e_" + f])]
# r = 0.4 arcsec aperture magnitude in F158 (captures more of a resolved source)
S4 = pd.concat([pd.read_parquet("work/highz/phot/%s_stack.parquet" % t) for t in ("all_1084", "all_1062")]); S4 = S4[(S4.filt == "f158") & S4.cid.isin(T.cid)].set_index("cid")
T["mag_f158_r04"] = [round(31.4 - 2.5 * np.log10(S4.loc[c, "f4"] / EE["f158"][2]), 2) if c in S4.index and S4.loc[c, "f4"] > 0 else np.nan for c in T.cid]
T["M_UV_r02"] = [round(31.4 - 2.5 * np.log10(f) - cosmo.distmod(z).value + 2.5 * np.log10(1 + z), 2) if z > 5 and f > 0 else np.nan for f, z in zip(T.f_f158, T.z_hi)]
T["M_UV_r04"] = [round(m - cosmo.distmod(z).value + 2.5 * np.log10(1 + z), 2) if z > 5 and m == m else np.nan for m, z in zip(T.mag_f158_r04, T.z_hi)]
T = T.merge(EQ[["cid", "eu_sep", "vis_sn", "decam_g_sn", "decam_r_sn", "decam_i_sn", "decam_z_sn"]].rename(columns={"eu_sep": "euclid_q1_sep_arcsec", "vis_sn": "euclid_q1_vis_2fwhm_sn"}), on="cid", how="left")
T = T.merge(ED[["cid", "n_within_1arcsec", "vis_det", "vis_1fwhm_sn", "vis_2fwhm_sn", "y_templfit_sn", "j_templfit_sn", "h_templfit_sn", "y_1fwhm_sn", "j_1fwhm_sn", "h_1fwhm_sn"]].rename(
    columns=lambda c: c if c == "cid" else "euclid_dr1deep_" + c), on="cid", how="left")
def klass(r):
    if r.visual == "faint, red": return "not a candidate: best fit z = %.1f; optical detection in Euclid DR1 deep (VIS)" % r.z_best
    if r.dchi2_dwarf < 0 and not r.resolved: return "dwarf-like point source (%s)" % r.dwarf_best.split(" (")[0]
    if r.grade in ("A", "B") and r.resolved:
        multi = r.n_distinct_red_positions >= 2 and r.n_dates_red >= 2
        return "photometric high-redshift candidate, tier 1 (several detector positions and dates)" if multi else "photometric high-redshift candidate, tier 2 (one Roman visit, one detector position; confirmed in Euclid near-infrared)"
    return "unclassified"
T["class"] = [klass(r) for r in T.itertuples()]
cols = ["name", "cid", "field", "ra", "dec", "class", "grade", "z_hi", "z16", "z84", "p_z_ge6", "p_z_ge6p5", "chi2_hi", "z_lo", "chi2_lo", "dchi2_lowz", "dwarf_best", "chi2_dwarf", "dchi2_dwarf", "z_qso", "chi2_qso",
        "M_UV_r02", "M_UV_r04", "mag_f158_r04"] + [c for f in FILT for c in ("mag_" + f, "flux_%s_nJy" % f, "err_%s_nJy" % f, "sn_" + f, "nvis_" + f) if c in T] + \
       ["drop", "brk", "brk_is_limit", "c129_158", "c158_184", "p_const_min", "excess", "excess_err", "excess_sigma", "resolved", "n_red_exposures", "n_distinct_red_positions", "n_detectors_red", "n_dates_red", "dates_red",
        "persist_checked", "persist_hits", "dq_flags_red"] + [c for c in T.columns if c.startswith("euclid_") or c.startswith("decam_")] + ["visual", "visual_note"]
T = T.rename(columns={"z_hi": "z_phot"}); cols = [c if c != "z_hi" else "z_phot" for c in cols]
T = T.sort_values(["prog", "class", "ra"], ascending=[False, True, True])
C = T[T["class"].str.startswith("photometric")]; C[cols].to_csv(D + "candidates_final.csv", index=False)
O = T[~T["class"].str.startswith("photometric")]; O[cols].to_csv(D + "other_vetted_sources.csv", index=False)
# dwarf-like dropouts among every source passing B1-B3 (for the ultracool-dwarf search)
o = []
for lab in ("real_1084", "real_1062"):
    S = pd.read_csv(D + "%s_survivors.csv" % lab, dtype={"prog": str}); P = pd.read_csv("work/highz/photoz/%s_photoz.csv" % lab).drop(columns=["resolved"])
    o.append(S[~S.duplicate_of_brighter_row & (S.mag_ref > 20)].merge(P, on="cid"))
S = pd.concat(o, ignore_index=True); Dw = S[S.dchi2_dwarf < 0].copy(); V = pd.read_csv(D + "visual_inspection.csv").set_index("cid"); CC = pd.read_csv(D + "cand_concentration.csv").set_index("cid")
Dw["name"] = [name(a, b) for a, b in zip(Dw.ra, Dw.dec)]; Dw["cutouts_inspected"] = [V.visual.get(c, "not inspected") for c in Dw.cid]
Dw["own_size_test"] = [("point-like (excess %.2f +- %.2f)" % (CC.excess[c], CC.excess_err[c]) if not CC.resolved[c] else "resolved") if c in CC.index else "not measured" for c in Dw.cid]
uc = glob.glob("work/ucd/final/positions_b1.csv"); U = pd.read_csv(uc[0]) if uc else None
Dw["in_ultracool_agent_list"] = [(U.name[(3600 * np.hypot((U.ra - a) * np.cos(np.radians(b)), U.dec - b)).idxmin()] if (3600 * np.hypot((U.ra - a) * np.cos(np.radians(b)), U.dec - b)).min() < 1 else "no") if U is not None else "not checked" for a, b in zip(Dw.ra, Dw.dec)]
Dw[["name", "cid", "ra", "dec", "status", "drop", "ref", "mag_ref", "sn_ref", "brk", "c129_158", "c158_184", "cat_r50_ref", "cat_ext_ref", "dwarf_best", "chi2_dwarf", "chi2_hi", "dchi2_dwarf", "z_best", "cutouts_inspected", "own_size_test", "in_ultracool_agent_list"]].to_csv(D + "dwarf_like.csv", index=False)
# rejections by cause
rows = []
cnt = pd.read_csv("work/highz/presel/counts.csv") if os.path.exists("work/highz/presel/counts.csv") else None
for prog, lab, a_q, a_p2 in (("1084", "real_1084", "work/highz/presel/1084_real_q_f087.csv", "work/highz/presel/1084_real_pass2.csv"), ("1062", "real_1062", "work/highz/presel/1062_real_q.csv", "work/highz/presel/1062_real_pass2.csv")):
    nq = len(pd.read_csv(a_q, usecols=["cid"])); n2 = len(pd.read_csv(a_p2, usecols=["cid"])); A = pd.read_csv(D + "%s_all.csv" % lab); Sv = pd.read_csv(D + "%s_survivors.csv" % lab); Vp = pd.read_csv(D + "visual_inspection.csv", dtype={"prog": str}); Vp = Vp[Vp.prog == prog]
    rows.append(dict(field=prog, stage="catalogue stage A list after coverage and neighbour tests", n=nq))
    if prog == "1062":
        ne = len(pd.read_csv("work/highz/presel/1062_real_q_euclid.csv", usecols=["cid"])); rows.append(dict(field=prog, stage="rejected: Euclid Q1 VIS detection (S/N >= 3 within 0.3 arcsec)", n=nq - ne)); nq = ne
    rows.append(dict(field=prog, stage="rejected in pass 1 (flux in the drop filter or a bluer one, or break too small with the catalogue red flux, or drop filter not covered)", n=nq - n2))
    rows.append(dict(field=prog, stage="measured in every filter (pass 2)", n=n2))
    for k, v in A[A.status == "fail"].fail.str.extract(r"(B\d|not covered)(?!.*(?:B\d|not covered))")[0].value_counts().items(): rows.append(dict(field=prog, stage="rejected at stage B, last class failing rule %s" % k, n=int(v)))
    rows.append(dict(field=prog, stage="pass B1-B3", n=int((A.status != "fail").sum())))
    rows.append(dict(field=prog, stage="  of these: same sky position in an overlapping cell", n=int(Sv.duplicate_of_brighter_row.sum())))
    rows.append(dict(field=prog, stage="  of these: 17-19 mag stars with a saturated core in the drop filter (fail B5 and/or B4)", n=int(((Sv.mag_ref < 20) & ~Sv.duplicate_of_brighter_row).sum())))
    u_ = Sv[~Sv.duplicate_of_brighter_row & (Sv.mag_ref > 20)]
    rows.append(dict(field=prog, stage="  of these: fail B4 (red continuum too red) and/or B5 (flux not constant between visits)", n=int((u_.status != "pass").sum())))
    rows.append(dict(field=prog, stage="pass B1-B5, unique", n=int((u_.status == "pass").sum())))
    for k, v in Vp.visual.value_counts().items(): rows.append(dict(field=prog, stage="cutout inspection: %s" % k, n=int(v)))
    lp = L[L.cid.isin(Vp.cid)]; rows.append(dict(field=prog, stage="exposure-level check: saturated pixel at the same detector position in the preceding exposures (persistence)", n=int((lp.persist_hits > 0).sum())))
    rows.append(dict(field=prog, stage="photometric high-redshift candidates", n=int((C.prog == prog).sum())))
    rows.append(dict(field=prog, stage="dwarf-like point sources", n=int((O.prog == prog).sum() - (O[O.prog == prog].visual == "faint, red").sum())))
pd.DataFrame(rows).to_csv(D + "rejections_by_cause.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_colwidth", 90)
print(C[["name", "class", "z_phot", "z16", "z84", "dchi2_lowz", "dchi2_dwarf", "M_UV_r02", "M_UV_r04", "excess_sigma"]].to_string(index=False)); print(O[["name", "class"]].to_string(index=False)); print(pd.DataFrame(rows).to_string(index=False))
