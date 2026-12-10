"""Phase 6, red team: test the dips on an independent plate archive (APPLAUSE DR4).

APPLAUSE (www.plate-archive.org) holds digitised plates from Potsdam, Hamburg, Bamberg, Tartu
and other observatories, measured with its own pipeline and calibrated against Gaia EDR3. Its
`natmag_residual` is each plate's measured magnitude minus the magnitude Gaia's mean photometry
predicts in that plate's own passband, so a constant star reads about 0 on every plate whatever
its emulsion. That sidesteps the colour-correction problem of the DASCH light curve.

The test was fixed before any APPLAUSE magnitude was looked at (gates/phase_6.py, 2c92d69):
  - rows: the candidate (by Gaia ID) on plates with year_mid < YEAR_MAX, filtered on the server,
    so no plate inside or after the preregistration's first era (1989.85) is ever fetched;
    natmag_residual present, phot_range_flags = 0 (inside the plate's calibration range),
    natmag_error <= MAX_ERR, model_prediction >= MIN_MODEL (not an artifact), one exposure per plate;
  - comparison stars: the same quality cuts, on the same plates, within COMP_RADIUS_DEG of the
    candidate, Gaia G within COMP_DG and BP-RP within COMP_DCOLOUR of the candidate's; each
    plate's zero point is the median of their residuals (at least MIN_COMP);
  - candidate differential = its residual minus the plate's zero point;
  - windows (from the DASCH red team, reports/phase-6/redteam.json "timing"): core =
    CORE (the differential points at least the dip depth in 1934), event = EVENT (between the
    nearest baseline points); local baseline = plates outside EVENT within LOCAL_YEARS;
  - statistics, all archives together and per archive: shift = median(core) - median(local
    baseline); Mann-Whitney one-sided p; every core plate's z-score against the baseline scatter;
  - what was expected before looking: if the 1934 dimming is real, the shift is about +0.4 to
    +0.7 mag on blue-sensitive plates (colour_term near 1 or above), less on redder plates if
    the dip is colour-dependent;
  - what would refute it: at least 3 good core plates whose median differential lies within
    REFUTE_TOL of the local baseline.
  - sensitivity (also fixed in advance): the same with phot_range_flags 0 or 1 (1 = brighter
    than the brightest calibration star, an extrapolation).
1905 is reported too, but APPLAUSE has no plate of this star then.

Amendment (2c92d69 -> this commit), made before any magnitude was looked at, because metadata
showed APPLAUSE's natmag_residual blank for 68% of this star's rows and its Gaia magnitudes blank
for all of them, and its ADQL rejects CONTAINS: the residual is computed here the same way,
natmag - (RP + color_term * (BP - RP)), from Gaia DR3 photometry fetched by source_id; comparison
stars are taken from a coordinate box (BETWEEN) and filtered on their Gaia DR3 G and BP-RP. The
windows, cuts, comparison criteria and refutation rule are unchanged.

Exploratory, added after the 1934 result was seen (so not part of the fixed test): every
surviving period's predicted eclipses inside the APPLAUSE years, drawn N_DRAWS times within the
draft preregistration's hard bounds as in the DASCH red team (redteam.py "aliases"). A draw is
contradicted when a predicted eclipse's central 60% holds at least min_base plates within
BASE_TOL of the local level and no plate at least DEEP_TOL below it. The local level is the
median of plates within 2 years outside the 1934 event. APPLAUSE covers 1952-1963, which DASCH's
plates mostly miss.

Sensitivity, added after the 1934 result but before this analysis was run (multi-exposure plates):
the fixed test drops plates with more than one exposure. Potsdam's 1934 plates of this field
(a Mira programme centred on S Lyn) include multi-exposure plates taken *before* the dip, the only
Potsdam plates that can show the star at its normal level. Here they are kept: candidate and
comparison stars are matched per (plate, solution), and a plate's date is the mean of its
exposures (all within hours). Stated before running: if Potsdam's pre-dip plates read within
REFUTE_TOL of the local baseline, the Potsdam in-event offsets are a real dimming seen by the same
instrument; if they also read +0.3 or more, the Potsdam evidence is instrumental and is dropped.

Writes reports/phase-6/applause_check.json and figures/phase-6/<id>_applause.png.
Run with: make applause-check
"""

import io
import json
import time
import warnings
from datetime import datetime, timezone

import httpx
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.io.votable import parse_single_table
from scipy.stats import mannwhitneyu

from pipeline.config import ROOT, git_commit
from pipeline.sealed import check_url

