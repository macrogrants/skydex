---
id: wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit
name: WALLABY J131256-181446 + 3 Isolated Southern HI-Bearing UDGs & WALLABY Dark-Halo Audit
batch_count: 4
short_description: Four dual-facility isolated WALLABY DR2 HI-bearing UDGs and a multi-epoch reproducibility audit of dark-halo candidates
claim: Continuous five-hypothesis 2D optical modelling of 2,098 Southern Hemisphere (Dec < 0 deg) ASKAP WALLABY DR1+DR2 21-cm sources in DECam LS-DR10 South and Pan-STARRS1 DR2 uncovers 4 isolated HI-bearing ultra-diffuse galaxies (led by BTFR anchor WALLABY J131256-181446, r_eff=5.61 kpc, mu_0,g0=24.23, BTFR +0.067 dex, bidirectional LS OOS 47.9-48.4 sigma, PS1 17.9-24.4 sigma, 6/6 perturbation-invariant, 0.0 leakage). A multi-epoch NGC 5044 TR1-to-TR3 reproducibility audit (232/278 = 83.5% re-detected) reveals that all 6 initial optically dark candidates came from the 16.5% TR1-only vanished subset, leaving 0 confirmed dark halos and 1 unconfirmed open lead (WALLABY J134401-240935, forward-modelled 50% limit mu_0,g0=26.90, M_HI/L_g > 27.6 at 10 arcsec).
claim_type: new discovery
status: candidate
kind: hi-dark-galaxy-and-udg-census
topic: extragalactic
moving: false
hunt: hi-dark-galaxies
uat:
- Low surface brightness galaxies
- H I line emission
- Neutral hydrogen clouds
- Galaxy dark matter halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/figure.webp
  figure_caption: 'Top: Native 0.262 arcsec/px DECam LS-DR10 South RGB zooms (67 arcsec) of the 4 promoted isolated WALLABY DR2 HI-bearing UDGs with 30 arcsec WALLABY beams (cyan dashed), HI centroids (+), fitted 1 r_eff green Sersic ellipses, and independent Pan-STARRS1 DR2 g/r OOS badges. Middle: 2D PSF-convolved Sersic model-subtracted g-band residuals showing clean flat subtraction without hidden compact cores. Bottom: HI-to-light ratio vs central surface brightness and forward 50% dark limits with SMUDGes control rug and 5 vetoed TR1-only clouds (A), Baryonic Tully-Fisher Relation highlighting BTFR anchor J131256-181446 at +0.067 dex (B), and forward-modelled raw-frame completeness curves on TR1 open lead J134401-240935 with real-control, blind-challenge, and TR1-to-TR3 audit summaries (C).'
coords:
  ra_deg: 198.235591
  dec_deg: -18.244936
identifiers:
- WALLABY J131256-181446
- WALLABY J133424-141834
- WALLABY J130837-155227
- WALLABY J130914-183640
summary_rows:
- label: novel udgs
  value: 4 isolated WALLABY DR2 HI UDGs (r_eff=3.46-6.62 kpc, mu_0,g0=24.23-25.22, 6/6 pert, PS1 verified)
- label: lead udg
  value: WALLABY J131256-181446 (TR2+TR3, r_eff=5.61 kpc, BTFR +0.067 dex, LS OOS 47.9/48.4s, PS1 17.9/24.4s)
- label: dark-halo audit
  value: 0 confirmed dark halos; 6/6 initial dark clouds were TR1-only (TR1->TR3 232/278=83.5%); 1 open lead (J134401)
- label: validation
  value: Real controls 11/12 vs 0/12 (AUC=1.000); blind 40-field 6/6 bright, 11/20 total, 0/20 impostor FP (fpr_gap=0.000)
- label: leakage & audit
  value: 0.0 leakage across 17 folds; modeling audit PASS (0 vetoes, 2-radius core concealment stable)
