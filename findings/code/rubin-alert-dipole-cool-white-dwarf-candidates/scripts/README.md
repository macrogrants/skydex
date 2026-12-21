# Scripts for the 19 cool white dwarf candidates

These are the scripts behind the entry, with local paths removed. They need Python 3 with pandas and numpy, plus `curl` and `bash`. Every archive is queried over public TAP/HTTP, so no account is needed.

## Part 1: from alerts to candidates (run in an empty folder; writes `data/`)

1. `python3 fetch_alerts.py dipoles` downloads Rubin dipole detections from ALeRCE into `data/dip_all.csv`.
2. `python3 group.py` groups them by object and applies the refraction (DCR) test, writing `data/dcrfree3.csv`.
3. `python3 screen3.py` cross-matches each object with Gaia DR3/DR4, NSC DR2 and CatWISE2020, writing `data/screen3.csv`. This takes hours and saves progress, so it can be restarted.
4. `python3 select3.py` keeps independent movers and applies the white-dwarf cuts, writing `data/movers3.csv` and `data/wdcands3.csv`.
5. `python3 known3.py` checks the candidates against known-object catalogues, writing `data/known3.csv`.

The alert stream keeps growing. To repeat our cut, keep `MJD_MAX=61392` (the default, which is 2026-12-17).

## Part 2: final-check analysis (set `WD_WORK` to a folder; default `./work`)

Put `candidates-v3.csv` (included here) in `$WD_WORK`. Then run:

1. `python3 fetch_alerts.py candidates` writes `$WD_WORK/raw/alerce.csv`.
2. `python3 fetch.py` downloads Gaia DR3/DR4, CatWISE, NSC DR2 and PS1 data around each target into `$WD_WORK/raw/`. It uses `tap.sh`, which must stay next to it and be executable.
3. `python3 track.py` fits a proper-motion track per object, writing `tracks_summary.csv` and `tracks_members.csv`.
4. `python3 phot.py` combines the photometry, writing `phot.csv`. It also uses SDSS photometry from `sdss_all.csv` if that file is present.
5. `python3 wdfit.py` fits Teff and distance, writing `wdfit.csv`.

## What you must supply

`wdfit.py` needs the Montreal white dwarf cooling and synthetic-colour tables (Bergeron et al.), files `Table_Mass_0.6` and so on, in `$WD_WORK/models/`. Download them from https://www.astro.umontreal.ca/~bergeron/CoolingModels/ because they are not ours to redistribute.

## Notes

`candidates-v3.csv` lists all 19 reviewed candidates, W1 to W19. It includes W8, a known white dwarf (Dame et al. 2016) that we recovered blind, and W17, which is only "probable". Neither of those two is part of this entry.

We checked the scrubbed scripts on 2026-12-21. Part 2 reproduced our saved outputs exactly from cached inputs. On freshly downloaded alerts, it differed by less than 1 degree in motion angle and 25 K in Teff, because of newer alerts. `group.py` and `select3.py` reproduced our 308 refraction-free objects and the 15 objects that pass the white-dwarf cuts. Those 15 are W1 to W14 plus C, which was recovered blind. W15 to W19 are "tier 2" objects: they are white-dwarf-coloured but have only weak catalogued motions, so we added them by hand (the `extra` list in `known3.py`) and confirmed their motions with the track fits. D came from our first round. It is among the 308 objects but has no catalogued motion, so Part 1 alone does not select it.

The scripts were written with AI assistance (Anthropic Claude).
