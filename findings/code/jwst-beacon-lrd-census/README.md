# BEACON catalog audit

Will Hubbard · 15 December 2026 UTC

## How many sources survive?

The primary sample contains 126 photometric candidates in 290.8 square arcminutes. Removing
brown-dwarf-like sources conservatively gives 86. The less restrictive comparison keeps 116.
This corresponds to 0.30–0.40 candidates per square arcminute under the two definitions. The
59-object high-confidence subset addresses fitted redshift and dwarf ambiguity only. It does
not establish an LRD spectrum, a true redshift, accretion or a black-hole mass.

Five primary candidates were previously reported by [Zhang et al.](https://doi.org/10.3847/1538-4365/aebc7f).
Five different candidates have catalog positions within one arcsecond, three in DESI Legacy
Surveys DR8, one Spitzer source in NED and one LoTSS radio source. This leaves 116 without a match
in these checks. This count happens to equal the inclusive sample size. The two sets differ.
A positional neighbor need not be the same physical source, and a blank search cannot establish priority.

## Testing the selection

A fresh calculation uses the 391 primary parent entries, including two lower signal-to-noise
duplicates. The archived colors are recomputed using fluxes, errors and two-sigma limits. Both
optical colors, the compactness ratio, native signal-to-noise, magnitude, available short-wavelength
colors, minimum half-light radius and F277W significance are tested. The 130 surviving IDs
agree exactly with the original selection before visual review. Four primary exclusions leave 126.

A retrospective noise check reverses each signed F277W flux. There are 28 negative measurements
before cuts and only one below minus three sigma. Zero reflected entries survive, versus 130 with
the measured signs. The original parent list was selected using F277W. This conditional comparison
has little power for rare artifacts, and cannot measure foreground contamination, blending or
the probability that a candidate is real.

The original nine validation pointings contained 29 previously listed objects. Seventeen entered
the parent list, and 15 survived the conservative test. Six of 11 spectroscopically selected LRDs
survived (exact binomial 95% interval 23–83%). Three of four known dwarfs in the validation parent
passed the image and color cuts. One passed the conservative test (1/4, interval 0.6–80.6%).
One of the eight retained validation objects with usable spectra is a dwarf. The selection was
developed with these fields in view, the numbers are small, and the spectra were targeted.
None of those fractions estimates purity for the 126.

The Zhang comparison used a list that did not inform selection. Five of seven overlapping objects
met the red color threshold and all five were recovered before dwarf filtering. Only two of those
five remain under the conservative definition. This tests agreement between two photometric searches.

### Sensitivity to assumptions

Requiring an actual dwarf fit gives 81 conservative, 111 inclusive and 55 high-confidence objects.
Of those 55, 49 were marked real in the existing visual check. This last count is an exploratory
sensitivity check. We have not reclassified the remaining objects. Separately, dropping the two
pointings near M51 gives 78, 108 and 52. These tests overlap and their differences cannot be added.

## Sky-position controls

Counts below are numbers of distinct primary positions. The eight comparison centers are six
arcseconds away, starting north and advancing eastward in 45-degree steps. The matching radius is
identical at real and displaced centers. These local counts test chance coincidences in the
available catalogs. A region outside a survey will contribute zeros in both directions. Catalogs
with shared data must not be added. The three DESI neighbors are comparable to the average of
two per displacement. The five Zhang matches have zero displaced matches in all eight directions.

| List | Radius in arcsec | At candidate | At eight displaced positions |
|---|---:|---:|---|
| DJA4.4_all | 0.5 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| DJA4.4_grade3 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| I/355/gaiadr3 | 1.0 | 0 | 0, 0, 1, 0, 0, 0, 0, 0 |
| II/246/out | 1.0 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| II/328/allwise | 1.0 | 0 | 0, 0, 0, 0, 1, 1, 0, 1 |
| II/381/hlsp_ps1_tm | 1.0 | 0 | 0, 0, 0, 1, 1, 0, 0, 0 |
| J/A+A/707/A198/lotssdr3 | 1.0 | 1 | 0, 0, 0, 0, 0, 0, 0, 0 |
| Skydex_VENUS | 1.0 | 0 | outside comparison |
| VII/292/south | 1.0 | 3 | 0, 1, 4, 4, 2, 4, 0, 1 |
| Zhang26 | 0.3 | 5 | 0, 0, 0, 0, 0, 0, 0, 0 |
| akins25 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| allwise | 1.0 | 0 | 0, 0, 0, 0, 1, 1, 0, 1 |
| beacon3_v2 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| degraaff25_v0.1 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| degraaff26 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| gaia | 1.0 | 0 | 0, 0, 1, 0, 0, 0, 0, 0 |
| hviding25 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| hviding25_A2 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| hviding25_B1 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| ji_miri | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| kocevski25 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| kokorev24 | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| ned | 1.0 | 1 | 0, 0, 0, 0, 2, 1, 0, 1 |
| redress_candidates | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| redress_labels | 0.3 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |
| simbad | 1.0 | 0 | 0, 0, 0, 0, 0, 0, 0, 0 |

## Scope of the literature and archive checks

* The five frozen reference lists (Akins, Kocevski, Kokorev, de Graaff v0.1 and Hviding A1)
  contained 1,205 rows at 907 merged positions. All five files matched their original hashes.
  The check used the component coordinates. It recovered all 17 known parent matches.
* The 18 [Zhang candidates](https://arxiv.org/abs/2611.06026) and 164 [BEACON III](https://arxiv.org/abs/2604.17963v2)
  coordinates matched the original lists. The five red sources mentioned by [BEACON II](https://arxiv.org/abs/2601.02861)
  could not be checked individually because no coordinates were provided for that group.
* Separate checks covered [de Graaff's updated 181 spectral rows](https://zenodo.org/records/21977747),
  [RUBIES A2 and B1](https://zenodo.org/records/16758549), [87 MIRI targets](https://zenodo.org/records/25094889)
  and [Redress](https://github.com/bakathefish/redress) (1,207 candidates and 5,596 labeled rows).
  These include overlapping lists, other object classes and repeated observations.
* No [DAWN v4.4](https://zenodo.org/records/15472354) spectrum of any grade lies within 0.5 arcsec
  of a released row. The same 0.3 arcsec grade-3 match recovers all 14 validation objects with spectra.
  The archive does not include every observation ever taken.
* SIMBAD at CfA, NED, Gaia DR3 and AllWISE covered all 152 queries with positive controls.
  Cone responses were checked for invalid coordinates and truncation. The catalog uses reported
  positions without a proper-motion correction. VizieR at IDIA provided targeted checks. Its parent
  service and CfA were unavailable or incomplete. The NAOJ and China-VO mirrors also failed
  to return usable control results. The full VizieR sweep could not be refreshed.
  The main Pan-STARRS table II/349 failed a control and was discarded. The separate II/381
  cross-match table returned its control. It has no primary neighbors and four matches among
  the excluded sources. In the original search 27 of 126 primary positions had only partial VizieR coverage, including
  J132903.68+470817.8 and J024025.47-025153.8 among the eight proposed targets.
* arXiv, OpenAlex and Zenodo were searched for survey terms, coordinate designations and BEACON
  identifiers for the 144 retained rows. The individual ID hits in OpenAlex led to Zhang et al.
  GitHub searches included BEACON LRD, JWST LRD and little red dots JWST. The Skydex index
  and the reported coordinates of [VENUS 1](https://skydex.org/jwst-venus-lrd1) and
  [VENUS 2](https://skydex.org/jwst-venus-lrd2) were checked. The search did not cover every
  attachment to every Skydex finding. Text searches miss non-indexed tables
  and variant names. This extragalactic census makes no claim about transients, moving objects,
  variable stars or planets. The corresponding specialist clearing houses were not searched.

## Reproduce the compact checks

Run Python 3.10 or later on the adjacent check.py file. It uses only the standard library and
does not access the network. It verifies hashes and rebuilds the primary cuts, the sign test,
the sample counts and the angular match counts from the supplied tables. It starts from the
measured primary parent sample. It does not redo source detection, image inspection, modeling
or fresh archive queries. The files nearby.csv and matches.csv contain derived positions in
degrees. All separations use arcseconds. All retained primary candidates have measured F277W
and F444W fluxes. The errors in primary_parent.csv are the BEACON catalog errors.

Data credit belongs to the BEACON team, JWST GO 3990, and the contributing archive teams.
[MAST high-level science products](https://doi.org/10.17909/f2rf-hc66). Analysis by Will Hubbard.
Author-provided data and text are CC BY 4.0. Author-provided code is MIT licensed.

## Primary catalog columns

All 126 rows here are primary candidates. Blank data indicate missing or inapplicable values.
The historical tier columns are included to match the full archive. The model families are
Sonora Bobcat and Cholla for dwarfs and eazy-py with agn_blue_sfhz_13 for photometric redshifts.
The files join on id, with known_id linking the validation and reference tables.
Fluxes and errors are in microjanskys. The native aperture pair is used only as a ratio.


| Column | Meaning |
|---|---|
| sample | primary, two_band or excluded |
| beacon_source_id | BEACON pointing and catalog source number, separated by a colon |
| priority_spectrum | One of the eight proposed targets in the manuscript |
| original_in_conservative, original_in_inclusive, original_high_confidence | Original flags before restricting them to the primary sample |
| catalogue_neighbor | A database position lies within one arcsecond in a checked list. The association can be accidental |
| refresh_1arcsec | Names of services or VizieR tables with a position in the new cone search, separated by a vertical bar. Repeated catalogs are not independent |
| vizier_original_scope | full_query_returned for a completed original all-catalog query or partial for incomplete coverage |
| dja_coverage | Result of checking all archived DAWN v4.4 spectral positions at 0.5 arcsec |
| id, designation | Catalogue ID (DQ-…) and IAU-style coordinate name (JHHMMSS.ss±DDMMSS.s, truncated) used in the paper |
| field, group, selection_route | BEACON pointing; release group (B or C); `screening_queue` (primary selection) or `akins_no_f356w` (two-band selection) |
| ra, dec | BEACON v1 catalogue position (deg) |
| mag_f444w, color_f277w_f444w, snr_f444w_native | Total F444W AB magnitude; PSF-matched F277W−F444W colour; S/N in the native 0.30″ aperture |
| sel_uv_colour, sel_bd_colour | Kokorev UV colour (F150W−F200W < 0.8) and brown-dwarf colour (F115W−F200W > −0.5): `pass` or `not_evaluable` (sources that fail are not in the catalogue) |
| snr_f277w, r50_f444w_arcsec | F277W S/N (> 3 required) and F444W half-light radius (≥ 0.045″ required) |
| excluded_visual, visual_inspection | Whether the source was removed by visual inspection; the author's label for every source: `real`, `unsure`, or `problem:` + `one_filter`, `edge`, `spike`, `star`, `blended`. Only `star`, `blended` and `spike` on a failed size fit remove a source |
| z_phot, z_phot_16, z_phot_84, chi2_photz | Photometric redshift from eazy-py with the agn_blue_sfhz_13 templates over 3 < z < 10. The percentile widths underestimate the true uncertainty |
| z_phot_unrestricted, p_z_gt_3_unrestricted | Best redshift and P(z > 3) from the same fit over 0.01 < z < 20 |
| z_phot_beacon_team | Redshift in the BEACON team catalogue |
| photz_flag, muv_flag, phot_flag | `no_solution_3_10`: no solution inside 3 < z < 10, no redshift given; `uv_unconstrained`: no usable rest-UV flux, M_UV blank; `negative_flux_5sigma`: a band is negative at > 5σ |
| M_UV, M_UV_lo, M_UV_hi | Absolute magnitude at rest 1450 Å at z_phot with its brighter and fainter 16–84% bounds (H0 = 70, Ωm = 0.3) |
| beta_uv, beta_opt (+ _err), kocevski_slopes_pass | UV and optical continuum slopes with the band sets of Kocevski et al. (2025), formal errors; pass = β_opt > 0 and −2.8 < β_UV < −0.37 |
| r_eff_px, r_eff_px_84, r_eff_pc_84, sersic_n, size_status | F444W Sérsic fit (pysersic, empirical PSF; 1 px = 0.0315″). `unresolved` means below the 0.034″ resolution limit (about 190 pc at z = 6.3); quote that limit, not `r_eff_pc_84`, as the size upper limit |
| chi2_bd, bd_best_grid, bd_best_teff, bd_fit_status | Best brown-dwarf fit (Sonora Bobcat and Cholla) and whether a fit was possible |
| dchi2_bd_minus_gal_samebands, chi2_eazy_unrestricted, chi2_eazy_beacon_team | χ²_BD − χ²_galaxy on identical bands and errors (negative: a dwarf model fits better); χ² of our unrestricted fit and of the BEACON team fit |
| in_conservative, in_inclusive, high_confidence | Sample flags (see above) |
| literature_status, zhang26_id, beacon3_match, dja_spectrum | Prior LRD-list status at 0.3 arcsec, Zhang candidate ID, BEACON III dropout and original DAWN spectrum. The value no_prior_LRD_match_in_lists makes no claim of discovery. A previously cataloged position can have no prior LRD classification |
| ned_match_1arcsec, simbad_match_1arcsec, vizier_n_tables_1arcsec | Original NED and SIMBAD objects within 1″, and the number of VizieR tables with a row within 1″ (−1 means incomplete. See vizier_original_scope even for positive results) |
| chandra_ks_in_fov, chandra_ks_possible, chandra_csc21_match_3arcsec | Archival Chandra exposure (ks) with the source inside, or possibly inside, the field of view; no source has a Chandra Source Catalog 2.1 counterpart within 3″ |
| xray_soft_counts, xray_soft_bkg, xray_soft_exposure_cm2s | 0.5–2 keV counts, scaled background and aperture-corrected effective exposure summed over the archival ACIS observations (CIAO srcflux); blank if not covered. No source is detected |
| miri_imaging_obs_within_3arcmin | Number of MIRI imaging observations near the pointing |
| log_L4400_erg_s, log_Lbol_erg_s, log_MBH_edd_msun | λL_λ(4400 Å) from the best-fit template; L_bol = 5.13 × that (Duras et al. 2020), no dust correction; black-hole mass for Eddington-limited accretion |


## Code license

MIT License

Copyright (c) 2026 Will Hubbard

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
