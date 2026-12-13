---
id: gaia-dr4-1160-high-order-multiples-200pc
name: 1,160 systems of four or more stars within 200 parsecs
batch_count: 1160
short_description: 'A Gaia DR4 census of 1,160 candidate systems of four or more stars within 200 pc; 929 not in the pre-DR4 MSC'
subtitle: Gaia DR4 resolved comoving pairs + NSS astrometric, spectroscopic and eclipsing companions · 4 screens for chance alignment and binding · catalogue released
claim: 'Gaia DR4 reveals 1,160 candidate systems of four or more stars within 200 pc that pass screens for chance alignment and binding; N counts bodies, so a few unseen companions may be brown dwarfs. 512 still have N >= 4 when only robust DR4 orbits are counted, and 182 when only companions supported by radial velocities or eclipses are counted. 56 have five bodies. Most counts rest on DR4 orbit solutions whose false-positive rate is not measured, so the tier-1 count is an upper envelope in that respect; the binding screens err the other way (with a 2-sigma margin the count is 1,449). Shifted-sky catalogues give 2.62 chance pairs with N >= 4, against 948 real pairs. 929 systems have no match in the pre-DR4 Multiple Star Catalog (MSC), mostly because the MSC is sparse beyond 100 pc; within 100 pc, 159 of 354 are absent. Counting robust orbits only, 388 systems are not in the MSC, 95 are in none of the catalogues compared, and 37 known MSC systems may gain components. The census includes 553 of the 1,570 DR4 pairs of Wallner (2026) and 104 of the 244 systems of Rabtsevich (2026), recovers the quintuple SDSS J023012.18-010106.8, and TYC 7188-1606-1 (N = 7) misses two screens only marginally. Paper and code: doi:10.5281/zenodo.25166090.'
claim_type: catalogue / census (candidate systems; counts are detections, not rates)
kind: high-order-multiple-star-census
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 339.69223
  dec_deg: -20.62152
identifiers:
- HOM0001-HOM1686 (census group ids; catalogue in the code archive)
- HOM0028 = WDS 22388-2037 (nearest clean system, 8.9 pc; also an MSC quadruple)
- HOM0194 = SDSS J023012.18-010106.8 (quintuple of Pinho 2026)
- HOM1174 = TYC 7188-1606-1 (seven-body candidate of Rabtsevich 2026)
- doi:10.5281/zenodo.25166090
images:
  figure: findings/assets/gaia-dr4-1160-high-order-multiples-200pc/figure.webp
  figure_caption: '(a) Groups with N >= 4 stars within 200 pc for three levels of evidence on the unresolved companions (light: candidate groups; dark: groups passing all four screens; tier 2 and tier 3 count only robust or RV/eclipse-supported companions). (b) Cumulative distance distribution of the 1,160 clean tier-1 systems, split by whether a component lies within 10 arcsec of an entry in the Multiple Star Catalog (2026 June release, before DR4); the MSC is dense within 100 pc and sparse beyond, so most systems it lacks are the more distant ones.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Clean systems (tier 1)
  value: 1,160 with N >= 4 (56 with N = 5, none with N >= 6)
  dim: of 1,686 candidate groups; 1,449 with a 2-sigma margin on the sky-plane binding screen
- label: By evidence
  value: 512 robust-orbit (tier 2), 182 RV/eclipse-supported (tier 3)
  dim: 37 fully resolved quadruples whose count does not depend on NSS orbits
- label: Chance pairing
  value: 2.62 +- 1.3 shifted-sky pairs reach N >= 4, against 948 real
  dim: tests chance pairing of resolved stars only, not spurious orbit solutions
- label: Against catalogues
  value: 929 not in the MSC (388 at tier 2); 243 in no list compared and no WDS (95 at tier 2)
  dim: MSC (2026 June), WDS, Wallner (2026), Rabtsevich (2026); 117 MSC systems may gain components (37 at tier 2)
- label: Architecture
  value: 573 (49%) are 2+2; 280 2+1+1, 214 3+1, 37 1+1+1+1
  dim: the 2+2 share partly reflects the selection
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 gaia_source and non-single-star tables (public); Multiple Star Catalog 2026 June 19 release; Washington Double Star catalogue; Wallner (2026) DR4 pair list; Rabtsevich (2026) candidate list (doi:10.5281/zenodo.24843286). Catalogue, companion-level table and code: nearby_high_order_multiples_code.zip at doi:10.5281/zenodo.25166090.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: 'Gaia DR4 astrometry and non-single-star solutions: Gaia DPAC (Arenou et al. 2026; Gaia Collaboration et al. 2026). Census, screens and cross-matches: Varun Mathur (analysis with Claude via Claude Code)'
  found_by: 'Many systems were known before: 231 clean systems match the MSC (Tokovinin 2018; Merle & Tokovinin 2026) and 535 have WDS entries (Mason et al. 2001). Earlier DR4 lists: J. Wallner (2026, 1,570 comoving pairs within 250 pc with DR4 solutions in both stars), P. Rabtsevich (2026, 244 candidates, incl. the seven-body TYC 7188-1606-1), R. Pinho (2026, quintuple SDSS J023012.18-010106.8). The census itself: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Multiple Star Catalog, 2026 June 19 release (6,080 hierarchies; Merle & Tokovinin 2026), matched within 10 arcsec
  - Washington Double Star catalogue precise positions, matched within 5 arcsec
  - Wallner (2026) DR4 pair list and Rabtsevich (2026) candidate list (reproducibility archive)
  - Skydex findings list (2026-12-13), incl. sdss-j023012-quintuple (Pinho), gaia-dr4-sextuple-and-new-quintuples (Shapley) and hip-16212-septuple (Piper); not cross-matched in the paper
  result: '929 clean systems have no MSC component within 10 arcsec (770 of them beyond 100 pc); 380 are in none of the MSC, Wallner or Rabtsevich lists and 243 of those have no WDS entry either. The El-Badry et al. (2021) wide-binary catalogue, SB9 and the DR3 NSS tables were not cross-matched, so "in no catalogue we compared" refers to these four lists only. Absence from the MSC does not mean a system is unknown as a double.'
---

## Evidence
- Resolved members: comoving-pair test of El-Badry et al. (2021) on 2,812,290 DR4 sources with parallax > 4.5 mas and their own astrometric solution; unresolved companions from DR4 astrometric, spectroscopic, eclipsing, two-orbit, acceleration and trend solutions, merged into period clusters.
- Four screens: at most four resolved members; local chance-alignment statistic < 0.01; sky-plane speed differences below escape speed; radial velocities consistent with binding where both stars have them.
- Controls: SDSS J023012.18-010106.8 recovered as a two-star group with N = 5 (HOM0194); TYC 7188-1606-1 recovered with N = 7 (HOM1174) but misses two screens marginally, leaving it a plausible seven-body candidate.

## Confidence
Candidates. The tier-1 count may be inflated by spurious DR4 orbit solutions (false-positive rate not measured); the zero-margin binding screen rejects some real systems. Individual systems need follow-up.

## Reproduce
Catalogue, companion-level table and code: https://doi.org/10.5281/zenodo.25166090. All inputs are public.
