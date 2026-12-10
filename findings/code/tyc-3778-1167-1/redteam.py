"""Phase 6, red team: try to break each surviving candidate with tests the first vetting did not run.

Every number goes to reports/phase-6/redteam.json under the test's key; figures go to
figures/phase-6/<id>_redteam_*.png; the differential light curve is saved beside the json.
Analysis constants below are red-team choices; config.yaml and the frozen pipeline are untouched.
Run with: make redteam

Tests, per candidate:
  colour        DASCH colour-corrects a star only if its catalog colour exists. A star with no
                APASS V (bright, saturated) has colour -88.99 and is never corrected, so plate-to-
                plate colour terms stay in its light curve. The first vetting's neighbours were
                matched in magnitude only (almost all colour-corrected), so they cannot see this.
                Here: the candidate's colour status, and how other colour-less red stars read on
                the dip plates.
  differential  The candidate's light curve against matched comparison stars: same colour status
                (colour-less), similar Gaia BP-RP and DASCH baseline, within COMP_RADIUS_DEG. On
                each plate the comparisons' median offset is subtracted. Dip depths, scatter (and
                the comparisons' own scatter for reference), every other run of deep points, and
                the deepest 45-day bins.
  plate_wide    Every star within PLATE_RADIUS_DEG, by colour bin and colour status: the residual
                against its own same-series median within +-LOCAL_YEARS, on the dip plates versus
                the other plates of the same months. A plate problem for red stars would show here.
  same_night    Points inside a dip that read at baseline, with the nearest deep points, the
                plate's flags and the scatter of every star's residual on that plate.
  flags_quality AFLAGS / BFLAGS bits, FWHM, ellipticity and plate-centre distance on the dip plates
                versus the other plates; a least-squares fit of the differential offset on image
                quality (non-dip ac plates) and its prediction for the dip plates; the dips with
                BAD_PLATE_QUALITY plates removed.
  hot_spots     Other pilot stars whose passing episodes overlap the dip windows: how many, against
                windows of the same length over the archive, and what kind of stars they are.
  aliases       Each surviving period's eclipses from 1885 to 1990, timing drawn uniformly within
                the hard bounds (each dip must fit inside an eclipse of length D_min..D_max). A draw
                is contradicted when any predicted eclipse other than the two dips has at least
                MIN_BASE points at baseline in its central 60% and no deep point at all. Two
                criteria and two photometries, to show how much the answer depends on them.
  timing        Do the draft preregistration's windows contain every eclipse time the plates
                allow? The draft's "hard" bounds come from the Phase 4 episodes and their brackets
                (the nearest clean points shallower than the dip depth). In 1934 the dimming starts
                about five days before that episode, at ~0.3 mag, so points that bracket the episode
                may be inside the eclipse. Three constraint sets are compared (see timing()).
  sed           Catalog colours (APASS B, Gaia G, BP-RP, 2MASS): is there room for a hot companion
                supplying the eclipsed ~40% of the B-band light? B - G and J - K against other pilot
                giants of the same BP-RP, and against a two-star model. GALEX coverage noted. The two
                colours pull in opposite directions, so the test is inconclusive by design of the
                data, not a rejection of either case.
  prior         SIMBAD identifiers and bibliography (TAP); the Gaia alerts index (a match-only
                check, no light curves); each result or error logged with its date.
Added after the two agent-run audits (audits/phase-6-agent-audit-*.md):
  class_null    A null that keeps each star's time structure. Every pilot star gets the same
                cleaner light curve: magnitude minus the star's own median on the same series in
                the same 4-year block, minus the median of that quantity over all stars on the
                plate. In 45-day bins (at least 4 points), E1 is the deepest bin, E2 the deepest
                at least 2 years from it, E3 the deepest at least 2 years from both. How many
                stars like the candidate (similar scatter, giants, colour-less) have E1 and E2 as
                deep as its own, and how many of those have no third event?
  narrow_field  GOAL.md's low-resolution test with per-series baselines: every narrow-field
                plate in the dip windows in three photometries (DASCH offset from the global
                baseline; the class-null light curve; the colour-less differential), each with
                a z-score against that series' own scatter, and the narrow-only episode rule.
                Also every narrow-field detection the cleaning rejected inside the windows,
                against the colour-less comparison stars on its exposure (reported only).
  geometry      Gaia DR3 catalog parameters (teff/ag/distance from GSP-Phot; no variability or
                non-single-star fields, which summarise sealed time series) give the giant's
                radius; for each alias, total mass and eccentricity, the shortest possible full
                eclipse for a dark occulter or a twin giant deep enough to remove the observed
                light, against the observed brackets.
  cutouts_v2    summary of reports/phase-6/cutout_photometry_v2.json (make cutout-photometry-v2): plate
                images measured on every plate chosen by date, against colour-matched comparisons.
  applause      summary of reports/phase-6/applause_check.json (make applause-check): the dips tested on
                the independent APPLAUSE plate archives (Potsdam, Hamburg, Bamberg), plates before 1989.85.
  process       the candidate's rank in the fetch order (nearest the region centre first), to
                show whether it was among the first 12,000 targets of the real-data rehearsal
                that shaped two Phase 5 rules (DECISIONS.md, 2026-10-08).
"""

import json
import math
from datetime import datetime, timezone

import duckdb
import httpx
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

from pipeline.config import ROOT, git_commit, load_config
from pipeline.dasch_api import DaschClient
from pipeline.detect import episodes_for_star
from pipeline.phase4 import load as load_ds
from pipeline.sealed import check_url, check_vizier

OUT = ROOT / "reports" / "phase-6"
FIG = ROOT / "figures" / "phase-6"
CUT = ROOT / "data" / "cutouts" / "phase-6"
DET = str(ROOT / "data" / "reduced" / "detections" / "*.parquet")
YEAR_D = 365.25
KEY = ["series", "plate_number", "mosaic_number", "solution_number"]

COMP_RADIUS_DEG = 10.0   # differential: comparison stars within this of the candidate ...
COMP_DCOLOUR = 0.35      # ... with Gaia BP-RP within this of the candidate's ...
COMP_DMAG = 1.0          # ... and DASCH baseline within this of the candidate's
COMP_MIN = 5             # comparison detections needed on a plate
PLATE_RADIUS_DEG = 15.0  # plate-wide test: stars within this
LOCAL_YEARS = 1.0        # plate-wide test: own same-series median within +-this, dip plates excluded
DEEP_DIFF = 0.3          # a differential point this far below is deep (dip runs, alias test)
BASE_DIFF = 0.15         # ... and within this of zero is at baseline (interior points)
CRITERIA = {"strict": {"base_max": 0.2, "deep_min": 0.3, "min_base": 2},
            "lenient": {"base_max": 0.15, "deep_min": 0.25, "min_base": 3}}
CORE = 0.3               # alias test: baseline points count only within +-CORE*D of mid-eclipse
CRITERIA["single point"] = {"base_max": 0.2, "deep_min": 0.3, "min_base": 1}
BIN_DAYS = 45            # class null: bin length
MIN_BIN_POINTS = 4       # ... points per bin
MIN_BINS = 50            # ... bins per star to enter the population
SEP_YEARS = 2.0          # ... E2 at least this far from E1 (and E3 from both)
MAD_MATCH = 0.03         # ... peers: scatter within this of the candidate's
N_DRAWS = 20000
SEED = 20261008
COLOUR_BINS = [-1, 1.0, 1.3, 1.5, 1.7, 2.0, 2.5, 9]
COLOUR_LABELS = ["<1.0", "1.0-1.3", "1.3-1.5", "1.5-1.7", "1.7-2.0", "2.0-2.5", ">2.5"]


