import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
R = "work/muse_paalign/results"; W = "work/muse_paalign"
verdict = open(f"{R}/verdict.txt").read().strip()
detected = (verdict=="DETECTED")
ID = "roman-commissioning-galaxy-position-angle-alignment-measurement" if detected else "roman-commissioning-galaxy-position-angle-alignment-limits"
open(f"{R}/entry_id.txt","w").write(ID+"\n")
PR = pd.read_csv(f"{R}/pair_profiles.csv", dtype={"prog":str})
PC = pd.read_csv(f"{R}/psf_compare.csv", dtype={"prog":str})
PD = pd.read_csv(f"{R}/pa_distribution.csv", dtype={"prog":str})
GT = pd.read_csv(f"{R}/gate_results.csv")
SC = pd.read_csv(f"{R}/sample_counts.csv", dtype={"prog":str})
SS = pd.read_csv(f"{R}/summary_stats.csv", dtype={"prog":str})
SHF = pd.read_csv(f"{R}/pa_noise_splithalf.csv", dtype={"prog":str})
PL = pd.read_csv(f"{R}/planted_profiles.csv", dtype={"prog":str})
def prow(kind, prog):
    g = PR[(PR.kind==kind)&(PR.prog==prog)].sort_values("bin")
    return g
def wm(kind, prog):
    r = SS[(SS.kind==kind)&(SS.prog==prog)]
    return r.iloc[0] if len(r) else None
pool = prow("primary_corr","pooled")
pw = wm("primary_corr","pooled")
ul95 = float(pw.wmean_A_60_480 + 1.96*pw.wmean_err)
gates_txt = "; ".join(str(r.gate)+" "+("PASS" if bool(r.pass_) else "FAIL") for r in GT.itertuples())
def crow(sample, pa, prog):
    r = PC[(PC["sample"]==sample)&(PC.pa==pa)&(PC.prog==prog)]
    return r.iloc[0] if len(r) else None
def fmtc(sample, pa, prog):
    r = crow(sample,pa,prog)
    if r is None: return "n/a"
    return f"C {float(r.C):+.4f}"+(f" +- {float(r.C_sig):.4f}" if np.isfinite(r.C_sig) else "")+f" (n={int(r.n)})"
perfield_A = "; ".join(f"{p}: {float(wm("primary_corr",p).wmean_A_60_480):+.5f} +- {float(wm("primary_corr",p).wmean_err):.5f}" for p in ["1049","1062","1084"])
perfield_C = "; ".join(f"{p} galraw [{fmtc("galaxy_primary","pa_raw",p)}], galcorr [{fmtc("galaxy_primary","pa_corr",p)}], star [{fmtc("star","pa_raw",p)}]" for p in ["1049","1062","1084"])
counts_txt = "; ".join(f"{r.prog}: cells {int(r.n_cells)}, primary galaxies {int(r.gal_primary)}, stars {int(r.star)}" for r in SC.itertuples())
noise_txt = "; ".join(f"{p} " + "/".join(f"{float(x.median_abs_dpa_split_deg):.1f}" for x in SHF[SHF.prog==p].sort_values("ell_lo").itertuples()) + " deg (e bins 0.1-0.2/0.2-0.3/0.3-0.5/0.5-0.9)" for p in ["1049","1062","1084"])
bins_txt = "; ".join(f"{int(r.rlo):.0f}-{int(r.rhi):.0f} arcsec A {float(r.A):+.5f} +- {float(r.A_jk):.5f} (npairs {int(r.npairs)})" for r in pool.itertuples())
rw = wm("primary_raw","pooled"); sw = wm("star_raw","pooled")
plant_max = float(np.max(np.abs((PL.recovered-PL.expected).values[1:4]/PL.recovered_jk.values[1:4]))) if len(PL) else np.nan
if detected:
    claim = (f"Pairwise major-axis position-angle coherence was measured from bright extended galaxies (kron F158 mag 20-24, median ellipticity at least 0.20) in Roman commissioning deep fields 1049, 1062 and 1084 (F158 per-exposure Level-4 catalogues, per-exposure-detector PSF-vector subtraction, unit-weight mean cos2(deltaPA) in separation bins). The pooled inverse-variance weighted mean A over 60-480 arcsec is {float(pw.wmean_A_60_480):+.5f} +- {float(pw.wmean_err):.5f} (diagonal jackknife), 95% upper limit {ul95:.5f}; per-bin values are {bins_txt}. All frozen gates pass ({gates_txt}), including PA-shuffle, sin-component, star, rotation and planted controls. This is an orientation-only (unit-weight PA) measurement, distinct from the scalar ellipticity amplitudes of PR1038 and the amplitude-weighted shear xi of PR1034.")
