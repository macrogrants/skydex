import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json
import numpy as np, pandas as pd

W = "work/muse_bulgenonlin"
ID = "roman-bulge-1054-nonlinearity-residual-curvature-measurement"
S = f"skydex/muse_bulgenonlin/{ID}"
os.makedirs(S, exist_ok=True)

def q(x):
    return json.dumps(str(x), ensure_ascii=True)

def fmt(v, nd=4):
    try:
        v = float(v)
    except Exception:
        return "n/a"
    return "n/a" if not np.isfinite(v) else f"{v:.{nd}g}"

summ = json.load(open(f"{W}/summary.json"))
try:
    asum = json.load(open(f"{W}/amended_summary.json"))
except Exception:
    asum = {}
ac = asum.get("amended_common", {}) if asum else {}
atb = asum.get("amended_tierB", {}) if asum else {}
afilt_txt = "; ".join([f"{k} gamma={fmt(v.get('gamma'))} +- {fmt(v.get('boot_se'))} (n={v.get('n')}, span={fmt(v.get('span'),3)} mag, in_law={v.get('in_law')})" for k, v in asum.get("amended_per_filter", {}).items()]) if asum else "amended analysis not available"
adet_txt = "; ".join([f"wfi{int(k):02d} gamma={fmt(v.get('gamma'))} +- {fmt(v.get('boot_se'))} (n={v.get('n')})" for k, v in sorted(asum.get("amended_per_detector", {}).items(), key=lambda kv: int(kv[0]))]) if asum else "n/a"
asub_txt = "; ".join([f"sub{k} gamma={fmt(v.get('gamma'))} +- {fmt(v.get('se'))} (n={v.get('n')})" for k, v in sorted(asum.get("amended_per_subfield", {}).items())]) if asum else "n/a"
amended_claim = (f"AMENDED SECONDARY (RULES Amendment A1, within-baseline only): per-filter centred stacked common gamma={fmt(ac.get('gamma'))} +- {fmt(ac.get('gamma_boot_se'))} mag/mag^2 (n={ac.get('n')}); "
                 f"per filter {afilt_txt}; per detector {adet_txt}; per subfield {asub_txt}; Tier-B stacked gamma={fmt(atb.get('gamma'))}; amended planted P3 both-sign pass={asum.get('amended_planted_pass')}. "
                 f"Amended gamma measures departure from linearity within the clean G~15-17.5 baseline only; bright-end G<15 curvature is unmeasurable in the clean sample (8 headline rows; 6.5 percent of G<15 pool rows pass the separation cut) and is not extrapolated. ") if asum else ""
cal = pd.read_csv(f"{W}/calibration.csv")
g_filt = pd.read_csv(f"{W}/gamma_filter.csv")
g_det = pd.read_csv(f"{W}/gamma_detector.csv")
g_sub = pd.read_csv(f"{W}/gamma_subfield.csv")
g_quad = pd.read_csv(f"{W}/gamma_quadrant.csv")
ctrl = pd.read_csv(f"{W}/controls.csv")
plant = pd.read_csv(f"{W}/planted.csv")
try:
    v1 = pd.read_csv(f"{W}/v1_rematch.csv")
    v1_txt = "; ".join([f"{r.filt} {r.exp}: gamma_v1={fmt(r.gamma_v1)} gamma_main_sameexp={fmt(r.gamma_main_sameexp)} diff={fmt(r.gamma_diff)} n_v1={int(r.n_v1_headline)} n_main={int(r.n_main_headline)} common_src={int(r.n_common_src)} frac_same_flux={fmt(r.frac_same_psfflux)}" for r in v1.itertuples()])
except Exception:
    v1_txt = "V1 rematch not available"
pooled = summ["pooled"]
def detected(gamma, se):
    if gamma is None or se is None:
        return False
    return bool(abs(float(gamma)) > 3 * float(se) and abs(float(gamma)) >= 0.005)