TAP = "https://www.plate-archive.org/tap/sync"
OUT = ROOT / "reports" / "phase-6"
FIG = ROOT / "figures" / "phase-6"
YEAR_MAX = 1989.85        # nothing from the preregistration's eras is fetched
MAX_ERR = 0.3
MIN_MODEL = 0.5
COMP_RADIUS_DEG = 2.0
COMP_DG = 1.0
COMP_DCOLOUR = 0.5
MIN_COMP = 3
CORE = (1934.107, 1934.181)
EVENT = (1934.0935, 1934.271)
EARLY = (1934.0935, 1934.107)
LOCAL_YEARS = 2.0
REFUTE_TOL = 0.15
DIP_1905 = (1904.965, 1905.154)
N_DRAWS = 20000
BASE_TOL = 0.2
DEEP_TOL = 0.3
SEED = 20261008


def tap(adql, retries=4):
    for attempt in range(retries):
        r = httpx.post(check_url(TAP), data={"REQUEST": "doQuery", "LANG": "ADQL", "QUERY": adql}, timeout=900,
                       follow_redirects=True)
        if r.status_code == 200:
            break
        time.sleep(5 * 2 ** attempt)
    r.raise_for_status()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()


COLS = ("sc.plate_id, sc.solution_num, sc.gaiaedr3_id, sc.gaiaedr3_gmag, sc.gaiaedr3_bp_rp, sc.ra_icrs, sc.dec_icrs, "
        "sc.natmag, sc.natmag_error, sc.natmag_residual, sc.color_term, sc.phot_range_flags, sc.phot_calib_flags, "
        "sc.sextractor_flags, sc.model_prediction, sc.dist_edge, ex.year_mid, ex.exptime, pl.archive_id, pl.numexp, "
        "pl.emulsion, pl.filter, pl.telescope")
FROM = ("FROM applause_dr4.source_calib AS sc JOIN applause_dr4.exposure AS ex ON sc.plate_id = ex.plate_id "
        "JOIN applause_dr4.plate AS pl ON sc.plate_id = pl.plate_id")


def gaia_phot(ids):
    """Gaia DR3 G, BP, RP and BP-RP by source_id (catalog values only)."""
    from pipeline.gaia import query
    ids = sorted({int(i) for i in ids})
    out = [query(f"SELECT source_id, phot_g_mean_mag AS g, phot_bp_mean_mag AS bp, phot_rp_mean_mag AS rp, bp_rp "
                 f"FROM gaiadr3.gaia_source WHERE source_id IN ({', '.join(map(str, ids[i:i + 400]))})")
           for i in range(0, len(ids), 400)]
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame(columns=["source_id", "g", "bp", "rp", "bp_rp"])


def with_residual(df, gp):
    df = df.merge(gp, left_on="gaiaedr3_id", right_on="source_id", how="inner")
    df["natmag_residual"] = df.natmag - (df.rp + df.color_term * df.bp_rp)
    return df


def quality(df, range_flags):
    df = df[df.numexp == 1].drop_duplicates(subset=["plate_id", "gaiaedr3_id"])
    return df[df.natmag_residual.notna() & df.phot_range_flags.isin(range_flags) & (df.natmag_error <= MAX_ERR)
              & (df.model_prediction >= MIN_MODEL)]


