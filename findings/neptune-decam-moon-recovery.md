---
id: neptune-decam-moon-recovery
name: Neptune irregular moons in public DECam stares
batch_count: null
short_description: "Six known Neptune moons recovered blind from one public DECam night of another team's survey; no new moon to VR 26.0"
claim: "A shift-and-stack search of 167 public DECam exposures of 2025-10-11 around Neptune recovers the known moons Nereid, Halimede, Neso, Psamathe, Laomedeia and Sao without using their positions, sees S/2002 N5 below threshold, and finds no unknown object moving with the planet down to VR about 26.0 (50% efficiency) in the 18 CCDs nearest the planet and 25.4 over all 61. The frames are another team's dedicated survey for Neptune's moons (NOIRLab proposal 2025B-213846, PI Pandey; DECam on the Blanco 4 m telescope at Cerro Tololo), public since 2026-10-06; that team's own deeper, multi-night analysis is expected to supersede this single-night result. No public image sequence found in the archives reaches fainter than the published search limits for any giant planet."
claim_type: null-result
kind: natural-satellite-search
moving: true

discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"

viewer: figure

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 34
  survey: auto
  blink_surveys: []
  scale_label: "each panel 34 arcsec across, detector orientation (east up, north left)"
  figure: "findings/assets/neptune-decam-moon-recovery/neptune_moons_stack.webp"
  figure_caption: "Signal-to-noise maps of 167 x 120 s DECam VR exposures (2025-10-11) stacked at Neptune's rate, at the positions of seven known irregular moons. Six are visible (S/2002 N5 below the search threshold); S/2021 N1 (r 26.9) is not."

coords:
  ra_deg: 0.44289
  dec_deg: -1.30541
  epoch_mjd: 60960.14472

identifiers:
  - "Neptune II Nereid, IX Halimede, X Psamathe, XI Sao, XII Laomedeia, XIII Neso, S/2002 N5, S/2021 N1"
  - "NOIRLab proposal 2025B-213846, DECam VR, calendar night 2025-10-11"

summary_rows:
  - label: observers
    value: "NOIRLab proposal 2025B-213846, PI Pandey (object name 'NepMoons'): DECam on the Blanco 4 m, Cerro Tololo, NSF NOIRLab"
    dim: "another team's moon survey; their own deeper multi-night analysis is expected to supersede this entry"
  - label: known moons recovered blind
    value: "6 above the inner-field threshold: Nereid, Halimede, Neso, Psamathe, Laomedeia, Sao"
    dim: "0.3 to 0.7 arcsec from JPL Horizons (Nereid, saturated and masked, 2.3); faintest VR 25.8"
  - label: below threshold
    value: "S/2002 N5 at S/N 10.3 (VR 26.1); S/2021 N1 not seen"
    dim: "threshold S/N 11.25 in the inner 18 CCDs, 18.75 over all 61, set by the reversed-motion control"
  - label: depth
    value: "50% of injected moving sources recovered at VR 26.0 (inner 18 CCDs), 25.4 (all 61)"
    dim: "2655 and 9105 injections; 26.0 is about 21 km on the scale of Sheppard et al., 36 km for albedo 0.04"
  - label: unknown objects moving with Neptune
    value: "none outside the planet's glare"
    dim: "by-products only: 3 known trans-Neptunian objects and 2 single-night slow movers not at any catalogued position; none moves with Neptune; no discovery is claimed"
  - label: area searched
    value: "61 CCDs, 2.6 square degrees, 5 arcmin to 1.1 deg from Neptune; the inner 18 CCDs cover 0.76"
    dim: "Hill radius 1.52 deg; one night only"
  - label: archive census
    value: "no public sequence beats the published limits"
    dim: "Jupiter 55, Saturn 121, Uranus 15, Neptune 51 sequences ranked by a depth model"

viewer_data: {}