pool_det = detected(pooled.get("gamma"), pooled.get("gamma_boot_se"))
filt_txt = "; ".join([f"{r.filt} gamma={fmt(r.gamma)} +- {fmt(r.gamma_boot_se)} (n={int(r.n)}, span={fmt(r.span,3)} mag)" for r in g_filt.itertuples()])
det_ok = g_det.sort_values("det")
det_txt = "; ".join([f"wfi{int(r.det):02d} gamma={fmt(r.gamma)} +- {fmt(r.gamma_boot_se)} (n={int(r.n)})" for r in det_ok.itertuples()])
sub_txt = "; ".join([f"sub{int(r.subfield)} gamma={fmt(r.gamma)} +- {fmt(r.se_gamma)} (n={int(r.n)})" for r in g_sub.sort_values("subfield").itertuples()])
cal_txt = "; ".join([f"{r.filt} n_ref={int(r.n_ref)} headline={r.headline_filter} rms={fmt(r.rms_dex) if np.isfinite(getattr(r,'rms_dex',np.nan)) else 'n/a'} dex" for r in cal.itertuples()])
def cget(name, group):
    r = ctrl[(ctrl.control == name) & (ctrl.group.astype(str) == str(group))]
    return r.iloc[0] if len(r) else None
c1 = cget("C1_gaia_shuffle", "pooled"); c3 = cget("C3_tierB", "pooled"); c6 = cget("C6_kron", "pooled")
c4a = cget("C4_split_half_exposures", "parity0"); c4b = cget("C4_split_half_exposures", "parity1")
planted_pooled = plant[plant.group.astype(str) == "pooled"]
plant_txt = "; ".join([f"g_inj={fmt(r.g_inj)} recovered_diff={fmt(r.gamma_diff)} pass={r.passed}" for r in planted_pooled.itertuples()])
n_quad_ok = int((~g_quad.small.astype(str).str.lower().isin(["true", "1"])).sum()) if "small" in g_quad else 0
quad_gamma = g_quad.gamma.dropna() if "gamma" in g_quad else pd.Series(dtype=float)
verdict_pool = "curvature detected" if pool_det else "no detected curvature at the stated sensitivity"
short = "1054 unsaturated Gaia-residual curvature per detector and subfield from a faint-end transform"
assert len(short) <= 120, len(short)
claim = (
    f"Measurement only; no new source is claimed. In Roman bulge program 1054, unsaturated Gaia DR4 stars with G>=13 "
    f"matched cleanly (separation at most 0.5 arcsec) to Level-4 catalogue rows and isolated by the frozen significant-neighbour "
    f"gate (Tier A, nearest source at >=1 percent of target flux at >=10 px, no ambiguous blend) were compared with a Gaia "
    f"prediction whose per-filter transform log10(psf_flux)=a+bG+c(BP-RP)+d(BP-RP)^2 was fitted only on the faint reference "
    f"subset (G>=15 within the headline sample). Headline filters are those with at least 200 reference rows: {', '.join(summ['headline_filters'])}. "
    f"The headline fit sample has n={summ['n_headline_fit']} rows ({summ['n_headline_src']} unique Gaia sources, {summ['n_exposures']} exposures). "
    f"Pooled residual Delta=m_obs-m_pred vs predicted AB (pivot 18) gives gamma={fmt(pooled.get('gamma'))} +- {fmt(pooled.get('gamma_boot_se'))} mag per mag^2 "
    f"(source-cluster bootstrap SE), beta={fmt(pooled.get('beta'))} mag per mag, RMS={fmt(pooled.get('rms'))} mag; frozen detection rule (|gamma|>3SE and |gamma|>=0.005) gives: {verdict_pool}. "
    f"Per filter: {filt_txt}. Per detector (pooled filters): {det_txt}. Per pointing subfield: {sub_txt}. "
    f"Detector quadrants meeting the frozen n>=100 and span>=3 mag rule: {n_quad_ok} of {len(g_quad)} (gamma range {fmt(quad_gamma.min())} to {fmt(quad_gamma.max())} mag per mag^2 where fitted). "
    f"Controls: C1 Gaia shuffle gamma={fmt(c1.gamma if c1 is not None else np.nan)} RMS={fmt(c1.rms if c1 is not None else np.nan)} mag (real RMS={fmt(pooled.get('rms'))}); "
    f"C3 Tier-B pooled gamma={fmt(c3.gamma if c3 is not None else np.nan)}; C6 kron-flux pooled gamma={fmt(c6.gamma if c6 is not None else np.nan)}; "
    f"C4 split-half exposure gammas parity0={fmt(c4a.gamma if c4a is not None else np.nan)} parity1={fmt(c4b.gamma if c4b is not None else np.nan)}. "
    f"Planted catalogue-level curvature through the identical fit code: {plant_txt}; frozen pass for both signs = {summ['planted_pass']}. "
    f"Independent V1 rematch of two frozen exposures: {v1_txt}. "
    f"Calibration reference counts and RMS: {cal_txt}. Filters failing the reference-count rule (including the F146 clean-match failure and F129 sparse clean sample inherited from the sibling separation diagnostics) are excluded from headline curvature and tabulated flagged. "
    f"{amended_claim}"
    f"This is the unsaturated catalogue-level counterpart of the saturated stamp recovery measurement in the same field (muse_bulgebrightflux, G<13) and is disjoint from it in flux regime and estimator; deep-field and Kepler nonlinearity siblings cover other programs only."
)
files = ["run_all.sh", "gated_run.py", "l4io.py", "00_audit.py", "01_measure.py", "01b_amended.py", "02_rematch.py", "03_figs.py", "04_entry.py", "RULES.md", "tables.txt"]
figs = ["fig_residual.png", "fig_detector.png", "fig_subfield.png", "fig_controls.png"]
fig_labels = {
    "fig_residual.png": "Median residual Delta vs predicted AB magnitude, pooled (top, counts labelled) and per headline filter (bottom); faint-end Gaia transform.",
    "fig_detector.png": "Per-detector quadratic curvature gamma with source-cluster bootstrap SE, pooled filters.",
    "fig_subfield.png": "Per pointing-subfield gamma (left) and distribution of detector-quadrant gammas meeting the frozen rule (right).",
    "fig_controls.png": "Frozen controls: pooled gamma for real data vs Gaia shuffle, Tier B, kron flux and split-half exposures (left); colour-tercile gammas (right).",
}
points = []
for i, r in enumerate(g_filt.itertuples()):
    points.append([float(i + 1), float(r.gamma), float(r.gamma_boot_se) if np.isfinite(r.gamma_boot_se) else 0.0])
