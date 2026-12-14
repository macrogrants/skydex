import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
D = os.path.join(ROOT, "skydex", "muse_eclipticcrosstalk") + "/"
ID = "roman-ecliptic-crosstalk-coefficients-1020-1083"
S = json.load(open(W + "summary.json"))
P = pd.read_csv(W + "pairs.csv")
pl = S.get("planted", {})
counts = S.get("counts", {})
sel = S.get("selected_exposures", [])

def famline(stratum, fam):
    f = S["strata"].get(stratum, {}).get("families", {}).get(fam, {})
    pool = S["strata"].get(stratum, {}).get("families", {}).get(fam, {}).get("pooled_within_stratum", {})
    return (f"pairs tested {f.get('n_pairs_tested', 0)}, detected {f.get('n_detected', 0)} "
            f"(pooled within stratum sensitivity: n={pool.get('n', 0)}, median {pool.get('med', float('nan')):.3e} +/- {pool.get('se', float('nan')):.3e}, shifted-control median {pool.get('med_ctrl', float('nan')):.3e})")

det_all = P[(P.subset == "all") & (P.detected.astype(bool))].sort_values(["stratum", "family", "pair"]) if len(P) else P
det_sat = P[(P.subset == "sat") & (P.detected.astype(bool))].sort_values(["stratum", "family", "pair"]) if len(P) else P
def detlist(df, cap=12):
    if len(df) == 0: return "none"
    parts = [f"{r.stratum} {r.pair} median {r.med:.3e} +/- {r.se:.3e} (n={int(r.n)})" for r in df.head(cap).itertuples()]
    s = "; ".join(parts)
    if len(df) > cap: s += f"; and {len(df)-cap} more in the pair tables"
    return s

n_det = len(det_all); n_det_sat = len(det_sat)
planted_txt = (f"planted copies recovered with median recovered/injected ratio {pl.get('med_ratio', float('nan')):.3f} "
               f"(16-84%: {pl.get('p16', float('nan')):.3f}-{pl.get('p84', float('nan')):.3f}, n={pl.get('n', 0)}, gate pass {pl.get('gate_pass', False)})")

claim = (
    f"Same-exposure electrical crosstalk coefficients measured, per exposure-time stratum and never pooled across strata, "
    f"in Roman WFI commissioning programs 1020 (120.17 s and 306.76 s) and 1083 (294.11 s). Forced Level-2 aperture photometry at the "
    f"readout-simultaneous victim positions of {counts.get('n_sources', 0)} bright isolated catalogue sources ({counts.get('n_sources_qa', 0)} pass the measured-source QA of Amendment A1) in {len(sel)} selected exposures "
    f"(3 per stratum; filters f062, f106, f158), with shifted-pixel controls at every victim, an intra-detector channel family "
    f"(same-direction and mirrored readout channels in the same row) and an inter-detector family (same, flipx, flipy and flipboth "
    f"readout positions on the other 17 detectors). Frozen per-pair detection gate (n at least 25 clean sources, median coefficient over "
    f"3 bootstrap sigmas, shifted-control median below half the victim median, raw victim sign agreement): {n_det} detected pair(s) in the "
    f"all-source analysis and {n_det_sat} in the saturated-source subset. Detected pairs (all sources): {detlist(det_all)}. "
    f"Per stratum and family: S120 INTRA {famline('S120','INTRA')}; S120 INTER {famline('S120','INTER')}; "
    f"S307 INTRA {famline('S307','INTRA')}; S307 INTER {famline('S307','INTER')}; S294 INTRA {famline('S294','INTRA')}; S294 INTER {famline('S294','INTER')}. "
    f"The planted-recovery test gives {planted_txt}. "
    + ("" if pl.get("gate_pass", False) else "Per the frozen rules the failed planted gate voids every detection claim below: the listed pairs pass the numeric gate but are reported as coefficients with errors (limits), not detections. ")
    + f"No new source is claimed; this is a detector-characterisation measurement, and pairs failing the gate are reported as coefficients "
    f"with bootstrap errors (limits at the tabulated level), not as detections. Per-pair coefficients for every tested pair are in the "
    f"bundled pair tables; pooling is within a stratum only and is labelled as a sensitivity summary."
)

