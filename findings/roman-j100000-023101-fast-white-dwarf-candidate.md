---
id: roman-j100000-023101-fast-white-dwarf-candidate
name: Roman J100000.94+023101.1
short_description: 'A 23rd-magnitude star in COSMOS that moved 2.4 arcseconds in 22 years: a fast, cool white dwarf candidate'
claim: A faint point source in the COSMOS field (F814W AB 23.0) moves 107 mas/yr, measured on one straight line in HST images of 2004 and 2011, the COSMOS2020 catalogue and Roman images of 2026. Its motion
  and faintness put it on the white-dwarf sequence; for a normal-mass cool white dwarf it lies at roughly 400 to 550 pc and crosses the sky at 200 to 280 km/s (inferred), which would make it a halo or thick-disc
  white dwarf. It is too faint for Gaia and has no proper motion in SIMBAD.
claim_type: new discovery
status: candidate
kind: high-proper-motion-white-dwarf-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j100000-023101-fast-white-dwarf-candidate/acs_f814w_2004.webp
    label: HST ACS F814W · 2004-05-09 · star at the orange ticks
  - src: findings/assets/roman-j100000-023101-fast-white-dwarf-candidate/roman_f158_2026.webp
    label: Roman WFI F158 · median of 4 exposures, 2026-11-12 and 12-08 · star at the cyan ticks
  - src: findings/assets/roman-j100000-023101-fast-white-dwarf-candidate/roman_f062_2026.webp
    label: Roman WFI F062 · median of 4 exposures, 2026 · star at the cyan ticks
  cutout_label: 'N up, E left, 12 arcsec across, centred midway between the two positions · orange ticks: position in 2004 · cyan ticks: position in 2026'
  crosshair: false
  fov_arcsec: 12.0
  scale_label: 2.4" moved in 22.5 yr
coords:
  ra_deg: 150.0039237
  dec_deg: 2.5169638
  epoch_mjd: 61358.0
identifiers:
- COSMOS2020 Classic 1157764
- Hubble Source Catalog v3 MatchID 74787331 (2004) and 53341926 (2011)
- ICRS 150.0039237 +2.5169638 (epoch 2026.87)
summary_rows:
- label: proper motion
  value: 106.8 mas/yr
  dim: (+79.9, -71.0) ± 1 mas/yr in RA cos Dec, Dec; position angle 132°
- label: epochs
  value: 2004, 2011, 2009–19, 2026
  dim: HST ACS twice, COSMOS2020, Roman three visits; fit residuals 0.6 to 3.4 mas
- label: brightness
  value: F814W 23.0 AB
  dim: Roman F062 23.36, F158 23.11; g 24.2, r 23.5, J 23.1, Ks 23.7
- label: reduced proper motion
  value: H = 23.15
  dim: a main-sequence star would need 8,000 km/s or more
- label: distance (inferred)
  value: 400 to 550 pc
  dim: 0.6 solar-mass cool white dwarf assumed; no parallax
- label: tangential velocity (inferred)
  value: 200 to 280 km/s
  dim: 130 to 180 km/s if the white dwarf is heavy
viewer_data:
  export_pill: 107 mas/yr · HST 2004 and 2011, Roman 2026
  plot:
    mode: timeseries
    x_label: Year
    y_label: Offset from the 2026 position (arcsec)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: East offset, measured
      style: points
      color: '#2563eb'
      points:
      - - 2004.353
        - -1.7975
        - 0.015
      - - 2011.436
        - -1.2368
        - 0.015
      - - 2026.812
        - -0.0058
        - 0.004
      - - 2026.863
        - -0.0022
        - 0.004
      - - 2026.934
        - 0.0043
        - 0.004
    - label: North offset, measured
      style: points
      color: '#dc2626'
      points:
      - - 2004.353
        - 1.5962
        - 0.015
      - - 2011.436
        - 1.0962
        - 0.015
      - - 2026.812
        - 0.004
        - 0.004
      - - 2026.863
        - -0.0029
        - 0.004
      - - 2026.934
        - -0.0032
        - 0.004
    - label: East, straight-line fit
      style: line
      color: '#93c5fd'
      points:
      - - 2004.0
        - -1.8278
      - - 2027.2
        - 0.0252
    - label: North, straight-line fit
      style: line
      color: '#fca5a5'
      points:
      - - 2004.0
        - 1.6223
      - - 2027.2
        - -0.0241
