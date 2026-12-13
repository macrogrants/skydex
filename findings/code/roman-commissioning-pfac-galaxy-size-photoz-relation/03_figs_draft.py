import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# muse_galsizesz step 03: figures + Skydex entry draft (numbers read from step-01/02 outputs only).
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = "work/muse_galsizesz"; SKY = "skydex/muse_galsizesz"
ID = "roman-commissioning-pfac-galaxy-size-photoz-relation"
import os as _os; _os.makedirs(f"{SKY}/{ID}", exist_ok=True)
summ = json.load(open(f"{OUT}/summary.json"))
cells = pd.read_csv(f"{OUT}/cells_primary.csv")
permag = pd.read_csv(f"{OUT}/slopes_per_mag_primary.csv")
S_ = summ["slopes"]; TP = summ["test_photoz"]

# --- figure 1: median r50 vs mag, per z bin (merged cells, bootstrap err bars) ---
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
for zb, sub in cells.groupby("z_bin"):
    sub = sub.sort_values("med_m")
    ax.errorbar(sub.med_m, sub.med_r50, yerr=sub.boot_se_med_r50, marker="o", capsize=3, label=f"z_phot {sub.z_lo.iloc[0]:.2f}-{sub.z_hi.iloc[0]:.2f}")
ax.axhline(0.13, color="gray", ls="--", lw=1, label="approx star locus r50~0.13")
ax.set_xlabel("median m_f158 in cell"); ax.set_ylabel("median r50_f158 (arcsec)"); ax.set_title("Median apparent size vs magnitude, by photo-z bin (Tier P)")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[1]
for mb, sub in cells.groupby("mag_bins"):
    if len(sub) < 2: continue
    sub = sub.sort_values("med_z")
    ax.errorbar(sub.med_z, sub.med_r50, yerr=sub.boot_se_med_r50, marker="s", capsize=3, label=f"m {sub.mag_lo.iloc[0]:.0f}-{sub.mag_hi.iloc[-1]:.0f}")
ax.set_xlabel("median z_phot in cell"); ax.set_ylabel("median r50_f158 (arcsec)"); ax.set_title("Median apparent size vs photo-z, by mag bin (merged cells)")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_relations.png", dpi=130); plt.close(fig)

# --- figure 2: migration matrix (test) heatmap ---
Mt = pd.read_csv(f"{OUT}/migration_test.csv", header=None, skiprows=1).to_numpy()
fig, ax = plt.subplots(figsize=(5.2, 4.2))
im = ax.imshow(Mt, cmap="Blues"); ax.set_xticks(range(4)); ax.set_xticklabels(["0.05-0.15","0.15-0.25","0.25-0.35","0.35-0.50"])
ax.set_yticks(range(4)); ax.set_yticklabels(["0.05-0.15","0.15-0.25","0.25-0.35","0.35-0.50"])
ax.set_xlabel("z_phot bin"); ax.set_ylabel("z_spec bin (DESI test, n=61)"); ax.set_title("Photo-z bin migration: held-out DESI test")
for i in range(4):
    for j in range(4): ax.text(j, i, str(Mt[i,j]), ha="center", va="center", color="white" if Mt[i,j] > Mt.max()/2 else "black")
fig.colorbar(im, ax=ax, label="count"); fig.tight_layout(); fig.savefig(f"{OUT}/fig_migration.png", dpi=130); plt.close(fig)

# webp copies <=150KB for entry
for src, dst in [(f"{OUT}/fig_relations.png", f"{SKY}/{ID}/fig_relations.webp"),
                 (f"{OUT}/fig_migration.png", f"{SKY}/{ID}/fig_migration.webp"),
                 (f"{OUT}/pixel_montage.png", f"{SKY}/{ID}/pixel_montage.webp")]:
    im = Image.open(src).convert("RGB")
    if "pixel_montage" in src:  # keep entry image <=150 KB: downscale then quality-step down
        im.thumbnail((1100, 1100))
        im.save(dst, "WEBP", quality=72)
        while _os.path.getsize(dst) > 140000:
            q = max(40, int(Image.open(dst).size[0]*0.85))
            im = Image.open(dst).convert("RGB"); im.thumbnail((q, q)); im.save(dst, "WEBP", quality=65)
    else:
        im.save(dst, "WEBP", quality=82)
    print(dst, _os.path.getsize(dst), flush=True)

