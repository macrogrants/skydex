---
id: euclid-dr1-j0351-6040-ring
name: EUCL J035102.28−604009.7
short_description: Possible collisional ring galaxy beside a tailed companion, ~3.5 billion light-years away, in Euclid DR1
subtitle: Collisional-ring candidate · loop ~9″ × 4″ (~40 kpc) with off-centre nucleus · companion 8″ east · photo-z 0.27–0.37 · no spectra
claim: Candidate collisional ring galaxy EUCL J035102.28−604009.7 in Euclid DR1, a ~9″ loop with an off-centre nucleus next to a companion with a curved tail at a consistent photometric redshift (z ≈ 0.27–0.37); not in any ring, lens, Galaxy Zoo or literature source checked on 2026-12-10.
claim_type: new discovery
status: candidate
kind: collisional-ring-galaxy-candidate
moving: false

discoverer: "DeepTrain (Abhi Panigrahi, @panigrahiabhi)"
discovered_date: "2026-12-10"

viewer: figure

images:
  cutout: findings/assets/euclid-dr1-j0351-6040-ring/cutout.webp
  cutout_label: "Euclid DR1 MER H/Y/VIS colour · 40″ (N up, E left) · Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026"
  fov_arcsec: 40
  survey: auto
  blink_surveys: ["legacy"]
  scale_label: '10″ (~42–53 kpc at z 0.27–0.37)'
  figure: findings/assets/euclid-dr1-j0351-6040-ring/bands.webp
  figure_caption: "Same 40″ field in Euclid VIS, Y, J, H, the DES g, r, i, z images on the Euclid MER grid, and Legacy Survey DR10 grz. The loop and the companion's tail appear in all nine. The vertical line in the Euclid bands only is a diffraction spike from a G = 11.8 star 35″ south."

coords:
  ra_deg: 57.7595106
  dec_deg: -60.6693582
  epoch_mjd: null

identifiers:
- EUCL J035102.28-604009.7
- Euclid DR1 MER OBJECT_ID -577595106606693582 (tile 102010899)
- WISEA J035102.00-604010.7
- DeepTrain odd-galaxies D128 (unrelated to the "D128" in euclid-dr1-lens-candidates)

summary_rows:
- label: structure
  value: loop ~9″ × 4″, nucleus off-centre
  dim: by eye on VIS; ~38–48 kpc at z 0.27–0.37
- label: companion
  value: 8.2″ east, curved tail
  dim: ~35–43 kpc projected
- label: photo-z
  value: ring 0.266 · companion 0.353
  dim: LS DR10 68% ranges 0.22–0.42 and 0.27–0.40; Euclid (blended) 0.37
- label: second telescope
  value: seen in DES g/r/i/z and LS DR10
  dim: not a Euclid ghost or spike
- label: known check
  value: not in 12 ring/polar/lens catalogues
  dim: incl. JHMW 2026 atlas, ECLIPSE DR1 lenses (2026-12-10)

viewer_data:
  export_pill: "Collisional-ring candidate · Euclid DR1 · z ≈ 0.3 (photometric)"

reproduce:
  command: "python3 -I findings/code/euclid-dr1-j0351-6040-ring/make_assets.py findings/code/euclid-dr1-j0351-6040-ring out/"
  files:
  - path: findings/code/euclid-dr1-j0351-6040-ring/make_assets.py
    label: Builds the cutout and the nine-panel figure from public Euclid DR1 mosaics and the Legacy Survey viewer
  - path: findings/code/euclid-dr1-j0351-6040-ring/euclid_cut.py
    label: HTTP range-read cutouts from the IRSA Euclid DR1 MER BGSUB mosaics
  - path: findings/code/euclid-dr1-j0351-6040-ring/stream_morph_selection.py
    label: Selection stage, streams all 10,990 DR1 FINAL-MORPH catalogues and applies the Zoobot disturbance cut
  - path: findings/code/euclid-dr1-j0351-6040-ring/catalogue_rows.json
    label: Selection row, Euclid MER/PHZ/SPE, Legacy DR10 photo-z, DESI, SDSS, NED and SIMBAD rows around the target
  - path: findings/code/euclid-dr1-j0351-6040-ring/known_check.json
    label: Every known-object and literature check, with query and result
  repo: null
  data_inputs: "IRSA S3 nasa-irsa-euclid-dr1 (dr1/MER/102010899/ BGSUB mosaics; dr1/catalogs/MER_FINAL_CATALOG/); IRSA TAP euclid_dr1_mer_catalogue_wide_survey, euclid_dr1_phz_photo_z_wide; NOIRLab Data Lab TAP ls_dr10.tractor_s + ls_dr10.photo_z"

credit:
  observed_by: "ESA Euclid DR1"
  measured_by: "Claude agents (Anthropic) for DeepTrain"
  found_by: "Abhi Panigrahi (DeepTrain) · X: @page501_"

