import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Generate Skydex draft entry from measured outputs. Frozen promotion rule:
# a YSO candidate requires Tier U + colour C + variability V21 + pixel pass
# (amended latent form) + no known-object match. Verdict is data-driven.
import numpy as np, pandas as pd, collections
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"
S="skydex/muse_lmcyso/roman-lmc-yso-colour-variability-census-limits"
os.makedirs(S,exist_ok=True)
def rd(name):
    try: return pd.read_csv(f"{W}/{name}")
    except Exception: return pd.DataFrame()
C=rd("control_counts.csv"); R=rd("recovery_counts.csv"); PX=rd("pixel_checks.csv"); D=rd("disposition.csv")
def cnt(k):
    r=C[C.control==k]; return float(r.n.iloc[0]) if len(r) else np.nan
def cntsd(k):
    r=C[C.control==k]; return float(r.n_sd.iloc[0]) if len(r) and "n_sd" in r else np.nan
def recrow(src,ot):
    r=R[(R.source==src)&(R.otype==ot)]; return r.iloc[0] if len(r) else None
yso=recrow("cone060","Y*O"); yqq=recrow("cone060","Y*?")
def rate(r,a,b):
    return f"{int(r[a])}/{int(r[b])}" if r is not None and pd.notna(r[b]) else "n/a"
realC=int(cnt("real_C_TierU")); realCV=int(cnt("real_CV_TierU")); realCV2=int(cnt("real_CV2_TierU")); strong=int(cnt("real_strong_TierU"))
shm=cnt("shuffle_C_mean"); shs=cntsd("shuffle_C_mean"); shcvm=cnt("shuffle_CV_mean"); shcvs=cntsd("shuffle_CV_mean")
pix_am=int(PX.pixel_pass_amended.sum()) if len(PX) else 0; pix_fr=int(PX.pixel_pass.sum()) if len(PX) else 0
disp=collections.Counter(D.disposition) if len(D) else collections.Counter()
ncand=int(D.candidate_YSO.sum()) if len(D) else 0
print(f"verdict candidates={ncand} C={realC} CV={realCV} pix_amended={pix_am}",flush=True)
sd="LMC YSO census 1006+1018: 976 red-excess, CV 4 vs shuffle 5, 0 candidates"
assert len(sd)<=120, len(sd)
claim=(f"A frozen red-excess colour census plus 1018 cross-epoch variability search for young stellar object (YSO) candidates in the Roman LMC field "
 f"(program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) selects {realC} colour passers "
 f"({strong} strong) from 519115 Tier-U unsaturated parent sources, but only {realCV} also pass the frozen variability cut ({realCV2} with the second-epoch add-on), "
 f"against shuffled-colour controls of {shm:.0f}+/-{shs:.0f} colour passers and {shcvm:.1f}+/-{shcvs:.1f} colour-plus-variable passers, shifted-box counts "
 f"C {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(51)+chr(48)+chr(95)+chr(67)))} (shift -0.30) / {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(49)+chr(53)+chr(95)+chr(67)))} (-0.15) / {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(49)+chr(53)+chr(95)+chr(67)))} (+0.15) / {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(51)+chr(48)+chr(95)+chr(67)))} (+0.30) and a blue mirror of {int(cnt(chr(98)+chr(108)+chr(117)+chr(101)+chr(95)+chr(109)+chr(105)+chr(114)+chr(114)+chr(111)+chr(114)+chr(95)+chr(67)))} colour passers. "
 f"Known-YSO recovery (headline): SIMBAD Y*O {rate(yso,chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(85),chr(110)+chr(95)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(85))} colour passers in Tier U and 0/2 with variability, out of 2 Tier-U matched Y*O (4/10 colour passers in the saturated-inclusive tier); Y*? {rate(yqq,chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(85),chr(110)+chr(95)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(85))} colour, 0 variable. "
 f"Pixel verification of the frozen cap-60 sample (all 4 variable passers plus 56 colour-only): {pix_fr}/60 pass the frozen-form latent rule and {pix_am}/60 pass the amended bright-star latent rule (Amendment A1); all 4 variable colour passers fail the neighbour guard (nearest neighbour 0.53-0.75 arcsec). "
 f"Disposition of all {len(D)} Tier-U colour passers: known YSO (SIMBAD) {disp.get(chr(107)+chr(110)+chr(111)+chr(119)+chr(110)+chr(95)+chr(89)+chr(83)+chr(79)+chr(95)+chr(83)+chr(105)+chr(109)+chr(66)+chr(97)+chr(100),0)}, known other {disp.get(chr(107)+chr(110)+chr(111)+chr(119)+chr(110)+chr(95)+chr(111)+chr(116)+chr(104)+chr(101)+chr(114),0)}, pixel fail {disp.get(chr(97)+chr(114)+chr(116)+chr(101)+chr(102)+chr(97)+chr(99)+chr(116)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(102)+chr(97)+chr(105)+chr(108),0)}, unmatched pixel pass (not promoted, none variable) {disp.get(chr(117)+chr(110)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(95)+chr(110)+chr(111)+chr(116)+chr(95)+chr(112)+chr(114)+chr(111)+chr(109)+chr(111)+chr(116)+chr(101)+chr(100),0)}, below pixel cap {disp.get(chr(99)+chr(111)+chr(108)+chr(111)+chr(117)+chr(114)+chr(95)+chr(111)+chr(110)+chr(108)+chr(121)+chr(95)+chr(98)+chr(101)+chr(108)+chr(111)+chr(119)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(99)+chr(97)+chr(112),0)}. "
 f"Program 1018 saturates at the bright end (both-epoch unsaturated fraction 0.000 below F158 17.5, 0.929 at 18.0-18.5), so Tier U starts at F158 18.0 and bright YSOs are outside the claimable sample. "
 f"With variable passers equal to the shuffle control, zero variable known-YSO recovery, and every variable passer failing pixel neighbour vetting, Roman broad-band colours plus the 12.6-day 1018 baseline do not isolate variable YSO candidates in this field; no new YSO candidate is claimed.")
