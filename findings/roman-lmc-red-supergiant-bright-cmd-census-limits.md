---
id: roman-lmc-red-supergiant-bright-cmd-census-limits
name: "Roman commissioning LMC field (1018/1006): bright red supergiant CMD census, saturation-audited limits"
short_description: "LMC bright-red RSG diagnostic census (F158<18): saturated counts measured, no per-star claims"
claim: "A catalogue-level bright-red census was measured in the Roman LMC field (program 1018, F146 only) using program-1006 eight-filter colours restricted to the 1018 footprint, with rules frozen on 2026-12-13 before the bright box was counted. This entry is the bright complement of the earlier unsaturated LMC RGB/AGB census (F158 at least 18): here the frozen parent is F158 12.0 to below 18.0, where the step-zero audit measures the both-epoch unsaturated fraction as 0.035 at F158 17.5-18.0 and 0.000 in every bin below 17.5 in common-valid rows. The saturated-inclusive diagnostic parent contains 16954 sources, of which 2554 fall in the frozen bright-red box R (F106-F158 at least 0.25 and F129-F158 at least 0.15, no upper colour bound) and only 14 fall in both box R and the unsaturated tail (both-epoch saturated fraction at most 0.2). Counts are therefore saturated-inclusive diagnostic catalogue counts plus a measured unsaturated tail; no individual saturated star is claimed as a red supergiant, and no completeness correction is applied. Shifted-box, blue-mirror, faint magnitude-shift, radial and OGLE/extended-catalogue overlap controls are reported, including the disposition that no labelled RSG catalogue is present in the on-disk ext_all product."
claim_type: null-result
status: candidate
kind: lmc-red-supergiant-bright-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/roman-lmc-red-supergiant-bright-cmd-census-limits/cmd_bright_overview.png
  figure_caption: "Left: bright saturated-inclusive CMD (F106-F158 vs F158, frozen red cuts at 0.25). Right: parent and in-box counts per 0.5-mag bin; bright fluxes are saturated (see saturation figure)."
  cutouts:
  - src: findings/assets/roman-lmc-red-supergiant-bright-cmd-census-limits/saturation_bright_overview.png
    label: "Left: measured both-epoch unsaturated fraction vs F158 magnitude. Right: fraction in box R for the saturated-inclusive parent and for the (near-empty) unsaturated tail."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Boundary vs earlier RGB/AGB census"
  value: "Here F158 below 18.0 (saturated regime); earlier census primary tier was F158 18.0-23.0 unsaturated"
  dim: "Disjoint by the frozen F158=18 boundary; the 18.0-18.5 bin is tabulated here only as a boundary reference"
- label: "Saturation (measured, step-zero)"
  value: "Both-unsaturated fraction 0.000 at F158 below 17.5; 0.035 at 17.5-18.0 in common-valid rows"
  dim: "Per-star 1018 saturated-exposure fractions from the earlier LMC products (read-only); 1006 saturation is not directly flagged and is not assumed away"
- label: "Bright parent and box R (diagnostic)"
  value: "16954 parentSbright; 2554 in box R (Sdiag); 14 in box R and unsaturated tail"
  dim: "Box R: F106-F158 at least 0.25 and F129-F158 at least 0.15; saturated-inclusive counts with unreliable fluxes, no star claimed"
- label: "Bright sub-band totals"
  value: "12-15: R 0/0; 15-16.5: R 1620/2873; 16.5-17.5: R 792/8031; 17.5-18: R 142/6050 (U 13)"
  dim: "Sub-band sums of the frozen 0.5-mag bins; the unsaturated tail lives only at the faint edge of this bright range"
- label: "Controls"
  value: "Shifted-box, blue-mirror and faint (18-23) same-colour counts in tables"
  dim: "Box R captures a red locus slice; purity as red supergiants is not claimed, and AGB/RGB-tip overlap at F158 14-18 is stated"
