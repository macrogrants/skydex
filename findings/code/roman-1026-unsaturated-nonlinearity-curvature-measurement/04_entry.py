import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd

W = "work/muse_1026nonlin"
ID = "roman-1026-unsaturated-nonlinearity-curvature-measurement"
S = f"skydex/muse_1026nonlin/{ID}"
os.makedirs(S, exist_ok=True)

cal = pd.read_csv(f"{W}/calibration.csv").iloc[0]
pooled = pd.read_csv(f"{W}/curvature_pooled.csv").iloc[0]
cells = pd.read_csv(f"{W}/curvature_perdet.csv") if os.path.exists(f"{W}/curvature_perdet.csv") else pd.DataFrame()
ctrl = pd.read_csv(f"{W}/controls.csv")
planted = pd.read_csv(f"{W}/planted.csv")
diag = pd.read_csv(f"{W}/bright_excess_diag.csv").iloc[0]
tiers = pd.read_csv(f"{W}/tiers.csv")
H = pd.read_parquet(f"{W}/units.parquet")
nmeas = int(cells.measurable.sum()) if len(cells) and "measurable" in cells else 0
nflag = int(cells.flag_signal.sum()) if len(cells) and "flag_signal" in cells else 0

def cq(name):
    s = ctrl[ctrl.ctrl == name]
    return float(s.q.values[0]) if len(s) and np.isfinite(s.q.values[0]) else np.nan

q = float(pooled.q); qsd = float(pooled.q_scramble_sd)
terc_b, terc_m, terc_r = cq("C3b_blue"), cq("C3b_mid"), cq("C3b_red")
q_cubic, q_anchor, q_aper = cq("C3a_cubic"), cq("C8_anchor_only"), cq("C10_aper08")
terc_ok = all(np.isfinite([terc_b, terc_m, terc_r])) and (np.sign(terc_b) == np.sign(q)) and (np.sign(terc_m) == np.sign(q)) and (np.sign(terc_r) == np.sign(q))
anchor_ok = np.isfinite(q_anchor) and abs(q_anchor) < 0.5 * abs(q)
scr_ok = abs(q) > 3 * qsd and abs(q) > float(pooled.q_scramble_p99abs)
attributed = bool(scr_ok and terc_ok and anchor_ok)
plant_pass = int(planted[planted.sign != "zero"].pass_band.sum())
plant_n = int((planted.sign != "zero").sum())
diag_excess = float(diag.excess_18_19) if np.isfinite(diag.excess_18_19) else np.nan
diag_se = float(diag.se) if np.isfinite(diag.se) else np.nan

def tierbin(lo):
    r = tiers[tiers.bin_lo == lo]
    if not len(r): return "no units"
    r = r.iloc[0]
    return f"n={int(r.n)}, bit-2-clear {int(r.n_sat0)}"
tier_str = "; ".join(f"predicted [{int(r.bin_lo)},{int(r.bin_hi)}): {tierbin(int(r.bin_lo))}" for r in tiers.itertuples() if 16 <= r.bin_lo <= 20)

attrib_sentence = (
    "Under the pre-stated attribution guard (colour terciles share the pooled sign and the anchor-only self-null is under half the pooled q), "
    "the curvature IS in the detector-attributed category as frozen"
    if attributed else
    "Under the pre-stated attribution guard the curvature is NOT attributed to detector counts: it is reported as residual-relation (Gaia-to-Roman SED/transform) curvature, exactly the failure mode the guard was frozen to catch"
)
batch_line = f"batch_count: {nmeas}\n" if nmeas >= 2 else ""

