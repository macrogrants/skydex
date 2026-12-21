---
id: tyc-6174-522-1-dark-partner
name: "TYC 6174-522-1 (Shadow Dancer)"
short_description: "A star in Libra circles an unseen partner every 647 days that is too faint to be a normal star"
claim: "The Gaia DR4 AstroSpectroSB1 orbit of the G = 11.0 subgiant TYC 6174-522-1 (P = 647.2 +/- 0.7 d, e = 0.185, K1 = 7.24 km/s) implies a 0.60-0.69 Msun companion (Gaia nss_masses) that adds < 1.0% of the G-band light, at or below what a main-sequence star of that mass would add (0.9-3.7%); we flag it as a white-dwarf (or close M-dwarf pair) companion candidate."
claim_type: new discovery
kind: dark-companion-binary-candidate
uat:
  - "Astrometric binary stars"
  - "Spectroscopic binary stars"
  - "White dwarf stars"
  - "Subgiant stars"
moving: false
discoverer: "Derek Gathright (@derek), with Claude (Anthropic)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: "findings/assets/tyc-6174-522-1-dark-partner/cutout.webp"
  cutout_label: "DSS2 colour (N up, E left)"
  fov_arcsec: 180
  survey: dss2
  blink_surveys: ["dss2", "ps1"]
  scale_label: "3' (~85,000 AU at 472 pc)"
  figure: null
  figure_caption: null
coords:
  ra_deg: 228.152044
  dec_deg: -17.799488
  epoch_mjd: null
identifiers:
  - "Gaia DR4 6257647851398552960"
  - "Gaia DR3 6257647851398552960"
  - "TYC 6174-522-1"
  - "TIC 432253941"
  - "EPIC 249807685"
  - "2MASS J15123648-1747583"
summary_rows:
  - label: period
    value: "647.17 d"
    dim: "+/- 0.71 d"
  - label: eccentricity
    value: "0.185"
    dim: "+/- 0.012"
  - label: companion mass (Gaia nss_masses)
    value: "0.646 Msun"
    dim: "0.60-0.69"
  - label: companion light (Gaia limit)
    value: "< 1.0%"
    dim: "normal star would give 0.9-3.7%"
  - label: distance
    value: "472 pc"
    dim: "DR4 parallax 2.121 +/- 0.011 mas"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (periastron = 0, DR4 t_periastron taken relative to J2017.5)"
    y_label: "Radial velocity (km/s)"
    series:
      - label: "Gaia DR4 orbit solution"
        points: [[0.0,-20.92],[0.01,-20.84],[0.02,-20.82],[0.03,-20.87],[0.04,-20.97],[0.05,-21.14],[0.06,-21.35],[0.07,-21.62],[0.08,-21.93],[0.09,-22.28],[0.1,-22.66],[0.11,-23.07],[0.12,-23.5],[0.13,-23.95],[0.14,-24.42],[0.15,-24.89],[0.16,-25.37],[0.17,-25.85],[0.18,-26.33],[0.19,-26.81],[0.2,-27.28],[0.21,-27.74],[0.22,-28.2],[0.23,-28.64],[0.24,-29.07],[0.25,-29.49],[0.26,-29.89],[0.27,-30.28],[0.28,-30.66],[0.29,-31.02],[0.3,-31.36],[0.31,-31.69],[0.32,-32.01],[0.33,-32.31],[0.34,-32.59],[0.35,-32.86],[0.36,-33.12],[0.37,-33.36],[0.38,-33.59],[0.39,-33.8],[0.4,-34.0],[0.41,-34.18],[0.42,-34.35],[0.43,-34.51],[0.44,-34.65],[0.45,-34.78],[0.46,-34.89],[0.47,-34.99],[0.48,-35.08],[0.49,-35.15],[0.5,-35.21],[0.51,-35.25],[0.52,-35.28],[0.53,-35.3],[0.54,-35.3],[0.55,-35.29],[0.56,-35.27],[0.57,-35.23],[0.58,-35.17],[0.59,-35.1],[0.6,-35.02],[0.61,-34.92],[0.62,-34.8],[0.63,-34.67],[0.64,-34.52],[0.65,-34.35],[0.66,-34.17],[0.67,-33.97],[0.68,-33.75],[0.69,-33.52],[0.7,-33.26],[0.71,-32.99],[0.72,-32.7],[0.73,-32.38],[0.74,-32.05],[0.75,-31.7],[0.76,-31.33],[0.77,-30.93],[0.78,-30.52],[0.79,-30.09],[0.8,-29.64],[0.81,-29.18],[0.82,-28.69],[0.83,-28.19],[0.84,-27.68],[0.85,-27.16],[0.86,-26.63],[0.87,-26.09],[0.88,-25.56],[0.89,-25.02],[0.9,-24.5],[0.91,-23.99],[0.92,-23.49],[0.93,-23.02],[0.94,-22.59],[0.95,-22.19],[0.96,-21.83],[0.97,-21.52],[0.98,-21.26],[0.99,-21.06],[1.0,-20.92]]
      - label: "RAVE DR6 (2009) and GALAH DR3 (2017), measured"
        points: [[0.7269,-32.64,1.87],[0.7346,-32.53,1.5],[0.1801,-26.37]]
