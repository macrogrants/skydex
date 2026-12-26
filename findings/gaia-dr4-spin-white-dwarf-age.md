---
id: gaia-dr4-spin-white-dwarf-age
name: 'Stars beside older white dwarfs turn slower: a known trend confirmed with 487 stars in Gaia DR4 orbits'
short_description: The longer ago the white dwarf beside a star formed, the slower the star tends to turn, confirmed with 487 stars
claim: 'For 487 stars of up to about 1.05 Suns that share a Gaia DR4 orbit with a companion bright in the far ultraviolet, very probably a white dwarf, the rotation period from TESS rises with the cooling age of the white dwarf, at fixed star colour. Two separate analyses of the same public data give rank correlations of +0.64 (266 stars) and +0.58 (571 stars, 258 of them shared, 92 of them heavier than 1.05 Suns). This confirms, with more stars, what Leiner et al. (2018) found in 12 systems (two of them are in our tables too) and Perez et al. (2026) and Saxena (2026) found against far-ultraviolet colour or brightness; the ages here are that brightness passed through a cooling model.'
claim_type: confirmation of a known trend with a larger sample
kind: rotation of stars beside hot white dwarfs
uat:
- Stellar rotation
- White dwarf stars
- Astrometric binary stars
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-24'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/gaia-dr4-spin-white-dwarf-age/figure.webp
  figure_caption: 'Rotation period against the age of the white dwarf, for three ranges of star mass (487 stars). Each dot is one star; values of the first analysis are used where both have the star. Open circles: 16 stars that are listed as double by other catalogues or have a separate white-dwarf-like star within 3 arcsec. Black: medians in five steps of age. Grey: the braking law of Matt et al. (2015) with corrected constants, between two choices of the point where magnetic activity stops growing with spin; its starting period is fitted to the dots, not predicted. Not shown: 92 stars above 1.05 Suns (no clear trend). Three stars lie beyond the left edge.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
summary_rows:
- label: Period against white dwarf age, colour removed
  value: +0.64 and +0.58
  dim: rank correlation, 266 and 571 stars, two analyses of the same data
- label: Only the 313 stars that the first analysis lacks
  value: +0.43 to +0.48
  dim: line or curve used to remove colour
- label: Without the stars that may have a third star
  value: +0.66 and +0.64
  dim: 258 and 545 stars; test added afterwards
- label: The same with ages shuffled
  value: +0.08 and +0.09 on average
  dim: highest of 20,000 shuffles 0.34 and 0.27
- label: Growth of the period
  value: age to the power 0.4 to 0.9, not pinned down
  dim: 0.38 and 0.43 with all stars; 0.57 and 0.52 over 10 million years; 0.86 and 0.65 over 60
reproduce:
  command: 'cd findings/code/gaia-dr4-spin-white-dwarf-age/ && uv run --with numpy python check.py'
  files:
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/README.md
    label: What each file is, how the stars were chosen, third stars, what to watch out for
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/check.py
    label: Works out the quoted numbers from the tables (under a minute)
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/sample_1.csv
    label: 'First analysis, 266 stars: rotation period, companion mass and cooling age for each'
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/sample_2.csv
    label: 'Second analysis, 571 stars, same columns'
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/other_masses.csv
    label: 225 stars left out because the companion is outside the mass range (41 and 184), with third-star flags
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/fast_rotators.csv
    label: 149 ordinary fast-turning stars, the check on active stars
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/far_stars.csv
    label: 217 more distant stars with Gaia and ZTF periods
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/ztf_check.csv
    label: ZTF against TESS periods for 100 stars
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/braking.py
    label: The braking law, with a test on the Sun
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/weigh.py
    label: Weighs and dates the white dwarfs of the first analysis again (needs the Montreal tables)
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/make_figure.py
    label: Draws the figure
  - path: findings/code/gaia-dr4-spin-white-dwarf-age/numbers.json
    label: Output of check.py
  repo: null
  data_inputs: Gaia DR4 orbits and photometry; GALEX far-ultraviolet magnitudes; TESS rotation periods (TARS); Montreal white dwarf models; ZTF light curves.
