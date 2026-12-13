---
id: roman-commissioning-tidal-dwarf-condensation-search-limits
name: "Roman commissioning deep fields - tidal dwarf condensation search in merger tail zones"
short_description: No tidal-dwarf-like condensation passes pixel+catalogue+isolation in 15 merger tail zones (6 inspected)
claim: "A search for dwarf-like condensations along tidal tails was made in frozen axis-aligned strips (2.5-10 arcsec along the tail axis, within 1.5 arcsec perpendicular) around 15 late-stage merger systems (3 PR741 clear mergers + 12 tidalstage highlighted S2/S3 systems) in programs 1049, 1062 and 1084. Under frozen mag/size cuts, 6 REAL-zone candidates were found against 4 in rotated-90 controls and 3 in along-offset controls; all 6 were pixel-inspected on 22-arcsec parent stamps. Three are catalogue galaxies (SIMBAD/NED, <0.1 arcsec), one is a separated elongated galaxy visually, and two are detached compact sources with no visible tail light and no <2 arcsec catalogue galaxy (catalogue absence at m23 is inconclusive). No candidate passes the full pixel+catalogue+isolation+visual-on-tail TDG_like test, so no TDG_like_provisional and no tidal dwarf claim is made; the result is a scoped limit on the stated box."
claim_type: null-result
status: candidate
kind: tidal-dwarf-condensation-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: sky-cutout
images:
  cutouts:
  - src: findings/assets/roman-commissioning-tidal-dwarf-condensation-search-limits/td-td-04.webp
    label: TD-04 candidate crop (401px parent F158 stamp cropped 9.96 arcsec on candidate); disposition ambiguous
  - src: findings/assets/roman-commissioning-tidal-dwarf-condensation-search-limits/td-td-06.webp
    label: TD-06 candidate crop (401px parent F158 stamp cropped 9.96 arcsec on candidate); disposition ambiguous
  - src: findings/assets/roman-commissioning-tidal-dwarf-condensation-search-limits/td-td-01.webp
    label: TD-01 candidate crop (401px parent F158 stamp cropped 9.96 arcsec on candidate); disposition background_galaxy
  cutout_label: "Candidate at crop centre; parent system is 4.2-8.8 arcsec away toward the saddle direction, off-crop for the farthest cases"
  fov_arcsec: 9.96
  scale_label: "9.96 arcsec across (181 pixels at 0.055 arcsec)"
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parents searched
  value: "15 late-stage systems (3 PR741 clears + 12 tidalstage highlighted)"
  dim: "1049 x8, 1062 x6, 1084 x1; tail axes from PR741 stamp second moments"
- label: Zone candidates
  value: "REAL 6, rot90 4, along-offset 3 (identical frozen cuts)"
  dim: "all 6 REAL pixel-inspected; cap was 80"
- label: Dispositions
  value: "{'background_galaxy': 4, 'ambiguous': 2}"
  dim: "TDG_like requires pixel 8sigma + detached saddle/ridge + nn>=1.5 + SIMBAD/NED no galaxy <2 arcsec + Skydex no primary <10 arcsec + visual on-tail (RULES + A1)"
- label: Planted pixel recovery
  value: "see tables.txt planted_summary.txt"
  dim: "Gaussian sigma 0.25 arcsec, m158 22/23/24 injections; pixel stage only"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP), NED TAP and the Skydex index."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See attached code bundle and run_all.sh; scripts 01 to 06 rebuild parents/zones, 401px stamps, pixel measurements, catalogue checks, planted test, dispositions and this entry."
  data_inputs: "Public Roman bucket L3 coadds by range requests (nothing retained beyond small stamps) and PR741 parent catalogues read-only; SIMBAD Harvard TAP; NED TAP; Skydex index via match.py"
---

## What was searched

Novelty first: PR741 (muse_mergers) reported 3 clear mergers and disturbed/artefact counts, with no search for condensations along tidal tails. PR911 (muse_tidalstage) measured stage fractions of the merger parents (S0/S1/S2/S3 of the parent systems themselves), with no tail-condensation search. PR950 (muse_satellitehosts) counted extended galaxies in radial apertures around four nearby hosts, a different geometry with no tail axis. This search is distinct: dwarf-like condensations along the tails of late-stage systems.

Parents (15, read-only): the 3 PR741 clear mergers (MM-1062-08, MM-1062-13, MM-1084-19) plus the 12 tidalstage highlighted late-stage systems (final S2/S3, at least 2 F158 visit coadds, excluding the PR741 clears). Tail axes were frozen before any zone candidate was listed: major axis of flux-weighted second moments within 2.5 arcsec of the parent centre on its PR741 F158 stamp. REAL strips: 2.5-10 arcsec along either axis direction, within 1.5 arcsec perpendicular. Identical-cut controls: strips rotated 90 degrees (4 candidates) and strips shifted 10 arcsec outward along the tails (3 candidates), against REAL 6. Dated RULES (with Amendment A1, recorded there) were frozen before candidate inspection; Amendment A1 clarifies after sheet inspection, before any disposition tally, that Skydex table-origin rows are not primary matches and that a positive visual on-tail class is required for TDG_like, because SIMBAD/NED absence at m22-24 in 1062/1084 is inconclusive.

