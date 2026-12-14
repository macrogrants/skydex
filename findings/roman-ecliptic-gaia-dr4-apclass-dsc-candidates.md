---
id: roman-ecliptic-gaia-dr4-apclass-dsc-candidates
name: 'Gaia DR4 ap_class DSC probabilities for Roman ecliptic (1020/1083) sources: tier census and limits'
short_description: 'DR4 ap_class DSC tiers for Roman ecliptic 1020/1083; 2 unknown-object rows pass all frozen gates'
claim: 'A dated frozen rule (2026-12-14, before any ecliptic ap_class tier count by this search) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman ecliptic sample (15<=mF158<=22, S/N>=20, ext<0.2, nn_d>=2 arcsec; 120099 rows: 1020 in 19 fields plus Orion and the 303-deg stare in 1083) matched to Gaia DR4 by proper-motion propagation to each field epoch (real match reused read-only from muse_gaiadr4eclipticxp; headline uses its stored sep<1 arcsec subset; 50344 unique matched at sep<2, ap_class present for 50303 of them). Unique HIGH tiers at sep<1: HIGH-QSO 237 and HIGH-GALAXY 1 real, against shifted-control means 1.0 and 1.5 (+60 arcsec RA / -60 arcsec Dec, own re-match to the same cone tiles, per density stratum and per field in the tables). Planted test recovered 20/20 synthetic rows at <1 arcsec (shifted +60 arcsec: 0/20). Verdicts over the 238 HIGH sep<1 catalogue candidates: {"NOT-PIXEL-VETTED-CAP": 217, "KNOWN-SIMBAD": 12, "PRIOR-SELECTION": 5, "PIXEL_NOT_CHECKED": 2, "UNKNOWN-OBJECTS": 2}. UNKNOWN-OBJECTS rows (2) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. DSC probabilities in crowded or nebular ecliptic fields are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor.'
claim_type: measurement
status: candidate
kind: ecliptic-gaia-dr4-apclass-dsc
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/tiers_stratum.png
  figure_caption: 'Left: HIGH-QSO counts. Right: HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources, ecliptic programs 1020/1083.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1020 and 1083
- Gaia DR4 gaiadr4.gaia_source plus gaiadr4.ap_class queried 2026-12-14 via aip TAP
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO 237 vs 1.0; HIGH-GALAXY 1 vs 1.5'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum and per field in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '2 UNKNOWN-OBJECTS rows'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD/Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match and ap_class cache reused read-only from muse_gaiadr4eclipticxp'
  dim: 'That search used ap_class only as a DSC guard inside XP stellar classes and took no DSC tier counts; this entry is the ap_class tier product'
reproduce:
  command: sh findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/run_all.sh
  files:
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/tables.txt
    label: Tier tables per field and density stratum real vs shifted, canary, planted test, dedupe notes, pixel verdicts, cone disposition, verdicts
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/run_all.sh
    label: Gated sequential chain canary join controls dedupe pixel cones figs entry
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/gated.sh
    label: Load-gated launcher wait at load>=40 never start >=48
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/RULES.md
    label: Frozen dated rules 2026-12-14 before any DSC tier count
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/taplib.py
    label: Sequential TAP client ESA first AIP fallback generic UA
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/aplib.py
    label: Stratum group and frozen tier definitions
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/00_canary.py
    label: TAP must-return canaries plus own-cone verification before any count
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/01_join.py
    label: Real DSC join on reused read-only DR4 match
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/02_controls.py
    label: Own shifted-position controls re-match plus planted test
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/03_dedupe.py
    label: Prior and concurrent sibling dedupe inventory at runtime
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/04_pixel.py
    label: L2 pixel vetting of ranked capped finalists with latent screen
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/05_cones.py
    label: Fresh SIMBAD and Skydex cones for pixel pass finalists
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/06_figs_entry.py
    label: Figures verdicts and tables bundle
  - path: findings/code/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/07_entry.py
    label: This entry generator
  data_inputs: Roman ecliptic quality samples read only via muse_gaiadr4eclipticxp caches (bright sample, real match, ap_class cache); Gaia DR4 cone tiles from muse_gaiadr4ecliptic queried 2026-12-13/14; own TAP canary and own-cone verification queried 2026-12-14; Roman L2 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope programs 1020 and 1083 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman ecliptic (1020/1083) sources

