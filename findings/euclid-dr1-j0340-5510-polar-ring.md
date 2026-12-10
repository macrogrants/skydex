---
id: euclid-dr1-j0340-5510-polar-ring
name: EUCL J034025.45−551006.0
short_description: Galaxy with a thin disk crossing it at right angles, a possible polar ring, in Euclid DR1
subtitle: Polar-ring candidate · outer disk at 83° to the host · ~18″ (40–65 kpc) · photo-z 0.13–0.21 · ML-catalogued as a warp
claim: Candidate polar-ring (polar-disk) galaxy EUCL J034025.45−551006.0. A thin outer disk 18″ long crosses a compact host at 83°, seen alike in Euclid DR1 and ground-based DES and Legacy Survey images. A 2026 machine-learning catalogue lists it only as a warped edge-on galaxy, and no report of a polar structure was found on 2026-12-10.
claim_type: new identification (reclassification of a catalogued galaxy)
status: candidate
kind: polar-ring-galaxy-candidate
moving: false

discoverer: "DeepTrain (Abhi Panigrahi, @panigrahiabhi)"
discovered_date: "2026-12-10"

viewer: figure

images:
  cutout: findings/assets/euclid-dr1-j0340-5510-polar-ring/cutout.webp
  cutout_label: "Euclid DR1 MER H/Y/VIS colour · 40″ (N up, E left) · Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026"
  fov_arcsec: 40
  survey: auto
  blink_surveys: ["legacy"]
  scale_label: '10″ (~24–35 kpc at z 0.13–0.21)'
  figure: findings/assets/euclid-dr1-j0340-5510-polar-ring/bands.webp
  figure_caption: "Same 40″ field in Euclid VIS, Y, J, H, the DES g, r, i, z images on the Euclid MER grid, and Legacy Survey DR10 grz. The N–S host and the E–W outer disk appear in all nine. Small coloured specks in the NISP bands (W end of the disk, and the star to the NE) are NISP artefacts."

coords:
  ra_deg: 55.1060537
  dec_deg: -55.1683437
  epoch_mjd: null

identifiers:
- EUCL J034025.45-551006.0
- Euclid DR1 MER OBJECT_ID -551060537551683437 (tile 102015164)
- WISEA J034025.34-551005.7
- GZ DESI dr8_id 224341_59112
- DeepTrain odd-galaxies pass 2 W5036

summary_rows:
- label: geometry
  value: host PA 2°, outer disk PA 99°
  dim: 83° apart · VIS second moments
- label: outer disk
  value: ~18″ long, b/a 0.39
  dim: ~40–65 kpc at z 0.13–0.21
- label: photo-z
  value: host 0.128 (LS) · system 0.21 (Euclid)
  dim: disk ends LS 0.25 and 0.35, which do not overlap the host
- label: second telescope
  value: seen in DES g/r/i/z and LS DR10
  dim: not a Euclid artefact
- label: prior listing
  value: warped edge-on, p 0.97 (ML)
  dim: Wang & Kang 2026; no polar reading

viewer_data:
  export_pill: "Polar-ring candidate · Euclid DR1 · 83° crossing"

reproduce:
  command: "python3 -I findings/code/euclid-dr1-j0340-5510-polar-ring/make_assets.py findings/code/euclid-dr1-j0340-5510-polar-ring out/"
  files:
  - path: findings/code/euclid-dr1-j0340-5510-polar-ring/make_assets.py
    label: Builds the cutout and the nine-panel figure from public Euclid DR1 mosaics and the Legacy Survey viewer
  - path: findings/code/euclid-dr1-j0340-5510-polar-ring/euclid_cut.py
    label: HTTP range-read cutouts from the IRSA Euclid DR1 MER BGSUB mosaics
  - path: findings/code/euclid-dr1-j0340-5510-polar-ring/selection_wider_pool.py
    label: Selection stage (re-ranked wider pool, blind sheets with random controls); needs the DeepTrain search code
  - path: findings/code/euclid-dr1-j0340-5510-polar-ring/catalogue_rows.json
    label: Euclid MER/PHZ, Legacy DR10 photo-z, NED, SIMBAD, Galaxy Zoo and warp-catalogue rows, and the shape measurement
  - path: findings/code/euclid-dr1-j0340-5510-polar-ring/known_check.json
    label: Every known-object and literature check, with query and result
  repo: null
  data_inputs: "IRSA S3 nasa-irsa-euclid-dr1 (dr1/MER/102015164/ BGSUB mosaics); IRSA TAP euclid_dr1_mer_catalogue_wide_survey, euclid_dr1_phz_photo_z_wide; NOIRLab Data Lab TAP ls_dr10.tractor_s + ls_dr10.photo_z"

credit:
  observed_by: "ESA Euclid DR1"
  measured_by: "Claude agents (Anthropic) for DeepTrain"
  found_by: "Abhi Panigrahi (DeepTrain) · X: @page501_"

data:
  survey: "Euclid DR1 (MER mosaics, PHZ); Legacy Survey DR10"
  release: "Euclid DR1-Foundation (public 2026-11-12); Legacy Survey DR10"
  usage_rules: "Euclid DR1: CC BY-NC 3.0 IGO, non-commercial use with credit 'Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026', DOI 10.57780/esa-d079c51; ESA asks websites presenting Euclid-based research to display the ESA Euclid logo. Legacy Surveys DR10: public with the Legacy Surveys acknowledgement."

