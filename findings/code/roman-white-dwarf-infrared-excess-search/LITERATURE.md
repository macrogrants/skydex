# What was checked, and where each published value was read

Every value below was read from a catalogue table or a query result saved by the scripts of this entry; the raw responses for the
individual objects are in `minor_tables.txt` (sections `literature/...`). Nothing is quoted from memory. Dates are UTC.

## Sample source
- Gentile Fusillo et al. 2021, "A catalogue of white dwarfs in Gaia EDR3": VizieR `J/MNRAS/508/3877/maincat`, queried in cones around every
  Roman pointing through the CfA VizieR mirror on 2026-12-11 (`06_wdcat.py`). Columns used: position, proper motion, parallax, G, BP, RP,
  P_WD, hydrogen-atmosphere Teff and log g, mean A_V, distance.
- SIMBAD object type `WD*` with a spectral type, whole sky, CfA mirror TAP, 2026-12-11 (`10_known.py`): 718 sample objects have a SIMBAD
  white dwarf entry; 74 SIMBAD white dwarfs inside the footprints have no catalogue row (rule S2 additions).

## Published lists matched to the whole sample by position (2026-12-11, `10_known.py`, `10b_known_match.py`, `10c_known_excess.py`)
Full tables downloaded from the CfA VizieR mirror; number of sample objects found in each (file `known_in_sample.csv`):

| VizieR table | title as given by VizieR | sample objects |
|---|---|---|
| J/MNRAS/417/1210 spec, phot | DA-white dwarfs from SDSS and UKIDSS (Girven+, 2011): spectroscopic and photometric samples | 14, 38 |
| J/MNRAS/417/1210 ire, posqso | the same: infrared-excess candidates, possible QSOs | 0, 0 |
| J/ApJ/902/127 table3, table4 | Bright Gaia white dwarfs with unWISE photometry (Xu+, 2020). table3 ("reliable unWISE photometry"): the excess column is blank for all 16 matches. table4 ("may have contaminated unWISE photometry"): WDJ190017.30+392235.25 (program 1087) and WDJ204812.91-191454.04 (program 1086, F106 only), which has a Roman catalogue source 0.81 arcsec away with 0.36 of its F106 flux in one exposure and is vetoed here by the neighbour rule | 16, 2 |
| J/ApJS/197/38 wired | The WIRED survey. II. (Debes+, 2011) | 1 (in the excluded program 1087) |
| J/A+A/688/A168 table1, table3 | Bright white dwarfs with IR excess (Madurga Favieres+, 2024). table1 (confirmed excess): none in the sample. table3 flags of the 74 matches: 68 "No Excess", 3 "Only Mag", 3 "Contaminated"; the six that are not "No Excess" are all in the excluded program 1087; 54 of the 74 are in program 1087, and 16 of the other 20 were searched here, none flagged | 0, 74 |
| J/A+A/707/A268 wdw7 | Gaia white dwarfs with infrared excess (Murillo-Ojeda+, 2026) | 0 |
| J/MNRAS/433/3398 | White dwarf main-sequence binaries (Rebassa-Mansergas+, 2013) | 0 |
| J/MNRAS/458/3808 | DR9-12 SDSS WDMS binaries (Rebassa-Mansergas+, 2016) | 0 |
| J/A+A/699/A153 | Gaia DR3 WD-MS parameters (Rebassa-Mansergas+, 2025) | 0 |
| J/MNRAS/477/4641 table1 | LAMOST DR5 White dwarf-main sequence binaries (Ren+, 2018) | 0 in the parent sample, 2 among the SIMBAD additions |
| J/A+A/570/A107 catalog | WDMS from LAMOST DR1 (Ren+, 2014) | 0 |
| J/MNRAS/424/1841 | SDSS-UKIDSS white dwarf-main sequence binaries (Liu+, 2012) | 0 |
| J/MNRAS/445/1331 | White-dwarf + main-sequence binaries in SDSS DR9 (Li+, 2014) | 0 |

`J/A+A/709/A114` was requested and the download failed: NOT CHECKED.

## The three objects passing the excess rule (SIMBAD bibliography and VizieR cones of 5 arcsec, 2026-12-12, `22_literature.py`)
- **WDJ170125.28+343530.59** = GALEX J170125.2+343530 in SIMBAD, object type `WD?`, no spectral type, four references: Girven et al. 2011,
  Gentile Fusillo et al. 2019 and 2021, Brown et al. 2022 (ELM Survey IX).
  - `J/ApJ/933/94/table1` (Brown et al. 2022), row J1701+3435: Teff = 17748 +/- 480 K, log g = 7.576 +/- 0.089, mass 0.412 +/- 0.035 Msun,
    spectroscopic distance 0.494 +/- 0.076 kpc, flags Pub = 0 and Bin = 0, Nbin = 0, Nrv = 0. No row in table2 (binary parameters).
    Column descriptions as given by VizieR: Pub "Previously published object (1)", Bin "Binary with an orbital solution (1=true)",
    Nrv "Number of radial velocity measurements for this star". The paper itself was not read.
  - `J/MNRAS/417/1210/phot` (Girven et al. 2011): present, photometric Teff 15000 K; the Y, J, H, K columns are empty, so it was not
    part of their UKIDSS infrared-excess test. Not in their `ire` table.
