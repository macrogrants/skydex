# Gaia DR4 2025509879656895616: code and results

Cleaned copy of the research files behind this finding. First reported as a dormant neutron-star candidate by B. Rush (Zenodo, 2026-12-02, doi:10.5281/zenodo.24752647); this entry is an independent confirmation.

| File | What it is |
| --- | --- |
| `research/reproduce.py` | Rebuilds every number from public data: Gaia DR4 TAP and data server, MIST isochrones, VizieR AllWISE, IRSA ZTF, MAST CAOM, CK04 models and SVO filters |
| `research/eafit.py` | Blind epoch-astrometry fitter, unchanged (SHA-256 `ea9e0d36c137dd906bdcc58d699021ec28a2170042a4c7193b4ac031dacae908`). The same file recovered Gaia BH1, BH2 and BH3 blind (`validation-bh123-results.json`) |
| `research/key-numbers.json` | All derived numbers (seed 20261209, 200,000 Monte Carlo draws, 200 bootstraps) |
| `research/plot-epoch-astrometry.csv` | 133 transits: time, phase, scan angle, along-scan signal, error, our and Gaia's orbit models, residual |
| `research/plot-model-rv.csv` | RV curves over one orbit: dark-companion prediction and Gaia's RVS-only orbit |
| `research/prior-check.json`, `research/prior_check.py` | Prior-report sweep of 2026-12-09 (Gaia tables, SIMBAD, VSX, arXiv, OpenAlex, Zenodo files). `prior_check.py` also reads the research repository's baseline lists (`--baseline`) |
| `research/fetch.sh` | Retry loop for the Gaia data server |

Rebuild:

```bash
python3 -I research/reproduce.py --cache <dir outside git> --out <out-dir> --nboot 200
```

The Gaia epoch astrometry used here (SHA-256 `df9af99831c115f4dc77cbc92eac659b1d446ec08b8582610d724de23ebf9667`) was downloaded on 2026-12-05; on 2026-12-09 the data server returned HTTP 500, so Gaia epoch RVs and photometry are not yet included. `reproduce.py` fits the epoch RVs (valid epochs only) once they can be downloaded.