- label: "OGLE / ext overlap disposition"
  value: "No labelled RSG type in on-disk ext_all; OSARG/Mira/SRV/Gaia-LPV are bright-giant controls, YSO groups are SIMBAD Y*O/Y*? and VSX YSO only"
  dim: "1 arcsec offset-corrected matches; denominators per group in Evidence table; no new external catalogue query was made"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: saturation-audited bright-red diagnostic counts; no new-object or per-star RSG claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero saturation audit, frozen-rule bright census, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcrgb matched_all (lmcmira positional 1018 epochs joined to lmcvar 1006 colours on date-B det,sid, with per-star saturation fractions), read-only lmcvar ext_all and query_log, and read-only exposures_1018 index."
---

## Evidence

Program 1018 has 865 exposures, all F146, so it provides no colour alone. Colours come from program 1006 (visit 01001001, idx 047 pointing, as in the earlier LMC-variable, Be-colour and RGB/AGB work), joined on the date-B catalogue sid; sid is a per-date row index and was never joined across dates. The step-zero audit (00_stepzero.py) was run before the bright box was counted and is summarised here because it determines the scope:

- m_F158 14.0-14.5: n_valid=219, both-unsat fraction 0.000, S/N>=10 colour-finite 0.872, F062-finite 0.826, median F106-F158 0.479.
- m_F158 15.0-15.5: n_valid=874, both-unsat fraction 0.000, S/N>=10 colour-finite 0.984, F062-finite 0.969, median F106-F158 0.371.
- m_F158 16.0-16.5: n_valid=2222, both-unsat fraction 0.000, S/N>=10 colour-finite 0.998, F062-finite 0.995, median F106-F158 0.257.
- m_F158 17.0-17.5: n_valid=5060, both-unsat fraction 0.000, S/N>=10 colour-finite 0.997, F062-finite 0.998, median F106-F158 0.154.
- m_F158 17.5-18.0: n_valid=6138, both-unsat fraction 0.035, S/N>=10 colour-finite 0.998, F062-finite 0.998, median F106-F158 0.105.

In other words, measured (not assumed) saturation in 1018 removes clean fluxes for essentially the whole bright regime: every common-valid bin below F158 17.5 has a both-unsaturated fraction of 0.000, and the 17.5-18.0 transition bin is still overwhelmingly saturated. The earlier Mira-like long-trend entry (PR 933) found the same collapse for bright-red stars (55-star unsaturated parent) and reported saturated controls as a separate diagnostic tier with unreliable catalogue fluxes; the earlier RGB/AGB census (PR 940) measured the same saturation curve and restricted its primary tier to F158 at least 18, tabulating the bright bins only as a saturated diagnostic. The present entry is the complementary bright side of that boundary (F158 below 18), with a redder frozen box, an explicit unsaturated tail, shifted/magnitude controls, and an OGLE/ext overlap disposition; it does not re-claim the faint unsaturated census and it does not claim any saturated star individually.

Rules were frozen in a dated file on 2026-12-13 after the step-zero aggregates above and before the bright box was counted. The frozen bright-red box R (F106-F158 at least 0.25 and F129-F158 at least 0.15, no upper bound) is set below the q05 colours of the matched bright OSARG giants (RGB q05 F106-F158 0.267, AGB q05 0.321; F129-F158 q05 about 0.16 for both) and above the Planck 3500 K colours (F106-F158 +0.15 to +0.28, F129-F158 +0.01 to +0.07 for Av 0-1; 3000 K: +0.36 to +0.49 and +0.11 to +0.16), so it selects cool bright giants/supergiant-colour sources while excluding warmer giants. No box threshold was changed after counting. A descriptive cool subset (box R plus F062-F158 at least 1.0, finite) is tabulated per bin and is not a separate claim.

## Measured

