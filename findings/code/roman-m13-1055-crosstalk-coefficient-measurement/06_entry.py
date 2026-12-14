import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",".."))
W=os.path.join(ROOT,"work","muse_m13crosstalk")+os.sep
SK=os.path.join(ROOT,"skydex","muse_m13crosstalk")+os.sep
S=json.load(open(W+"summary.json"))
F=S["families"]; CNT=S["counts"]; CC=S.get("clean_counts",{})
def fmt(x,d=3):
    if x is None: return "n/a"
    try:
        from math import isnan,isinf
        if isnan(float(x)) or isinf(float(x)): return "n/a"
        return f"{float(x):.{d}e}"
    except Exception: return "n/a"
def num(x,d=0):
    if x is None: return "n/a"
    try:
        from math import isnan,isinf
        if isnan(float(x)) or isinf(float(x)): return "n/a"
        return f"{float(x):.{d}f}"
    except Exception: return "n/a"
def fam(f): return F.get(f,{})
def b(f): return fam(f).get("fit",{}).get("b")
def se(f): return fam(f).get("fit",{}).get("se_boot")
def lim(f): return fam(f).get("gate",{}).get("limit")
def det(f): return bool(fam(f).get("gate",{}).get("detection"))
detected=[f for f in ("intra_primary","intra_alt","inter_primary","inter_mx","inter_my","inter_mxy") if det(f)]
try:
    _pi=pd.read_csv(W+"pairs_intra.csv"); _pe=pd.read_csv(W+"pairs_inter.csv")
    npi=len(_pi); npi_pass=int(_pi.pass3se.sum()) if len(_pi) else 0
    npe=len(_pe); npe_pass=int(_pe.pass3se.sum()) if len(_pe) else 0
except Exception:
    npi=npi_pass=npe=npe_pass=0
planted=S.get("planted",[])
def prat(c,est="measured_minus_control"):
    for r in planted:
        if abs(float(r.get("ctrue",0))-c)<1e-12 and r.get("estimator")==est: return r
    return {}
p2=prat(2e-4); pm2=prat(-2e-4); p05=prat(5e-5)
nagg=CNT.get("n_agg_instances","n/a"); nvic=CNT.get("n_victim_rows","n/a")
claim=(f"Measurement and limits entry; no new source is claimed. Forced Level-2 aperture photometry in eight program-1055 (M13) F146 "
 f"exposures (four opening-mosaic pointings and four stare exposures, 66.41 s each, all 18 detectors) at the readout-predicted crosstalk "
 f"victim positions of {nagg} bright (AB_kron < 18) isolated cluster-star aggressors measures the crosstalk coefficient: victim flux per unit "
 f"aggressor flux, for intra-detector channel-to-channel coupling (32 readout segments, alternating-direction primary mapping and the inverted "
 f"alternate mapping as a control family) and for inter-detector coupling at the same science pixel and at its three mirror positions. "
 f"Diagonal shifted controls (+37,-29 and -29,+41 px) and a wrong-row control (same victim column, +61 rows) are measured at every primary victim. "
 f"Pooled clean coefficients (bootstrap errors, clustered by aggressor instance): intra-primary {fmt(b('intra_primary'))} +/- {fmt(se('intra_primary'))}; "
 f"intra-alternate {fmt(b('intra_alt'))} +/- {fmt(se('intra_alt'))}; inter-primary {fmt(b('inter_primary'))} +/- {fmt(se('inter_primary'))}; "
 f"inter mirrors {fmt(b('inter_mx'))}, {fmt(b('inter_my'))}, {fmt(b('inter_mxy'))}. "
 + (f"Families passing the frozen four-part detection gate: {', '.join(detected)}." if detected else "No family passes the frozen four-part detection gate (slope over 3 bootstrap SE, same-sign symmetric-clean slope over 2 SE, diagonal-control and wrong-row-control slopes at most half the primary).")
 + f" The corresponding frozen limits |b| + 2SE are: intra-primary {fmt(lim('intra_primary'))}, intra-alternate {fmt(lim('intra_alt'))}, "
 f"inter-primary {fmt(lim('inter_primary'))}, inter-mx {fmt(lim('inter_mx'))}, inter-my {fmt(lim('inter_my'))}, inter-mxy {fmt(lim('inter_mxy'))}. "
 f"Per-ordered-channel-pair (992 pairs) and per-detector-pair (306 pairs) coefficients, and splits by segment separation, detector, aggressor brightness, mosaic-versus-stare block, and distance from the cluster centre, are tabulated in tables.txt with bootstrap errors and gate outcomes; {npi_pass} of the {npi} intra pairs and {npe_pass} of the {npe} inter pairs pass a bare 3-sigma cut, against {0.0027*npi:.1f} and {0.0027*npe:.1f} expected by chance — an excess consistent with repeated stare measurements of the same aggressors treated as clustered instances and with pair-specific crowding, so no per-pair row is promoted to a detection. "
 f"Planted synthetic ghosts at known coefficients are recovered with slope ratios (recovered/planted, control-subtracted): +2e-4 -> {num(p2.get('ratio_intercept'),3)} (n={p2.get('n','n/a')}), "
 f"-2e-4 -> {num(pm2.get('ratio_intercept'),3)} (n={pm2.get('n','n/a')}), +5e-5 -> {num(p05.get('ratio_intercept'),3)} (n={p05.get('n','n/a')}). "
 f"In the crowded M13 core the victim-clean subset is the headline sample; clean and all-rows fits are both tabulated and any sign disagreement is stated there.")