known_check:
  date: "2026-12-10"
  sources:
  - NED (120″; clusters and groups within 15′) and SIMBAD (60″)
  - Wang & Kang 2026 warped edge-on catalogue (Zenodo 21304175, arXiv:2511.09518)
  - COUGS-DESI, SPRC, CIPRG and Euclid Q1 polar-structure catalogues
  - JHMW ring atlas, Madore+2009, Buta+1995 CSRG, Zhang+2025 DESI rings, Faundez-Abans+1994/1998, ARRAKIS
  - ECLIPSE Euclid DR1 strong-lens catalogue
  - Galaxy Zoo DESI, Euclid Q1 Galaxy Zoo, GZ Cosmic Dawn, GZ Cosmic Disco
  - OpenAlex full text, arXiv and Zenodo by name; Skydex
  - "Not reachable: NASA ADS (TLS failure through the session proxy, no token), HyperLEDA (HTTP 403)"
  result: "The galaxy has one earlier listing: a deep-learning classification as a warped edge-on galaxy (p_warp = 0.971, in the p ≥ 0.9 list), with no individual description. The source paper never mentions polar structures. No polar-ring, polar-structure or ring catalogue lists it, and no publication names it."

reported_to: "not yet"
---

## Evidence
The galaxy was found blind in a re-ranked pool of Euclid DR1 polar-structure classifier picks. On random control galaxies the inspector made no false "crossing band" calls (0 of 16). The structure appears in all four Euclid bands and in the ground-based DES g/r/i/z and Legacy Survey DR10 images, so it is not a Euclid artefact. Flux-weighted moments on VIS give:
- a compact inner host at position angle 2°, b/a 0.75 within 1.2″;
- a thin outer disk at 99°, b/a 0.39, traced to 9″ radius.

The two are 83° apart. A bar or boxy bulge lies in its disk's plane and cannot appear perpendicular to an edge-on disk. That is why the warp label does not explain the inner component.

## Measured
- Position (Euclid MER): RA 55.1060537°, Dec −55.1683437°. VIS 18.22 mag total.
- Legacy Survey DR10 Tractor photo-z:
  - host: r = 18.44, z_phot 0.128 (68%: 0.105–0.153);
  - outer-disk fragments 3″ W and 4″ E: r = 21.25 and 21.65, z_phot 0.353 (0.200–0.616) and 0.249 (0.201–0.352).
- Euclid PHZ for the whole system: 0.21 (70%: 0.16–0.24).
- Galaxy Zoo DESI Zoobot: edge-on 0.83, merger 0.04.
- Wang & Kang 2026 warp classifier: p_warp 0.971.
- Colour of the outer disk relative to the host: 0.39 mag bluer in VIS−H but 0.71 mag redder in DES g−z, where it is faint. The colour test is inconclusive.
- No DESI, SDSS or 6dF spectrum. No HSC coverage.

## Inferred
- At z 0.13–0.21 (Planck18), the outer disk is ~40–65 kpc across and the host ~5–7 kpc. That is comparable to the prototype polar-ring galaxy NGC 4650A.
- If the host and the disk share one redshift and rotate about perpendicular axes, this is a polar-ring (polar-disk) galaxy. It is the classic form of the type, which is found in well under 1% of galaxies.

## Confidence
Candidate. This is a judgment call, not a computed probability. The geometry is clean and seen by two telescopes. The main alternative is a chance alignment: a small N–S galaxy in front of a larger edge-on disk. The photometric redshifts lean that way. The host's 68% range (0.105–0.153) does not overlap either disk fragment's (≥ 0.200). However, Tractor photo-z values for faint fragments overlaid on a bright galaxy are unreliable, and the Euclid value is a blend of both. Overlaps that pass exactly through the centre at a polar angle are rare: COUGS-DESI estimates 18–94 over 20,000 deg² for SGA-size galaxies. Only spectra can settle it.

## Left out
- The pass-2 shortlist had five other picks. W5029 and P1885 (a straight band through a round body) default to edge-on S0s with large bulges. P22 is a tidal-arc call, and such calls are no better than chance on the controls. P593 most likely shows the ansae of an inclined outer ring. P187's "shell" is ~1.5 mag bluer than its host in g−z and has photo-z ≈ 0.95, so it is probably a lensed arc around a z = 0.25 cluster galaxy, not a shell.

## Open questions
- Long-slit spectra along both position angles (2° and 99°), 4-m class, ~1–2 h. Matching redshifts within ~300 km/s, with rotation along the outer disk and a different kinematic axis in the host, would confirm a polar disk. A redshift difference above ~0.02 would make it a chance alignment.
- Deeper imaging to test whether the outer disk is warped (polar rings often are) or continues behind the host as an unrelated galaxy.

## Reproduce
`make_assets.py` rebuilds the cutout and the figure from the public mosaics. `catalogue_rows.json` holds every catalogue value and the shape measurement, and `known_check.json` holds every check, all queried on 2026-12-10. The search code is in the DeepTrain research repository under `docs/projects/searches/odd-galaxies/pass2/`.

## Corrections
- None yet.
