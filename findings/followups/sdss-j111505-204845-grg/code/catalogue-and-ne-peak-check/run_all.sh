#!/bin/bash
# Order in which the scripts were run (2026-12-10 UTC). Needs python3 with astropy, astroquery, pyvo, numpy, scipy, requests.
# Run from a working directory that holds these scripts; outputs go to ./tables and ./data.
# MIRROR is a VizieR mirror host: CDS Strasbourg served a "page unavailable" fallback on the day, so vizier.idia.ac.za was used.
set -u
MIRROR=${MIRROR:-vizier.idia.ac.za}
mkdir -p tables/vizier_hits data
python3 00_datalab_schema.py
python3 01_vizier_discover.py "$MIRROR" > tables/vizier_discover.tsv
python3 02_lotss.py                       # LoTSS-DR3 cutouts + PyBDSF rows; reproduces the parent's 102" / 46" lobe peaks
python3 03_optical.py                     # DESI DR1, SDSS DR17 spectra; Legacy Surveys DR9/10/11 photo-z
python3 03b_sdss_photo_sparcl.py          # SPARCL endpoint returned 404 on the day (logged as failed)
python3 03c_skyserver.py                  # SDSS PhotoObj + Photoz at the NE peak
python3 04_vlass_fetch.py                 # CADC VLASS cutouts: FAILED on the day (CADC TAP/SIA unavailable)
python3 05_grg_catalogues.py "$MIRROR" grg_catalogues.txt tables/grg_catalogue_match.csv
python3 05_grg_catalogues.py "$MIRROR" grg_catalogues_extra.txt tables/grg_catalogue_match_extra.csv
python3 05_grg_catalogues.py "$MIRROR" survey_catalogues_cone_only.txt tables/survey_catalogue_cone.csv cone-only
python3 06_vizier_named_and_allsky.py "$MIRROR" grg_catalogues.txt
python3 06b_vizier_all.py "$MIRROR"
python3 07_radio_fetch.py                 # FIRST, NVSS (SkyView) and VLASS 1.2 (Legacy Surveys viewer)
python3 08_arxiv.py
# e-print source and journal tables are third-party files: keep each in its own directory and read them with python -I
#   data/arxiv_2611.13185/x/table1_grg_properties.tex   from https://export.arxiv.org/e-print/2611.13185v1
#   data/lao2026/t1_mrt.txt                             from https://content.cld.iop.org/journals/0067-0049/286/1/14/revision1/apjsae96aet1_mrt.txt
#   data/iop_ad5184/*.txt, data/iop_ae0b52/*.txt        MRT links on the article pages of doi:10.3847/1538-4365/ad5184 and /ae0b52
python3 -I 09_manik2026.py data/arxiv_2611.13185/x/table1_grg_properties.tex
python3 -I 09b_lao2026.py data/lao2026/t1_mrt.txt
python3 -I 09c_mrt_match.py tables/journal_mrt_match.csv data/iop_*/*.txt data/lao2026/t1_mrt.txt
python3 10_ned_simbad.py
python3 11_radio_measure.py
python3 12_ne_local_peaks.py
python3 13_radio_survey_catalogues.py "$MIRROR"
python3 14_derived.py
python3 15_cross_check.py
python3 16_chance_alignment.py
python3 17_figure.py                      # reviewer figure (figures/ne_peak_panels.png)
