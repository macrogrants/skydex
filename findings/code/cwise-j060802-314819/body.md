
## Evidence

Produced with AI assistance (Claude Code), under Tim Lantin's direction. Both objects are **candidates**: there is no spectrum and
no parallax for either.

**How they were found.** CatWISE2020 sources with total proper motion ≥ 0.15 arcsec/yr at ≥ 5σ, W1−W2 > 0.4, W2 S/N > 10 and
clean artefact flags were matched to VHS DR5. A source was kept if a point-like VHS J detection (J ≤ 19, J−W2 ≥ 1.8) lay within
1 arcsec of the CatWISE position moved to the VHS epoch, and no Gaia DR3 source lay within 1.5 arcsec. Motion was then tested
without WISE: against 2MASS (test A), against NOIRLab Source Catalog DR2 proper motions (test B), or against the displacement
between the VHS position and the NSC DR2 mean DECam position (test C). The rules were written to `CRITERIA.md` before any result
row was read; five later amendments (test C among them) are dated in that file and were applied to the control as well.
Footprint: 61 boxes covering Dec −60° to −30° and part of −70° to −60°, |b| > 15°, 5,408 deg² nominal, of which 4071 deg² has VHS DR5 coverage.

1. **Two independent motion measurements agree for each object.**
   - CWISE J060802.26−314819.8. WISE only (CatWISE2020, 2010–2018): μα* = +11 ± 51, μδ = −352 ± 59 mas/yr. VISTA + DECam only (VHS J 2017.19 and four
     DECam Y/z nights 2014.95–2016.96 from NSC DR2; no WISE data): μα* = +19 ± 41, μδ = -330 ± 41 mas/yr, χ² = 0.6 for 6 degrees of freedom. The
     DECam source sat 0.72 arcsec north of the VHS position in December 2014 and 0.10 arcsec north in December 2016. The
     AllWISE position (2010.5) is 2.36 ± 0.41 arcsec north of the VHS position; the CatWISE motion predicts 2.35 arcsec.
   - CWISE J133204.59−344018.1. WISE only: μα* = −283 ± 34, μδ = −61 ± 39 mas/yr. VISTA + DECam only (VHS J 2013.30 and one DECam z night 2017.29, two
     exposures): μα* = -302 ± 32, μδ = -79 ± 32 mas/yr. The DECam source is 1.25 arcsec from the VHS position after 4.0 years, 0.10 arcsec from where the CatWISE
     motion puts it. The AllWISE position (2010.5) is 0.94 ± 0.17 arcsec east of the VHS position; the CatWISE motion predicts
     0.79 arcsec. This object has only two non-WISE epochs, so its second measurement is a single displacement.
2. **Colours are those of T dwarfs.** J0608−3148: J = 17.92, J−Ks = −0.29 ± 0.23, W1−W2 = 1.45, J−W2 = 1.94, z(AB)−J = 3.5,
   i−z ≈ 3.0 (Legacy Surveys DR10 i = 24.5 at 3.5σ, z = 21.47). J1332−3440: J = 17.75, J−Ks = 0.68 ± 0.10, W1−W2 = 0.94,
   J−W2 = 2.11, z(AB)−J = 3.0, i−z = 3.3. Both are point sources in VHS (pStar 0.99) and in Legacy Surveys DR10 (type PSF).
3. **Images.** Each is an isolated point source in VHS J, DECam z and unWISE W2, with nothing in DSS2 red or 2MASS J
   (vetting sheets attached). No Gaia DR3 and no 2MASS source within 10 arcsec of either. For J1332−3440, Legacy Surveys DR10 lists
   a second, bluer source (z = 22.7, i−z = 0.8) 2.7 arcsec from the VHS position; it is 2 mag fainter in z and is not the
   moving source, but the T dwarf candidate passes within about 1.5 arcsec of it around 2021.
4. **Control (can fail).** Stage 4 was repeated on the same 642 stage-3 sources with the CatWISE motion vector reversed.
   Real vs control: test A (2MASS) 22 vs 0; test B (NSC proper motion) 63 vs 1; test C (VHS→DECam displacement) 60 vs 3;
   any test 88 vs 4. All four control passes are fainter than J = 18.2 with CatWISE motion S/N below 7. Because
   83 of the 88 confirmed sources are already published, the four expected false passes are a large fraction of
   the 5 unpublished ones: passing the pipeline is not enough on its own. The two objects claimed here are the unpublished
   ones with J < 18, T-dwarf colours, an AllWISE position on the track, and (for J0608−3148) DECam positions on several nights.
5. **Blind recovery of known objects.** Of the 88 confirmed sources, 83 match published L/T dwarfs or published
   candidates (UltracoolSheet, Backyard Worlds, DES lists), found without using those lists. Measured the other way: of
   63 UltracoolSheet objects of type L5 or later with μ ≥ 0.15 arcsec/yr, W2 ≤ 15.5 and no Gaia magnitude inside the
   covered area, 24 pass stages 1–3 and 20 are motion-confirmed (32%). The main loss was a selection
   error found through this test: CatWISE rows without an AllWISE association have an empty `cc_flags`, and the first pass
   dropped them; fast movers are the most affected. A second pass for those rows (amendment A5) was started on the same boxes and stopped after 5 of 61 when the catalogue service stopped accepting connections; its 8 stage-3 sources (all J > 18.4, none in the literature lists) were never motion-tested and are listed in pass2_stage3_untested.csv. The search is therefore far from complete, and a null in this
   area would not have been a strong statement.

