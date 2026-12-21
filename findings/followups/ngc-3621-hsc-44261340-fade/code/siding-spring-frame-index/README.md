# Siding Spring coverage of HSC 44261340

The [Skydex finding](https://skydex.org/ngc-3621-hsc-44261340-fade) gives the scientific context. James Guillochon identified candidate Siding Spring nights using the [Minor Planet Center (MPC) pointing files](https://docs.minorplanetcenter.net/mpc-ops-docs/data-and-services/pointing-data/). This comparison adds Caltech frame IDs and separates indexed times from dates with a footprint alone. All archive checks below refer to 20 December 2026 UTC.

## Run the checks

Run these commands from this directory with Python 3.9 or later. The first uses only the standard library and committed tables. The second also queries Caltech once. The last redraws the figure using Matplotlib and Pillow.

```sh
python3 audit.py
python3 audit.py --frames live
uv run --no-project --with matplotlib --with pillow python timeline.py
```

For the offline check, keep the sibling [MPC table](../catalina-crts-2007-2016/skycov_hits.csv) in place. The script uses only its 99 E12 rows. It compares exact UTC dates, counting each date once per list regardless of the number of pointings or frame IDs. The Arizona Schmidt observation listed under both CSS and 703 on 6 April 2008 is outside this E12 comparison.

## Get the Caltech table

Open the [direct HTML query](http://nunuku.caltech.edu/cgi-bin/getcsssiap.cgi?RA=169.553735&Dec=-32.828286&Rad=0.1&.submit=Submit) or enter J2000 RA 169.553735°, Dec −32.828286° and radius 0.1 arcmin in the [coverage form](http://nunuku.caltech.edu/cgi-bin/getcsssiap.cgi). Leave CSV output unchecked. The service returned field S33072, master frame 3033072. The names ending in `.arch.H` identify archive files. The service did not provide pixel downloads.

For a CSV export the link on the results page pointed to `nesssi.cacr.caltech.edu` and returned HTTP 404. Using the same generated path for that query on `nunuku.caltech.edu` worked. Both formats agreed row for row. Result links may expire. To check a newly downloaded file, run `python3 audit.py --frames download.csv`.

[frames.csv](frames.csv) retains Caltech's fields except the storage path and adds these columns.

- `date_utc` comes from the integer part of the Modified Julian Date (MJD), checked against each filename.
- `in_window` marks 10 June 2004 through 25 April 2009 inclusive. These endpoints prioritize an optical search. The fading date remains uncertain.
- `pilot` marks 9 and 16 February and 1 and 9 March 2008, plus 17 and 28 April 2009. The last date follows the April 25 ESO visit. These six dates span both ESO checks.
- `repeated_mjd` flags both members of each pair sharing an MJD. Distinct IDs at the same time may refer to the same exposure.
- `field_rows_at_mjd` counts rows in the partial Photcat sample at that time. Count by MJD before summing. A zero means the sample contains no match.

Keep the zeroes supplied by Caltech as missing values for image quality work. Ten rows have zero exposure time and pointing coordinates, and 45 rows have zero FWHM. The index cannot establish whether each file survives or whether the target lands on a usable pixel.

## Check the field timestamps

The [CSDR3 position search](http://nunuku.caltech.edu/cgi-bin/getcssconedb_release_imgN.cgi) used the same J2000 position and a 1.5 arcmin radius. The form settings were Photcat, no background image, HTML, long format and plots enabled. The HTML photometry table gives six columns. It ended with a row-limit warning after 2,999 measurements of 21 of the 27 listed objects. Other attempts returned incomplete pages. A fresh result may differ.

[field_times.csv](field_times.csv) gives the MJD and number of rows at each time. The script requires each Photcat time to match exactly one distinct frame MJD within 0.00001 day (0.864 seconds). All 271 times matched, including 160 of 202 distinct indexed times in the search window. These two products come from the same survey. A timestamp match shows that the catalog contains nearby measurements. It cannot establish a detection or a flux limit at the target.

To check a saved partial HTML response, run `python3 audit.py --photcat-html photcat.html`. To regenerate all three tables from the original inputs in a working copy, add `--frames download.csv --write`. The published counts provide regression checks. The script reports an error if they change. The [date table](dates.csv) records the counts and matching times for every date in either list.

## Sources

- Craig Vander Galien reported the fading source. [James Guillochon's analysis](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-catalina-crts-2007-2016) supplied the MPC comparison. The original MPC table is used by reference.
- Siding Spring Survey, Catalina Sky Survey and Catalina Real-Time Transient Survey at Caltech. See the [release](http://nesssi.cacr.caltech.edu/DataRelease/), [database schema](http://nesssi.cacr.caltech.edu/DataRelease/schema.html), [data policy](http://nesssi.cacr.caltech.edu/DataRelease/policy.html) and [Drake et al. 2009, ApJ 696, 870](https://doi.org/10.1088/0004-637X/696/1/870). NASA grant NNG05GF22G supported CSS and NSF grant AST-0909182 supported CRTS.

The SHA-256 digests below identify the exact local inputs used for the derived tables. Generated responses can change on subsequent visits.

```text
d64e7b5828fcb5f55c3bdf7de0673c8254d970a45f8a0eb93029f5c05a9f6be1  Caltech coverage CSV
3d6e582883846380712d5133d626b6ba886ea568634de20ce6a5862e38fad330  Photcat HTML
7d1132906cc50446763c029a78dea0ade80cddc699742b2d9ddf1aa0e3c853ed  skycov_hits.csv
```
