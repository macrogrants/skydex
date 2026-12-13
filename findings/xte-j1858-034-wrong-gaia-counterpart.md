---
id: xte-j1858-034-wrong-gaia-counterpart
name: 'XTE J1858+034 Has the Wrong Gaia Counterpart'
short_description: 'The Gaia star that SIMBAD attaches to this X-ray pulsar is a spotted M dwarf 204 pc away, 120 arcsec from the pulsar'
subtitle: 'Catalogue correction · Gaia DR4 + Chandra Source Catalog 2 + ZTF · confirms Tsygankov et al. 2021'
claim: 'The Gaia star that SIMBAD attaches to the X-ray pulsar XTE J1858+034, with a parallax of 4.87 +- 0.06 mas, is a magnetically active M dwarf 204 pc away whose spots modulate its light every 14.0 hours; the pulsar lies 120 arcsec away on the sky, is about 50 times more distant, and has no Gaia counterpart. Tsygankov et al. (2021) located the pulsar with Chandra, found its reddened infrared counterpart, and noted that the earlier optical candidate is a foreground star, perhaps a cataclysmic variable. As of 2026 December 13 SIMBAD still places the pulsar on that star, and the XRBcats catalogue (2023) uses the star''s position and the star''s Chandra flux; the catalogue of Fortin et al. (2023) has the correct source. The star''s bias-corrected Gaia DR4 parallax is 4.901 +- 0.045 mas; it has Teff = 3430 K, a radius of 0.43 Rsun and a mass of 0.44 Msun. Its DR4 rotation period, 0.58480 +- 0.00014 d, is recovered from 2074 public ZTF r-band measurements. Whether it spins in 14 or 28 hours, it is not the donor of a cataclysmic variable. Magnetic activity accounts for its X-ray output, log LX/Lbol = -2.94, and for its H-alpha emission. DR4 has no source within 6 arcsec of the pulsar''s Chandra position. A luminosity scaled from SIMBAD''s parallax is too low by a factor of about 2800 (1200-4700 for 7-14 kpc). Paper and code: doi:10.5281/zenodo.25157507.'
claim_type: 'catalogue misidentification (confirms Tsygankov et al. 2021; characterises the foreground star)'
kind: catalogue-misidentification
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 284.678
  dec_deg: 3.439
identifiers:
- 'XTE J1858+034 (X-ray pulsar; no Gaia counterpart)'
- 'Gaia DR4 4280844279597417984 (foreground M dwarf attached to the pulsar in SIMBAD and XRBcats)'
- doi:10.5281/zenodo.25157507
images:
  figure: findings/assets/xte-j1858-034-wrong-gaia-counterpart/figure.webp
  figure_caption: 'What the catalogues say and what the data show. (a) Gaia DR4 sources (grey; larger is brighter) around XTE J1858+034. SIMBAD and XRBcats put the pulsar on the star ringed in blue, 204 pc away. The pulsar is at the orange cross, 120 arcsec to the east (Tsygankov et al. 2021). The dashed ring is the red giant once taken as the nearest Gaia source (Malacaria et al. 2020). (b) The pulsar''s position enlarged: the Chandra 90% circle (radius 1.2 arcsec), the infrared counterpart of Tsygankov et al. 2021 (cross) and every DR4 source in the frame, with its G magnitude. The nearest is 6.1 arcsec away. (c) ZTF r-band measurements of the blue-ringed star folded on P = 0.584841 d; blue points are medians in phase bins. The star is a spotted, fast-rotating M dwarf.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'The catalogued star'
  value: 'M dwarf at 204 pc: parallax 4.901 +- 0.045 mas (bias-corrected DR4), Teff = 3430 K, 0.43 Rsun, 0.44 Msun'
  dim: '120 arcsec from the pulsar''s Chandra position'
- label: 'Rotation'
  value: '0.58480 +- 0.00014 d (14.0 h), recovered from 2074 public ZTF r-band measurements'
  dim: 'matches the DR4 rotation period'
- label: 'Not a cataclysmic variable'
  value: 'a Roche-lobe-filling star of this size would orbit in 3.7-3.8 h; ZTF would have shown 0.03 mag at that period'
  dim: 'magnetic activity accounts for log LX/Lbol = -2.94 and the H-alpha emission'
- label: 'The pulsar'
  value: 'no DR4 source within 6 arcsec of the Chandra position; nearest is 6.1 arcsec away'
  dim: 'position and infrared counterpart from Tsygankov et al. 2021; 7-14 kpc'
- label: 'Catalogues on 2026 December 13'
  value: 'SIMBAD and XRBcats (2023) place the pulsar on the star; Fortin et al. 2023 has the correct source'
  dim: 'a luminosity scaled from SIMBAD''s parallax is too low by a factor of about 2800 (1200-4700 for 7-14 kpc)'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 and DR3 (ESA Gaia archive), Chandra Source Catalog 2, SIMBAD, VizieR, ZTF public data releases (IRSA); all public. Code, stored archive responses and results: xte_j1858_wrong_counterpart_code.zip at doi:10.5281/zenodo.25157507.'
credit:
  observed_by: 'ESA Gaia (DPAC); Chandra; ZTF'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Chandra position, infrared counterpart and the statement that the earlier optical candidate is a foreground star: Tsygankov et al. 2021 (first). Correct source also in Fortin et al. 2023. Earlier nearest-Gaia-source discussion: Malacaria et al. 2020. Nature of the foreground star, the rotation period check and the survey of what current catalogues list: Varun Mathur.'
data:
  survey: 'Gaia DR4 + Chandra Source Catalog 2 + ZTF'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Tsygankov et al. 2021 (credited as first); Fortin et al. 2023; Malacaria et al. 2020'
  - 'SIMBAD and XRBcats as queried on 2026-12-13'
  result: 'Not a new result on the pulsar: Tsygankov et al. 2021 showed the optical candidate is a foreground star. This entry shows the star is an active M dwarf, not a cataclysmic variable, and that SIMBAD and XRBcats still carry the wrong association.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157507 (2026-12-13)
---