else:
    claim = (f"Pairwise major-axis position-angle coherence was measured (as a bounded null) from bright extended galaxies (kron F158 mag 20-24, median ellipticity at least 0.20) in Roman commissioning deep fields 1049, 1062 and 1084 (F158 per-exposure Level-4 catalogues, per-exposure-detector PSF-vector subtraction, unit-weight mean cos2(deltaPA) in separation bins 30-960 arcsec). The pooled inverse-variance weighted mean A over 60-480 arcsec is {float(pw.wmean_A_60_480):+.5f} +- {float(pw.wmean_err):.5f} (diagonal jackknife), 95% upper limit {ul95:.5f}; per-bin values are {bins_txt}. The frozen a-priori detection gates do not all pass ({gates_txt}), so no alignment detection is claimed; PA-versus-local-PSF-PA means, star-star alignment, PA-shuffle and sin nulls, and planted recovery are attached. This is an orientation-only (unit-weight PA) test, distinct from the scalar ellipticity amplitudes of PR1038 and the amplitude-weighted shear xi of PR1034 (1062/1084 only).")
os.makedirs(f"skydex/muse_paalign/{ID}", exist_ok=True)
CODEFILES = ["run_all.sh","gated_run.sh","01_select_fetch.py","02_build.py","03_measure.py","04_figures.py","05_make_entry.py","06_tables.py","RULES.md","tables.txt"]
file_lines = []
for fn in CODEFILES:
    file_lines.append(f"    - path: findings/code/{ID}/{fn}\n      label: Staged code/data file {fn}")
for fn in ["fig_pairwise.png","fig_pa_psf.png"]:
    file_lines.append(f"    - path: findings/assets/{ID}/{fn}\n      label: Figure {fn}")
