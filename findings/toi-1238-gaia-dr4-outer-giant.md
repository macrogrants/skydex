---
id: toi-1238-gaia-dr4-outer-giant
name: TOI-1238 d (candidate)
short_description: Joint CARMENES RV + Gaia DR4 astrometry supports a massive outer companion around TOI-1238; period and mass remain open.
claim: Joint fitting of 53 CARMENES VIS radial velocities and 81 Gaia DR4 along-scan transits supports an unseen massive outer companion. The ~8.3 yr, ~5.18 MJ fit reproduces, but explicit solutions out to 200 yr and ~15.55 MJ fit nearly equally well; the upper period and mass are not established.
claim_type: link
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Astrometry
  - Radial velocity
  - Extrasolar gaseous giant planets
moving: false
hunt: gaia-dr4-known-exoplanet-astrometry
discoverer: "Rishabh Rai (@ronniecurious)"
discovered_date: "2026-12-26"
status: candidate
viewer: figure
images:
  figure: findings/assets/toi-1238-gaia-dr4-outer-giant/independent_profile.webp
  figure_caption: "Independent joint-fit continuation using measurements reconstructed from the original Gaia DR4 archive and CARMENES Table B.2. Top: chi-square change relative to the 8.3 yr reference (blue line), original claimed interval (shaded), and original 38.3 yr exclusion (red cross). Bottom: mass along the demonstrated branch, crossing the conventional 13 MJ comparison. Not a globally exhaustive confidence region."
  survey: auto
  fov_arcsec: 36
coords:
  ra_deg: 201.38233114
  dec_deg: 68.83604226
identifiers:
  - TOI-1238
  - TIC 153951307
  - Gaia DR4 1685195530290375168
summary_rows:
  - label: Orbital period
    value: "8.3 yr reference; low-likelihood-penalty solutions from 5.70 to at least 200 yr; upper bound not established"
  - label: Companion mass
    value: "5.18 MJ at 8.3 yr; 14.68 MJ at 100 yr; 15.55 MJ at 200 yr; classification unresolved"
  - label: Inclination i
    value: "Near-edge-on solutions (~91-93 deg) on the demonstrated branch; mutual coplanarity not established"
  - label: Joint dchi2 vs null
    value: "1442.8 (AL +38.4, RV +1404.4; FoV0 +23.3, FoV1 +15.1)"
  - label: High-res imaging
    value: "8 ExoFOP-TESS visits, 0 companions (Gemini 'Alopeke dm=5.82 at 0.5 arcsec)"
reproduce:
  command: python3 findings/code/toi-1238-gaia-dr4-outer-giant/audit_profile.py
  files:
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/audit_profile.py
      label: Independent joint fit and continuation (recomputes branch from observations)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/independent_audit.md
      label: Detailed independent source provenance, counterexamples, assumptions and historical diagnostics
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/independent_counterexamples.csv
      label: Explicit independently cross-checked orbit examples from direct archive reconstruction
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/reproduce.py
      label: Historical verification of initial fit (its saved finite bounds are superseded)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_dr4_transits.csv
      label: 82 Gaia DR4 1D-AL epoch astrometry transits (81 clipped + 1 flagged outlier)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_carmenes_rvs.csv
      label: 53 public CARMENES VIS RVs from Gonzalez-Alvarez et al. (2022)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/toi1238_profile_likelihood.csv
      label: Historical initial fit profile (superseded bounds; preserved for transparency)
    - path: findings/code/toi-1238-gaia-dr4-outer-giant/summary.json
      label: Historical original summary and audits (superseded finite interval)
credit:
  observed_by: "ESA Gaia mission (DR4); CARMENES Consortium (Gonzalez-Alvarez et al. 2022); ExoFOP-TESS imaging contributors"
  measured_by: "Rishabh Rai (@ronniecurious)"
  found_by: "Rishabh Rai (@ronniecurious)"
data:
  survey: "Gaia DR4 Epoch Astrometry + CARMENES VIS"
  release: "Gaia DR4 (DATAMODEL_STANDARD); arXiv:2111.14602 Table B.2"
  usage_rules: "Public archival data (ESA Gaia Archive, arXiv, ExoFOP-TESS)"