claim = (
    "Measurement only; no new source is claimed. Program 1026 is a single 101.19905 s F146 exposure "
    "(2026-10-23, 18 detectors), so this unsaturated nonlinearity measurement is cross-sectional within "
    "that one exposure (epoch controls are not feasible and are stated as such, not dropped silently). "
    "Bit-2-clear (unsaturated-tier) Level-4 catalogue psf_flux detections were matched by this task to "
    "propagated Gaia DR4 cone positions (G below 20, separation at most 0.10 arcsec, Gaia-neighbour "
    f"isolation beyond 2.5 arcsec), giving {len(H)} headline units from {H.source_id.nunique()} Gaia sources "
    "across all 18 detectors. A Gaia calibration with the G slope fixed at 1, (mag_obs - G) = a + b*(BP-RP) "
    "+ c2*(BP-RP)^2, fitted only on faint-anchor units with G in [17,20] (regressor-side, never the bright end), "
    "gives predicted magnitudes and residuals r = mag_obs - mag_pred (logR = -0.4r in dex). Pooled over detectors "
    f"in the fit domain mag_pred [18,21), the quadratic curvature is q={q:+.4f} mag per mag^2 (200-permutation "
    f"scramble SD {qsd:.4f}, exceedance {float(pooled.exceed):.3f}), beta={float(pooled.beta):+.4f}, amplitude "
    f"A={float(pooled.A):+.4f} mag, flux-slope k={float(pooled.k_pooled):+.5f} dex per unit xF, n={int(pooled.n)} units. "
    + (f"{nflag} of {nmeas} measurable per-detector cells pass the frozen scramble, split-half and cubic-colour rule. "
       if nmeas > 0 else
       "No per-detector cell meets the frozen measurability rule (at least 100 domain units per detector), so per-detector q values are tabled with counts only and no per-detector cell is flagged. ")
    +
    f"{attrib_sentence}: colour-tercile q values (blue/mid/red) are {terc_b:+.4f}/{terc_m:+.4f}/{terc_r:+.4f}, "
    f"the anchor-only self-null q is {q_anchor:+.4f}, the cubic-colour refit q is {q_cubic:+.4f} and the aper08 "
    f"second-estimator q is {q_aper:+.4f}. Differential logR by predicted-mag bin (reference [19,20)) and per-detector "
    "values are in the tables. A planted curvature injected into the residuals is recovered within the frozen band in "
    f"{plant_pass} of {plant_n} sign cases, and a faint-end linear diagnostic gives a bright-bin [18,19) excess of "
    f"{diag_excess:+.4f} +/- {diag_se:.4f} mag (positive would mean bright-end flux suppression). Saturation tiers per "
    f"predicted-mag bin are {tier_str}; the saturated regime itself is the muse_1026brightflux measurement at pixel level "
    "and is out of scope here except as those tier counts. No extrapolation brightward of the populated unsaturated "
    "baseline is claimed."
)
short = "Program 1026 single-exposure unsaturated Roman vs Gaia residual curvature; permutation and colour controls"
assert len(short) <= 120, len(short)
calstr = (f"a={float(cal.a):+.3f} b={float(cal.b):+.3f} c2={float(cal.c2):+.3f}, n_anchor={int(cal.n_anchor)}, "
          f"inliers={int(cal.n_inlier)}, RMS={float(cal.rms):.3f} mag, MAD={float(cal.mad):.3f} mag, colour [{float(cal.colour_lo):.2f},{float(cal.colour_hi):.2f}]")
pooledstr = (f"q={q:+.4f} (scramble SD {qsd:.4f}), beta={float(pooled.beta):+.4f}, A={float(pooled.A):+.4f} mag, "
             f"k={float(pooled.k_pooled):+.5f} dex/xF, n={int(pooled.n)}, domain mag_pred [18,21), spread {float(pooled.spread):.2f} mag")

