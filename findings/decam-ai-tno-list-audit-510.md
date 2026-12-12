---
id: decam-ai-tno-list-audit-510
name: Audit of 510 AI-found DECam candidates beyond Neptune
batch_count: 510
short_description: All 510 AI-found candidates beyond Neptune checked one by one; 16 confirmed, 33 supported, 67 probable
subtitle: Huang et al. (OpenRSI) Hugging Face list, Dec 3 2026 release · own orbit fits, chance null, complete MPC ITF search, Pan-STARRS1 · plus DISC1, Sinclair Smith, DTN0001
claim: 'An independent object-by-object audit of the 510 DECam trans-Neptunian candidates of Huang et al. (Hugging Face huangzs/decam-tno-candidates, 2026-12-03) finds 16 confirmed by other observers'' positions (10 with archival MPC tracklets or Pan-STARRS1 precoveries, 6 by targeted 2026 December follow-up alone), 33 supported by Subaru/CFHT/VST/Rubin positions in the claimants'' links that DECam-only orbits predict, and 67 probable (internally secure multi-season links); all 49 confirmed or supported objects were undesignated on 2026-12-10. 365 are unconfirmed (117 single-season, 248 multi-season; 17 with dynamically implausible orbits), 11 are duplicates, 2 are known (2025 MX398; 2026 XB1, credited to Cerati and the follow-up observers) and 16 have no positions. No candidate meets the false-link rules, which have little power. The same tests confirm Sinclair Smith''s 4257263f and 82347d3c and Pinho''s DISC1; DTN0001 is a likely real slow mover with an unestablished orbit.'
claim_type: audit of candidates found by others (independent confirmation of a subset)
kind: trans-neptunian-object-audit
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
viewer: figure
coords:
  ra_deg: 8.78096
  dec_deg: -15.24377
  epoch_mjd: 61384.0
identifiers:
- Huang et al. candidates C001-C1001 (Hugging Face huangzs/decam-tno-candidates, revision 8a4843a7)
- C164 = 2026 XB1 (Cerati GCT0204)
- C347 = Shapley MFTNO1
- C249 = 2025 MX398
- DISC1 (Pinho, Skydex decam-tno-disc1)
- 4257263f and 82347d3c (Sinclair Smith)
- DTN0001 (Stasiulis)
- doi:10.5281/zenodo.25129038
images:
  figure: findings/assets/decam-ai-tno-list-audit-510/figure.webp
  figure_caption: '(a) Our verdict for every candidate of the Huang et al. releases (Nov 25: 127; Dec 3: 158 firm, 352 leads). Confirmed: other observers'' positions agree with it; supported: other-telescope positions in the claimants'' link are predicted by a DECam-only orbit (both undesignated on 2026-12-10); probable: a multi-season link that passes every internal test; unconfirmed: the public archives do not settle it. No candidate meets the false-link rules, which have little power. (b) Barycentric semimajor axis and inclination from our orbit fits; open stars: DISC1 and Sinclair Smith''s two objects.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Confirmed (16)
  value: C067, C159, C166, C227, C252, C318, C321, C273, C023, C094, C101, C180, C202, C347, C753, C791
  dim: other observers' positions on exposures the links never used (complete MPC ITF search; PS1 2010-14 precoveries of C067 and C321, arcs 14.2 and 13.5 yr); C101, C159, C166, C180, C202, C227 rest on targeted 2026 December follow-up alone (R87, W05, Z10)
- label: Supported (33)
  value: 20 class A, 13 class B
  dim: 183 Subaru/CFHT/VST/Rubin positions in the claimants' links predicted by DECam-only orbits (median normalised offset 0.79); 0.03 chance alignments expected at the adopted density, 0.5 at the stress density
- label: Probable (67)
  value: every season secure and predicted by the others
  dim: no independent photons; 31 stay secure at the stress orphan density
- label: Unconfirmed (365)
  value: 117 single-season; 248 multi-season
  dim: not secured by the archival tests; not refuted; 17 dynamically implausible orbits; C209 has a DECam tracklet its orbit cannot absorb
- label: Duplicates / known / no positions
  value: 11 / 2 (2025 MX398, 2026 XB1) / 16
  dim: duplicates found by joint fits; all leads
- label: False
  value: 0 (rules have little power)
  dim: no upper limit on the false fraction is given; PS1 recovered 2 of 2 covered targets; 20 of 21 ITF tracklets at sigma <= 100 arcsec confirm their links