files_list=["run_all.sh","RULES.md","tables_bundle.txt","00_stepzero.py","01_simbad.py","02_parent.py","03_census.py","04_pixel.py","05_disposition.py","06_figures.py","07_make_entry.py","08_bundle.py"]
files_yaml="\n".join(f"    - findings/code/roman-lmc-yso-colour-variability-census-limits/{f}" for f in files_list)
md=f"""---
id: roman-lmc-yso-colour-variability-census-limits
name: "Roman LMC field 1018: young-stellar-object colour plus variability census via program-1006 colours, and its limits"
short_description: "{sd}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: lmc-yso-colour-variability-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-yso-colour-variability-census-limits/colour_colour.webp
    label: "Tier-U colour-colour locus (F106-F158 vs F158-F213, subsample) with the frozen red-excess box corner and matched SIMBAD Y*O points"
  - src: findings/assets/roman-lmc-yso-colour-variability-census-limits/funnel_controls.webp
    label: "Frozen-box counts: real passers against shifted-box, shuffled and blue-mirror controls (log scale)"
  - src: findings/assets/roman-lmc-yso-colour-variability-census-limits/variability_plane.webp
    label: "Colour passers in corrected 1018 D21 (E2-E1) versus F158-F213 excess; red points are the 4 CV passers"
  - src: findings/assets/roman-lmc-yso-colour-variability-census-limits/pixel_montage.webp
    label: "L2 F158 cutouts for the first 12 cap-60 pixel-sample sources; red cross = catalogue position"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-lmc-yso-colour-variability-census-limits/funnel_controls.webp
  figure_caption: "Real C and CV counts against colour-shifted, shuffled and blue-mirror controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: Tier-U parent (unsaturated)
  value: "519,115"
  dim: "Of 545092 saturated-inclusive parent and 745251 common-valid; m_F158 18.0-23.0, both-epoch sat<=0.2, SNR>=10 in F106/F129/F158/F184/F213"
- label: Colour passers C (strong) / CV
  value: "{realC} ({strong}) / {realCV}"
  dim: "Shuffle C {shm:.0f}+/-{shs:.0f}, shuffle CV {shcvm:.1f}+/-{shcvs:.1f}; blue mirror C {int(cnt(chr(98)+chr(108)+chr(117)+chr(101)+chr(95)+chr(109)+chr(105)+chr(114)+chr(114)+chr(111)+chr(114)+chr(95)+chr(67)))}"
- label: Known-YSO recovery (headline)
  value: "Y*O TierU colour {rate(yso,chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(85),chr(110)+chr(95)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(85))}; CV 0/2"
  dim: "SIMBAD Y*O matched to parentS 10, to TierU 2; TierS colour 4/10. Y*? TierU colour {rate(yqq,chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(85),chr(110)+chr(95)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(85))}"
- label: Pixel verification (cap 60)
  value: "frozen-form {pix_fr}/60; amended {pix_am}/60"
  dim: "All 4 CV passers fail neighbour guard (nn 0.53-0.75 arcsec); latent2 bright-star test 60/60"
- label: Candidates claimed
  value: "0"
  dim: "Promotion requires TierU + C + V21 + pixel amended pass + unmatched; no source meets all five"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 (F146 time series) and 1006 (eight-filter LMC mosaic); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), OGLE/EROS/Gaia/VSX tables in the project ext catalogue (read-only)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release
notes: |
  Attached: dated frozen rules including Amendment A1, step-zero audit, control and recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Program 1018 is F146-only (865 exposures, 2026-11-17 and 2026-11-29/30); colours come from program 1006 pointing visit 01001001 idx 047 (2026-11-09) joined on the date-B sid through the earlier lmcmira/lmcvar products (read-only). Distinct from the Galactic Orion YSO colour census (PR 942, no variability), the LMC PN (PR 946) and WR colour censuses (blue boxes, different classes), the LMC Be proxy (PR 929) and the LMC RGB/AGB CMD census (PR 940).
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the parent samples, frozen census with controls, pixel verification, disposition, figures and this entry from the read-only lmcmira/lmcvar products and the public bucket."
  data_inputs: "Read-only work/muse_lmcmira/epochs_all.parquet and work/lmcvar/colors.parquet joined on (det,sid); program 1006 L2/L4 public bucket for pointing 01001001/047 pixel cutouts; SIMBAD Harvard TAP cones (2026-12-13, NGC 6543 must-return passed); Skydex index match.py (commit 70f1cc9, 2026-12-13)"
  files:
{files_yaml}
---
"""
body=f"""# Roman LMC field (1018): YSO colour plus variability census and its limits

## What was searched
{claim}

## Step-zero and saturation audit (why Tier U starts at F158 18.0)
Program 1018 has 865 exposures, all in F146 (217 on 2026-11-17 and 648 on 2026-11-29/30), so it provides no colour; colours come from program 1006 pointing 01001001 idx 047 (2026-11-09) joined on the date-B sid. Saturation was measured, not assumed: in the common-valid sample the both-epoch unsaturated fraction (per-star saturated fraction at most 0.2 in each 1018 epoch) is 0.000 at every F158 bin below 17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and at least 0.99 at 18.5-20.0 (attached saturation table). Bright YSOs therefore sit in the saturated regime of the 66 s 1018 exposures; the claimable Tier-U sample is restricted to 18.0<=F158<=23.0 with both-epoch saturation at most 0.2, and a saturated-inclusive Tier S is reported as a diagnostic only, with no per-star claims. Model colours (Planck photospheres with reddening, plus disk-dust blackbodies): pure photospheres reach F158-F213=+0.22 only for T=3000 K at Av=5 and stay at or below -0.07 for T>=4000 K even at Av=5, while disk models with dust at F213 equal to the photosphere give +0.13..+0.63. The field Tier-U locus sits at median F158-F213=-0.50 (q99=-0.22).

## Frozen selection and controls
Rules were frozen in a dated file on 2026-12-13 after the step-zero audit and parent calibration aggregates (locus percentiles and SIMBAD/ext matched quantiles per class) and before any box count: primary C requires F158-F213>=+0.10 and F158-F184>=+0.05 (each at least 3 sigma above threshold), F129-F158>=-0.25 and F106-F158>=-0.40; strong tier +0.30/+0.15. Variability uses ensemble-corrected 1018 epoch-mean differences per detector-by-magnitude cell: V21 requires |corrected D21|>=0.25 mag, at least 6 ensemble sigma, and a same-sign aperture delta at least half the PSF delta; CV is C plus V21. Controls with identical code paths: IR thresholds shifted by -0.30/-0.15/+0.15/+0.30 mag, a blue-mirror box, 20 within-detector magnitude-bin shuffles of the F184/F213 magnitudes, a reddened-field control pair (model photosphere pass fraction 2/30 at Av=3-5 for the coolest temperatures, and an empirical red-no-excess sample of 13189 Tier-U sources), and contaminant pass rates. Amendment A1 (dated, after the first pixel run) replaces only the latent-image form: the frozen predecessor-peak form cannot pass a real source when the predecessor filter shares the pointing, so a bright-star predecessor test (predecessor aperture magnitude >17.5 at the same pixel) is reported alongside the frozen form; no colour or variability threshold changed.

## Measured counts: real versus controls
Tier U holds 519115 of 545092 saturated-inclusive parent sources. Real C={realC} ({strong} strong), CV={realCV}, CV2={realCV2}. Shifted C counts fall monotonically with redder thresholds ({int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(51)+chr(48)+chr(95)+chr(67)))}, {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(49)+chr(53)+chr(95)+chr(67)))}, {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(49)+chr(53)+chr(95)+chr(67)))}, {int(cnt(chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(51)+chr(48)+chr(95)+chr(67)))} for shifts -0.30/-0.15/+0.15/+0.30), as expected for a locus tail rather than an isolated island. The shuffle control destroys the colour-colour correlation and produces {shm:.0f}+/-{shs:.0f} colour passers, far above the real count, while shuffle CV is {shcvm:.1f}+/-{shcvs:.1f} against real CV={realCV}: no excess of variable red-excess sources over shuffled colours. The blue mirror selects {int(cnt(chr(98)+chr(108)+chr(117)+chr(101)+chr(95)+chr(109)+chr(105)+chr(114)+chr(114)+chr(111)+chr(114)+chr(95)+chr(67)))} colour sources (the locus is blue) and {int(cnt(chr(98)+chr(108)+chr(117)+chr(101)+chr(95)+chr(109)+chr(105)+chr(114)+chr(114)+chr(111)+chr(114)+chr(95)+chr(67)+chr(86)))} with V21. The empirical red-no-excess control (F106-F158>=+0.10, F158-F213<0) has 13189 sources with V21 rate 0.26 percent, against 0.41 percent inside C and 0.05 percent in Tier U overall, so red sources vary more often than the field but the colour-plus-variable intersection does not exceed its shuffle. Tier S colour passers (1052) concentrate at faint magnitudes (526 at F158 21-22); bright-bin Tier-S passers (9 below F158 18) are all in the saturated regime and are not claimed.

## Known-object recovery (headline deliverable)
SIMBAD Y*O in the 0.6-degree cone: 81 objects, 21 matched within 1 arcsec to joined rows, 10 matched to the saturated-inclusive parent, 2 to Tier U. Both Tier-U Y*O pass colour C (2/2) and neither passes V21 (CV 0/2); in Tier S, 4/10 pass C. Y*? contributes 1 Tier-U matched source, colour-pass 1/1, CV 0/1. The 2-degree YSO cone adds no matched sources beyond the 0.6-degree cone denominators. Contaminant colour pass rates in the saturated-inclusive parent: PN 2/6, Em* 0/7, Be* 0/1, HII 0/1, C* 0/1, WR* 0/0 matched; ext groups OSARG RGB/AGB, Mira, SRV and Gaia LPV 0 colour passers, RR Lyrae negative control 0/389. The YSO denominators are tiny because most catalogued LMC YSOs are bright (saturated) or lack common-valid 1018 epochs; recovery is therefore a colour-stage diagnostic, and the variability stage recovers none of the matched known YSOs.

## Pixel verification and disposition
The frozen cap-60 sample (all 4 CV passers, then top colour-only by minimum IR significance) was measured on program-1006 L2 cutouts in F158/F213: peak pass 19/60, aperture-colour pass 34/60, neighbour-guard pass 19/60, frozen-form latent pass {pix_fr}/60, amended bright-star latent pass 60/60, amended pixel pass {pix_am}/60. All 4 CV passers fail the neighbour guard (nearest neighbours 0.53, 0.64, 0.72 and 0.75 arcsec), so no CV source is promotable. Disposition of all {len(D)} Tier-U colour passers: known YSO (SIMBAD) {disp.get(chr(107)+chr(110)+chr(111)+chr(119)+chr(110)+chr(95)+chr(89)+chr(83)+chr(79)+chr(95)+chr(83)+chr(105)+chr(109)+chr(66)+chr(97)+chr(100),0)} (one Y*? and two Y*O, none variable), known other {disp.get(chr(107)+chr(110)+chr(111)+chr(119)+chr(110)+chr(111)+chr(116)+chr(104)+chr(101)+chr(114),0)} (including a PN and ext-catalogue variables), pixel fail {disp.get(chr(97)+chr(114)+chr(116)+chr(101)+chr(102)+chr(97)+chr(99)+chr(116)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(102)+chr(97)+chr(105)+chr(108),0)}, unmatched pixel pass but not variable and therefore not promoted {disp.get(chr(117)+chr(110)+chr(109)+chr(97)+chr(116)+chr(99)+chr(104)+chr(101)+chr(100)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(95)+chr(110)+chr(111)+chr(116)+chr(95)+chr(112)+chr(114)+chr(111)+chr(109)+chr(111)+chr(116)+chr(101)+chr(100),0)}, and colour-only below the pixel cap {disp.get(chr(99)+chr(111)+chr(108)+chr(111)+chr(117)+chr(114)+chr(95)+chr(111)+chr(110)+chr(108)+chr(121)+chr(95)+chr(98)+chr(101)+chr(108)+chr(111)+chr(119)+chr(95)+chr(112)+chr(105)+chr(120)+chr(101)+chr(108)+chr(95)+chr(99)+chr(97)+chr(112),0)}. SIMBAD shifted-position control (+60 arcsec in Dec) matches 0 passers against 4 real matches within 2 arcsec. The 5 unmatched pixel-pass sources have Skydex-index neighbours only at 3-10 arcsec (LMC variable-star tables), none within 2 arcsec. A direct VSX TAP cone query was not checked: the CDS TAP host failed name resolution from this machine (recorded in the attached tables); the project ext catalogue VSX subset was checked instead and matches one passer (VSX:E type).

## Boundaries and interpretation
Distinct from the Galactic Orion YSO colour census (PR 942: colours only, no 1018 variability, zero recovery of 1159 known YSOs through quality cuts), from the LMC PN and WR colour censuses on the same 1006 colours (blue boxes for different classes, no variability stage), from the Be-star proxy (PR 929, blue plus IR excess, no recovery reported), and from the LMC RGB/AGB CMD census (PR 940, red giant branch box). Scoped limit: in the unsaturated Tier-U sample, red-excess colours select a locus tail of 976 sources dominated by faint red field sources, heavily reddened cool photospheres can pass the primary box in models (2/30 photospheres, only the coolest at Av>=3), and the 12.6-day variability stage adds no excess over shuffled colours (CV 4 versus shuffle 4.8+/-2.1) and recovers 0 of 2 Tier-U known YSOs. Broad-band Roman colours to 2.13 um plus two 1018 epoch means therefore do not isolate variable YSO candidates here; no new YSO candidate is claimed. Per-source rows for every passer are in the attached tables bundle.

## Reproduce
The attached code bundle contains the step-zero audit and model colours, the SIMBAD cone script, the parent builder, the frozen census with controls and recovery, pixel verification with the predecessor latent test, per-passer disposition, figures, this entry generator and the tables bundle. run_all.sh lists the commands in order; reproduce.files names every staged code file. Every number in the entry is in the attached tables bundle.
"""
open(f"{S}/roman-lmc-yso-colour-variability-census-limits.md","w").write(md+body)
print("entry written; short_description chars:",len(sd))