- **SDSS J134604.41+494957.3** = WDJ134604.42+494957.29, SIMBAD type `WD*`, spectral type DA, nine references.
  - `J/ApJS/204/5/table2` (Kleinman et al. 2013): DA, Teff = 33466 +/- 733 K, log g = 7.44 +/- 0.153, 0.468 +/- 0.046 Msun.
  - `J/MNRAS/486/2169/table3` (Kepler et al. 2019): Teff = 32784 +/- 257 K, log g = 7.360 +/- 0.052, radial velocity 69 +/- 18 km/s, 0.454 Msun.
  - `J/ApJ/901/93/table1` (Bedard et al. 2020): DA, pure H, Teff = 32281 +/- 414 K, log g = 7.40 +/- 0.09, 0.40 +/- 0.03 Msun. This is the
    temperature fixed in the two-component fit.
  - `J/MNRAS/417/1210/spec` and `phot` (Girven et al. 2011): present (Teff 32972 +/- 1123 K, log g 7.28 +/- 0.26); Y, J, H, K empty; not in `ire`.
  - `J/A+A/662/A40/hotsd` (Culpan et al. 2022, "Hot subdwarf stars studied with Gaia", table "Hot SD Gaia EDR3 catalogue"): has a row.
  - `J/ApJ/933/94` (Brown et al. 2022): no row.
- **WDJ202016.44-295304.53** = Gaia DR3 6797484455494720000 in SIMBAD, type `WD?`, one reference (Gentile Fusillo et al. 2021).

No SIMBAD reference of any of the three has a title about infrared excess, dust or a companion of that object. Titles only were read.

## Other objects named in the entry (SIMBAD within 30 arcsec, 2026-12-12, `20_dossier.py`)
- SDSS J165734.71+342652.3: SIMBAD `WD*`, spectral type `DA+M` (the control).
- GALEX J100117.5+020955: SIMBAD `WD*`, spectral type `DA+K` (the missed control).
- WDJ175546.66+644505.68, WDJ043550.76-614918.80, WDJ214937.02-432320.29, WDJ205531.49-192739.11, WDJ035423.05-490232.83,
  WDJ162126.95+553036.63: SIMBAD `WD?` under their Gaia DR3 names, no spectral type.
- Gaia DR3 1440791069146031104 (WDJ175656.16+650623.34): Skydex entry `roman-wd-m6-binary-1440791069146031104` by @MarceColl reports
  a white dwarf + M6 pair at 0.643 arcsec, position angle 76.3 deg; this search measures 0.64 arcsec and 76.7 deg for the neighbour.

## Archival infrared photometry (IRSA and ESO TAP, 6 arcsec cones, 2026-12-12; `followup_summary.json`)
2MASS point source catalogue: no source at any flagged object. AllWISE or CatWISE2020: a source within 1 arcsec of
WDJ170125.28+343530.59, SDSS J165734.71+342652.3, WDJ175546.66+644505.68, WDJ214937.02-432320.29, WDJ205531.49-192739.11 and
GALEX J100117.5+020955; none within 5 arcsec of SDSS J134604.41+494957.3. VHS (declination below 0 only): WDJ202016.44-295304.53,
WDJ214937.02-432320.29, WDJ205531.49-192739.11 and WDJ035423.05-490232.83 are detected. WISE magnitudes were recorded, not fitted.

## Not reachable or not done
The all-catalogue VizieR positional search (response ended prematurely, three objects); `J/A+A/709/A114` (download failed); the CDS main
VizieR and SIMBAD sites were not used (the CfA mirrors were; whether the mirrors are current was not verified); the two WFAU addresses
tried for UKIDSS DR11 and UHS DR3 returned HTTP 404; one test query each to the NOIRLab Data Lab TAP and the MAST Pan-STARRS TAP
returned a non-tabular answer and neither service was used; one test cone of Euclid Q1 at IRSA timed out; SDSS, DES, SkyMapper and
GALEX photometry not queried; SDSS spectra not opened; Gaia non-single-star tables and RUWE not checked (the Culpan et al. row above
carries RUWE = 1.006 for SDSS J134604.41+494957.3); no ADS or arXiv search for the individual objects; papers were not read beyond the
catalogue tables and SIMBAD titles above. All outside requests and their outcomes are in the query log kept with the working data.
