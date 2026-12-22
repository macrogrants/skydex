# TIC 10747609 | A revised period points to the brighter southern star

[Yuvraj Fowdar](https://skydex.org/tess-red-dwarf-eclipsers-batch) reported an eclipsing pair near a companion 2.4 arcsec away. His [catalogue](https://github.com/macrogrants/skydex/blob/main/findings/code/tess-red-dwarf-eclipsers-batch/catalog.csv) gives BTJD 3385.8993, period 5.98383 d, secondary phase 0.482 and duration 1.76 h. A multi-season TESS fit yields **5.98422745 d**, longer by 34.34 s per cycle. That difference accumulates to hours by the Gaia epochs.

Run `python -B replay.py` and `python -B challenge.py` with NumPy, pandas and SciPy. Optional `python -B reduce.py` uses Astropy and network access to rebuild the three CSVs in the current directory. The archive queries are in that script. Derived times use BJD (TDB) minus 2457000. Extra digits facilitate replay.

## TESS only

Use [NASA TESS via MAST TESScut](https://mast.stsci.edu/tesscut/) sectors 22, 23, 49, 50, 76 and 77. Sector 16's stamp lacks a usable stellar image. Use finite QUALITY-zero 7×7 images and project onto the sector median image after removing a sky plane. A 3×3 aperture with median border subtraction serves as a check. Keep ±7 h around catalogue predictions. To approximate a [target-specific time correction](https://doi.org/10.3847/1538-3881/ac09f1), replace the FFI TIMECORR with the projected Earth barycentric delay, neglecting spacecraft displacement. The original times give 5.98422910 d and select the same Gaia visits.

Fit cadence-averaged trapezoids and local linear baselines within each window. Require >5% loss, at least three samples within ±0.85 h, and at least three beyond 1.3 h on each side. Regress 23 primary and 19 secondary centers on integer cycle and sequence indicator. The primary epoch is **3385.899395** and secondary phase **0.482088**. Omit each two-sector season in turn and all omitted centers fall within 2.5 minutes. These are retrospective checks conditional on the selected cycles. Blended peak losses depend on extraction.

## Independent phase tests

[Gaia DR4](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html) G times are converted from barycentric TCB. Match visits within one second and compare each source to its own all-visit median. Five of 103 pairs lie within ±0.88 h of a TESS prediction. Positive numbers mean fainter.

| BTJD | Event | Offset, h | South 1511212525458984320 loss | North 1511212525458984448 loss |
|---:|:---|---:|---:|---:|
| 555.37601 | Primary | +0.389 | 10.51% | −0.88% |
| 654.02132 | Secondary | +0.695 | 2.92% | 1.43% |
| 699.00641 | Primary | +0.603 | 5.65% | −1.18% |
| 851.45233 | Secondary | −0.469 | 6.83% | −1.89% |
| 1034.12775 | Primary | +0.714 | 3.89% | −0.85% |

These are five of the six faintest southern visits among 114. The other extreme at BTJD 153.839 affects both stars. The five southern losses persist in all nine individual AF readings per visit and in Sky Mapper. These measurements share the same transits. Four visits have some AF values flagged as source-mean outliers (phot_ccd_proc_flags bit 7), including three with all nine flagged. Gaia retains these in epoch fluxes. Excluding every such visit would leave only one.

The median southern excess loss is 6.83 percentage points. Shift both windows together by one-minute steps over one period. Among 30 distinct five-pair selections sharing no visits with the original five the highest median is 0.64 points. Controls overlap each other and tests were chosen retrospectively. No false-alarm probability follows.

[ZTF](https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+212.3868152+50.0489647+0.004&FORMAT=CSV) field 758, zero flags, magerr <0.05, approximate HJD UTC to BJD TDB conversion, subtract each object's median and take nightly medians. All 17 nights within ±0.44 h of revised primaries are fainter (median +0.0898 mag), versus +0.0029 mag over 22 nights with the catalogue period. All 11 retained with chi <3 remain fainter. ZTF blends the pair.

**Interpretation.** Gaia strongly favors the brighter southern source as the origin of both eclipse sequences. The visits sample partial phases. Scan-dependent contamination and unresolved blends remain possible. Resolved eclipse photometry would test the assignment.