inferred_detected = ("A nonzero pooled coefficient for a family passing the frozen gate is a measured readout-crosstalk term for program 1055 with the stated magnitude and sign; families failing the gate are reported as limits |b| + 2SE, which bound any coupling of the tested mapping at that level for the sampled exposures.")
inferred_null = ("No tested mapping shows a coefficient above its frozen limit in the clean pooled sample: any intra-channel or inter-detector crosstalk in program 1055 F146 is bounded by the tabulated limits (simultaneous-readout coupling below roughly the intra-primary limit, same-pixel inter-detector coupling below the inter-primary limit), for aggressors in the sampled brightness range and mappings tested. The alternate-parity and mirror families bound the same couplings under the inverted/detector-mirrored mappings.")
entry=f"""---
id: roman-m13-1055-crosstalk-coefficient-measurement
name: 'Roman WFI crosstalk coefficients in M13 (program 1055): intra-channel and inter-detector slopes from bright cluster stars, with shifted controls'
short_description: 'M13 1055 crosstalk coefficients: intra/inter-detector slopes with shifted controls; limits only, no new source'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: m13-1055-crosstalk-coefficient-measurement
batch_count: {int(nagg) if str(nagg).isdigit() else 1502}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-1055-crosstalk-coefficient-measurement/crosstalk_stamps.png
    label: 'Pixel stamps for the six strongest clean intra-primary victim apertures in program 1055 (aggressor left, predicted victim right; cyan cross = aperture centre). Diagnostics in a crowded field, shown with the pooled gate outcome in the text, not as individual detections.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-crosstalk-coefficient-measurement/crosstalk_m13.png
  figure_caption: 'Top left: pooled clean family coefficients with bootstrap errors, diagonal-control (open squares) and wrong-row-control (open triangles) slopes. Top right: binned median victim flux against aggressor flux for intra-primary centres, diagonal controls, and inter-primary centres, with the intra-primary fit. Bottom left: intra-primary coefficient by relative readout-segment separation. Bottom right: inter-primary coefficient by victim detector.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055
summary_rows:
- label: 'Searched'
  value: '8 program-1055 F146 exposures (4 mosaic pointings + 4 stare, 66.41 s), all 18 detectors'
  dim: '{nagg} bright isolated aggressor instances (AB_kron < 18); {nvic} usable victim/control aperture rows'
- label: 'Intra-detector coefficient (primary mapping)'
  value: 'b = {fmt(b("intra_primary"))} +/- {fmt(se("intra_primary"))} (bootstrap); limit |b|+2SE = {fmt(lim("intra_primary"))}'
  dim: 'Alternate-parity control family b = {fmt(b("intra_alt"))} +/- {fmt(se("intra_alt"))}'
- label: 'Inter-detector coefficient (same pixel)'
  value: 'b = {fmt(b("inter_primary"))} +/- {fmt(se("inter_primary"))} (bootstrap); limit |b|+2SE = {fmt(lim("inter_primary"))}'
  dim: 'Mirror families mx/my/mxy in tables.txt'
- label: 'Detection gate'
  value: '{", ".join(detected) if detected else "no family passes the frozen four-part gate"}'
  dim: '3SE slope, symmetric-clean, diagonal-control and wrong-row-control conditions (RULES.md)'
- label: 'Controls'
  value: 'Diagonal shifted and wrong-row control slopes tabulated per family; planted ghosts recovered (see claim)'
  dim: 'Victim-clean (no catalogue source within 6 px) is the headline subset in this crowded core field'
- label: 'Per-pair tables'
  value: '992 ordered intra channel pairs and 306 ordered inter detector pairs with n, b, SE, limit, gate outcome'
  dim: 'A few 3-sigma rows expected by chance among 992 pairs; labelled in tables.txt'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 F146 stare); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Clean pooled crosstalk coefficients and limits are in tables.txt; per-pair coefficients for channel/detector checks are tabulated there'
reproduce:
  command: 'sh findings/code/roman-m13-1055-crosstalk-coefficient-measurement/run_all.sh'
  files:
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any victim flux was measured'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/01_select.py
    label: 'Sampled-exposure list and aggressor selection from Level-4 catalogues by HTTP range reads'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/02_measure.py
    label: 'Victim and control position generation (frozen readout geometry) and forced Level-2 aperture photometry'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/03_planted.py
    label: 'Standalone planted-ghost recovery at known coefficients +2e-4, -2e-4, +5e-5'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/04_fit.py
    label: 'Clipped-OLS coefficients, cluster-bootstrap errors, frozen detection gate, per-pair and split tables'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/05_fig.py
    label: 'Main coefficient figure and strongest-victim stamp figure'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/aplib.py
    label: 'Aperture photometry (estimator copied from the frozen program-1055 persistence measurement)'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied from the project persistence code)'
  - path: findings/code/roman-m13-1055-crosstalk-coefficient-measurement/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns (copied from the project persistence code)'
  - path: findings/assets/roman-m13-1055-crosstalk-coefficient-measurement/crosstalk_m13.png
    label: 'Main figure: pooled family coefficients with controls, binned victim-versus-aggressor medians, segment-separation and victim-detector splits'
  - path: findings/assets/roman-m13-1055-crosstalk-coefficient-measurement/crosstalk_stamps.png
    label: 'Pixel stamps for the six strongest clean intra-primary victims with their aggressors'
  - path: findings/assets/roman-m13-1055-crosstalk-coefficient-measurement/tables.txt
    label: 'Family coefficients, controls, gate outcomes, splits, and the full 992-pair and 306-pair tables'
---

## Evidence

This entry measures electrical crosstalk in the Roman Wide Field Instrument from the M13 commissioning stare (program 1055, F146), using bright cluster stars as aggressors. It is distinct from the candidate-specific crosstalk vetting applied to two program-1062 difference candidates (a yes/no contamination check on two objects): here the coefficient (victim flux per unit aggressor flux) is measured for intra-detector channel-to-channel coupling and for inter-detector coupling, pooled and per ordered pair, with shifted and wrong-row controls and a planted-ghost recovery. Only program-1055 F146 exposures are used; no number from any other program or field is pooled.

The readout geometry is frozen in the dated rules before any victim flux was measured: science columns map to raw columns with a +4 offset, the detector is read through 32 segments of 128 columns, alternate segments read in opposite directions (the primary intra-detector mapping), all segments of a row are read simultaneously, and inter-detector coupling is tested at the same science pixel and at its three mirror positions. The inverted-parity intra mapping is measured as a control family. Victims are measured on the same exposure as the aggressor (intra on the aggressor detector, inter on each other detector), with diagonal shifted controls (+37,-29 and -29,+41 px) for the primary families and a wrong-row control (+61 rows, same column and segment, read at a different time) for the intra-primary family.

## Measured

- **Sample (frozen before measuring).** Eight F146 exposures of 66.41 s: the four opening-mosaic pointings of the October block (last exposure of each pointing pair, about 205 arcsec steps) and four stare exposures (October index 200; November indices 100, 300, 600), all 18 detectors, 144 Level-2 detector images read by HTTP range requests (nothing written to disk). Aggressors are Level-4 catalogue sources with AB_kron < 18, isolated (no source over 1% of their kron flux within 12 px), at most three brightest per (exposure, detector, AB bin): {nagg} aggressor instances in total. The mosaic pointings move the sky under a fixed detector pixel, which is the detector-versus-sky discrimination sample; the stare exposures repeat the same aggressors for noise averaging.
- **Photometry.** Forced aperture photometry with the estimator frozen for the program-1055 persistence measurement: r = 1.818 px primary aperture (r = 3.636 px also recorded), clipped-mean 10-16 px annulus sky excluding catalogue-source pixels, MAD errors; DQ-flagged apertures flagged on every row. The regressor is the same aperture measurement on the aggressor stamp in the same image, so saturated aggressors enter with their recorded (readout-chain) signal, which is what any readout crosstalk couples. In this crowded core field the headline sample is victim-clean (no catalogue source within 6 px of the victim centre) with no DQ-flagged aperture pixel; all-rows fits are tabulated alongside and sign disagreements stated. Clean counts per family are in tables.txt ({CC}).
- **Pooled coefficients.** Intra-primary b = {fmt(b("intra_primary"))} +/- {fmt(se("intra_primary"))} (cluster bootstrap over aggressor instances, 400 resamples); intra-alternate (parity control) b = {fmt(b("intra_alt"))} +/- {fmt(se("intra_alt"))}; inter-primary (same pixel) b = {fmt(b("inter_primary"))} +/- {fmt(se("inter_primary"))}; inter mirrors mx {fmt(b("inter_mx"))}, my {fmt(b("inter_my"))}, mxy {fmt(b("inter_mxy"))}. Diagonal-control and wrong-row-control slopes are tabulated per family in tables.txt and plotted in the main figure. Median-ratio estimates for AB < 16 aggressors (victim/aggressor, control-subtracted where controls exist) are tabulated in tables.txt alongside the regression slopes.
- **Per-pair coefficients.** All 992 ordered intra-detector channel pairs (pooled over detectors and exposures) and all 306 ordered inter-detector pairs are tabulated in tables.txt with n, slope, bootstrap error, the limit |b| + 2SE, and the 3-sigma flag. Splits by relative segment separation (1-31), detector, aggressor AB bin, mosaic-versus-stare block, and cluster-centric radius (inside/outside 120 arcsec of the header target position) are likewise tabulated. With 992 pairs, roughly three 3-sigma rows are expected by chance under the null; in fact {npi_pass} intra pairs and {npe_pass} inter detector pairs pass the bare cut. That excess warns that per-pair bootstrap errors are optimistic where the same aggressor is repeated across stare exposures or where a victim aperture sits in the wings of a catalogue source more than 6 px away (the clean criterion), so per-pair rows are tabled measurements only, and only the pooled families — where the shifted and wrong-row controls are also fitted — are subject to the four-part detection gate. The highest-significance intra pair in the table (segment 14 to 11, b = 5.1e-3) is flagged there for exactly this reason and is not claimed.
- **Planted recovery.** Synthetic ghost stamps of known coefficient (+2e-4, -2e-4, +5e-5) planted at empty victim positions are recovered by the identical aperture code and regression with slope ratios +2e-4 -> {num(p2.get('ratio_intercept'),3)}, -2e-4 -> {num(pm2.get('ratio_intercept'),3)}, +5e-5 -> {num(p05.get('ratio_intercept'),3)} (control-subtracted estimator; n per coefficient in tables.txt), so the photometry and regression recover a planted coupling of either sign at these levels. The stamp figure shows the six strongest clean intra-primary victim apertures as diagnostics: in a crowded core field the largest single apertures are expected to include sky fluctuations, which is why the headline is the pooled, control-subtracted coefficient and its frozen gate, not individual stamps.

## Inferred

{inferred_detected if detected else inferred_null} A claimed faint source at a readout-simultaneous pixel of a very bright star in this data set should be compared against these coefficients before being attributed to the sky: at the tabulated limits, a 1e7 nJy aggressor (AB about 14.4) would contribute at most the limit times 1e7 nJy at each victim position, which for the pooled limits is at the tens-to-hundreds of nJy level — relevant to faint-source work near bright cluster stars, and negligible for bright sources. Per-pair limits in tables.txt should be used for channel- or detector-specific checks rather than the pooled values where a pair is concerned.

## Confidence

Confidence rests on the frozen procedure: geometry and gates fixed before counting, shifted and wrong-row controls measured at every primary victim, victim-clean and symmetric-clean subsets to control the crowded core, a mosaic-versus-stare split that changes the sky under fixed detector pixels, and a planted recovery of both signs. The main systematics are crowding at victim positions (quantified by the clean/not-clean and core-radius splits and the shifted controls) and saturated-aggressor flux definition (the regressor is the recorded aperture signal, which is the quantity a readout-chain coupling acts on; catalogue kron-based ratios are tabulated as a secondary estimator for AB < 16). Couplings at readout timings other than the simultaneous row (for example column- or frame-level effects), and mappings other than the tested parity/mirror families, are not constrained by this entry.

## Left out

- Crosstalk at other readout timings (row-to-row, frame-to-frame) and coupling into reference pixels: not tested.
- Other programs, filters, and exposure times: the measurement is restricted to program 1055 F146 by design; sibling per-field coefficients are separate entries.
- A channel-by-channel hardware correction model: per-pair coefficients are tabulated as measurements/limits, not fitted into a correction matrix.
- The working row-level measurement table is not bundled; the scripts rebuild it from the public bucket.

## Open questions

- Do the per-pair tables show structure (segment separation, specific channel or detector pairs) above the pooled limits once the sibling-field measurements are combined? The tables here define the per-pair precision in the M13 stare.
- A Level-1 ramp-level study could measure the coupling at the sample level (including negative lobes and timing offsets within a row) that aperture photometry on calibrated images integrates over.

## Reproduce

The attached code bundle contains the dated frozen rules, the sampled-exposure and aggressor selection, the frozen-geometry victim/control photometry, the standalone planted-ghost proof, the coefficient fits with bootstrap errors and the detection gate, the per-pair and split tables, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the coefficient tables are in tables.txt.
"""
open(SK+"roman-m13-1055-crosstalk-coefficient-measurement.md","w").write(entry)
print("WROTE entry; detected:",detected)
print("short_description chars:",len('M13 1055 crosstalk coefficients: intra/inter-detector slopes with shifted controls; limits only, no new source'))