credit:
  observed_by: ESA Gaia (DPAC); GALEX; TESS; ZTF
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The trend was known: Leiner et al. (2018) compared rotation with white dwarf cooling age in 12 systems; Saxena (2026) measured it against far-ultraviolet brightness in Gaia DR4 orbits, without a confirmed white dwarf; Perez et al. (2026, meeting abstract) report it as a preliminary result against far-ultraviolet colour. The rotation periods are those of Boyle, Bouma and Mann (2026).'
data:
  survey: Gaia DR4; GALEX; TESS; ZTF
  release: Gaia DR4 two-body orbits, photometry and rotation periods; GAMS catalogue (label dr4-dev); GALEX GR6/7 catalogue; TARS table 2 (Zenodo 19917941); ZTF light curves through the SNAD mirror; Montreal cooling models; Gaia DR4 eclipsing binaries; Gaia DR4 sources through GAVO; VSX (VizieR copy of 2026-10-18)
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). GAMS: Shahaf et al. 2026, arXiv:2612.15890; this research has made use of the gams-triage catalog service (https://gams-triage.org). GALEX: Martin et al. 2005; NASA, via MAST at STScI. TESS: NASA; periods from Boyle et al. 2026, ApJS 284, 75 (CC BY 4.0). VSX: Watson et al. 2006, AAVSO, through VizieR (CDS, Harvard mirror). Gaia copy at GAVO, Heidelberg. ZTF: Bellm et al. 2019, Masci et al. 2019; Samuel Oschin 48-inch Telescope, Palomar Observatory, supported by the U.S. National Science Foundation. White dwarf models: P. Bergeron and co-workers, Bédard et al. 2020. Star masses in the second analysis: Pecaut & Mamajek 2013. Dust: map of Schlegel et al. 1998 with the scale of Schlafly & Finkbeiner 2011 in the first analysis, the extinctions of the TARS table in the second.'
known_check:
  date: '2026-12-26'
  sources:
  - Skydex, 2,627 entries by Gaia number and topic, and pull requests on GitHub by topic up to number 3962 (2026-12-26)
  - ADS, arXiv and Zenodo by topic (2026-12-26); our own index of Zenodo tables of 1 to 22 December 2026 by Gaia number
  - GitHub code search (2026-12-26, no result)
  - VSX through VizieR, all 579 stars within 5 arcsec (copy of 2026-10-18)
  result: 'The trend is known. Leiner et al. (2018, ApJL 869, L29) compared rotation with white dwarf cooling age for 12 systems, from about 5 to over 1,000 million years, and saw normal spin-down; two of the 12 are also in our tables (BD+08 102, Gaia DR4 2750199780197751936, and V1092 Tau, Gaia DR4 166865496701799168), and they are the only two of our stars in the list of 98 known Sirius-like systems by Holberg et al. (2013, MNRAS 435, 2077). Garbutt et al. (2024, MNRAS 529, 4840) confirm the white dwarf of a third star, TYC 6434-457-1 (Gaia DR4 5125311918882183680), with a Hubble ultraviolet spectrum. Jeffries and Stevens (1996, MNRAS 279, 180) proposed that wind from the dying star spins up its neighbour. Sun et al. (2024, ApJ 971, 80) modelled it. Nine et al. (2023, arXiv:2301.02303) and Leiner et al. (2025, ApJL 979, L1) set rotation against white dwarf cooling ages from Hubble for stars in the cluster M67. Perez et al. (2026, AAS meeting abstract 2026AAS...24731405P) measured 127 TESS periods among 250 candidate systems; their preliminary analysis has fast rotators mostly beside hotter white dwarfs, judged by FUV-V colour. Saxena (2026, Zenodo 25122725) gives period against far-ultraviolet brightness in Gaia DR4 orbits, rank correlation 0.64 for 185 Sun-like stars and 0.58 for 69 K dwarfs, partly from the same TESS periods, and says that no white dwarf is confirmed; at least 58 of our 579 stars are in the data files published with it (Zenodo 25177961). His Skydex entry gaia-dr4-fuv-bright-binaries-fast-rotation (26 December 2026) shows the 0.64 relation, and that such binaries have a ZTF rotation period about ten times as often as matched ones. It names one of our stars, Gaia DR4 4696744139168947072 (UCAC4 123-002381), as a candidate barium dwarf. Pieck (2026, Zenodo 25541131) lists hot white dwarf candidates in Gaia DR4 orbits; at least 7 of our stars are among them. Garbutt et al. (2026, MNRAS 552, g1766) give white dwarf masses and temperatures for 2,597 candidate pairs of this kind from Gaia DR3 and GALEX, without rotation periods. Roulston et al. (2026, arXiv:2612.32503) follow three dwarf carbon stars. VSX lists 215 of the 579 as variable, most of them as rotating stars. We found no earlier table that gives rotation period, companion mass and cooling age for a sample of this size. The Skydex entry orthogon-ch29-gaia-east-dark-remnants describes one candidate of this kind, which is not in our tables. Not checked: SIMBAD, which was offline on 2026-12-26, and the archives of ultraviolet spectra.'
reported_to: not yet
---

## Plain-language summary
A star like the Sun ends as a white dwarf, which cools at a known rate and so works as a clock. A star beside it can catch some of the gas it sheds and be spun up. In 487 probable pairs of this kind, the longer ago the white dwarf formed, the slower the star beside it tends to turn.

## Introduction
Jeffries and Stevens (1996) proposed that gas from the dying star spins up its neighbour. The trend is not new either: Leiner et al. (2018) saw it against cooling age in 12 systems, two of which are in our tables too. Perez et al. (2026, preliminary) and Saxena (2026, [also on Skydex](https://skydex.org/gaia-dr4-fuv-bright-binaries-fast-rotation); 0.64 for 185 Sun-like stars, 0.58 for 69 K dwarfs) saw it against far-ultraviolet colour or brightness; at least 58 of our stars are in Saxena's files. We use more stars and attach a table with rotation period, companion mass and cooling age for each.

## Methods
We took main-sequence stars in Gaia DR4 orbits longer than 30 days that are far too bright in the far ultraviolet (GALEX) for their colour. Orbit and ultraviolet light together give the mass and cooling age of a white dwarf. Rotation periods come from TESS (Boyle et al. 2026). Two AI agents analysed the same data with separate code, the second without seeing the first result.

## Results
With star colour removed, period and age have rank correlations of +0.64 (266 stars) and +0.58 (571 stars); 0 would mean no link, 1 a perfect order. The 313 stars only in the second analysis give +0.43 to +0.48.

Median period in days for stars up to 1.05 Suns, first and second analysis (number of stars):

| Star colour, BP−RP | Under 60 million years | 60 to 200 | Over 200 |
| --- | --- | --- | --- |
| 0.7–1.0 (Sun-like) | 2.4, 2.6 (18, 27) | 4.1, 4.1 (52, 80) | 5.8, 6.0 (41, 106) |
| 1.0–1.5 | 0.45, 0.45 (30, 52) | 0.6, 0.7 (36, 54) | 3.0, 6.2 (27, 58) |
| over 1.5 | 0.27, 0.27 (9, 14) | 0.33, 0.34 (35, 43) | 0.65, 0.69 (18, 45) |

**Ruled out**

| Explanation | Why |
| --- | --- |
| Chance | none of 20,000 shuffles of the ages came close |
| Distance or brightness | with both removed: +0.63 and +0.59 |
| Active stars make the trend | without the faintest companions, where they could hide: +0.57 and +0.59 |
| Unrelated ultraviolet sources | per 12,000 stars, shifted positions gave 1 match, true positions 135 |
| Known third stars make the trend | without stars listed as eclipsing or with a separate white-dwarf-like star within 3 arcsec: +0.66 and +0.64 |

## Discussion
- The ages come from far-ultraviolet brightness (rank correlation 0.99): they add a time scale, not independent evidence.
- The second analysis keeps only companions of 0.45 to 1.3 Suns, a cut fixed beforehand. The 183 stars with lighter ones show no trend; with them the correlation is +0.34. At least part of that group is triple (18 listed as eclipsing, 14 with a separate white-dwarf-like star within 3 arcsec), so orbit, period and ultraviolet light need not belong together. Without these 32 there is still no trend (+0.07, 151 stars): the reason is not established.
- Above 1.05 Suns there is no clear trend (+0.14, 92 stars). Eight of these are listed as eclipsing, with a period that is an orbit; without them it is +0.30 (p = 0.006, tested afterwards).
- No trend shows within the group under 60 million years.
- How fast the period grows is uncertain: TESS misses slow rotators, and the power of age rises from about 0.4 with all stars to above 0.6 without pairs under 60 million years (tested afterwards).
- For 217 more distant stars (465 to 729 parsecs) Gaia's own rotation periods give only +0.25. They are doubtful: where ZTF has a clear period too, the two agree within 10% for only 18 of 65.
- We used no spectra of the companions. At least three of our stars have ultraviolet spectra, taken by others, that point to a white dwarf. The published cooling ages fit ours for V1092 Tau (both 6 million years; Jeffries, Burleigh and Robb 1996) and TYC 6434-457-1 (252 against 236 to 247; Garbutt et al. 2024), but not for BD+08 102 (51 against 12 to 20; Kellett et al. 1995; Vennes et al. 1998). The first and last are Leiner's ages. The published mass for BD+08 102, at a smaller distance than Gaia's, is 0.91 Suns; ours is 0.54.
- The other companions are unchecked, and all ages assume hydrogen atmospheres. More ultraviolet spectra would test both.