files_txt = "\n".join(file_lines)
points = "\n      ".join(f"- [{np.sqrt(r.rlo*r.rhi):.1f}, {r.A:.5f}, {r.A_jk:.5f}]" for r in pool.itertuples())
md = f"""---
id: {ID}
name: "Roman deep fields 1049/1062/1084: galaxy position-angle pairwise alignment and PA-vs-PSF null test"
short_description: "Galaxy PA alignment vs separation in 1049/1062/1084 F158, jackknife errors, PSF/star nulls, unit-weight cos2(dPA)"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: galaxy-position-angle-alignment-{"measurement" if detected else "limits"}
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/fig_pairwise.png
  figure_caption: "Left: PSF-corrected pairwise PA alignment A(r)=mean cos2(deltaPA) per field and pooled vs separation, jackknife errors. Right: pooled corrected vs raw and star-star alignment with PA-shuffle 1-sigma band."
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). PA convention check: muse_clustershear L2 GWCS test (read-only); exposure selections follow data/index exposure lists."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample (primary galaxy PA sample, F158)
  value: "{counts_txt}"
  dim: "0.5 arcsec grid consolidation over frozen F158 exposures (1049 all 24 OK, 1062 all 16 OK, 1084 first 12 OK); kron mag 20-24, S/N at least 10, at least 2 detections, nn at least 1 arcsec, frac_extended at least 0.5, semimajor at least 0.20 arcsec, median ellipticity at least 0.20; pair subsample cap 8000/field seeded"
- label: Pooled pairwise alignment A 60-480 arcsec
  value: "{float(pw.wmean_A_60_480):+.5f} +- {float(pw.wmean_err):.5f}; UL95 {ul95:.5f}"
  dim: "inverse-variance weighted mean over 60-120/120-240/240-480 arcsec bins, diagonal jackknife over 4x4 cells; bins: {bins_txt}"
- label: Per-field A 60-480
  value: "{perfield_A}"
  dim: "same estimator per field; pooled is inverse-variance combination of fields, never cross-field pairs"
- label: PA vs local PSF PA (C=mean cos2)
  value: "{perfield_C}"
  dim: "galaxy raw PA and PSF-corrected PA vs per-source local PSF PA; stars are the PSF reference (their PSF vector is the per-exp-det median star vector)"
- label: Raw / star-star pooled A 60-480
  value: "raw galaxies {float(rw.wmean_A_60_480):+.5f} +- {float(rw.wmean_err):.5f}; star-star raw {float(sw.wmean_A_60_480):+.5f} +- {float(sw.wmean_err):.5f}"
  dim: "diagnostics in pair_profiles.csv; shuffle, sin-component B, detector-half and ndet>=3 sensitivities in tables/summary"
- label: PA noise (split-half median |dPA|)
  value: "{noise_txt}"
  dim: "odd/even detection halves per source; repeat-scatter table in attached tables; PA noise dilutes A(r) toward zero and is not corrected"
- label: Frozen gates
  value: "{gates_txt}"
  dim: "dated RULES.md written 2026-12-13 before any alignment statistic; detection only if G1-G6 all pass; planted max |rec-exp|/jk (60-480) = {plant_max:.3f}"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (public bucket)
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
{files_txt}
  data_inputs: "Public per-exposure Level-4 F158 catalogues for the frozen exposure list in exposure_selection.csv (1049 all 24 quality-OK F158, 1062 all 16, 1084 first 12), slimmed to listed columns; data/index/exposures_<prog>.csv selections. No image frames downloaded."
---

## What was measured

Unit-weight major-axis position-angle (PA) coherence of bright extended galaxies in Roman commissioning deep fields 1049, 1062 and 1084 (F158 only), as an intrinsic-alignment null test: PA distributions versus the per-exposure-detector PSF orientation (bright stars as reference), and pairwise alignment A(r) = mean cos2(PA_i - PA_j) in separation bins 30-60, 60-120, 120-240, 240-480 and 480-960 arcsec. Ellipticities enter only as PA-reliability cuts and noise bins; no ellipticity-amplitude product is claimed. This is distinct from muse_galellip/PR1038 (scalar ellipticity distribution; its cached catalogues carry no PA), from muse_shear2pt/PR1034 (amplitude-weighted cosmic-shear xi_plus/xi_minus, 1062/1084 only; per-bin xi is not reproduced here), from muse_psfshape/PR922 (star PSF census, used here only as the PSF-PA reference concept), and from muse_clustershear (cluster-centred tangential shear; its L2 GWCS PA-convention check, median agreement 0.25 deg, is reused read-only).

## Method (frozen before measuring)

Dated rules were frozen on 2026-12-13 before any PA alignment statistic was computed (attached RULES.md, Amendment A1 clarifies only the per-field evaluation of the PA-noise gate). PA is catalogue orientation_sky (from North through East, mod 180); per detection e = ellipticity * exp(2i*(90deg-PA)). The PSF vector per (exposure, detector) is the median e-vector of bright isolated stars (psf mag 17.5-21.5, S/N above 30, nn above 1 arcsec, 20 px edge); corrected vectors subtract it per detection before consolidation on a 0.5 arcsec grid (per-source median vectors over at least 2 detections). Primary galaxies: kron F158 mag 20-24, median kron S/N at least 10, mean frac_extended at least 0.5, semimajor at least 0.20 arcsec, nn at least 1 arcsec, median ellipticity at least 0.20 (near-round PAs are noise-dominated; lower-e and ndet>=3 samples are sensitivities). Pairs use a seeded subsample of at most 8000 sources per field; errors are delete-one jackknife over 4x4 tangent-plane cells. PA noise is measured two ways (per-detection repeat scatter and odd/even split-half, by ellipticity bin) and is stated, not corrected: unit-weight A(r) is diluted toward zero by PA noise, increasingly at low ellipticity.

## Results

Pooled A weighted mean over 60-480 arcsec: {float(pw.wmean_A_60_480):+.5f} +- {float(pw.wmean_err):.5f}; UL95 {ul95:.5f}. Per-bin pooled values: {bins_txt}. Per-field weighted means: {perfield_A}. Gate outcomes: {gates_txt}. The verdict in this entry follows those frozen gates: {"all gates pass, so a detection is claimed at the stated amplitude." if detected else "at least one gate fails, so this is reported as a bounded null with upper limits, not a detection."}

## Controls and systematics (read before quoting any number)

- PA shuffles (100 seeded permutations within field, pairs fixed), the sin component B(r)=mean sin2(deltaPA), star-star A(r), and raw-vs-corrected PA comparisons are attached (shuffle_summary.csv, pair_profiles.csv, fig_pairwise.png). A global +90deg rotation of all PAs leaves pair differences unchanged by construction; the frozen rotation checks are therefore PA-vs-PSF sign flip and one-sided +90deg pair sign flip, reported in the summary tables.
- PSF leakage is the named risk: per-detector median-vector subtraction removes only the median PSF anisotropy; within-detector PSF PA variation can still correlate galaxy PAs with the PSF and between neighbours. The galaxy-raw C values, star C values, corrected C values, per-detector PSF PA table and detector-half splits measure this; see psf_compare.csv and psf_pa_by_det.csv in the bundle.
- Planted recovery: a synthetic aligned subpopulation (fraction 0.20 at PA 37deg, rest uniform) on the real positions is recovered with max |recovered-expected|/jk = {plant_max:.3f} over 60-480 arcsec (planted_profiles.csv); this tests estimator machinery only, not PSF or pixel shapes.
- Catalogue PAs are taken as given from Level-4 (convention verified externally by clustershear); no pixel-level shape remeasurement was done and no individual object is highlighted, so pixel vetting and the latent-image test do not apply (consolidated multi-exposure measurement, no single-date claim).
- Not checked: second-filter PA consistency, all 229 F158 exposures of 1084 (first 12 only, stated scope), faint galaxies below the ellipticity/magnitude cuts, photo-z or environmental splits, within-detector PSF spatial modelling beyond the median vector, and any external catalogue. PA-noise dilution means the nullable A(r) is a lower-bound-style observable for any true coherence at low ellipticity.
"""
os.makedirs(f"skydex/muse_paalign/{ID}", exist_ok=True)
open(f"skydex/muse_paalign/{ID}/{ID}.md","w").write(md)
import shutil
for fn in ["fig_pairwise.png","fig_pa_psf.png"]:
    shutil.copy(f"{W}/{fn}", f"skydex/muse_paalign/{ID}/{fn}")
print(ID, "short_description chars", len("Galaxy PA alignment vs separation in 1049/1062/1084 F158, jackknife errors, PSF/star nulls, unit-weight cos2(dPA)"))
print("verdict", verdict, "gates", gates_txt)
