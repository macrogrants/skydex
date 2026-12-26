---
id: yaqui-stream-velocity
name: 'Yaqui stellar stream: its line-of-sight velocity, about −197 km/s, from public spectra'
short_description: The recently published Yaqui star stream moves toward us at about 197 km/s, by three separate sets of spectra
claim: 'The stellar stream Yaqui (Ferguson & Shipp 2026) has a line-of-sight velocity of -197 ± 2 km/s at its middle (RA 228.7, Dec +8.3), changing by -3.9 ± 0.3 km/s per degree along the stream. Three sets of stars with no star in common (Gaia DR4, DESI DR1, SDSS with LAMOST) each show this velocity when searched on their own over all velocities. The velocity spread is below about 10 km/s.'
claim_type: 'measurement: velocity and orbit of a published stellar stream (no prior velocity found as of 2026-12-26)'
kind: stellar-stream
hunt: new-stellar-streams
uat:
- Stellar streams
- Stellar kinematics
- Milky Way stellar halo
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/yaqui-stream-velocity/figure.webp
  figure_caption: 'Top: velocities of all stars with the published motion of Yaqui, within 2 degrees of its track (stars measured to be metal-rich are left out); black: orbit fitted to the stars; dashed: our model of the undisturbed tail of the cluster NGC 5466. Second: the same selection off the track. Bottom left: colour and brightness of the stars on the line, against two old clusters. Bottom right: star counts that use no velocities.'
coords:
  ra_deg: 228.748
  dec_deg: 8.336
  epoch_mjd: null
identifiers:
- Yaqui stellar stream
summary_rows:
- label: Velocity at the middle
  value: -197 ± 2 km/s
  dim: heliocentric, on the Gaia scale
- label: Change along the stream
  value: -3.9 ± 0.3 km/s per degree
- label: Stars
  value: 29 to 44 on the line
  dim: strict and loose selection, of 40 and 161 with a velocity
- label: Velocity spread
  value: below about 10 km/s
  dim: best value 4 to 6; zero not firmly excluded
- label: Orbit
  value: from 11 out to 36 or 44 kpc, nearly over the poles (98°)
  dim: 'two Galaxy models; outer ends uncertain: 31 to 41 and 37 to 51 kpc'
reproduce:
  command: 'cd findings/code/yaqui-stream-velocity/ && uv run --with numpy python fit_velocity.py'
  files:
  - path: findings/code/yaqui-stream-velocity/README.md
    label: What each file is
  - path: findings/code/yaqui-stream-velocity/stars.csv
    label: All 161 stars with the motion, on the track, with velocity and membership
  - path: findings/code/yaqui-stream-velocity/off_track.csv
    label: The same selection off the track
  - path: findings/code/yaqui-stream-velocity/counts.csv
    label: Star counts without velocities
  - path: findings/code/yaqui-stream-velocity/fit_velocity.py
    label: Fits the velocity line
  - path: findings/code/yaqui-stream-velocity/select_stars.py
    label: How the stars were chosen (needs the raw data)
  repo: null
  data_inputs: Public survey tables, listed under data. The full tables are not attached.
credit:
  observed_by: ESA Gaia (DPAC); DESI; SDSS; LAMOST
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: 'Haden Wasserbaech, working with Claude AI agents. The stream itself was found by Ferguson & Shipp (2026, arXiv:2612.11672).'
data:
  survey: Gaia DR4; DESI DR1; SDSS; LAMOST
  release: Gaia DR4 source and RR Lyrae tables; DESI DR1 Milky Way Survey stellar catalogue; SDSS DR17 stellar parameters (sppParams); LAMOST DR10 v2.0
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). DESI DR1: DESI Collaboration 2025, Koposov et al. 2025, arXiv:2505.14787 (CC BY 4.0). SDSS (www.sdss.org). LAMOST: Guoshoujing Telescope, National Astronomical Observatories, Chinese Academy of Sciences. Stream track, motion and distance: Ferguson & Shipp 2026 (Zenodo 25063149). Orbits: galpy (Bovy 2015) with the potentials of McMillan 2017 and Bovy 2015. Model of the NGC 5466 tail: gala (Price-Whelan 2017), cluster data of Baumgardt & Vasiliev 2021. Older stream tracks: galstreams (Mateu 2023). Dust: Schlegel et al. 1998, as given in the DESI catalogue.'
known_check:
  date: '2026-12-26'
  sources:
  - The discovery paper (both arXiv versions) and its Zenodo tables
  - 'arXiv (name search, and every astro-ph.GA title of 21 to 25 December), ADS full text and citations, Zenodo, GitHub, Skydex entries and pull requests'
  - galstreams (217 stream tracks) and Galactic clusters and satellites, for a known object with the same velocity
  - SIMBAD was offline
  result: 'No velocity of Yaqui found. The discovery paper gives none and calls for velocities; it used DESI, Gaia and SDSS velocities to check some of its candidates, but reports none for Yaqui. Of the 217 tracks, those with a measured motion that pass within 3 degrees all move differently by more than 3 mas/yr (the closest is the tail of Palomar 5). Two streams found in 2009 cross Yaqui: Cocytos at 45 degrees, since measured to move quite differently (1.1 and 0.0 mas/yr, +55 km/s at RA 195; Aganze et al. 2025), and Acheron at 68 degrees, for which we found no measured motion. The proposed stream Serpens-24 (Skydex) moves differently by about 6 mas/yr. Of about 210 clusters and satellites, the one with the most similar orbit is NGC 5466, the association the discovery paper proposes: its orbital plane is 17 degrees away (12 to 13 for its published tails), but our model of its undisturbed tail differs from Yaqui by about 200 km/s.'
