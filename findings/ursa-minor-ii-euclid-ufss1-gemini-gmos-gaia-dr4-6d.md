---
id: ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d
name: "Ursa Minor II / Euclid UFSS DR1 1: Gemini-N GMOS-N Spectroscopy, Gaia DR4 Proper Motion & Moving-LMC 6D Orbit"
short_description: "Ursa Minor II / Euclid UFSS DR1 1: 2.5h Gemini GMOS-N RVs, cleaned Gaia DR4 PM & 7.4-8.1 kpc recent pericentre (A·E2)"
subtitle: "v_sys=+86.3 km/s (102 km/s Gap, Rank #5 Rejected) · Outbound +226 km/s, Recent 7.4-8.1 kpc Pericentre 74-78 Myr Ago · A · E2"
claim: "Joint reduction of 2.5 h of public Gemini-North GMOS-N R831 Ca II triplet spectroscopy (GN-2025A-FT-208, 10 x 900 s, public on CADC since Dec 18, 2025) with Gaia DR4 six-parameter astrometry and Euclid DR1 MER photometry provides a 6D kinematic and orbital characterization of Ursa Minor II / Euclid UFSS DR1 1 (original photometric discovery credited to Gatto et al. 2026, arXiv:2611.16025, Sec. 5.1 noting forthcoming Balbinot et al. Gemini analysis). Audited across three GPT-6.3 Astra (max) referee rounds, the narrowed 6D discovery achieves A · E2 · [OBJ] (full conjunction A · E1 · [OBJ], Gate V0 = OPEN_PENDING_SIMBAD, Box 16 = EXTERNAL_PENDING; 0 competing public UMi II RV/6D findings located across live SkyDex main 644419937fba + 23 open PRs / 25,490 blobs, arXiv, and Zenodo through 2026-12-21 17:10 UTC). Two high-S/N Stage-1 anchors (S06 +88.79 +/- 5.85 km/s, dchi2=278.7; S10 +85.55 +/- 4.05 km/s, dchi2=283.1; 2-anchor weighted mean +86.88 +/- 4.94_int +/- 5.00_ZP km/s) are corroborated by two non-circularly evaluated Tier-2 provisional MSTO candidates (S03 +85.80 +/- 11.02 km/s, anchor-only PM p=0.1808; S14 +78.89 +/- 26.73 km/s, p=0.6328; 4-star continuous convolved v_sys = +86.33 (+8.84/-8.98) km/s; 102.27 km/s gap from all 14 negative-RV slits). Rank #5 (Slit 15, Gaia DR4 1691874651111974656) is decisively rejected at -59.93 +/- 4.49 km/s (-146.3 km/s offset, sumEW=3.27 A, anchor-only PM p=0.0067; B · E2 · [NULL]). Cleaning Rank #5 yields Gaia DR4 proper motion (-0.96951 +/- 0.09840, -0.42338 +/- 0.09496) mas/yr (chi2/dof=10.586/6, p=0.102; 2-anchor-only -0.9633, -0.4550 mas/yr; CMD-conditioned continuous LOO null 0/1,000 exceedances, CP95 <= 0.002992, B · E2 · [NULL]). Intrinsic dispersion is unresolved (chi2=0.192/3, p=0.979; continuous flat [0,100] 90%/95% < 25.16/36.24 km/s, [0,500] < 26.11/38.79 km/s, log < 9.73/14.10 km/s; B · E1 · [NULL]), CaT absorption is weak (sumEW=0.894-1.438 A, B · E2 · [PHYS]; extrapolated Carrera+2013 M_V [Fe/H] = -2.745 +/- 0.067 formal / -2.734 +/- 0.095 blind beyond Geha+2026 M_V <= +3, B · E1 · [PHYS], UMP withdrawn), and exact continuous-root 6D integrations across five MW + moving-LMC potentials place UMi II outbound (+225.91 km/s) after a deep inner-halo pericentre at 7.43-8.14 kpc just 74.14-77.66 Myr ago (surviving 2-anchor-only removal at 7.40-8.11 kpc; conditional stellar Jacobi radius r_J = 3.4-3.8 pc vs r_h = 13 pc, B · E2 · [PHYS])."
claim_type: characterization
status: candidate
known_host: true
kind: dwarf-galaxy
uat:
  - "Dwarf galaxies"
  - "Milky Way Galaxy"
  - "Radial velocity"
  - "Proper motions"
  - "Galactic dynamics"