- **Frozen parents.** Sdiag (saturated-inclusive diagnostic): common-valid, finite F106/F129/F158 at S/N at least 10, sharpness 0.35-1.10, F158 12.0 to below 18.0, no saturation cut: 16954 sources. Tier U (unsaturated tail): Sdiag plus both-epoch saturated fraction at most 0.2: 203 sources, of which 14 are in box R. Sdiag in box R: 2554; in the descriptive cool subset: 2459; in the earlier census box G (reference only): 8540. Per 0.5-mag bins:
- m_F158 12.0-12.5: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 12.5-13.0: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 13.0-13.5: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 13.5-14.0: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 14.0-14.5: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 14.5-15.0: parentSbright 0, tierU 0, inR(Sdiag) 0, inR(U) 0, inRcool 0, boxG-ref 0, fracR nan, both-unsat nan
- m_F158 15.0-15.5: parentSbright 7, tierU 0, inR(Sdiag) 6, inR(U) 0, inRcool 6, boxG-ref 6, fracR 0.857, both-unsat 0.000
- m_F158 15.5-16.0: parentSbright 716, tierU 0, inR(Sdiag) 518, inR(U) 0, inRcool 516, boxG-ref 619, fracR 0.723, both-unsat 0.000
- m_F158 16.0-16.5: parentSbright 2150, tierU 0, inR(Sdiag) 1096, inR(U) 0, inRcool 1078, boxG-ref 1678, fracR 0.510, both-unsat 0.000
- m_F158 16.5-17.0: parentSbright 3030, tierU 0, inR(Sdiag) 556, inR(U) 0, inRcool 503, boxG-ref 2216, fracR 0.183, both-unsat 0.000
- m_F158 17.0-17.5: parentSbright 5001, tierU 1, inR(Sdiag) 236, inR(U) 1, inRcool 220, boxG-ref 2587, fracR 0.047, both-unsat 0.000
- m_F158 17.5-18.0: parentSbright 6050, tierU 202, inR(Sdiag) 142, inR(U) 13, inRcool 136, boxG-ref 1434, fracR 0.023, both-unsat 0.033
- **Controls at the same cuts.** Sdiag: boxR 2554, c106+0.30 shift 62, c106-0.30 shift 3430, c129+0.30 shift 13, c129-0.30 shift 2878, blue mirror 490 (parent 16954). Tier U: boxR 14 of 203. Faint same-colour reference (F158 18-23, descriptive magnitude-shift control): boxR 2264 of 660747, boxG 5664. The red box is a locus slice at every magnitude; at 18-23 the same colours are the lower RGB/AGB regime of the earlier census, which is why this entry claims no purity and no total RSG population.
- **Radial / detector.** Descriptive annuli about (80.347,-69.555): r_lt0.15: 848/6122 = 0.1385; r_0.15_0.25: 805/5438 = 0.1480; r_0.25_0.35: 626/3923 = 0.1596; r_gt0.35: 275/1471 = 0.1869. Per-detector parent/box counts are in the attached tables. The field extends only about 0.42 deg from its centre, so outer annuli are not interpreted.
- **OGLE / extended-catalogue overlap disposition (on-disk, provenance).** The on-disk ext_all product (work/lmcvar/ext, built 2026-12-11 from OGLE3/OGLE4, EROS2, Gaia variable, VSX, SIMBAD and other cones listed in query_log.csv; read-only here) contains no vtype labelled RSG or supergiant: a direct count finds 0 rows with vtype containing SG/supergiant/RSG as a supergiant class. The closest bright red-giant controls are OGLE3/EROS2 OSARG RGB/AGB, Mira and SRV, and Gaia LPV; YSO disposition groups exist only as SIMBAD Y*O (55 ext rows), SIMBAD Y*? (6) and VSX YSO (2). Matches below are 1 arcsec offset-corrected to the stated Roman parent; Sdiag-only colour capture is among matched sources with both colours finite, and Tier U capture shows the saturation collapse directly.

| group | ext rows | matched common | matched parentSbright | both colours finite (S) | in R (S) | frac R of finite | in tierU (S) | both-unsat frac (S) |
|---|---|---|---|---|---|---|---|---|
| OGLE3_OSARG_RGB | 3536 | 692 | 12 | 12 | 6 | 0.500 | 0 | 0.000 |
| OGLE3_OSARG_AGB | 3313 | 646 | 9 | 9 | 2 | 0.222 | 0 | 0.000 |
| EROS2_OSARG_RGB | 594 | 102 | 4 | 4 | 2 | 0.500 | 0 | 0.000 |
| EROS2_OSARG_AGB | 1177 | 162 | 4 | 4 | 0 | 0.000 | 0 | 0.000 |
| OGLE3_Mira | 142 | 24 | 0 | 0 | 0 | nan | 0 | nan |
| OGLE3_SRV | 895 | 124 | 1 | 1 | 0 | 0.000 | 0 | 0.000 |
| Gaia_LPV | 2867 | 446 | 59 | 59 | 18 | 0.305 | 0 | 0.000 |
| OGLE4_RRLYR_neg | 1894 | 397 | 15 | 15 | 1 | 0.067 | 0 | 0.000 |
| SIMBAD_YSO_YstarO | 55 | 11 | 8 | 8 | 0 | 0.000 | 2 | 0.250 |
| SIMBAD_YSO_YstarQ | 6 | 1 | 0 | 0 | 0 | nan | 0 | nan |
| VSX_YSO | 2 | 1 | 0 | 0 | 0 | nan | 0 | nan |
| SIMBAD_WR | 4 | 0 | 0 | 0 | 0 | nan | 0 | nan |
| SIMBAD_sgm_sgb | 25 | 0 | 0 | 0 | 0 | nan | 0 | nan |

