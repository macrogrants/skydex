#!/usr/bin/env python
"""Step 12b: the short table steps that were typed inline on 2026-12-11/12 and are collected here so that they can be re-run
(saved as a script on 2026-12-12; the logic is unchanged).  In order:
  1. bycatch_dips.csv            loose-dip survivors (inverted sample) with membership and the periodic-list name, if any
  2. events_positions.csv        positions sent to the catalogue cross-match (dips that are not in the periodic lists; the flare candidate)
  3. candidates_final.csv        adds skydex_within_1arcsec and period_note; new_variable_candidates.csv
  4. bycatch_dips_final.csv      adds the pixel-level result of 07_vet.py and the Skydex column
  5. gaia_dr3_shortperiod_check.csv   Gaia DR3 variables with a catalogue period under 1 d, a Gaia amplitude of at least 0.1 mag and an
                                 unsaturated Roman counterpart (F146 > 17.6), against the Roman series (from known_limits.csv)
  6. var_SL_isolated.csv         two-date flux changes of unsaturated stars with no neighbour within 1 arcsec (not examined further)
Steps 3 and 4 need skydex_match_candidates_positions.txt and skydex_match_events_positions.txt (code/skydex/match.py --csv ...).
  12b_inline_tables.py [output directory, default work/m13/results]"""
import os, re, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK
R = os.path.join(WORK, "results") + "/"; O = (sys.argv[1].rstrip("/") + "/") if len(sys.argv) > 1 else R; VET = os.path.join(WORK, "vet") + "/"
# 1
d = pd.read_csv(R + "survivors_DL_inv.csv"); st = pd.read_parquet(R + "startable.parquet", columns=["det", "date", "sid", "gid", "pm_member", "r_arcmin", "k_Clement", "k_VSX", "k_GaiaDR3", "nn", "both_dates"])
d = d.merge(st, on=["det", "date", "sid"], how="left", suffixes=("", "_st")); pc = pd.read_csv(R + "periodic_catalogue.csv")
d["periodic_name"] = d.gid.map(dict(zip(pc.gid, pc.name))); d["depth_frac"] = d.peak_frac
c = ["det", "date", "sid", "gid", "ra", "dec", "mag", "r_arcmin", "S_neg", "depth_frac", "t0_h", "fwhm_h", "n_in", "pm_member", "periodic_name", "k_VSX", "k_GaiaDR3"]
d[c + ["dchi2"]].to_csv(O + "bycatch_dips.csv", index=False)
# 2
dips = pd.read_csv(O + "bycatch_dips.csv"); u = dips[dips.periodic_name.isna()].sort_values("S_neg", ascending=False).drop_duplicates("gid")
fl = pd.read_csv(R + "vetlist_flare.csv").iloc[0]               # the one flare-selection survivor (it has its own entry)
rows = [dict(name=f"M13-FLARE-{fl.det}-{int(fl.sid)}", ra=float(fl.ra), dec=float(fl.dec))] + [dict(name=f"M13-D{int(r.gid):06d}", ra=r.ra, dec=r.dec) for r in u.itertuples()]
pd.DataFrame(rows).to_csv(O + "events_positions.csv", index=False)
# 3
def sky(f):
    P = pd.read_csv(R + f + ".csv"); out = {}
    for l in open(R + f"skydex_match_{f}.txt").read().splitlines()[1:]:
        m = re.match(r"\s*(\d+)\s+([\d.]+)\s+(\S+)\s+(\S+)", l)
        if m and float(m.group(2)) <= 1.0: out.setdefault(P.name[int(m.group(1))], []).append(f"{m.group(3)} ({m.group(4)}, {m.group(2)}\")")
    return {k: "; ".join(v) for k, v in out.items()}
cf = pd.read_csv(R + "candidates_final.csv"); s = sky("candidates_positions"); cf["skydex_within_1arcsec"] = cf.name.map(s).fillna("")
cf["period_note"] = ""
cf.loc[cf.name.isin(["M13-R235681", "M13-R257646"]), "period_note"] = "one eclipse per date; the periodogram value is NOT a measured period"
cf.loc[cf.name == "M13-R390552", "period_note"] = "alternate eclipses differ (35.5+-0.7 % and 30.0+-0.6 %): orbital period = 2 x P_min = 198.74 min"
cf.loc[(cf.P_min > 600) & (cf.period_note == ""), "period_note"] = "period comparable to the 17 h window: poorly determined"
cf.to_csv(O + "candidates_final.csv", index=False)
cf[cf.status.str.startswith("not in") & (cf.vetting_level >= 2)].to_csv(O + "new_variable_candidates.csv", index=False)
# 4
se = sky("events_positions"); v = pd.read_csv(VET + "vet_summary_dips_all.csv")
dips["name"] = np.where(dips.periodic_name.notna(), dips.periodic_name, "M13-D" + dips.gid.astype(int).astype(str).str.zfill(6))
dips = dips.merge(v[["det", "date", "sid", "dF_diff_nJy", "e_dF_diff", "diff_offset_pix", "star_peakfrac", "V4_pixel_confirms", "V4b_on_star"]], on=["det", "date", "sid"], how="left")
dips["skydex_within_1arcsec"] = dips.name.map({**s, **se}).fillna("")
dips["pixel_level"] = np.where(dips.V4_pixel_confirms.isna(), np.where(dips.periodic_name.notna(), "see candidates_final.csv", "not checked at pixel level"),
                               np.where(dips.star_peakfrac > 0.6, "single-pixel source: detector artefact", np.where((dips.V4_pixel_confirms == True) & (dips.V4b_on_star == True), "confirmed on star", "not confirmed")))
dips.sort_values(["name", "date"]).to_csv(O + "bycatch_dips_final.csv", index=False)
# 5
o = pd.read_csv(R + "known_limits.csv"); k = pd.read_csv(R + "known_recovery.csv")
g = o[(o.src == "GaiaDR3") & (o.mag_f146 > 17.6) & (o.cat_amp_mag >= 0.1)]
a = g.groupby("name").agg(type=("type", "first"), period_d=("period_d", "first"), gaia_G=("cat_mag", "first"), gaia_amp_mag=("cat_amp_mag", "first"), n_dates=("date", "nunique"), mag_f146=("mag_f146", "mean"),
                          sep_max=("sep", "max"), rms_mmag_max=("rms_mmag", "max"), range_binned_mmag_max=("range_binned_mmag", "max"), ls_p1_max=("ls_p1", "max"),
                          semiamp_fcat_max=("semiamp_fcat_mmag", "max"), semiamp_2fcat_max=("semiamp_2fcat_mmag", "max")).reset_index()
a = a.merge(k[k.src == "GaiaDR3"][["name", "ra", "dec", "r_arcmin"]], on="name", how="left"); a["roman_variable"] = a.range_binned_mmag_max > 50; a["G_minus_F146"] = a.gaia_G - a.mag_f146
a.to_csv(O + "gaia_dr3_shortperiod_check.csv", index=False)
# 6
sl = pd.read_csv(R + "var_SL.csv", low_memory=False); q = sl[(sl.mag > 17.8) & (sl.nn > 1.0)].copy(); q["a"] = q.dm_corr.abs()
q.sort_values("a", ascending=False).to_csv(O + "var_SL_isolated.csv", index=False)
print("dips", len(dips), "| periodic-list stars", len(cf), "| Gaia check rows", len(a), "of which Roman-variable", int(a.roman_variable.sum()), "| two-date changes", len(sl), "isolated", len(q),
      "| dm_corr > 0:", int((sl.dm_corr > 0).sum()), " < 0:", int((sl.dm_corr < 0).sum()))