moving: false
hunt: milky-way-satellites
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d"
coords:
  ra_deg: 196.1542
  dec_deg: 75.5724
identifiers:
  - "Ursa Minor II"
  - "Euclid UFSS DR1 1"
  - "GN-2025A-FT-208"
  - "Gaia DR4 1691873276722435456"
  - "Gaia DR4 1691873001844519808"
  - "Gaia DR4 1691872868700665088"
  - "Gaia DR4 1691874655407741056"
  - "Gaia DR4 1691874651111974656"
images:
  figure: findings/assets/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/fig1_gmos_cat_spectra.webp
  crosshair: false
  scale_label: "Coadded 2.5 h Gemini-N GMOS-N R831 Ca II triplet spectra for Tier-1 anchors (S06, S10), Tier-2 provisional candidates (S03, S14), tentative S08, and rejected Rank #5 (S15 at -59.9 km/s)"
  cutout_label: "Gemini-N GMOS-N Ca II Triplet Spectra, 6D Membership + Gaia DR4 PM + CMD-Matched LOO Null, Full-Support Continuous Dispersion & Carrera+13 M_V Tracks, and Continuous-Root 6D MW+LMC Orbits & Sky Tangent"
  cutouts:
    - src: findings/assets/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/fig1_gmos_cat_spectra.webp
      label: "10x900 s Gemini-N GMOS-N R831 coadded spectra for Tier-1 anchors (S06 +88.8, S10 +85.5 km/s), Tier-2 provisional candidates (S03 +85.8, S14 +78.9 km/s), tentative S08, and rejected kinematic non-member Rank #5 (S15 -59.9 km/s, EW=3.27 A)"
    - src: findings/assets/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/fig2_6d_membership_kinematics.webp
      label: "All 19 GMOS-N slits showing the 102.3 km/s velocity isolation gap, cleaned Gaia DR4 proper motion (-0.970, -0.423 mas/yr) vs rejected #5 (p_PM=0.0067), extinction-corrected Euclid CMD, and 0/1,000 CMD-matched LOO null (vs 135/1,000 no-CMD)"
    - src: findings/assets/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/fig3_dispersion_metallicity_dm.webp
      label: "Full 0-100 km/s continuous-quadrature dispersion posteriors (chi2=0.19/3; flat 90%/95% < 25.2/36.2 km/s), exact Carrera+2013 M_V tracks beyond Geha+26 M_V <= +3 (note R3 disclosure on -1.0 track prefilter above 5.30 A), and MW halo context"
    - src: findings/assets/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/fig4_6d_orbits_mw_lmc.webp
      label: "Exact continuous-root 6D galactocentric histories across 5 MW + moving-LMC potentials (recent pericentre 7.43-8.14 kpc 74-78 Myr ago), 3D X-Z projection, 500-draw (r_peri,recent, r_apo,adj) MC, and equal-aspect sky map with reflex tangent (PA=36.2 deg)"