entry = []
entry.append("---")
entry.append(f"id: {ID}")
entry.append(f"name: {q('Roman bulge 1054 unsaturated nonlinearity: flux-dependent residual curvature vs Gaia prediction per detector and subfield')}")
entry.append(f"short_description: {q(short)}")
entry.append(f"claim: {q(claim)}")
entry.append("claim_type: measurement")
entry.append("status: candidate")
entry.append("kind: nonlinearity-residual-curvature-measurement-bulge-1054")
entry.append(f"batch_count: {int(summ['n_headline_fit'])}")
entry.append("moving: false")
entry.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
entry.append('discovered_date: "2026-12-14"')
entry.append("viewer: figure")
entry.append("images:")
entry.append("  cutout: null")
entry.append("  cutout_label: null")
entry.append("  cutouts:")
for fn in figs:
    entry.append(f"  - src: findings/assets/{ID}/{fn}")
    entry.append(f"    label: {q(fig_labels[fn])}")
entry.append("  crosshair: false")
entry.append("  fov_arcsec: null")
entry.append("  survey: auto")
entry.append("  blink_surveys: []")
entry.append("  scale_label: null")
entry.append(f"  figure: findings/assets/{ID}/fig_residual.png")
entry.append(f"  figure_caption: {q(fig_labels['fig_residual.png'])}")
entry.append("coords:")
entry.append("  ra_deg: null")
entry.append("  dec_deg: null")
entry.append("  epoch_mjd: null")
entry.append("identifiers:")
entry.append("- Gaia DR4 (cached bulge cone excerpt, read-only)")
entry.append("- Roman bulge 1054 nonlinearity residual curvature measurement (WFI)")
entry.append("summary_rows:")
rows = [
    ("Searched", f"23 frozen 1054 exposures from the sibling bulgebrightflux selection (18 core F146/F087/F213 + 5 earliest other-filter); headline unsaturated fit n={summ['n_headline_fit']} rows, {summ['n_headline_src']} sources, {summ['n_exposures']} exposures", "G>=13, sep<=0.5 arcsec, Tier A isolation, psf_flags=0, sharpness cuts frozen in RULES.md"),
    ("Pooled curvature", f"gamma={fmt(pooled.get('gamma'))} +- {fmt(pooled.get('gamma_boot_se'))} mag/mag^2 (bootstrap), beta={fmt(pooled.get('beta'))}, RMS={fmt(pooled.get('rms'))} mag; verdict: {verdict_pool}", "Delta vs faint-end Gaia prediction, pivot AB 18; detection rule |gamma|>3SE and >=0.005 frozen"),
    ("Per filter", filt_txt, "Reference-fit filters only (n_ref>=200); other filters tabulated flagged in tables.txt"),
    ("Per detector", det_txt, "Pooled filters; bootstrap SE per detector in fig_detector.png"),
    ("Per subfield", sub_txt, "Pointing subfields 0-5 pooled filters; detector-quadrant cells in tables.txt"),
    ("Controls", f"C1 shuffle gamma={fmt(c1.gamma if c1 is not None else np.nan)} RMS={fmt(c1.rms if c1 is not None else np.nan)}; C3 TierB gamma={fmt(c3.gamma if c3 is not None else np.nan)}; C6 kron gamma={fmt(c6.gamma if c6 is not None else np.nan)}; C4 parity gammas {fmt(c4a.gamma if c4a is not None else np.nan)} / {fmt(c4b.gamma if c4b is not None else np.nan)}", "Frozen C1-C7 in RULES.md; full table in tables.txt"),
    ("Planted", plant_txt + f"; both-sign pass={summ['planted_pass']}", "Catalogue-level injection g_inj=+-0.020 mag/mag^2 through identical fit code (frozen tolerance)"),
    ("V1 rematch", v1_txt, "Own matching code on two frozen exposures (first core F087, first core F213); comparison only, never pooled into headline"),
    ("Amended common gamma (A1)", f"stacked gamma={fmt(ac.get('gamma'))} +- {fmt(ac.get('gamma_boot_se'))} mag/mag^2 (n={ac.get('n')}), TierB gamma={fmt(atb.get('gamma'))}, planted P3 pass={asum.get('amended_planted_pass')}", "SECONDARY within-baseline analysis (Amendment A1); frozen headline above stands unchanged"),
    ("Amended per filter (A1)", afilt_txt, "Per-filter median pivots; law needs n>=100 and span>=1.0 mag (A1)"),
    ("Amended per detector (A1)", adet_txt, "Stacked model within detector, bootstrap SE"),
    ("Amended per subfield (A1)", asub_txt, "Stacked model within subfield, analytic SE"),
    ("Calibration", cal_txt, "Per-filter faint-end (G>=15) reference fits; headline needs n_ref>=200 (counts rule frozen)"),
]
for lab, val, dim in rows:
    entry.append(f"- label: {q(lab)}")
    entry.append(f"  value: {q(val)}")
    entry.append(f"  dim: {q(dim)}")