reproduce:
  command: sh findings/code/roman-j100000-023101-fast-white-dwarf-candidate/run_all.sh
  files:
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/epoch_positions.csv
    label: Positions at every epoch, with sources (the plotted points)
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/photometry.csv
    label: Photometry from HST, Roman and COSMOS2020
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/roman_photometry_by_epoch.csv
    label: Roman magnitudes by epoch and filter
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/motion.json
    label: Straight-line fit, search-pipeline motion, HST-only and Roman-only motions
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/RULES_preregistered_2026-12-11.txt
    label: Search rules written before any displacement was computed, with dated amendments
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/cutflow.txt
    label: 'Cut flow of the default channel: stars and galaxy control'
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/wide_control.txt
    label: 'Wide channel: real against shifted-control counts'
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/gaia_control.txt
    label: 'Gaia positive control: slope, offset and scatter'
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/injection_efficiency.txt
    label: Injection efficiency against motion and magnitude
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/verify_summary.txt
    label: Three-epoch test with COSMOS2020
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/hsc_check.txt
    label: Hubble Source Catalog second-epoch test
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/simbad_recovery.txt
    label: Blind recovery of SIMBAD objects
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/cosmos_wide_pairs.csv
    label: All 49 wide-channel pairings
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/run_all.sh
    label: Command sequence
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/make_tables.py
    label: Tables of this page
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/pmlib.py
    label: Shared helpers
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/pmcore.py
    label: Frame tie, noise model, classes
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/01_fetch_acs.py
    label: COSMOS ACS catalogue from IRSA
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/02_fetch_gaia.py
    label: Gaia DR3
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/03_roman_master.py
    label: Roman master catalogue
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/04_prep_acs.py
    label: First-epoch catalogue
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/05_cosmos_pm.py
    label: Default channel and controls
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/06_cosmos_wide.py
    label: Wide channel
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/07_gaia_control.py
    label: Gaia control
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/08_fetch_cosmos2020.py
    label: COSMOS2020 from IRSA
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/09_cosmos_chance_default.py
    label: Chance pairings
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/10_cosmos_inject.py
    label: Injections
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/11_cosmos_verify.py
    label: COSMOS2020 epoch test
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/12_known_checks.py
    label: Known-object checks with controls
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/14_cutouts.py
    label: Two-epoch cutouts
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/15_simbad_recovery.py
    label: SIMBAD recovery
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/16_cosmos_candidates.py
    label: Candidate table
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/18_hsc_check.py
    label: Hubble Source Catalog epoch test
  - path: findings/code/roman-j100000-023101-fast-white-dwarf-candidate/19_cosmos_final.py
    label: Final table
  repo: null
  data_inputs: Roman WFI program 1049 L4 per-exposure catalogues and L2 calibrated images (STScI public bucket, stpubdata/roman/public/1049); COSMOS ACS F814W catalogue and mosaics, COSMOS2020 Classic (IRSA);
    Hubble Source Catalog v3 (MAST); Gaia DR3 (ESA)
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 "RAPID CAR-198 Implementation" (PI Jacob Jencson), COSMOS field, data processed and served by STScI/MAST;
    Hubble Space Telescope ACS, programs 9822 (COSMOS, PI N. Scoville) and 12328, catalogues from the COSMOS team (IRSA) and the Hubble Source Catalog (MAST); COSMOS2020 (Weaver et al. 2022); Gaia DR3 (ESA)
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1049 (COSMOS), with HST ACS COSMOS imaging as the first epoch
  release: First public Roman commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data. Cutouts are derived from the public Roman L2 images and the public COSMOS ACS mosaics.
