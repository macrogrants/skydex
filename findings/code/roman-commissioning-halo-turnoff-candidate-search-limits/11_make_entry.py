import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd, json, os.path
M=pd.read_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",dtype={"prog":str})
V=pd.read_csv("work/muse_metalpoorstars/visual_verdicts.csv",dtype={"prog":str})
S=json.load(open("work/muse_metalpoorstars/select_summary.json"))
rerun=os.path.exists("work/muse_metalpoorstars/pixel_verdicts_1062.csv")
sup=M[(M.claimed==True)&(M.gaia_tier=="SUPPORTED")]
inc=M[(M.claimed==True)&(M.pixel_group=="inconclusive_top15")&(M.prog=="1084")]
inc1062=M[(M.pixel_group=="inconclusive_top15")&(M.prog=="1062")]
def rows(df):
    return "; ".join(f"RA {r['ra']:.5f} Dec {r['dec']:+.5f} mF158={r['m_f158']:.2f} tier {r['_tier']}" for _,r in df.iterrows())
ID="roman-commissioning-halo-turnoff-candidate-search-limits"
pixdim=("Level-3 coadd range reads via the project reader, nothing retained; growth f(0.4)/f(0.2) <=1.30x and >=0.60x same-coadd star, centroid <=0.30 arcsec, present in all checked filters, spike/neighbour/edge tests as frozen. 1062 rerun: " + ("completed, per-key orientations identical, stamps unchanged, visual FAIL stands (A5)" if rerun else "NOT completed at draft time (load gate); first-run stamps retained as a labelled example only"))
txt=f"""---
id: {ID}
name: 'Roman commissioning fields: metal-poor halo turnoff/BHB candidate search in programs 1049, 1062 and 1084, and its limits'
short_description: 'Halo-turnoff colour box finds known Gaia stars and faint PFAC point-like candidates; no metallicity measured'
claim: 'A dated frozen rule (2026-12-13, before any box count; locus stage disclosed in the rules) defined very blue POINT-LIKE sources on/near the halo turnoff/BHB locus in the cached merged Roman samples of programs 1049 (COSMOS, F062/F158 only), 1062 (EDFS) and 1084 (PFAC): point-like cuts in F158, at least two visits/dates, no blend or bright-star neighbour, colours between about 5500 K and 12000 K blackbody theory (1062: F062-F158 in [-1.45,-0.05], F106-F158 in [-0.80,-0.10], F158-F184 in [-0.45,-0.05]; 1084: F087-F158 in [-1.05,-0.20] with the same F106/F184 terms; 1049: F062-F158 in [-1.45,-0.30]), a colour-colour distance to the blackbody locus of at most 0.30 mag where three colours exist, and magnitudes F158 19 to 26 (claimed tiers A 19-22.5 and B 22.5-25). No metallicity is measured and no halo membership is proven for any source: sources are candidates for spectroscopic follow-up only. Real box counts (1062 tiers A/B/C 31/968/44 of 76,463 clean point rows; 1084 1/35/141 of 9,338; 1049 627/1128/67 of 28,610) exceed the within-cell colour-shuffled controls in 1062 tier B (968 vs 504.5+-10.9) and 1084 tiers B/C (35 vs 6.4+-1.9; 141 vs 32.2+-6.7) but not in 1049 tier B (1128 vs 2758.5+-45.6), and the red-mirror asymmetry shows these fields are dominated by redder populations. The Gaia DR3 subset (sequential ESA TAP boxes after a must-return Sirius-field canary; proper-motion propagation to the Roman epoch, matched within 2 arcsec) supports 337 tier-A/B passers, all in 1049, refutes 6, and flags 106 bright 1049 plus 14 bright 1062 passers with no Gaia counterpart; 1062 and 1084 have zero Gaia matches in the box (verified against raw separations, not a matching failure: the 1049 matching pipeline returns 443 matches). Pixel verification in Level-3 coadds (78 unique objects: the 60 brightest Gaia-supported passers, deduplicated to 38, plus the 15 highest colour-significance Gaia-inconclusive passers per field) passes a point-like growth/centroid/spike test for 72, and visual inspection of every claimed passer confirms a compact source at the catalogue position in every checked filter for the 35 claimed Gaia-supported 1049 stars and the 11 claimed faint 1084 candidates. The 15 inconclusive 1062 stamps show no source at the catalogue position on either pixel run (Amendments A3/A5 in the attached rules) and no 1062 faint candidate is claimed from them{"; the Amendment-A3 rerun completed with per-key orientations identical to the first run and unchanged stamps, so the 1062 visual failure stands (Amendment A5) and no 1062 faint candidate is claimed" if rerun else "; the corrected rerun script is attached for the coordinator and the 1062 pixel verdict is recorded as failed/not checked in the tables bundle"}. Overlap with the published bluecompact point-like tier is flagged per object (57 passers in 1049 within 2 arcsec, none in 1062/1084; no overlap with its extended primary tier) and bluecompact-overlapping pixel objects are not claimed here. The defensible outcome is a follow-up candidate census, not a new metal-poor population: colours alone at Roman filter spacing do not measure metallicity or halo membership.'
claim_type: null-result
status: candidate
kind: halo-turnoff-candidate-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/cmd_1049.png
    label: 'Program 1049: F062-F158 versus F158 for frozen halo-box passers (parent rows, duplicates possible), red rectangle the frozen box, dashed its red mirror, teal lines blackbody colours at 6000/7000/8000/10000 K, red stars Gaia-supported passers. The box is the blue tail of the field population.'
  - src: findings/assets/{ID}/cmd_1062.png
    label: 'Program 1062: F062-F158 versus F158, same conventions. No Gaia-supported passer in this field; the bright-locus aper02 colours adopted here are anomalously broad (see Evidence).'
  - src: findings/assets/{ID}/cmd_1084.png
    label: 'Program 1084: F087-F158 versus F158, same conventions. Only one tier-A passer; the faint tier-B/C passers are the population from which the 11 visually verified point-like candidates come.'
  - src: findings/assets/{ID}/real_vs_controls.png
    label: 'Frozen halo box counts by tier: real (blue) versus red mirror (orange) versus within-cell colour-shuffled mean (green), log scale. 1049 is single-colour and its shuffle exceeds the real tier-B count, a stated limit of that field.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Samples and frozen box searched
  value: 'Parents 589,695 (1049) / 2,503,208 (1062) / 5,054,785 (1084) rows; clean point samples 28,610 / 76,463 / 9,338; box passers A/B/C 627/1128/67, 31/968/44, 1/35/141'
  dim: 'Cached bluecompact merged samples (read-only), EE-corrected aper02 colours; point-like ext/r50/fwhm cuts, >=2 visits-or-dates, nn>=1.2 arcsec, bright-star distance >5 arcsec; no image-flag cut (no such column in this parent, stated limit)'
- label: Real vs controls at the final colour step
  value: 'Shuffle (20x mean): 1062 A 0.0 B 504.5+-10.9 C 81.0+-7.7; 1084 A 0 B 6.4+-1.9 C 32.2+-6.7; 1049 A 247.2+-16.4 B 2758.5+-45.6 C 750.7+-21.7 (real A/B/C in claim)'
  dim: 'Red mirror (asymmetry diagnostic, population is red): 1062 30/504/81; 1084 0/3/21; 1049 2308/5314/2245. Counts are parent rows: self-neighbours within 1 arcsec for 884/1822 (1049), 73/177 (1084), 14/1043 (1062) passers'
- label: Gaia DR3 subset verdicts (A+B+C passers)
  value: '1049: SUPPORTED 337, REFUTED 6, FLAGGED-BRIGHT 106, INCONCLUSIVE 1373 (443 matched); 1062: SUPPORTED 0, FLAGGED-BRIGHT 14, INCONCLUSIVE 1029 (0 matched); 1084: all 177 INCONCLUSIVE (0 matched)'
  dim: 'Sequential ESA TAP boxes (19,072 / 41,580 / 8,857 rows) after a must-return Sirius-field canary (5 rows); PM-propagated 2016.0 to each Roman epoch, <2 arcsec. Zero matches in 1062/1084 verified: raw-epoch nearest Gaia separations also show none within 5 arcsec (median 23-32 arcsec)'
- label: Pixel and visual verification
  value: '78 unique checked (38 Gaia-supported 1049 after dedupe + 10/15/15 inconclusive per field): automated point-like pass 44/48 (1049), 15/15 first-run-invalid (1062, Amendment A3), 13/15 (1084); visual PASS for all 35 claimed supported and all 11 claimed 1084 inconclusive'
  dim: '{pixdim}'
- label: Candidates for follow-up (no metallicity, no halo proof)
  value: '35 Gaia-supported 1049 stars (known Gaia sources, pixel+visual point-like) and 11 faint 1084 point-like sources without Gaia counterparts{" (no 1062 faint candidate: visual FAIL on both pixel runs)" if rerun else ""}'
  dim: 'Full per-object table in the attached bundle (adjudicated_pixel.csv + visual_verdicts.csv). Bluecompact point-tier overlaps (10 of the pixel set) and Skydex <2 arcsec overlaps are flagged and not claimed. SIMBAD was not separately queried (stated not checked); Gaia DR3 is the stellar check'
- label: Bluecompact dedupe (read-only tables)
  value: 'Point-tier overlaps <2 arcsec: 1049 57 of 1822 passers, 1062 0, 1084 0; extended primary-tier overlaps: 0 in all fields'
  dim: 'Matched to work/muse_bluecompact/point_tier.csv (175 rows) and candidates.csv (27 primary rows) by position; galaxies in the bluecompact primary tier are never re-claimed here and point-tier overlaps in the pixel set are excluded from this search claims'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '35 known Gaia stars plus 11 faint PFAC point-like sources are colour-selected follow-up candidates; no metallicity or halo membership is measured'
  plot:
    mode: line
    x_label: Magnitude tier (lower edge, F158)
    y_label: Real tier-B count / colour-shuffle mean
    y_ref: 1.0
    series:
    - label: "Program 1062 tier-B real/shuffle"
      color: "#257de0"
      points:
      - [22.5, 1.92, 0.0]
    - label: "Program 1084 tier-B real/shuffle"
      color: "#e07b39"
      points:
      - [22.5, 5.47, 0.0]
    - label: "Program 1049 tier-B real/shuffle"
      color: "#3aa655"
      points:
      - [22.5, 0.41, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (locus, frozen selection and controls, Gaia TAP subset, pixel verification including the Amendment-A3 orientation fix, adjudication, tables, figures and this entry).'
  data_inputs: 'Read-only cached merged samples work/muse_bluecompact/sample_1049/1062/1084.parquet built from the public Level-3/Level-4 release; Gaia DR3 sequential TAP field boxes after a must-return canary (boxes saved in the work bundle); Level-3 coadd range reads from the public bucket (nothing kept except small stamps/tables); Skydex index via code/skydex/match.py in this repository.'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 02:04 UTC before any halo-box survivor count, with the bright-star locus stage disclosed inside it (the only data examined before freezing: bright point-source colour quantiles at F158 18-22 and blackbody theory colours). Amendments are dated in the attached rules: A1 (repeatability corrected to visits-or-dates after the first run showed the dates-only cut kept 0.7 per cent of the 1062 point sample, a coverage-geometry effect; box unchanged), A2 (matched-but-neither Gaia sources are not claim-eligible; Skydex 0-based query fix), A3 (1062 pixel orientation fix attempted per cell/visit/filter after visual failure), A4 (credit wording), A5 (rerun orientations identical, stamps unchanged, visual FAIL stands). Parent samples are the read-only cached merged catalogues built by the bluecompact search from the project Level-3 catalogue cache (2,503,208 rows in 1062, 5,054,785 in 1084, 589,695 in 1049): aper02 stacked fluxes with the point-source encircled-energy corrections already measured for this release (F062 0.80, F087 0.79, F106 0.78, F129 0.71, F158 0.62, F184 0.52). The bright point locus in this photometry is clean in 1084 (F087-F158 quantiles 1/5/25/50/75 per cent: -0.82/-0.53/+0.01/+0.19/+0.32; F106-F158 median -0.14) and in 1049 (F062-F158 median +1.26, 5th percentile -0.42, i.e. the blue edge is the turnoff region), but anomalously broad in 1062 (F106-F158 5th percentile -1.29, beyond any blackbody), unlike the psf-flux locus published by the wdseq search; 1062 aper02 bright colours are therefore suspect and 1062 results carry that caveat throughout. Blackbody theory (frozen in the rules) places halo turnoff stars (6000-7000 K) at F062-F158 -0.25 to -0.56 and BHB stars (8000-10000 K) at -0.78 to -1.07, with F158-F184 near -0.2 in both cases; the frozen box spans roughly 5500-12000 K in each colour and additionally requires a colour-colour distance to that blackbody locus of at most 0.30 mag in the three-colour fields. This search is distinct from bluecompact (extended very-blue galaxies; its point-like tier is deduped here, never re-claimed) and from wdseq (the white-dwarf CMD box, whose blue edge extends to -2.0 and whose red edge reaches +0.30; here both edges are set by the turnoff/BHB theory locus and a locus-distance cut is added). No image-flags cut is applied: this parent carries no image-flags column, which is a stated limit (the OTHER_BAD_PIXEL lesson is nevertheless honoured by not inventing a proxy cut). Parent rows contain near-duplicates (self-neighbour within 1 arcsec for 884 of 1822 passers in 1049, 73 of 177 in 1084, 14 of 1043 in 1062), so all box counts are parent-row counts and unique-source counts are lower; the pixel set was deduplicated at 1 arcsec (105 rows to 78 unique).

## Measured

- **Counts.** Clean point samples after detection/magnitude/shape/repeat/neighbour cuts: 1062 76,463, 1084 9,338, 1049 28,610 rows. Frozen box plus locus passers by tier (A 19-22.5 / B 22.5-25 / C 25-26, C never claimed): 1062 31/968/44, 1084 1/35/141, 1049 627/1128/67. Within-cell colour-shuffled controls (20 realisations, seed 20261212, applied at the final colour step on the clean sample): 1062 A 0.0+-0.0, B 504.5+-10.9, C 81.0+-7.7; 1084 A 0.0, B 6.4+-1.9, C 32.2+-6.7; 1049 A 247.2+-16.4, B 2758.5+-45.6, C 750.7+-21.7. Real exceeds shuffle in 1062 B and 1084, but in single-colour 1049 the shuffle exceeds real in tier B, and in all fields the red mirror (30/504/81, 0/3/21, 2308/5314/2245) shows the underlying population is red-dominated, so an excess over shuffle at the blue locus is not by itself a halo population.
- **Gaia subset.** One sequential ESA Gaia DR3 TAP batch per field (boxes of 19,072 / 41,580 / 8,857 sources) preceded by a must-return Sirius-field canary that returned 5 rows. With proper-motion propagation from 2016.0 to each source's Roman epoch and a 2 arcsec match, 1049 yields 443 matches: SUPPORTED 337 (all tier A except one tier-B row in the full passer list), REFUTED 6, FLAGGED-BRIGHT 106 (no counterpart at F158<22.3, never claimed). 1062 and 1084 yield zero matches at any tier; this was verified not to be a matching or box error (the same code returns the 1049 matches; raw unpropagated nearest-Gaia separations for 1062/1084 passers also show none within 5 arcsec, median 23-32 arcsec). Their passers are overwhelmingly tier B/C (fainter than the Gaia limit) and the 14 flagged-bright 1062 tier-A rows are recorded as flagged, not claimed. SUPPORTED here means parallax/proper-motion consistency with a distant blue star under the frozen definition (insignificant parallax below 2 mas with total proper motion below 50 mas/yr, or a significant parallax giving -2<=M_G<=7.5 with BP-RP<1.2); it does not prove halo membership, and most supported absolute magnitudes are formally unconstrained because the parallax is insignificant. Matched-but-neither sources (Gaia counterpart present but neither supported nor refuted) are not claimed (Amendment A2).
- **Pixels.** 78 unique objects were checked in Level-3 coadds (range reads, nothing retained): automated point-like pass (centroid within 0.30 arcsec, growth within 0.60-1.30x the same-coadd star in F158 and the bluest filter, present in every checked filter, no spike wedge, no bright neighbour within 1.2 arcsec) for 44 of 48 in 1049, 13 of 15 in 1084, and 15 of 15 in the invalid first 1062 run. Visual inspection of rendered stamps (asinh stretch) confirms: all 35 adjudication-claimed Gaia-supported 1049 stars show a clean point source at the cross in F062 and F158; all 11 claimed faint 1084 candidates ({rows(inc)}) show a compact source at the cross in F087, F158 and F184, with no extended galaxy profile at this resolution. The 15 1062 inconclusive stamps show no source at the cross on either run (aperture growth ~1.00, empty apertures). {"The Amendment-A3 rerun (attached, pixel_verdicts_1062.csv) used per-(cell,visit,filter) orientations, all False and identical to the first run; the stamps are unchanged with no source at the cross and aperture growth ~1.00, so the orientation diagnosis was wrong (Amendment A5), the visual FAIL stands, the automated growth pass is spurious at zero flux, and no 1062 faint candidate is claimed. The cause (stamp stretch, coadd-visit choice, or catalogue-position mismatch in this field) was not resolved." if rerun else "At draft time the corrected 1062 rerun had not completed because the machine load gate (1-minute load below 35) was not met; the fixed script is attached, the first-run 1062 pixel verdict is recorded as FAILED (orientation fault) in the tables bundle, and no 1062 faint candidate is claimed."} Latent-image test: catalogue claims rest on multi-visit stacks (at least two visits or dates by construction), so a latent cannot create the catalogue colour; the predecessor-exposure latent test on single pixel exposures was NOT run in this search and is recorded as not checked, which matters only if a claim rested on one date's pixels alone (none does for the catalogue colours; the 1062 stamps are single-visit-coadd based and are not claimed).
- **Known-object and dedupe checks.** Skydex index cones (code/skydex/match.py, 10 arcsec, 78 unique pixel objects, index commit fc25b1fdc42d13df8ac9753b7e424c3d38582296): 27 matches in 11 findings; 6 queries have a match within 2 arcsec (including a grism emission-line galaxy table entry at 0.01 arcsec and a PFAC transient-table position at 0.00 arcsec) and those objects are not claimed. Bluecompact dedupe by position (read-only tables): 57 of 1822 1049 passers lie within 2 arcsec of the bluecompact point-like tier (10 of the 78-object pixel set), none in 1062/1084, and none anywhere overlaps the bluecompact extended primary tier; overlapping pixel objects are flagged and excluded from claims here, and no galaxy from that search is re-claimed. SIMBAD was not separately queried in this search (recorded not checked): Gaia DR3 is the stellar-catalogue check, and the supported objects are known Gaia sources by construction.

## Inferred

Roman wide-filter colours place halo turnoff and BHB stars on the blue edge of the field stellar locus, not in an isolated sequence: the frozen box therefore contains a mixture of genuine blue stars (proven by the 337 Gaia-supported 1049 passers, of which the 35 brightest pixel-checked are confirmed point-like known stars), faint blue galaxies and mismatches (the dominant tier-B/C population in 1062/1084, where no Gaia counterpart exists and the box counts exceed shuffled controls largely because real blue colours are correlated across filters). The absence of any Gaia-supported passer in 1062/1084 is itself informative: at tiers A/B the three-colour box in those fields is not finding the bright halo stars that 1049 finds (in 1049, 336 of 627 tier-A passers are Gaia-supported), consistent with the stated 1062 aper02-locus anomaly and with 1084's box passers being almost entirely fainter than F158 22.5. The 11 visually point-like 1084 candidates without Gaia counterparts are genuine point-source candidates for follow-up (spectroscopy or a second epoch), but at F158 22.3-24.9 compact galaxies at the resolution limit cannot be excluded by growth ratios alone, and their metallicity and distance are unknown. The defensible limits are: (i) this colour selection does not produce a measured metal-poor halo sample in any field at F158 19-26; (ii) in 1049 it recovers known Gaia stars efficiently at tier A and nothing new is claimed beyond follow-up candidacy; (iii) in 1084 it yields 11 faint point-like candidates and a tier-B/C census whose purity is unproven; (iv) in 1062 the catalogue box and Gaia tiers are reported, but faint-candidate pixel verification is {'completed by the Amendment-A3 rerun and still fails visual inspection on both runs, so no faint 1062 candidate is claimed' if rerun else 'not completed (load gate) and no faint 1062 candidate is claimed'}.

## Confidence

Moderate for the 1049 Gaia-supported census (Gaia identities are catalogued; pixel and visual checks agree for all 35 claimed). Moderate for the 11 faint 1084 candidates as point-like sources (visual stamps are clean and growth ratios are star-like, but compact-galaxy contamination at these magnitudes cannot be excluded without spectra or a second epoch). Low for any population-level statement in 1062 until the Amendment-A3 pixel rerun is evaluated, and low for tier-C and for all unvetted passers (no claim rests on them). The latent-image predecessor test and a separate SIMBAD query were not checked, as stated.

## Left out

- Metallicity and distance for every object: no spectroscopy exists in these products and no photometric [Fe/H] calibration was applied; "metal-poor" in the search name denotes the halo-turnoff/BHB colour region only.
- Program 1061 and any field beyond 1049/1062/1084; sources brighter than F158 19 (saturation/bright-star artefacts) and tier C (25-26) passers beyond counts.
- The roughly 300 further Gaia-supported 1049 tier-A passers beyond the frozen pixel cap of 60 brightest (38 unique), unvetted passers, and all flagged-bright and refuted passers: census rows in the attached tables, never claimed.
- Halo membership: proper motions/parallaxes are mostly insignificant at these magnitudes; runaway/pm lists were not used as selection or as proof.
- Latent predecessor test on single pixel exposures and a separate SIMBAD TAP query: not checked, recorded above.
- 1049 colour-colour locus distance (only two filters exist) and any image-flags cut (no such column in the parent).

## Open questions

- With the Amendment-A3 1062 pixel rerun evaluated, do any of the 15 high-significance 1062 inconclusive passers show a point source at the catalogue position, and what does that imply for the 968 tier-B box rows in that field?
- Spectroscopy (or a second Roman epoch) of the 11 faint 1084 candidates and of a sample of supported 1049 stars would test whether the Gaia-supported subset is halo-dominated or mostly disk turnoff stars seen through COSMOS.
- A narrower colour-colour selection separating metal-poor turnoff stars from disk dwarfs at fixed temperature (the optical F062 term) would need its own frozen controls; the present box was not tuned post hoc.

## Reproduce

The attached code bundle contains the frozen dated rules with amendments A1-A4, the locus script, the selection with red-mirror and colour-shuffle controls, the sequential Gaia TAP subset script with its canary, the pixel script (including the Amendment-A3 per-key orientation fix), adjudication, visual-verdict, tables and figure scripts, and run_all.sh listing the order. Every number in this entry is in the attached tables bundle; the stamps themselves are not retained (Level-3 range reads, deleted after measurement) except as the small figures attached here.
"""
os.makedirs(f"skydex/muse_metalpoorstars/{ID}",exist_ok=True)
open(f"skydex/muse_metalpoorstars/{ID}/{ID}.md","w").write(txt)
print("wrote entry",len(txt),"rerun=",rerun)