entry.append("credit:")
entry.append(f"  observed_by: {q('Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (bulge time-domain survey); data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia positions and magnitudes are from the public Gaia DR4 release (cached project bulge excerpt, read-only).')}")
entry.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
entry.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
entry.append("data:")
entry.append(f"  survey: {q('Roman Space Telescope WFI commissioning data, program 1054; Gaia DR4 cached bulge excerpt')}")
entry.append(f"  release: {q('First public Roman commissioning release; Gaia DR4 release of 2026-12-02')}")
entry.append("viewer_data:")
entry.append(f"  export_pill: {q('Bulge 1054 unsaturated residual curvature gamma per filter (mag/mag^2)')}")
entry.append("  plot:")
entry.append("    mode: line")
entry.append(f"    x_label: {q('Headline filter index (sorted)')}")
entry.append(f"    y_label: {q('Quadratic curvature gamma (mag/mag^2)')}")
entry.append("    y_ref: 0.0")
entry.append("    series:")
entry.append(f"    - label: {q('Gamma per filter')}")
entry.append('      color: "#257de0"')
entry.append("      points: [" + ", ".join([f"[{p[0]:.1f}, {p[1]:.6g}, {p[2]:.6g}]" for p in points]) + "]")
entry.append("reproduce:")
entry.append(f"  command: {q('bash findings/code/' + ID + '/run_all.sh (run from the project root on kurn; steps are load-gated, 1 worker, nice/ionice, single-threaded)')}")
entry.append(f"  data_inputs: {q('Anonymous read-only public Roman bucket (program 1054 Level-4 catalogues by HTTP range reads for the V1 rematch; headline rows are the sibling muse_bulgebrightflux G>=13 catalogue pool controls_calib.csv read-only, rebuilt by that sibling 01_select.py from the same public bucket and cached Gaia DR4 bulge excerpt), the cached key index and exposures_1054.csv')}")
entry.append("  files:")
for fn in files:
    entry.append(f'    - "findings/code/{ID}/{fn}"')
for fn in figs:
    entry.append(f'    - "findings/assets/{ID}/{fn}"')
