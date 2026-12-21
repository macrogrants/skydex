# Multi-band HST and multi-archive audit of HSC 85058936 (NGC 7250)

Companion data tables and reproduction script for the Skydex follow-up `multiband-hst-and-archive-audit` on `ngc-7250-hsc-85058936-fading`.

## Files

- `photometry.csv`: All 23 HST measurements (`F350LP` × 11, `F475X` × 1, `F555W` × 3, `F814W` × 4 single visits + 22.7 ks Oct 2023 4-visit ACS stack, and spike-subtracted `F160W` × 3).
- `archive_sweep.csv`: Complete multi-observatory archive coverage log (MAST HST & JWST PID 1995, Gemini, Keck KOA, CADC CFHT/UKIRT/Euclid/Subaru mirror, NAOJ SMOKA Subaru FOCAS/HSC/MOIRCS/IRCS, Spitzer/SPIRITS, ZTF/ALeRCE, Pan-STARRS1, CRTS, POSS-I/II).
- `audit.py`: Pure-Python (stdlib-only) script that recomputes the combined `F160W` flux, 74-day `F350LP` and `F555W` swings, `F475X` blue color limit, `F814W` fade depth, and dereddened 3-band RSG blackbody SED fits (`d = 19.8 Mpc`, MW `E(B−V) = 0.153`).

## Usage

Offline verification (no external packages or network access required):

```bash
python3 findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/audit.py
```

Optional live check (verifies HLA `fitscut` and tests whether NAOJ SMOKA has returned online):

```bash
python3 findings/followups/ngc-7250-hsc-85058936-fading/code/multiband-hst-and-archive-audit/audit.py --live
```

## Notes on HST photometry and pending SMOKA frames

1. **Diffraction-spike hygiene:** A 10th-mag foreground star (TYC 3203-450-1) casts a diffraction spike `1.1″` east in late-Sep/Oct 2013 Roll A visits and `0.65″` east in Nov/Dec 2013 Roll B and Oct 2015 visits, and is absent in Oct 2023 ACS. For `F160W`, the spike was removed via sub-pixel linear alignment and per-column quadratic radial profile subtraction prior to aperture photometry. All reference comparison stars were anchored strictly from the spike-free 2023 ACS stack.
2. **Subaru / NAOJ SMOKA recovery:** The CADC Subaru mirror indexes **`2014-07-31` Subaru/FOCAS** `B, V, R, I` 90 s exposures covering the exact target position (`FCSA00157671`, `FCSA00157673`, `FCSA00157675`, `FCSA00157677` + Chip 2 `FCSA00157678`; CADC obs IDs `FCSE00157671–85`). Raw FITS retrieval via CANFAR/SMOKA is blocked by NAOJ ADAC's temporary suspension of `smoka.nao.ac.jp` since `2026-12-01`. Once SMOKA returns, download the `I`-band frames (`FCSA00157677`/`78`) and query SMOKA for post-`2016-06-02` Subaru HSC (`i2`/`z`/`y`) and `2012–2026` MOIRCS/IRCS (`J/H/Ks`) imaging, which are not mirrored at CADC.
