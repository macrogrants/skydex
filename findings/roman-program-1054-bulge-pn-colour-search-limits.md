---
id: roman-program-1054-bulge-pn-colour-search-limits
name: "Roman program 1054 bulge field: planetary-nebula colour search in multi-filter subfields, and its limits"
short_description: "1054 bulge PN colour search: known-PN recovery near zero in frozen boxes; no candidates"
claim: "A catalogue-colour search for planetary-nebula (PN) candidates in the Roman bulge field of view (program 1054; on-disk multi-filter subfields only: Oct-12 F106/F129/F158 trio, F062/F184 pairs and F087/F213 pairs) finds no subfield passing the frozen excess rule: P1: loose 259603, parent 93992, real box rows 20, shifts +0.30/+0.15/-0.15/-0.30 = 28/22/15/11, shuffle 5+/-1, PN 0/0 loose-matched (0/160 in box sample); P2: loose 10921916, parent 3058294, real box rows 164, shifts +0.30/+0.15/-0.15/-0.30 = 269/206/134/109, shuffle 164+/-0, PN 0/19 loose-matched (0/160 in box sample); P3: loose 18828022, parent 7006804, real box rows 2250, shifts +0.30/+0.15/-0.15/-0.30 = 3049/2515/2065/1914, shuffle 2250+/-0, PN 0/23 loose-matched (0/160 in box sample). Known-PN recovery through the identical frozen boxes (headline): distinct SIMBAD PN pass in any subfield 0/42 (loose-matched in any subfield 42/160 of the 160 PN in the footprint box sample; per-subfield staged denominators in the tables). Contaminant staged pass counts (HII/Be*/Em*) are likewise zero in every subfield (loose-matched denominators in the attached recovery table), so the boxes isolate neither PNe nor contaminants; the passers are blue-tail locus sources. Pixel verification: 25/48 pass (frozen cap 48 deduped passers, round-robin); adapted latent check 48/48. Disposition of 2416 deduped passers: artefact (pixel fail) 23; unmatched (catalogue only; pixel not checked) 2368; unmatched pixel-pass (not promoted) 25. Roman WFI has no narrowband filter, and bulge extinction (Av of order several to >10 mag a few degrees from the Galactic centre, shifting F106-F158 by ~0.14 mag and F062-F184 by ~0.58 mag per unit Av) moves true bulge-distance PNe redward through the reddened stellar locus; the same broad-colour signature is produced by HII regions, Be/Em* stars, WR stars and crowded-field blends. With known-PN recovery at these levels and shifted-box counts bracketing the real counts in every subfield, broad-band colours cannot isolate bulge PNe in this release; no new PN candidate is claimed."
claim_type: null-result
status: candidate
kind: bulge-pn-colour-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/colour_mag.webp
    label: "Attached figure colour_mag.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/recovery_staged.webp
    label: "Attached figure recovery_staged.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 reference-filter cutouts for top pixel-checked passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/funnel_controls.webp
  figure_caption: "Frozen-box counts per subfield: real passers against shifted-box and shuffled controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Searched (loose / parent rows)
  value: "30,009,541 / 10,159,090"
  dim: "On-disk co-pointed subfields P1 Oct-12 trio (7 det pointings), P2 F062/F184 (954 pairs), P3 F087/F213 (756 pairs); other Oct-12 exposures not on disk and excluded"
- label: Real box rows vs controls
  value: "see claim"
  dim: "Per-subfield real, shifted (+/-0.15/+/-0.30 mag) and shuffle x20 counts in tables"
- label: Known-PN recovery (headline)
  value: "distinct PN pass any subfield 0/42"
  dim: "SIMBAD PN in footprint box (160); staged denominators per subfield in tables; HII/Be*/Em* contaminant rates identical box"
- label: Pixel verification
  value: "25/48"
  dim: "L2 cal cutouts in all subfield filters (cap 48 deduped); adapted latent check 48/48"
- label: Known-object checks
  value: "see tables"
  dim: "SIMBAD box-sample disposition per deduped passer with +60 arcsec shifted control; Skydex index on pixel subset; unmatched means unmatched in that box sample"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time-series field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP)."
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release
notes: |
  Attached: dated frozen rules (2026-12-13) including the step-zero audit of which 1054 filters/co-pointings exist on disk, PN model colours over an Av grid, control and staged-recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Distinct from muse_lmcpn (PR 946, LMC PNe via program-1006 colours, recovery 0/12) and from the 1054 variable-recovery census (PR 908); the on-disk subfields overlap muse_wdbulge (WD CMD search, different class/box).
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the matched subfield samples from the on-disk 1054 catalogues, the frozen-box controls and recovery, pixel verification and tables."
  data_inputs: "Program 1054 on-disk per-detector catalogues (work/bulge/cat, read-only), SIMBAD Harvard TAP box query 2026-12-13, ranged L2 cal cutouts for pixel-checked passers only"
