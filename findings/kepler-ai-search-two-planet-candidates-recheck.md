---
id: kepler-ai-search-two-planet-candidates-recheck
name: Rechecking an AI model's exoplanet discoveries (KIC 5689121 and KIC 6691030)
batch_count: 2
short_description: 'Both Kepler planet signals found with AI coding tools are recovered and sit on the named stars; still candidates'
subtitle: Independent recheck of the two Kepler candidates in OpenAI's 2026 November 24 report · KBonus light curves, Kepler pixels, Gaia DR4
claim: 'Both planet signals that a search built with AI coding tools recently reported in public Kepler data (OpenAI, 2026 November 24) are recovered from the public data with code written for this paper: a blind period search finds the claimed period as the strongest signal of each star, and transit fits to 74 and 276 transits give 13.769465 +- 0.000065 d for KIC 5689121 (claimed 13.77 d) and 4.771952 +- 0.000013 d for KIC 6691030 (claimed 4.8 d). The light lost in transit is centred 0.3 and 0.2 arcsec from the stars named, with season-dependent position errors that leave room for a source within about 1-2 arcsec; difference images (combined offsets 0.3 +- 0.4 and 0.2 +- 0.1 arcsec) rule out the bright Kepler target beside each star, and every other catalogued Gaia DR4 source on the pixels, as the source of the signal, for any assumed image width within 25% of nominal. Odd and even transits agree (to within about 30% at 3 sigma), there is no secondary eclipse of the transit''s duration at phase 0.5 deeper than 13% and 12% of the transit depth, neither period follows the spacecraft''s momentum dumps, and Gaia DR4 sees no sign of a companion to either early-M dwarf (295 and 487 pc). If the dips are planets, their radii are 2.6 +- 0.2 Earth radii (the report gave 2.4) and 3.2 +- 0.3 Earth radii; KIC 6691030''s radius rests on a flux scale that changes between seasons (2.8-3.5 by season, 3.7 on the nominal Kepler scale). They remain candidates, as the report says: these tests do not exclude a faint eclipsing binary within about 1-2 arcsec of either star. The 49 further candidates of the second search in the same report are not public and could not be checked. Paper and code: doi:10.5281/zenodo.25166568.'
claim_type: independent check of candidates found by others (recovery and vetting; no confirmation)
kind: transiting-planet-candidates-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 285.90782
  dec_deg: 40.94199
identifiers:
- KIC 5689121
- KIC 6691030
- doi:10.5281/zenodo.25166568
images:
  figure: findings/assets/kepler-ai-search-two-planet-candidates-recheck/figure.webp
  figure_caption: 'Both reported signals, recovered from the public data. Light curves: KBonus photometry folded on our periods (grey: single 30-minute points; blue: binned means; black: transit model at the posterior medians). Images: mean out-of-transit minus in-transit Kepler pixels for one pixel mask, so a bright pixel is where light is lost. Orange circle: the claimed star (Gaia DR4 position); orange cross: fitted position of the lost light; black squares: other Gaia stars, including the bright Kepler target the pixels were downloaded for.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: KIC 5689121
  value: P = 13.769465 +- 0.000065 d (claimed 13.77 d), 74 transits; 2.6 +- 0.2 Earth radii if a planet (report 2.4)
  dim: light lost 0.3 arcsec from the star; early-M dwarf at 295 pc; 7.1 arcsec from the Kepler target KIC 5689116
- label: KIC 6691030
  value: P = 4.771952 +- 0.000013 d (claimed 4.8 d), 276 transits; 3.2 +- 0.3 Earth radii if a planet
  dim: light lost 0.2 arcsec from the star; early-M dwarf at 487 pc; radius 2.8-3.5 by season, 3.7 on the nominal Kepler flux scale
- label: Vetting
  value: odd/even agree; no secondary eclipse deeper than 13% and 12% of the transit; no momentum-dump period; no Gaia DR4 sign of a companion
  dim: bright neighbours and every other catalogued Gaia DR4 source on the pixels ruled out as the source
- label: Status
  value: both remain candidates, as the report says
  dim: a faint eclipsing binary within about 1-2 arcsec is not excluded; the 49 candidates of the second search are not public
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'KBonus light curves (Martinez-Palomera et al. 2023), Kepler target pixel files and pipeline light curves (MAST), Gaia DR4 and DR3, 2MASS, NASA Exoplanet Archive and ExoFOP tables. Code, results and small catalogue inputs: ai_exoplanet_claims_audit_code.zip at doi:10.5281/zenodo.25166568.'
credit:
  observed_by: NASA Kepler mission; KBonus (Martinez-Palomera et al.); ESA Gaia (DPAC); 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The two signals: Kevin Bond (search built with OpenAI Codex), as described by OpenAI (2026 November 24); Kuber Mehta independently found the KIC 5689121 signal and Vishal Gajjar (SETI Institute) independently found both. Recheck: Varun Mathur.'
data:
  survey: Kepler + KBonus + Gaia DR4
  release: Kepler (MAST), KBonus, Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - OpenAI (2026 November 24), Searching for distant planets with Astra (the report rechecked)
  - NASA Exoplanet Archive KOI cumulative table, Kepler DR25 threshold-crossing events and ExoFOP (2026-12-13); nearest Kepler entries 3.2 and 1.5 arcmin away
  - Skydex findings list (2026-12-13)
  result: 'Neither star appears in the KOI, DR25 TCE or ExoFOP lists. No earlier independent check of the two signals was found. The detections are credited to Bond, Mehta and Gajjar; this entry is an independent recovery and vetting, not a confirmation.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25166568 (2026-12-13).
---

## Left open
- A faint eclipsing binary within about 1-2 arcsec of either star.
- KIC 6691030's radius depends on a flux scale that changes between seasons.
- The 49 TESS and archive candidates of the second search (not released).
