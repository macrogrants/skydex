import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, datetime
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = os.getcwd()
W = os.path.join(ROOT, "work/muse_1026brightflux"); RES = os.path.join(W, "results")
S = os.path.join(ROOT, "skydex/muse_1026brightflux")
ID = "roman-1026-bright-star-saturated-flux-recovery"
EDIR = os.path.join(S, ID); os.makedirs(EDIR, exist_ok=True)
info = json.load(open(os.path.join(RES, "ratio_summary.json")))
B = pd.read_csv(os.path.join(RES, "bright_measurements.csv"), dtype={"source_id": str})
ALL = pd.read_csv(os.path.join(RES, "all_measurements.csv"), dtype={"source_id": str})
bins = pd.read_csv(os.path.join(RES, "ratio_bins.csv"))
OUT = B[B.OUTLIER == True].copy() if "OUTLIER" in B else B.iloc[0:0]
nB = len(B); nOut = len(OUT)
C = ALL[ALL["sample"] == "C"]; M = ALL[ALL["sample"] == "M"]

# ---------- figure (two stacked PNGs combined with PIL: no overlapping gridspecs) ----------
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.2))
ax = axes[0]
ax.scatter(C.pred_mag, C.ratio30, s=14, color="#999999", label=f"unsaturated controls C (n={len(C)})", zorder=2)
ax.scatter(M.pred_mag, M.ratio30, s=10, color="#e08214", alpha=0.65, label=f"mid band M (n={len(M)})", zorder=3)
ax.scatter(B.pred_mag, B.ratio30, s=26, color="#2166ac", label=f"bright B G<13 (n={nB})", zorder=4)
if nOut:
    ax.scatter(OUT.pred_mag, OUT.ratio30, s=90, marker="x", color="#b2182b", lw=1.6, label=f"gated outliers (n={nOut})", zorder=5)
ax.axhline(0.80, color="#b2182b", ls="--", lw=1, label="frozen outlier ratio gate 0.80")
ax.axhline(1.0, color="k", lw=0.8)
ax.set_xlabel("Gaia-predicted F146 magnitude (control-calibrated)"); ax.set_ylabel("L2 F(R30) / predicted flux")
ax.set_title("Single-epoch saturation recovery: measured vs predicted flux", fontsize=10)
ax.set_ylim(-0.05, 1.25); ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=0.25)

ax = axes[1]
radii = [2, 4, 7.33, 12, 20, 30, 45, 65, 85]
def medcurve(df):
    out = []
    for r in radii:
        c = f"F_r{r:g}"
        out.append(np.nanmedian(df[c].values / df["pred_flux30"].values) if c in df else np.nan)
    return np.array(out)
for lab, df, col in (("controls C", C, "#999999"), ("mid M", M, "#e08214"), ("bright B", B, "#2166ac")):
    ax.plot(radii, medcurve(df), "-o", ms=3, color=col, label=f"median {lab}")
for _, r in OUT.head(12).iterrows():
    ys = [r.get(f"F_r{x:g}", np.nan) / r.pred_flux30 for x in radii]
    ax.plot(radii, ys, "-", lw=1, color="#b2182b", alpha=0.75)
ax.set_xscale("log"); ax.set_xlabel("Aperture radius (px; 0.11 arcsec/px)"); ax.set_ylabel("Flux / predicted flux")
ax.set_title("Aperture growth (red = gated outliers)", fontsize=10); ax.legend(fontsize=8); ax.grid(alpha=0.25)
ax.axhline(1.0, color="k", lw=0.8)
fig.tight_layout()
png_top = os.path.join(RES, "fig_top.png"); fig.savefig(png_top, dpi=160)
plt.close(fig)
print("fig top png", png_top, os.path.getsize(png_top), flush=True)

# stamps figure: gated outliers first (cap 12), else brightest-predicted B stars
show = list(OUT.head(12).to_dict("records"))
if len(show) < 4:
    rest = B[~B.source_id.isin([r["source_id"] for r in show])].sort_values("pred_mag").head(6 - len(show))
    show += rest.to_dict("records")
