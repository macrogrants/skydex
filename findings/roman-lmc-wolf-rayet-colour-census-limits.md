---
id: roman-lmc-wolf-rayet-colour-census-limits
name: "Roman commissioning LMC field (1018/1006): Wolf-Rayet colour census and saturation limits"
short_description: "LMC WR colour census (1006 colours): 10 unsaturated box passers, shuffle 1326; bright WR tier saturated"
claim: "A saturation-audited Wolf-Rayet colour census was measured in the Roman LMC field (program 1018, F146 only; colours from program 1006 visit 01001001 idx 047), with rules frozen on 2026-12-13 before any WR box was counted. The step-zero audit re-measures the lmcrgb saturation window: in common-valid stars the both-epoch unsaturated fraction is 0.000 in every 0.5-mag bin at F158 13.5-17.5, 0.035 at 17.5-18.0 and 0.929 at 18.0-18.5, while known WR stars are bright, so the WR regime is saturated. The unsaturated tail tier (Tier U: valid both dates, all-filter S/N cuts, sharpness 0.30-1.30, not extended, neighbour at least 1.2 arcsec, both-epoch saturated fraction at most 0.2, F158 18.0-23.0) contains 38876 isolated sources, of which 10 fall in the frozen WR box (F062-F158 at most -0.50, F087-F158 at most -0.30, F106-F158 at most -0.20, F158-F213 at least -0.40, F158-F184 at least -0.20, each IR colour at least 3 sigma above threshold). That count is far below its controls: shuffle x20 gives 1326 +/- 30, the -0.15 shift gives 405 and the mirror gives 13, so there is no excess over the smooth locus tail and no unsaturated WR candidate is claimed. The saturated-inclusive diagnostic tier (Tier S, F158 13.0-23.0, no saturation cut) contains 41924 sources and 13 in the box, the bright bins being saturated in essentially every exposure; those counts are diagnostic only and no star is claimed from them. Positive control: SIMBAD WR* within 2 degrees (107 rows) matches the primary catalogue 0 times within 1 arcsec, and the single footprint WR star (HD 35517, WC4) has no clean catalogue colours in either matched flow (recovery 0 of 1 finite), so the box sensitivity to real WR stars is unmeasurable in these catalogues and colours alone never prove WR status. All 10 Tier U passers were pixel-checked where the 1006 pointing covers them and dispositioned against SIMBAD and the Skydex index; dispositions are in Evidence. This entry is a scoped census/limits measurement, distinct from the faint Be-proxy search in the same field (PR929)."
claim_type: null-result
status: candidate
kind: lmc-wolf-rayet-colour-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/roman-lmc-wolf-rayet-colour-census-limits/colour_colour.png
  figure_caption: "Tier U parent colour-colour plane (F062-F158 vs F158-F213, 120000-source sample): red rectangle is the frozen WR box projection, red dots are the 10 Tier U passers, crosses are known Be*/Em* controls matched in this field."
  cutouts:
  - src: findings/assets/roman-lmc-wolf-rayet-colour-census-limits/saturation_counts.png
    label: "Tier S parent counts per 0.5-mag bin (bars, log), WR-box counts (red) and measured both-unsaturated fraction (green, right axis). Below F158 18 the unsaturated fraction is ~0."
  - src: findings/assets/roman-lmc-wolf-rayet-colour-census-limits/funnel_controls.png
    label: "Real box count vs frozen controls (IR shifts, photospheric mirror, x20 shuffle with error bars) per tier, log scale. Real is far below shuffle and the -0.15 shift."
  - src: findings/assets/roman-lmc-wolf-rayet-colour-census-limits/pixel_montage.png
    label: "L2 cutouts (1006 pointing) in F158 (left) and F213 (right) for pixel-covered Tier U passers; red cross = catalogue position. Passers without 1006/047 coverage have no panel."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Matched sample (step-zero audit)"
  value: "1861129 date-B rows; 815526 common; 745251 common-valid; Tier U parent 38876; Tier S parent 41924"
  dim: "1018 is F146-only (865 exposures); colours are program-1006 (visit 01001001 idx 047) joined on date-B sid as in lmcrgb/lmcmira; per-star 1018 saturation fractions are the saturation proxy (1006 saturation not directly flagged)"
