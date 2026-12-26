---
id: dwarfs-too-faint-for-their-distance
name: 'Cool dwarfs too faint for their distance: none found hiding 90% of its light, and a fifth have strong CN and sodium (separate check)'
short_description: 'Confirms earlier results: no cool dwarf found hiding 90% of its light; many too-faint ones have strong CN'
claim: 'Separate check of two results that others made public first. (1) DreamScale123 (8 December 2026) found that dwarfs far below the main sequence often have strong CN bands. In our sample 39 of 196 too-faint dwarfs have both strong CN and strong sodium lines, against 0 of 269 ordinary stars matched in temperature, iron and signal-to-noise; without the 61 stars in which we noticed the pattern it is 17 of 135. Of the 39, 32 are neither on the DreamScale123 lists of CN-strong stars nor on the Zer0codestuff list of faint stars; four of these 32 are on a longer DreamScale123 list of 1,893 too-faint stars, which says nothing about their CN. (2) DreamScale123 (7 December 2026, LAMOST and Gaia) found that fewer than about 6 in 100,000 dwarfs can be stars of normal size that hide half or more of their light, James Jewiss (13 December 2026, Gaia DR3) found none among 20,853 stars of types F, G and K within 100 pc that hides 90%, and Zer0codestuff (24 December 2026, Gaia DR4 spectra) found no mostly covered dwarf. With LAMOST spectra we find no star that hides 90% either: of 783,289 cool dwarfs (3,940 to 5,960 K) with a good single-star solution in Gaia DR4 and a colour that agrees with the spectrum, none is more than 1.5 mag fainter than the faint edge of ordinary stars, so fewer than about 1 in 8,000 can hide 90% of their light behind a cover that leaves the colour unchanged (95% limit). Why the 39 stars are faint is not known, and a wrong iron content in the catalogue is not fully excluded; their radius, helium and abundances were not measured.'
claim_type: confirmation
kind: cool dwarfs too faint for their distance
uat:
- Late-type dwarf stars
- Stellar abundances
- Chemically peculiar stars
- Technosignatures
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/dwarfs-too-faint-for-their-distance/figure.webp
  figure_caption: 'Top left: brightness of the cleaned sample against the faint edge of ordinary stars (blue), and where the same stars would lie with 90% of their light hidden (orange). Top right: share of stars with strong CN and sodium. The asterisk marks the first set, in which we noticed the pattern (3 more stars of that set are among the 129 at 0.3 to 0.45); the 5,600 K line was drawn after seeing the result. Bottom: median spectrum of 22 of these stars divided by their twins; the grey line is the control. The 22 were picked for the CN band near 4,160 angstroms and the sodium lines at 5,892; the other features were not used to pick them.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
summary_rows:
- label: Reported before
  value: Strong CN by DreamScale123; limits on hidden light by DreamScale123, J. Jewiss and Zer0codestuff
  dim: GitHub and Zenodo, 7 to 24 December 2026
- label: Strong CN and sodium
  value: 39 of 196 faint stars; 17 of 135 without the first set
  dim: twins 0 of 269
- label: On none of their lists of faint stars
  value: 28 of the 39
  dim: 4 more only on a longer list, by DreamScale123; 27 of the 39 are cooler than 5,400 K
- label: Stars hiding 90% of their light
  value: fewer than about 1 in 8,000
  dim: 95% limit; colour unchanged, single-star Gaia solution
- label: Left out, beyond 1.5 mag
  value: 166 with a colour that does not fit the spectrum, 25 with a poor or missing Gaia fit value, 92 with both
  dim: probably wrong matches and wrong distances