def analyse(cand, comps, range_flags):
    c = quality(cand, range_flags)
    k = quality(comps, range_flags)
    zp = k.groupby("plate_id").natmag_residual.agg(zp="median", n_comp="count").reset_index()
    d = c.merge(zp, on="plate_id", how="left")
    d = d[d.n_comp >= MIN_COMP].copy()
    d["diff"] = d.natmag_residual - d.zp
    d = d.sort_values("year_mid")
    core = d[d.year_mid.between(*CORE)]
    early = d[(d.year_mid > EARLY[0]) & (d.year_mid < EARLY[1])]
    local = d[~((d.year_mid > EVENT[0]) & (d.year_mid < EVENT[1])) & (d.year_mid > EVENT[0] - LOCAL_YEARS)
              & (d.year_mid < EVENT[1] + LOCAL_YEARS)]
    mad = lambda v: float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else float("nan")
    res = {"range_flags": list(range_flags), "plates_with_candidate": int(len(c)), "plates_with_zero_point": int(len(d)),
           "core_plates": int(len(core)), "early_plates": int(len(early)), "local_baseline_plates": int(len(local)),
           "plates_in_1905_dip": int(d.year_mid.between(*DIP_1905).sum())}
    if len(local) >= 3:
        base, sc = float(local["diff"].median()), mad(local["diff"])
        res.update({"local_baseline": base, "local_scatter": sc})
        if len(core):
            res["core_shift"] = float(core["diff"].median() - base)
            res["core_plates_detail"] = [{"plate_id": int(r.plate_id), "archive_id": int(r.archive_id), "year": float(r.year_mid),
                                          "diff_minus_baseline": float(r.diff - base), "z": float((r.diff - base) / sc) if sc > 0 else None,
                                          "color_term": float(r.color_term), "n_comp": int(r.n_comp)} for r in core.itertuples()]
            if len(core) >= 2:
                res["mann_whitney_p"] = float(mannwhitneyu(core["diff"], local["diff"], alternative="greater").pvalue)
            res["refuted"] = bool(len(core) >= 3 and abs(res["core_shift"]) <= REFUTE_TOL)
        if len(early):
            res["early_shift"] = float(early["diff"].median() - base)
        res["per_archive"] = {}
        for a, g in d.groupby("archive_id"):
            cg = g[g.year_mid.between(*CORE)]
            lg = g[g.index.isin(local.index)]
            res["per_archive"][int(a)] = {"core": int(len(cg)), "local": int(len(lg)),
                                          "core_shift": float(cg["diff"].median() - lg["diff"].median()) if len(cg) and len(lg) >= 3 else None}
    return res, d


def multi_exposure(cand, comps, archive_pre=(1934.0, EVENT[0])):
    """Sensitivity: keep multi-exposure plates; match per (plate, solution); see the docstring."""
    yr = cand.groupby("plate_id").year_mid.mean().rename("year_plate")
    c = cand.drop_duplicates(subset=["plate_id", "solution_num", "gaiaedr3_id"]).merge(yr, on="plate_id")
    k = comps.drop_duplicates(subset=["plate_id", "solution_num", "gaiaedr3_id"])
    q = lambda df: df[df.natmag_residual.notna() & (df.phot_range_flags == 0) & (df.natmag_error <= MAX_ERR)
                      & (df.model_prediction >= MIN_MODEL)]
    c, k = q(c), q(k)
    zp = k.groupby(["plate_id", "solution_num"]).natmag_residual.agg(zp="median", n_comp="count").reset_index()
    d = c.merge(zp, on=["plate_id", "solution_num"])
    d = d[d.n_comp >= MIN_COMP].copy()
    d["diff"] = d.natmag_residual - d.zp
    ev = (d.year_plate > EVENT[0]) & (d.year_plate < EVENT[1])
    local = d[~ev & (d.year_plate > EVENT[0] - LOCAL_YEARS) & (d.year_plate < EVENT[1] + LOCAL_YEARS)]
    base = float(local["diff"].median()) if len(local) >= 3 else float("nan")
    pots = d[d.archive_id == 1].sort_values("year_plate")
    pre = pots[pots.year_plate.between(*archive_pre)]
    during = pots[(pots.year_plate > EVENT[0]) & (pots.year_plate < EVENT[1])]
    res = {"local_baseline": base, "local_plates": int(len(local)),
           "potsdam_pre_dip": [{"plate_id": int(r.plate_id), "solution": int(r.solution_num), "year": float(r.year_plate),
                                "diff_minus_baseline": float(r.diff - base), "n_comp": int(r.n_comp)} for r in pre.itertuples()],
           "potsdam_during": [{"plate_id": int(r.plate_id), "solution": int(r.solution_num), "year": float(r.year_plate),
                               "diff_minus_baseline": float(r.diff - base), "n_comp": int(r.n_comp)} for r in during.itertuples()]}
    if len(pre):
        pre_med = float(np.median(pre["diff"] - base))
        res["potsdam_pre_dip_median"] = pre_med
        res["potsdam_during_median"] = float(np.median(during["diff"] - base)) if len(during) else None
        res["potsdam_verdict"] = ("real dimming in the same instrument" if abs(pre_med) <= REFUTE_TOL else
                                  "instrumental: Potsdam evidence dropped" if pre_med >= 0.3 else "inconclusive")
    return res