- label: Community objects
  value: 4257263f, 82347d3c, DISC1 real; DTN0001 likely real, orbit open
  dim: others' tracklets predicted by fits without them (0.09-0.51 arcsec); DISC1 W84 tracklet 0.08-0.31 arcsec
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Hugging Face huangzs/decam-tno-candidates (revisions 7b35c2ef, 8a4843a7); MPC ITF (2026-12-09/10), Distant.txt, NEOCP, get-obs (2026-12-10); JPL SBDB; IMCCE SkyBoT; Pan-STARRS1 DR2; NOIRLab Source Catalog DR2; DECaPS2; DECam InstCal images (DTN0001). Full method, numbers and the per-body verdict table (bodies.csv): doi:10.5281/zenodo.25129038. Code available from the author on request.'
credit:
  observed_by: 'CTIO Blanco 4-m DECam programmes (NOIRLab Astro Data Archive); Subaru HSC; CFHT MegaCam; VST; Pan-STARRS1; Rubin DP2 positions as published by Huang et al.; follow-up and archival tracklets from R87 (Observatoire de la Cote d''Azur), W05 (Tree Gate Farm Observatory), Z10 (PGC, Fregenal de la Sierra), 587 (Sormano), G37, V00, T09 and W84 (MPC ITF)'
  measured_by: 'Candidate astrometry: Zesen Huang and the OpenRSI Astronomy team; R. Pinho; E. Sinclair Smith; D. Stasiulis. Audit (orbit fits, nulls, ITF search, cross-matches, DTN0001 image re-measurement): Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)'
  found_by: 'The 510 candidates: Zesen Huang and the OpenRSI Astronomy team (AI-written search). 109 of them also match objects in Cerati''s GCT/OrbitSift catalogue (arXiv 2611.14330) or Barbaste''s PB objects, both public before the Nov 25 release (17 of the 49 confirmed or supported, 18 of the 67 probable); C347 is Shapley''s MFTNO1 (Skydex, 2026-11-13; found first). The six targeted recoveries of 2026 December are the observers'' (R87, W05, Z10). DISC1: R. Pinho. 4257263f, 82347d3c: E. Sinclair Smith. DTN0001: D. Stasiulis.'
data:
  survey: DECam archive (NOIRLab) + MPC ITF + Pan-STARRS1 DR2 + NSC DR2 + DECaPS2
  release: Huang et al. Hugging Face dataset, 2026-12-03 release
  usage_rules: Public data; Rubin DP2 positions used only as published in the Huang et al. dataset
known_check:
  date: '2026-12-12'
  sources:
  - MPC Distant.txt, JPL SBDB TNO/Centaur orbits, MPC observations of matched designated objects, NEOCP, SkyBoT (2026-12-10); joint fits for 28 candidate-object pairings
  - MPC Distant.txt re-checked 2026-12-12 (six objects added since 2026-12-10; none matches a candidate)
  - MPC ITF copy of 2026-12-09/10 (complete search for rate-consistent tracklets of all 494 fitted candidates)
  - Skydex findings list (2026-12-12), incl. gct-archive-407-tnos (Cerati), decam-archive-tnos-mpc-2026-11-15 (Barbaste), object-1-decam-2014-2017 (Shapley), decam-tno-disc1, 4257263f, 82347d3c, tess-decam-dtn0001
  - arXiv (Cerati 2026 arXiv 2611.14330; Han et al. 2026 arXiv 2611.18452) and the dataset's Hugging Face discussion page (2026-12-12)
  result: 'No earlier independent audit of the Huang et al. list was found. C249 is the known 2025 MX398; C164 is 2026 XB1, designated from 2026-12-01..07 follow-up of Cerati''s GCT0204 (credited to Cerati and the follow-up observers). C347 is Shapley''s MFTNO1. 17 of the 49 confirmed or supported objects and 18 of the 67 probable ones are also in Cerati''s or Barbaste''s earlier lists, so "new" means undesignated, not first found; credit for those objects is shared.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25129038 (2026-12-12). Nothing submitted to the MPC.
---

