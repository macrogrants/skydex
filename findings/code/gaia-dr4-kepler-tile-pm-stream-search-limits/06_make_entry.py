import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob
import json

import numpy as np
import pandas as pd

OUT = "work/muse_gaiadr4kepstreams"
ID = "gaia-dr4-kepler-tile-pm-stream-search-limits"
SDIR = os.path.join("skydex/muse_gaiadr4kepstreams", ID)


def q(s):
    return "'" + str(s).replace("'", "''") + "'"


def fnum(v, nd=1):
    try:
        return ("%.*f" % (nd, float(v)))
    except Exception:
        return "not available"


def main():
    os.makedirs(SDIR, exist_ok=True)
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    summaries = {}
    for mode in ["real"] + ["shuffle%d" % k for k in range(5)] + ["inject"]:
        fn = os.path.join(OUT, "summary_%s.json" % mode)
        if os.path.exists(fn):
            with open(fn) as f:
                summaries[mode] = json.load(f)
    qc = pd.read_csv(os.path.join(OUT, "peaks_qc.csv")) if os.path.exists(os.path.join(OUT, "peaks_qc.csv")) else pd.DataFrame()
    cand = pd.read_csv(os.path.join(OUT, "candidates.csv")) if os.path.exists(os.path.join(OUT, "candidates.csv")) else pd.DataFrame()
    roman = pd.read_csv(os.path.join(OUT, "roman_checks.csv")) if os.path.exists(os.path.join(OUT, "roman_checks.csv")) else pd.DataFrame()
    simbad = pd.read_csv(os.path.join(OUT, "simbad_summary.csv")) if os.path.exists(os.path.join(OUT, "simbad_summary.csv")) else pd.DataFrame()
    skydex = pd.read_csv(os.path.join(OUT, "skydex_summary.csv")) if os.path.exists(os.path.join(OUT, "skydex_summary.csv")) else pd.DataFrame()
    pos = pd.read_csv(os.path.join(OUT, "positive_controls.csv")) if os.path.exists(os.path.join(OUT, "positive_controls.csv")) else pd.DataFrame()
    inj = pd.read_csv(os.path.join(OUT, "injection_recovery.csv")) if os.path.exists(os.path.join(OUT, "injection_recovery.csv")) else pd.DataFrame()
    with open(os.path.join(OUT, "checks_status.json")) as f:
        chk = json.load(f)
    sup_n = 0
    sup_path = os.path.join(OUT, "peaks_suppressed.csv")
    if os.path.exists(sup_path):
        sup_n = len(pd.read_csv(sup_path))

    real_max = float(summaries.get("real", {}).get("config_max_S", np.nan))
    ctrl_vals = [float(summaries["shuffle%d" % k]["config_max_S"]) for k in range(5)
                 if "shuffle%d" % k in summaries]
    ctrl_max = max(ctrl_vals) if ctrl_vals else np.nan
    n_cand = int(cand["all_gates"].sum()) if len(cand) and "all_gates" in cand.columns else 0
    # claimed: gate-passing + Roman pass + no SIMBAD cluster hits at centre
    claimed_ranks = []
    if n_cand and len(roman):
        rp = set(int(r) for r in roman.loc[roman["roman_gate_pass"] == True, "peak_rank"])  # noqa: E712
        bad = set()
        if len(simbad) and "cluster_hits" in simbad.columns:
            for _, r in simbad.iterrows():
                if isinstance(r.get("cluster_hits"), str) and r["cluster_hits"].strip():
                    bad.add(int(r["peak_rank"]))
        claimed_ranks = sorted((set(int(r) for r in cand.loc[cand["all_gates"] == True, "peak_rank"]) & rp) - bad)  # noqa: E712
    sw_path = os.path.join(OUT, "samewindow_diag.csv")
    if os.path.exists(sw_path):
        sw = pd.read_csv(sw_path)
        refuted = set(int(r) for r in sw.loc[sw["refuted_samewindow"] == True, "peak_rank"])  # noqa: E712
        claimed_ranks = [r for r in claimed_ranks if r not in refuted]
    claimed = len(claimed_ranks) > 0

    top = qc.sort_values("S", ascending=False).iloc[0] if len(qc) else None
    inj_txt = "not run"
    if len(inj):
        g = inj.groupby("N_inj")["recovered"].agg(["sum", "count"])
        inj_txt = "; ".join("%d injected members: %d/%d recovered" % (int(k), int(v["sum"]), int(v["count"]))
                            for k, v in g.iterrows())
    pos_txt = "no positive-control rows"
    if len(pos):
        pos_txt = "; ".join("%s max S near centre %.1f" % (r["cluster"], float(r["max_S_near"]))
                            if pd.notna(r.get("max_S_near")) else "%s not found" % r["cluster"]
                            for _, r in pos.iterrows())
    roman_txt = "Roman cross-checks: " + ("; ".join(
        "peak %d roman_frac %.2f (shifted %.2f, %d matches of %d checkable)" % (
            int(r["peak_rank"]), float(r["roman_frac"]), float(r["roman_frac_shift60"]),
            int(r["n_roman_match"]), int(r["n_checkable_Gle19p5"])) for _, r in roman.iterrows()) if len(roman) else "none")
    sw_sent = ""
    if os.path.exists(os.path.join(OUT, "samewindow_diag.csv")):
        swd = pd.read_csv(os.path.join(OUT, "samewindow_diag.csv"))
        sw_sent = " Same-window vetting: " + "; ".join(
            "peak %d real S=%.1f vs same-window shuffle S max %.1f (total-star density ratio strip/sidebands %.2f; %d Roman-sample sources in strip)"
            % (int(r["peak_rank"]), float(r["S_samewindow_real_recomputed"]), float(r["shuffle_S_samewindow_max"]),
               float(r["total_density_ratio_strip_vs_sidebands"]), int(r["n_roman_sample_in_strip"]))
            for _, r in swd.iterrows()) + ". A peak whose same-window shuffle score reaches its real score has no demonstrated PM-position correlation at that window and is refuted as a stream in vetting (diagnostic added after QC, can only demote; see Amendment A4)."
    roman_txt = roman_txt + sw_sent
    if len(pos) and "NGC6791" in list(pos["cluster"]):
        grow = pos[pos["cluster"] == "NGC6791"].iloc[0]
        dists = []
        if len(cand):
            for _, cr in cand.iterrows():
                if float(cr["centre_dec"]) < 40.0:
                    dists.append(np.hypot(float(cr["centre_ra"]) - float(grow["ra"]),
                                          float(cr["centre_dec"]) - float(grow["dec"])))
        roman_txt += (" Known-object identification: the southern gate-passing peaks (centres Dec<+40 deg) "
                      "lie %.2f-%.2f deg from "
                      "NGC 6791 (SIMBAD open cluster OpC at RA %.5f, Dec %+.5f), and the maximum-S window "
                      "within 0.3 deg of that centre has S=%.1f, identifying the southern peaks with the "
                      "known cluster and its extended halo, not a new stream. Centre SIMBAD cones returned "
                      "the 2000-row cap, so cluster flagging from cone lists alone is truncated; the "
                      "identification rests on the SIMBAD name query for NGC 6791 and this positive-control "
                      "coincidence"
                      % (min(dists) if dists else np.nan, max(dists) if dists else np.nan,
                         float(grow["ra"]), float(grow["dec"]), float(grow["max_S_near"])))
    simbad_status = "SIMBAD canary passed (cone at NGC 6791 SIMBAD position); cones checked" if chk.get("simbad_canary_ok") else "SIMBAD NOT CHECKED (canary failed)"
    skydex_txt = "Skydex match.py cones (60 arcsec, centre and endpoints): %s" % (
        "; ".join("peak %d %s %d match(es)" % (int(r["peak_rank"]), r["point"], int(r["n_matches"]))
                  for _, r in skydex.iterrows()) if len(skydex) else "none run")

    if claimed:
        claim_type = "candidate"
        kind = "gaia-dr4-kepler-pm-stream-candidate"
        short = "Gaia DR4 linear proper-motion stream candidate(s) in the Kepler tile passing frozen gates"
        claim = ("A frozen search for linear proper-motion streams in the Gaia DR4 Kepler-tile bulk "
                 "(%s sample stars, G<=20.0, PM S/N>=8) finds %d strip(s) passing every pre-set gate "
                 "(S>=8, N>=30, excess>=25, N/mu>=1.35, S above all five PM-shuffled control maxima "
                 "(control global max S=%s; real global max S=%s), along-track span, gap, middle-third, "
                 "PM-scatter and elongation gates), with Roman sample_1087 cross-checks passed and no "
                 "SIMBAD cluster/stream match at the centre. Candidate peak ranks: %s. No stream claim "
                 "is made beyond these gates; membership, distance and origin are not established."
                 % (format(int(audit["n_sample"]), ","), len(claimed_ranks), fnum(ctrl_max), fnum(real_max),
                    ", ".join(str(r) for r in claimed_ranks)))
    else:
        claim_type = "null-result"
        kind = "gaia-dr4-kepler-pm-stream-search-limits"
        short = "Gaia DR4 linear PM-stream search in Kepler tile: no stream passes frozen gates"
        top_txt = ""
        if top is not None:
            _gate_names = ["g_S8", "g_N30", "g_excess25", "g_ratio", "g_above_controls",
                           "g_span", "g_gap", "g_midthird", "g_pmscatter", "g_elong"]
            _fails = ", ".join(k for k in _gate_names if not bool(top.get(k, False))) or "none (see tables)"
            top_txt = (" The strongest real peak (rank %d, RA %.4f, Dec %+.4f, L=%.1f deg, W=%.1f deg, "
                       "angle %.0f deg, S=%.1f, N=%d, mu=%.1f, PM centre %.0f/%.0f mas/yr) fails: %s."
                       % (int(top["peak_rank"]), float(top["centre_ra"]), float(top["centre_dec"]),
                          float(top["L_deg"]), float(top["W_deg"]), float(top["theta_deg"]),
                          float(top["S"]), int(top["N"]), float(top["mu"]),
                          float(top["pmra_c"]), float(top["pmdec_c"]), _fails))
        claim = ("A frozen search for linear proper-motion streams in the Gaia DR4 Kepler-tile bulk "
                 "(%s sample stars from 314 cached cones, G<=20.0, PM S/N>=8, per-axis PM error<=1 mas/yr) "
                 "finds no new stream passing its pre-set gates and vetting. Strips of length 2 and 4 deg and "
                 "width 0.2 and 0.4 deg at 12 angles were scored in 4 mas/yr PM bins against adjacent "
                 "sidebands in the same PM bin (density-matched local background). The real global maximum "
                 "S=%.1f exceeds the PM-shuffled control maxima (per-realisation maxima %s; global control "
                 "max %.1f), driven by peaks on the known open cluster NGC 6791 (positive-control maximum "
                 "S=%.1f at its SIMBAD position); %d of %d member-checked suppressed peaks pass the strip "
                 "gates before vetting, and all of them fail vetting (the frozen Roman gate is not met, the "
                 "southern peaks are identified with NGC 6791, and the eastern peak's PM-box excess matches "
                 "its total-star density excess). Synthetic streams injected into a shuffled catalogue are "
                 "recovered as follows: %s. No stream claim is made beyond these gates.%s"
                 % (format(int(audit["n_sample"]), ","), real_max,
                    "/".join("%.1f" % v for v in ctrl_vals), ctrl_max,
                    float(pos.loc[pos["cluster"] == "NGC6791", "max_S_near"].iloc[0]) if len(pos) and "NGC6791" in list(pos["cluster"]) else np.nan,
                    n_cand,
                    int((qc["S"] >= 6.5).sum()) if len(qc) else 0, inj_txt, top_txt))

    figs = []
    for name, label in [
        ("fig1_sky_map.png", "Kepler tile Gaia DR4 sample density (tangent plane) with the top PM-stream strip peaks overlaid; white circled points are members of the top-3 peaks; red strips have S>=8"),
        ("fig2_real_vs_controls.png", "Maximum strip score per configuration: real (black) against five PM-shuffled controls with identical search; dashed red line is the frozen candidate gate S=8"),
        ("fig3_pmplane_injections.png", "Left: top-peak members (red) in the proper-motion plane against the bulk sample density, red box = search PM bin. Right: synthetic-stream recovery fraction versus injected members")]:
        fn = os.path.join(OUT, "figs", name)
        srcname = name
        if os.path.exists(fn) and os.path.getsize(fn) > 140000:
            try:
                from PIL import Image
                im = Image.open(fn).convert("RGB")
                webp = fn.replace(".png", ".webp")
                im.save(webp, "WEBP", quality=82)
                srcname = os.path.basename(webp)
                fn = webp
            except Exception as e:
                print("webp conversion failed", name, e)
        figs.append((srcname, fn, label))

    summary_rows = [
        ("Sample (Gaia DR4 cached cones, read-only)",
         "%s stars after frozen cuts from %d cone files (%s raw cone rows, %d cones at the 50,000-row cap in the cached files); tile centre RA %.3f Dec %+.3f"
         % (format(int(audit["n_sample"]), ","), int(audit["n_cone_files"]), format(int(audit["n_raw_total"]), ","),
            int(audit["cones_at_50000"]), float(audit["ra0"]), float(audit["dec0"])),
         "cuts: 12<=G<=20.0, per-axis PM error<=1.0 mas/yr, PM S/N>=8, mu>=2 mas/yr, ruwe<=1.4; deduped by source_id; canaries: live ESA TAP canaries attempted with back-off in audit.json (%s); cone-45 COUNT spot-check %s; predecessor canaries for this cache on disk passed (kepxp4 verdict PASS, kepgaia4new Sirius PASS)" % (
             "passed" if audit.get("canary", {}).get("sirius_ok") else "FAILED live (ESA Temporarily unavailable, Amendment A2; predecessor canaries used, live canary NOT CHECKED)",
             "performed" if audit.get("cone45_tap_count") else "NOT CHECKED (TAP down, Amendment A2)")),
        ("Real vs PM-shuffled controls (identical search)",
         "real global max S=%.1f; control maxima %s (global %.1f)"
         % (real_max, "/".join("%.1f" % v for v in ctrl_vals), ctrl_max),
         "controls permute PM pairs within 1x1 deg strata, positions and density preserved exactly; per-window background is the mean of the two adjacent sideband strips in the same PM bin"),
        ("Peaks and frozen gates",
         "%d suppressed peaks; %d with S>=6.5 member-checked; %d pass all strip gates; %d claimed after Roman/catalogue vetting"
         % (sup_n, int((qc["S"] >= 6.5).sum()) if len(qc) else 0, n_cand, len(claimed_ranks)),
         "gates frozen before ranking: S>=8, N>=30, excess>=25, N/mu>=1.35, S above all controls, span>=0.65L, largest gap<=0.40L, middle-third>=0.18, PM MAD scatter<=2.5 mas/yr per axis, elongation>=3; see tables.txt for per-peak pass/fail"),
        ("Injections (into PM-shuffled catalogue, L=3 deg)",
         inj_txt,
         "12 simultaneous synthetic streams (cross-track sigma 0.06 deg, PM sigma 1.2 mas/yr per axis); recovery requires S>=8 within 0.2 deg perpendicular, 20 deg in angle and 3 mas/yr in PM centre"),
        ("Known-cluster positive controls",
         pos_txt,
         "compact clusters are pipeline-sensitivity checks only; expected to fail stream span/elongation gates"),
        ("Roman cross-check and catalogue checks",
         roman_txt + "; " + simbad_status + "; " + skydex_txt,
         "Roman: Gaia members propagated to 2026.83 matched to sample_1087 within 1.5 arcsec for G<=19.5 members, against +60 arcsec shifted matches; sample_1087 (>=3 detections) is a sparse subset of the Gaia bulk (30,750 vs 6.1M stars), so its matched fractions are near zero even for genuine stars and the frozen >=0.30 Roman gate fails all candidates as recorded (design flaw disclosed, gate not loosened); latent test inapplicable to Gaia-catalogue strips (stated)"),
    ]

    lines = []
    lines.append("---")
    lines.append("id: " + ID)
    lines.append("name: " + q("Kepler tile: Gaia DR4 linear proper-motion stream search and its limits"))
    lines.append("short_description: " + q(short))
    lines.append("claim: " + q(claim))
    lines.append("claim_type: " + claim_type)
    lines.append("status: candidate")
    lines.append("kind: " + kind)
    lines.append("moving: false")
    lines.append("discoverer: " + q("@pmcao, Anna Cao, Alex Cao"))
    lines.append("discovered_date: '2026-12-14'")
    lines.append("viewer: data-plot")
    lines.append("images:")
    lines.append("  cutout: null")
    lines.append("  cutout_label: null")
    lines.append("  cutouts:")
    for srcname, fn, label in figs:
        lines.append("  - src: findings/assets/%s/%s" % (ID, srcname))
        lines.append("    label: " + q(label))
    lines.append("  crosshair: false")
    lines.append("  fov_arcsec: 240")
    lines.append("  survey: auto")
    lines.append("  blink_surveys: []")
    lines.append("  scale_label: " + q("tangent-plane degrees about tile centre RA %.3f Dec %+.3f; see attached tables for strip parameters" % (float(audit["ra0"]), float(audit["dec0"]))))
    lines.append("  figure: null")
    lines.append("  figure_caption: null")
    lines.append("coords:")
    lines.append("  ra_deg: null")
    lines.append("  dec_deg: null")
    lines.append("  epoch_mjd: null")
    lines.append("identifiers:")
    lines.append("- Roman WFI program 1087")
    lines.append("- Gaia DR4 (gaiadr4.gaia_source, ESA TAP)")
    lines.append("summary_rows:")
    for lab, val, dim in summary_rows:
        lines.append("- label: " + q(lab))
        lines.append("  value: " + q(val))
        lines.append("  dim: " + q(dim))
    lines.append("credit:")
    lines.append("  observed_by: " + q("Gaia DR4 catalogue (ESA Gaia mission, gaiadr4.gaia_source via ESA TAP) for the Kepler tile; Roman WFI program 1087 sample_1087 catalogue (pm cache) for the Roman cross-check; SIMBAD Harvard TAP mirror and the Skydex index for known-object checks."))
    lines.append("  measured_by: " + q("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
    lines.append("  found_by: " + q("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
    lines.append("data:")
    lines.append("  survey: " + q("Gaia DR4 cached cones over the Roman program 1087 Kepler tile (314 pm cones, r=0.5 deg)"))
    lines.append("  release: " + q("Gaia DR4 public release (ESA TAP gaiadr4.gaia_source); Roman commissioning sample_1087 cross-check"))
    lines.append("viewer_data:")
    lines.append("  export_pill: " + q("No PM stream passes the frozen gates" if not claimed else "PM stream candidate(s) pass frozen gates; membership not established"))
    lines.append("  plot:")
    lines.append("    mode: line")
    lines.append("    x_label: " + q("Injected members along the synthetic stream"))
    lines.append("    y_label: " + q("Fraction recovered at S>=8 (catalogue level)"))
    lines.append("    y_ref: 0.5")
    lines.append("    series:")
    if len(inj):
        g = inj.groupby("N_inj")["recovered"].agg(["mean", "count"]).reset_index()
        lines.append("    - label: " + q("Injected streams (L=3 deg, sigma_cross=0.06 deg)"))
        lines.append("      color: \"#257de0\"")
        lines.append("      points:")
        for _, r in g.iterrows():
            cnt = int(r["count"])
            err = float(np.sqrt(max(r["mean"] * (1 - r["mean"]), 0.01) / max(cnt, 1)))
            lines.append("      - [%d, %.3f, %.3f]" % (int(r["N_inj"]), float(r["mean"]), err))
    else:
        lines.append("    - label: " + q("Injected streams"))
        lines.append("      color: \"#257de0\"")
        lines.append("      points:")
        lines.append("      - [0, 0.000, 0.000]")
    code_files = ["00_stepzero.py", "01_search.py", "02_peaks_qc.py", "03_inject.py",
                  "04_checks.py", "04b_samewindow.py", "05_figs.py", "06_make_entry.py", "kepstreamlib.py", "run_all.sh"]
    fig_names = [os.path.basename(fn) for _, fn, _ in figs]
    lines.append("reproduce:")
    lines.append("  command: " + q("See run_all.sh in the attached code bundle; steps in order: 00_stepzero.py (TAP canaries with back-off, cached-cone audit, frozen sample), 01_search.py (real and shuffle0-shuffle4 identical strip searches; inject mode for the injected catalogue), 03_inject.py (synthetic streams into a PM-shuffled catalogue), 02_peaks_qc.py (suppression, member QC, frozen gates, positive controls, injection recovery), 04_checks.py (Roman cross-check, Skydex match.py cones, SIMBAD Harvard TAP cones), 04b_samewindow.py (same-window shuffle vetting, Roman completeness audit), 05_figs.py, 06_make_entry.py (this entry and tables.txt). Staged files: entry %s.md; figures %s; tables tables.txt; code %s and RULES.md." % (ID, ", ".join(fig_names), ", ".join(code_files))))
    lines.append("  data_inputs: " + q("Read-only Gaia DR4 cone caches work/muse_kepxp4/gaia/cone_*.csv (314 cones) and pm tile cones work/pm/kepler1087/cones.csv; Roman sample_1087 and pm Kepler lists (read-only caches); SIMBAD Harvard TAP (read-only, canary-gated); Skydex index via code/skydex/match.py. No bulk TAP re-query: only canary and spot-check queries with back-off."))
    lines.append("---")
    lines.append("")
    lines.append("## What was searched")
    lines.append("")
    lines.append("Gaia DR4 sources in the Roman program 1087 Kepler tile, from the 314 cached pm cones (r=0.5 deg) in "
                 "work/muse_kepxp4/gaia/cone_*.csv, merged read-only and deduped by source_id. Those cone fetches were "
                 "refetched uncapped after the ESA TAP 50,000-row MAXREC truncation was found in an earlier cache "
                 "(per-cone counts and any 50,000-row cones are audited in the tables). This agent's own live "
                 "canaries (Sirius cone, 2-arcsec round-trip, cone-45 COUNT spot-check, with back-off) were "
                 "attempted first: %s Frozen sample cuts: 12<=G<=20.0, per-axis "
                 % ("they passed." if audit.get("canary", {}).get("sirius_ok") else
                    "the ESA TAP service was down on 2026-12-14 (Temporarily unavailable page on every attempt), "
                    "so the live canary and the cone-45 spot-check are NOT CHECKED; per dated Amendment A2 in the "
                    "attached rules the cached cones were used only because the predecessor canaries for this exact "
                    "cache pass on disk (muse_kepxp4 verdict PASS including a 2-arcsec round-trip hit; "
                    "muse_kepgaia4new Sirius CONTROL PASS), and no bulk TAP query was made. ") +
                 "proper-motion error <=1.0 mas/yr, total PM S/N>=8, mu>=2 mas/yr, RUWE<=1.4. The search scores "
                 "spatial strips (length 2 and 4 deg, width 0.2 and 0.4 deg, 12 angles) inside 4 mas/yr proper-motion "
                 "bins, against the two adjacent sideband strips in the same PM bin as the local density-matched "
                 "background, with a footprint occupancy mask. Rules, gates, controls and injections were frozen in "
                 "RULES.md before any strip ranking; the method adapts muse_streams (strip statistic, sidebands, "
                 "controls) and muse_movinggroups (PM-space grouping hygiene, Kepler dedupe) to Gaia DR4 bulk PMs "
                 "and elongated strips, a scope neither covers. Wave-12 muse_kepstreams has no folders on disk and "
                 "no Kepler-tile DR4 stream product exists in the Skydex index (dedup recorded in RULES.md).")
    lines.append("")
    lines.append("## Real against controls")
    lines.append("")
    lines.append("Real global maximum S=%.1f. Five PM-shuffled controls (PM pairs permuted within 1x1 deg strata; "
                 "positions and density preserved exactly) give maxima %s. A candidate must exceed every control "
                 "maximum and pass all other frozen gates (S>=8, N>=30, excess>=25, N/mu>=1.35, along-track span "
                 ">=0.65L, largest gap <=0.40L, middle-third fraction >=0.18, per-axis PM MAD scatter <=2.5 mas/yr, "
                 "elongation >=3). %d suppressed peaks were found, %d with S>=6.5 were member-checked, and %d passed "
                 "the strip gates before vetting. %s Positive controls (known tile clusters NGC 6791, NGC 6811, "
                 "NGC 6819): %s."
                 % (real_max, "/".join("%.1f" % v for v in ctrl_vals), sup_n,
                    int((qc["S"] >= 6.5).sum()) if len(qc) else 0, n_cand,
                    ("Claimed after vetting: peak ranks %s." % ", ".join(str(r) for r in claimed_ranks)) if claimed
                    else "All five fail vetting below (the frozen Roman gate is not met; the southern peaks are identified with the known cluster NGC 6791; the eastern peak's PM-box excess matches its total-star density excess and its same-window shuffle score nearly reaches its real score), so no stream is claimed and failing peaks are diagnostics in tables.txt.",
                    pos_txt))
    lines.append("")
    lines.append("## Roman cross-check and catalogue checks")
    lines.append("")
    lines.append(roman_txt + ". " + skydex_txt + ". " + simbad_status +
                 " (query date and per-point outcomes in tables.txt). The latent/predecessor test is inapplicable "
                 "here: candidates rest on Gaia catalogue proper motions over the full tile and, for the Roman "
                 "check, on multi-detection Roman catalogue sources (>=3 detections in sample_1087), not on a "
                 "single exposure or visit; this is stated rather than claimed as a PASS. Pixel stamps were not "
                 "downloaded; the Roman check is catalogue-level (positions and detection counts), which is the "
                 "frozen design for this Gaia-PM search.")
    lines.append("")
    lines.append("## Sensitivity (injections)")
    lines.append("")
    lines.append("Twelve synthetic streams (L=3 deg, cross-track sigma 0.06 deg, PM sigma 1.2 mas/yr per axis) were "
                 "injected simultaneously into a PM-shuffled catalogue and searched identically: " + inj_txt +
                 ". Injected stars carry catalogue errors copied from a template star; magnitudes are not remodelled. "
                 "Recovery is flat with injected number within these small counts, so chance association with "
                 "background peaks above threshold cannot be excluded as the recovery mechanism for most trials "
                 "and no clean surface-density limit is claimed. Recovery is therefore a catalogue-level "
                 "sensitivity statement for PM-coherent strips of this geometry in this bulk sample, not a "
                 "completeness claim for any real stream population.")
    lines.append("")
    lines.append("## What was not checked")
    lines.append("")
    lines.append("- Faint streams whose members fall below G=20.0, have PM errors >1 mas/yr, or share the bulk PM "
                 "centre so densely that a 4 mas/yr bin is background-dominated, are outside the stated sensitivity.")
    lines.append("- Distances, ages, membership beyond PM+strip coherence, and stream origin are not measured here.")
    lines.append("- SIMBAD checks are cone listings from the Harvard TAP mirror, canary-gated; other stream "
                 "catalogues were not queried directly. Skydex checks use the on-disk index version recorded in "
                 "tables.txt.")
    lines.append("- Gaia DR4 cone-cache completeness is audited per cone in tables.txt (including any cone at the "
                 "50,000-row cap and the cone-45 spot-check); density-matched sidebands and PM shuffles preserve "
                 "the cached spatial density whatever its origin, but a stream lying exactly in a cache hole "
                 "would be missed and is not claimed as excluded.")
    lines.append("")

    entry = "\n".join(lines)
    with open(os.path.join(SDIR, ID + ".md"), "w") as f:
        f.write(entry)
    for srcname, fn, _lab in figs:
        import shutil
        shutil.copy(fn, os.path.join(SDIR, srcname))

    # tables.txt bundle
    parts = []
    def add(title, obj):
        parts.append("### %s\n%s" % (title, obj if isinstance(obj, str) else obj.to_string(index=False)))
    add("audit.json", json.dumps(audit, indent=1))
    add("search_summaries.json", json.dumps(summaries, indent=1))
    cc = os.path.join(OUT, "cone_counts.csv")
    if os.path.exists(cc):
        d = pd.read_csv(cc)
        add("cone_counts_summary.csv", "n_cones=%d cones_at_50000=%d total_raw=%d total_after_cuts=%d\nmax_raw_cone=%d" % (
            len(d), int(d["n_at_50000"].sum()), int(d["n_raw"].sum()), int(d["n_cuts"].sum()), int(d["n_raw"].max())))
    if len(qc):
        cols = [c for c in ["peak_rank", "centre_ra", "centre_dec", "theta_deg", "L_deg", "W_deg",
                            "pmra_c", "pmdec_c", "N", "mu", "S", "n_members", "span_frac", "max_gap_frac",
                            "mid_third_frac", "elong", "pm_scatter_ra", "pm_scatter_dec", "all_gates"]
                if c in qc.columns]
        add("peaks_qc_top25.csv", qc.sort_values("S", ascending=False).head(25)[cols])
    if len(pos):
        add("positive_controls.csv", pos)
    if len(inj):
        add("injection_recovery.csv", inj)
    if len(roman):
        add("roman_checks.csv", roman)
    swp = os.path.join(OUT, "samewindow_diag.csv")
    if os.path.exists(swp):
        add("samewindow_diag.csv", pd.read_csv(swp))
    if len(simbad):
        add("simbad_summary.csv", simbad.to_string(index=False)[:12000])
    if len(skydex):
        add("skydex_summary.csv", skydex)
    try:
        add("skydex_index_VERSION.txt", open("work/skydex_index/VERSION.txt").read().strip())
    except Exception as e:
        add("skydex_index_VERSION.txt", "not read: %r" % e)
    add("checks_status.json", json.dumps(chk, indent=1))
    with open(os.path.join(SDIR, "tables.txt"), "w") as f:
        f.write("\n\n".join(parts) + "\n")
    print("entry written", os.path.join(SDIR, ID + ".md"), "claimed=", claimed, flush=True)
    print("short_description len", len(short), flush=True)


if __name__ == "__main__":
    main()
