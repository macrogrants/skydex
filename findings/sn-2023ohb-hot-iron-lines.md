---
id: sn-2023ohb-hot-iron-lines
name: SN 2023ohb
short_description: 'Listed as a supernova, but its spectrum shows iron without nine and ten electrons: likely a black hole flare'
claim: The official spectrum of the type IIn supernova SN 2023ohb shows [Fe X] 6374, [Fe XI] 7892 and probably [Fe XIV] 5303. [Fe X] is about 30 to 100 times as luminous as it ever became in SN 2005ip. SN 2023ohb was most likely a flare of the black hole in the centre of its galaxy.
claim_type: new candidate
kind: black-hole-flare-candidate
uat:
- Supernovae
- Tidal disruption
- Active galactic nuclei
moving: false
discoverer: Danielius Stasiulis (@xndanius)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  fov_arcsec: 40
  survey: auto
  figure: findings/assets/sn-2023ohb-hot-iron-lines/figure.webp
  figure_caption: 'Official spectrum of 14 October 2023 (Lick 3 m). Grey: light of the night sky or air. Bottom: oxygen and iron lines.'
coords:
  ra_deg: 352.157444
  dec_deg: -15.896683
  epoch_mjd: 60150.44
identifiers:
- SN 2023ohb
- Gaia DR4 2407345906896086656
summary_rows:
- label: '[Fe X] 6374'
  value: 4.6 +/- 0.5 angstrom
  dim: 0.8 to 3.1 x 10^40 erg/s
- label: '[Fe XI] 7892'
  value: 3.3 +/- 0.5 angstrom
- label: '[Fe XIV] 5303'
  value: 5.3 +/- 1.3 angstrom
  dim: probably real
- label: '[O III] 5007'
  value: 6.4 +/- 1.2 angstrom
  dim: for comparison
- label: our own estimate
  value: 94%
  dim: that it was no supernova; not settled
reproduce:
  command: null
  files:
  - path: findings/code/sn-2023ohb-hot-iron-lines/lines.csv
    label: All measured lines of the official spectrum
  repo: https://doi.org/10.5281/zenodo.25592126
  data_inputs: Official spectrum of SN 2023ohb (Transient Name Server, belongs to its observers); ZTF; Gaia DR4; NEOWISE
credit:
  observed_by: 'Spectrum: M. Rich and O. Caceres, Lick 3 m telescope, Kast; reduction J. Wise (ZTF). Also ZTF, Gaia and NEOWISE'
  measured_by: Danielius Stasiulis with Claude (Anthropic)
  found_by: Danielius Stasiulis with Claude (Anthropic)
data:
  survey: Transient Name Server; ZTF; Gaia; NEOWISE
  release: official spectrum of 14 October 2023
  usage_rules: Spectrum shown with credit to its observers; not redistributed as data
known_check:
  date: '2026-12-24'
  sources:
  - 'Transient Name Server: the official page of every object, with its remarks'
  - OpenAlex full text of papers, by name of every object
  - about 400 arXiv papers on supernova samples and on objects with two events
  - VizieR, VSX and Milliquas by position
  - D. Bishop's lists of removed objects
  - Zenodo, Skydex and web search by name
  result: No earlier report of these iron lines or of doubt about SN 2023ohb was found. Hiramatsu et al. (arXiv:2411.07287) use it as an ordinary type IIn supernova. SIMBAD could not be opened, and most CBET circulars are behind a paywall.
reported_to: 'Zenodo doi:10.5281/zenodo.25592126; Transient Name Server: not yet'
---

## Plain-language summary
SN 2023ohb is listed as an exploding star. Its official spectrum also shows strong light of iron that has lost nine and ten electrons, which points to a black hole that suddenly swallowed matter.

## Introduction
Supernovae of type IIn and flares of black holes in galaxy centres look alike. Strong lines of this highly charged iron are typical of a rare class of galaxy cores in which a black hole is thought to have torn a star apart (Wang et al. 2012, arXiv:1202.1064).

## Methods
The official spectrum was measured from the points plotted on the official page. Each line was fitted on a smooth background. As a control, the same fit was made at 112 places without a known line. ZTF, Gaia and NEOWISE gave the light of the galaxy core and of the dust around it.

## Results
The iron lines improve the fit by 312 ([Fe X]), 158 ([Fe XI]) and 51 ([Fe XIV]) in chi-square, the control places by 12 at most. [Fe X] has 0.8 to 3.1 x 10^40 erg/s. SN 2005ip, the supernova with the best measured lines of this kind, reached 3 x 10^38 erg/s (Smith et al. 2009, arXiv:0809.5079). The dust glowed with about ten times more energy than the visible light carried. The extra infrared light lies 0.04 +/- 0.03 arcsec from the centre of the galaxy, and the core had varied before.

## Discussion
This case is not settled. The event became redder, as a cooling supernova would. We found no spectrum from before the event, so an old set of iron lines beside a real supernova is not excluded. [Fe X] falls into a band of oxygen in our own air, but the shape and place of the line do not fit that band, and [Fe XI] is free of it. Calcium ([Ca V] 5309) may add to the [Fe XIV] line, and a small part of [Fe XI] may be magnesium. One new spectrum of the core would settle the case.