reproduce:
  command: 'cd findings/code/dwarfs-too-faint-for-their-distance/ && uv run --with numpy,scipy python check.py'
  files:
  - path: findings/code/dwarfs-too-faint-for-their-distance/README.md
    label: What each file is, how the stars were chosen, what was planned beforehand
  - path: findings/code/dwarfs-too-faint-for-their-distance/check.py
    label: Recomputes the counts, limits, shares and checks (seconds)
  - path: findings/code/dwarfs-too-faint-for-their-distance/measure_lines.py
    label: Measures CN, sodium and iron in the LAMOST spectra (needs the spectra)
  - path: findings/code/dwarfs-too-faint-for-their-distance/make_figure.py
    label: Draws the figure
  - path: findings/code/dwarfs-too-faint-for-their-distance/faint_stars.csv
    label: The 196 faint stars with their line strengths, and which of them are on an earlier list
  - path: findings/code/dwarfs-too-faint-for-their-distance/dropped_by_colour.csv
    label: The 166 stars beyond 1.5 mag that the colour rule removed
  - path: findings/code/dwarfs-too-faint-for-their-distance/left_out_gaia_fit.csv
    label: 85 stars beyond 0.75 mag left out for a poor or missing Gaia fit value
  - path: findings/code/dwarfs-too-faint-for-their-distance/comparison_stars.csv
    label: The 269 twins and 240 other comparison stars
  - path: findings/code/dwarfs-too-faint-for-their-distance/brightness_counts.csv
    label: All 783,289 stars, counted by brightness
  - path: findings/code/dwarfs-too-faint-for-their-distance/edge_map.csv
    label: The faint edge for each temperature and iron content
  - path: findings/code/dwarfs-too-faint-for-their-distance/colour_sequence.csv
    label: Usual brightness at each colour
  - path: findings/code/dwarfs-too-faint-for-their-distance/reference_stars.csv
    label: The 118 stars that set the scale of the line strengths
  - path: findings/code/dwarfs-too-faint-for-their-distance/ratio_spectrum.csv
    label: Ratio spectrum of the figure
  - path: findings/code/dwarfs-too-faint-for-their-distance/apogee_stars.csv
    label: Faint, or nitrogen- and sodium-rich, dwarfs in APOGEE
  repo: null
  data_inputs: LAMOST DR10 low-resolution spectra and stellar parameters; Gaia DR4 source table; Gaia DR3, 2MASS, DESI DR1 and APOGEE DR17 for checks.
credit:
  observed_by: LAMOST; ESA Gaia (DPAC); 2MASS; DESI; SDSS (APOGEE)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Strong CN in too-faint dwarfs: DreamScale123 (github.com/DreamScale123/tyc-1463-557-1, 8 December 2026). Limits on hidden light: DreamScale123 (same repository, folder gravity_census, 7 December 2026, also from LAMOST and Gaia) and James Jewiss (Zenodo 25160161, 13 December 2026). Limits on hidden light in Gaia DR4, and more CN-strong stars: Zer0codestuff (github.com/Zer0codestuff/exploringtheuniverse, 24 December 2026). The idea of finding covered stars by comparing two distances, and a first small search: Zackrisson et al. (2018, arXiv:1804.08351). This separate check: Haden Wasserbaech, working with Claude AI agents.'
data:
  survey: LAMOST; Gaia; 2MASS; DESI; APOGEE
  release: LAMOST DR10 v2.0 low resolution; Gaia DR4 and DR3; 2MASS point source catalogue; DESI DR1; SDSS DR17 (APOGEE)
  usage_rules: 'Public data. Guoshoujing Telescope (the Large Sky Area Multi-Object Fiber Spectroscopic Telescope, LAMOST) is a National Major Scientific Project built by the Chinese Academy of Sciences, funded by the National Development and Reform Commission, and operated and managed by the National Astronomical Observatories, Chinese Academy of Sciences. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). 2MASS: Skrutskie et al. 2006, University of Massachusetts and IPAC/Caltech, funded by NASA and NSF. DESI DR1: DESI Collaboration (CC BY 4.0). APOGEE: Majewski et al. 2017, Abdurro''uf et al. 2022, SDSS-IV (www.sdss.org). Variable stars: AAVSO VSX. Catalogues read through VizieR (Harvard mirror), CDS, Strasbourg.'
known_check:
  date: '2026-12-26'
  sources:
  - GitHub code search for all 39 star numbers (2026-12-26)
  - Skydex entries (copy of 2026-12-26) by topic and star number, and Skydex pull requests by topic (2026-12-26)
  - ADS, arXiv and Zenodo, by topic (2026-12-26)
  - AAVSO VSX through VizieR, by position (2026-12-26)
  result: 'Both results were already public on GitHub and Zenodo (see credit); we found neither on ADS or arXiv. On Skydex, technosignature-search-controlled-nulls (Craig R. Walton, 19 December 2026) includes a search for under-luminous stars that found none unexplained, without a stated limit; we found no entry on the CN result. Of our 39 stars, 5 are on the CN-strong lists of DreamScale123, 2 others on the list of too-faint stars of Zer0codestuff and 4 more only on a longer DreamScale123 list of 1,893 too-faint stars; none is in the tables of Jewiss. Also near this on Skydex: allwise-fully-enclosed-dyson-sphere-null and gaia-dr4-100pc-dyson-audit-dippers, which search in the infrared. Known nitrogen-rich field stars: 44 CN-strong metal-poor stars with normal CH in LAMOST DR3 (Tang et al. 2019, arXiv:1812.01656), metal-poor dwarfs (Spite et al. 2022, arXiv:2209.10219) and 266 stars in APOGEE (Yang et al. 2026, arXiv:2608.03288). Shariat et al. (arXiv:2612.20262) described a sodium-rich star that is too small, beside a neutron star candidate, and suggested helium-rich matter; it guided our reading. arXiv lists it as ''Temporarily withdrawn pending consultation with the SDSS-V collaboration''; nothing here uses its data. SIMBAD was offline, so the stars were not looked up there.'
