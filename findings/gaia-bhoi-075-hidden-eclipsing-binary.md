---
id: gaia-bhoi-075-hidden-eclipsing-binary
name: 'A Hidden Eclipsing Binary Explains Gaia-BHOI-075''s Black Hole'
short_description: 'A 4.9-day eclipsing binary sits within about 10 au of this giant and may be its ''black hole''; not yet shown'
subtitle: 'Re-analysis of an ''uncertain'' catalogue black-hole candidate · Gaia DR4 epoch photometry + astrometry + velocities · TESS Sector 80'
claim: 'Gaia DR4 lists Gaia-BHOI-075, a cool giant in an 873.5-d orbit, as an ''uncertain'' black-hole candidate: with the catalogue''s 9.9 Msun primary its unseen companion would have 18.2 Msun if it were dark. An eclipsing binary with a mean period of 4.90607 +- 0.00004 d lies within about 10 au of the giant in projection. Gaia''s own epoch photometry contains the eclipses: 6 events whose lost light is 0.85 mag bluer than the system, so it is not the giant''s. The highest peak of a blind search of the Gaia photometry predicts all 5 minima seen by TESS in 2024, 476 cycles later, to within 1.4 h. Gaia''s epoch astrometry shows no photocentre shift during the eclipses, which places the binary within 3-4 mas (8-10 au; 95%) of the giant, the scale of the 873.5-d orbit. If the binary is the 873.5-d companion and carries the dynamical mass (12.0-14.1 Msun for a 3-5 Msun giant), no black hole is needed: its light shrinks the photocentre orbit, the dilution noted by An et al. (2026). This reading has open problems: the giant would be 4600-5100 K, warmer than Gaia''s spectroscopic 4064 K, and the hot stars would be 2-7 times as luminous as dwarfs of their mass. That the binary carries the companion''s mass is not yet shown; eclipse timing can settle it. Paper and code: doi:10.5281/zenodo.25157470.'
claim_type: 'discovery of an eclipsing binary inside a catalogue black-hole candidate; the explanation it offers is not yet shown'
kind: eclipsing-binary
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 278.68739
  dec_deg: -7.53026
identifiers:
- 'Gaia-BHOI-075 = Gaia DR4 4156798541685865984'
- doi:10.5281/zenodo.25157470
images:
  figure: findings/assets/gaia-bhoi-075-hidden-eclipsing-binary/figure.webp
  figure_caption: 'The hidden eclipsing binary in Gaia-BHOI-075. (a) Gaia DR4 epoch photometry folded on the Gaia-only ephemeris: flux deficits in G (filled), BP (squares) and RP (triangles). Both eclipses (A, and B at phase 0.564) are about twice as deep in BP as in RP. Grey rings: the two transits with CCD processing flag 16. Lines: two-Gaussian G model fitted to all 85 transits (solid; depths 8.3% and 6.4%) and without the flagged transits (dashed; 5.9% and 6.3%, the depths adopted). (b) TESS Sector 80 light curve (30-min bins, slow trends removed). Triangles: eclipse times predicted from Gaia alone, 476 cycles earlier. TESS depths are diluted by sky background and neighbours in the 21 arcsec pixels.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Eclipsing binary'
  value: 'mean period 4.90607 +- 0.00004 d; 6 eclipse events in Gaia epoch photometry, lost light 0.85 mag bluer than the system'
  dim: 'Gaia alone does not single out the period; its highest peak predicts all 5 TESS minima of 2024, 476 cycles later, to within 1.4 h (<= 1.1 sigma)'
- label: 'Where it is'
  value: 'within 3-4 mas (8-10 au; 95%) of the giant'
  dim: 'no photocentre shift during eclipses; an unrelated star is very unlikely; at most 0.9% of circular orbits of 13-100 au fit both the astrometry and the giant''s velocities'
- label: 'Light and density'
  value: 'at least 0.12 of the G light; combined mean density 0.040-0.045 solar'
  dim: 'from the Gaia eclipse depths and the period'
- label: 'If it is the 873.5-d companion'
  value: 'dynamical mass 12.0-14.1 Msun for a 3-5 Msun giant; no black hole needed'
  dim: 'stars of its size at 21000-26000 K shrink the photocentre orbit to 0.65-0.74 of the giant''s (dilution noted by An et al. 2026)'
- label: 'Open problems'
  value: 'giant would be 4600-5100 K against Gaia''s spectroscopic 4064 K; hot stars 2-7 times as luminous as dwarfs of their mass'
  dim: 'that the binary carries the companion''s mass is not yet shown'
- label: 'Test'
  value: 'eclipses of an 873.5-d companion arrive 7-10 min early and late with that orbit'
  dim: '48 timings good to 5 min over 2027-2029 would detect this at 6.5-9.3 sigma in an idealised forecast'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry, epoch astrometry, RVS velocities and catalogue rows of source 4156798541685865984 (public); TESS Sector 80 full-frame images (TESScut, MAST). Code, inputs and results: bhoi075_hidden_eclipsing_binary_code.zip at doi:10.5281/zenodo.25157470.'
credit:
  observed_by: 'ESA Gaia (DPAC); NASA TESS'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Black-hole candidate list and catalogue orbit (flagged ''uncertain''): Gaia DR4 (Gaia Collaboration 2026). Dilution of the photocentre orbit: An et al. 2026 (arXiv 2612.09953). The eclipsing binary and its location: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 non-single-star catalogue (873.5-d orbit; uncertain black-hole candidate)'
  - 'An et al. 2026, arXiv 2612.09953 (photocentre dilution)'
  - 'SIMBAD, AAVSO VSX, ZTF variable catalogues (no eclipse period listed)'
  result: 'SIMBAD, VSX, the ZTF variable catalogues, the Gaia DR4 papers and An et al. 2026 give no eclipse period for this source; Gaia DR4 classifies it as a long-period variable (eclipsing binary probability 0.02). The black-hole candidate itself is from Gaia DR4.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157470 (2026-12-13)
---
