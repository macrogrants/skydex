# muse_lmcyso frozen rules — LMC YSO candidate census (1006 colours + 1018 variability)

Frozen 2026-12-13T04:04Z, BEFORE any YSO colour box was counted on field
sources. Calibration seen before freezing: step-zero audit (00_stepzero.py:
inventory, saturation by magnitude, variability ensemble MADs by magnitude,
Planck + disk-dust + reddening model colours) and parent calibration
aggregates (02_parent.py: locus percentiles and SIMBAD/ext matched quantiles
per class, no box applied). No amendment changes a threshold after counting;
any later change must be appended dated with reason.

## Novelty (checked 2026-12-13 before counting)
Skydex index (work/skydex_index/findings.csv): YSO rows are Cep OB3b and
outer-Galactic-plane eruptive YSOs only. gh PR search (macrogrants/skydex,
"YSO" and "young stellar LMC"): PR942 Orion YSO colour census (Galactic
Orion, colours only), PR930 Orion variability; no LMC YSO entry.
code/muse_*: muse_orionyso (Galactic, distinct), muse_lmcpn (PN blue box on
same colours, different class), muse_lmcwr (WR blue+wind box), muse_lmcbe
(Be proxy), muse_lmcrgb (RGB/AGB CMD), muse_lmcmira (bright-red long trend,
mean F146 <=18.5 only, no IR-excess box). Verdict: DISTINCT, proceed.
If a duplicate LMC YSO census is found later, stop and hand off.

## Data and parent samples (frozen)
Program 1018 is F146-only (865 exposures: 2026-11-17 and 2026-11-29/30), so
it provides variability only. Colours come from program 1006 pointing visit
01001001 idx 047 (2026-11-09) through the lmcmira positional epoch join
(epochs_all.parquet, read-only) merged with lmcvar colors.parquet on
(det,sid); sid is the date-B reference row index (lmcmira Amendment A1).
Colour errors use sigma_mag = 1.0857/SNR per band from colors.parquet.
- common_valid: finite mean1018/magE1/magE2 and n1>=150 and n2>=450.
- Tier S (saturated-inclusive diagnostic): common_valid + finite
  F106/F129/F158/F184/F213 + SNR>=10 in those five + sharpness 0.35-1.10.
  No magnitude or saturation cut. Counts reported per magnitude bin with
  saturated fraction; NO per-star claim is made from Tier S.
- Tier U (primary, unsaturated): Tier S + sat1<=0.2 and sat2<=0.2 in both
  1018 epochs + 18.0<=m_f158<=23.0. Saturation audit (step-zero, measured):
  both-unsaturated fraction is 0.000 at m_f158<17.5, 0.035 at 17.5-18.0,
  0.929 at 18.0-18.5, >=0.99 at 18.5-20.0, falling to 0.905 at 22.5-23.0.
  The bright end saturates in the 66 s 1018 exposures; Tier U is the only
  tier used for candidates.

## Frozen colour box C (red excess; theory + known-YSO aggregates)
Primary C (all required, Tier U or Tier S as labelled):
  c158_213 >= +0.10 and >=3 sigma above threshold
  c158_184 >= +0.05 and >=3 sigma above threshold
  c129_158 >= -0.25
  c106_158 >= -0.40
Strong tier: c158_213>=+0.30 and c158_184>=+0.15 (same other cuts).
Basis frozen here: pure photospheres in the model grid reach at most
c158_213=+0.22 / c158_184=+0.16 only for the reddest case (T=3000 K, Av=5);
T>=4000 K photospheres even at Av=5 stay <=-0.07 in c158_213. Disk-dust
models (dust at F213 = 1x photosphere) give c158_213=+0.13..+0.63 and at
>=2x give >=+0.38. Field Tier-U locus: median c158_213=-0.50, q99=-0.22;
median c158_184=-0.22, q99=-0.02. SIMBAD Y*O matched aggregates (n=21):
median c158_213=+0.14, c158_184=+0.16, c106_158=+0.11, m_f158=18.17.
Stated degeneracy: heavily reddened cool photospheres (carbon stars, AGB,
late M) can pass primary C; C is a red-excess screen, not a YSO proof.

## Frozen variability criteria (1018)
Epoch means: E0 = 1006 F146, E1 = 1018 date A, E2 = 1018 date B.
Ensemble correction per (detector x mean1018 magnitude cell) computed from
Tier-U rows only: median and MAD sigma of D21=E2-E1, D20=E2-E0, D21ap
(aperture E2-E1); fallback detector-wide then global, logged.
V21 pass: |corrected D21|>=0.25 mag AND >=6 ensemble sigma AND aperture
corrected D21 same sign and at least 50 percent of the PSF delta.
V20 add-on: same-sign corrected D20 with |D20|>=0.20 mag.
Tiers reported: C (colour only), CV (C and V21), CV2 (C and V21 and V20).
Variable-only (V21 without C) reported as a rate control, never promoted.

