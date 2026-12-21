# v2 aggregation: original 9 vetoes + 4 new automatic checks, applied identically to real triggers
# and to the matched trigger of every injected kilonova (end-to-end efficiency), then rate limits.
import json, glob, sys, numpy as np, pandas as pd
ROOT = "/root/kilonova"; RES = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/results_v2"
S, TR, INJ = [], [], []
for f in glob.glob(f"{RES}/*.json"):
    d = json.load(open(f)); S.append(d["summary"]); TR += d["triggers"]; INJ += d["injections"]
S = pd.DataFrame(S); S = S[S.status == "ok"].copy(); TR = pd.DataFrame(TR); INJ = pd.DataFrame(INJ)
TR["snr"] = np.maximum(TR.mf_snr, TR.gen)
REAL = TR[["name", "sector", "camera", "ccd", "t_peak", "by", "bx", "snr", "monopole_ratio", "n_half_1h", "edge_dist_02_d"]].copy()
# v3: only "clean" triggers count as evidence for recurrence / coincidence (single-cutout cuts passed);
# with ~10k noise-level triggers, coincidence with ANY trigger happens by chance and vetoed ~95% of injections
REAL["clean"] = (REAL.monopole_ratio >= 2) & (REAL.n_half_1h >= 3) & (REAL.edge_dist_02_d >= 1.5)

def context(name, sector, camera, t, by, bx):
    o = REAL[(REAL.sector == sector) & (REAL.name != name) & (np.abs(REAL.t_peak - t) < 0.5)]
    same_cam = o[o.camera == camera].name.nunique()            # any trigger, same camera, +-0.5 d
    any_cam = o.name.nunique()                                  # any trigger, any camera, +-0.5 d
    r = REAL[(REAL.name == name) & (REAL.sector != sector) & REAL.clean & (REAL.snr >= 8) &
             (np.hypot(REAL.by - by, REAL.bx - bx) <= 1.5)].sector.nunique()
    return same_cam, any_cam, r

def fails(r, n_same, n_any, n_rec):
    f = []
    g = lambda k, d=np.nan: r.get(k, d) if r.get(k, d) is not None else d
    snr = max(g("mf_snr", 0), g("gen", 0))
    if g("edge_dist_d", 9) < 1.0: f.append("near_gap_or_sector_edge")
    if n_same >= 1 and n_any >= 2: f.append("cross_galaxy_same_time")   # v3: same camera AND >=2 galaxies within 0.5 d
    if g("ctrl_same_time", 0) >= max(5.0, 0.5 * snr): f.append("off_galaxy_pixels_same_time")
    if g("bkg_z", 0) > 5: f.append("high_background")
    if not (g("monopole_ratio", 0) >= 2): f.append("dipole_not_monopole")
    if g("stamp_peak_off_box", 9) > 1.6: f.append("stamp_peak_not_at_box")
    if g("motion_px", 0) > 0.7: f.append("centroid_moves")
    if g("sys_corr_max", 0) > 0.9: f.append("tracks_pointing_or_scatter")   # v3: 0.6 -> 0.9 (0.6 vetoed many injections)
    if n_rec >= 1: f.append("recurs_in_other_sectors")
    # --- new v2 checks ---
    if g("n_half_1h", 0) < 3: f.append("NEW_short_spike_fwhm_lt_3h")
    if g("edge_dist_02_d", 9) < 1.5: f.append("NEW_within_1p5d_of_any_gap")
    if g("bc", 9) <= 2.5 and g("monopole_ratio", 0) < 5: f.append("NEW_core_dipole")
    if n_any >= 2: f.append("NEW_other_galaxies_any_camera_0p5d")   # v3: >=2 other galaxies
    return f

ctx = [context(r["name"], r.sector, r.camera, r.t_peak, r.by, r.bx) for _, r in TR.iterrows()]
TR["n_same_cam"], TR["n_any_cam"], TR["n_rec"] = zip(*ctx)
FL = [fails(r, a, b, c) for (_, r), (a, b, c) in zip(TR.to_dict("index").items(), ctx)]
TR["fail"] = ["|".join(x) for x in FL]
TR["fail_v1"] = ["|".join(y for y in x if not y.startswith("NEW_")) for x in FL]
TR["survives_v1"] = TR.fail_v1 == ""; TR["survives_v2"] = TR.fail == ""
TR.to_csv(f"{ROOT}/triggers_all_v3.csv", index=False)
TR[TR.survives_v1].to_csv(f"{ROOT}/survivors_v1_in_v3run.csv", index=False)
TR[TR.survives_v2].to_csv(f"{ROOT}/survivors_v3.csv", index=False)