## Claim
A dated frozen rule (2026-12-14, before any ecliptic ap_class tier count by this search) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman ecliptic sample (15<=mF158<=22, S/N>=20, ext<0.2, nn_d>=2 arcsec; 120099 rows: 1020 in 19 fields plus Orion and the 303-deg stare in 1083) matched to Gaia DR4 by proper-motion propagation to each field epoch (real match reused read-only from muse_gaiadr4eclipticxp; headline uses its stored sep<1 arcsec subset; 50344 unique matched at sep<2, ap_class present for 50303 of them). Unique HIGH tiers at sep<1: HIGH-QSO 237 and HIGH-GALAXY 1 real, against shifted-control means 1.0 and 1.5 (+60 arcsec RA / -60 arcsec Dec, own re-match to the same cone tiles, per density stratum and per field in the tables). Planted test recovered 20/20 synthetic rows at <1 arcsec (shifted +60 arcsec: 0/20). Verdicts over the 238 HIGH sep<1 catalogue candidates: {"NOT-PIXEL-VETTED-CAP": 217, "KNOWN-SIMBAD": 12, "PRIOR-SELECTION": 5, "PIXEL_NOT_CHECKED": 2, "UNKNOWN-OBJECTS": 2}. UNKNOWN-OBJECTS rows (2) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. DSC probabilities in crowded or nebular ecliptic fields are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor.

## Method
Frozen rules in RULES.md (dated 2026-12-14, before any ecliptic DSC tier
count by this search). Roman parent: 120099 bright rows (mF158 15-22,
S/N>=20, ext<0.2, nn_d>=2 arcsec) from the muse_gaiadr4ecliptic quality
samples, read-only via muse_gaiadr4eclipticxp. Real Gaia DR4 match reused
read-only (per-field epoch propagation, stored separations; headline
subset sep<1 arcsec). ap_class combmod probabilities from the sibling
read-only cache (51220 rows fetched for the real+shifted matched union);
own TAP canary before any count (ap_class by-id row, own s1020_p00 cone,
and an own 0.5-deg s1020_p06 cone verification against the cache; ESA TAP
first, AIP partner fallback once if ESA is unavailable, endpoint named
in identifiers). All tier counts per Roman nearest-neighbour density
stratum (nn 2-3, 3-5, 5+ arcsec), per field (21 subfields), and per group
(1020 pooled, Orion, 303 stare), real against two shifted controls
(+60 arcsec RA, -60 arcsec Dec) re-matched by this search to the same
cone tiles and joined identically; planted test 20/20 required (see
tables). Prior/concurrent dedupe at 2 arcsec against the eclipticxp
pixel-pass/claimed/overlap lists, the gaiadr4ecliptic headline list, and
any gaiadr4eclipticqso/gaiadr4eclipticspec headline tables present at
runtime (inventoried with timestamps in dedupe_notes.json; absent lists
are NOT_PRESENT_AT_RUNTIME and the coordinator rechecks before any PR).
Pixel vetting (cap 15 per HIGH tier, ranked as frozen) on L2 stamps:
growth, centroid offset, bright-star growth reference, neighbour/wedge
tests, and the predecessor-exposure latent screen. Fresh SIMBAD TAP
cones (30 arcsec query, 10 arcsec identity radius, Harvard mirror,
3C 273 canary in the same run) and Skydex match.py cones (2 arcsec) for
pixel-pass finalists. NED not checked. No AGN claim beyond the DR4 DSC
class plus the frozen gates is made anywhere in this entry. Distinct
siblings: gaiadr4eclipticxp owns AP-XP stellar classes (ap_class was its
guard only), gaiadr4eclipticqso owns qso_candidates DQ90-primary gates,
gaiadr4eclipticspec owns galaxy/qso candidate redshifts, and
gaiadr4ecliptic owns DR4-only/vari/high-PM observables; this entry uses
ap_class combmod tiers alone.

## UNKNOWN-OBJECTS table
- 6835872078617612288 ra=319.07338 dec=-16.15626 HIGH-QSO pq=1.000 pg=0.000 ps=0.000 sep=0.00as G=18.70 mF158=18.37 s1020_p11 nn3-5 pixel growth=1.53 (star 1.45) offset=0.04as SIMBAD nearest none within 30arcsec
- 6565912733861990272 ra=327.15980 dec=-43.29388 HIGH-QSO pq=1.000 pg=0.000 ps=0.000 sep=0.00as G=18.03 mF158=18.31 s1020_p17 nn3-5 pixel growth=1.24 (star 1.22) offset=0.04as SIMBAD nearest none within 30arcsec

## What was not checked
qso_candidates, galaxy_candidates and gum tables were not used (ap_class
product only). NED not checked. Pixel cap 30 as frozen; remaining
eligible sources are catalogue-level verdicts. The 303 stare inherits
the sibling 12-of-120-exposure subset sensitivity. DSC combmod classes
in crowded/nebular ecliptic fields (Orion) are expected to misclassify
stars and blends; shifted controls measure the chance floor and
validate no single class.
Additional figures staged with this entry:
  - findings/assets/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/tiers_group.png
  - findings/assets/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/pixel_contact.png