No labelled RSG positive control exists in this on-disk product, so RSG recovery cannot be measured from it; OSARG/Mira/Gaia-LPV capture fractions are bright-giant colour checks only, and the YSO-group rows are a disposition (how many known-YSO-type rows land in the bright parent/box), not a YSO claim. The RR Lyrae negative-control row shows the box is red-selective at faint magnitudes; at bright magnitudes RR Lyrae controls are essentially absent from the parent by magnitude.

## Inferred

The defensible measurement is narrow. In this 0.42-deg-radius LMC field, the frozen bright-red box contains 2554 saturated-inclusive catalogue sources at F158 below 18, but the measured both-unsaturated fraction is 0.000 below 17.5, so these are diagnostic counts in a defined CMD slice with unreliable saturated fluxes, overlapping luminous AGB and RGB-tip stars as well as any true red supergiants. Only the unsaturated tail (concentrated at 17.5-18.0) has catalogue fluxes that pass the stated saturation cuts, and even there no individual star is claimed: the deliverable is the per-mag/per-colour count table, the saturation curve, and the overlap disposition. A reader must not convert the Sdiag box count into an LMC RSG total, a mass function, or a per-star RSG list from these products.

## Confidence

High confidence in the step-zero saturation measurement (direct per-star fractions over at least 150+450 valid exposures in both epochs) and in the statement that clean bright fluxes do not exist in these catalogues below F158 17.5. Moderate confidence in box-R colour capture for bright giants (denominators per group above; reddest/mismatched controls are colour-incomplete). Low confidence in any purity interpretation of the Sdiag counts as red supergiants specifically; that ambiguity is the stated limit, not a hidden assumption. No completeness correction is applied; Poisson errors follow from the tabulated counts.

## Left out

- Per-star RSG identifications, wing/short-exposure photometry, and pixel verification: not performed and not claimed for saturated sources. No saturated star is named.
- A labelled RSG positive control: none exists in the on-disk ext_all product (see disposition above); no new external RSG/YSO catalogue was queried in this task.
- Sources outside common-valid, outside F158 12-18, or outside the 1018 footprint: counted in the step-zero flow where applicable, not in the bright parent. The earlier census covers the unsaturated 18-23 regime.
- 1006 saturation flags: the used colour product has no per-exposure saturation flag; 1018 saturation fractions plus the measured F158<18 regime are the stated proxy, exactly as audited.
- Skydex/TNS/SIMBAD per-source checks: not run, because no individual sources are claimed. The ext group matches above are the known-object disposition.
- Latent-image test: not applicable to a multi-epoch catalogue census with no single-date faint-source claim (medians over at least 150 and 450 exposures); saturated sources are treated as diagnostic counts only.

## Open questions

- Can unsaturated short-exposure or wing-only photometry recover fluxes for the F158 12-17.5 bright-red population well enough to separate red supergiants from luminous AGB stars in this field?
- What is the field-specific F158 magnitude of the AGB/RGB tip relative to the true RSG sequence in these colours, given that both are saturated here?
- Would a future release with matched 1006 saturation flags change the unsaturated-tail counts above the 17.5 boundary?

## Reproduce

The attached code bundle contains the dated frozen rules, the step-zero saturation audit, the frozen bright census with shifted/blue/faint controls and the ext overlap disposition, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
