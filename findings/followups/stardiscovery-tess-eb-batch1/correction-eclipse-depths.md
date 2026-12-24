---
parent: stardiscovery-tess-eb-batch1
id: correction-eclipse-depths
title: 'Correction: eclipse depths of 16 stars, and which star is eclipsed in four'
kind: correction
author: Danielius Stasiulis (@xndanius)
date: '2026-12-24'
summary: 'Depths of 16 of our eclipsing binaries were off, mostly because one TESS light curve had a wrong brightness scale; largest change 33% to about 50%. Periods stand. In Gaia DR3 1088049670029080832 the eclipses are not on the named star. Zenodo 10.5281/zenodo.25601534.'
repo: https://github.com/xndanius/star-discovery-catalogue/tree/4681b8f2e2df3aa236f3d35c0185dbd3f26896d3
---

## Findings
| No. | Gaia DR3 | Main eclipse, before (%) | Main eclipse, now (%) | Second, before (%) | Second, now (%) |
|---|---|---|---|---|---|
| 0007 | 3230157943120758784 | 2.5 | 3.6 ± 0.3 | - | - |
| 0008 | 5093360317138750848 | 3.7 | 5.7 ± 0.5 | - | - |
| 0009 | 2458601050174356608 | 1.6 | 2.3 ± 0.2 | - | - |
| 0010 | 2381879327811073408 | 4.1 | 3.0 ± 0.3 | 1.1 | 0.7 ± 0.2 |
| 0011 | 3233132740549182080 | 4.2 | 7.5 ± 0.6 | - | - |
| 0014 | 2260418855273395328 | 18.4 | 15 ± 2 | 5.9 | 4.3 ± 0.7 |
| 0015 | 1715620803736846848 | 4.3 | 5.6 ± 0.5 | 2.6 | 2.0 ± 0.3 |
| 0016 | 1072206772624577920 | 11.9 | 9 ± 1 | 11.8 | 8.6 ± 0.9 |
| 0018 | 6517499866796666624 | 33.3 | 50 (47-50) | 33.0 | 48 (45-50) |
| 0021 | 2384348487329939712 | 2.0 | 2.7 ± 0.2 | 0.65 | 1.0 ± 0.1 |
| 0024 | 3262262136462358784 | 16.0 | 24.5 ± 2 | 10.8 | 20 ± 1.5 |
| 0033 | 6185161546608438528 | 59.2 | 53 ± 4 | 45.6 | 38 ± 4 |
| 0050 | 2874147760357246592 | 5.4 | 8.1 ± 0.6 | 5.0 | 8.0 ± 0.6 |
| 0051 | 498878391511605632 | 4.9 | 3.8 ± 0.4 | - | - |
| 0055 | 898825299437623552 | 31.7 | 37 ± 4 | 28.9 | 34.5 ± 3 |
| 0058 | 312335626698302976 | 60.2 | 49 ± 4 | 37.3 | 30 ± 3 |

**Why.** Most of the first depths came from one of the two TGLC light curves of each star, the one made by fitting star images (PSF), usually from one or two TESS sectors. In single sectors its brightness scale is often off by about 20%. We measured every TESS visit we had on file in four light curves: both TGLC light curves and two of our own from the TESS images. One eclipse shape per star was fitted to all of them, with the blurring by the exposure time removed. Where Gaia DR4 or ZTF caught eclipses, we compared with them too. The overall brightness scale is good to about 7%. The periods stand. We found no real change of depth in any of these stars.

**What follows from it.** The companion of No. 0051 is about 1.1 times the size of Jupiter (before: 1.3). The depths of No. 0058 add up to about 79%, not 97%, so we no longer call its stars nearly equal in size.

**Which star is eclipsed.** For four entries the light we measure is a blend, and the eclipses probably do not belong to the bright star that we named. In ordinary pairs ZTF sees almost the same depth as TESS; in these four the eclipses are much shallower in green and red light.
- No. 0057 (Gaia DR3 1088049670029080832): **not the named star.** It stays steady in Gaia's sharp G images through 14 visits during eclipses, while Gaia's red channel, which takes in the surroundings, dims. The source is probably Gaia DR4 1088049670031227520, 0.39 arcsec away. We are not sure: it looks slightly too faint for the full depth. Our earlier remark that this star is too faint to make the eclipses is withdrawn. The depths of 3.7% and 2.8% stand.
- No. 0015 (Gaia DR3 1715620803736846848): very probably Gaia DR4 1715620808034114048, 0.34 arcsec away. That star was fainter at all three Gaia visits during eclipses, by about a quarter to nearly a half. The named star stays steady in Gaia's sharp images.
- No. 0008 (Gaia DR3 5093360317138750848): probably a close pair of small red stars. Gaia DR4 gives the named star a 625-day orbit with a companion of about 0.8 solar masses, which could be that pair. A planet is therefore unlikely, and we withdraw the companion size of at least 1.2 Jupiters. The period would be twice as long if the two red stars hide each other alike.
- No. 0050 (Gaia DR3 2874147760357246592): probably a redder, fainter pair beside a brighter third star. This rests on the colour of the eclipses and on Gaia's poor position fit; no separate star is seen.

This corrects the main entry and the pages of catalogue versions 3, 4, 5, 6-7 and 10. The corrected table is in the catalogue release named above (version 13).