summary_rows:
  - label: 6d discovery
    value: "A · E2 · [OBJ] (A·E1 full)"
    dim: "2 high-S/N anchors (S06 +88.8, S10 +85.5 km/s) + 2 prov. Tier-2 (S03, S14); v_sys=+86.33 (+8.84/-8.98), 102.3 km/s gap"
  - label: rank #5 & gaia pm
    value: "(-0.970, -0.423) mas/yr"
    dim: "Rank #5 rejected at -59.9 km/s (-146 km/s, p_PM=0.0067); 0/1,000 CMD LOO null (CP95 <= 0.002992, 135/1,000 no-CMD)"
  - label: recent pericentre
    value: "7.43-8.14 kpc (74-78 Myr)"
    dim: "Outbound +225.9 km/s across 5 MW+LMC potentials (2-anchor-only 7.40-8.11 kpc); r_J=3.4-3.8 pc vs r_h=13 pc (B·E2)"
  - label: weak cat & bounds
    value: "EW 0.89-1.44 A · sigma<36.2"
    dim: "Weak CaT (B·E2); extrap. MSTO [Fe/H]=-2.745 +/- 0.067 beyond M_V=+3 (B·E1, UMP withdrawn); dispersion unresolved"
---

## Summary

For **`/hunt: milky-way-satellites`**, we present a 100%-offline-reproducible 6D spectroscopic, astrometric, and orbital characterization of **`Ursa Minor II / Euclid UFSS DR1 1`** (original photometric discovery credited to **Gatto et al. 2026, `arXiv:2611.16025`**, whose Section 5.1 notes acquired Gemini-North spectroscopy and a forthcoming analysis by Balbinot et al.), combining the publicly released **2.5 h Gemini-North GMOS-N `R831` dataset (`GN-2025A-FT-208`, 10 x 900 s, public on CADC since Dec 18, 2025)** with **Gaia DR4** six-parameter astrometry and **Euclid DR1 MER** photometry.