lines = []
lines.append("---")
lines.append(f"id: {ID}")
lines.append("name: 'Roman WFI crosstalk coefficients in the ecliptic fields (programs 1020 and 1083), per exposure time'")
lines.append("short_description: 'Crosstalk coefficients per pair at 120/294/307 s in ecliptic 1020/1083, with shifted controls and planted recovery'")
lines.append(f"claim: '{claim}'")
lines.append("claim_type: measurement")
lines.append("status: candidate")
lines.append("kind: ecliptic-crosstalk-coefficient-measurement")
lines.append(f"batch_count: {max(int(counts.get('n_sources', 0)), 2)}")
lines.append("moving: false")
lines.append("""discoverer: '@pmcao, Anna Cao, Alex Cao'""")
lines.append("discovered_date: '2026-12-14'")
lines.append("viewer: figure")
lines.append("images:")
lines.append("  cutout: null")
lines.append("  cutout_label: null")
lines.append("  cutouts:")
lines.append(f"  - src: findings/assets/{ID}/crosstalk_stamps.png")
lines.append("    label: 'Pixel stamps for the strongest pair per stratum and family: source stamp, victim stamp at the readout-simultaneous position, and shifted control (+37,-29 px). Cyan cross = measured centre. Diagnostics at victim positions, not claimed sources.'")
lines.append("  crosshair: false")
lines.append("  fov_arcsec: null")
lines.append("  survey: auto")
lines.append("  blink_surveys: []")
lines.append("  scale_label: null")
lines.append(f"  figure: findings/assets/{ID}/crosstalk_pairs.png")
lines.append("  figure_caption: 'Per-pair median crosstalk coefficients with the frozen detection gate applied (open markers = detected pairs). Top row INTRA: median coefficient versus readout-channel separation, same-direction and mirrored channels. Bottom row INTER: versus readout-position transform on the other detectors. Columns are the three exposure-time strata (S120 120 s, S307 307 s, S294 294 s), never pooled.'")
lines.append("coords:")
lines.append("  ra_deg: null")
lines.append("  dec_deg: null")
lines.append("  epoch_mjd: null")
lines.append("identifiers:")
lines.append("- Roman WFI crosstalk coefficient measurement in programs 1020 and 1083")
lines.append("summary_rows:")
lines.append("- label: 'Searched'")
lines.append(f"  value: '{len(sel)} selected exposures (3 per stratum S120/S307/S294; filters f062/f106/f158); {counts.get('n_rows', 0)} victim measurements, {counts.get('n_clean', 0)} clean; {counts.get('n_sources', 0)} bright isolated sources, {counts.get('n_sources_qa', 0)} QA-clean'")
lines.append("  dim: 'Earliest exposure per stratum and filter in segments of at most 4 exposures; 1083 stare segments excluded by the frozen rule'")
lines.append("- label: 'Detected pairs (all sources)'")
lines.append(f"  value: '{n_det} pairs pass all four frozen gate conditions; saturated subset {n_det_sat} pairs'")
lines.append("  dim: 'Gate: n at least 25 clean, median over 3 bootstrap sigmas, shifted-control median below half the victim median, raw victim sign agreement'")
lines.append("- label: 'Planted recovery'")
lines.append(f"  value: '{planted_txt}'")
lines.append("  dim: 'Known-coefficient stamps planted at computed victim positions and recovered with the identical aperture code'")
for stratum in ("S120", "S307", "S294"):
    for fam in ("INTRA", "INTER"):
        f = S["strata"].get(stratum, {}).get("families", {}).get(fam, {})
        lines.append(f"- label: '{stratum} {fam} pairs'")
        lines.append(f"  value: 'tested {f.get('n_pairs_tested', 0)} pairs, detected {f.get('n_detected', 0)}'")
        lines.append("  dim: 'Pair tables bundled per stratum and family; pooling within a stratum only'")