- label: "Saturation (measured)"
  value: "Both-unsaturated fraction 0.000 at F158 13.5-17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5, at least 0.99 at 18.5-20.0 (common-valid)"
  dim: "Saturation_by_m158.csv in tables bundle; the bright WR regime sits where this fraction is ~0, hence the two-tier scope"
- label: "Tier U box counts"
  value: "10 of 38876 in frozen WR box; shuffle 1326+/-30; shift-0.15 405; mirror 13"
  dim: "Box: F062-F158<=-0.50, F087-F158<=-0.30, F106-F158<=-0.20, F158-F213>=-0.40, F158-F184>=-0.20, IR>=3sigma. No excess over controls; no candidate claimed."
- label: "Tier S diagnostic counts"
  value: "13 of 41924 in box; bright bins saturated"
  dim: "Saturated-inclusive diagnostic counts only; fluxes unreliable where saturated, no star claimed or named from this tier"
- label: "WR positive control"
  value: "SIMBAD WR* r=2deg cone 107 rows; matched <1as: primary flow 0, lmcbe flow 1 (HD 35517, no finite colours); colour-finite recovery 0 of 1"
  dim: "SIMBAD otype for WR stars is WR*; the invalid value WR used by earlier cones is corrected here (BAT99 109 must-return control)"
- label: "Pixel + catalogue disposition (Tier U)"
  value: "no_1006_047_coverage_pixel_not_checked:5; unmatched_pixel_pass:3; other_catalogued_TAP:1; artefact_pixel_fail:1"
  dim: "All 10 Tier U passers pixel-checked where 1006/047 covers them (cap 60 not binding); per-passer SIMBAD/Skydex disposition in Evidence and tables"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: saturation-audited WR colour census/limits; no new WR object claimed"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, frozen-rule census with controls and WR positive control, pixel verification, catalogue disposition, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcmira/lmcrgb matched_all (1018 epoch means with per-star saturation fractions joined to 1006 eight-filter colours on date-B sid), read-only lmcbe 1006/047 sample and chosen pointing (positive-control footprint test and pixel coverage), SIMBAD TAP cones (NGC 6543 and BAT99 109 must-return controls), Skydex index match.py."
---

## Evidence

Program 1018 has 865 exposures, all F146 (217 on 2026-11-17 and 648 on 2026-11-29/30; 101345 L4 catalogues in F146 and none in any other filter), centred near (80.35,-69.56), so it provides no colour on its own. Colours come from program 1006 pointing visit 01001001 idx 047 as in the earlier Be-colour and RGB-census work in this field, joined on the date-B catalogue sid. Step zero (00_stepzero.py) was run before any WR box was counted: 1861129 date-B rows, 815526 positional common rows, 745251 common-valid. Saturation was measured per F158 bin rather than assumed: the both-epoch unsaturated fraction (each epoch saturated fraction at most 0.2, from the earlier long-trend products, read-only) is 0.000 in every bin from 13.5 to 17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and at least 0.99 at 18.5-20.0. Wolf-Rayet stars are bright blue sources with free-free wind excess, i.e. they live mostly below F158 18 where that fraction is ~0, which is why the scope is an unsaturated tail plus a saturated-inclusive diagnostic tier with no per-star claims in the saturated regime. The first step-zero run used the invalid SIMBAD otype WR (rejected by SIMBAD TAP); the BAT99 109 must-return control (WR*, WN5h) exposed this, the query was corrected to WR* and rerun before freezing - the same invalid value had been used in the earlier lmcbe/lmcpn cones, whose WR contaminant rates should be read with that caveat.