---
# Roman program 1054 bulge field: planetary-nebula colour search and its limits

## What was searched
A catalogue-colour search for planetary-nebula (PN) candidates in the Roman bulge field of view (program 1054; on-disk multi-filter subfields only: Oct-12 F106/F129/F158 trio, F062/F184 pairs and F087/F213 pairs) finds no subfield passing the frozen excess rule: P1: loose 259603, parent 93992, real box rows 20, shifts +0.30/+0.15/-0.15/-0.30 = 28/22/15/11, shuffle 5+/-1, PN 0/0 loose-matched (0/160 in box sample); P2: loose 10921916, parent 3058294, real box rows 164, shifts +0.30/+0.15/-0.15/-0.30 = 269/206/134/109, shuffle 164+/-0, PN 0/19 loose-matched (0/160 in box sample); P3: loose 18828022, parent 7006804, real box rows 2250, shifts +0.30/+0.15/-0.15/-0.30 = 3049/2515/2065/1914, shuffle 2250+/-0, PN 0/23 loose-matched (0/160 in box sample). Known-PN recovery through the identical frozen boxes (headline): distinct SIMBAD PN pass in any subfield 0/42 (loose-matched in any subfield 42/160 of the 160 PN in the footprint box sample; per-subfield staged denominators in the tables). Contaminant staged pass counts (HII/Be*/Em*) are likewise zero in every subfield (loose-matched denominators in the attached recovery table), so the boxes isolate neither PNe nor contaminants; the passers are blue-tail locus sources. Pixel verification: 25/48 pass (frozen cap 48 deduped passers, round-robin); adapted latent check 48/48. Disposition of 2416 deduped passers: artefact (pixel fail) 23; unmatched (catalogue only; pixel not checked) 2368; unmatched pixel-pass (not promoted) 25. Roman WFI has no narrowband filter, and bulge extinction (Av of order several to >10 mag a few degrees from the Galactic centre, shifting F106-F158 by ~0.14 mag and F062-F184 by ~0.58 mag per unit Av) moves true bulge-distance PNe redward through the reddened stellar locus; the same broad-colour signature is produced by HII regions, Be/Em* stars, WR stars and crowded-field blends. With known-PN recovery at these levels and shifted-box counts bracketing the real counts in every subfield, broad-band colours cannot isolate bulge PNe in this release; no new PN candidate is claimed.

## Step-zero finding (scope, stated plainly)
Program 1054 is not single-filter. Per-date exposure counts include F106/F129/F158 on 2026-10-12 (84 each), F062/F184 on Oct 7-8 and Oct 19-20, and F087/F213 on Sep 15/16/30. Only part of that is on disk: F062/F184 pairs are complete on disk (954 detector pointings, index-poly matched <2 arcsec, same detector, median time gap 0.10 d), F087/F213 pairs are complete (756 pointings, median gap 0.05 d), but the Oct-12 trio exists on disk for only 7 detector pointings per filter (visit segment 1018); the other 77 exposures per filter were not downloaded (recorded limit, no bulk downloads). F146 catalogues on disk are scattered (112 detector files, no complete co-pointed subset) and are not used. Crowding is extreme: single-exposure F184 wfi01 has 80,334 catalogue sources and median nearest-neighbour distance is 0.74-1.78 arcsec depending on filter. Pooled counts over overlapping mosaic pointings are catalogue-row counts (the same sky source can appear in several pointings); passers are deduped to distinct positions (<1 arcsec) for pixel verification and disposition.

## Extinction degeneracy (why a bulge PN box is expected to fail, stated before counting)
Roman WFI has no narrowband filter. PN lines fall in broad bands ([OIII]/H-alpha in F062, [SIII] in F087, HeI/Pa-gamma in F106, Pa-beta in F129, Br-gamma in F213), diluted across 200-400 nm widths. Model colours (hot 30-150 kK central star + lines + free-free + dust; frozen grid in the tables) are very blue unreddened (e.g. T=50 kK lines-mod: F106-F158=-0.68, F062-F184=-1.90 at Av=0), but reddening adds about 0.14 mag per unit Av to F106-F158, 0.58 to F062-F184 and 0.30 to F087-F213. At Av=4 the same model is at -0.14/+0.38/-0.13; at Av=10 at +0.66/+3.81/+1.67. Bulge sightlines a few degrees from the Galactic centre have Av of order several to >10 mag with strong small-scale variation, so an absolute blue box selects only foreground/low-extinction PNe (Av<~3 for the F106 cut, Av<~2 for F062-F184), while bulge-distance PNe are shifted redward through the reddened stellar locus. The identical broad-colour signature is produced by HII regions, Be/Em* emission stars, WR stars, YSOs, compact galaxies and blends.