data:
  survey: "Euclid DR1 (MER mosaics, FINAL-MORPH, PHZ); Legacy Survey DR10"
  release: "Euclid DR1-Foundation (public 2026-11-12); Legacy Survey DR10"
  usage_rules: "Euclid DR1: CC BY-NC 3.0 IGO, non-commercial use with credit 'Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026', DOI 10.57780/esa-d079c51; ESA asks websites presenting Euclid-based research to display the ESA Euclid logo. Legacy Surveys DR10: public with the Legacy Surveys acknowledgement."

known_check:
  date: "2026-12-10"
  sources:
  - NED (120″) and SIMBAD (60″)
  - VizieR all-catalogue cone (15″)
  - JHMW ring atlas (Jacquart, Madore+ 2026), Madore+2009, Buta+1995 CSRG, Zhang+2025 DESI rings, Faundez-Abans+1994/1998, ARRAKIS
  - COUGS-DESI, SPRC, CIPRG and Euclid Q1 polar-structure catalogues
  - ECLIPSE Euclid DR1 strong-lens catalogue (all 26,662 graded systems)
  - Galaxy Zoo DESI (Zoobot and volunteer), Euclid Q1 Galaxy Zoo, GZ Cosmic Dawn, GZ Cosmic Disco
  - OpenAlex full text, arXiv and Zenodo by name; arXiv topic searches; Skydex
  - "Not reachable: NASA ADS (TLS failure through the session proxy, no token), HyperLEDA (HTTP 403)"
  result: "No earlier report of this object as a ring, lens, merger or peculiar galaxy. It appears only as a survey source (WISEA J035102.00-604010.7). Galaxy Zoo DESI does not include it (r = 19.15, fainter than its r < 19 limit)."

reported_to: "not yet"
---

## Evidence
Found by eye among 191 Euclid DR1 galaxies flagged as disturbed by the catalogue's own Zoobot scores (merger 54.7%, major disturbance 53.1%). The same catalogue cut contained 11 of the 25 published collisional rings in the DR1 footprint, without being told where they were. The loop, the off-centre nucleus and the companion's tail appear in all four Euclid bands and in the ground-based DES g/r/i/z and Legacy Survey DR10 images. That rules out a Euclid optical ghost, which caused most false rings in this search. A thin vertical line crosses the loop's west side in the Euclid bands only. It is the north diffraction spike of a G = 11.76 star (Gaia DR3 4680523800040005504) 35″ south, and it is absent from DES and Legacy Survey.

## Measured
- Position (Euclid MER): RA 57.7595106°, Dec −60.6693582°. The MER segment (10,699 px) includes the companion, with VIS 18.36 mag total.
- Legacy Survey DR10: ring body r = 19.15, photo-z 0.266 (68%: 0.222–0.423). Companion 6.4″ E, 1.4″ N: r = 20.24, photo-z 0.353 (0.273–0.396).
- Euclid PHZ, for the blended light of ring and companion: 0.37 (70%: 0.28–0.39).
- Loop about 9″ × 4″, by eye on VIS. Nucleus about 8.2″ from the companion.
- Euclid Zoobot also gives "spiral arms" 89%.
- No DESI DR1, SDSS or 6dF spectrum within 30″. Euclid DR1 NISP has no galaxy redshift for this object.

## Inferred
- At z 0.27–0.37 (Planck18; 4.2–5.3 kpc per arcsec), the loop is ~38–48 kpc across and the companion is ~35–43 kpc away in projection. That is Cartwheel-like scale.
- A ring with an off-centre nucleus next to a disturbed companion fits a recent head-on collision. This is an inference from shape and photometric redshifts only.

## Confidence
Candidate. This is a judgment call, not a computed probability. The structure is real. Its nature is not established. The alternatives still open are:
- a tightly wound or one-armed spiral seen at high inclination (Zoobot's 89% "spiral arms");
- a tidal loop from a minor merger, not an expanding density-wave ring;
- a chance projection of the companion. The photo-z ranges overlap but do not prove the same redshift.

A group-scale lensing arc (the companion is curved toward the ring) is unlikely: ECLIPSE never graded the system as a lens, and NED lists no cluster within 15′.

## Left out
- 14 other candidates from the same search. Two of them, the loops at D46 = LEDA 718370 and D120, are already in the JHMW ring atlas (Jacquart, Madore+ 2026). The rest are ambiguous or ordinary.
- Not modelled: the small galaxy 8″ west (Euclid photo-z 0.35, LS 0.36) and a bluish knot 3.6″ north (LS photo-z 0.17, likely foreground).

## Open questions
- Long-slit spectrum through the nucleus and the companion (4-m class, ~1 h): equal redshifts within ~500 km/s would make this an interacting pair.
- IFU or long-slit kinematics along the loop. An expanding ring with young, star-forming knots would make it a collisional ring. Ordered disk rotation with arms would make it a spiral.
- Hα or UV imaging: is star formation concentrated in the loop?

## Reproduce
`make_assets.py` rebuilds the cutout and the figure from the public mosaics. `catalogue_rows.json` and `known_check.json` hold every catalogue value and check quoted here, all queried on 2026-12-10. The search code and the inspected lists are in the DeepTrain research repository under `docs/projects/searches/odd-galaxies/`.

## Corrections
- None yet.