# injections end to end
INJ = INJ[INJ.inj_in_data == True].copy()
e2e = []; why = []
for _, r in INJ.iterrows():
    h = r.inj_hit
    if not isinstance(h, dict): e2e.append(False); why.append("not_triggered"); continue
    a, b, c = context(r["name"], h["sector"], h["camera"], h["t_peak"], h["by"], h["bx"])
    f = fails(h, a, b, c); e2e.append(len(f) == 0); why.append("|".join(f))
INJ["e2e"] = e2e; INJ["e2e_fail"] = why
INJ["v1_pass"] = [isinstance(h, dict) and all(x.startswith("NEW_") for x in w.split("|") if x) for h, w in zip(INJ.inj_hit, why)]
INJ["dbin"] = pd.cut(INJ.dist_mpc, [0, 20, 30, 40, 50, 60])
tab = INJ.groupby("M").agg(n=("e2e", "size"), triggered=("inj_detected", "mean"), pass_v1_vetoes=("v1_pass", "mean"), pass_all_v2=("e2e", "mean")).round(3)
tabd = INJ.groupby(["M", "dbin"], observed=True).agg(n=("e2e", "size"), triggered=("inj_detected", "mean"), pass_all_v2=("e2e", "mean")).round(3)
tab.to_csv(f"{ROOT}/injection_recovery_end_to_end_v3.csv"); tabd.to_csv(f"{ROOT}/injection_recovery_end_to_end_by_distance_v3.csv")
lossv = pd.Series("|".join(INJ[INJ.inj_detected].e2e_fail).split("|")).value_counts()
# rate limits, end to end
S["db"] = pd.cut(S.dist_mpc, [0, 20, 30, 40, 50, 60]); S["yr"] = (S.t1 - S.t0) / 365.25; S["mweg"] = S.mstar / 6.0
eff = INJ.groupby(["M", "dbin"], observed=True).e2e.mean().unstack(0)
rl = {}
for lab, w in (("-16", {-16.0: 1}), ("-15.75 (AT2017gfo, interp)", {-16.0: .75, -15.0: .25}), ("-15", {-15.0: 1}), ("-14", {-14.0: 1})):
    e = sum(S.db.map(eff[m]).astype(float) * k for m, k in w.items())
    E = float((S.yr * S.mweg * e).sum())
    rl[lab] = dict(raw_mweg_yr=round(float((S.yr * S.mweg).sum()), 1), eff_mweg_yr=round(E, 1), R95_per_mweg_yr=round(3 / E, 3), R95_Gpc3_yr=float(f"{3 / E * 1.16e7:.3g}"))
out = dict(n_cutouts=int(len(S)), n_galaxies=int(S.name.nunique()), galaxy_years=round(float(S.yr.sum()), 1),
           n_triggers=int(len(TR)), survivors_v1=int(TR.survives_v1.sum()), survivors_v2=int(TR.survives_v2.sum()),
           new_check_kills_among_v1_survivors={k: int(TR[TR.survives_v1].fail.str.contains(k).sum()) for k in
               ["NEW_short_spike_fwhm_lt_3h", "NEW_within_1p5d_of_any_gap", "NEW_core_dipole", "NEW_other_galaxies_any_camera_0p5d"]},
           rate_limit_end_to_end=rl, injection_losses_after_trigger=lossv.head(15).to_dict())
json.dump(out, open(f"{ROOT}/aggregate_v3_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1)); print(tab.to_string()); print(tabd.to_string())
cols = ["name", "dist_mpc", "sector", "camera", "t_peak", "kind", "mf_tpl", "snr", "bc", "peak_T", "monopole_ratio", "n_half_1h", "edge_dist_02_d", "n_any_cam", "fail"]
print("V1 survivors in this run and why v2 removes them:"); print(TR[TR.survives_v1][cols].to_string())
print("V2 survivors:"); print(TR[TR.survives_v2][cols].to_string())