## Frozen selection and controls
Thresholds were frozen in a dated rules file (attached) after the step-zero audit and model colours, and before any survivor was counted: P1 F106-F158<=-0.40 and F129-F158<=-0.15; P2 F062-F184<=-0.90; P3 F087-F213<=-0.90; parent S/N>=10 in reference and primary-blue filters (P1 F129>=8), sharpness_ref in [0.2,1.6] (no extended cut), 17.5<=m_ref<=25, nearest neighbour >=0.8 arcsec, 0.3 arcsec matching. Controls with identical cuts: thresholds shifted by +/-0.15 and +/-0.30 mag, 20 magnitude-bin shuffles (seed 20261213), locus fractions, and SIMBAD HII/Be*/Em* staged pass rates through the identical boxes. Per-subfield numbers: P1: loose 259603, parent 93992, real box rows 20, shifts +0.30/+0.15/-0.15/-0.30 = 28/22/15/11, shuffle 5+/-1, PN 0/0 loose-matched (0/160 in box sample); P2: loose 10921916, parent 3058294, real box rows 164, shifts +0.30/+0.15/-0.15/-0.30 = 269/206/134/109, shuffle 164+/-0, PN 0/19 loose-matched (0/160 in box sample); P3: loose 18828022, parent 7006804, real box rows 2250, shifts +0.30/+0.15/-0.15/-0.30 = 3049/2515/2065/1914, shuffle 2250+/-0, PN 0/23 loose-matched (0/160 in box sample). For the single-colour subfields P2/P3 the frozen within-magnitude-bin shuffle is permutation-invariant and reproduces the real count exactly (dated Amendment A1 in the attached rules); the shifted boxes are the operative controls there. For P1 the two-colour shuffle (4.6+-1.5) lies below the real count (20) because F106-F158 and F129-F158 are correlated along the locus, but the +-0.15 shifted mean (18.5) brackets the real count, so the claim rule fails in P1 as in the other subfields.

## Known-object recovery (headline deliverable)
Distinct SIMBAD PN passing in any subfield: 0/42 (loose-matched in any subfield 42/160 of the 160 PN in the SIMBAD footprint box sample; the remainder are not separated even at the loose S/N>=3 catalogue stage in these subfields, or have no counterpart within 1 arcsec in this crowded field). Per-subfield staged denominators (in box sample -> loose-matched <1 arcsec -> in parent -> pass box) and the measured colours/magnitudes of loose-matched known PNe are in the attached tables; several matched positions land on neighbouring sources, which is itself part of the crowding failure. Contaminant pass counts for HII, Be* and Em* through the identical boxes are tabulated alongside; they are zero in every subfield just as the PN counts are, so colour alone isolates neither class.

## Pixel verification, latent check, and disposition
Pixel verification (frozen cap 48 deduped passers, round-robin across subfields by colour significance; L2 cal ranged cutouts in every subfield filter: peak S/N>=5 in central 7x7 px within 3 px of centre): 25/48 pass. Adapted latent (persistence) check: 48/48 pass — for each filter exposure, the preceding on-disk exposure on the same detector was searched within 6 px in catalogue pixel coordinates and 1.2e-4 of the brightest predecessor flux required to be <20% of the passer flux; the full same-detector predecessor L2 pixel read was not run and is recorded as not checked. Disposition of all 2416 deduped passers: artefact (pixel fail) 23; unmatched (catalogue only; pixel not checked) 2368; unmatched pixel-pass (not promoted) 25. Skydex index (match.py, 10 arcsec) was run on the pixel-checked subset and a +60 arcsec Dec-shifted SIMBAD control was computed; rows are in the tables. Unmatched pixel-passers are reported as such and never promoted to PN on colours alone.

## Boundaries and not checked
Distinct from muse_lmcpn (PR 946: LMC PNe via program-1006 eight-filter colours, known-PN full recovery 0/12, real 125 vs shuffle 2983+-46 — this is the bulge/1054 field with different subfields and far heavier extinction), from the 1054 OGLE/VSX variable-recovery census (PR 908, time-series variables, not PN colours), and from muse_wdbulge (WD CMD locus on overlapping on-disk subfields, different class and box). Not checked / limits: the 77 Oct-12 exposures per filter not on disk (P1 is 7 pointings only); no F146 colour; no narrowband; Gaia/DESI/NED per-passer checks not run (disposition is against the SIMBAD box sample PN/HII/Be*/Em* only, stated per source); full predecessor-pixel L2 latent read not run. A passer is a candidate proxy, not a confirmed PN.

## Reproduce
The attached code bundle contains the step-zero audit and PN model-colour grid, the SIMBAD box query (NGC 6543 must-return control passed), the on-disk matched-subfield builder, the frozen-box selection with shifted/shuffle controls and staged recovery, pixel verification with the adapted latent check, disposition, figures, entry generator and tables bundle. run_all.sh lists the commands in order; every number in the entry is in the attached tables bundle.