reproduce:
  command: null
  files:
    - path: findings/code/neptune-decam-moon-recovery/known_moons_inner18.csv
      label: Blind recovery of the known moons, inner 18 CCDs (threshold 11.25)
    - path: findings/code/neptune-decam-moon-recovery/known_moons_all61.csv
      label: The same with the threshold of all 61 CCDs (18.75)
    - path: findings/code/neptune-decam-moon-recovery/injection_efficiency_inner18.csv
      label: Recovery of injected moving sources by magnitude, inner 18 CCDs
    - path: findings/code/neptune-decam-moon-recovery/injection_efficiency_all61.csv
      label: The same for all 61 CCDs
    - path: findings/code/neptune-decam-moon-recovery/tables_bundle.txt
      label: Collector output, survivors, half-night displacement check, JPL matches, literature notes, Roman pointing check (one file, sections marked ###)
    - path: findings/code/neptune-decam-moon-recovery/slow_movers_known_object_check.txt
      label: The two unmatched slow movers against JPL small-body identification and Horizons uncertainties, with control
    - path: findings/code/neptune-decam-moon-recovery/acknowledgement_noirlab.txt
      label: Acknowledgement text required by NSF NOIRLab for these data, copied verbatim, with its sources
    - path: findings/code/neptune-decam-moon-recovery/archive_ranking.txt
      label: Public sequences around the four giant planets ranked by modelled depth
    - path: findings/code/neptune-decam-moon-recovery/rules_moons.txt
      label: Rules declared before the reduction, with dated amendments
    - path: findings/code/neptune-decam-moon-recovery/code/B4_stack.py
      label: Per-CCD reduction, shift-and-stack, controls, injections
    - path: findings/code/neptune-decam-moon-recovery/code/B5_collect.py
      label: Threshold, known moons, efficiency
    - path: findings/code/neptune-decam-moon-recovery/code/B8_halves.py
      label: Half-night co-motion check
    - path: findings/code/neptune-decam-moon-recovery/code/B10_slow_known.py
      label: Known-object check of the two slow movers
  repo: null
  data_inputs: "NOIRLab Astro Data Archive, DECam pipeline-calibrated images (instcal), proposal 2025B-213846, filter VR, calendar night 2025-10-11, 167 exposures of 120 s (53 GB; archive release date 2026-10-06, fetched without an account on 2026-12-11); JPL Horizons and JPL small-body identification for known objects"

credit:
  observed_by: "The observers of NOIRLab proposal 2025B-213846 (PI Pandey; object name 'NepMoons'), a dedicated survey for moons of Neptune with the Dark Energy Camera (DECam) on the NSF Victor M. Blanco 4 m telescope at Cerro Tololo Inter-American Observatory, NSF NOIRLab. They designed and took these exposures; this entry only re-reduces one of their nights after its public release. Images calibrated by the DECam Community Pipeline (Valdes et al. 2014) and distributed by the Astro Data Archive at NSF NOIRLab. Based on observations at NSF Cerro Tololo Inter-American Observatory, a program of NOIRLab (NOIRLab Prop. ID 2025B-213846; PI: Pandey), which is managed by the Association of Universities for Research in Astronomy (AURA) under a cooperative agreement with the U.S. National Science Foundation. The full required acknowledgement is in the section 'Credit and acknowledgement' below."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"

data:
  survey: "DECam, NOIRLab proposal 2025B-213846 (PI Pandey)"
  release: "NOIRLab Astro Data Archive, pipeline-calibrated (instcal) images of calendar night 2025-10-11; archive release date 2026-10-06; read 2026-12-11"
  usage_rules: "Public, no proprietary restriction: the archive's release_date field is 2026-10-06 for all 167 exposures of the night (the archive's help page gives the proprietary period as usually 18 months; the field for this programme is about 12 months after each night), and the files were retrieved on 2026-12-11 through the archive's public interface without an account. NOIRLab asks publications to carry the acknowledgement reproduced below and to name the proposal and its PI."

known_check:
  date: "2026-12-12"
  sources:
    - "JPL Horizons positions of Neptune's 8 moons in the field (topocentric, Cerro Tololo)"
    - "JPL small-body identification for the field and time (714 known bodies within 1.25 deg, 64 of them distant): three survivors are 2021 RX237, 2025 TW77 and 2021 TK192 at 0.2 to 0.3 arcsec (the control)"
    - "The two unmatched slow movers: a dedicated JPL small-body identification at each position (two-pass, 0.05 deg half-width) returns no body nearer than 196 arcsec (a main-belt asteroid) and none at all; the same query at the control position returns 2021 RX237 at 0 arcsec. JPL Horizons 3-sigma uncertainties of the 14 known distant bodies within 0.5 deg: one source lies inside the uncertainty of 2020 UJ74 (2.0 sigma); for the other, 2021 RD270 (32-day arc, no uncertainty given) and 2019 QB135 cannot be excluded"
    - "Skydex index of 2026-12-12: no entry within 120 arcsec of the unmatched positions; no natural-satellite search entry. The nearest entry is 2025-ok742-detached-tno-precovery (another author, the trans-Neptunian object 2025 OK742 in DECam frames of 2017 to 2022): JPL places that object in this field (V 23.5, 0.8 and 1.1 deg from the two slow movers, moving 1.7 arcsec/h relative to Neptune); it is neither of them and is not among the survivors"
    - "Minor Planet Center MPChecker and isolated-tracklet file: not checked"
  result: "All moons found are known. No unknown object moving with Neptune. The two slow movers are not at the nominal place of any known body; at least one may be a known short-arc trans-Neptunian object away from its predicted place."

reported_to: "not yet"
---

## Credit and acknowledgement
The exposures were designed and taken by the observers of NOIRLab proposal 2025B-213846 (PI Pandey, object name 'NepMoons') for their own search for moons of Neptune. The programme has three Neptune nights in the archive (2025-10-11 and 2025-10-13 in VR, 2025-10-25 in g, r, i). This entry re-reduces the first night only, by a simple method, after the archive's release date. It is a check that the public frames and this pipeline recover the known moons, and a statement of what one night shows. It is not a substitute for the team's own analysis, which can combine nights, go about a magnitude deeper and follow objects up; that analysis is expected to supersede everything here.

The frames are public with no proprietary restriction. This was established from the archive's `release_date` field (2026-10-06 for all 167 exposures of the night, earlier than the date of download, 2026-12-11) and by the fact that the archive served the files without an account.

Acknowledgement required by NSF NOIRLab for DECam data from the Astro Data Archive (copied from the NOIRLab scientific-acknowledgments page, section 7.1.3, on 2026-12-12; the proposal and PI inserted in the last sentence as the page asks; the archive headers give the PI's family name only):

> This research draws upon DECam data as distributed by the Astro Data Archive at NSF NOIRLab. NOIRLab is managed by the Association of Universities for Research in Astronomy (AURA) under a cooperative agreement with the U.S. National Science Foundation.
>
> This project used data obtained with the Dark Energy Camera (DECam), which was constructed by the Dark Energy Survey (DES) collaboration. Funding for the DES Projects has been provided by the US Department of Energy, the US National Science Foundation, the Ministry of Science and Education of Spain, the Science and Technology Facilities Council of the United Kingdom, the Higher Education Funding Council for England, the National Center for Supercomputing Applications at the University of Illinois at Urbana-Champaign, the Kavli Institute for Cosmological Physics at the University of Chicago, Center for Cosmology and Astro-Particle Physics at the Ohio State University, the Mitchell Institute for Fundamental Physics and Astronomy at Texas A&M University, Financiadora de Estudos e Projetos, Fundação Carlos Chagas Filho de Amparo à Pesquisa do Estado do Rio de Janeiro, Conselho Nacional de Desenvolvimento Científico e Tecnológico and the Ministério da Ciência, Tecnologia e Inovação, the Deutsche Forschungsgemeinschaft and the Collaborating Institutions in the Dark Energy Survey.
>
> The Collaborating Institutions are Argonne National Laboratory, the University of California at Santa Cruz, the University of Cambridge, Centro de Investigaciones Enérgeticas, Medioambientales y Tecnológicas–Madrid, the University of Chicago, University College London, the DES-Brazil Consortium, the University of Edinburgh, the Eidgenössische Technische Hochschule (ETH) Zürich, Fermi National Accelerator Laboratory, the University of Illinois at Urbana-Champaign, the Institut de Ciències de l’Espai (IEEC/CSIC), the Institut de Física d’Altes Energies, Lawrence Berkeley National Laboratory, the Ludwig-Maximilians Universität München and the associated Excellence Cluster Universe, the University of Michigan, NSF NOIRLab, the University of Nottingham, the Ohio State University, the OzDES Membership Consortium, the University of Pennsylvania, the University of Portsmouth, SLAC National Accelerator Laboratory, Stanford University, the University of Sussex, and Texas A&M University.
>
> Based on observations at NSF Cerro Tololo Inter-American Observatory, a program of NOIRLab (NOIRLab Prop. ID 2025B-213846; PI: Pandey), which is managed by the Association of Universities for Research in Astronomy (AURA) under a cooperative agreement with the U.S. National Science Foundation.
>
> Raw imaging data were processed with the DECam Community Pipeline (Valdes 2014).

The same text, with the archive's own one-line acknowledgement and the sources, is attached as `acknowledgement_noirlab.txt`.

## Evidence
- **Positive control.** The search uses only Neptune's own track. Peaks were matched to JPL Horizons positions afterwards: Halimede (S/N 36), Neso (19), Psamathe (17), Laomedeia (16) and Sao (14) lie 0.3 to 0.7 arcsec from their predicted places. Nereid is 2.3 arcsec off because its core is saturated and masked. S/2002 N5 is there at S/N 10.3, 1.1 arcsec from its predicted place, but below the threshold and seen in the first half-night only. S/2021 N1 (r 26.9) is not seen.
- **Control for false alarms.** The same frames were stacked along Neptune's motion reversed, where nothing real can add up. The threshold is the level at which that control keeps at most one peak: S/N 11.25 for the 18 CCDs nearest the planet (the set fixed first) and 18.75 for all 61. It is this high because residuals around masked bright stars and the planet's scattered light leave structure that adds up along any direction; a few outer CCDs set the higher value.
- **Injected sources.** Synthetic point sources moving with Neptune (plus up to 0.16 arcsec/h) were added to the difference frames and searched for in the same way. Inner 18 CCDs: 2655 sources, 97% recovered brighter than VR 25.0, 91% at 25.75, 51% at 26.0, 6% at 26.25. All 61 CCDs with the higher threshold: 9105 sources, 84% at 25.25, 24% at 25.5.
- **Unknown survivors.** Inner 18 CCDs: 35 peaks pass. Six are the moons; 25 are scattered light within 5 arcmin of Neptune or on its bleed column; one is the known trans-Neptunian object 2021 RX237 (0.3 arcsec from its JPL position); two sit on mask edges; one (S/N 11.7, 28 arcmin north of Neptune) is a clean point source that matches no known body. All 61 CCDs at the higher threshold: 15 peaks pass. Three are moons, four are glare, two are the known objects 2025 TW77 and 2021 TK192, five are artefacts next to a masked bright star or on a detector band, and one (S/N 20.3) is a clean source that matches no known body.
- **Half-night check.** For every survivor the position was measured separately in the two halves of the night. The known moons move less than 0.11 arcsec/h relative to Neptune. The three known trans-Neptunian objects move 0.65 to 0.81 arcsec/h by this measure (1.0 to 1.1 expected; the measure underestimates by about a third). The two unmatched clean sources move 0.53 and 0.88 arcsec/h in the same direction as those objects: bodies passing behind the field, not moons. One peak in the artefact clump next to the bright star passes this check formally (0.18 arcsec/h); the reversed-motion control has peaks as strong within 16 arcsec of it, and it is rejected.

## Measured
- Data: 167 exposures of 120 s in VR, 2025-10-11 23:55 to 2025-10-12 06:53 UT, median seeing 1.46 arcsec, field centre 0.15 deg from Neptune.
- Recovered moons (VR on the pipeline zero-point, peak of the stack): Halimede 24.81, Neso 25.27, Psamathe 25.55, Laomedeia 25.67, Sao 25.80, S/2002 N5 26.11 (below threshold).
- Neptune at the reference time (MJD 60960.14472, Cerro Tololo): RA 0.44289, Dec -1.30541, 28.94 au from Earth, moving -3.64, -1.52 arcsec/h.

## Inferred
- VR 26.0 at Neptune corresponds to a diameter of about 21 km on the scale of Sheppard et al. 2024 (14 km for r 26.9) and about 36 km for an albedo of 0.04; VR 25.4 to 28 km and 48 km. VR is treated as equal to r; no colour term was applied.
- The published limit for Neptune is r about 27.0 over the inner 0.75 deg. This search is 1.0 to 1.6 magnitudes shallower, so finding nothing new is expected.

## Confidence
High for the recoveries (six moons at their predicted places, found without using the predictions). The depth is measured by injection but holds only outside the excluded areas and for sources fainter than about VR 23.3 (brighter ones are masked on purpose as single-frame detections).

## Left out
- The pilot was first limited to the 18 CCDs nearest Neptune for lack of time and then extended to all 61; both results are given. A variant made after seeing the results (keeping only places observed for at least 90% of the night) lowered the threshold to 12.75 but lost a third of the area and two moons; it is in the tables and not used.
- A circle of 5 arcmin around Neptune and the planet's bleed column on CCD N4 (out to 7.3 arcmin) are excluded: survivors there (S/N up to 24) are scattered light that moves with the planet.
- Strips of 10.5 arcsec along every CCD edge are excluded (5.8% of the area): the reversed-motion control showed thousands of false peaks there.
- The second night of the same programme (2025-10-13, 159 exposures, public) was not downloaded.
- Jupiter, Saturn and Uranus were not reduced. The ranking found no public sequence nominally deeper than the published limits except one CFHT Saturn night of the discovery team's own programme (26.32 against 26.3, inside the error of the depth model) and Jupiter sequences already searched in the literature.

## By-products: two slow movers that are not moons
Listed for completeness only. No discovery is claimed for either.

| CCD | RA (deg) | Dec (deg) | S/N | peak VR | rate relative to Neptune (arcsec/h) | implied sky rate (arcsec/h) |
| --- | --- | --- | --- | --- | --- | --- |
| N17 | 0.85238 | -1.63347 | 20.3 | 25.39 | +0.80 E, +0.36 N (0.88) | -2.85 E, -1.16 N |
| S16 | 0.54108 | -0.84600 | 11.7 | 25.85 | +0.50 E, +0.20 N (0.53) | -3.15 E, -1.32 N |

Positions are J2000 at MJD 60960.14472 (2025-10-12 03:28 UT), as seen from Cerro Tololo, from the stack at Neptune's rate. The rates come from the displacement between the two halves of the night; for the three known objects this measure returned 0.75 of the true relative rate, so the true rates are probably a third larger. The magnitudes are peak values of trailed images and are too faint by an unknown amount.

- **Not moving with Neptune.** A moon stays within about 0.1 arcsec/h of the planet (the known moons measure 0.05 to 0.11). These two move 0.5 to 0.9 arcsec/h relative to it, in the same direction and at the same speed as the known trans-Neptunian objects in the field. They are most simply trans-Neptunian objects passing behind the field.
- **Known-object check, with a control.** A JPL small-body identification at each position (two-pass, 0.05 deg half-width, Cerro Tololo, the reference time) returns one main-belt asteroid 196 arcsec from the N17 source and nothing near the S16 source. The same query at the position of 2021 RX237, which the search had found, returns that object at 0 arcsec. So neither source is at the nominal place of a catalogued body.
- **They may still be catalogued objects.** The field holds 64 known distant bodies, most of them observed only in 2019 to 2022. JPL Horizons gives a 3-sigma position uncertainty of 1728 by 1216 arcsec for 2020 UJ74 (V 24.9, 8 observations in 2020 and 2021); the N17 source is 888 arcsec from its predicted place (2.0 sigma) and its rate is similar. The N17 source may therefore be 2020 UJ74. For the S16 source no body with a quoted uncertainty reaches it, but 2021 RD270 (V 25.7, six observations over 32 days, 1786 arcsec away, similar rate) and 2019 QB135 (V 26.5, 992 arcsec away) have no uncertainty in Horizons and cannot be excluded.
- **Single night.** Each is one detection in one night's stack. Neither has been looked for in the second night (2025-10-13). Skydex index of 2026-12-12: no entry within 120 arcsec of either position. The Minor Planet Center's MPChecker and isolated-tracklet file were not queried.

## Open questions
- Whether the two slow movers are real, and whether they are 2020 UJ74, 2021 RD270 or uncatalogued objects. The second public night would answer both.
- Whether the observing team has unannounced detections from these data is not known.

## Reproduce
Scripts under findings/code/neptune-decam-moon-recovery/code/, run in the order B1, B2, B3, B4a, B4 (per CCD), B5, B6, B8, B7. B10 is the known-object check of the two slow movers. The raw frames (53 GB) come from the NOIRLab archive and are not attached. The steps were run one by one; rules and every change to them are in rules_moons.txt.

## Corrections
None.