reproduce:
  command: python3 findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/reproduce.py
  files:
  - path: findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/reproduce.py
    label: Pure-stdlib offline verifier checking all 5 catalog entries, BTFR recomputation, bidirectional LS-DR10 and PS1 thresholds, 6/6 perturbations, 0.0 leakage, 2-radius concealment, TR1-to-TR3 audit, and SHA-256 commitments.
  - path: findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/catalog.csv
    label: Frozen catalog of the 4 promoted isolated WALLABY DR2 HI-bearing UDGs plus the 1 unconfirmed TR1-only optically dark open lead.
  - path: findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/benchmarks.json
    label: Search funnel, 24-field southern real-sky controls, 40-field blinded challenge, TR1-to-TR3 reproducibility audit, 15-finalist forensics, 2-radius concealment, and J134401 forward injection completeness curves.
  - path: findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/blind_predictions_frozen.json
    label: SHA-256 frozen pre-unblinding predictions for the 40-field independent-generator synthetic challenge.
  - path: findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/modeling_experiment.json
    label: SHA-256 sealed modeling-experiment/v1 bundle for lead UDG WALLABY J131256-181446 passing the modeling audit gate with 0 vetoes.
  data_inputs: ASKAP WALLABY PDR1 (711) + PDR2 (3,454) catalogs and CADC HI spectra, DECam LS-DR10 South g,r,z FITS cutouts (0.786 and 0.262 arcsec/px) and Tractor catalogs, Pan-STARRS1 DR2 g,r,z cutouts, AllWISE W3 12 um cirrus maps, VizieR (HyperLEDA, GLADE+, AllWISE, Gaia DR3, SkyMapper DR4, NVSS/RACS/VLASS), SGA-2020, HECATE v1.1, 2MRS, SIMBAD, NED, SMUDGes V, Tanoglidis+21, Greco+18.
credit:
  observed_by: ASKAP WALLABY Pilot Survey DR1 & DR2 (Westmeier et al. 2022; Murugeshan et al. 2024), DESI Legacy Imaging Surveys DR10 South, Pan-STARRS1 DR2, AllWISE
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ASKAP WALLABY DR1+DR2 x DECam LS-DR10 South x Pan-STARRS1 DR2
  release: WALLABY PDR1 (711) & PDR2 (3,454 sources; NGC 5044 TR1/TR2/TR3, Hydra, NGC 4636), DECam LS-DR10 South, Pan-STARRS1 DR2, AllWISE
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: SGA-2020, HECATE v1.1, 2MRS, HyperLEDA PGC, GLADE+, SMUDGes V, Tanoglidis+21 DES LSBG, Greco+18 HSC LSBG, SIMBAD, NED, OpenAlex, arXiv, Gaia DR3, AllWISE, NVSS/RACS/VLASS, and prior HI dark-galaxy/UDG exclusions (>10 arcmin)
  result: All 4 promoted UDGs and open lead J134401-240935 are 57.6-84.7 arcmin clear of all prior HI/UDG targets, have 0 SIMBAD (<45 arcsec), 0 HyperLEDA/GLADE+/SGA/HECATE/2MRS/SMUDGes/DES-LSBG/Greco+18 entries, 0 NED galaxies (<35 arcsec), 0 OpenAlex/arXiv hits, and 0 3D spectroscopic neighbors within 20 arcmin / 500 km/s. Uncataloged AllWISE point entries (W1=16.50, 17.47) within 0.72 and 0.42 arcsec of J131256-181446 and J133424-141834 optical centroids confirm MIR light.
---

## Evidence

Deduplicating `3,454` raw ASKAP WALLABY DR1+DR2 detections (`30"`, `50 km/s`) yields `2,413` unique sources: `2,098` in the Southern Hemisphere (`Dec < 0 deg`, `v_hel > 500 km/s`), `1,751` at `|b| > 20 deg`, and `1,440` passing HI quality (`qflag = 0`, `rel >= 0.70`, `SNR >= 4`). Excluding `127` sources within `10'` of prior HI/UDG targets leaves `1,313`; six-catalog cross-matching leaves `343` unmatched sources, and PS1 + LS-DR10 Tractor screening isolates `114` faint/isolated candidates (`74` with `g+r` DECam coverage).