## Evidence
- Own n-body orbit fitter (validated on 115 MPC observations of 2026 ED138: rms 0.12 arcsec; a pre-2024 orbit predicts 2024-2026 to median 0.08 arcsec).
- Per season: leave-one-season-out predictions and a night-unit chance-alignment null (orphan density 1800 per deg^2 adopted from ten NSC samples, stress 10,000; areas x1.6 from a shifted-refit test).
- Complete ITF search: 27 rate-consistent tracklets of 21 candidates on exposures their links do not use. The per-position rule passes 10 tracklets of 6 candidates (C067, C159, C166, C227, C252, C318); joint fits (identity rule, ellipses up to 100 arcsec) confirm 8 more (C023, C094, C101, C180, C202, C347, C753, C791). A rotated-sky null (10 rotations) gives fewer than 0.3 chance confirmations (95%) for archival tracklets; it cannot test the targeted 2026 December recoveries, and beyond 100 arcsec joint fits stop discriminating.
- Pan-STARRS1 DR2 (targets chosen before the query): 13 detections of C067 and 7 of C321 (2010-2014), predicted to <= 0.75 and <= 0.97 arcsec; 2 of 2 covered targets recovered.
- C273: a fit without its linked Subaru tracklet predicts it 5.0-5.4 arcsec away in a 4.96 arcsec ellipse (at the rule's limit).
- Supported class: 183 non-DECam positions (155 HSC, 14 Rubin, 11 CFHT, 3 VST) predicted by W84-only orbits, median normalised offset 0.79 (max 2.7). The claimants chose these positions because they fit, so this is not a third-party recovery. C290 fails the 1% contamination cut and is probable.
- No candidate meets the false-link rules (no bound-orbit failure, no reduced chi^2 > 5 after dropping a night, 0 of 75 anti-parallax refits fit). These rules have little power; no non-detection test was run, and no upper limit on the false fraction is given.

## Measured
- 510 = 16 confirmed + 33 supported + 67 probable + 365 unconfirmed + 11 duplicates + 2 known + 16 not testable; 0 meet the false-link rules.
- Firm tier (158): 37 confirmed or supported, 51 probable. Nov 25 release (127): 38 confirmed or supported, 34 probable.
- Duplicates: C714/C724, C741/C766, C504/C637, C513/C648, C695/C699, C718/C719, C769/C779, C776/C802, C735/C742, C726/C731, C702/C715.
- Sinclair Smith: rms 0.11 and 0.10 arcsec over 8 and 7 seasons; others' tracklets predicted to 0.10-0.41 and 0.09-0.51 arcsec by fits without them.
- DISC1: a 72.1 au, e 0.61, i 36.9 deg; other observer's W84 tracklet HLMk1Iu (2018 May 23/24) at 0.08-0.31 arcsec. 2026 GM21 precovery holds (13 Rubin obs predicted to median 0.49 arcsec).
- DTN0001: distance 43.5 au robust; heliocentric a = 42.36 +- 0.24 au, e = 0.027 +- 0.027 (published e 0.028 +- 0.004 too precise); real non-static source on 2018-08-04 (S/N 18-19 g, 15 r).

## Inferred
- The claimants' evidence ranking holds: 35 of the 76 firm bodies "seen in another archive" are confirmed or supported, 34 of the 74 "seen again, clean, multi-year arc" are probable, and 262 of the 295 leads "seen again, clean, short arc" are unconfirmed.
- "Unconfirmed" means not secured by the archival tests applied, not refuted and not sound. The 17 implausible orbits, C209 and the 19 leads the claimants themselves marked as not seen are the entries most likely to be false.
- 8 confirmed, supported or probable objects have perihelia inside Neptune's orbit; C202 (q = 17.2 au) is a Centaur.

## Confidence
Confirmed = other observers' positions (computed tests; six rest on targeted recoveries alone, for which the null gives no protection). Supported = other telescopes' positions in the claimants' links, with a computed chance-alignment bound (0.03 adopted density, 0.5 stress; densities adopted, not measured). Probable = internal tests only; 36 of 67 depend on the adopted orphan density. Identifications with Cerati's and Barbaste's objects rest on elements. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
decam-tno-disc1 (@rpinho): real; three-opposition link probable. 4257263f and 82347d3c (@evnsnclr): real. tess-decam-dtn0001 (@xndanius): likely real slow mover; orbit not established; published e 0.028 +- 0.004 too precise.

## Left out
The 346 Rubin DP2 bodies of the same dataset (not audited). TESS TNO-2 (Han et al. 2026) lies outside every DECam region searched.

## Open questions
- Recovery: 94 of the 116 confirmed, supported or probable Huang et al. objects have 1-sigma ephemeris errors below 10 arcsec while more than 90 deg from the Sun on one of 2026-12-05, 2027-02-09, 2027-07-09 (59 below 2 arcsec); 22 are within 60 deg of the Sun on the February date. Two nights of r ~ 24 imaging with a 4-m telescope, about a month apart, should designate each.
- C209: re-measure the 2014 September DECam exposures at the predicted place and at the tracklet.
- DTN0001: a detection anywhere in the 2-D 2015-2017 uncertainty region, or a 2027 recovery.

## Reproduce
Full method, per-body verdicts (bodies.csv) and numbers in the Zenodo record: https://doi.org/10.5281/zenodo.25129038. All inputs are public.

## Corrections