def alias_check(d, pred, eps):
    """Exploratory alias test on APPLAUSE plates (see the module docstring)."""
    y, v = d.year_mid.to_numpy(), d["diff"].to_numpy()
    ev = (y > EVENT[0]) & (y < EVENT[1])
    loc = np.array([np.median(v[~ev & (np.abs(y - yy) <= 2.0)]) if (~ev & (np.abs(y - yy) <= 2.0)).sum() >= 3 else np.nan
                    for yy in y])
    rel = v - loc
    ok = np.isfinite(rel)
    y, rel = y[ok], rel[ok]
    order = np.argsort(y)
    y, rel = y[order], rel[order]
    e1, e2 = eps
    D_min = pred["hypotheses"][0]["length_min_d"] / 365.25
    D_max = pred["hypotheses"][0]["length_max_d"] / 365.25
    gap = e2["center_year"] - e1["center_year"]
    out = []
    for h in pred["hypotheses"]:
        n = int(round(gap / h["period_yr"]))
        row = {"period_yr": h["period_yr"]}
        for cname, min_base in (("strict", 2), ("single point", 1)):
            cb = np.concatenate([[0], np.cumsum(rel < BASE_TOL)])
            cd = np.concatenate([[0], np.cumsum(rel >= DEEP_TOL)])
            cnt = lambda cum, a, b: cum[np.searchsorted(y, b, "right")] - cum[np.searchsorted(y, a, "left")]
            rng = np.random.default_rng(SEED)
            bad, ep_hit = 0, {}
            for _ in range(N_DRAWS):
                D = rng.uniform(D_min, D_max)
                c1 = rng.uniform(e1["end_year"] - D / 2, e1["start_year"] + D / 2)
                c2 = rng.uniform(e2["end_year"] - D / 2, e2["start_year"] + D / 2)
                P = (c2 - c1) / n
                for m in range(int(np.floor((y[0] - c1) / P)), int(np.ceil((y[-1] - c1) / P)) + 1):
                    if m in (0, n):
                        continue
                    cen = c1 + m * P
                    if cnt(cb, cen - 0.3 * D, cen + 0.3 * D) >= min_base and cnt(cd, cen - D / 2, cen + D / 2) == 0:
                        bad += 1
                        ep_hit[round(cen, 1)] = ep_hit.get(round(cen, 1), 0) + 1
                        break
            row[cname] = {"survival_pct": 100 * (1 - bad / N_DRAWS),
                          "contradicting_epochs": dict(sorted(ep_hit.items(), key=lambda kv: -kv[1])[:4])}
        out.append(row)
    return {"note": "exploratory: designed after the 1934 result was seen", "years_covered": [float(y[0]), float(y[-1])],
            "plates_used": int(len(y)), "results": out}


