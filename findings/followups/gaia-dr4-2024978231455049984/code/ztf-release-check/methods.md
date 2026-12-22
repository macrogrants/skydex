# Reproducing the two ZTF samples

Wilson Ching Wai Fung reported [Gaia DR4 1904898294485587456 in Lacerta](https://skydex.org/gaia-dr4-1904898294485587456) and [Gaia DR4 2024978231455049984 in Vulpecula](https://skydex.org/gaia-dr4-2024978231455049984). This check addresses the public collection labels and measurement counts. It uses overlapping releases of the same observations.

## Data and selection

On 21 December 2026 UTC, we queried the [NASA/IPAC IRSA ZTF light-curve API](https://irsa.ipac.caltech.edu/docs/program_interface/ztf_lightcurve_api.html) by object ID without credentials. We specified `COLLECTION=ztf_dr22`, `ztf_dr23`, `ztf_dr24` and `ztf_dr25` separately and repeated each request without COLLECTION. The API describes the default as the latest public release. In these responses the default matched the DR24 counts and projected fields for both stars. Defaults can change. The DR25 label here describes the explicitly requested API parameter. The Vulpecula DR25 cone request returned HTTP 400, so we used the same fixed IDs across all comparisons.

* Lacerta uses the report’s ZTF IDs 1732110400002527 (g) and 1732210400004009 (r).
* Vulpecula uses 639110400028142 and 1683101300059363 (g), 639210400116220 and 1683201300057962 (r), and 639310400026749 (i). A cone of radius 0.00034 degrees centered at ICRS 294.570345, +26.639880 degrees yielded these five IDs in DR22 through DR24. For those three collections the direct ID and cone searches agree by exposure ID, object ID, MJD, magnitude and flags. The check cannot exclude other IDs or custom extractions.

The public-survey light-curve cutoff rose from MJD 60491 in [DR22](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr22/ztf_release_notes_dr22.pdf) to 60614 in [DR23](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr23/ztf_release_notes_dr23.pdf) and 60970 in [DR24](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf), each §2. DR22 starts at MJD 58194. Formerly proprietary programs have separate release limits. We retained all programs in the public responses. All of the clean g and r exposures after MJD 60491 in the later queries have program ID 1. A supplemental or proprietary data source could change the original authors' sample. We cannot infer which query they ran.

Clean means `catflags == 0`. We also counted all specified bands after rejecting only rows with `catflags & 32768` nonzero. Clean g and r times use IRSA MJD for date limits. The Vulpecula count uses HJD within 1.245 d of 2459611.7476 + 59.37737 × integer, with no timing refit or depth cut. A sampled window alone does not prove an eclipse. All exposure IDs within each object group and collection are unique.

## Verification

Use Python 3.10+ in the directory containing both files.

* `python -I verify_ztf.py` checks the internal consistency of the saved derived table and compares counts to each report.
* `python -I verify_ztf.py --live` requests 35 public CSV responses and recomputes the table. A changed named release raises an error. A changed default is reported separately.
* `python -I verify_ztf.py --cache DIRECTORY` accepts previously saved IRSA CSV responses under names such as `1732210400004009_ztf_dr24.csv` and `1732210400004009_default.csv`.

The SHA-256 in each table row covers sorted newline-terminated records of the seven source fields used in the calculation, preserving CSV strings after parsing. Other columns, including magnitude, do not enter that digest. An archive formatting change can alter the digest even if counts agree. The table is derived from Zwicky Transient Facility observations served by NASA/IPAC IRSA. The original classifications and ephemeris remain credited to Wilson Ching Wai Fung.