known_check:
  date: '2026-12-11'
  sources:
  - 'SIMBAD (Harvard mirror, cone 7.9 arcsec; control position returned rows): only galaxy-class entries from COSMOS photometric catalogues (nearest COSMOS2015 802134 at 1.3 arcsec, COSMOS 2379839 at 2.4
    arcsec); no star, white dwarf or proper-motion entry'
  - 'SIMBAD box query of all white dwarfs, brown dwarfs, low-mass and proper-motion stars in the field (166 objects): none at this position at any epoch between 2000 and 2026'
  - 'Gaia DR3 (ESA archive, control returned a row): no source within 7.9 arcsec'
  - 'CatWISE2020 (IRSA, control returned a row): no source'
  - 'Hubble Source Catalog v3 (MAST): two detections, 2004 and 2011, used above; no proper motion is given there'
  - 'Skydex position index (commit 7cf99fb, 443 findings, refreshed 2026-12-11): no entry within 30 arcsec'
  - 'NOT CHECKED: the COSMOS-Web (COSMOS2025) catalogue (server did not answer); VizieR (the CDS service returned "Page unavailable"); the Montreal White Dwarf Database; the Transient Name Server (not relevant
    to a constant star, and it refuses scripted requests)'
  result: No earlier report of this object as a star or of its motion in the catalogues that could be reached. Gaia-based white-dwarf catalogues cannot contain it (it is about 3 magnitudes below the Gaia
    limit).
reported_to: not yet
---

## Evidence
- **Four epochs on one straight line.** The star is in the HST ACS F814W image of 2004-05-09 (COSMOS, program 9822), in a second ACS F814W image of 2011-06-09 (program 12328, found afterwards in the Hubble Source Catalog v3), in the COSMOS2020 ground-based detection image (2009 to 2019, no single epoch) and in 20 Roman exposures of 2026-10-24, 11-12 and 12-08 (program 1049, F062 and F158, two detectors). A straight line through the two HST positions and the three Roman epoch positions leaves residuals of 0.6 to 3.4 mas. The COSMOS2020 position lies 0.46 of the way along the track and 0.10 arcsec off it (the COSMOS2020 frame tie has a scatter of 0.045 arcsec per axis).
- **Pixels.** In the 2004 image there is a point source at the 2004 position and nothing at the 2026 position; in the Roman images (median of four exposures in each filter) it is the other way round. A faint galaxy 5 arcsec to the south-west is in both and has not moved.
- **Roman alone.** The 45 days of Roman data give (+81 ± 20, -56 ± 20) mas/yr, the same direction and size as the long-baseline motion.
- **How it was found.** A blind search for Roman point sources with no HST ACS source within 1 arcsec, paired with ACS star-class sources that have no Roman source within 1 arcsec, at separations of 1 to 8 arcsec. Rules were written to a dated file before any displacement was computed; the pairing rule was amended once, after seeing only real-versus-control counts (41 against 13 to 19) and before any pair was inspected. With the amended rule there are 49 pairings against 8.7 expected by chance from six shifted controls; at 2 to 4 arcsec, where this pair lies (2.34 arcsec), 7 against 1.0.
- **Positive controls of the same channel.** 29 of the 49 pairings are Gaia DR3 stars; for the 27 with a Gaia motion the two agree to 1.9 mas/yr (median) and 5.6 mas/yr (largest). The known T5 dwarf CFBDS J100113+022622 and the known star LSPM J1001+0154 (245 mas/yr) were recovered blind.
- **Null control.** 127 spectroscopic AGN with point-like images, measured the same way in the default channel: none is significant at 5 sigma; median motion (-0.03, -0.02) mas/yr.

## Measured
| Epoch | Instrument | RA (deg) | Dec (deg) | Source |
|---|---|---|---|---|
| 2004.353 | HST ACS F814W | 150.0034242 | +2.5174074 | Hubble Source Catalog v3 |
| 2011.436 | HST ACS F814W | 150.0035801 | +2.5172685 | Hubble Source Catalog v3 |
| 2009 to 2019 | COSMOS2020 detection image | 150.003671 | +2.517215 | COSMOS2020 Classic 1157764 |
| 2026.812 | Roman WFI (8 exposures) | 150.0039224 | +2.5169651 | this work |
| 2026.863 | Roman WFI (6 exposures) | 150.0039234 | +2.5169632 | this work |
| 2026.934 | Roman WFI (6 exposures) | 150.0039252 | +2.5169631 | this work |