## Controls (frozen, identical code path)
1. Colour-shift: IR thresholds shifted by -0.30,-0.15,+0.15,+0.30 mag on
   both c158_213 and c158_184 (other cuts unchanged), Tier U, C and CV.
2. Blue mirror: c158_213<=-0.10 and c158_184<=-0.05 and c129_158<=-0.25
   and c106_158<=-0.40, Tier U, with and without V21.
3. Shuffle x20: permute (m_f184,m_f213) jointly within detector x 1-mag
   m_f158 bins in Tier U (seed 20261213), recompute colours, C and CV.
4. Reddened field stars: (a) model-grid pass fraction of pure photospheres
   Av=0..5 under C; (b) empirical red-no-excess control in Tier U:
   c106_158>=+0.10 and c158_213<0.0, report its V21 rate vs CV rate.
5. Positive controls: SIMBAD Y*O and Y*? (cone060 and 2-deg YSO cone,
   <1 arcsec, staged denominators matched/colourfinite/parentS/parentU/
   passC/passCV) and contaminant pass rates for Em*, Be*, PN, HII, C*,
   OGLE/Gaia ext groups matched to parentS. RR Lyrae negative control.

## Pixel verification (frozen)
Cap 60. Sample: top 60 CV passers (Tier U) by minimum IR significance
(min of the two IR colour significances); if fewer than 60 CV, fill with
top colour-only C passers to reach 60, labelled by tier in the table.
L2 cutouts (1006 pointing 01001001/047) in F158 and F213 at the catalogue
position (lmcpn calcut method). Pixel PASS requires all of:
 (i) peak SNR>=5, peak offset<=3 px, catalogue separation<1 arcsec in
     both F158 and F213 (lmcpn rule);
 (ii) aperture colour (3 px radius, 10-15 px annulus background)
     c158_213 >= 0.0 and within 0.40 mag of the catalogue colour;
 (iii) catalogue nearest neighbour >=1.0 arcsec (blend guard).
Latent test: for each F158/F213 detection, fetch the preceding exposure
on the same detector (any filter, by exposure time) at the same detector
pixel; latent PASS if predecessor centre (7x7) peak-minus-background is
<50 percent of the detection peak-minus-background in both filters.
Full predecessor test beyond the single preceding exposure: not checked.

## Disposition and known-object checks (frozen)
Every Tier-U C passer is dispositioned: known_YSO_SimBad (Y*O/Y*?/TT*/Or*
within 2 arcsec), known_other (any other SIMBAD otype within 2 arcsec or
ext-group match), artefact_pixel_fail, unmatched_pixel_pass_not_promoted,
colour_only_below_pixel_cap, no_pixel_coverage. Checks per passer:
SIMBAD cone060 + 2-deg YSO cone (<2 arcsec, with +60 arcsec Dec-shifted
control), VSX cone attempt via CDS TAP (failure recorded as not checked
with reason), Skydex index match.py. Tier-S colour passers are counted
and dispositioned by catalogue match only, never promoted.
A source is called a YSO candidate only if it is Tier U, passes C, CV,
and pixel+latent, and has no SIMBAD/ext/VSX known-object match. Even
then it is reported as a candidate, not a confirmed YSO.

## Draft, credit, staging (frozen)
House credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry must have claim: and reproduce: with files list naming every staged
code file; images.figure set if viewer is figure. Staging limits:
<=95 files, <4 MB total, <=500 KB per file, <=150 KB per image; staging
script fails on either limit and on leftover local paths (if-grep form),
with planted-bad-file proof in a scratch dry run; offline validator exit
recorded. Every figure is viewed before finishing; blank panels fixed.

## Amendments
None at freeze. Later amendments appended dated, with what had been seen.

## Amendment A1, 2026-12-13 (after first pixel run; colour/V thresholds unchanged)
Seen before this amendment: frozen-form pixel run on the cap-60 sample gave
peak pass 19/60, aperture pass 34/60, neighbour pass 19/60, frozen-form
latent pass 3/60, pixel pass 0/60.
Reason for amendment: the frozen-form latent test (predecessor peak at the
same pixel <50 percent of detection peak) is not valid when the predecessor
exposure shares the pointing, as the eight 1006 filters of pointing
01001001/047 do: the predecessor image then contains the source itself at
the same pixel, so a real steady source fails by construction. The
spec-compliant test (AGENTS_COMMON.md latent section) asks whether a
saturated or very bright star (roughly AB 17 or brighter) sat at that
detector pixel in the preceding exposure. Amendment: keep the frozen-form
columns (latent_pass, pixel_pass) unchanged in the table, and add
latent2_pass (predecessor aperture magnitude at the same pixel >17.5 in
both F158 and F213 predecessor exposures) and pixel_pass_amended
(peak + aperture + neighbour + latent2). Both counts are reported in the
entry; candidate promotion uses the amended form. No colour, variability,
or control threshold is changed. Two earlier pixel runs (rc=0 but all rows
errored on a column-type bug, then a scalar-index bug, 0/60) produced no
verdicts and were discarded before this amendment.
