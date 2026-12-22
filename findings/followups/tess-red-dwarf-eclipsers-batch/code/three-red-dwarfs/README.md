# Three checks on Fowdar's red-dwarf batch

Run `python3 -B replay.py` here (Python 3.10+, numpy, pandas, scipy). Astropy adds the LP 588-14 UTC conversion. No network is needed. See [LP timing and coverage](lp/LP.md) and [earlier work and search limits](known.md). To redraw the stacked LP profiles, run `figure.py` with matplotlib, Astropy and Pillow. It shifts the time origins in profiles.csv to the fitted deep ephemeris and the fixed TESS-SPOC trigger.

For TIC 233466569 and TIC 94917984, `prepare.py` fetches the three public inputs in [sources.json](sources.json) and regenerates ztf.csv and gaia.csv in the current directory. Alternatively pass a directory containing the three named inputs. Updated releases and ZIP timestamps can change the hashes. Use Astropy with the built-in ephemeris. The t columns give BJD (TDB) minus 2457000.

## TIC 233466569

Use the two Gaia DR4 sources in a 0.008° cone. Propagate tangent-plane positions linearly from 2017.5 to each observation. Match IRSA ZTF measurements to the nearer source within 1 arcsec, requiring catflags zero, finite magnitudes, 0 < magerr < 0.1 and >20 measurements per object ID. Subtract each ID's median magnitude. Pair N (1388863407004882432) with S (1388863200846451840) by exposure ID, MJD, field and filter. Convert northern HJD from UTC to TDB and add the solar barycentric correction. Night is floor(MJD − 0.5).

Fowdar's catalog gives epoch 1977.6215, period 0.51392 d, phases 0 and 0.497, duration H = 0.79 h. Contrast the median at absolute offset < H/4 with the median at offsets H to 2H. Positive means fainter in eclipse. Subtract S from N exposure by exposure before taking differential medians. For the matched test require both core and reference in the same night, cycle, filter and field. Collapse the contrasts by night before counting signs. This selects a small subset of nights.

The secondary weakens in late data at the published rounded period. Fit two triangles to northern data before MJD 59500 with a robust loss. Fit period, epoch, secondary phase, widths, depths and offset, then test later data with the same windows. The split and model were exploratory. This does not establish period evolution or rule out an unresolved blend.

## TIC 94917984

Use Gaia DR4 source 872560023937529984, epoch photometry with VALID_DATA=false, finite G flux and at least five G samples. Convert barycentric G times from TCB to TDB. Use Fowdar's epoch 2500.684, 1.03034 d period, phases 0 and 0.5 and 0.95 h duration. Compare ranks at the G visit time in the full window (±28.5 minutes) and its middle half (±14.25 minutes). Losses use each band's overall median. RP and BP are from the same transits and serve as consistency checks. No independent probability is assigned to the ranks.

For [phot_ccd_proc_flags](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html) inspect the nine AF slots (indices 1–9). Any bit 7 marks rejection of at least one CCD in constructing the source mean. It does not invalidate a whole visit. Excluding every visit with any such flag removes all core data. Bit 6 flags prefiltering for the mean. Separately excluding visits with any bit 6 leaves two primary core visits. Dropping any of bits 0–5 or 8 is a diagnostic sensitivity cut, not an ESA acceptance rule.

Data courtesy of NASA TESS, MAST, ESA Gaia and DPAC, ZTF and the NASA/IPAC Infrared Science Archive.
