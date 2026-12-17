# Reproducing roman-lmc-rr-lyrae-eight-filter-pl

Run from this folder with Python 3 (numpy, pandas, astropy, pyarrow, matplotlib).

1. `variables.parquet` and `lc1018.parquet`: the variable list and the program 1018 F146 light curves from the public Hugging Face dataset vishnu597/roman-wfi-lmc-timeseries-variables.
2. `python3 l4index.py l4_index.parquet` lists the public L4 per-exposure catalogs of programs 1006 and 1008 (s3://stpubdata/roman/public/, anonymous HTTPS); `python3 extract.py l4_index.parquet targets.parquet phot_other` pulls PSF fluxes for the target stars (save the result as `phot_other.parquet`).
3. `python3 rrl2.py` searches periods from Roman data alone and fits the 8-filter templates (`rrl_fit.parquet`; copy the first clean sample to `rrl_v1.parquet`).
4. `sh fetch_crossmatch.sh`, then `python3 xmatch.py` and `python3 compare.py`: OGLE-IV and Gaia DR3 cross-match and period comparison.
5. `python3 refit_ogle.py` refits at OGLE-IV periods; `python3 pl3.py` builds the clean sample and all PL fits (`pl_fits_v2.csv`, the same numbers as `pl_relations.csv`).
6. `python3 controls.py` runs the shuffled-period null, split halves and cut-sensitivity scans (output in `controls.txt`); `python3 figs2.py` draws the figures.

Magnitudes are AB: 31.4 - 2.5 log10(flux / nJy). Large intermediate files are not included; every input is public.
