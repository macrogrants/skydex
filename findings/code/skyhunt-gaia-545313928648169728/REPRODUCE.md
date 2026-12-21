# A candidate orbit for Gaia DR4 545313928648169728

Run `python3 reproduce.py` in this directory. The fit is offline. Tested with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1 (use SciPy 1.15 or later for weighted Lomb–Scargle). The printed parameters are numerical outputs, with more digits than the physical precision warrants.

## Rebuilding the measurement tables

Download [Gaia epoch astrometry](https://gea.esac.esa.int/data-server/data?RELEASE=Gaia%20DR4&ID=545313928648169728&RETRIEVAL_TYPE=EPOCH_ASTROMETRY&FORMAT=CSV&DATA_STRUCTURE=DATAMODEL_GAIA&LINKING_PARAMETER=SOURCE_ID) as `EPOCH_ASTROMETRY.dat` and [single-source radial velocities](https://gea.esac.esa.int/data-server/data?RELEASE=Gaia%20DR4&ID=545313928648169728&RETRIEVAL_TYPE=EPOCH_PARAMETERS_RVS_SINGLE&FORMAT=CSV&DATA_STRUCTURE=DATAMODEL_GAIA&LINKING_PARAMETER=SOURCE_ID) as `EPOCH_PARAMETERS_RVS_SINGLE.dat` into a scratch directory. From a separate empty directory, run `python3 /path/to/reduce.py /path/to/scratch` to recreate the two tables. Inputs retrieved December 20, 2026 PT.

- scan.csv contains 99 transits. Nine of 108 had no along-scan CCD positions used by AGIS. Neither blends nor multiple peaks were present. Within each transit, use inverse-variance weights on valid CCDs for the position, time and circular mean scan angle. Add the transit barycentric correction to the time. Both time columns use Gaia days relative to JD 2455197.5.
- velocity.csv uses 42 of 49 rows. Require a valid velocity, invalid reason zero, no assumed double lines and outlier status zero. Use the published barycentric velocity and uncertainty.
- For fitting, scale the scan errors by the square root of the within-transit reduced chi-square clipped to [1,16], then add 0.03 mas in quadrature. This treats transits as independent and cannot capture all calibration or scan correlations.

## Interpretation and controls

An initial sky-motion search selected a period near 414 days. The joint fit searches 360–445 days. It assumes that the light follows the star supplying the velocities. It refits the two position offsets, two proper motions, parallax and systemic velocity for each trial. The origin of phase is periastron. Use `((day - epoch_day) / days + mean_anomaly_rad / (2*pi)) % 1`. The orientation is a modeling convention. No companion mass is inferred.

The constant control has five astrometric parameters and a constant radial velocity. The annual control fixes the period at 365.25 days. Each of six consecutive intervals is held out once, with fresh fits on the rest. Report unweighted root-mean-square prediction errors pooled over individual measurements. The six velocity errors in the output show where the annual model wins. The period range was selected before these comparisons using the same source, so this is a consistency check after selection.

A separate floating-mean sinusoidal search uses velocities alone, 30,001 equally spaced frequencies over 2–2200 days, first with quoted errors and then with 5 km/s added in quadrature. A single noise draw at the actual cadence and a 250-day injection into it check the calculation. They do not estimate a false-alarm rate. All evidence comes from one mission.

## Catalog checks on December 20, 2026 PT

For the Gaia source ID, five TAP queries of the form `SELECT TOP 5 * FROM <table> WHERE source_id=545313928648169728` returned zero rows. The tables were gaiadr4.nss_two_body_orbit, gaiadr4.nss_two_body_orbit_supp, gaiadr4.rvs_two_body_orbit, gaiadr4.rv_combined_orbital_solutions and gaiadr3.nss_two_body_orbit. The DR4 source table returned the target. The next source in a 15 arcsecond DR4 search was about 14.7 arcseconds away and 6.2 magnitudes fainter in G. Unresolved light remains possible.

No matching report surfaced in the Skydex finding descriptions or available patches of 19 open proposals checked, SIMBAD within 7.2 arcseconds, OpenAlex or Zenodo queries for the source ID and aliases, or the ExoFOP TESS TOI and CTOI lists (TIC ID or within 20 arcseconds). The direct arXiv identifier query was rate limited. These checks cannot establish priority and may miss objects in tables or under other names.

## Credit

This work has made use of data from the European Space Agency (ESA) mission [Gaia](https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium ([DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium)). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.

Gaia Collaboration et al. (2016), *The Gaia mission*, and Gaia Collaboration et al. (2026), *Gaia Data Release 4: content and properties*. [ESA credits and references](https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/). Measurements credited to ESA/Gaia/DPAC.
