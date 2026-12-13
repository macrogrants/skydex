---
id: roman-edfs-pfac-radio-counterpart-census-limits
name: 'Roman commissioning EDFS and PFAC: radio-counterpart census in programs 1062 and 1084'
short_description: 'VLASS/RACS counterparts in Roman 1062/1084: excess only for bright/extended Roman sources'
claim: 'A frozen radio-counterpart census in the Roman deep fields EDFS (program 1062, 0.914 deg2) and PFAC (program 1084, 2.289 deg2) matches clean VLASS (1084: 129 components) and RACS-low (1062: 92 sources) radio positions to deduplicated Roman catalogue sources, with +-30/60 arcsec shifted controls. In PFAC the excess is concentrated within 1 arcsec (80 real vs 25.8 shifted mean, about 54 true counterparts of 129) and, on the Roman side, within F158<25 (65 vs 2.5 shifted for mag<22; 32 vs 6.3 for 22-24), in extended sources (185 vs 103.8) and in moderately red F106-F158 colours. In EDFS the frozen 5 arcsec RACS radius shows no radio-start excess (73 real vs 74.5 shifted mean) because the beam-radius disc is chance-dominated at this catalogue density, although a <=1 arcsec excess (36 vs 23.0) and bright/red Roman-start excesses (F158<22: 58 vs 12.0; F062-F158>2.5: 59 vs 17.5) are present. Of 24 bright primary matches (VLASS>10 mJy, RACS>20 mJy), 23 have a named SIMBAD/NED radio, galaxy or AGN object in cone; the single uncatalogued case fails its F158 pixel check (no central source). No new radio sources are claimed. VLASS/FIRST have no coverage of EDFS and FIRST none of PFAC (VizieR table dec limit about 65 deg), so those nulls are coverage statements.'
claim_type: measurement
status: candidate
kind: radio-counterpart-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-edfs-pfac-radio-counterpart-census-limits/fig_sep_hist.png
    label: 'Radio sources by separation to the nearest deduplicated Roman source (bins 0-1,1-2,2-3,3-5,5-10,10-20 arcsec), real positions against the mean of eight +-30/60 arcsec shifted controls. Left: PFAC 1084 VLASS (129 sources; excess only in the first bin). Right: EDFS 1062 RACS-low (92 sources; small first-bin excess, no excess at the frozen 5 arcsec radius).'
  - src: findings/assets/roman-edfs-pfac-radio-counterpart-census-limits/fig_frac_mag.png
    label: 'Roman-start radio-matched fraction of deduplicated F158 sources by F158 magnitude bin, real (primary radius: VLASS 2 arcsec in 1084, RACS 5 arcsec in 1062) against the shifted-control mean fraction. The excess is confined to bright bins (F158<25 in both fields); faint bins are consistent with chance.'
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
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched
  value: '1084 PFAC: 129 clean VLASS components in 2.289 deg2 (470 cells); 1062 EDFS: 92 clean RACS-low sources in 0.914 deg2 (351 cells); VLASS/FIRST cones in 1062 and FIRST cone in 1084 returned 0 rows (coverage, see below)'
  dim: 'VizieR ASU cones (Harvard/CDS/IDIA mirrors) and CASDA TAP RACS-low grid, canaries 2026-12-13; frozen clean cuts in RULES'
- label: Radio-start excess (<=1 arcsec)
  value: '1084 VLASS: 80 real vs 25.8 shifted mean (excess ~54/129); 1062 RACS: 36 vs 23.0 (excess ~13/92)'
  dim: 'eight shifts +-30/60 arcsec; primary radii VLASS 2 arcsec (100 vs 71.4) and RACS 5 arcsec (73 vs 74.5, no excess at frozen radius)'
- label: Roman-start fraction vs F158 mag
  value: '1084: <22: 65 vs 2.5 shifted; 22-24: 32 vs 6.3; 24-25: 16 vs 7.5; >=25: no excess. 1062: <22: 58 vs 12.0; 22-24: 58 vs 30.0; >=25: no excess'
  dim: 'denominators 2,660,798 (1084) and 722,922 (1062) deduplicated F158 sources, pooled-catalogue level'