With single-band compact masking and 36-aperture correlated-sky noise scaling (`f_corr`), we fit five continuous 2D models (`M0` dark sky, `M1` diffuse Sersic UDG, `M2` compact/HSB dwarf, `M3` tidal bridge, `M4` cirrus / external star wing) on `g` and `r` independently and evaluate frozen-geometry held-out transfer (`g -> r`, `r -> g`, `g -> z`). All `17` sentinel-corruption checks (`+1e9` withheld band) yield `0.0` leakage. On `24` southern real-sky controls, recovery is `11/12` (`91.7%`) SMUDGes UDGs vs `0/12` impostors (`4` blank, `3` cirrus, `3` star halos, `2` Venhola+18 compact dwarfs; `AUC = 1.000`). On a `40`-field blinded independent-generator challenge (frozen before unblinding), recovery is `6/6` bright UDGs and `11/20` overall with `0/20` hard-impostor FPs (`AUC = 0.720`; `0.806` excluding `mu_0 ~ 28`; `fpr_gap = 0.000`).

Deep visual, CADC 21-cm spectral, Pan-STARRS1 DR2, AllWISE W3, and multi-epoch vetting of all `15` finalists (`9` Class A, `6` Class B) promotes `4` dual-facility isolated HI-bearing UDGs, demotes `2` Class A leads and `1` TR1-only dark lead, and vetoes `8`. Cross-matching NGC 5044 `TR1` (`278` detections) against deeper `TR3` yields `232/278` (`83.5%`) re-detection while `46` (`16.5%`) vanish—and **`6/6` initial dark-halo candidates came from that TR1-only vanished subset**.

## Measured

### Promoted Class A — Four Isolated WALLABY DR2 HI-Bearing UDGs (`6/6` Perturbation-Invariant)

| Target (`WALLABY`) | Opt RA, Dec (Epoch) | `D`/`W50`/`log M_HI` | LS OOS (`g->r,r->g,g->z`) | `dpos` / PS1 (`g,r`) | `r_eff` (`"`,kpc) | `mu_0,g0`/`(g-r)_0` | `M_HI/L_g` / BTFR / Iso |
|---|---|---|---:|---:|---|---:|---|
| **`J131256-181446`** | `198.2356,-18.2449` (`TR2+TR3`) | `107.9`/`167.1`/`9.24` | `47.9,48.4,28.9` | `0.06"` / `17.9,24.4` | `10.7"` (`5.61`) | `24.23`/`+0.38` | `2.97` / `+0.067` / `894 kpc` |
| **`J133424-141834`** | `203.6007,-14.3110` (`TR3`) | `93.0`/`29.2`/`8.97` | `103.2,50.1,36.3` | `0.29"` / `5.9,24.8` | `7.7"` (`3.46`) | `24.59`/`+0.50` | `2.63` / face-on / `557 kpc` |
| **`J130837-155227`** | `197.1548,-15.8739` (`TR2+TR3`) | `174.9`/`29.7`/`9.37` | `16.5,27.1,12.3` | `0.79"` / `8.8,5.0` | `5.8"` (`4.96`) | `25.22`/`+0.39` | `4.77` / face-on / `1,045 kpc` |
| **`J130914-183640`** | `197.3083,-18.6082` (`TR2+TR3`) | `247.0`/`125.1`/`9.63` | `29.2,22.5,12.7` | `0.13"` / `7.3,10.3` | `5.5"` (`6.62`) | `24.46`/`+0.27` | `3.45` / `+0.276` / `1,657 kpc` |

### Unconfirmed Open Lead — Sole Clean Dark TR1-Only Source (`0` Confirmed Dark Halos)