# --- numbers for entry ---
def f2(x): return f"{x:.2f}"
def f3(x): return f"{x:.3f}"
bP = S_["P_primary"]; bC = S_["CLEAN"]; bA = S_["ALL"]; bO = S_["OUT"]
mig = Mt.tolist()
pm = {int(r.mag_lo): r for _, r in permag.iterrows()}
pixel = pd.read_csv(f"{OUT}/pixel_results.csv")
retry = pd.read_csv(f"{OUT}/pixel_retry.csv") if _os.path.exists(f"{OUT}/pixel_retry.csv") else None
npass1 = int((pixel.verdict_quant == "PASS-VERIFY").sum())
nretry_pass = int((retry.verdict_retry == "PASS-VERIFY-RETRY").sum()) if retry is not None else 0
npass_tot = npass1 + nretry_pass
pr = pixel[pixel.verdict_quant == "PASS-VERIFY"].r50_ratio
retry_pass = retry[retry.verdict_retry == "PASS-VERIFY-RETRY"] if retry is not None else retry
ratios = pd.concat([pr, retry_pass.r50_ratio]) if retry_pass is not None and len(retry_pass) else pr

entry = f"""---
id: {ID}
name: 'Roman PFAC (program 1084): galaxy apparent size versus photo-z and magnitude, and its limits'
short_description: 'PFAC median r50 by z_phot x mag (z<0.5 validated range only): size tracks magnitude, not z; estimator scatter dominates'
claim: 'Using the frozen wave-3 colour photo-z values for PFAC (program 1084) galaxies (validated on held-out DESI only at z<0.5: NMAD 0.086, regression slope 0.24), median apparent F158 size r50 increases strongly toward bright magnitudes (about 0.66 arcsec at m158 19-20 down to about 0.35 arcsec at m158 23-24 in the primary tier) but shows no clean monotonic dependence on photo-z within magnitude rows inside the validated range: per-magnitude median slopes are +0.32, -0.41 and -0.05 dex per unit z for m158 21-22, 22-23 and 23-24 with poor linear fits, the mag-controlled per-source slope is tier-dependent (-0.23 primary, -0.28 clean, -0.08 all-sample, +0.47 for colour outliers), and on the 61 held-out DESI galaxies binned by z_phot the apparent trend reverses relative to binning by spectroscopic z. Photo-z bin migration on the held-out set is severe (no test galaxy with z_spec>=0.35 stays in the top z_phot bin). Pixel spot-checks of {npass_tot} of 34 targets across the z x mag bins verify the catalogue r50 values (pixel/catalogue ratio near 1.0). No physical size evolution is claimed: this is an apparent-size relation in a magnitude-limited, surface-brightness-selected sample, inside z<0.5 only.'
claim_type: measurement
status: candidate
kind: galaxy-size-photoz-relation
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_relations.webp
  figure_caption: 'Left: median r50_f158 versus median magnitude per photo-z bin (Tier P, bootstrap 1-sigma errors; merged low-n cells labelled in the attached tables). Right: the same medians versus median photo-z per magnitude bin. Size tracks magnitude; no clean z trend survives within rows.'
  cutouts:
  - src: findings/assets/{ID}/pixel_montage.webp
    label: 'L3 F158 stamps (111 px, 6.1 arcsec) of the frozen pixel spot-check subset across z x mag bins, red cross = catalogue position; quantitative verdicts are in the attached tables (28 pass on first coadd, plus Amendment A1 retries).'
  - src: findings/assets/{ID}/fig_migration.webp
    label: 'Held-out DESI test (n=61) migration matrix between spectroscopic-z bins (rows) and photo-z bins (columns): bin mixing is the dominant limit on any z-binned size median.'
  crosshair: false
  fov_arcsec: 6.1
  scale_label: 'Montage stamps 111 px (6.1 arcsec) across'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- DESI DR1
summary_rows:
- label: Primary sample (Tier P)
  value: '37,140 galaxies'
  dim: 'from 54,088 photo-z sample sources; 19<=m158<=24, 0.05<=z_phot<=0.50, ncol>=3, not colour-outlier, r50 finite; 16,979 single-visit flagged and retained (split reported)'
- label: Median size vs magnitude (z 0.15-0.25 row, Tier P)
  value: '0.66 / 0.50 / 0.40 / 0.39 / 0.36 arcsec for m 19-20 / 20-21 / 21-22 / 22-23 / 23-24'
  dim: 'per-cell bootstrap errors 0.003-0.020 arcsec; the magnitude trend repeats in every z row'
- label: Median size vs photo-z within mag rows (Tier P)
  value: 'slopes +0.32, -0.41, -0.05 dex/z (m21-22, 22-23, 23-24); no fit is acceptable (chi2/dof 6-35)'
  dim: 'bright rows m<21 cannot be fitted per-row: low-n merging at the z extremes (corner cells n=6-19 before merging)'
- label: Mag-controlled per-source slope (secondary)
  value: 'Tier P {f3(bP["slope"])} +/- {f3(bP["se"])}; CLEAN {f3(bC["slope"])}; ALL {f3(bA["slope"])}; OUTLIER tier {f3(bO["slope"])} dex/z'
  dim: 'permuted-z and permuted-size controls (200 each, within mag bins) give 0.001 +/- 0.014 and 0.001 +/- 0.016; the tier dependence, including the opposite-sign outlier tier, is the result, not the Tier P value alone'
- label: Held-out DESI control (test, n=61)
  value: 'bias +0.033, NMAD 0.086, slope(z_phot~z_spec) 0.24, slope(z_spec~z_phot) 1.03'
  dim: 'binned by z_spec, bright-cell median r50 falls 0.91 to 0.76 arcsec from z<0.25 to z>=0.25; binned by z_phot it rises 0.54 to 0.82 (small cells, n=9 and 40): the estimator, not the sky, sets the z_phot-binned pattern'
- label: Pixel verification
  value: '{npass_tot} of 34 PASS-VERIFY across bins; ratio median {f2(ratios.median())}, sd {f2(ratios.std())}'
  dim: 'frozen subset: 2 per z x mag cell (cell centre + nearest z edge), L3 F158 aperture growth/moments/curve-of-growth r50 vs same-cell stars; Amendment A1 retries 6 first-coadd coverage failures at the t0-nearest visit'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed by the Roman Science Operations Center at STScI (MAST). Spectroscopic redshifts: DESI DR1 (NOIRLab Data Lab), via the wave-3 photo-z tables (read only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084; DESI DR1 field redshifts
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Apparent size tracks magnitude at z<0.5; photo-z mixing dominates any z trend'
  plot:
    mode: line
    x_label: median z_phot in cell
    y_label: median r50_f158 (arcsec)
    series:
    - label: 'm158 22-23 (Tier P medians)'
      color: '#d62728'
      points: [[0.128, 0.373], [0.210, 0.394], [0.302, 0.335], [0.361, 0.343]]
    - label: 'm158 23-24 (Tier P medians)'
      color: '#1f77b4'
      points: [[0.127, 0.350], [0.200, 0.364], [0.296, 0.348], [0.359, 0.348]]
reproduce:
  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached wave-3 photo-z tables (read only) and range-read L3 coadds as described.'
  data_inputs: 'Public Roman bucket L3/L4 products via cached masters; wave-3 photo-z tables and DESI validation subsets (read only, this project); L3 F158 coadd images read by HTTP range requests (anonymous, read-only)'
---

## What was measured

Median apparent galaxy size versus photo-z and magnitude in the PFAC field (program 1084), using the frozen wave-3 colour photo-z catalogue (54,088 extended multi-filter sources; estimator trained on 61 DESI galaxies, tested on 61 held out: bias +0.033, NMAD 0.086, correlation 0.50, slope of z_phot on z_spec 0.24). This entry does not refit that estimator; it consumes its frozen outputs (z_phot, colour-outlier flag, ncol, single-visit flag) and inherits its limits. It is distinct from the wave-3 validation entry (estimator performance) and from the wave-4 size-outlier search (size-magnitude locus residual extremes, no redshift), whose r50_f158 definition (inverse-variance weighted mean flux-fraction-50 radius over visit coadds) and per-magnitude-bin median/MAD method are copied read-only here. Rules were frozen in a dated file before any size-versus-z relation was computed; the one later amendment (pixel coadd-coverage retry) is dated in the attached rules.

The primary tier (Tier P) keeps sample sources with 19<=m158<=24, 0.05<=z_phot<=0.50, at least 3 colours, not flagged as colour outliers, and finite r50: 37,140 galaxies (16,979 of them single-visit in F158, flagged and also reported as a split). Sensitivities: a clean tier without single-visit sources (20,161), the full in-range sample regardless of flags (53,804), and the colour-outlier tier alone (16,557). Bins are z_phot [0.05,0.15,0.25,0.35,0.50] by m158 [19,20,21,22,23,24]; cells with n<100 were merged with the next fainter magnitude cell in the same z row by the frozen rule (only the bright corners at the z extremes needed merging: the z<0.15, m<22 cell and the z>=0.35, m<21 cell). Per cell we report n, median r50 and log10(r50), MAD scatter (0.14-0.27 dex across cells), 16/84 percentiles, and bootstrap errors on the medians from 1000 resamples (full table attached).

## The relations

Size tracks magnitude, strongly and in every z row. In the best-populated z row (0.15-0.25) the Tier P medians run 0.66, 0.50, 0.40, 0.39, 0.36 arcsec from m158 19-20 to 23-24 (bootstrap errors 0.003-0.020 arcsec); the same ordering holds in the other three z rows. Within magnitude rows, however, there is no clean photo-z trend in the validated range. At m158 23-24 the medians are flat (0.350, 0.364, 0.348, 0.348 arcsec across the four z bins). At m158 22-23 they go 0.373, 0.394, 0.335, 0.343. At m158 21-22 (z>=0.15 rows only, the bright corner being merged) they rise slightly, 0.397, 0.405, 0.444. Weighted linear fits to the cell medians give slopes of +0.32 +/- 0.09, -0.41 +/- 0.04 (formal) and -0.05 +/- 0.03 dex per unit z for m158 21-22, 22-23 and 23-24 respectively, with chi2/dof of 6 to 35: none of the three rows is described by a line, and the formal errors understate the row-to-row inconsistency. The bright rows (m158<21) cannot be fitted within-row at all under the frozen merging rule, because the z-extreme bright cells contain 6-278 sources before merging.

A secondary per-source fit (log10 r50 with magnitude-bin fixed effects) gives -0.23 +/- 0.01 dex/z on Tier P, -0.28 on the clean tier, -0.08 on the full in-range sample, and +0.47 +/- 0.03 on the colour-outlier tier alone. Permutation controls (200 shuffles of z_phot within magnitude bins, and of r50 within magnitude bins) both centre on zero (+0.001 +/- 0.014 and +0.001 +/- 0.016), so the Tier P per-source value is not a binning artefact; but its sign flips with tier choice, and the median-cell analysis above does not support reading it as a uniform decline of apparent size with photo-z. Splits by single-visit (-0.20 single, -0.28 multi-visit), by ncol (-0.21 with 3 colours, -0.34 with 4), and bin-edge exclusions (-0.26 excluding +/-0.02 around interior z edges; -0.23 excluding +/-0.05 mag around mag edges) are all in the attached tables. The honest summary is the tier dependence itself: in this selected sample, median apparent size is a magnitude relation first, and any photo-z dependence at fixed magnitude is at most weak, non-monotonic, and estimator-shaped (next section).

## Why the estimator dominates the z axis

On the 61 held-out DESI galaxies the estimator compresses the redshift axis (slope of z_phot on z_spec 0.24; slope of z_spec on z_phot 1.03, so a naive de-attenuation division changes the Tier P per-source slope only to -0.22 -- reported as illustrative in the tables, not as a correction, because it rests on 61 bright galaxies). The operative limit is bin migration: of the 10 test galaxies with z_spec in [0.05,0.15], only 1 lands in the same z_phot bin (5 in the next, 4 in the following); of the 6 with z_spec>=0.35, none lands in the top z_phot bin (figure). A z_phot-binned median is therefore a mixture of true-z cells, and adjacent-bin contrasts are diluted and can reverse. They do: on the held-out set, bright (m158<=21) median r50 by spectroscopic bin falls from 0.91 (z<0.25, n=24) to 0.76 arcsec (z>=0.25, n=25), but by photo-z bin it rises from 0.54 (n=9) to 0.82 arcsec (n=40); the faint cells (n=5-7) are flat-to-rising either way. The train-apparent split (each object its own neighbour) shows no such reversal, as expected for an overfit view. These are small-cell numbers (flagged in the tables) and are used only as a control demonstration: the photo-z axis in this field, at this estimator quality, cannot support a finer statement than the one in the previous section. Nothing is claimed or extrapolated beyond z_phot 0.5, and the highest z row's median photo-z is only 0.36 because of this compression.

## Pixel spot-checks

A frozen subset of 34 targets (two per z x mag cell: the source closest to the cell centre and the source closest to a z-bin edge) was checked on L3 F158 coadds (range reads; no whole images retained): aperture growth, second moments in a +-1.65 arcsec box, and a curve-of-growth pixel r50, each against same-cell stars. {npass1} of 34 pass on the first coadd; the 6 failures were retried under dated Amendment A1 on the coadd nearest each source's first-detection time after 5 stamps proved blank from a coverage-mismatched coadd (3 of those sources are multi-visit, so blank meant wrong visit footprint, not absence). Final tally: {npass_tot} of 34 PASS-VERIFY, with pixel/catalogue r50 ratios of median {f2(ratios.median())} and sd {f2(ratios.std())} (range {f2(ratios.min())}-{f2(ratios.max())}), centroid offsets under 6 px for passers, and every pass stamp a single centred galaxy on visual inspection (montage attached; edge targets behave the same as centre targets, so bin-edge artefacts are not driving the cell medians). The failures are 5 coverage blanks from the first coadd choice (retried; see tables) and 1 faint edge source whose pixel centroid sits 10.9 px off with a ratio of 2.6. The catalogue r50 values behind the relations are therefore verified at pixel level on a subset spanning all bins; the remaining ~37k sources rest on the catalogue measurement alone, as stated. Latent-image (persistence) test: no claim here rests on a single exposure -- the relations are medians over 37,140 catalogue sources, and every pixel-checked target was verified on its L3 visit coadd; 21 of the 34 pixel targets carry the single-visit F158 flag (per-target visit counts are in the attached pixel table), and the one failing target is not claimed.

## Limits and what is not claimed

- Selection: the parent sample is magnitude-limited (m158 19-24 here), requires ext>=0.5, S/N>=8 in F158 and at least 4 of 5 filters at S/N>=5 (F087 is shallow), so it is also surface-brightness-selected: diffuse low-surface-brightness galaxies are under-represented, increasingly at faint magnitudes. A falling median apparent size with z in such a sample can be produced by selection alone; no completeness correction is applied or possible from these tables, and none is implied.
- Photo-z: validated only inside z~0.06-0.49 on bright DESI galaxies, with NMAD 0.086 and severe bin migration (above). Fainter and higher-z populations in the full tier are outside the calibration comfort zone even when their z_phot lands in range; the colour-outlier tier (31% of the sample, opposite-sign slope) is the visible symptom.
- Sizes are apparent (arcsec) only: point sources sit at r50 about 0.13 arcsec, so the faintest cells approach the PSF floor. No distance, physical radius, or evolution claim is made anywhere in this entry, and nothing is extrapolated to z>0.5.
- Pixels verify 34 of 37,140 primary sources; catalogue-level systematics common to all sources (e.g. aperture-magnitude definition) are inherited from the parent searches and not re-derived here.

## Reproduce

The attached bundle contains the dated frozen rules (with Amendment A1), the relations script (tiers, cells, bootstraps, slopes, permutation/bin-edge/tier controls, train-test migration), the pixel scripts with their range-read helper, this draft generator, and the reduced output tables (cutflow, primary cells, per-tier slopes and controls, validation splits, migration matrices, pixel verdicts). run_all.sh lists the commands in order; every compute step is single-threaded, run under nice/ionice, and gated on machine load as described in the rules. Full per-source tables are not bundled; the scripts rebuild them from the read-only wave-3 photo-z tables.
"""
open(f"{SKY}/{ID}/{ID}.md", "w").write(entry)
print("wrote entry, short_description chars:", len(entry.split("short_description: '")[1].split("'")[0]))
print("DONE 03")