- label: Colour and type proxy
  value: '1084 F106-F158 0.5-1.5 excess (42 vs 12.8; 26 vs 2.6); 1062 F062-F158>1.5 excess (72 vs 44.9; >2.5: 59 vs 17.5); extended excess both fields, point-like deficit'
  dim: '1084 has no cached F062, so F106-F158 is used there (stated in RULES); colours need a colour-filter source within 1.5 arcsec'
- label: Bright matches dispositioned
  value: '24 bright primary matches: 23 have a named SIMBAD/NED radio/galaxy/AGN object in cone; 1 uncatalogued (VLASS J174606.95+734247.1, 13.1 mJy) fails its pixel check'
  dim: 'SIMBAD/NED cones 3 arcsec (VLASS) / 5 arcsec (RACS) at Roman positions, 24/24 answered both services'
- label: Pixel checks (highlighted subset)
  value: '7 stamps: brightest VLASS host strong central source; 3 others show central excess; RACS J035420 and the uncatalogued VLASS show no central F158 source; RACS J035248 aperture is NaN in stamp (no confirmed centre)'
  dim: 'F158 L3 coadds downloaded, measured, deleted; stamps rebuilt by 06_pixels.py'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Radio positions: VLASS QL Ep.1 (VizieR ASU), FIRST (VizieR ASU, coverage-limited), RACS-low (CASDA TAP); classifications: SIMBAD and NED TAP cones.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'VLASS PFAC excess ~54 true counterparts within 1 arcsec, confined to bright/extended Roman sources; RACS EDFS excess only at <=1 arcsec and in bright/red bins; no new radio sources claimed'
  plot:
    mode: line
    x_label: Separation upper edge (arcsec), counts per bin
    y_label: Count in bin
    y_ref: 0.5
    series:
    - label: 'PFAC 1084 VLASS real (129)'
      color: '#257de0'
      points:
      - [1, 80]
      - [2, 20]
      - [3, 11]
      - [5, 7]
      - [10, 0]
    - label: 'PFAC 1084 shifted mean (8 shifts)'
      color: '#e07b2a'
      points:
      - [1, 25.8]
      - [2, 45.4]
      - [3, 23.4]
      - [5, 16.6]
      - [10, 1.8]
    - label: 'EDFS 1062 RACS real (92)'
      color: '#2ca02c'
      points:
      - [1, 36]
      - [2, 30]
      - [3, 5]
      - [5, 2]
      - [10, 1]
    - label: 'EDFS 1062 shifted mean (8 shifts)'
      color: '#9467bd'
      points:
      - [1, 23.0]
      - [2, 30.4]
      - [3, 15.9]
      - [5, 4.4]
      - [10, 1.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the cached catalogues and the public TAP/ASU services.'
  data_inputs: 'Roman public bucket L4 per-visit sky-cell catalogues (cached under work/highz/cat for programs 1062 and 1084, read read-only) plus seven F158 L3 coadds downloaded, measured and deleted for pixel checks; VizieR ASU (VLASS/FIRST), CASDA TAP (RACS-low), SIMBAD Harvard TAP and NED TAP queries of 2026-12-13 with must-return canaries; the Skydex index in this repository via match.py'
---

## Evidence

This is the radio analogue of the published X-ray counterpart census (PR 761, programs 1049/1062): it starts from radio positions in the two remaining deep fields, EDFS (1062) and PFAC (1084), and asks which Roman sources they correspond to, with the same deduplicated-source method and shifted controls. It is distinct from the quasar-pair and AGN-offset searches that used VLASS/FIRST/RACS cones as ancillary known-object lists: here the radio catalogues are the primary sample and the Roman mag/colour/type fractions are the deliverable. The dated frozen rules (work bundle RULES.md) were written before any Roman matching, including radii, clean cuts, bins, controls, the bright-disposition rule, the pixel subset and the coverage statements; amendment A1 (1084 near-pole footprint, RACS fetch grid, FIRST dec probe) and the recorded canary failures predate matching. No new radio sources are claimed anywhere: "uncatalogued" below means only that no SIMBAD/NED object lies in the classification cone.

Catalogues and canaries (all queries 2026-12-13, generic client, one request at a time). FIRST via the VizieR ASU mirror is verified at 3C 273 (nearest FIRST source 0.62 arcsec). VLASS QL via the same route is verified at a moderate on-disk component (exact return), but cones at 3C 273 and 3C 286 returned zero rows: the QL component table evidently does not carry Jy-level sources, so VLASS results apply to the tabulated component range actually fetched (maximum clean in-footprint flux 392 mJy), not to Jy sources. RACS-low via CASDA TAP is verified at Pictor A (48 Jy source returned; its 36 arcsec centroid offset at 125 arcsec major axis is why the RACS annulus is reported separately from the 5 arcsec primary radius). SIMBAD Harvard TAP (M31 canary) and NED TAP (M31-cone canary) are verified for classification. Coverage, stated before fetching and confirmed by the fetched cones: VLASS and FIRST return zero rows in the 1062 cone (dec about -49, outside both surveys), and FIRST returns zero rows in the 1084 cone although a dec-62 probe cone returns 72 rows, dec 65 returns 1 and dec 68/70/73 return 0 - the VizieR FIRST table effectively ends near dec 65, so PFAC has no FIRST coverage in this table. RACS-low (888 MHz) is therefore the southern radio list for EDFS and VLASS the northern list for PFAC; RACS-mid and LoTSS were not added (frozen scope).

Footprints. 1062: cell-union squares, 351 cells, 0.914 deg2. 1084: near-pole projections, so membership is a great-circle distance to the nearest cell centre of at most 0.055 deg (amendment A1), 470 cells, 2.289 deg2. Roman sources are the cached L4 sky-cell rows with the frozen primary cut (det_significance>=5, psf_flux>0, psf S/N>=3; image flags recorded, not cut), deduplicated per filter on a 1 arcsec grid. Epochs: 1062 on 2026-09-29 and 2026-10-11 (six filters); 1084 from 2026-10-01 to 2026-12-01 (F087/F106/F129/F158/F184; no cached F062, hence the F106-F158 colour there).

## Measured

- **Radio-start (frozen primary radii VLASS 2 arcsec, RACS 5 arcsec; eight +-30/60 arcsec shifts).** PFAC VLASS: 129 clean components (296 in footprint of 778 in cone; QualFlag=0 and MainSample=1). Within 1 arcsec: 80 real vs shifted counts 21,28,31,26,22,24,26,28 (mean 25.8) - an excess of about 54 true counterparts, i.e. about 42% of the clean list, concentrated in the first bin (1-2 arcsec: 20 real vs 45.4 shifted mean, a deficit as expected when true mates sit inside 1 arcsec). At the frozen 2 arcsec radius: 100 real vs 71.4 shifted mean. By flux, the <=2 arcsec excess is present in every bin (<1 mJy: 4 vs 2.4; 1-3: 42 vs 27.0; 3-10: 39 vs 31.6; >10: 15 vs 10.4, shifted means). EDFS RACS: 92 clean sources. Within 1 arcsec: 36 real vs shifted mean 23.0 (excess about 13); within the frozen 5 arcsec radius: 73 real vs 74.5 shifted mean - no excess, because at 5 arcsec in a catalogue with 722,922 deduplicated F158 sources in 0.914 deg2 the disc is chance-dominated. The <=1 arcsec bin, not the 5 arcsec disc, carries the RACS signal; this is the same lesson as the X-ray census at 3 arcsec.
- **Roman-start fractions (denominators are pooled-catalogue deduplicated F158 sources: 722,922 in 1062, 2,660,798 in 1084; overlapping projections can repeat a source at >1 arcsec offsets, so these are catalogue-level, not unique-astrophysical-source, denominators).** PFAC: F158<22: 65 real vs 2.5 shifted (0.11% vs 0.004%); 22-24: 32 vs 6.3; 24-25: 16 vs 7.5; 25-26: 29 vs 26.3 (no excess); >26: no excess. Colour F106-F158: <0.5: 43 vs 55.6 (none); 0.5-1.0: 42 vs 12.8; 1.0-1.5: 26 vs 2.6; 1.5-2.5: 9 vs 0.5; >2.5: 0 vs 0 (3,755 sources, none matched). Type proxy: extended F158 sources 185 real vs 103.8 shifted; point-like 19 vs 34.9 (deficit); median semimajor of matched 0.40 arcsec vs 0.12 unmatched. EDFS: F158<22: 58 vs 12.0; 22-24: 58 vs 30.0; 24-25: 66 vs 49.9; >=25: no excess. Colour F062-F158: <1.5: no excess; 1.5-2.5: 72 vs 44.9; >2.5: 59 vs 17.5. Extended: 374 vs 344.8 (small excess); point-like: 109 vs 154.0 (deficit). In both fields the radio-matched Roman population is the bright, extended and (moderately) red tail, as expected for radio AGN/star-forming hosts above the Roman detection limit; the faint bins are consistent with chance alignments of the dense catalogues.
- **Bright matches (VLASS Ftot>10 mJy: 15; RACS total>20 mJy: 9), all dispositioned with SIMBAD and NED cones at the Roman positions (24/24 answered by both).** EDFS: three have galaxy hosts in cone (including a 2dFGRS red galaxy and a DES lens-galaxy system at z=0.66); the other six have NED WISEA/SUMSS radio/IR objects within 5 arcsec and no AGN type in cone. None of the nine is uncatalogued, and none is classified AGN/QSO by the cone types. PFAC: nine have a SIMBAD NVSS Rad source as the nearest object (the same known radio source at 1.4 GHz); one (J173922.58+730038.8, 51 mJy) has a SIMBAD BLL and NED QSO; one has an RX X-ray source at 2.97 arcsec; three have NED WISEA/4C objects and no SIMBAD object within 3 arcsec; one (J174606.95+734247.1, 13.1 mJy, Roman F158 mag 26.0 extended, separation 1.55 arcsec) has no SIMBAD or NED object within 3 arcsec and is the only uncatalogued case by the frozen definition. Full cone strings are in the attached tables.
- **Pixel checks (highlighted subset: top-3 brightest per field/catalogue plus the uncatalogued case, 7 stamps, F158 L3 coadds downloaded/measured/deleted).** The brightest PFAC match (VLASS J173205.13+734008.3, 392 mJy) shows a strong central source (1 arcsec mean 9.78 vs stamp median 0.18 in coadd units). J172845.36+722938.6 (291 mJy) and J173328.53+723451.6 (133 mJy) show central excesses (0.34 vs 0.12 and 0.24 vs 0.12). In EDFS, RACS J035414.3-493151 (104 mJy) shows a central source (0.32 vs 0.14); RACS J035420.7-492258 (110 mJy, the brightest EDFS bright match) shows no central excess in its stamp (0.15 vs 0.15) despite a 0.28 arcsec catalogue match in the pooled rows - its counterpart is therefore not confirmed at pixel level in that coadd and is not highlighted as a host. RACS J035248.4-492813 (50 mJy, galaxy-host cone) renders a stamp but its central 1 arcsec aperture is NaN/empty in that coadd (stamp median 0.147, p99 0.224): no pixel-confirmed centre, dispositioned inconclusive/FAIL for the centre measurement. The uncatalogued PFAC case J174606.95+734247.1 shows no central source (1 arcsec mean 0.120 vs median 0.120, stamp p99 0.165): the pooled-catalogue Roman row has no counterpart in this F158 coadd at that position, so it is dispositioned pixel-FAIL and not claimed as a host of anything. Latent/persistence: inapplicable - no highlighted object rests on a single-date catalogue claim; stamps are checks on multi-visit catalogue matches, and the pixel FAILs are reported as fails, not sources.

## Inferred

Within the tabulated VLASS QL components in PFAC, roughly two fifths have a Roman counterpart within 1 arcsec, and those counterparts are overwhelmingly bright (F158<25), extended, moderately red galaxies - already-known radio/galaxy hosts in almost every bright case. In EDFS the RACS-low list carries a smaller <=1 arcsec excess (about 13 of 92); at RACS resolution and EDFS catalogue density a 5 arcsec match disc cannot separate true counterparts from chance, so EDFS radio fractions from this catalogue pair should be read from the <=1-2 arcsec bins and the bright/red Roman-start bins, not from the 5 arcsec disc. Nothing here requires, or claims, a new radio source: the single cone-uncatalogued bright component has no pixel-confirmed Roman host in the checked coadd.

## Confidence

High for the PFAC <=1 arcsec VLASS excess (80 vs a shifted range of 21-31, repeated in every flux bin) and for the bright/extended Roman-start excesses. Moderate for the EDFS <=1 arcsec RACS excess (36 vs a shifted range of 17-30) and for the EDFS bright/red bins. Low for any individual faint-bin match, for RACS matches beyond 2 arcsec, and for the one pixel-FAIL uncatalogued case (now dispositioned as no confirmed host). Main external limits: VLASS QL carries no Jy-level sources (3C 273/3C 286 canaries empty), FIRST has no PFAC coverage in the VizieR table and neither VLASS nor FIRST covers EDFS, and RACS-mid/LoTSS were out of frozen scope.

## Left out

- FIRST counterparts in PFAC and VLASS/FIRST counterparts in EDFS: not applicable - fetched cones return zero rows and the dec probe shows the FIRST table ends near dec 65; these are coverage limits, not measured astrophysical nulls.
- VLASS Jy-level sources: the QL component table returned zero rows at 3C 273 and 3C 286 (canaries recorded FAILED-bright on 2026-12-13); bright-end completeness above the fetched range (max clean 392 mJy in footprint) is not claimed.
- RACS-mid (1367 MHz) and LoTSS (144 MHz) counterparts: out of frozen scope (one southern list, RACS-low, was frozen); not checked.
- Pixel verification beyond the 7 highlighted stamps, and forced photometry at radio positions without catalogue counterparts: not done; the <=1 arcsec excess counts are catalogue-level.
- The latent (persistence) predecessor-exposure test: inapplicable as stated above, and not run.
- Proper-motion propagation of radio positions: negligible for extragalactic radio sources and stated in RULES; a high-proper-motion Galactic radio star, if present, would appear as a star-classified bright match - none of the 24 bright matches is star-classified.

## Open questions

- With the VLASS Epoch 2/3 or CIRADA consolidated catalogues (which carry Jy sources with flags), does the PFAC <=1 arcsec counterpart fraction rise above the QL-1 value of about 42%?
- Does the EDFS RACS <=1 arcsec excess (~13 sources) survive a likelihood-ratio match using RACS position errors and Roman priors, instead of fixed-radius discs?
- What is the Roman counterpart of VLASS J174606.95+734247.1 in other visits/filters? The checked F158 coadd shows no central source; a deeper coadd (the field has later PFAC visits) or the radio position itself (1.55 arcsec from the catalogue row) may resolve it - it is not claimed here either way beyond pixel-FAIL in the checked stamp.

## Reproduce

The attached code bundle contains the dated frozen rules (with dated amendments), the canary drivers, the radio cone/grid fetchers, the clean-list and footprint builder, the Roman extraction, the matcher with shifted controls on both starts, the bright-match classifier, the pixel-stamp driver, this summary/entry builder, run_all.sh and the staging script. Output tables for every number in this entry are concatenated in the attached tables.txt; bulky per-source Roman row files are rebuilt by the scripts. Query log: every external query with UTC date, host, canary outcome and row count is in the work logs (00/00b/01/01b/05), with failures recorded as not checked rather than empty.