known_check:
  date: "2026-12-26"
  sources:
    - "NASA Exoplanet Archive (ps / pscomppars)"
    - "Gaia DR4 nss_acceleration_astro, nss_two_body_orbit, GaiaExoplanetCandidates"
    - "ExoFOP-TESS (TIC 153951307, 8 imaging visits)"
    - "Skydex full repository (2,596 findings)"
    - "Literature (Gonzalez-Alvarez et al. 2022, A&A 658, A138)"
    - "CDS SIMBAD / VizieR (checked 2026-12-25/26: CDS_UNAVAILABLE_HTTP_404 / timeout)"
  result: "Not catalogued in NEA, Gaia DR4 nss_two_body_orbit/ASOI, or claimed on Skydex. Gonzalez-Alvarez et al. (2022) noted an unconfirmed CARMENES RV trend (P >= 600 d, M >= 2*sqrt(1-e^2) MJ) without an astrometric orbit. One prior Skydex submission (gaia-dr4-small-planet-cold-giant-architecture) excluded TOI-1238 via an automated <5 arcsec neighbor cut due to a faint unrelated background star at 2.75 arcsec (G=19.73, dG=+7.49, plx=-0.15 mas). CDS SIMBAD/VizieR was unavailable (HTTP 404 / timeout) on 2026-12-25 and 2026-12-26 UTC."
reported_to: "not yet"
---

## Plain-language summary

TOI-1238 is a nearby M dwarf with two transiting super-Earths. [González-Álvarez et al. (2022)](https://doi.org/10.1051/0004-6361/202142128) found a steep radial velocity drift suggesting an unseen outer companion. Joint fitting with Gaia DR4 astrometry supports a massive outer companion, but the earlier finite period and mass bounds are withdrawn after independent computational review.

## Methods

We fit 53 CARMENES VIS RVs and 81 Gaia DR4 AL transits, with assumed 6 m/s RV and 0.0258 mas AL jitter, fixed stellar mass 0.59 solar masses and distance 70.71 pc, and circular inner-planet terms. An AI-assisted audit independently retrieved the original [ESA epoch astrometry](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_astrometry/ssec_dm_epoch_astrometry.html) and Table B.2 RVs, reconstructed all 82 transits and 53 RVs, then performed randomized optimization and dense continuation preserving periastron time. The same outlier was identified independently. A separate numerical formulation re-evaluated the examples.

## Results

The 8.3 yr, 5.18 MJ solution reproduces (total chi-square ~97.19, improvement ~1442.8 over the no-companion null). However, we recover a low-penalty long-period branch:

| Period (yr) | Mass (MJ) | Eccentricity | Delta chi-square vs 8.3 yr |
| ---: | ---: | ---: | ---: |
| 38.3 | 12.59 | 0.730 | 0.46 |
| 100 | 14.68 | 0.854 | 0.67 |
| 200 | 15.55 | 0.907 | 0.76 |

The 100-yr solution remains near-equivalent with larger jitter, all 82 transits, or an astrometric refocus step. These are explicit counterexamples, not a global confidence region. The earlier 38.3-yr exclusion of ~25.1 is not supported under the compared model. The full receipts and historical diagnostics are in [the independent audit](code/toi-1238-gaia-dr4-outer-giant/independent_audit.md).

## Discussion

The companion remains a candidate; planetary and brown-dwarf masses are not distinguished. The near-edge-on branch does not establish mutual coplanarity. Correlated astrometric errors, stellar activity, physical priors, and a globally complete joint confidence region require further work. Additional independent RV epochs or astrometry may constrain the orbit. No confirmed discovery is claimed. This is AI-assisted computational review with ChatGPT, not independent human peer review.

## Corrections

- **2026-12-26:** Withdraw the original 6.2–30.1 yr and 3.2–11.9 MJ bounds and 38.3-yr exclusion, correct the RV source to Table B.2, clarify the jitter assumption and withdraw the mutual coplanarity inference. Preserve original files for provenance; updated figure and independent refit are supplied.