def main():
    v = json.loads((OUT / "vetting.json").read_text())
    tg = pd.read_parquet(ROOT / "data" / "targets" / "targets.parquet")
    FIG.mkdir(parents=True, exist_ok=True)
    results = []
    for cand in v["candidates"]:
        t = tg[(tg.gsc_bin_index == cand["gsc_bin_index"]) & (tg.ref_number == cand["ref_number"])].iloc[0]
        gid, ra, dec = int(cand["gaia_source_id"]), float(t.ra_deg), float(t.dec_deg)
        c = tap(f"SELECT {COLS} {FROM} WHERE sc.gaiaedr3_id = {gid} AND ex.year_mid < {YEAR_MAX}")
        g, col = float(t.gaia_g), float(t.gaia_bp_rp)  # Gaia DR3 = EDR3 photometry; APPLAUSE leaves these blank for some rows
        plates = sorted(set(int(p) for p in c.plate_id))
        dra = COMP_RADIUS_DEG / np.cos(np.radians(dec))
        # source table alone, one plate per request (the server cancels statements after about 5 s); plate
        # dates and metadata come from the candidate's rows, whose query already enforced YEAR_MAX
        comps = pd.concat([tap(f"SELECT sc.plate_id, sc.solution_num, sc.gaiaedr3_id, sc.ra_icrs, sc.dec_icrs, sc.natmag, "
                               f"sc.natmag_error, sc.color_term, sc.phot_range_flags, sc.model_prediction "
                               f"FROM applause_dr4.source_calib AS sc WHERE sc.plate_id = {plates[i]} "
                               f"AND sc.gaiaedr3_id IS NOT NULL AND sc.ra_icrs BETWEEN {ra - dra} AND {ra + dra} "
                               f"AND sc.dec_icrs BETWEEN {dec - COMP_RADIUS_DEG} AND {dec + COMP_RADIUS_DEG}")
                           for i in range(len(plates))], ignore_index=True) if plates else pd.DataFrame()
        meta = c.drop_duplicates("plate_id")[["plate_id", "year_mid", "exptime", "archive_id", "numexp", "emulsion", "filter",
                                              "telescope"]]
        comps = comps[comps.gaiaedr3_id != gid].merge(meta, on="plate_id", how="inner")
        gp = gaia_phot(list(comps.gaiaedr3_id) + [gid])
        c = with_residual(c, gp)
        comps = with_residual(comps, gp)
        sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(comps.dec_icrs)) * np.sin(np.radians(dec)) + np.cos(np.radians(
            comps.dec_icrs)) * np.cos(np.radians(dec)) * np.cos(np.radians(comps.ra_icrs - ra)), -1, 1)))
        comps = comps[(sep <= COMP_RADIUS_DEG) & ((comps.g - g).abs() <= COMP_DG) & ((comps.bp_rp - col).abs() <= COMP_DCOLOUR)]
        main_res, d = analyse(c, comps, (0,))
        pred = json.loads((ROOT / "prereg" / f"DRAFT_{gid}" / "prediction.json").read_text())
        # vetting.json lists the candidate's passing episodes
        eps = sorted([{**e, "center_year": (e["start_year"] + e["end_year"]) / 2} for e in cand.get("episodes", [])],
                     key=lambda e: e["start_year"])[:2]
        aliases = alias_check(d, pred, eps) if len(eps) == 2 else {"note": "fewer than two passing episodes"}
        sens_res, d1 = analyse(c, comps, (0, 1))
        multi = multi_exposure(c, comps)
        archives = {int(a): n for a, n in c.groupby("archive_id").plate_id.nunique().items()} if len(c) else {}
        fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), constrained_layout=True)
        for ax, (lo, hi) in zip(axs, ((1925, 1965), (1933.6, 1934.7))):
            for dd, mk, lab in ((d1, "x", "incl. extrapolated range"), (d, "o", "in calibration range")):
                w = dd[dd.year_mid.between(lo, hi)]
                ax.scatter(w.year_mid, w["diff"], marker=mk, s=18, label=lab)
            ax.axvspan(*CORE, color="tab:red", alpha=0.2)
            ax.axvspan(*EVENT, color="tab:red", alpha=0.08)
            ax.invert_yaxis()
            ax.set_xlabel("year")
            ax.set_ylabel("APPLAUSE residual minus comparison stars (mag)")
        axs[0].legend(fontsize=7)
        axs[1].set_title("1934: shaded = DASCH core and event windows", fontsize=8)
        path = FIG / f"{cand['gsc_bin_index']}_{cand['ref_number']}_applause.png"
        fig.savefig(path, dpi=110)
        plt.close(fig)
        results.append({"ref_text": cand["ref_text"], "gaia_source_id": gid, "queried_utc": datetime.now(timezone.utc).isoformat(
            timespec="seconds"), "plates_before_cutoff": len(plates), "plates_by_archive": archives,
                        "n_comparison_rows": int(len(comps)), "main": main_res, "sensitivity_extrapolated_range": sens_res,
                        "aliases_exploratory": aliases, "sensitivity_multi_exposure": multi,
                        "plates": d[["plate_id", "archive_id", "year_mid", "natmag_residual", "zp", "n_comp", "diff",
                                     "color_term", "exptime", "emulsion"]].round(4).to_dict("records"),
                        "figure": str(path.relative_to(ROOT))})
        print(cand["ref_text"], json.dumps({k: v for k, v in main_res.items() if k not in ("core_plates_detail", "per_archive")}),
              "| sensitivity:", json.dumps({k: v for k, v in sens_res.items() if k not in ("core_plates_detail", "per_archive")}))
        print("  multi-exposure sensitivity:", json.dumps({k: v for k, v in multi.items() if not k.startswith("potsdam_pre_dip") or k.endswith("median")}, default=float)[:600])
        print("  Potsdam pre-dip:", [(round(x["year"], 3), round(x["diff_minus_baseline"], 2)) for x in multi["potsdam_pre_dip"]])
        for r in aliases.get("results", []):
            print(f"  alias {r['period_yr']:.3f}: strict {r['strict']['survival_pct']:.1f}%, single point "
                  f"{r['single point']['survival_pct']:.1f}%  {r['strict']['contradicting_epochs']}")
    (OUT / "applause_check.json").write_text(json.dumps({"generated_by": "pipeline/applause_check.py", "git_commit": git_commit(),
                                                         "archive": "APPLAUSE DR4 (www.plate-archive.org), plates before 1989.85",
                                                         "results": results}, indent=2, default=float) + "\n")


if __name__ == "__main__":
    main()