| Target (`WALLABY`) | HI RA, Dec (Epoch) | `D`/`W50`/`log M_HI` | HI (`SNR_pk,rel`) | LS OOS (`g->r,r->g`) | PS1 `10"` (`g,r`) | `mu_0,50%` (`10"`) | `M_HI/L_g` (`10"`) / Iso |
|---|---|---|---:|---:|---:|---:|---|
| **`J134401-240935`** | `206.0047,-24.1598` (`TR1-only`) | `124.6`/`80.3`/`9.22` | `4.92,0.919` | `2.34,2.51` | `-0.40,-0.04` | `26.90` | `>27.6` / `606 kpc` |

## Inferred

WALLABY DR2's `30"` resolution isolates gas-rich giant UDGs missed by galaxy catalogs (`r_eff = 3.46-6.62 kpc`, `mu_0,g0 = 24.23-25.22`, `M_HI/L_g = 2.6-4.8`). Inclined anchor `J131256-181446` (`i = 66.8 deg`, `W_50 = 167 km/s`) lies directly on the McGaugh/Lelli Baryonic Tully-Fisher Relation (`+0.067 dex`), and `J130914-183640` (`i = 39.2 deg`) within `+0.276 dex`. Conversely, the TR1-to-TR3 audit shows that pilot single-epoch dark-halo candidates are dominated by unreproducible `TR1` noise peaks, tile edges, or faint red counterparts, yielding zero confirmed dark galaxies in WALLABY DR1+DR2.

## Confidence

High confidence in all four Class A UDGs: every object passes bidirectional LS-DR10 (`16.5-103.2 sigma`) and `g -> z` (`12.3-36.3 sigma`) transfer (`dpos = 0.06"-0.79"`), independent PS1 DR2 confirmation (`4.95-24.8 sigma`), `6/6` perturbation stress tests (`0` reversals; `0` baseline bound hits), `0.0` leakage, and 2-radius core concealment (`0.75-1.0 r_eff` flux ratios `0.73-1.05`; outer `> 1 r_eff` wings `9.2-35.9 sigma`; audit `pass`, `0` vetoes). Three (`J131256`, `J130837`, `J130914`) repeat in `TR2+TR3`; `J133424` lies north of `TR1/TR2` with a sharp `14.5 mJy` `TR3` line. Only open-lead confidence for `J134401-240935` because its `TR1` line (`snr_flux = 4.33`) did not reappear near `TR3`'s SE edge.

## Left out

- **Demoted Class A (2):** `J131352-204405` (`39 Mpc` LSB touching a saturated star bleed trail); `J134059-191452` (`5/6` perturbations, hits `n_min = 0.30`).
- **Hard vetoes (8):** `J131011-112257` (`23.3"` off-beam irregular pair), `J133236-225242` (`4/6` pert, compact bulge), `J134303-195001` (luminous spiral + W3 cirrus), and `5` TR1-only dark clouds: `J134749-221757` (`0.00 deg` tile edge, `rms = 7.73 mJy`), `J133601-231252` & `J132738-233323` (vanished inside `TR3` interior), `J132922-233204` (`g->z = 6.1 sigma` + GALEX UV), and `J134625-245801` (in-beam compact source + z-band spike).
- **Caveat:** `J130914-183640` sits at `14.9"` (on the `15"` beam half-power rim) at `247 Mpc`.

## Open questions

- **MeerKAT / Parkes UWL 21-cm follow-up** on `WALLABY J134401-240935` (`124.6 Mpc`, `mu_0,50% = 26.90`) will test whether its `TR1` signal is a genuine dark cloud or pilot noise.
- **Optical spectroscopy** on the four promoted UDGs will verify redshift locks and resolve face-on inclinations.

## Reproduce

Run the pure-stdlib offline verification script:

```bash
python3 findings/code/wallaby-dr2-lsdr10-south-hi-udgs-and-dark-audit/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