def mad_sigma(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else float("nan")


def ang_dist(ra, dec, ra0, dec0):
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(dec) * np.sin(dec0) + np.cos(dec) * np.cos(dec0) * np.cos(ra - ra0)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def bits(v, b0):
    """Bit b0 (0-based) of an integer flag column, NaN read as 0."""
    return (np.nan_to_num(np.asarray(v, float)).astype(np.int64) >> b0) & 1


def runs(y, d, thr, min_len):
    out, i = [], 0
    while i < len(d):
        if d[i] >= thr:
            j = i
            while j + 1 < len(d) and d[j + 1] >= thr:
                j += 1
            if j - i + 1 >= min_len:
                out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def star_table(cfg, t0):
    t = pd.read_parquet(ROOT / "data" / "targets" / "targets.parquet")
    st = pd.read_parquet(ROOT / "data" / "reduced" / "stars.parquet",
                         columns=["gsc_bin_index", "ref_number", "baseline_mag", "mad_sigma", "n_clean"])
    t = t.merge(st, on=["gsc_bin_index", "ref_number"])
    t["dist_deg"] = ang_dist(t.ra_deg, t.dec_deg, t0.ra_deg, t0.dec_deg)
    t["is_cand"] = (t.gsc_bin_index == t0.gsc_bin_index) & (t.ref_number == t0.ref_number)
    t["colourless"] = t.color < -50
    return t


def colour_and_differential(con, cfg, t, t0, eps):
    """Tests 'colour' and 'differential'."""
    raw = pd.read_parquet(ROOT / "data" / "dasch" / "lc" / "apass" / f"{int(t0.ref_number) % 100:02d}"
                          / f"{int(t0.gsc_bin_index)}_{int(t0.ref_number)}.parquet")
    rawd = raw[raw.magcal_magdep.notna()]
    rng = np.random.default_rng(SEED)
    status = {}
    for label, sel in (("colour-corrected stars", ~t.colourless & ~t.is_cand), ("colour-less stars", t.colourless & ~t.is_cand)):
        pick = t[sel & t.baseline_mag.between(t0.baseline_mag - 0.5, t0.baseline_mag + 0.5)]
        pick = pick.iloc[rng.permutation(len(pick))[:20]]
        fr = []
        for _, r in pick.iterrows():
            x = pd.read_parquet(ROOT / "data" / "dasch" / "lc" / "apass" / f"{int(r.ref_number) % 100:02d}"
                                / f"{int(r.gsc_bin_index)}_{int(r.ref_number)}.parquet", columns=["magcal_magdep", "bflags"])
            x = x[x.magcal_magdep.notna()]
            fr.append(float(bits(x.bflags, 21).mean()))
        status[label] = {"n_stars": len(fr), "median_fraction_colour_corrected": float(np.median(fr))}
    comp = t[~t.is_cand & t.colourless & ((t.gaia_bp_rp - t0.gaia_bp_rp).abs() <= COMP_DCOLOUR)
             & ((t.baseline_mag - t0.baseline_mag).abs() <= COMP_DMAG) & (t.dist_deg <= COMP_RADIUS_DEG)]
    con.register("comp", comp[["gsc_bin_index", "ref_number", "baseline_mag"]])
    x = con.execute(f"""select d.gsc_bin_index, d.ref_number, d.series, d.plate_number, d.mosaic_number,
        d.solution_number, d.mag - comp.baseline_mag as off from read_parquet('{DET}') d join comp
        using (gsc_bin_index, ref_number)""").df()
    me = con.execute(f"""select series, plate_number, mosaic_number, solution_number, date_jd, year, kind, mag
        from read_parquet('{DET}') where gsc_bin_index = {int(t0.gsc_bin_index)}
        and ref_number = {int(t0.ref_number)}""").df()
    me["off"] = me.mag - t0.baseline_mag
    zp = x.groupby(KEY).off.agg(zp="median", n_comp="count").reset_index()
    lc = me.merge(zp, on=KEY, how="left")
    lc["diff"] = lc.off - lc.zp
    lc = lc[lc.n_comp >= COMP_MIN].sort_values("date_jd", kind="stable").reset_index(drop=True)
    for c in ("series", "kind"):
        lc[c] = lc[c].astype(str)
    # each comparison star's own scatter against the comparison median on its plates
    xx = x.merge(zp, on=KEY)
    comp_sig = xx[xx.n_comp >= COMP_MIN].assign(d=lambda v: v.off - v.zp).groupby(
        ["gsc_bin_index", "ref_number"]).d.apply(mad_sigma)
    # colour-less red stars on the dip plates (any distance up to COMP_RADIUS_DEG)
    dip_mask = np.zeros(len(lc), bool)
    for e in eps:
        dip_mask |= ((lc.year >= e["start_year"] - 0.06) & (lc.year <= e["end_year"] + 0.01)).to_numpy()
    red = t[~t.is_cand & t.colourless & (t.gaia_bp_rp > 1.3) & (t.dist_deg <= COMP_RADIUS_DEG)]
    con.register("red", red[["gsc_bin_index", "ref_number", "baseline_mag", "gaia_bp_rp"]])
    dp = lc[dip_mask & (lc["diff"] >= DEEP_DIFF)][KEY].drop_duplicates()
    con.register("dp", dp)
    r = con.execute(f"""select d.series, d.plate_number, d.mag - red.baseline_mag as off, red.gaia_bp_rp
        from read_parquet('{DET}') d join red using (gsc_bin_index, ref_number) join dp
        using (series, plate_number, mosaic_number, solution_number)""").df()
    red_on_dip = {f"{s}{int(p)}": {"n": int(len(g)), "median_offset": float(g.off.median()),
                                   "offset_at_candidate_colour": float(np.polyval(np.polyfit(g.gaia_bp_rp, g.off, 1),
                                                                                  t0.gaia_bp_rp)) if len(g) > 10 else None}
                  for (s, p), g in r.groupby(["series", "plate_number"])}
    colour = {
        "candidate_catalog_colour": float(t0.color),
        "candidate_fraction_colour_corrected": float(bits(rawd.bflags, 21).mean()),
        "others_fraction_colour_corrected": status,
        "colourless_targets": int(t.colourless.sum()),
        "colourless_red_on_dip_plates": red_on_dip,
        "note": "BFLAGS bit 22 = COLOR_CORRECTION_APPLIED. Offsets are DASCH magnitude minus the star's baseline.",
    }
    y, d = lc.year.to_numpy(), lc["diff"].to_numpy()
    rr = {}
    for thr in (DEEP_DIFF, cfg["detection"]["dip_depth_mag"]):
        rr[f">={thr}"] = [{"start_year": float(y[i]), "end_year": float(y[j]), "n": int(j - i + 1),
                           "median_diff": float(np.median(d[i:j + 1])),
                           "plates": [f"{s}{int(p)}" for s, p in zip(lc.series[i:j + 1], lc.plate_number[i:j + 1])]}
                          for i, j in runs(y, d, thr, 2)]
    lc["bin45"] = np.floor(lc.year * YEAR_D / 45).astype(int)
    b = lc.groupby("bin45").agg(year=("year", "mean"), n=("diff", "size"), med=("diff", "median"))
    b = b[b.n >= 4].sort_values("med", ascending=False)
    dip_rows = lc[dip_mask].copy()
    differential = {
        "comparison_selection": {"colour_status": "colour-less (catalog colour missing), like the candidate",
                                 "radius_deg": COMP_RADIUS_DEG, "bp_rp_within": COMP_DCOLOUR, "baseline_within_mag": COMP_DMAG,
                                 "min_per_plate": COMP_MIN, "n_stars": int(len(comp)),
                                 "bp_rp_range": [float(comp.gaia_bp_rp.min()), float(comp.gaia_bp_rp.max())],
                                 "bp_rp_median": float(comp.gaia_bp_rp.median())},
        "n_points": int(len(lc)), "n_candidate_clean": int(len(me)),
        "raw_offset_mad_sigma": mad_sigma(lc.off), "differential_mad_sigma": mad_sigma(lc["diff"]),
        "comparison_stars_differential_mad_sigma": {"median": float(comp_sig.median()),
                                                    "p90": float(comp_sig.quantile(0.9)),
                                                    "candidate_percentile": float((comp_sig < mad_sigma(lc["diff"])).mean() * 100)},
        "dip_window_points": dip_rows[["year", "series", "plate_number", "off", "zp", "n_comp", "diff"]].round(4).to_dict("records"),
        "dip_depth_median": {f"{e['start_year']:.3f}-{e['end_year']:.3f}": float(lc[(lc.year >= e["start_year"] - 1e-6)
                                                                                       & (lc.year <= e["end_year"] + 1e-6)]["diff"].median())
                             for e in eps},
        "runs_of_2_or_more": rr,
        "deepest_45d_bins": b.head(6).round(4).reset_index(drop=True).to_dict("records"),
        "n_45d_bins": int(len(b)), "bin_median_mad_sigma": mad_sigma(b.med),
        "saved": "reports/phase-6/redteam_differential_<id>.parquet",
    }
    return colour, differential, lc, dip_mask


def plate_wide(con, t, t0, eps, lc):
    """Test 'plate_wide': residuals of every nearby star on the dip plates vs the other plates."""
    near = t[~t.is_cand & (t.dist_deg <= PLATE_RADIUS_DEG)]
    con.register("near", near[["gsc_bin_index", "ref_number", "color", "gaia_bp_rp"]])
    out, plate_scatter = {}, {}
    for e in eps:
        lo, hi = e["start_year"] - 0.25, e["end_year"] + 0.25
        dip = lc[(lc.year >= e["start_year"] - 0.06) & (lc.year <= e["end_year"] + 0.01)
                 & (lc["diff"] >= DEEP_DIFF)][KEY].drop_duplicates()
        dip_ids = set(zip(dip.series, dip.plate_number, dip.mosaic_number, dip.solution_number))
        x = con.execute(f"""select d.gsc_bin_index, d.ref_number, d.series, d.plate_number, d.mosaic_number,
            d.solution_number, d.year, d.mag, near.color, near.gaia_bp_rp from read_parquet('{DET}') d join near
            using (gsc_bin_index, ref_number) where d.year between {lo - LOCAL_YEARS} and {hi + LOCAL_YEARS}""").df()
        x["series"] = x.series.astype(str)
        x["on_dip"] = [k in dip_ids for k in zip(x.series, x.plate_number, x.mosaic_number, x.solution_number)]
        lb = x[~x.on_dip].groupby(["gsc_bin_index", "ref_number", "series"]).mag.median().rename("lb")
        x = x.join(lb, on=["gsc_bin_index", "ref_number", "series"])
        x["res"] = x.mag - x.lb
        w = x[(x.year >= lo) & (x.year <= hi)].copy()
        w["cbin"] = pd.cut(w.gaia_bp_rp, COLOUR_BINS, labels=COLOUR_LABELS)
        w["status"] = np.where(w.color < -50, "colour-less", "colour-corrected")
        rows = []
        for (stt, cb, od), g in w.groupby(["status", "cbin", "on_dip"], observed=True):
            rows.append({"status": stt, "bp_rp": str(cb), "on_dip_plates": bool(od), "n": int(len(g)),
                         "median_residual": float(g.res.median()), "frac_deep": float((g.res >= 0.4).mean())})
        # the candidate on the same footing: its own same-series median within +-LOCAL_YEARS
        me = lc[(lc.year >= lo - LOCAL_YEARS) & (lc.year <= hi + LOCAL_YEARS)].copy()
        me["on_dip"] = [k in dip_ids for k in zip(me.series, me.plate_number, me.mosaic_number, me.solution_number)]
        mlb = me[~me.on_dip].groupby("series").off.median()
        me["res"] = me.off - me.series.map(mlb)
        cand = []
        for _, r in me[me.on_dip].iterrows():
            p = w[(w.series == r.series) & (w.plate_number == r.plate_number) & (w.mosaic_number == r.mosaic_number)
                  & (w.solution_number == r.solution_number)].res
            sc = mad_sigma(p)
            cand.append({"plate": f"{r.series}{int(r.plate_number)}", "year": float(r.year), "residual": float(r.res),
                         "plate_residual_median": float(p.median()), "plate_residual_sigma": sc,
                         "z": float((r.res - p.median()) / sc) if sc > 0 else None, "n_stars": int(len(p))})
        for (s, p, m, so), g in w.groupby(["series", "plate_number", "mosaic_number", "solution_number"]):
            plate_scatter[f"{s}{int(p)}_{int(m)}_{int(so)}"] = {"n_stars": int(len(g)), "residual_sigma": mad_sigma(g.res)}
        out[f"{e['start_year']:.3f}-{e['end_year']:.3f}"] = {"months": [lo, hi], "n_dip_plates": len(dip_ids),
                                                             "by_colour": rows, "candidate_on_dip_plates": cand}
    sig = np.array([v["residual_sigma"] for v in plate_scatter.values() if v["n_stars"] >= 200])
    return {"radius_deg": PLATE_RADIUS_DEG, "local_years": LOCAL_YEARS, "events": out,
            "plate_residual_sigma_median": float(np.median(sig)) if len(sig) else None}, plate_scatter


def same_night(lc, eps, plate_scatter, raw):
    """Test 'same_night': points inside a dip that read at baseline."""
    out = []
    for e in eps:
        deep = lc[(lc.year >= e["start_year"] - 0.06) & (lc.year <= e["end_year"] + 0.01) & (lc["diff"] >= DEEP_DIFF)]
        if deep.empty:
            continue
        a, b = deep.year.min(), deep.year.max()
        inner = lc[(lc.year > a) & (lc.year < b) & (lc["diff"] < BASE_DIFF)]
        for _, r in inner.iterrows():
            nb = deep.iloc[np.argsort(np.abs(deep.date_jd.to_numpy() - r.date_jd))[:3]]
            rw = raw[(raw.series.astype(str) == r.series) & (raw.plate_number == r.plate_number)
                     & (raw.mosaic_number == r.mosaic_number) & (raw.solution_number == r.solution_number)]
            af = int(np.nan_to_num(rw.aflags.iloc[0])) if len(rw) else 0
            ps = plate_scatter.get(f"{r.series}{int(r.plate_number)}_{int(r.mosaic_number)}_{int(r.solution_number)}", {})
            out.append({"plate": f"{r.series}{int(r.plate_number)}", "year": float(r.year), "diff": float(r["diff"]),
                        "aflags_bits_1based": [k + 1 for k in range(32) if af >> k & 1],
                        "plate_residual_sigma": ps.get("residual_sigma"), "plate_n_stars": ps.get("n_stars"),
                        "nearest_deep": [{"plate": f"{s}{int(p)}", "hours_apart": float(abs(jd - r.date_jd) * 24),
                                          "diff": float(dd)} for s, p, jd, dd in
                                         zip(nb.series, nb.plate_number, nb.date_jd, nb["diff"])]})
    return out


def flags_quality(lc, raw, eps, cfg):
    raw = raw[raw.magcal_magdep.notna()].copy()
    raw["series"] = raw.series.astype(str)
    j = lc.merge(raw[KEY + ["magcal_magdep", "fwhm_pix", "ellipticity", "plate_center_dist_deg", "aflags", "bflags"]],
                 on=KEY, how="left")
    j = j[(j.magcal_magdep - j.mag).abs() < 2e-3].drop_duplicates(subset=KEY).copy()
    j["bad_plate"] = bits(j.aflags, 7)
    j["suspected_defect"] = bits(j.aflags, 25)
    j["sextractor_blend"] = bits(j.aflags, 26)
    j["bflag_blend"] = bits(j.bflags, 1)
    j["bflag_neighbors"] = bits(j.bflags, 0)
    dip = np.zeros(len(j), bool)
    for e in eps:
        dip |= ((j.year >= e["start_year"] - 0.06) & (j.year <= e["end_year"] + 0.01) & (j["diff"] >= DEEP_DIFF)).to_numpy()
    cols = ["fwhm_pix", "ellipticity", "plate_center_dist_deg", "bad_plate", "suspected_defect", "sextractor_blend",
            "bflag_blend", "bflag_neighbors"]
    means = {"dip_points": {c: float(j[dip][c].mean()) for c in cols}, "other_points": {c: float(j[~dip][c].mean()) for c in cols},
             "n_dip_points": int(dip.sum()), "n_other_points": int((~dip).sum())}
    F = ["fwhm_pix", "ellipticity", "plate_center_dist_deg", "bad_plate", "bflag_blend"]
    tr = j[(j.series == "ac") & ~dip].dropna(subset=F)
    A = np.column_stack([np.ones(len(tr))] + [tr[f].astype(float) for f in F])
    coef, *_ = np.linalg.lstsq(A, tr["diff"].to_numpy(), rcond=None)
    res = tr["diff"].to_numpy() - A @ coef
    te = j[(j.series == "ac") & dip].dropna(subset=F)
    pred = np.column_stack([np.ones(len(te))] + [te[f].astype(float) for f in F]) @ coef
    # the dips without BAD_PLATE_QUALITY plates, raw offsets and differential, pipeline's depth rule
    k = j[j.bad_plate == 0].sort_values("date_jd", kind="stable")
    keep = {}
    for col in ("off", "diff"):
        rr = runs(k.year.to_numpy(), k[col].to_numpy(), cfg["detection"]["dip_depth_mag"], cfg["detection"]["dip_min_plates"])
        keep[col] = [{"start_year": float(k.year.iloc[a]), "end_year": float(k.year.iloc[b]), "n": int(b - a + 1)} for a, b in rr]
    # Tang (2012) blend and saturation checks: does the star read brighter on deeper plates or
    # when its position is offset? Both use the differential light curve outside the dips.
    jr = j.merge(raw[raw.magcal_magdep.notna()].assign(series=lambda r: r.series.astype(str))[
        KEY + ["limiting_mag_local", "ra_deg", "dec_deg"]], on=KEY, how="left").drop_duplicates(subset=KEY)
    jr["sep_arcsec"] = ang_dist(jr.ra_deg, jr.dec_deg, float(raw.ra_deg.median()), float(raw.dec_deg.median())) * 3600
    jr["psf_saturated"] = bits(jr.bflags, 10)
    o = jr[~np.isin(jr.index, np.nonzero(dip)[0])].dropna(subset=["limiting_mag_local", "sep_arcsec"])
    o = o[(o.series == "ac")]
    tang = {"ac_points_outside_dips": int(len(o)),
            "slope_diff_vs_limiting_mag": float(np.polyfit(o.limiting_mag_local, o["diff"], 1)[0]),
            "slope_diff_vs_position_offset_per_arcsec": float(np.polyfit(o.sep_arcsec, o["diff"], 1)[0]),
            "dip_plates_limiting_mag_median": float(jr[dip].limiting_mag_local.median()),
            "other_ac_limiting_mag_median": float(o.limiting_mag_local.median()),
            "predicted_diff_at_dip_limits": float(np.polyval(np.polyfit(o.limiting_mag_local, o["diff"], 1),
                                                             jr[dip].limiting_mag_local.median())),
            "psf_saturated_fraction_dip": float(jr[dip].psf_saturated.mean()),
            "psf_saturated_fraction_other": float(jr[~np.isin(jr.index, np.nonzero(dip)[0])].psf_saturated.mean())}
    return {"means": means, "tang2012_blend_saturation": tang,
            "quality_fit_ac": {"predictors": F, "coefficients": dict(zip(["const"] + F, map(float, coef))),
                               "r2": float(1 - res.var() / tr["diff"].var()), "n_fit": int(len(tr)),
                               "dip_points": [{"plate": f"ac{int(p)}", "year": float(yy), "observed_diff": float(o),
                                               "predicted_from_quality": float(q)}
                                              for p, yy, o, q in zip(te.plate_number, te.year, te["diff"], pred)]},
            "runs_without_bad_plate_quality": keep}


def join_raw(lc, raw):
    """The candidate's clean points with their raw DASCH columns (one row per exposure)."""
    r = raw[raw.magcal_magdep.notna()].copy()
    r["series"] = r.series.astype(str)
    j = lc.merge(r[KEY + ["magcal_magdep", "aflags"]], on=KEY, how="left")
    return j[(j.magcal_magdep - j.mag).abs() < 2e-3].drop_duplicates(subset=KEY).sort_values("date_jd", kind="stable")


def timing(lc, raw, eps, pred, cfg, t0):
    """Test 'timing' (see the module docstring). Constraint sets, each a core (first..last
    time that must be inside the eclipse) and a bracket (nearest times that must be outside)
    for both dips:
      pipeline               the Phase 4 episodes and brackets, as prereg.py used them;
      differential           bracket = the nearest differential points at baseline (|diff| <
                             BASE_DIFF) not on a BAD_PLATE_QUALITY plate; core = the first and
                             last differential points at least the dip depth inside it;
      differential+rejected  as above, the core also covering detections DASCH's cleaning
                             rejected (AFLAGS or position) that are at least the dip depth.
    For each eclipse length D between the longest core and the shortest bracket, the two
    mid-eclipse times range over a rectangle; every later eclipse is a linear combination of
    them, so its extremes lie at the rectangle's corners. The union over D is compared with
    each draft window."""
    from pipeline.reduce import jd_to_year
    depth = cfg["detection"]["dip_depth_mag"]
    j = join_raw(lc, raw)
    good = bits(j.aflags, 7) == 0
    rr = raw[raw.magcal_magdep.notna()].copy()
    rr["year"] = jd_to_year(rr.date_jd.to_numpy())
    rr["off"] = rr.magcal_magdep - t0.baseline_mag
    clean_ids = set(zip(j.series, j.plate_number, j.mosaic_number, j.solution_number))
    rej = rr[[k not in clean_ids for k in zip(rr.series.astype(str), rr.plate_number, rr.mosaic_number, rr.solution_number)]]
    sets = {"pipeline": [], "differential": [], "differential+rejected": []}
    for e in eps:
        sets["pipeline"].append({"core": [e["start_year"], e["end_year"]], "bracket": [e["bound_before"], e["bound_after"]]})
        y, d = j.year.to_numpy(), j["diff"].to_numpy()
        base = (np.abs(d) < BASE_DIFF) & good
        lo = y[base & (y < e["start_year"])].max()
        hi = y[base & (y > e["end_year"])].min()
        inside = (y > lo) & (y < hi) & (d >= depth)
        core = [float(y[inside].min()), float(y[inside].max())]
        sets["differential"].append({"core": core, "bracket": [float(lo), float(hi)]})
        rin = rej[(rej.year > lo) & (rej.year < hi) & (rej.off >= depth)]
        core_r = [float(min(core[0], rin.year.min())) if len(rin) else core[0],
                  float(max(core[1], rin.year.max())) if len(rin) else core[1]]
        sets["differential+rejected"].append({"core": core_r, "bracket": [float(lo), float(hi)],
                                              "rejected_deep_points": [{"plate": f"{s_}{int(p_)}", "year": float(yy), "off": float(o)}
                                                                       for s_, p_, yy, o in zip(rin.series, rin.plate_number, rin.year, rin.off)]})
    gap = eps[1]["center_year"] - eps[0]["center_year"]
    out = {"sets": sets, "windows": []}
    for name, (s1, s2) in ((k, v) for k, v in sets.items()):
        D_lo = max(s1["core"][1] - s1["core"][0], s2["core"][1] - s2["core"][0])
        D_hi = min(s1["bracket"][1] - s1["bracket"][0], s2["bracket"][1] - s2["bracket"][0])
        out["sets"][name] = {"dips": [s1, s2], "D_range_d": [D_lo * YEAR_D, D_hi * YEAR_D], "feasible": D_hi >= D_lo}
    for w in pred["windows"]:
        P0 = w["hypothesis_period_yr"]
        n = int(round(gap / P0))
        m = w["cycle"]
        row = {"hypothesis_period_yr": P0, "cycle": m, "era": w["era"], "draft": [w["start_year"], w["end_year"]]}
        for name, st in out["sets"].items():
            if not st["feasible"]:
                row[name] = None
                continue
            (a1, b1), (l1, u1) = st["dips"][0]["core"], st["dips"][0]["bracket"]
            (a2, b2), (l2, u2) = st["dips"][1]["core"], st["dips"][1]["bracket"]
            lo_all, hi_all = np.inf, -np.inf
            for D in np.linspace(st["D_range_d"][0] / YEAR_D, st["D_range_d"][1] / YEAR_D, 201):
                c1 = (max(b1 - D / 2, l1 + D / 2), min(a1 + D / 2, u1 - D / 2))
                c2 = (max(b2 - D / 2, l2 + D / 2), min(a2 + D / 2, u2 - D / 2))
                if c1[0] > c1[1] or c2[0] > c2[1]:
                    continue
                corners = [x1 * (1 - m / n) + x2 * (m / n) for x1 in c1 for x2 in c2]
                lo_all, hi_all = min(lo_all, min(corners) - D / 2), max(hi_all, max(corners) + D / 2)
            row[name] = {"allowed": [float(lo_all), float(hi_all)],
                         "inside_draft": bool(lo_all >= w["start_year"] - 1e-9 and hi_all <= w["end_year"] + 1e-9),
                         "outside_by_d": [float(max(0.0, w["start_year"] - lo_all) * YEAR_D),
                                          float(max(0.0, hi_all - w["end_year"]) * YEAR_D)]}
        out["windows"].append(row)
    for name in sets:
        rows = [r[name] for r in out["windows"] if r[name] is not None]
        out[f"{name}_all_inside_draft"] = bool(rows) and all(r["inside_draft"] for r in rows)
        out[f"{name}_worst_outside_d"] = max((max(r["outside_by_d"]) for r in rows), default=None)
    return out


def clean_lc_all(con):
    """The class-null light curve for every star (see the module docstring), as a DuckDB table."""
    con.execute(f"""create or replace temp table cn_d as select gsc_bin_index g, ref_number r, series s, plate_number p,
        mosaic_number mo, solution_number so, year y, mag, kind, cast(floor((year - 1880) / 4) as int) blk,
        cast(floor(year * {YEAR_D} / {BIN_DAYS}) as int) b from read_parquet('{DET}')""")
    con.execute("""create or replace temp table cn_ref as select g, r, s, blk, median(mag) as rmed, count(*) as nref
        from cn_d group by all""")
    con.execute("""create or replace temp table cn_res as select cn_d.*, cn_d.mag - cn_ref.rmed as res from cn_d
        join cn_ref using (g, r, s, blk) where cn_ref.nref >= 5""")
    con.execute("""create or replace temp table cn_zp as select s, p, mo, so, median(res) as zp, count(*) as nzp
        from cn_res group by all""")
    con.execute("""create or replace temp table cn_m as select cn_res.*, cn_res.res - cn_zp.zp as m from cn_res
        join cn_zp using (s, p, mo, so) where cn_zp.nzp >= 20""")


def class_null(con, t, t0):
    clean_lc_all(con)
    mad = con.execute("""with a as (select g, r, median(m) med from cn_m group by all)
        select cn_m.g, cn_m.r, 1.4826 * median(abs(cn_m.m - a.med)) as mad from cn_m join a using (g, r) group by all""").df()
    bins = con.execute(f"""select g, r, b, count(*) n, median(m) med, avg(y) y from cn_m group by all
        having count(*) >= {MIN_BIN_POINTS}""").df()
    bins = bins.sort_values(["g", "r", "med"], ascending=[True, True, False])
    first = bins.groupby(["g", "r"]).head(1)[["g", "r", "med", "y"]].rename(columns={"med": "E1", "y": "y1"})
    b = bins.merge(first, on=["g", "r"])
    sec = b[(b.y - b.y1).abs() >= SEP_YEARS].groupby(["g", "r"]).head(1)[["g", "r", "med", "y"]].rename(
        columns={"med": "E2", "y": "y2"})
    b = b.merge(sec, on=["g", "r"], how="left")
    third = b[((b.y - b.y1).abs() >= SEP_YEARS) & ((b.y - b.y2).abs() >= SEP_YEARS)].groupby(["g", "r"]).head(1)[
        ["g", "r", "med"]].rename(columns={"med": "E3"})
    nb = bins.groupby(["g", "r"]).size().rename("n_bins").reset_index()
    S = (first.merge(sec, on=["g", "r"], how="left").merge(third, on=["g", "r"], how="left").merge(nb, on=["g", "r"])
         .merge(mad, on=["g", "r"]))
    tt = t.rename(columns={"gsc_bin_index": "g", "ref_number": "r"})
    S = S.merge(tt[["g", "r", "ref_text", "colourless", "gaia_bp_rp", "abs_g", "likely_giant", "is_cand"]], on=["g", "r"])
    c = S[S.is_cand].iloc[0]
    P = S[(S.n_bins >= MIN_BINS) & ~S.is_cand]
    groups = {"all stars": P, "likely giants": P[P.likely_giant], "colour-less": P[P.colourless],
              "colour-less, BP-RP 1.2-1.9": P[P.colourless & P.gaia_bp_rp.between(1.2, 1.9)],
              f"scatter within {MAD_MATCH} of the candidate's": P[(P["mad"] - c["mad"]).abs() <= MAD_MATCH],
              f"likely giants, scatter within {MAD_MATCH}": P[P.likely_giant & ((P["mad"] - c["mad"]).abs() <= MAD_MATCH)]}
    out = {"candidate": {k: float(c[k]) for k in ("E1", "y1", "E2", "y2", "E3", "mad", "n_bins")}, "groups": {}}
    for name, g in groups.items():
        both = (g.E1 >= c.E1) & (g.E2 >= c.E2)
        out["groups"][name] = {"n": int(len(g)), "candidate_scatter_percentile": float((g["mad"] < c["mad"]).mean() * 100),
                               "both_events_as_deep": int(both.sum()),
                               "both_and_no_third_event": int((both & ~(g.E3 > c.E3 + 0.05)).sum())}
    ep = pd.read_parquet(ROOT / "data" / "episodes.parquet").rename(columns={"gsc_bin_index": "g", "ref_number": "r"})
    npass = ep[ep.passed].groupby(["g", "r"]).size().rename("passing_episodes").reset_index()
    lab = pd.read_parquet(ROOT / "data" / "candidates.parquet").rename(columns={"gsc_bin_index": "g", "ref_number": "r"})[
        ["g", "r", "label"]]
    x = P[(P.E1 >= c.E1) & (P.E2 >= c.E2)].merge(npass, on=["g", "r"], how="left").merge(lab, on=["g", "r"], how="left")
    x["third_event"] = x.E3 > c.E3 + 0.05
    out["stars_with_both_events_as_deep"] = [
        {"ref_text": r.ref_text, "E1": float(r.E1), "y1": float(r.y1), "E2": float(r.E2), "y2": float(r.y2),
         "E3": float(r.E3) if pd.notna(r.E3) else None, "third_event": bool(r.third_event), "scatter": float(r.mad),
         "bp_rp": float(r.gaia_bp_rp), "abs_g": float(r.abs_g) if pd.notna(r.abs_g) else None,
         "pipeline_passing_episodes": int(r.passing_episodes) if pd.notna(r.passing_episodes) else 0,
         "phase5_label": r.label if isinstance(r.label, str) else None} for r in x.sort_values("mad").itertuples()]
    out["method"] = (f"{BIN_DAYS}-day bins with >= {MIN_BIN_POINTS} points; stars with >= {MIN_BINS} bins; E2 >= "
                     f"{SEP_YEARS} yr from E1; 'no third event' = E3 at most 0.05 above the candidate's E3")
    return out, S


def narrow_field(con, lc, eps, t0, cfg):
    me = con.execute(f"""select s as series, p as plate_number, mo as mosaic_number, so as solution_number, y as year, kind, m
        from cn_m where g = {int(t0.gsc_bin_index)} and r = {int(t0.ref_number)}""").df()
    j = lc.merge(me[KEY + ["m"]], on=KEY, how="left")
    out = {"windows": []}
    for e in eps:
        lo, hi = e["start_year"] - 0.12, e["end_year"] + 0.12
        w = j[(j.year >= lo) & (j.year <= hi) & (j.kind == "narrow")]
        rows = []
        for r in w.itertuples():
            ser = j[(j.series == r.series) & ~((j.year >= lo) & (j.year <= hi))]
            sc_m, sc_d = mad_sigma(ser.m), mad_sigma(ser["diff"])
            rows.append({"plate": f"{r.series}{int(r.plate_number)}", "year": float(r.year),
                         "dasch_offset_global_baseline": float(r.off),
                         "own_series_plate_corrected": None if pd.isna(r.m) else float(r.m),
                         "z_own_series": None if pd.isna(r.m) or not sc_m else float(r.m / sc_m),
                         "colourless_differential": float(getattr(r, "diff")),
                         "z_differential": float((getattr(r, "diff") - np.median(ser["diff"])) / sc_d) if sc_d else None,
                         "series_points_outside": int(len(ser))})
        out["windows"].append({"window": [lo, hi], "narrow_plates": rows})
    # GOAL.md's rule on narrow plates only, with each series' own level (class-null light curve)
    k = j[(j.kind == "narrow")].sort_values("date_jd", kind="stable")
    rr = runs(k.year.to_numpy(), k.m.fillna(-9).to_numpy(), cfg["detection"]["dip_depth_mag"], cfg["detection"]["dip_min_plates"])
    out["narrow_only_runs_own_series"] = [{"start_year": float(k.year.iloc[a]), "end_year": float(k.year.iloc[b]),
                                          "n": int(b - a + 1)} for a, b in rr]
    out["note"] = ("A narrow-only episode needs >= dip_min_plates consecutive narrow-field points >= dip_depth_mag "
                   "below the star's own level on that series (GOAL.md: 'the dip must still appear with narrow-field "
                   "plates only').")
    return out


def rejected_narrow(raw, t, t0, eps, lc):
    """Narrow-field detections inside the event windows that the cleaning rejected (AFLAGS or
    position), each against the colour-less comparison stars on the same exposure, read from their
    raw light curves. These carry DASCH's warnings, so they are reported, not used in any test."""
    from pipeline.reduce import SERIES_KIND, jd_to_year
    clean = set(zip(lc.series, lc.plate_number, lc.mosaic_number, lc.solution_number))
    r = raw[raw.magcal_magdep.notna()].copy()
    r["series"] = r.series.astype(str)
    r["year"] = jd_to_year(r.date_jd.to_numpy())
    r["kind"] = r.series.map(SERIES_KIND)
    inwin = np.zeros(len(r), bool)
    for e in eps:
        inwin |= ((r.year >= e["start_year"] - 0.12) & (r.year <= e["end_year"] + 0.12)).to_numpy()
    rej = r[inwin & (r.kind == "narrow").to_numpy()
            & ~np.array([k in clean for k in zip(r.series, r.plate_number, r.mosaic_number, r.solution_number)])]
    if rej.empty:
        return []
    comp = t[~t.is_cand & t.colourless & ((t.gaia_bp_rp - t0.gaia_bp_rp).abs() <= COMP_DCOLOUR)
             & ((t.baseline_mag - t0.baseline_mag).abs() <= COMP_DMAG) & (t.dist_deg <= COMP_RADIUS_DEG)]
    keys = set(zip(rej.series, rej.plate_number, rej.mosaic_number, rej.solution_number))
    offs = {k: [] for k in keys}
    for c in comp.itertuples():
        x = pd.read_parquet(ROOT / "data" / "dasch" / "lc" / "apass" / f"{int(c.ref_number) % 100:02d}"
                            / f"{int(c.gsc_bin_index)}_{int(c.ref_number)}.parquet",
                            columns=["series", "plate_number", "mosaic_number", "solution_number", "magcal_magdep"])
        x = x[x.magcal_magdep.notna()]
        for k, m in zip(zip(x.series.astype(str), x.plate_number, x.mosaic_number, x.solution_number), x.magcal_magdep):
            if k in offs:
                offs[k].append(m - c.baseline_mag)
    out = []
    for q in rej.itertuples():
        k = (q.series, q.plate_number, q.mosaic_number, q.solution_number)
        o = np.array(offs.get(k, []))
        off = float(q.magcal_magdep - t0.baseline_mag)
        sc = mad_sigma(o) if len(o) >= COMP_MIN else float("nan")
        out.append({"plate": f"{q.series}{int(q.plate_number)}", "year": float(q.year), "dasch_offset": off,
                    "aflags_bits_1based": [b + 1 for b in range(32) if int(np.nan_to_num(q.aflags)) >> b & 1],
                    "n_comparisons": int(len(o)),
                    "differential": float(off - np.median(o)) if len(o) >= COMP_MIN else None,
                    "comparison_scatter": sc, "z": float((off - np.median(o)) / sc) if len(o) >= COMP_MIN and sc > 0 else None})
    return out


def geometry(t0):
    """Shortest possible eclipses per alias (see the module docstring)."""
    from pipeline.gaia import query
    g = query(f"SELECT source_id, teff_gspphot, logg_gspphot, ag_gspphot, distance_gspphot, parallax, "
              f"phot_g_mean_mag FROM gaiadr3.gaia_source WHERE source_id = {int(t0.gaia_source_id)}").iloc[0]
    RSUN_KM, AU_KM, YR_S = 6.957e5, 1.496e8, 3.15576e7
    dist_pc = 1000.0 / float(g.parallax)
    ag = float(g.ag_gspphot) if pd.notna(g.ag_gspphot) else 0.0
    teff = float(g.teff_gspphot) if pd.notna(g.teff_gspphot) else 4200.0
    # bolometric correction in G for a K giant (Andrae et al. 2018 polynomial, valid 4000-8000 K)
    dT = teff - 5772.0
    bc = 6.000e-2 + 6.731e-5 * dT - 6.647e-8 * dT ** 2 + 2.859e-11 * dT ** 3 - 7.197e-15 * dT ** 4
    mg = float(g.phot_g_mean_mag) - 5 * np.log10(dist_pc / 10) - ag
    lum = 10 ** (-0.4 * (mg + bc - 4.74))
    rad = np.sqrt(lum) / (teff / 5772.0) ** 2
    out = {"gaia": {"teff_gspphot": teff, "logg_gspphot": None if pd.isna(g.logg_gspphot) else float(g.logg_gspphot),
                    "ag_gspphot": ag, "distance_from_parallax_pc": dist_pc},
           "M_G0": mg, "BC_G": bc, "L_sun": lum, "R_sun": rad, "rows": [],
           "scenarios": {"dark occulter": "an opaque disc that must cover >= 40% of the giant (0.55 mag) at mid-eclipse: "
                                          "radius >= 0.63 R_giant; full eclipse lasts >= 2 (R_giant + 0.63 R_giant) / v",
                         "twin giant": "two equal giants sharing the light (each R_giant / sqrt 2); 0.55 mag needs most of "
                                       "one disc covered; full eclipse lasts about 2 (2 R_each) / v"},
           "observed": {"core_days": [30, 30], "bracket_days_max": 69,
                        "note": "core = >= 0.4 mag in the differential light curve (1905: 30 d; 1934: 1934.107-1934.181, "
                                "27 d); brackets = nearest baseline points (69 d in 1905, 65 d in 1934)"}}
    for P in (29.073, 14.537, 9.691, 7.268, 3.634):
        for M in (3.0, 5.0, 8.0):
            a_km = (M * P ** 2) ** (1 / 3) * AU_KM
            v = 2 * np.pi * a_km / (P * YR_S)
            for name, chord in (("dark occulter", 2 * (rad + 0.63 * rad)), ("twin giant", 4 * rad / np.sqrt(2))):
                T_circ = chord * RSUN_KM / v / 86400
                # periastron speed boost needed to bring the full eclipse under the 69-day bracket
                need = T_circ / 69.0
                e_min = (need ** 2 - 1) / (need ** 2 + 1) if need > 1 else 0.0
                out["rows"].append({"period_yr": P, "mass_sun": M, "scenario": name, "v_circular_km_s": float(v),
                                    "full_eclipse_days_circular": float(T_circ),
                                    "eccentricity_needed_at_periastron": float(e_min)})
    return out


def cutouts_v2(ref_text):
    p = OUT / "cutout_photometry_v2.json"
    if not p.is_file():
        return {"missing": "run make cutout-photometry-v2 first"}
    d = json.loads(p.read_text())
    r = next((x for x in d["results"] if x["ref_text"] == ref_text), None)
    if r is None:
        return {"missing": ref_text}
    tests = [{k: v for k, v in x.items() if k in ("event", "series", "n_event", "n_baseline", "target_shift", "baseline_scatter",
                                                   "mann_whitney_p", "wide_aperture_shift", "plate_z", "controls")} for x in r["tests"]]
    return {"source": str(p.relative_to(ROOT)), "git_commit": d["git_commit"], "comparisons": r["comparisons"],
            "index_vs_dasch_offset_slope_intercept": r["index_vs_dasch_offset_slope_intercept"], "tests": tests,
            "figure": r["figure"]}


def applause(ref_text):
    p = OUT / "applause_check.json"
    if not p.is_file():
        return {"missing": "run make applause-check first"}
    d = json.loads(p.read_text())
    r = next((x for x in d["results"] if x["ref_text"] == ref_text), None)
    if r is None:
        return {"missing": ref_text}
    m, mx = r["main"], r["sensitivity_multi_exposure"]
    return {"source": str(p.relative_to(ROOT)), "git_commit": d["git_commit"], "plates_by_archive": r["plates_by_archive"],
            "fixed_test": {k: m.get(k) for k in ("core_plates", "local_baseline_plates", "core_shift", "mann_whitney_p",
                                                  "refuted", "local_scatter", "plates_in_1905_dip")},
            "core_plates": m.get("core_plates_detail"),
            "potsdam_check": {k: mx.get(k) for k in ("potsdam_pre_dip_median", "potsdam_during_median", "potsdam_verdict")},
            "aliases_exploratory": [{"period_yr": a["period_yr"], "strict_pct": a["strict"]["survival_pct"],
                                     "single_point_pct": a["single point"]["survival_pct"]}
                                    for a in r["aliases_exploratory"].get("results", [])],
            "figure": r["figure"]}


def process(t, t0):
    t = t.copy()
    t["r2"] = t.dx_arcsec ** 2 + t.dy_arcsec ** 2
    order = t.sort_values("r2", kind="stable").reset_index(drop=True)
    rank = int(order.index[order.is_cand][0]) + 1
    return {"fetch_order_rank": rank, "n_targets": int(len(t)), "in_first_12000": rank <= 12000,
            "note": "pipeline/fetch_targets.py fetches targets nearest the region centre first"}


def hot_spots(t, t0, eps):
    ep = pd.read_parquet(ROOT / "data" / "episodes.parquet")
    ov = lambda df, lo, hi: (df.start_year <= hi) & (df.end_year >= lo)
    out = {}
    for e in eps:
        lo, hi = e["start_year"], e["end_year"]
        L = hi - lo
        grid = np.arange(1890.0, 1990.0, L / 2)
        pas = ep[ep.passed]
        counts = np.array([ov(pas, g, g + L).sum() for g in grid])
        here = pas[ov(pas, lo, hi)].merge(t, on=["gsc_bin_index", "ref_number"])
        others = here[~here.is_cand]
        out[f"{lo:.3f}-{hi:.3f}"] = {
            "passing_episodes_overlapping": int(len(here)),
            "same_length_windows_1890_1990": {"median": float(np.median(counts)), "p95": float(np.percentile(counts, 95)),
                                              "percentile_of_this_window": float((counts < len(here)).mean() * 100)},
            "other_stars": [{"ref_text": r.ref_text, "start_year": float(r.start_year), "end_year": float(r.end_year),
                             "duration_d": float(r.duration_d), "series": r.series, "dist_deg": float(r.dist_deg),
                             "gaia_bp_rp": float(r.gaia_bp_rp), "abs_g": float(r.abs_g), "mad_sigma": float(r.mad_sigma),
                             "colourless": bool(r.colourless)} for r in others.itertuples()]}
    return out


def aliases(lc, eps, pred):
    """Test 'aliases' (see module docstring)."""
    e1, e2 = eps[0], eps[1]
    D_min = pred["hypotheses"][0]["length_min_d"] / YEAR_D
    D_max = pred["hypotheses"][0]["length_max_d"] / YEAR_D
    gap = e2["center_year"] - e1["center_year"]
    y = lc.year.to_numpy()
    phot = {"differential": lc["diff"].to_numpy(),
            "series-relative raw": (lc.off - lc.groupby("series").off.transform("median")).to_numpy()}
    out = {"D_min_d": D_min * YEAR_D, "D_max_d": D_max * YEAR_D, "core_fraction": 2 * CORE, "n_draws": N_DRAWS,
           "years": [1885, 1990], "criteria": CRITERIA, "results": []}
    for h in pred["hypotheses"]:
        P0 = h["period_yr"]
        n = int(round(gap / P0))
        row = {"period_yr": P0, "n_cycles_between_dips": n}
        for pname, d in phot.items():
            for cname, c in CRITERIA.items():
                order = np.argsort(y, kind="stable")
                ys = y[order]
                cb = np.concatenate([[0], np.cumsum(d[order] < c["base_max"])])
                cd = np.concatenate([[0], np.cumsum(d[order] >= c["deep_min"])])
                count = lambda cum, a, b: cum[np.searchsorted(ys, b, "right")] - cum[np.searchsorted(ys, a, "left")]
                rng = np.random.default_rng(SEED)
                bad, epochs = 0, {}
                for _ in range(N_DRAWS):
                    D = rng.uniform(D_min, D_max)
                    c1 = rng.uniform(e1["end_year"] - D / 2, e1["start_year"] + D / 2)
                    c2 = rng.uniform(e2["end_year"] - D / 2, e2["start_year"] + D / 2)
                    P = (c2 - c1) / n
                    for m in range(int(np.floor((1885 - c1) / P)), int(np.ceil((1990 - c1) / P)) + 1):
                        if m in (0, n):
                            continue
                        cen = c1 + m * P
                        if (count(cb, cen - CORE * D, cen + CORE * D) >= c["min_base"]
                                and count(cd, cen - D / 2, cen + D / 2) == 0):
                            bad += 1
                            epochs[round(cen, 1)] = epochs.get(round(cen, 1), 0) + 1
                            break
                row[f"{pname} / {cname}"] = {"survival_pct": 100 * (1 - bad / N_DRAWS),
                                             "first_contradicting_epochs": dict(sorted(epochs.items(), key=lambda kv: -kv[1])[:4])}
        # GOAL.md's literal rule on the draft's own window formula: a DASCH-era window with at least
        # window_min_plates clean plates and none at least the dip depth "fails"
        s1 = h["ref_bound_yr"]
        s2 = h["period_bound_yr"] * n - s1
        lit = []
        for m in range(int(np.floor((1885 - e1["center_year"]) / P0)) - 1, int(np.ceil((1990 - e1["center_year"]) / P0)) + 2):
            if m in (0, n):
                continue
            cen = e1["center_year"] + m * P0
            half = D_max / 2 + abs(1 - m / n) * s1 + abs(m / n) * s2
            w = lc[(lc.year >= cen - half) & (lc.year <= cen + half)]
            if len(w) == 0:
                continue
            lit.append({"cycle": m, "window": [float(cen - half), float(cen + half)], "plates": int(len(w)),
                        "deep_raw": int((w.off >= 0.4).sum()), "deep_differential": int((w["diff"] >= 0.4).sum()),
                        "fails_literal_rule": bool(len(w) >= 3 and (w.off >= 0.4).sum() == 0)})
        row["goal_literal_rule"] = {"windows_with_plates": lit, "n_fail": int(sum(x["fails_literal_rule"] for x in lit))}
        out["results"].append(row)
    return out


def sed(t, t0):
    """Test 'sed': B - G of the candidate against pilot giants of the same BP-RP with a valid
    APASS colour, and what a hot companion supplying the eclipsed B light would do."""
    from astroquery.vizier import Vizier
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    pos = SkyCoord(t0.ra_deg * u.deg, t0.dec_deg * u.deg)
    v = Vizier(columns=["**", "_r"], row_limit=50)
    cat = {}
    for name, c in (("apass9", "II/336/apass9"), ("2mass", "II/246/out"), ("galex_ais_within_15arcmin", "II/335/galex_ais")):
        try:
            r = v.query_region(pos, radius=(15 * u.arcmin if "galex" in name else 5 * u.arcsec), catalog=check_vizier(c))
            if not len(r):
                cat[name] = {"rows": 0}
                continue
            row = r[0][np.argmin(r[0]["_r"])]
            keep = [k for k in ("Bmag", "e_Bmag", "Vmag", "e_Vmag", "B-V", "Jmag", "Hmag", "Kmag", "Qflg", "NUVmag", "FUVmag")
                    if k in r[0].colnames]
            cat[name] = {"rows": len(r[0]), **{k: (None if np.ma.is_masked(row[k]) else (float(row[k]) if not isinstance(row[k], str) else row[k])) for k in keep}}
        except Exception as ex:  # noqa: BLE001 - logged, not hidden
            cat[name] = {"error": repr(ex)[:200]}
    B = cat.get("apass9", {}).get("Bmag") or float(t0.stdmag)
    bg = B - t0.gaia_g
    ref = t[~t.is_cand & ~t.colourless & t.likely_giant & ((t.gaia_bp_rp - t0.gaia_bp_rp).abs() <= 0.1)
            & t.stdmag.between(9.5, 13.0)]
    rb = (ref.stdmag - ref.gaia_g).to_numpy()
    # two-star model: an A0 V companion (colours ~0 in Vega magnitudes) supplying a fraction f of the
    # B light, added to a giant whose own colours follow the pilot giants' B - G vs BP - RP relation
    gi = t[~t.is_cand & ~t.colourless & t.likely_giant & t.stdmag.between(9.5, 13.0) & t.gaia_bp_rp.between(1.0, 2.6)]
    fit = np.polyfit(gi.gaia_bp_rp, gi.stdmag - gi.gaia_g, 2)
    model = []
    for f in (0.1, 0.25, 0.45):
        best = None
        for bprp_g in np.arange(1.4, 2.8, 0.005):
            bg_g = np.polyval(fit, bprp_g)
            # giant fluxes normalised to G = 1; BP - G and G - RP split BP - RP roughly 45 / 55 for K-M giants
            fB_g = 10 ** (-0.4 * bg_g)
            fbp_g, frp_g = 10 ** (-0.4 * 0.45 * bprp_g), 10 ** (0.4 * 0.55 * bprp_g)
            c = f / (1 - f) * fB_g          # companion's B flux (its B = BP = G = RP in Vega magnitudes)
            bprp = -2.5 * np.log10((fbp_g + c) / (frp_g + c))
            if best is None or abs(bprp - t0.gaia_bp_rp) < abs(best[1] - t0.gaia_bp_rp):
                best = (bprp_g, bprp, -2.5 * np.log10((fB_g + c) / (1 + c)))
        model.append({"companion_fraction_of_B": f, "giant_bp_rp": float(best[0]), "composite_bp_rp": float(best[1]),
                      "composite_B_minus_G": float(best[2]),
                      "single_star_B_minus_G_at_that_bp_rp": float(np.polyval(fit, best[1]))})
    # 2MASS J - K on the same footing. An A0 V companion supplying 45% of B adds under 2% of the
    # K-band light, so J - K is the giant's own; at fixed composite BP - RP the giant underneath
    # is redder, and its J - K would be redder than single giants'.
    try:
        from astropy.table import Table
        from astroquery.xmatch import XMatch
        tab = Table.from_pandas(gi[["ra_deg", "dec_deg", "gaia_bp_rp"]].reset_index(drop=True))
        xm = XMatch.query(cat1=tab, cat2=check_vizier("vizier:II/246/out"), max_distance=2 * u.arcsec,
                          colRA1="ra_deg", colDec1="dec_deg").to_pandas()
        q = "Qflg" if "Qflg" in xm else "Qfl"
        xm = xm[xm[q].astype(str).str[0].eq("A") & xm[q].astype(str).str[2].eq("A")]
        jk = (xm.Jmag - xm.Kmag).to_numpy()
        fjk = np.polyfit(xm.gaia_bp_rp, jk, 2)
        sig = mad_sigma(jk - np.polyval(fjk, xm.gaia_bp_rp))
        cjk = cat["2mass"]["Jmag"] - cat["2mass"]["Kmag"]
        at = float(np.polyval(fjk, t0.gaia_bp_rp))
        jk_out = {"n_giants": int(len(xm)), "relation": [float(c) for c in fjk], "sigma": sig,
                  "candidate_J_minus_K": float(cjk), "single_giant_at_candidate_bp_rp": at, "candidate_z": float((cjk - at) / sig),
                  "hot_companion_model": [{"companion_fraction_of_B": r["companion_fraction_of_B"],
                                           "J_minus_K": float(np.polyval(fjk, r["giant_bp_rp"])),
                                           "z": float((np.polyval(fjk, r["giant_bp_rp"]) - at) / sig)} for r in model]}
    except Exception as ex:  # noqa: BLE001
        jk_out = {"error": repr(ex)[:200]}
    for r in model:
        r["B_minus_G_z"] = float((r["composite_B_minus_G"] - r["single_star_B_minus_G_at_that_bp_rp"]) / mad_sigma(rb))
    return {"catalog": cat, "candidate": {"B": float(B), "G": float(t0.gaia_g), "bp_rp": float(t0.gaia_bp_rp), "B_minus_G": float(bg)},
            "j_minus_k": jk_out,
            "pilot_giants_same_bp_rp": {"n": int(len(ref)), "median_B_minus_G": float(np.median(rb)),
                                        "sigma": mad_sigma(rb), "candidate_z": float((bg - np.median(rb)) / mad_sigma(rb))},
            "single_giant_relation_B_minus_G": [float(c) for c in fit],
            "hot_companion_model": model,
            "note": "B is APASS DR9 (APASS has no V for this star, hence DASCH's missing colour). The model is a rough "
                    "check: an A0 V companion has colours near 0 in Vega magnitudes."}


def prior(t0):
    out = {"checked_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    tap = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
    queries = {"identifiers": "SELECT i2.id FROM ident i1 JOIN ident i2 ON i1.oidref = i2.oidref WHERE i1.id = '{n}'",
               "bibliography": "SELECT r.bibcode, r.title FROM ident i JOIN has_ref h ON h.oidref = i.oidref "
                               "JOIN ref r ON r.oidbib = h.oidbibref WHERE i.id = '{n}'"}
    ident = f"Gaia DR3 {int(t0.gaia_source_id)}"
    for k, q in queries.items():
        try:
            r = httpx.post(check_url(tap), data={"request": "doQuery", "lang": "adql", "format": "json", "query": q.format(n=ident)}, timeout=60)
            r.raise_for_status()
            out[f"simbad_{k}"] = [row[0] if len(row) == 1 else {"bibcode": row[0], "title": row[1]} for row in r.json()["data"]]
        except Exception as ex:  # noqa: BLE001
            out[f"simbad_{k}"] = {"error": repr(ex)[:200]}
    out["simbad_query_id"] = ident
    # Gaia alerts: match-only (names and dates of alerts within 60 arcsec; never their light curves)
    try:
        r = httpx.get(check_url("http://gsaweb.ast.cam.ac.uk/alerts/alerts.csv"), timeout=120, follow_redirects=True)
        r.raise_for_status()
        rows = list(__import__("csv").reader(__import__("io").StringIO(r.text)))
        hdr = [h.strip().lstrip("#").strip() for h in rows[0]]
        ia, idc, inm, idt = hdr.index("RaDeg"), hdr.index("DecDeg"), hdr.index("Name"), hdr.index("Date")
        near = []
        for row in rows[1:]:
            try:
                s = ang_dist(float(row[ia]), float(row[idc]), t0.ra_deg, t0.dec_deg) * 3600
            except (ValueError, IndexError):
                continue
            if s <= 60:
                near.append({"name": row[inm], "date": row[idt], "sep_arcsec": float(s)})
        out["gaia_alerts_within_60arcsec"] = near
        out["gaia_alerts_index_rows"] = len(rows) - 1
    except Exception as ex:  # noqa: BLE001
        out["gaia_alerts_within_60arcsec"] = {"error": repr(ex)[:200],
                                              "note": "not checked from here; Sam checks the Gaia alerts index"}
    return out


def figures(t0, lc, eps, pred, alias_res):
    FIG.mkdir(parents=True, exist_ok=True)
    tag = f"{t0.gsc_bin_index}_{t0.ref_number}"
    paths = []
    # 1. differential light curve
    fig = plt.figure(figsize=(11, 7), constrained_layout=True)
    gs = fig.add_gridspec(2, 2)
    ax = fig.add_subplot(gs[0, :])
    ax.scatter(lc.year, lc["diff"], s=3, c="k", alpha=0.5)
    for e in eps:
        ax.axvspan(e["start_year"], e["end_year"], color="tab:red", alpha=0.25)
    ax.invert_yaxis()
    ax.set_ylim(1.2, -0.8)
    ax.set_ylabel("candidate minus matched comparisons (mag)")
    ax.set_title(f"{t0.ref_text}: differential light curve against colour-less comparison stars", fontsize=9)
    for k, e in enumerate(eps):
        a = fig.add_subplot(gs[1, k])
        w = lc[(lc.year > e["center_year"] - 0.35) & (lc.year < e["center_year"] + 0.35)]
        a.scatter(w.year, w.off, s=14, facecolors="none", edgecolors="0.5", label="DASCH offset from baseline")
        a.scatter(w.year, w["diff"], s=14, c="k", label="minus comparisons' median on the plate")
        for _, r in w[w.series != "ac"].iterrows():
            a.annotate(f"{r.series}{int(r.plate_number)}", (r.year, r["diff"]), fontsize=6, xytext=(3, 3), textcoords="offset points")
        a.axvspan(e["start_year"], e["end_year"], color="tab:red", alpha=0.15)
        a.axhline(0, c="0.7", lw=0.8)
        a.invert_yaxis()
        a.set_xlabel("year")
        a.legend(fontsize=7, loc="lower left")
    p = FIG / f"{tag}_redteam_differential.png"
    fig.savefig(p, dpi=110)
    plt.close(fig)
    paths.append(p)
    # 2. each alias's predicted eclipses (central ephemeris) over the differential light curve
    fig, axs = plt.subplots(len(pred["hypotheses"]), 1, figsize=(11, 1.6 * len(pred["hypotheses"]) + 0.6), sharex=True,
                            constrained_layout=True)
    e1, e2 = eps[0], eps[1]
    for a, h, r in zip(np.atleast_1d(axs), pred["hypotheses"], alias_res["results"]):
        n = r["n_cycles_between_dips"]
        P = (e2["center_year"] - e1["center_year"]) / n
        a.scatter(lc.year, lc["diff"], s=2, c="k", alpha=0.4)
        for m in range(int(np.floor((1885 - e1["center_year"]) / P)), int(np.ceil((1990 - e1["center_year"]) / P)) + 1):
            c = e1["center_year"] + m * P
            a.axvspan(c - h["length_max_d"] / YEAR_D / 2, c + h["length_max_d"] / YEAR_D / 2,
                      color="tab:red" if m in (0, n) else "tab:blue", alpha=0.35)
        s = r["differential / strict"]["survival_pct"]
        a.set_title(f"P = {P:.3f} yr: survives {s:.1f}% of timing draws (differential, strict)", fontsize=8)
        a.set_ylim(1.2, -0.8)
    np.atleast_1d(axs)[-1].set_xlabel("year")
    p = FIG / f"{tag}_redteam_aliases.png"
    fig.savefig(p, dpi=100)
    plt.close(fig)
    paths.append(p)
    return paths


def class_null_figure(t0, S, cn):
    P = S[S.n_bins >= MIN_BINS]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
    for a, col, lab in ((ax[0], "E2", "second event (deepest 45-day bin >= 2 yr from the first)"),
                        (ax[1], "E1", "deepest 45-day bin")):
        a.scatter(P["mad"], P[col], s=2, c="0.6", alpha=0.4, label="pilot stars")
        gi = P[P.likely_giant]
        a.scatter(gi["mad"], gi[col], s=2, c="tab:orange", alpha=0.3, label="likely giants")
        c = P[P.is_cand].iloc[0]
        a.scatter([c["mad"]], [c[col]], s=60, marker="*", c="tab:red", label=t0.ref_text)
        a.set_xlim(0.05, 0.6)
        a.set_ylim(-0.1, 1.6)
        a.set_xlabel("scatter of the class-null light curve (1.48 MAD, mag)")
        a.set_ylabel(lab + " (mag)", fontsize=8)
    ax[0].legend(fontsize=7, loc="upper right", markerscale=3)
    fig.suptitle("Class null: how deep are the two deepest separated events of every pilot star?", fontsize=9)
    p = FIG / f"{t0.gsc_bin_index}_{t0.ref_number}_redteam_class_null.png"
    fig.savefig(p, dpi=110)
    plt.close(fig)
    return p


def outlier_cutouts(client, t0, same):
    """Wide cutouts of each interior baseline plate beside the nearest deep plate of the same series."""
    tag = f"{t0.gsc_bin_index}_{t0.ref_number}"
    if not same:
        return []
    pairs = []
    for s in same:
        pairs.append(s["plate"])
        near = [n["plate"] for n in s["nearest_deep"] if n["plate"][:2] == s["plate"][:2]]
        pairs.append(near[0] if near else s["nearest_deep"][0]["plate"])
    fig, axs = plt.subplots(1, len(pairs), figsize=(6.5 * len(pairs), 6.6), constrained_layout=True)
    for a, pid in zip(np.atleast_1d(axs), pairs):
        series = "".join(ch for ch in pid if ch.isalpha())
        num = int("".join(ch for ch in pid if ch.isdigit()))
        fn = CUT / f"{tag}_{series}{num:05d}_0.fits"
        if not fn.is_file():
            data, _ = client.cutout(series, num, 0, t0.ra_deg, t0.dec_deg)
            fn.write_bytes(data)
        with fits.open(fn) as h:
            img = h[0].data.astype(float)
            w = WCS(h[0].header)
        x, y = w.world_to_pixel_values(t0.ra_deg, t0.dec_deg)
        v = img[np.isfinite(img) & (img > 0)]
        a.imshow(img, origin="lower", cmap="gray_r", vmin=np.percentile(v, 5), vmax=np.percentile(v, 99.7))
        a.plot(x, y, "o", mfc="none", mec="r", ms=14)
        a.set_title(pid, fontsize=10)
        a.set_xticks([])
        a.set_yticks([])
    p = FIG / f"{tag}_redteam_interior_plates.png"
    fig.savefig(p, dpi=70)
    plt.close(fig)
    return [p]


def main():
    cfg = load_config()
    v = json.loads((OUT / "vetting.json").read_text())
    ds = load_ds(cfg, False)
    key = pd.MultiIndex.from_frame(ds.targets[["gsc_bin_index", "ref_number"]])
    con = duckdb.connect()
    client = DaschClient(cfg)
    results = []
    for c in v["candidates"]:
        i = int(key.get_loc((c["gsc_bin_index"], c["ref_number"])))
        eps = sorted([e for e in episodes_for_star(ds, i, cfg=cfg) if e["passed"]], key=lambda e: e["center_year"])
        tt = pd.read_parquet(ROOT / "data" / "targets" / "targets.parquet")
        t0 = tt[(tt.gsc_bin_index == c["gsc_bin_index"]) & (tt.ref_number == c["ref_number"])].iloc[0]
        t0 = t0.copy()
        t0["baseline_mag"] = float(ds.targets.iloc[i].baseline_mag)
        t = star_table(cfg, t0)
        pred = json.loads((ROOT / "prereg" / f"DRAFT_{int(t0.gaia_source_id)}" / "prediction.json").read_text())
        raw = pd.read_parquet(ROOT / "data" / "dasch" / "lc" / "apass" / f"{int(t0.ref_number) % 100:02d}"
                              / f"{int(t0.gsc_bin_index)}_{int(t0.ref_number)}.parquet")
        colour, differential, lc, dip_mask = colour_and_differential(con, cfg, t, t0, eps)
        pw, plate_scatter = plate_wide(con, t, t0, eps, lc)
        sn = same_night(lc, eps, plate_scatter, raw)
        fq = flags_quality(lc, raw, eps, cfg)
        hs = hot_spots(t, t0, eps)
        al = aliases(lc, eps, pred)
        tm = timing(lc, raw, eps, pred, cfg, t0)
        cn, cn_table = class_null(con, t, t0)
        nf = narrow_field(con, lc, eps, t0, cfg)
        nf["rejected_narrow_points"] = rejected_narrow(raw, t, t0, eps, lc)
        geo = geometry(t0)
        cv2 = cutouts_v2(c["ref_text"])
        apl = applause(c["ref_text"])
        proc = process(t, t0)
        sd = sed(t, t0)
        pr = prior(t0)
        figs = figures(t0, lc, eps, pred, al) + outlier_cutouts(client, t0, sn) + [class_null_figure(t0, cn_table, cn)]
        for extra in (cv2, apl):
            if "figure" in extra:
                figs.append(ROOT / extra["figure"])
        lc_path = OUT / f"redteam_differential_{int(t0.gaia_source_id)}.parquet"
        lc.drop(columns=["bin45"]).to_parquet(lc_path, index=False)
        results.append({"ref_text": c["ref_text"], "gaia_source_id": int(t0.gaia_source_id),
                        "episodes": [{k: e[k] for k in ("start_year", "end_year", "n_points", "depth_median")} for e in eps],
                        "colour": colour, "differential": {**differential, "saved": str(lc_path.relative_to(ROOT))},
                        "plate_wide": pw, "same_night": sn, "flags_quality": fq, "hot_spots": hs, "aliases": al, "timing": tm,
                        "class_null": cn, "narrow_field": nf, "geometry": geo, "cutouts_v2": cv2, "applause": apl, "process": proc,
                        "sed": sd, "prior": pr, "figures": [str(p.relative_to(ROOT)) for p in figs]})
        d = differential
        print("  class null:", json.dumps(cn["groups"]))
        print("  narrow-only runs (own series):", nf["narrow_only_runs_own_series"])
        print(f"  geometry: R = {geo['R_sun']:.1f} Rsun, Teff {geo['gaia']['teff_gspphot']:.0f} K; fetch-order rank {proc['fetch_order_rank']}")
        print(f"{c['ref_text']}: differential sigma {d['differential_mad_sigma']:.3f} (raw {d['raw_offset_mad_sigma']:.3f}); "
              f"dip depths {d['dip_depth_median']}")
        print("  timing: " + "; ".join(f"{k}: all draft windows contain the allowed times = {tm[k + '_all_inside_draft']} "
                                         f"(worst {tm[k + '_worst_outside_d']:.1f} d outside)" for k in tm["sets"]))
        for r in al["results"]:
            print(f"  P = {r['period_yr']:.3f}: " + "; ".join(f"{k} {v['survival_pct']:.1f}%" for k, v in r.items()
                                                             if isinstance(v, dict) and "survival_pct" in v)
                  + f"; GOAL literal rule: {r['goal_literal_rule']['n_fail']} failing windows")
    client.close()
    (OUT / "redteam.json").write_text(json.dumps({"generated_by": "pipeline/redteam.py", "git_commit": git_commit(),
                                                  "candidates": results}, indent=2, default=float) + "\n")


if __name__ == "__main__":
    main()