entry = f"""---
id: {ID}
name: "Program 1026 unsaturated nonlinearity curvature measurement: residual curvature of Roman catalogue fluxes vs Gaia-predicted fluxes in the single F146 exposure"
short_description: "{short}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: unsaturated-nonlinearity-curvature-measurement
{batch_line}moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/{ID}/fig2_q_perdet.png
    label: "Quadratic curvature q per detector (program 1026, domain predicted mag [18,21)); bars are 200-permutation scramble standard deviations for measurable cells"
  - src: findings/assets/{ID}/fig3_controls.png
    label: "Control q values (permutation, split-half, cubic colour, colour terciles, anchor sensitivity, separation hygiene, isolation dropped, anchor self-null, detector parity, aper08) vs the primary pooled q"
  - src: findings/assets/{ID}/fig4_planted_diag.png
    label: "Planted-curvature recovery through the identical fit (left) and the faint-end linear bright-bin excess diagnostic (right)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_pooled_bins.png
  figure_caption: "Median logR of unsaturated units vs predicted F146 magnitude, pooled over the 18 detectors in the single program 1026 exposure; the [19,20) bin is the differential reference"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 (single F146 exposure r0102601001001001001_0001, 101.19905 s, 2026-10-23)
- Gaia DR4 cone (G below 20) cached by muse_1026brightflux, positions propagated to the 2026 epoch
- Distinct from muse_1026brightflux (saturated pixel-level flux recovery, same exposure)
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026, public products via STScI MAST; on-disk Level-4 catalogue and cached Gaia DR4 cone read-only"
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
  - path: findings/code/{ID}/run_all.sh
    label: "Gated pipeline in order (load gate wait at 40, never start at 48, one worker)"
  - path: findings/code/{ID}/gated_run.py
    label: "Load-gated launcher (nice -n 19 ionice -c3, single-threaded numeric environment)"
  - path: findings/code/{ID}/00_audit.py
    label: "Counts and schema audit only, before the rules were frozen"
  - path: findings/code/{ID}/01_build.py
    label: "Own catalogue to Gaia matching and the frozen sample cuts (single-exposure units)"
  - path: findings/code/{ID}/02_measure.py
    label: "Faint-anchor Gaia calibration, differential logR bins, curvature fits, controls C1-C11, planted test and diagnostic"
  - path: findings/code/{ID}/03_figs.py
    label: "The four figures in this entry"
  - path: findings/code/{ID}/04_entry.py
    label: "This entry and the tables bundle, numbers read from the measured tables"
  - path: findings/code/{ID}/RULES.md
    label: "Frozen dated rules and any amendments"
  - path: findings/code/{ID}/HANDOFF.md
    label: "Agent handover note for this measurement"
  - path: findings/code/{ID}/tables.txt
    label: "Audit, build log, calibration, tiers, binned medians, curvature pooled and per detector, controls, planted test, diagnostic and summary numbers"
  - path: findings/assets/{ID}/fig1_pooled_bins.png
    label: "Pooled median logR vs predicted magnitude (viewer figure)"
  - path: findings/assets/{ID}/fig2_q_perdet.png
    label: "Curvature q per detector with scramble standard deviations"
  - path: findings/assets/{ID}/fig3_controls.png
    label: "Control q values and the colour-tercile split"
  - path: findings/assets/{ID}/fig4_planted_diag.png
    label: "Planted recovery and bright-bin excess diagnostic"
  data_inputs: "On-disk cached products read-only: the program 1026 Level-4 catalogue built by muse_1026brightflux (work/muse_1026brightflux/results/catalogue_1026.parquet) and its Gaia DR4 cone with propagated positions (gaia_matched.csv, G below 20). This task did its own catalogue to Gaia matching from those inputs. No new downloads; no external queries."
summary_rows:
- label: "Sample"
  value: "{len(H)} headline unsaturated units from {H.source_id.nunique()} Gaia sources (1026 single F146 exposure, 18 detectors)"
  dim: "One detection per (source, detector) by construction; bit-2-flagged units are saturation tiers only"
- label: "Pooled curvature"
  value: "{pooledstr}"
  dim: "Quadratic q in predicted mag over [18,21) with 200-permutation scramble standard deviation"
- label: "Calibration"
  value: "{calstr}"
  dim: "Faint-anchor (G 17-20) quadratic colour fit, G slope fixed at 1"
- label: "Controls and attribution"
  value: "Terciles {terc_b:+.4f}/{terc_m:+.4f}/{terc_r:+.4f}; anchor-only q {q_anchor:+.4f}; cubic q {q_cubic:+.4f}; aper08 q {q_aper:+.4f}; planted {plant_pass}/{plant_n} in band"
  dim: "Colour-split caveat and anchor self-null decide detector vs SED-relation attribution under the frozen guard"
- label: "Frozen-rule flags"
  value: "{(str(nflag) + ' of ' + str(nmeas) + ' measurable detector cells pass scramble, split-half and cubic-colour tests') if nmeas > 0 else '0 measurable detector cells (per-detector n below 100); none flagged'}"
  dim: "Per-cell values in the tables bundle"
---

## Evidence

Dedup first (2026-12-14, before freezing): this task is program 1026 only, its single F146 exposure. muse_nonlindeep covers deep fields 1049/1062/1084, muse_kepnonlin the 1087 tile, muse_bulgenonlin bulge 1054, muse_1007nonlin program 1007, muse_1043nonlin program 1043; none covers 1026. muse_1026brightflux measures saturated pixel-level flux recovery in this same exposure; this entry measures the unsaturated catalogue regime only (bit-2-clear detections in the headline; saturation tiers tabled), so the two are disjoint by construction. Rules were frozen in the attached RULES.md before any residual or predicted magnitude was computed (audit counts only before freezing).

## Measured

- **Sample.** Own matching here of the sibling-built Level-4 catalogue (160795 rows) to the cached Gaia DR4 cone (39672 sources, G below 20, propagated positions), frozen cuts (flux S/N over 20, not extended, sharpness 0.4 to 1.3, 20 px edge margin, catalogue neighbour beyond 1 arcsec, separation at most 0.10 arcsec, no other Gaia source within 2.5 arcsec, non-variable headline), one unit per (source, detector). The catalogue has no psf_flags or nn_distance columns; the neighbour distance was computed here and the absence is stated, not invented around.
- **Calibration.** {calstr}. The G slope is fixed at exactly 1 and the anchor is the regressor-side faint set G in [17,20], avoiding the dependent-variable truncation that invalidated earlier sibling first runs. Audit bit fractions (before freezing) showed bit-2-clear detections exist almost only at measured mag above about 18.5 in this exposure, so the measurable curvature is within the populated unsaturated baseline, differential to the [19,20) reference bin; no bright-end extrapolation is claimed.
- **Curvature.** {pooledstr}. Binned differential logR medians pooled and per detector, saturation tiers, and per-detector q are in the tables bundle. Saturation tiers by predicted-mag bin: {tier_str}.
- **Controls.** Permutation of the residuals themselves (200 reps, within detector strata pooled; C1 — shuffling the predicted flux would be mechanically invalid and was not used), star split-half by source-id bit 7 (C2), cubic-colour refit and colour terciles (C3), anchor sensitivity to G in [18,20] (C4; degenerate in this sample because every headline unit already has G in [18,20], so the C4 anchor set is identical to the primary set), separation hygiene at 0.05 arcsec and the loose sample (C5; likewise degenerate at 0.05 arcsec because the maximum headline separation is 0.021 arcsec, while the loose sample contains a single unit before the domain cut), isolation dropped (C6), planted curvature of both signs plus a zero plant (C7: {plant_pass} of {plant_n} in the frozen band), anchor-only self-null (C8), detector-parity split (C9b), aper08 second estimator (C10). The colour-split caveat is pre-stated: if the colour terciles disagreed in sign (they are {terc_b:+.4f}/{terc_m:+.4f}/{terc_r:+.4f} against pooled {q:+.4f}), the curvature would be reported as residual-relation curvature, not detector nonlinearity; {attrib_sentence}.
- **Diagnostic.** A linear fit to the faint units (predicted mag [19,21)) extrapolated to the bright domain bin [18,19) gives an excess of {diag_excess:+.4f} +/- {diag_se:.4f} mag there (positive would mean bright-end flux suppression), with a 200-resample bootstrap standard error that refits the faint line.

## Limits

Single exposure, single filter (F146), single exposure time (101.19905 s): epoch-stability and exposure-time-scaling controls are NOT feasible here and are stated as such; the detector-parity split is a labelled replacement replication, not an epoch control. The Gaia cone ends at G below 20, so there is no fainter anchor and the anchor G in [17,20] is most of the headline sample itself. Bit-2-clear units populate almost only predicted mag above about 18 (tier counts in the tables), so bright-end curvature in the saturated tier is a sensitivity limit here, not a measurement; the pixel-level saturated recovery is the muse_1026brightflux entry. Gaia mean fluxes average over variability between the Gaia and Roman epochs (variable-flagged sources excluded from the headline and counted). The BP-RP quadratic is an empirical SED proxy. Catalogue psf_flux is the Level-4 pipeline product: a pipeline flux-estimator bias versus brightness would be indistinguishable from detector gain here. Pixel level was not used (catalogue measurement only). No source is claimed, so no latent-image test applies; no external queries were made.
"""

open(f"{S}/{ID}.md", "w").write(entry)
parts = []
for name in ["audit.txt", "build_log.txt", "calibration.csv", "tiers.csv", "bins_pooled.csv",
             "bins_perdet.csv", "curvature_pooled.csv", "curvature_perdet.csv",
             "controls.csv", "planted.csv", "bright_excess_diag.csv", "summary_numbers.txt"]:
    p = f"{W}/{name}"
    if os.path.exists(p):
        parts.append(f"### {name}\n" + open(p).read())
parts.append("### RULES.md\n" + open(f"{W}/RULES.md").read())
if os.path.exists(f"{W}/HANDOFF.md"):
    parts.append("### HANDOFF.md\n" + open(f"{W}/HANDOFF.md").read())
open(f"{S}/tables.txt", "w").write("\n".join(parts))
print("entry written", len(entry), "short", len(short), "batch_nmeas", nmeas, "flags", nflag, "attributed", attributed, "planted", plant_pass, "/", plant_n)