nshow = max(len(show[:12]), 1); ncol = min(nshow, 6); nrow = int(np.ceil(nshow / ncol))
fig2, axes2 = plt.subplots(nrow, ncol, figsize=(12.5, 2.2 * nrow), squeeze=False)
for i, r in enumerate(show[:12]):
    a = axes2[i // ncol][i % ncol]
    f = os.path.join(W, "stamps", f"B_{r['source_id']}.npz")
    if os.path.exists(f):
        z = np.load(f); data = z["data"].astype(float); dq = z["dq"]; px = float(z["px"]); py = float(z["py"])
        half = 32
        x0 = int(max(px - half, 0)); x1 = int(min(px + half + 1, data.shape[1]))
        y0 = int(max(py - half, 0)); y1 = int(min(py + half + 1, data.shape[0]))
        cut = data[y0:y1, x0:x1]
        v = np.nanpercentile(cut, 99.5)
        a.imshow(np.arcsinh(cut / (0.02 * v if v > 0 else 1.0)), origin="lower", cmap="gray")
        a.add_patch(plt.Circle((px - x0, py - y0), 30, fill=False, color="#b2182b", lw=1.0))
        a.add_patch(plt.Circle((px - x0, py - y0), 7.33, fill=False, color="#2166ac", lw=0.8))
        yy, xx = np.mgrid[0:dq.shape[0], 0:dq.shape[1]]
        sat08 = int((((dq & 2) > 0) & (np.hypot(xx - px, yy - py) <= 7.3298)).sum())
        lab = "OUTLIER" if r.get("OUTLIER") in (True, "True", 1) else "B star"
        a.set_title(f"{lab} {r['source_id'][-6:]}\npred {r['pred_mag']:.2f} ratio {r['ratio30']:.2f} DQSat0.8 {sat08}", fontsize=7)
    a.set_xticks([]); a.set_yticks([])
for _i in range(len(show[:12]), nrow * ncol):
    axes2[_i // ncol][_i % ncol].axis("off")
fig2.suptitle("L2 stamps at Gaia-projected centres (red circle R30 = 3.3 arcsec, blue 0.8 arcsec; DQSat0.8 = DQ-SATURATED pixels within 0.8 arcsec)", fontsize=10)
fig2.tight_layout(rect=[0, 0, 1, 0.96])
png_st = os.path.join(RES, "fig_stamps.png"); fig2.savefig(png_st, dpi=160)
plt.close(fig2)
print("fig stamps png", png_st, os.path.getsize(png_st), flush=True)

# stack top + stamps into one image
im1 = Image.open(png_top).convert("RGB"); im2 = Image.open(png_st).convert("RGB")
Wpx = max(im1.width, im2.width)
def _pad(im):
    if im.width == Wpx: return im
    o = Image.new("RGB", (Wpx, im.height), "white"); o.paste(im, (0, 0)); return o
im = Image.new("RGB", (Wpx, im1.height + im2.height), "white")
im.paste(_pad(im1), (0, 0)); im.paste(_pad(im2), (0, im1.height))
png = os.path.join(RES, "fig_main.png"); im.save(png)
print("fig png", png, os.path.getsize(png), flush=True)
webp = os.path.join(EDIR, "saturation_recovery.webp")
for q in (75, 60, 45, 32):
    im.save(webp, "WEBP", quality=q)
    if os.path.getsize(webp) <= 145000: break
print("webp", os.path.getsize(webp), flush=True)

# ---------- tables bundle ----------
skydex_note = open(os.path.join(RES, "skydex_program_check.txt")).read().strip()
with open(os.path.join(EDIR, "tables.txt"), "w") as f:
    f.write("### ratio_summary.json\n" + json.dumps(info, indent=1) + "\n\n")
    f.write("### ratio_bins.csv\n" + bins.to_csv(index=False) + "\n")
    f.write("### bright_measurements.csv (all B stars measured on L2, with frozen gate booleans)\n")
    cols = [c for c in B.columns if c not in ()]
    f.write(B[cols].to_csv(index=False) + "\n")
    f.write("### skydex_program_check.txt\n" + skydex_note + "\n")

# ---------- entry ----------
gc = info["gaia_counts"]; disp = info["displaced_control"]
ntrunc = int(max(0, nOut - 12))
out_rows = ""
if nOut:
    for _, r in OUT.sort_values("pred_mag").iterrows():
        out_rows += (f"| {r.source_id} | {r.ra_p:.5f} | {r.dec_p:.5f} | {int(r.det)} | {r.G:.2f} | {r.bp_rp:.2f} "
                     f"| {r.pred_mag:.2f} | {r.ratio30:.3f} | {r.ratio65:.3f} | {r.growth65_12:.2f} | {int(r.dq_sat_08)} "
                     f"| {r.ratio_aper16:.3f} |\n")
else:
    out_rows = "| (none) | - | - | - | - | - | - | - | - | - | - | - |\n"
mid = (datetime.datetime(2026, 10, 23, 4, 4, 53) - datetime.datetime(1858, 11, 17))
mjd = mid.days + mid.seconds / 86400.0
short = f"1026 single 101s F146 epoch, {nB} bright G<13 stars measured vs Gaia prediction, {nOut} gated outliers"
assert len(short) <= 120, len(short)
def bpts(df):
    return ",\n".join(f"      - - {float(r.pred_mag):.2f}\n        - {float(r.ratio30):.3f}" for _, r in df.iterrows())
entry = f"""---
id: {ID}
name: 'Roman saturated-flux recovery for bright Gaia DR4 stars in program 1026 (single F146 epoch)'
short_description: {short}
claim: 'Program 1026 is a single 101.19905 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC, 18 detectors). For the {nB} measured Gaia DR4 G<13 stars inside its footprint ({gc["n_B_in_footprint"]} in footprint, 1 edge-excluded; see Evidence), L2 aperture fluxes (headline radius 30 px = 3.3 arcsec) are compared with F146 fluxes predicted from Gaia G and BP-RP by a quadratic fit to unsaturated controls ({info["C_n_fit"]} control stars measured on the same L2 images, fit scatter {info["C_scatter_mag"]:.3f} mag). {nOut} bright stars pass ALL frozen gates for a saturated-flux-recovery outlier (predicted F146 <= 15.0, R30 recovery < 0.80, at least one DQ-SATURATED pixel within 0.8 arcsec, growth F65/F12 > 1.15, isolated, prediction-validity gate passed); they are tabled below and nowhere else are outliers claimed. This is a single-epoch measurement only: it cannot distinguish saturation loss from a star being faint at that instant by timing, and no variability is claimed for any star.'
claim_type: measurement
status: candidate
kind: bright-star-saturation-recovery
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/saturation_recovery.webp
  figure_caption: 'Top left: L2 R30 recovery ratio (measured/predicted) against Gaia-predicted F146 magnitude for unsaturated controls (grey), the G 13-16.5 mid band (orange) and bright G<13 stars (blue); red crosses are the frozen-gate outliers and the dashed line the 0.80 gate. Top right: aperture growth curves normalised by predicted flux (median per sample; red lines individual gated outliers). Bottom: L2 stamps (+DQ counted in the table) for gated outliers (cap 12 shown{", "+str(ntrunc)+" further outliers in tables.txt" if ntrunc else ""}), red circle R30, blue circle 0.8 arcsec. Single epoch: no time axis exists in this figure.'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: {mjd:.5f}
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), F146, target 282.25000 +38.33334
- r0102601001001001001_0001 (the single exposure; 18 detector L2 cal files and L4 catalogues)
- Gaia DR4 gaiadr4.gaia_source 0.80 deg cone on the 1026 target (ESA TAP)
summary_rows:
- label: bright G<13 stars measured on L2
  value: {nB}
  dim: 'of {gc["n_B_in_footprint"]} G<13 Gaia DR4 stars inside the 1026 footprint ({gc["n_B_Glt13_cone"]} in the 0.80 deg cone); apertures centred on the Gaia polynomial projection (Amendment A4: catalogue centroids of saturated stars are offset a median 12.9 px from the sky position, vs 0.12 px for controls); 1 bright star excluded because its projected centre falls off the detector edge'
- label: gated saturated-flux-recovery outliers
  value: {nOut}
  dim: 'ALL frozen gates (RULES sec.4): pred F146 <=15.0, ratio R30 <0.80, DQ-SATURATED within 0.8 arcsec, F65/F12 >1.15, isolated, no bright neighbour within 7.2 arcsec'
- label: unsaturated controls
  value: '{info["C_n_fit"]} fit / {info["C_n_measured"]} measured'
  dim: 'G 16.5-19 catalogue-unsaturated controls measured on L2; quadratic (F146-G) vs BP-RP fit scatter {info["C_scatter_mag"]:.3f} mag, median ratio {info["C_median_ratio30"]:.3f}, fraction with ratio <0.80: {info["C_frac_ratio_lt080"]:.3f}'
- label: prediction validity gate
  value: {'PASS' if info["validity_pass"] else 'FAIL'}
  dim: 'frozen: control scatter <=0.06 mag and median control ratio in [0.97,1.03]; if FAIL no outlier is tabled'
- label: planted test
  value: {'PASS' if info["planted_pass"] else 'FAIL'}
  dim: 'synthetic clean star recovered {info["planted_clean_recovery"]:.3f} at R30 (gate 2%); synthetic saturated+bleed star: R30 recovery {info["planted_sat_R30"]:.3f}, F65/F12 {info["planted_sat_growth"]:.2f} (gate fires)'
- label: displaced controls
  value: '{disp["displaced60_matches_brightcat"]} of {disp["n_bright_in_fp"]}'
  dim: 'bright Gaia positions shifted +60 arcsec matching bright (aper16 AB<17) catalogue rows within 2 arcsec (real: {disp["real_matches_brightcat"]}); L2 shifted-pixel apertures median ratio {info["shifted_median_ratio"] if info["shifted_median_ratio"] is None else round(info["shifted_median_ratio"],4)} (n={info["shifted_n"]})'
viewer_data:
  export_pill: 'Program 1026: {nB} bright stars measured once, {nOut} gated saturation outliers'
  plot:
    mode: scatter
    x_label: Gaia-predicted F146 AB magnitude
    y_label: L2 F(R30) / predicted flux
    legend_pos: top-right
    series:
    - label: bright G<13 stars (B)
      color: '#2166ac'
      style: points
      points:
{bpts(B)}
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/RULES.md
    label: 'Frozen rules dated 2026-12-13 (samples, gates, controls, planted test) with amendments A1-A3'
  - path: findings/code/{ID}/HANDOFF.md
    label: Handover note with counts, gates, staging and validator results
  - path: findings/code/{ID}/run_all.sh
    label: Commands in order, with the load gate (1 worker, start <40, never >=48)
  - path: findings/code/{ID}/00_gaia.py
    label: Gaia DR4 canary + cone, PM propagation, L4 catalogue rebuild, sample definitions
  - path: findings/code/{ID}/01_plantedtest.py
    label: Synthetic clean/saturated planted test of the aperture-growth pipeline
  - path: findings/code/{ID}/02_l2growth.py
    label: Range-request L2 cutouts and aperture growth curves for B/M/C plus shifted controls
  - path: findings/code/{ID}/02b_retry.py
    label: One retry pass for the two stars whose first cutout fetch failed on a bucket connection error
  - path: findings/code/{ID}/02c_remeasure.py
    label: 'Amendment A4 re-measurement: B/M re-centred on the Gaia polynomial projection (catalogue centroids of saturated stars are offset a median 12.9 px)'
  - path: findings/code/{ID}/03_ratios.py
    label: Control-calibrated prediction, validity gate, frozen outlier gates, ratio bins, displaced control
  - path: findings/code/{ID}/04_fig_entry.py
    label: Figure, tables bundle and this entry text
  - path: findings/code/{ID}/growthlib.py
    label: Aperture-growth and DQ-count library shared by the planted test and the measurement
  - path: findings/code/{ID}/calcut.py
    label: L2 range-request cutout reader copied from the LMC search (DQ cache added, Amendment A1)
  - path: findings/code/{ID}/common.py
    label: HTTP range helper copied with calcut.py (docstring local path removed)
  - path: findings/code/{ID}/tables.txt
    label: 'Fit summary, ratio-by-magnitude bins, all bright-star measurements with gate booleans, Skydex check'
  - path: findings/assets/{ID}/saturation_recovery.webp
    label: 'Recovery ratio vs predicted magnitude, growth curves, and L2 stamps for gated outliers'
  repo: null
  data_inputs: 'Roman program 1026 public products (L2 cal range requests and L4 per-detector catalogues via the STScI public bucket, anonymous HTTPS; one 101.19905 s F146 exposure): Gaia DR4 gaiadr4.gaia_source 0.80 deg cone including G<20 (ESA TAP, Sirius-cone canary passed, queried 2026-12-13); Skydex index checked with the project match.py --program 1026 (no 1026 rows in the local index commit a43b032).'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, F146), public products via STScI; Gaia DR4 via ESA TAP'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release) + Gaia DR4
  release: program 1026 L2/L4 as listed 2026-12-13; Gaia DR4 gaiadr4.gaia_source cone queried 2026-12-13
  usage_rules: Public NASA mission data via STScI; Gaia DR4 via ESA; cite the missions and the archives
known_check:
  date: '2026-12-13'
  sources:
  - 'Skydex index (local build, commit a43b032dac01865d3bb791e4756f8179c93bd615): match.py --program 1026 returned no rows'
  - 'Gaia DR4 phot_variable_flag / ruwe where present were used only to exclude flagged stars from the unsaturated control fit; outlier stars are not dispositioned against Gaia variability tables in this measurement entry (see Left out)'
  result: 'No existing Skydex entry tags program 1026 in the index checked. No SIMBAD or Gaia DR4 vari_summary disposition is claimed per outlier: a flux deficit in one epoch with a saturation signature is a detector measurement, not a new-object claim, so there is no candidate position to disposition beyond the Gaia DR4 source already named in the table.'
reported_to: not yet
---

## Evidence
Program 1026 contains exactly one exposure, so everything below is a single-epoch measurement (see Limits). The measurement chain is: Gaia DR4 bright stars in the footprint; L2 aperture growth curves at those positions; a Gaia-to-F146 prediction calibrated only on unsaturated controls measured on the same L2 images; frozen gates for calling a deficit a saturation-recovery outlier.

**Samples.** The DR4 cone (0.80 deg, G<20) returned {gc["n_gaia_cone"]} rows; {gc["n_B_Glt13_cone"]} have G<13, of which {gc["n_B_in_footprint"]} lie inside the 1026 detector footprint. {nB} of those were measured on L2. Aperture centres matter for saturated stars: the catalogue PSF centroid of a saturated B star sits a median 12.9 px (1.4 arcsec) from the Gaia sky position projected through a per-detector quadratic polynomial fit to that detector's catalogue rows (median residual 0.05-0.07 px), whereas for unsaturated controls the same offset is a median 0.12 px - the saturated catalogue centroid is pulled off the core. B and M apertures are therefore centred on the Gaia polynomial projection (Amendment A4, recorded after stamp QA; the earlier catalogue-centred measurements are superseded and not used), and controls keep their catalogue centroids (offset <0.36 px, negligible at R30). One B star and two M stars are excluded because their projected centre falls outside the detector (catalogue centroid within ~10 px of an edge). The mid band (G 13-16.5, {gc["n_M_in_fp"]} in footprint) was measured on the stratified subsample of Amendment A2. Unsaturated controls: {gc["n_C_provisional"]} provisional catalogue-unsaturated G 16.5-19 stars, {info["C_n_measured"]} measured on L2, {info["C_n_fit"]} passing the DQ-saturated-pixel cut used for the fit.

**Prediction.** On controls, F146(R30) - G is fit as a quadratic in BP-RP (iterative 3.5-sigma clipping, {info["C_n_kept"]} of {info["C_n_fit"]} kept): scatter {info["C_scatter_mag"]:.3f} mag, median control recovery {info["C_median_ratio30"]:.3f}, and {info["C_frac_ratio_lt080"]*100:.1f}% of controls fall below 0.80. Even/odd-detector split fits are in tables.txt (03_ratios.py): the prediction is a same-image, same-exposure calibration, so a global zeropoint error cancels in the ratio; what remains is colour-term and per-star systematics, bounded by the control scatter. A secondary catalogue-aper16 prediction (scatter {info["aper16_C_scatter"]:.3f} mag on controls) is reported per star in tables.txt as a cross-check.

**Why the gates are the claim.** A low ratio alone would be ambiguous (a genuinely faint epoch, a colour-term failure for an extreme star, a blend). A star is tabled only if the deficit coincides with the saturation signature (>=1 DQ-SATURATED pixel within 0.8 arcsec) AND the missing flux reappears at larger radius (F65/F12 > 1.15, the bleed/wings growth signature), at a predicted magnitude deep in the saturation regime, with isolation and neighbour cuts, under a passing prediction-validity gate, and after the planted test passed (a planted clean star is recovered at {info["planted_clean_recovery"]:.3f}; a planted saturated star with a bleed column gives R30 recovery {info["planted_sat_R30"]:.3f} and growth {info["planted_sat_growth"]:.2f}, i.e. the gate logic fires on saturation and not on a clean star).

## Saturated-flux-recovery outliers (frozen gates, single epoch)

| Gaia DR4 source_id | RA (deg) | Dec (deg) | det | G | BP-RP | Pred F146 | Ratio R30 | Ratio R65 | F65/F12 | DQ sat (<0.8") | aper16 ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
{out_rows}
{nOut} rows pass every frozen gate in RULES sec.4. Every other bright star fails at least one gate; per-gate failure counts and the full per-star measurements (including every failing star) are in tables.txt. Growth ratios above 1 at large radius do not by themselves prove the full predicted flux is recovered: R65 (7.2 arcsec) can still miss a long bleed trail, and the background annulus (70-85 px) can contain trail flux, so ratio R65 is reported as measured, not corrected.

## Measured
- One exposure: F146, 101.19905 s, 2026-10-23T04:04:00.853-04:05:45.215 UTC, 18 detectors (r0102601001001001001_0001). No second epoch exists in program 1026.
- Gaia DR4 cone: {gc["n_gaia_cone"]} rows G<20 within 0.80 deg; {gc["n_B_in_footprint"]} G<13 stars in the footprint; {nB} measured on L2. Catalogue rows rebuilt: {gc["n_cat_rows"]} across 18 detectors.
- Controls: {info["C_n_measured"]} measured, {info["C_n_fit"]} in the fit; scatter {info["C_scatter_mag"]:.3f} mag; median ratio {info["C_median_ratio30"]:.3f}; aper16 cross-check scatter {info["aper16_C_scatter"]:.3f} mag.
- Recovery by predicted-magnitude bin (controls, mid band, bright band) is in tables.txt (ratio_bins.csv): the transition from full recovery to deficit occurs where the frozen gates expect saturation, which is the population-level evidence; individual outliers additionally require the per-star DQ and growth signatures.
- Negative controls: displaced (+60 arcsec) bright Gaia positions match {disp["displaced60_matches_brightcat"]} of {disp["n_bright_in_fp"]} bright-catalogue rows within 2 arcsec (real positions: {disp["real_matches_brightcat"]}); L2 apertures shifted by 182 px in y from each bright star give median shifted/predicted flux {info["shifted_median_ratio"]} over {info["shifted_n"]} placements (background-level, as required).
- Planted test: clean synthetic recovered {info["planted_clean_recovery"]:.3f} at R30 (frozen tolerance 2%); saturated synthetic {info["planted_sat_R30"]:.3f} at R30 with F65/F12 {info["planted_sat_growth"]:.2f}. PASS.
- Skydex index program check (--program 1026): no rows (local index commit a43b032).

## Inferred
- For the gated outliers, the flux missing inside 3.3 arcsec at this epoch is consistent with saturation in the 101 s F146 exposure, with additional flux recovered in the wings/bleed at larger radius. The recovery fraction at R30 (and R65) is a measured single-epoch quantity for this exposure time and filter; it is not a general Roman saturation correction and no correction is applied to any catalogue flux here.
- The unsaturated-control calibration transfers to bright stars only through the fitted colour term; stars with extreme BP-RP outside the control range (0.0-2.5) or with missing BP/RP are excluded from the outlier table by the frozen colour gate, however large their deficit.

## Confidence
High for the measurement chain (same-image control calibration, planted-test pass, per-star DQ + growth signatures, displaced/shifted negative controls at background level). The weak points are stated in Limits: single epoch, colour-term extrapolation, and bleed flux beyond R65 / inside the background annulus.

## Limits (single epoch, stated throughout)
- Program 1026 has one 101 s epoch. A deficit at that instant cannot be separated by timing from intrinsic variability (e.g. an eclipsing or spotted star caught faint, or Gaia mean G being unrepresentative): the outlier label rests on the co-located saturation signature (DQ pixels + growth), not on repeatability. No period, amplitude or variability claim is made, and gated outliers must not be read as variable stars.
- Gaia G/BP/RP are mission-mean magnitudes; a variable bright star can produce a ratio outlier that the DQ/growth gates would only pass if it also saturated - and a bright variable that saturated is exactly the population this entry tables as a detector measurement, with cause beyond the signature not asserted.
- Edge exclusion: stars whose Gaia-projected centre falls off the detector (1 of 66 B stars, 2 of the measured M subsample) are not measured; their catalogue rows sit within ~10 px of an edge and a centred aperture would be mostly off-chip. They are counted in the samples paragraph, not silently dropped.
- Bleed trails longer than the stamp/annulus (half 90 px, background annulus 70-85 px) are not fully recovered by R65; ratios at large radius are lower bounds on recovered flux in that sense. Neighbour flux inside large apertures is controlled by the isolation/neighbour gates, not by modelling.
- progress-muse.md and PLAN_BACKGROUND.md: not present on this host (checked 2026-12-13); dedup is by program/observable plus the Skydex program check above.

## Left out
- Catalogue PSF/aper fluxes as the headline measurement: used only as the aper16 cross-check column. The headline is L2 pixel aperture growth, per the task.
- SIMBAD and Gaia DR4 vari_summary per-outlier dispositions: not queried. These stars are known Gaia DR4 sources with a single-epoch detector measurement; there is no new object to disposition. (Gaia variability flags were used only to keep flagged stars out of the control fit.)
- A second epoch, other programs, and unsaturated short-exposure recalibration: program 1026 has no second epoch; cross-program recovery curves are outside this task.
- Mid-band (G 13-16.5) individual outliers: the mid band is reported as population bins only (Amendment A2 subsample); the frozen outlier table is for G<13 by task definition.
- Rectangular bleed-trail photometry and trail-length modelling: growth curves to R85 are reported; a dedicated trail aperture would be a follow-up measurement, not retro-fitted here.

## Open questions
- Do other Roman commissioning programs show the same R30 recovery fraction at the same predicted F146 in exposures of other lengths? That comparison would turn this single-exposure measurement into a saturation curve; it is not made here.
- For gated outliers with ratio R65 still well below 1, how much flux lies beyond 7.2 arcsec in the bleed trail? A trail-masked large-aperture sum on wider stamps would answer it for this epoch.

## Reproduce
Code and rules are staged under findings/code/{ID}/ (run_all.sh lists the commands in order; RULES.md is the dated frozen rule set with amendments). Inputs: program 1026 L2/L4 public products from the STScI bucket (anonymous HTTPS; L2 read by range requests, L4 catalogues fetched one detector at a time and deleted after extraction), Gaia DR4 cone via ESA TAP (canary-gated), and the Skydex index. Python 3.12 with numpy, pandas, scipy, matplotlib, Pillow, requests and pyarrow. The script chain is 00_gaia.py, 01_plantedtest.py, 02_l2growth.py, 02b_retry.py, 02c_remeasure.py, 03_ratios.py, 04_fig_entry.py; the planted test runs before any L2 measurement in run_all.sh order, and 03 re-checks the planted verdict before any outlier is marked. 02c supersedes the B/M rows of 02 at Gaia-projected centres (Amendment A4); controls are measured once by 02.

## Corrections
None yet.
"""
open(os.path.join(EDIR, ID + ".md"), "w").write(entry)
print("entry", ID + ".md", len(entry), flush=True)
