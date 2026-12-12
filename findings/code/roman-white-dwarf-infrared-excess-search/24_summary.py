"""Numbers of the report in one file: sample, what was searched (per program and filter), calibration, controls, limits, crowded fields.
-> work/wd/summary.json, work/wd/searched_by_program_filter.csv, work/wd/crowded_programs.csv, work/wd/limits_summary.csv"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json
from wdexcess import ALLF, IR, RED, rsd
from astropy.coordinates import SkyCoord; import astropy.units as u
TA = pd.read_csv(W + "/wd_table_all.csv", low_memory=False); T = pd.read_csv(W + "/wd_table.csv"); FT = pd.read_csv(W + "/wd_filter.csv"); E = pd.read_parquet(W + "/phot_exposure.parquet"); LIM = pd.read_csv(W + "/limits.csv")
S = {}; SP = pd.read_csv(W + "/sample_parent.csv", low_memory=False); SX = pd.read_csv(W + "/sample_extra.csv")
S["sample"] = dict(parent=len(SP), primary=int((SP["sample"] == "primary").sum()), secondary=int((SP["sample"] == "secondary").sum()), simbad_additions_with_gaia=len(SX), simbad_additions_pass_A4=int(SX.a4_pass.sum()), status=TA.status.value_counts().to_dict(),
                   searched_by_sample=T[T.status == "searched"]["sample"].value_counts().to_dict())
se = T[T.status == "searched"]; ids = set(se.iwd); f = FT[FT.iwd.isin(ids)]
ex = E[E.valid & E.iwd.isin(ids)]; pf = ex.groupby(["prog", "filt"]).agg(n_wd=("iwd", "nunique"), n_exposure_rows=("key", "size"), median_exptime=("exptime", "median")).reset_index(); pf.to_csv(W + "/searched_by_program_filter.csv", index=False)
S["searched"] = dict(n=len(se), per_filter=f.groupby("filt").iwd.nunique().to_dict(), per_program={int(k): int(v) for k, v in ex.groupby("prog").iwd.nunique().items()}, with_red_filter=int(se.filters.apply(lambda s: any(x in s.split() for x in RED)).sum()),
                     with_red_filter_and_anchor=int(((se.n_anchor > 0) & se.filters.apply(lambda s: any(x in s.split() for x in RED))).sum()), n_ir_filters_hist=se.n_ir.value_counts().sort_index().to_dict(), median_G=float(se.G.median()), G_range=[float(se.G.min()), float(se.G.max())],
                     prediction_kind=se.pkind.value_counts().to_dict(), model_kind=se.mkind.value_counts().to_dict())
S["exposure_cuts"] = pd.read_csv(W + "/phot_yield_by_program.csv").drop(columns=["prog"]).sum().astype(int).to_dict()
cz = json.load(open(W + "/calib_zp_cat_ref.json")) if os.path.exists(W + "/calib_zp_cat_ref.json") else {}; ZC = pd.read_parquet(W + "/calib_zp_cat.parquet"); Z = ZC[(ZC.prog != 1087) & (ZC.level == "catalogue")]
S["field_star_zero_point"] = dict(reference_mag_roman_minus_prediction=Z.groupby("filt").zp.median().round(4).to_dict(), catalogue_scatter_rsd_mag=Z.groupby("filt").zp.apply(rsd).round(4).to_dict(), median_error_of_a_catalogue_mag=Z.groupby("filt").zp_err.median().round(4).to_dict(),
                                   n_catalogues=Z.groupby("filt").size().to_dict(), n_rejected_abs_corr_gt_0p15=int(((ZC.prog != 1087) & (ZC.level != "none") & (ZC["corr"].abs() > 0.15)).sum()), n_with_zero_point=int(((ZC.prog != 1087) & (ZC.level != "none")).sum()))
cw = pd.read_csv(W + "/calib_wd.csv"); cw = cw[(cw.prog == "all") & cw.filt.isin(ALLF)]; S["wd_ensemble"] = cw[["filt", "pkind", "n", "delta", "delta_err", "rsd", "sigma_sys", "med_stat", "med_sig_pred"]].round(4).to_dict("records")
ct = json.load(open(W + "/controls.json")); S["controls"] = {k: ct[k] for k in ("excess", "mirror", "A_distribution", "offset_control", "expected_unresolved_blends", "crowding")}
# limits: objects that can pass E3 at all (a filter at >= 1.5 micron)
LIM["red"] = LIM.filters.apply(lambda s: any(x in s.split() for x in RED)); LIM["anch"] = LIM.n_anchor > 0; IC = pd.read_csv(W + "/inject_companion.csv"); ID = pd.read_csv(W + "/inject_disc.csv")
cap = LIM[LIM.red]; order = list(dict.fromkeys(IC.spt)); eff = []
for grp, sel in (("all searched", LIM.iwd), ("with a filter >= 1.5 micron", cap.iwd), ("with a filter >= 1.5 micron and an optical anchor (F062/F087)", cap[cap.anch].iwd), ("with a filter >= 1.5 micron, no optical anchor", cap[~cap.anch].iwd)):
    t = IC[IC.iwd.isin(sel) & (IC.base_tier == 0)]; e = t.assign(det=t.tier >= 1).groupby("spt").det.mean().reindex(order); n = t.iwd.nunique()
    for s_, v in e.items(): eff.append(dict(group=grp, n_objects=n, spt=s_, fraction_recovered=round(float(v), 3)))
    d = ID[ID.iwd.isin(sel)]; S.setdefault("limits", {})[grp] = dict(n=int(n), recovered_fraction={k: round(float(e[k]), 3) for k in ("M0", "M4", "M6", "M8", "L0", "L2", "L5", "L8", "T0", "T3", "T5") if k in e.index},
        dust_tau_min_median={str(k): (None if not np.isfinite(v) else float(v)) for k, v in d.groupby("T_dust").tau_min.median().items()}, dust_fraction_detectable={str(k): {"tau<=0.01": float((v <= 0.01).mean()), "tau<=0.03": float((v <= 0.03).mean()), "tau<=0.1": float((v <= 0.1).mean())} for k, v in d.groupby("T_dust").tau_min})
pd.DataFrame(eff).to_csv(W + "/limits_summary.csv", index=False)
# crowded programs: usable fraction
c = SkyCoord(T.ra.values * u.deg, T.dec.values * u.deg).galactic; T["l"] = c.l.deg; T["b"] = c.b.deg; rows = []
CR = [1006, 1008, 1018, 1019, 1028, 1029, 1032, 1041, 1047, 1053, 1054, 1055, 1059, 1060]
for p in CR:
    t = T[T.progs.astype(str).apply(lambda s: str(p) in s.split())]
    if not len(t): rows.append(dict(prog=p, n_wd=0)); continue
    rows.append(dict(prog=p, n_wd=len(t), n_not_crowded=int((~t.crowded).sum()), frac_crowded=float(t.crowded.mean()), median_P1=float(t.P1_red.median()), median_offset_veto_frac=float(t.offset_veto_frac.median()), n_neighbour=int(t.neighbour.sum()), l_med=float(t.l.median()), b_med=float(t.b.median()), ra_med=float(t.ra.median()), dec_med=float(t.dec.median())))
CP = pd.DataFrame(rows); CP.to_csv(W + "/crowded_programs.csv", index=False); S["crowded_programs"] = CP.round(3).to_dict("records")
nc = T[~T.crowded_prog & ~T.progs.astype(str).eq("1087")]; S["non_crowded_programs_excluding_1087_only"] = dict(n=len(nc), n_crowded=int(nc.crowded.sum()), n_neighbour=int(nc.neighbour.sum()), median_P1=float(nc.P1_red.median()))
RN = pd.read_csv(W + "/resolved_neighbours.csv"); S["resolved"] = dict(n_clusters=len(RN), n_ge2_exposures=int((RN.n_exp >= 2).sum()), pass_R1=int(RN.passes_R1.sum()), reported=RN[RN.reported][["iwd", "wd", "ra", "dec", "G", "sep", "pa", "n_exp", "filters", "p_chance", "progs"]].round(5).to_dict("records"), sum_p_chance_ge2=float(RN[RN.n_exp >= 2].p_chance.sum()))
json.dump(S, open(W + "/summary.json", "w"), indent=1, default=str); print(json.dumps(S, indent=1, default=str))