reproduce:
  command: "python3 findings/code/tyc-6174-522-1-dark-partner/hunt_code.py"
  files:
    - path: findings/code/tyc-6174-522-1-dark-partner/hunt_code.py
      label: "Every analysis cell in order: patch selection, oddness score, DR4 queries, mass and light test, TESS, old surveys, DASCH"
    - path: findings/code/tyc-6174-522-1-dark-partner/dark_partner_test.csv
      label: "Companion mass and expected light share if it were a normal star, for three primary masses"
    - path: findings/code/tyc-6174-522-1-dark-partner/old_speeds_vs_dr4_orbit.csv
      label: "RAVE DR6 and GALAH DR3 velocities against the DR4 orbit under J2017.5 and J2016.0 time references"
    - path: findings/code/tyc-6174-522-1-dark-partner/oddness_scores_all348.csv
      label: "Oddness scores for all 348 Gaia stars in the searched patch"
    - path: findings/code/tyc-6174-522-1-dark-partner/old_position_drift_check.csv
      label: "Tycho-2, UCAC4 and 2MASS positions against the DR4 proper motion"
    - path: findings/code/tyc-6174-522-1-dark-partner/dasch_plate_magnitudes.csv
      label: "DASCH DR7 photographic magnitudes, 1889-1989 (1,143 kept plates)"
    - path: findings/code/tyc-6174-522-1-dark-partner/k2_c15_check.json
      label: "K2 Campaign 15 light-curve box search, real and flipped"
  repo: null
  data_inputs: "ESA Gaia TAP (gaiadr3, gaiadr4.nss_two_body_orbit, gaiadr4.nss_masses, gaiadr4.dr3_neighbourhood); MAST QLP/TARS TESS S91 and K2 C15 EVEREST light curves; CfA VizieR mirror (RAVE DR6, GALAH DR3, Tycho-2, UCAC4, UCAC5, 2MASS); DASCH DR7 public Starglass API; Mamajek dwarf colour table"

credit:
  observed_by: "ESA Gaia / DPAC; RAVE; GALAH (AAT/HERMES); NASA TESS and K2; Harvard College Observatory plates via DASCH"
  measured_by: "Gaia DPAC (orbit and masses); Derek Gathright with Claude (light test, archival checks)"
  found_by: "Derek Gathright (@derek), with Claude (Anthropic)"
data:
  survey: "Gaia DR4 + RAVE DR6 + GALAH DR3 + TESS + K2 + DASCH"
  release: "Gaia DR4 (Dec 2026); RAVE DR6; GALAH DR3; TESS QLP/TARS S91; K2 C15 EVEREST v2.0; DASCH DR7"
  usage_rules: "Public non-embargoed archival data"
