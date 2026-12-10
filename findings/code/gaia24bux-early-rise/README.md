# Gaia24bux (AT 2024prp): inputs

All inputs are public archive extracts taken on 2026-12-09. Position used everywhere: RA 347.41816, Dec +62.48300 (J2000).

| File | Source | Query |
|---|---|---|
| `ztf_dr24_lightcurve.csv` | IRSA ZTF light-curve service, DR24 | `nph_light_curves?POS=CIRCLE 347.41816 62.48300 0.0007&BAD_CATFLAGS_MASK=32768&FORMAT=CSV`, columns trimmed. 6 object IDs in fields 831, 832 and 1862 |
| `ztf_neighbours_yearly.csv` | same service | `POS=CIRCLE 347.41816 62.48300 0.0167&BANDNAME=r`, target objects removed, clean points only, objects with at least 300 clean epochs, yearly medians |
| `neowise_single_exposure.csv` | IRSA TAP `neowiser_p1bs_psd` | cone 0.0008 deg on the position |
| `neowise_field_visits.csv` | IRSA TAP `neowiser_p1bs_psd` | cone 0.05 deg, `w2mpro BETWEEN 9.0 AND 12.5 AND qual_frame>0 AND cc_flags='0000'`; detections grouped into sources within 3 arcsec, sources with at least 150 detections and more than 6 arcsec from the target, per-visit medians |
| `ps1_detections.csv` | MAST Pan-STARRS1 DR2 API | `panstarrs/dr2/detection.csv?ra=347.41816&dec=62.48300&radius=0.0006`, columns obsTime, filterID, psfFlux, psfFluxErr |

`prep.py RAW_DIR` turns the raw query outputs into these CSVs. `analyze.py` rebuilds every quoted number from them and writes `results.json`. Both use the Python standard library only.

Clean ZTF point: `catflags == 0`, `chi < 2` and `|sharp| < 0.3`. In nebulous fields the catalogue sometimes records extended, badly fitted detections that are several magnitudes too bright; this cut removes them. For this object it keeps 1595 of 1671 epochs and does not change the yearly medians by more than a few hundredths of a magnitude.

Year convention: year = 2018 + (MJD - 58119) / 365.25. The Gaia alert time (2024-07-13 04:35 UT) is MJD 60504.19.

Added source:

| File | Source | Query |
|---|---|---|
| `alerce_ztf_alerts.csv` | ALeRCE ZTF broker API | `https://api.alerce.online/ztf/v1/objects/ZTF22abwvhlu/detections`; `magpsf_corr` is ALeRCE's apparent magnitude rebuilt from the reference and difference fluxes |