Rules were frozen in a dated file on 2026-12-13 before counting. Model colours (Planck f_nu at Roman pivots plus a nu^0.6 free-free wind component and an 800K dust variant) give pure hot photospheres F158-F213 -0.59..-0.65 and F158-F184 -0.30..-0.33, while wind fractions of 1-3x the photosphere at F158 move them to -0.28..-0.40 and about -0.15..-0.21 respectively; the frozen thresholds -0.40/-0.20 sit between the photosphere and wind models and were not tuned on field counts. Two post-freeze debug amendments are recorded in the rules file: a shuffle-permutation bug (real counts unchanged on rerun) and a pixel-detector mapping fix (1018 and 1006 detector numbers differ for the same sky position; criteria unchanged).

## Measured

- **Frozen tiers and box.** Tier U (unsaturated tail): 38876 sources, 10 in box. Tier S (diagnostic, no saturation cut, F158 13-23): 41924 sources, 13 in box. Per-mag Tier U counts:
- m_F158 18.0-18.5: parent 2479, blue 7, box 0, both-unsat 1.000
- m_F158 18.5-19.0: parent 2553, blue 112, box 0, both-unsat 1.000
- m_F158 19.0-19.5: parent 1286, blue 242, box 0, both-unsat 1.000
- m_F158 19.5-20.0: parent 1464, blue 504, box 3, both-unsat 1.000
- m_F158 20.0-20.5: parent 2380, blue 995, box 1, both-unsat 1.000
- m_F158 20.5-21.0: parent 3795, blue 1700, box 1, both-unsat 1.000
- m_F158 21.0-21.5: parent 6369, blue 2536, box 2, both-unsat 1.000
- m_F158 21.5-22.0: parent 9725, blue 2957, box 0, both-unsat 1.000
- m_F158 22.0-22.5: parent 7963, blue 1335, box 1, both-unsat 1.000
- m_F158 22.5-23.0: parent 862, blue 27, box 2, both-unsat 1.000
- Per-mag Tier S counts (diagnostic; bright bins saturated):
- m_F158 13.0-13.5: parent 0, blue 0, box 0, both-unsat nan
- m_F158 13.5-14.0: parent 0, blue 0, box 0, both-unsat nan
- m_F158 14.0-14.5: parent 0, blue 0, box 0, both-unsat nan
- m_F158 14.5-15.0: parent 0, blue 0, box 0, both-unsat nan
- m_F158 15.0-15.5: parent 4, blue 0, box 0, both-unsat 0.000
- m_F158 15.5-16.0: parent 205, blue 0, box 0, both-unsat 0.000
- m_F158 16.0-16.5: parent 490, blue 6, box 0, both-unsat 0.000
- m_F158 16.5-17.0: parent 455, blue 8, box 1, both-unsat 0.000
- m_F158 17.0-17.5: parent 646, blue 17, box 0, both-unsat 0.000
- m_F158 17.5-18.0: parent 691, blue 30, box 2, both-unsat 0.036
- m_F158 18.0-18.5: parent 2665, blue 55, box 0, both-unsat 0.930
- m_F158 18.5-19.0: parent 2561, blue 114, box 0, both-unsat 0.997
- m_F158 19.0-19.5: parent 1290, blue 243, box 0, both-unsat 0.997
- m_F158 19.5-20.0: parent 1468, blue 508, box 3, both-unsat 0.997
- m_F158 20.0-20.5: parent 2385, blue 995, box 1, both-unsat 0.998
- m_F158 20.5-21.0: parent 3814, blue 1709, box 1, both-unsat 0.995
- m_F158 21.0-21.5: parent 6412, blue 2549, box 2, both-unsat 0.993
- m_F158 21.5-22.0: parent 9838, blue 2973, box 0, both-unsat 0.989
- m_F158 22.0-22.5: parent 8099, blue 1346, box 1, both-unsat 0.983
- m_F158 22.5-23.0: parent 901, blue 30, box 2, both-unsat 0.957
- m_F158 23.0-23.5: parent 0, blue 0, box 0, both-unsat nan
- **Controls at the same cuts.** Tier U: real 10, shift+0.30 1, shift+0.15 1, shift-0.15 405, shift-0.30 6214, mirror 13, shuffle x20 1326 +/- 30, blue-pass locus beyond IR thresholds 54 of 10415 blue-pass. Tier S: real 13, shift+0.30 1, shift+0.15 1, shift-0.15 441, shift-0.30 6364, mirror 13, shuffle x20 1358 +/- 21. The real count is far below the shuffle and the -0.15 shift in both tiers: the box selects a smooth locus tail with no excess, exactly as in the faint Be-proxy search (PR929) whose shuffle was 21301 +/- 126 against 1667 real. This census is distinct from that entry: PR929 used a faint unsaturated parent (F158>=17.5) with looser blue cuts as a Be-disk proxy, while this entry extends to the bright saturated WR regime as diagnostic counts plus a stricter-blue unsaturated tail, and tests WR stars directly as the positive control.
- **Positive control (known WR stars).** SIMBAD otype WR*, cone r=2.0 deg at (80.3867,-69.5657): 107 rows. HD 35517 (WC4+O, sep 0.218 deg from cone centre) is the only WR* within 0.45 deg; the next nearest are 0.45-0.52 deg away, outside the 1018 footprint. Matched within 1 arcsec: primary matched catalogue 0 of 107 (nearest row 7.5 arcsec from HD 35517 - the star is absent/fragmented in the 1018 search-star list); lmcbe 1006/047 sample inside the 1018 hull 1 of 107 (HD 35517 at 0.51 arcsec, whose nearest-row fluxes are fragmented with no F158/F213 flux and a wild F184 flux). Colour-finite recovery is therefore 0 of 1 and full-tier recovery 0 of 1 in both flows: saturation destroys the catalogue colours of the one footprint WR star, so box sensitivity to real WR stars is unmeasurable here rather than measured to be zero for a clean sample. Contaminant pass-through through the colour-only box (matched <1 arcsec, cone 0.45 deg): Be* 0/1 finite, Em* 6/15 finite, PN 1/12 finite, HII 0/2 finite - bright emission stars do occupy this box where their colours survive.
- **Pixel verification and disposition (Tier U, all 10; frozen cap 60 not binding).** L2 cutouts in F062/F146/F158/F184/F213 from the 1006 pointing, on the covering detector determined by sky position; five passers have no 1006/047 coverage (nearest sample row 33-194 arcsec away) and are recorded as pixel NOT CHECKED for coverage reasons, not as failures of the star. Adapted latent check (catalogued at SN>=5 in the earliest filter exposure on the covering detector) passes for the covered passers; the full same-detector predecessor-pixel latent test was NOT run. Per-passer disposition:
- (79.98381,-69.29495) det1018 wfi06 sid 8219 mF158 21.17 pixel_pass=True coverage=ok local=nan nan TAP=nan -> unmatched_pixel_pass
- (79.61353,-69.71492) det1018 wfi15 sid 23002 mF158 21.04 pixel_pass=False coverage=no_1006_047_coverage local=nan nan TAP=nan -> no_1006_047_coverage_pixel_not_checked
- (79.97975,-69.49923) det1018 wfi02 sid 11511 mF158 20.24 pixel_pass=True coverage=ok local=nan nan TAP=OGLE LMC-SC7 408196 -> other_catalogued_TAP
- (79.52695,-69.57727) det1018 wfi12 sid 12421 mF158 19.93 pixel_pass=False coverage=no_1006_047_coverage local=nan nan TAP=nan -> no_1006_047_coverage_pixel_not_checked
- (80.33948,-69.38821) det1018 wfi05 sid 50815 mF158 22.52 pixel_pass=True coverage=ok local=nan nan TAP=nan -> unmatched_pixel_pass
- (79.70777,-69.62162) det1018 wfi12 sid 64980 mF158 22.96 pixel_pass=False coverage=no_1006_047_coverage local=nan nan TAP=nan -> no_1006_047_coverage_pixel_not_checked
- (80.60669,-69.90285) det1018 wfi16 sid 9508 mF158 19.72 pixel_pass=True coverage=ok local=nan nan TAP=nan -> unmatched_pixel_pass
- (79.79673,-69.83707) det1018 wfi18 sid 11601 mF158 20.61 pixel_pass=False coverage=no_1006_047_coverage local=nan nan TAP=OGLE LMC-ECL-12659 -> no_1006_047_coverage_pixel_not_checked
- (79.98493,-69.70276) det1018 wfi14 sid 12276 mF158 19.75 pixel_pass=False coverage=ok local=nan nan TAP=nan -> artefact_pixel_fail
- (79.59583,-69.42690) det1018 wfi03 sid 44268 mF158 22.03 pixel_pass=False coverage=no_1006_047_coverage local=nan nan TAP=nan -> no_1006_047_coverage_pixel_not_checked
No passer is promoted to a WR candidate: the control counts already show no box excess, one covered passer has wild colours (F158-F184 +1.14, a likely mismatch/blend), and colours alone cannot prove WR status in any case.