reported_to: not yet
---

## Plain-language summary
A star can look too faint for its distance because something covers it, because it is small, or because its distance, temperature or iron content was measured wrongly. Among 783,289 cool dwarfs we find none that hides 90% of its light. Of the 196 somewhat too faint ones, 39 have strong lines of sodium and of CN, a molecule of carbon and nitrogen. Others reported both results first; this is a separate check with 32 more such stars.

## Reported before
We found these projects on 26 December, after our own analysis.
- [DreamScale123](https://github.com/DreamScale123/tyc-1463-557-1) (8 December 2026): dwarfs far below the main sequence often have strong CN, with strong sodium and normal iron (27 stars, 5,400 to 6,300 K). They used LAMOST too, so the data are not independent. 16 of their CN-strong stars are among our 196; 14 of these are strong by our measure too. On 7 December, from LAMOST gravities: fewer than about 6 in 100,000 dwarfs are normal-size stars that hide half or more (tighter than ours).
- [James Jewiss](https://zenodo.org/records/25160161) (13 December 2026): none of 20,853 stars of types F, G and K within 100 pc hides 90% of its light (fewer than 0.014%).
- [Zer0codestuff](https://github.com/Zer0codestuff/exploringtheuniverse/tree/master/nodes/faint-nitrogen-rich-dwarfs) (24 December 2026): no mostly covered star among 558,846 dwarfs with Gaia spectra (limits tighter than ours), and strong CN in 17 of 44 too-faint stars.

## Methods
LAMOST gives temperature and iron content, Gaia DR4 distance and brightness. 90% of similar stars are brighter than the "faint edge". We kept stars with a good single-star fit in Gaia and a colour that fits the spectrum. "Strong" means above 4 times the scatter of ordinary stars. "Twins" are ordinary stars with the same temperature, iron content and spectrum quality. One magnitude is a factor of 2.5 in brightness.

## Results
**Hidden light (95% limits).** Hiding 90%: fewer than 1 in 8,000. Hiding 50%: 1 in 2,500. Nine stars lie more than 0.75 magnitudes beyond the edge, two of them more than 1. By brightness alone they could hide half or more; the limits count them as possibly covered. Three groups beyond 1.5 magnitudes were left out:
- 166 stars whose colour does not fit the spectrum, which is probably of another star.
- 25 stars with a poor or missing Gaia fit value. 21 had no parallax in Gaia DR3, so wrong distances are likely, not shown. If all 25 were covered, the 90% limit would be 1 in 800.
- 92 stars that fail both the colour and the Gaia test.

**Strong CN and sodium**

| Magnitudes beyond the edge | Below 5,600 K | Above |
| --- | --- | --- |
| matched twins | 0 of 120 | 0 of 149 |
| 0.3 to 0.45 | 14 of 40 | 2 of 89 |
| over 0.45, first set | 18 of 36 | 3 of 22 |
| over 0.45, others | 2 of 5 | 0 of 4 |

We noticed the pattern in a first set of 61 stars (22 have it); of the other 135, 17 do. Our prediction of at least a third for the others above 0.45 failed (2 of 9). The 5,600 K line was drawn after seeing the result. 27 of the 39 are cooler than any CN-strong DreamScale123 star. In the median spectrum of 22 of the 39, magnesium is also stronger and CH weaker.

**Other explanations, tested for the 39 stars**

| Explanation | Result of the test |
| --- | --- |
| Wrong distance | 38 stay over 0.3 magnitudes beyond the edge with the older DR3 parallax |
| Close neighbour | Gaia DR3 shows none within 5 arcsec that is brighter or less than 3 magnitudes fainter |
| Wrong temperature | 36 are 0.3 magnitudes or more too faint for their colour and iron (twins: 8 of 269) |
| Wrong iron content | not fully excluded: four iron lines agree with the catalogue within 0.15 dex in every star, but this check uses the same spectrum and temperature |
| Dust | equally faint at 2 microns |
| Sodium between the stars | the lines at 5,688 and 8,190 angstroms, absent in interstellar gas, are stronger too in that median spectrum |

A colourless cover would pass these tests, but would not strengthen CN and sodium.

## Limits
Why these stars are faint is open. If the catalogue iron were 0.4 dex (2.5 times) too high, only 17 of the 39 would stay more than 0.3 magnitudes beyond the edge; Zer0codestuff also leaves a wrong metal content open. Radius, helium and abundances were not measured; higher gravity may cause part of the sodium signal. The other 157 faint stars are unexplained. DESI observed one of the 39 and puts it 0.24 magnitudes beyond the edge, which does not confirm the group. A cover that changes the colour would be missed.