## Measured

| Quantity | CWISE J060802.26−314819.8 | CWISE J133204.59−344018.1 | Source |
|---|---|---|---|
| VHS J position (ICRS) | 92.009373, −31.805629 at MJD 57824.120 | 203.019306, −34.671710 at MJD 56399.356 | VHS DR5 |
| CatWISE position (MJD 57170) | 92.0094246, −31.8055024 | 203.0191119, −34.6717191 | CatWISE2020 |
| W1, W2 | 17.436 ± 0.064, 15.985 ± 0.054 | 16.567 ± 0.036, 15.632 ± 0.046 | CatWISE2020 (motion fit) |
| J, Ks (Vega, aper3) | 17.924 ± 0.031, 18.22 ± 0.23 | 17.747 ± 0.035, 17.065 ± 0.094 | VHS DR5 |
| i, z (AB) | 24.49 (3.5σ), 21.47 | 24.01 (5.8σ), 20.75 | Legacy Surveys DR10 |
| z, Y (AB) | 21.39, 20.33 (PSF) | not covered | DES DR2 |
| Proper motion, WISE only | +11 ± 51, −352 ± 59 mas/yr | −283 ± 34, −61 ± 39 mas/yr | CatWISE2020 |
| Proper motion, VISTA + DECam | +19 ± 41, -330 ± 41 mas/yr | -302 ± 32, -79 ± 32 mas/yr | this work |
| Epochs in the VISTA + DECam fit | 5 positions, 5 nights, 2.24 yr | 3 positions, 2 nights, 3.99 yr | VHS DR5, NSC DR2 meas |
| AllWISE offset from VHS position | +0.23″ E, +2.36″ N (2010.5) | +0.94″ E, +0.27″ N (2010.5) | AllWISE |
| Galactic latitude | −22.5° | +27.5° | |
| VHS flags | jppErrBits 0 | jppErrBits 4096 | VHS DR5 |

Position errors used in the fits: 0.10 arcsec for VHS and the catalogue error plus 0.05 arcsec in quadrature for DECam, to
cover reference-frame differences. No parallax term is fitted.

## Inferred

- **Photometric types about T5 (T4.5–T5.5) and T2.5 (T2–T3)**, from the 15 nearest UltracoolSheet objects with parallaxes in
  the (W1−W2, J−W2) plane. These are not spectral types. Controls typed the same way: WISE J0241−3653 (T7) gives T7,
  CWISE J1229−3659 (photometric T0 in Schneider et al. 2026) gives T0, SIMP J1132−3809 (L8 pec) gives L5.
- **Photometric distances about 46 pc (44–64) and 52 pc (45–66)**, from the median absolute W2 of the same neighbours. An
  unresolved binary would be farther.
- **Tangential velocities about 75 and 70 km/s** at those distances, on the high side for the thin disk.

## Confidence

Judgment call, not computed. High that both are real, moving, T-type sources: each has two motion measurements that share no
data and agree within 1σ, plus an AllWISE position on the track. Higher for J0608−3148 (DECam positions on four nights) than
for J1332−3440 (one DECam night). Moderate on the photometric types and distances. On novelty: moderate to high; see the
known-object check and its gaps. Backyard Worlds volunteers work through the same WISE data, and an unpublished list could
contain either object.

## Left out

- 83 motion-confirmed sources that are already published (UltracoolSheet, Schneider et al. 2026, Dal Ponte et al.
  2023 and others) are not claimed. They are listed in `stage4_lit.csv`.
- Three other unpublished sources passed the motion test and are **not claimed**: CWISE J132440.38−451421.5 (J = 18.95,
  L-type colours, DECam motion +79 ± 16, −130 ± 16 mas/yr on 7 nights, but blended in WISE), CWISE J104611.03−401648.6
  (J = 18.61, two epochs only) and CWISE J151116.36−304834.7 (J = 18.88, J−Ks = 2.55, very red; three epochs, AllWISE position
  only partly on the track). All three sit in the J > 18.2 regime where the control passes occur.
- 33 stage-3 sources had no 2MASS or NSC counterpart and were never tested. Sources fainter than J = 19 in VHS,
  sources without a VHS J detection and sources with a Gaia source within 1.5 arcsec were excluded by design.
- The Dec > −30° boxes were planned and not run (time box, slow archive services).

## Open questions

- Near-infrared spectra to confirm the T types; J0608−3148 is also listed as a photometric z ≈ 6 quasar candidate, which a
  spectrum would settle directly (the proper motion already argues against it).
- A third non-WISE epoch for J1332−3440.
- Parallaxes, to replace the photometric distances.
- Whether either object is in an unpublished Backyard Worlds list.

## Reproduce

Code and result tables are in `findings/code/cwise-j060802-314819/`. `01_fetch.py` runs stages 1–3 box by box (IRSA TAP for
CatWISE2020, NOIRLab Astro Data Lab for VHS DR5 and Gaia DR3); `run_post.sh` then runs the motion tests with the control,
the literature match and the SIMBAD cones. `05_recover.py`, `04_coverage.py`, `12_astrom.py` and `13_phot.py` give the
recovery, coverage, astrometric fits and photometric types. The literature tables themselves (about 60 MB) are not committed;
`litlists.py` names them. Accessed 2026-12-10 UTC.

## Corrections

None yet.