reported_to: not yet
---

## Plain-language summary
Yaqui is a river of old stars, probably the remains of a small galaxy or star cluster pulled apart by the Milky Way. Ferguson and Shipp published it in December 2026 as a strong stream candidate, found from the colours of its stars and their motion across the sky, and wrote that line-of-sight speeds are needed to confirm it. Public spectra supply them: Yaqui comes toward us at about 197 km/s.

## Methods
We took the stars with the published motion within 2.5 degrees of the track, up to about 4 degrees beyond its ends, whose parallax does not place them nearby and that have a velocity in Gaia, DESI, SDSS or LAMOST, whatever its value: 161 stars. Stars in common put each survey on Gaia's scale. A second analysis with stricter cuts was made without sight of the first; a third started again from the survey files.

## Results
Each set was searched alone, over ±400 km/s in steps of 5 and a range of slopes along the track. Gaia gives -190 km/s, DESI stars without a Gaia velocity -195, and SDSS and LAMOST stars in neither of those -190. Velocities drawn from stars off the track reach the Gaia or the DESI signal in fewer than 1 of 100 trials, and that of SDSS and LAMOST in 0 to 4 of 100, depending on the comparison stars. The change along the stream comes mostly from DESI; the SDSS and LAMOST set alone does not fix it. All stars together give -197 ± 2 km/s; the second analysis gives -195.5 ± 1.4 and the third -198 ± 2.

Of the 44 likely members, 9 lie beyond the published ends; a fit inside the ends alone gives the same line. Inside the ends, within 2 degrees of the track and leaving out stars measured above [Fe/H] = -1.2, 32 of 62 stars lie within 20 km/s of the line; off the track 4 of 127, from 3.5 times the area.

Colour was not used, yet 38 of the 44 fall on the sequence of old, metal-poor clusters at the orbit's distance, against 25 of 52 stars with the same motion, other velocities and no measured high metallicity. Three RR Lyrae stars on the track have the right motion and distance, about 15 kpc. The median [Fe/H] is about -2.3.

## Ruled out
| Idea | Result |
|---|---|
| Ordinary halo stars | The same selection off the track shows no such line |
| One survey's error | Three separate sets agree within 10 km/s |
| Undisturbed tail of NGC 5466 | Our model of it passes about 10° away and differs by about 200 km/s |
| A known stream | None with a measured motion matches in place and motion |

## Limits
- NGC 5466 still has the most similar orbit of the clusters and satellites compared (planes 17 degrees apart). The discovery paper suggests that Yaqui may be debris pushed off its tail; we did not model that.
- The spread is weakly measured: only 18 of the 44 likely members have velocity errors below 5 km/s.
- The velocity changes by about 63 km/s along the stream, so a search for one constant velocity shows it more weakly in each survey alone.
- The Gaia set is small: 12 stars, 7 on the line. The SDSS and LAMOST set (16 stars) is the weakest: its likely members scatter by about 20 km/s around the line, and a plain count of stars near any line is often matched by chance.
- The orbit rests on the distance and the Galaxy model.
- Star counts hint that Yaqui goes on west of its published end; we do not claim it.