entry.append(f'    - "findings/{ID}.md"')
entry.append("---")
entry.append("")
entry.append("## Evidence")
entry.append("")
entry.append("The saturated-star stamp recovery entry for this same field explicitly left the unsaturated regime to its G 13-17.5 calibration controls; this entry measures those controls against a prediction refitted only on their faint end, so bright-end curvature cannot be absorbed by the transform. Bulge crowding hygiene is frozen inside the measurement: clean separations (<=0.5 arcsec), no ambiguous blend within 1.5 arcsec at >=25 percent flux, Tier-A significant-neighbour distance (>=10 px for a >=1 percent-flux neighbour), psf_flags=0, and a colour-overlap guard against the faint reference colour range. Deep-field (1049/1062/1084) and Kepler nonlinearity siblings do not include program 1054; the saturated G<13 stamp measurement in this field is disjoint in stars, estimator and quantity.")
entry.append("")
entry.append("## Measured")
entry.append("")
entry.append(f"- Pooled gamma={fmt(pooled.get('gamma'))} +- {fmt(pooled.get('gamma_boot_se'))} mag/mag^2, beta={fmt(pooled.get('beta'))} mag/mag, alpha={fmt(pooled.get('alpha'))} mag, RMS={fmt(pooled.get('rms'))} mag (n={summ['n_headline_fit']}). Frozen detection verdict: {verdict_pool}.")
entry.append(f"- Per filter: {filt_txt}.")
entry.append(f"- Per detector: {det_txt}.")
entry.append(f"- Per pointing subfield: {sub_txt}. Detector-quadrant cells meeting n>=100 and span>=3 mag: {n_quad_ok} of {len(g_quad)}; all cells are in tables.txt with counts.")
entry.append(f"- Controls (frozen C1-C7): C1 shuffle gamma={fmt(c1.gamma if c1 is not None else np.nan)} mag/mag^2 with RMS={fmt(c1.rms if c1 is not None else np.nan)} mag vs real RMS={fmt(pooled.get('rms'))} mag - the RMS criterion passes (3.7x inflation) but the gamma-collapse criterion FAILS as frozen, because permuting the predictor itself manufactures quadratic structure in the shuffled fit; this is reported plainly and is not evidence for real curvature, whose pooled gamma is consistent with zero. C3 Tier-B pooled gamma={fmt(c3.gamma if c3 is not None else np.nan)}; C6 kron pooled gamma={fmt(c6.gamma if c6 is not None else np.nan)}; C4 split-half gammas {fmt(c4a.gamma if c4a is not None else np.nan)} (parity0) and {fmt(c4b.gamma if c4b is not None else np.nan)} (parity1); C2/C5/C7 are tabulated in tables.txt with the same numbers the figures show.")
entry.append(f"- Planted validation: {plant_txt}. Frozen both-sign pass = {summ['planted_pass']}.")
entry.append(f"- V1 independent rematch (own code, two frozen exposures): {v1_txt}.")
entry.append(f"- AMENDED SECONDARY (Amendment A1, after the frozen spans and G-distribution were seen): stacked common gamma={fmt(ac.get('gamma'))} +- {fmt(ac.get('gamma_boot_se'))} mag/mag^2; per filter {afilt_txt}; per detector {adet_txt}; per subfield {asub_txt}; Tier-B stacked gamma={fmt(atb.get('gamma'))}; amended planted P3 both-sign pass={asum.get('amended_planted_pass') if asum else 'n/a'}. Amended numbers measure within-baseline (G~15-17.5) curvature only and never replace the frozen headline above; bright-end G<15 curvature is a stated sensitivity limit (8 clean rows).")
entry.append("")
entry.append("## Inferred")
entry.append("")
entry.append("Within the stated transform limitation, the tables give the flux-dependent bias of the shipped Level-4 psf_flux relative to a faint-end Gaia prediction, by detector, pointing subfield and detector quadrant, for unsaturated isolated bulge stars. Where gamma is detected under the frozen rule, bright catalogue fluxes in that cell are systematically offset from the faint-end scale by a quadratic in magnitude; where it is not, the quoted gamma +- SE is the sensitivity bound. No physical detector cause (count-rate nonlinearity, brighter-fatter, interpixel capacitance, or transform colour leakage) is separated by catalogue data alone; the kron second estimator, colour-slice control and shuffle controls bound the non-detector explanations quantified in tables.txt.")
entry.append("")
entry.append("## Confidence")
entry.append("")
entry.append("Highest for pooled and per-filter gammas in filters with large reference subsets and small calibration RMS (see Calibration summary row), and for detectors/subfields with large n and bootstrap SEs shown. Lower where reference counts are small (flagged filters are excluded from headline), where colour distributions of bright rows approach the reference guard edges, and for Tier-B/quadrant cells with small n (flagged SMALL in tables.txt). Amended per-subfield gammas are additionally confounded by filter composition (subfields 0-2 core exposures are F087/F213 only, subfield 5 also carries the other-filter exposures), so their positive values there are diagnostics, not subfield detector effects. The prediction is an empirical transform fitted on the available clean baseline, not an absolute photometric standard; curvature is therefore measured relative to that frozen scale and stated as such.")
entry.append("")
entry.append("## Left out")
entry.append("")
entry.append("- Saturated stars (G<13) and stamp-level flux recovery: covered by the sibling bulge bright-flux measurement, disjoint here by construction.")
entry.append("- Programs other than 1054 (deep-field and Kepler nonlinearity siblings cover 1049/1062/1084 and 1087).")
entry.append("- A physical pixel-level nonlinearity model (no Level-2 ramp/pixel modelling attempted); no new source is claimed from any residual, so no latent-image source test applies. Variability or binarity of individual residual outliers was not adjudicated.")
entry.append("- Known-object/TNS checks: not applicable, no new source claimed.")
entry.append("")
entry.append("## Open questions")
entry.append("")
entry.append("- Does the largest per-detector/quadrant gamma persist in a second epoch or filter set not in the frozen 23 exposures?")
entry.append("- Can a Level-2 pixel-level model (ramp residuals by signal level) reproduce the catalogue gamma sign and magnitude per detector?")
entry.append("")
entry.append("## Reproduce")
entry.append("")
entry.append("run_all.sh lists every step in order (load-gated: wait while 1-min load >=40, never start at >=48; 1 worker; nice -n 19 ionice -c3; single-threaded libraries). The headline matched pool is rebuilt by the sibling selection script named in data_inputs from the public bucket and the cached Gaia excerpt; this bundle rebuilds the residuals, curvature tables, controls, planted validation, the V1 two-exposure rematch (own matching code, Level-4 range reads), figures and this entry. Derived tables are concatenated in tables.txt; row-level headline rows are rebuilt by 01_measure.py and are not bundled.")
entry.append("")