## Inferred

The defensible result is a set of limits, not a WR sample. In the unsaturated window F158 18-23 the frozen WR box contains 10 isolated catalogue sources (10/38876), two orders of magnitude below the matched-shuffle expectation, so the unsaturated tail contains no measurable WR population in these catalogues - consistent with real WR stars being bright and saturated. In the saturated tier the same box contains 13 catalogue sources, of which the F158<18 subset is diagnostic only (both-unsaturated fraction ~0, fluxes unreliable, one footprint WR star fragmented in both matched flows). A reader must not convert either count into an LMC WR population without the stated saturation, coverage (five Tier U passers lack 1006/047 pixel coverage; the colour sample itself is the 1018 footprint), and box-degeneracy caveats, and must not read the lmcbe/lmcpn WR contaminant rates at face value (invalid SIMBAD otype in their cones).

## Confidence

High confidence in the audit numbers (direct counts: saturation fractions per mag bin, cut flow, real-vs-control counts, shuffle distribution) and in the zero colour-finite WR recovery (0 of 1 footprint WR star in two independent matched flows, with the fragmentation shown in the tables). Moderate confidence in the model-based threshold placement (Planck+wind grid spans the stated ranges; empirical Em* controls sit inside the box at 40% colour-pass). Low confidence in any purity reading of the 10 unsaturated passers, by design: controls exceed real counts by two orders of magnitude. Poisson errors on the smallest bins are available from the counts themselves; no other uncertainty is claimed.

## Left out

- Any per-star WR claim, including for the three bright saturated Tier S box sources and for HD 35517 itself (known WC4 star; its Roman catalogue colours are fragmented/saturated and no wing photometry was performed).
- The full same-detector predecessor-pixel latent test (adapted earliest-exposure catalogue check only, stated above); DESI/NED/Gaia per-passer queries beyond SIMBAD cones + Skydex index (not run).
- Sources failing common-valid, the isolated-source parent cuts (neighbour >=1.2 arcsec, sharpness, extension, per-filter S/N), or lacking 1006/047 pixel coverage: counted in the cut flow, not in tier denominators. The parent is an isolated-source subset of the field, so tier counts are not whole-field totals.
- F158 above 23.0 and any box variation after freezing (the per-mag tables let a reader apply other slices descriptively).
- Grism route: program-1028 LMC grism geometry failed frozen validation in earlier work (PR759); no dispersed-light data are used here.