lines.append("credit:")
lines.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip and stare); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'")
lines.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
lines.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
lines.append("data:")
lines.append("  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083")
lines.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
lines.append("viewer_data:")
lines.append("  export_pill: 'Ecliptic crosstalk coefficients per pair at 120/294/307 s with shifted controls; no source claimed'")
lines.append("reproduce:")
lines.append("  command: 'sh findings/code/" + ID + "/run_all.sh'")
lines.append("  files:")
files = [
    ("run_all.sh", "Commands in the order they were run"),
    ("run_gated.sh", "Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
    ("RULES.md", "Frozen dated rules (2026-12-14) written before any victim flux was measured"),
    ("loadgate.py", "Portable 1-minute-load reading for the gate"),
    ("xtalklib.py", "Integer-centre forced aperture photometry shared by the measurement and planted scripts"),
    ("01_inventory.py", "On-disk exposure audit and frozen exposure selection for programs 1020/1083"),
    ("02_select.py", "Bright isolated source selection from Level-4 catalogues of the selected exposures"),
    ("03_measure.py", "Forced Level-2 photometry at INTRA and INTER victim positions with shifted controls"),
    ("03b_planted.py", "Standalone planted-coefficient recovery test"),
    ("04_fit.py", "Per-pair coefficients with bootstrap errors, frozen detection gate, family summaries, compact pair tables"),
    ("05_fig.py", "Coefficient figure, planted figure and stamp figure"),
    ("06_entry.py", "Generator of this entry"),
    ("calio.py", "HTTP range reader for Level-2 cal images"),
    ("catread.py", "HTTP range reader for Level-4 catalogue columns"),
]
for fn, lab in files:
    lines.append(f"  - path: findings/code/{ID}/{fn}")
    lines.append(f"    label: '{lab}'")
asset_files = [
    ("crosstalk_pairs.png", "Main figure: per-pair median coefficients per stratum and family with detected pairs highlighted"),
    ("crosstalk_stamps.png", "Stamp figure: source, victim and shifted-control stamps for the strongest pair per stratum and family"),
    ("planted.png", "Planted recovery: recovered versus injected coefficients"),
    ("tables.txt", "Fit tables: family summaries, detected pairs, transform and channel-separation summaries, controls, planted result, counts"),
    ("inventory_summary.txt", "Selected exposures under the frozen rule"),
]
for stratum in ("S120", "S307", "S294"):
    for fam in ("INTRA", "INTER"):
        asset_files.append((f"pairs_{stratum}_{fam}.txt", f"Per-pair coefficients ({stratum} {fam}, all sources, n at least 10): pair, kind, channel separation, n, median, bootstrap SE, control median, raw median, detected flag"))
for fn, lab in asset_files:
    lines.append(f"  - path: findings/assets/{ID}/{fn}")
    lines.append(f"    label: '{lab}'")
lines.append("---")
lines.append("")
lines.append("## Evidence")
lines.append("")
lines.append("The only prior crosstalk work in this project is a candidate-specific veto test in program 1062 (two difference candidates checked against readout-simultaneous positions), which measured no coefficient and covered neither ecliptic program; this entry is the coefficient measurement for programs 1020 and 1083. Crosstalk here is same-exposure electrical coupling between readout channels: the detector is read through 32 channels of 128 raw columns (raw column = science column + 4, neighbouring channels in opposite directions), so a bright source pixel must also appear, scaled by the pair coefficient, at the columns read at the same instant through the other channels of the same detector (INTRA, same row, same-direction and mirrored columns) and possibly at the readout position on other detectors read at the same time (INTER, tested at the same, flipx, flipy and flipboth positions, since the mounting orientations differ). Persistence (latent charge in a later exposure at the same pixel) is a different effect, measured for these fields in the ecliptic persistence entry; nothing here re-measures it. The attached main figure shows every tested pair median per stratum and family; the stamp figure shows source, victim and shifted-control stamps for the strongest pair in each stratum and family.")
lines.append("")
lines.append("## Measured")
lines.append("")
sel_txt = "; ".join(f"{r['stratum']} {r['exp']} {r['filt']} ({float(r['exptime']):.2f} s, {r['start']})" for r in sel)
lines.append(f"- **Exposures and sources (frozen rules).** Selected exposures: {sel_txt}. Bright isolated sources (AB(kron) below 19, 60 px from edges, no brighter-than-1-percent neighbour within 12 px, at most 20 brightest per detector): {counts.get('n_sources', 0)} sources across the three strata. Victim measurements: {counts.get('n_rows', 0)} aperture measurements at readout-simultaneous positions, {counts.get('n_clean', 0)} clean (victim and used shifted apertures DQ-clean, finite fluxes). Victims with a catalogue source within 18 px, or with no eligible shifted control, were excluded before measurement.")
lines.append(f"- **Per-pair coefficients.** Median victim-minus-shifted coefficient over source flux, with 400-resample bootstrap errors, per (stratum, family, pair), for INTRA (channel pair and kind) and INTER (detector pair and transform); saturated-source subset tabulated in tables.txt. Detected pairs under the frozen four-condition gate (all sources): {detlist(det_all)}. Saturated subset detected: {detlist(det_sat, cap=6)}.")
for stratum in ("S120", "S307", "S294"):
    for fam in ("INTRA", "INTER"):
        lines.append(f"- **{stratum} {fam}.** {famline(stratum, fam)}.")
lines.append(f"- **Controls and planted recovery.** Shifted controls enter every coefficient directly (victim minus mean of the two shifted apertures); the gate additionally requires the raw shifted-control median below half the victim median. {planted_txt.capitalize()}. Transform and channel-separation summaries per stratum are in tables.txt; in particular the INTER transform summaries show whether any one readout transform carries the signal, and the INTRA separation summaries show whether coupling falls with channel distance, each within its own stratum.")
lines.append("")
lines.append("## Inferred")
lines.append("")
n_tested_all = int(((P.subset == "all") & (P.n >= 25)).sum()) if len(P) else 0
lines.append(f"A pair passing the frozen gate is a measured electrical coupling at the stated coefficient in the stated stratum: a source of measured aperture flux F on the source detector or channel produces a victim aperture signal of about median-coefficient times F at the readout-simultaneous position, in the same exposure. Pairs failing the gate carry no detection; their tabulated medians and bootstrap errors are the measurement (limits at that level for that pair). Because strata are never pooled, a coefficient measured at 120 s is not asserted at 294 or 307 s, and the saturated subset is reported separately from the all-bright-source analysis, since saturated pixels need not couple linearly with unsaturated ones. No candidate source in any other entry is re-adjudicated here; the pair tables let a reader check whether a faint feature at a readout-simultaneous position of a bright source in programs 1020/1083 is explained at the measured level for the relevant stratum, pair and brightness class. Trials factor: the gate is per-pair at about 3 sigma and {n_tested_all} pairs reach n at least 25 in the all-source analysis, so of order {0.0027*n_tested_all:.1f} gate passes are expected from the bootstrap distribution alone; the {n_det} passing pairs are therefore consistent with chance at the family level and should be read as the frozen gate output, not as established couplings, unless confirmed in independent exposures. The INTRA family is the least constrained per pair: only 34 of its pairs reach n at least 25 after QA (5 in S120, 0 in S307, 29 in S294 in the per-stratum counts in tables.txt), so INTRA per-pair sensitivity is limited to the tabulated n>=10 coefficients and the pooled-within-stratum medians.")
lines.append("")
lines.append("## Confidence")
lines.append("")
lines.append(f"Confidence in each detected pair is set by the frozen gate (clean n at least 25, median over 3 bootstrap sigmas, shifted-control and raw-sign conditions) and by the planted test ({planted_txt}), which verifies that a known coefficient planted at a computed victim position is recovered by the identical code. The main residual systematics are real sky light at victim or shifted positions (controlled by the 18 px catalogue-empty rule in the victim detector) and any readout routing not captured by the four INTER transforms or the INTRA same-row geometry (stated under Left out). Per-pair bootstrap errors are tabulated for every pair so the reader can apply a stricter gate without rerunning the measurement.")
lines.append("")
lines.append("## Left out")
lines.append("")
lines.append("- Readout routing beyond the tested geometries: INTRA assumes same-row simultaneous readout across the 32 channels; INTER tests the four cardinal readout-position transforms on other detectors. Any other routing (row offsets, channel-pair-specific timing) is not measured and would appear, if present, as undetected pairs here.")
lines.append("- The 1083 stare segments (24/48 exposures at one pointing) are excluded by the frozen segment-size rule; crosstalk is within-exposure so the strip exposures in the same stratum carry the measurement, but no stare-specific coefficient is claimed.")
lines.append("- Coefficients are aperture-scale factors (victim aper02 over source aper02); a single-pixel impulse response differing from the aperture copy is not separated, and coefficients for saturated sources are reported only in the saturated subset.")
lines.append("- The working row-level measurement table is not bundled; the scripts rebuild it from the public bucket, and the bundled per-pair tables carry every tested pair median with its error.")
lines.append("")
lines.append("## Open questions")
lines.append("")
lines.append("- Whether detected pairs (if any) are stable across the two programs at the same exposure time is untested by construction: the strata are program-specific and never pooled, so cross-program consistency can only be read off the separate tables.")
lines.append("- A pixel-level impulse-response measurement (victim pixel versus source pixel, channel by channel) could separate aperture-copy coupling from single-pixel coupling where a pair is detected.")
lines.append("- The same measurement in the deep fields (1049/1062/1084) would test exposure-time and field dependence beyond the ecliptic strata; it is not done here.")
lines.append("")
lines.append("## Reproduce")
lines.append("")
lines.append("The attached code bundle contains the dated frozen rules, the exposure audit and selection, the source selection, the Level-2 range-read victim photometry with shifted controls, the planted-coefficient recovery test, the per-pair fits with bootstrap errors and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the fit tables are in tables.txt and the per-pair coefficients in the bundled pairs tables.")
lines.append("")

open(D + ID + ".md", "w").write("\n".join(lines))
print("wrote", D + ID + ".md", "detected all:", n_det, "sat:", n_det_sat, "sources:", counts.get("n_sources", 0))