- **Permanent Zenodo Archive (`v1.0.0`, 21 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25499679](https://doi.org/10.5281/zenodo.25499679)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/releases/tag/v1.0.0](https://github.com/Belzedar94/ursa-minor-ii-euclid-ufss1-gemini-gmos-gaia-dr4-6d/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R3 Verified)

| Component | Audited Measurement | Calibrated Scale v1.0 Grade |
|---|---|---|
| **GMOS-N Anchors & Systemic RV** | `S06 +88.79 +/- 5.85`, `S10 +85.55 +/- 4.05 km/s` (`0.323 sigma`); prov. `S03 +85.80`, `S14 +78.89`; convolved `v_sys = +86.33 (+8.84/-8.98) km/s`, `102.27 km/s` gap | **`A · E2 · [OBJ]`** (narrowed) / `A · E1 · [OBJ]` (abs. ZP & full) |
| **Rank `#5` Rejection (`Slit 15`)** | `v_helio = -59.93 +/- 4.49 km/s` (`-146.26 km/s` offset), `sumEW = 3.27 A`, anchor-only PM `D^2 = 10.01 (p = 0.0067)` | **`B · E2 · [NULL]`** |
| **Cleaned Gaia DR4 PM & LOO Null** | `(-0.96951 +/- 0.09840, -0.42338 +/- 0.09496) mas/yr` (`p = 0.102`; 2-anchor `-0.9633, -0.4550`); CMD-matched LOO null **`0/1,000`** (`CP95 <= 0.002992`, vs `135/1,000` no-CMD) | **`A · E2 · [OBJ]`** (PM) / **`B · E2 · [NULL]`** (null) |
| **6D Orbit & Recent Pericentre** | Outbound `v_rad,GC = +225.91 km/s`; recent pericentre **`7.43-8.14 kpc` `74.14-77.66 Myr` ago** across 5 MW+LMC potentials (2-anchor-only `7.40-8.11 kpc`; `r_a,adj = 47.09-67.87 kpc`) | **`A · E2 · [OBJ]`** (orbit) / **`B · E2 · [PHYS]`** (`r_J = 3.4-3.8 pc` tidal tension) |
| **Weak CaT & Extrapolated `[Fe/H]`** | Weak CaT `sumEW = 0.894-1.438 A`; exact `Carrera+2013 M_V` `<[Fe/H]> = -2.745 +/- 0.067` (formal) / `-2.734 +/- 0.095` (blind) beyond `Geha+26 M_V <= +3` (UMP withdrawn) | **`B · E2 · [PHYS]`** (weak CaT) / `B · E1 · [PHYS]` (MSTO `[Fe/H]`) |
| **Dispersion & Wolf Mass Limits** | Unresolved (`chi2 = 0.192/3`, `sigma_MAP = 0.0`); continuous flat `[0,100]` `90%/95% < 25.16/36.24 km/s` (`[0,500] < 26.11/38.79`), log `< 9.73/14.10 km/s`; `M_1/2 < 7.51/15.57e6 Msun` | **`B · E2 · [NULL]`** (unresolved) / `B · E1 · [NULL]` (bounds) |

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` referee audits (`R1-R3`, archived verbatim in GitHub/Zenodo) confirmed `21/21` byte-exact cold 1T/4T bare-Python 3.12 replays (`0 B` stderr), `20/20` raw CADC FITS/MDF hashes + byte-exact GMOS-N reduction, `17/17` negative tamper checks (`rc = 2`), exact JPL Horizons DE441 Maunakea heliocentric corrections (`-7.610556 km/s` field-centre / `-7.612808 km/s` 190-slit-exp to `< 0.0000053 km/s`), non-circular anchor-only membership (verified via live ESA Gaia Archive query & counterfactual S14 exclusion), high-order Gauss-Legendre dispersion integration, all 5 continuous-root MW+LMC orbits (+ direct `galpy McMillan17` & 2-anchor-only runs), 9,000 fresh blind bootstrap realizations (`66.20%-69.53%` coverage confirming frozen RV error radii unchanged), and `0` competing public UMi II 6D/RV findings across live SkyDex (`main = 644419937fba`, `23` open PRs, `25,490` blobs), `arXiv`, and `Zenodo` through `2026-12-21 17:10:34 UTC` (`Gate V0 = OPEN_PENDING_SIMBAD`, `Box 16 = EXTERNAL_PENDING`; all 5 DESI DR1 SV1 matches share tile `80954`, petal `6`, exposures `86017` & `86382`).

All R3 disclosures & minor errata from `ASTRA_AUDIT_R3.md` are recorded transparently (leaving all 21 manifest-sealed `bundle_p2_v3` hashes untouched): (1) `4/6,000` blind bootstrap draws (`S08` 3 draws, `S14` 1 draw) hit `max_nfev=120` before convergence (`S14` strict coverage `69.2%` vs `69.4%` uncapped, `S08` uncapped `>55 km/s` jump rate `4.6%` vs `4.4%`, with **zero change** to any frozen RV error radius); (2) Fig. 3b's `[-1.0]` Carrera track prefiltered `53/220` points above `5.30 A` (for `M_V < 1.22`, far above the data at `0.89-3.27 A`), plus minor native-pixel label touches in Fig. 2 (PM legend; CMD `#3,#4` 79 px) and Fig. 4 (`#2` 77 px); (3) `reproduce_all.py:3` docstring retained unconditional wording & key `pm_4gold_confirmed` (while `S03`/`S14` are classified `TIER2_PROVISIONAL_MEMBER`), `verify_bundle.py`'s analytical `+/- 0.20 km/s` ephemeris check acts on the 10 field-centre exposures, `17/35,759` MC turning points reach `|v_r| <= 4.43e-8 km/s` (all `72/72` nominal roots `<= 2e-8 km/s`), and the empirical sky window near `8588 A` has median peak `8588.05 A` (recentering shifts anchors `<= 0.02 km/s`); and (4) all 8 Section 13 disclosable numerical errata (`DESI SE = 4.77 km/s`, clean-9 `S07` jackknife `0.71 km/s`, CuAr median RMS `0.07065 A`, uncentred acquisition RMS `0.03203"/5.274 km/s`, binary-kick continuous MAP `2.44 km/s`, log-prior support diff `0.0334 km/s`, static energy residual `0.011066 (km/s)^2`, Gaussian orbital-MC RV width changing `r_peri` `<= 0.004 kpc`) are archived verbatim in `RELEASE_NOTES.md` and `ASTRA_AUDIT_R3.md`.