known_check:
  date: "2026-12-20"
  sources:
    - "Skydex llms.txt index, 432 related entry pages and a full repo grep (Gaia id and TIC)"
    - "arXiv, OpenAlex and Zenodo by Gaia id, TYC, TIC, EPIC and 2MASS names"
    - "ExoFOP-TESS (no TOI or CTOI)"
    - "VSX, WDS, NASA Exoplanet Archive, eRASS1, ROSAT, ASAS-SN, ASAS-3, APOGEE, LAMOST"
    - "Web search"
  result: "No prior Skydex entry or paper naming the star found. Gaia DR3 already lists an AstroSpectroSB1 orbit (P = 650.6 d). NED lists the star's own WISE source (WISEA J151236.49-174758.1) as extragalactic, which is a catalogue mix-up, not a separate object. CDS SIMBAD returned 'page unavailable' and the CfA SIMBAD mirror timed out, so SIMBAD could not be checked. The Shahaf et al. 2024 white-dwarf companion catalogue could not be located on VizieR, so it could not be checked."

reported_to: "Star Hunter (starhunter.fun results/36), 2026-12-20"
---

## Plain-language summary
Gaia watched this ordinary-looking star in Libra wobble around an unseen partner every 647 days, and the wobble says the partner weighs about two thirds of the Sun. A normal star that heavy should glow enough for Gaia to notice, but it adds less than 1% of the light, so the partner may be a white dwarf, the cooled core of a dead star.

## Introduction
Gaia DR4's combined astrometric and velocity orbits give companion masses directly, so companions that are heavy but faint stand out. TYC 6174-522-1 scored highest of 348 stars (score 22.9 against 18.0 for the next) in a random 0.5-degree patch searched for unusual Gaia properties; its orbit was already in Gaia DR3 (AstroSpectroSB1, P = 650.6 d), and DR4 refines it and adds companion masses.

## Methods
We took the DR4 AstroSpectroSB1 solution and nss_masses, then compared the companion's allowed light (fluxratio upper limit 0.010) with Mamajek main-sequence dwarfs of the same mass for three primary masses (1.33, 1.53, 1.74 Msun). Independent velocities from RAVE DR6 (2009) and GALAH DR3 (2017), TESS S91 and K2 C15 light curves (each searched for dips against its flipped copy), Tycho-2/UCAC positions and 1,143 DASCH plates (1889-1989) served as checks.

## Results
The companion has 0.646 Msun (0.60-0.69) for Gaia's primary mass and 0.65-0.80 Msun for the FLAME masses; a main-sequence star of that mass would add 0.9-3.7% of the G-band light, against Gaia's < 1.0%. The wobble and velocity orbits agree in size (0.631 vs 0.601 AU), the old RAVE and GALAH velocities land on the DR4 curve to within 0.4 km/s, and neither TESS (SDE 12.0 vs 14.9 flipped) nor K2 (3.8 vs 3.6) shows dips; the star stayed near magnitude 12.1 for a century.

| Check | Result |
| --- | --- |
| Light share, normal-star partner | 0.9-3.7% (Gaia limit 1.0%) |
| RAVE/GALAH vs DR4 orbit | within 0.4 km/s |
| TESS / K2 dips | none above flipped |

## Discussion
For Gaia's own primary mass a normal-star partner would sit right at the light limit (0.9-1.4%), so a pair of close red dwarfs (about 0.15% of the light) is not ruled out, and the velocity match holds only if DR4's t_periastron is counted from J2017.5, which DR4 does not document. GALEX never observed this spot, so the ultraviolet test could not be done, and because the DR3 orbit exists the Shahaf et al. (2024) census of DR3 white-dwarf companions may already include this star; we could not get that table. A spectrum near velocity extremes (looking for a second set of lines) or a UV image would decide between a white dwarf and two red dwarfs.