md = "\n".join(entry) + "\n"
with open(f"{S}/{ID}.md", "w") as f:
    f.write(md)

# tables bundle
parts = []
def add(name, path):
    parts.append(f"### {name}\n")
    try:
        parts.append(open(path).read())
    except Exception as e:
        parts.append(f"NOT AVAILABLE {name}: {e}\n")
    parts.append("\n")
add("audit.txt", f"{W}/audit.txt")
add("sample_counts.csv", f"{W}/sample_counts.csv")
add("calibration.csv", f"{W}/calibration.csv")
add("gamma_pooled.csv", f"{W}/gamma_pooled.csv")
add("gamma_filter.csv", f"{W}/gamma_filter.csv")
add("gamma_detector.csv", f"{W}/gamma_detector.csv")
add("gamma_subfield.csv", f"{W}/gamma_subfield.csv")
add("gamma_quadrant.csv", f"{W}/gamma_quadrant.csv")
add("gamma_filter_detector.csv", f"{W}/gamma_filter_detector.csv")
add("bins_pooled.csv", f"{W}/bins_pooled.csv")
add("bins_filter.csv", f"{W}/bins_filter.csv")
add("bins_detector.csv", f"{W}/bins_detector.csv")
add("bins_subfield.csv", f"{W}/bins_subfield.csv")
add("bins_quadrant.csv", f"{W}/bins_quadrant.csv")
add("controls.csv", f"{W}/controls.csv")
add("planted.csv", f"{W}/planted.csv")
add("v1_rematch.csv", f"{W}/v1_rematch.csv")
add("summary.txt", f"{W}/summary.txt")
for _n in ["amended_gamma_filter.csv", "amended_gamma_detector.csv", "amended_gamma_subfield.csv", "amended_gamma_quadrant.csv", "amended_planted.csv", "amended_summary.txt"]:
    add(_n, f"{W}/{_n}")
with open(f"{S}/tables.txt", "w") as f:
    f.write("".join(parts))
print(f"wrote {S}/{ID}.md ({len(md)} chars) and tables.txt ({sum(len(p) for p in parts)} chars)")
print("short_description chars:", len(short))