- Proper motion from the search itself (COSMOS ACS catalogue position to Roman, 22.52 yr, field-median frame tie only): (+81.4, -68.8) mas/yr in (RA cos Dec, Dec), about ± 2 mas/yr per axis from the Gaia stars of the same channel.
- Proper motion from a straight-line fit to the Hubble Source Catalog and Roman positions, both on the Gaia frame: (+79.9, -71.0) mas/yr, total 106.8 mas/yr toward position angle 131.6 degrees. The formal error is 0.6 mas/yr per axis for an assumed 15 mas per HST position; ± 1 mas/yr is a safer figure.
- HST only, 2004 to 2011: (+79.2, -70.6) mas/yr.
- Brightness (AB): F814W 23.01 (2004), 23.07 and 23.13 in the Hubble Source Catalog (2004, 2011); Roman F062 23.36, F158 23.11; COSMOS2020 2-arcsec apertures g 24.22, r 23.51, i 23.23, z 23.05, y 22.96, Y 23.12, J 23.14, H 23.45, Ks 23.70. No change in Roman brightness over the three epochs beyond 0.1 mag.
- Shape: point-like in HST (ACS star class; Hubble Source Catalog concentration index 0.94 and 0.99, against a median of 1.03 for the ACS F814W detections of the other stars in this sample) and in Roman.
- Reduced proper motion H(F814W) = 23.15.

## Inferred
- **A white dwarf.** A main-sequence star with these colours (a K dwarf, absolute F814W magnitude about 6 to 7) would be 16 to 25 kpc away and the motion would mean 8,000 to 12,000 km/s. A white dwarf is the only ordinary kind of star faint enough. The colours (g-r 0.71, r-i 0.28, flat into the infrared) fit a cool white dwarf of roughly 4,500 to 5,000 K. No spectrum exists, so temperature and atmosphere type are not measured.
- **Distance about 400 to 550 pc, tangential velocity about 200 to 280 km/s**, for an absolute F814W magnitude of 14.3 to 15.0 (a 0.6 solar-mass white dwarf at that temperature; approximate values from standard cooling models, not fitted). A heavier white dwarf of 0.8 to 1.0 solar masses would be 0.5 to 1 magnitude fainter, hence at 250 to 350 pc moving at 130 to 180 km/s.
- A tangential velocity of 200 km/s or more is typical of the Galactic halo and uncommon in the thick disc; which population the star belongs to depends on the distance, which is not measured. The expected parallax (2 to 4 mas) is below what the 45 days of Roman data can show.
- COSMOS2020 classifies the source as a galaxy from its template fit; the motion rules that out.

## Confidence
The motion is secure: four independent data sets, two telescopes, residuals of a few mas on a displacement of 2.4 arcsec. That it is a white dwarf follows from the motion and brightness with no model beyond "main-sequence stars cannot move this fast". The distance, velocity and halo membership are estimates from assumed absolute magnitudes (a judgment, not a fit).

## Left out
- The COSMOS2020 position is not in the straight-line fit because its detection image mixes exposures over ten years.
- The single-exposure Roman F062 cutout made first fell on a detector edge and is replaced by a four-exposure median.
- In the search, bright stars (F814W < 16.5) were excluded as saturated in ACS, and pairings were required to be unique within 8 arcsec; neither affects this object.

## Open questions
- A spectrum (the star is 23rd magnitude, so an 8 to 10 m telescope) would give the atmosphere type and temperature and a radial velocity.
- A parallax: Roman astrometry over a year or more should measure 2 to 4 mas.
- JWST COSMOS-Web positions (2023 to 2024) would add an epoch; the COSMOS-Web catalogue server did not answer when this was written.

## Reproduce
Scripts in `findings/code/roman-j100000-023101-fast-white-dwarf-candidate/` (run in order by `run_all.sh`): Roman master catalogue from the L4 per-exposure catalogues of program 1049 (`03_roman_master.py`), frame tie and default-channel motions (`04_prep_acs.py`, `05_cosmos_pm.py`), the wide channel that found this star (`06_cosmos_wide.py`), controls and injections (`07`, `09`, `10`), the COSMOS2020 and Hubble Source Catalog epoch tests (`11_cosmos_verify.py`, `18_hsc_check.py`), cutouts (`14_cutouts.py`), and this page's tables (`make_tables.py`, `make_entry.py`). Rules and dated amendments: `RULES_preregistered_2026-12-11.txt`. Inputs: Roman program 1049 L4 catalogues and L2 images from the STScI public bucket; COSMOS ACS catalogue and COSMOS2020 from IRSA; Hubble Source Catalog v3 from MAST; Gaia DR3 from ESA.

## Corrections
None.