Candidates are PR741 parent-catalogue sources further cut to m158 at least 0.5 mag fainter than the parent and at most 24.0, semimajor 0.12-1.00 arcsec, r50 0.12-0.80 arcsec, ellipticity at most 0.70, segment area at most 8, nearest neighbour at least 0.8 arcsec, and at least 2.5 arcsec from every parent. All 6 REAL candidates (cap was 80) were pixel-inspected on newly rendered 22.06-arcsec parent-centred F158 stamps (2-3 visit coadds; F106 where covering). No redshift exists for parents or candidates, so dispositions are morphological; a background galaxy at another redshift cannot be excluded from Roman data alone, and no object is called a tidal dwarf galaxy here.

## Dispositioned candidates

- **TD-01** (1049, parent TS-1049-25, RA 150.465591 Dec 2.274477, m158 23.28, u -4.02 v 1.33 arcsec): peak 38.9 sigma, ap06 17.6 sigma, saddle -0.05, ridge 0.08/0.10, SIMBAD COSMOS2015 641868(G,z=0.1972), NED COSMOS 1524103(G,z=0.157), Skydex ok_no_primary_match, visual background_galaxy (catalogue_isolation_nn<1.5;SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy) => **background_galaxy** (catalogue_isolation_nn<1.5;SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy)
- **TD-02** (1049, parent TS-1049-35, RA 150.344850 Dec 2.560268, m158 21.27, u 4.59 v 0.47 arcsec): peak 112.0 sigma, ap06 15.9 sigma, saddle 0.02, ridge 0.04/0.13, SIMBAD COSMOS2015 831030(G,z=1.1538), NED COSMOS2015 0831030(G,z=1.1987), Skydex ok_no_primary_match, visual background_galaxy (SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy) => **background_galaxy** (SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy)
- **TD-03** (1049, parent TS-1049-35, RA 150.344505 Dec 2.560586, m158 22.30, u 6.00 v 1.40 arcsec): peak 103.9 sigma, ap06 15.8 sigma, saddle 0.02, ridge 0.02/0.04, SIMBAD COSMOS2015 830769(G,z=1.1307), NED COSMOS2015 0830769(G,z=1.0791), Skydex ok_no_primary_match, visual background_galaxy (SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy) => **background_galaxy** (SIMBAD_galaxy<2arcsec;NED_galaxy<2arcsec;visual_not_on_tail:background_galaxy)
- **TD-04** (1062, parent TS-1062-34, RA 58.354353 Dec -49.549003, m158 23.16, u -5.19 v 0.21 arcsec): peak 140.0 sigma, ap06 15.3 sigma, saddle -0.00, ridge 0.03/0.05, SIMBAD none_within_10arcsec, NED WISEA J035325.25-493253.2(nan,z=nan), Skydex ok_no_primary_match, visual ambiguous_detached_compact_no_tail (visual_not_on_tail:ambiguous_detached_compact_no_tail) => **ambiguous** (visual_not_on_tail:ambiguous_detached_compact_no_tail)
- **TD-05** (1062, parent TS-1062-34, RA 58.353806 Dec -49.549956, m158 22.11, u -8.85 v 0.14 arcsec): peak 370.4 sigma, ap06 97.7 sigma, saddle -0.00, ridge 0.01/0.02, SIMBAD none_within_10arcsec, NED WISEA J035325.25-493253.2(nan,z=nan), Skydex ok_no_primary_match, visual background_galaxy (visual_not_on_tail:background_galaxy) => **background_galaxy** (visual_not_on_tail:background_galaxy)
- **TD-06** (1084, parent MM-1084-19, RA 263.621980 Dec 73.133308, m158 23.70, u 4.87 v -0.86 arcsec): peak 329.7 sigma, ap06 30.5 sigma, saddle -0.00, ridge 0.02/0.02, SIMBAD none_within_10arcsec, NED WISEA J173429.75+730754.4(nan,z=nan), Skydex ok_no_primary_match, visual ambiguous_detached_compact_no_tail (visual_not_on_tail:ambiguous_detached_compact_no_tail) => **ambiguous** (visual_not_on_tail:ambiguous_detached_compact_no_tail)

## Limits and controls

REAL 6 does not exceed the combined controls (rot90 4 + along-offset 3) under identical cuts: no measurable excess of dwarf-like condensations along the frozen tail axes in these 15 systems. This is a scoped limit on the stated angular box and mag/size cuts only; it does not constrain fainter/larger condensations, tails outside the strips, or TDGs in other systems. Two candidates (TD-04, TD-06) pass the automated pixel+catalogue+isolation thresholds but show no tail light toward the parent on the inspected sheets and are therefore ambiguous, not TDG_like; they are the clearest statement of the sensitivity floor. Planted Gaussian condensations measure pixel-stage recovery (tables.txt); pixel injections do not test the catalogue stage. All parents rest on at least 2 F158 visit coadds by construction, so the latent-image predecessor test does not apply as a pass and is stated rather than claimed.

## Checks

SIMBAD (Harvard TAP) and NED TAP cones at 10 arcsec with must-return ULAS z>6.3 controls through the same code path (both controls passed, 2026-12-12/13 UTC), on every inspected candidate. Skydex via match.py only (no rebuild): all 12 matches are table-origin rows of the PR741/tidalstage parent tables at 4.2-8.9 arcsec (the parent positions), with zero primary-position matches. Per-candidate separations and redshifts are in the candidate list above and tables.txt.

