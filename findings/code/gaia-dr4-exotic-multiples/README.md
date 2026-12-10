# Verification Bundle: Exotic Higher-Order Stellar Multiples in Gaia DR4

Compact verification tables and consistency check accompanying `findings/gaia-dr4-exotic-multiples.md`.

## Quick Verification

```bash
python3 findings/code/gaia-dr4-exotic-multiples/verify_summary.py
```

## Full Reproduction Pipeline

The complete pipeline, blind referee reports (`VERDICT: ACCEPT`), `08_build_ranked_and_figures.py`, all 24 intermediate stages, raw vetted Gaia DR4 / VizieR subsets, and publication figures (`fig1_hierarchy_mobile_diagrams.png`, `fig2_controls_and_isolation.png`) live in the standalone public repository:

- **Repository:** https://github.com/rpinho/exotic-star-multiples-2026 (`commit 49adc41e30ea81f6838437fd1dfe71653bcff508`)

## Attribution

All orbital, eclipsing-binary, acceleration/jerk, mass, and spurious-signal inputs originate from **Gaia DR4 (ESA/DPAC)**:

> This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.
