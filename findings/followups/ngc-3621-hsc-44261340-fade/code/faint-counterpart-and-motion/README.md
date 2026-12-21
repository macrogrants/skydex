# Reproduce the HSC 44261340 measurements

Read the [methods and results](methods.md) for the assumptions, figures and limits. Run these commands from the root of a Skydex checkout.

## Check the reported numbers offline

```sh
python3 findings/followups/ngc-3621-hsc-44261340-fade/code/faint-counterpart-and-motion/check.py
```

This uses only standard Python and the tables in this directory. It prints the Hubble retention and peak location, Kₛ exposure splits, Webb exposure counts, artificial-source results and Spitzer controls.

In [injections.csv](injections.csv), select the sky rows. Each band has its own coverage cut. Blank values mark excluded patches. Positive scores favor the target over the northern neighbor. The suffixes `_t` and `_n` denote the position where the artificial source was added. The `alt_` columns repeat the test with a narrower profile. The tests on a given patch share the same sky and random offset.

## Rebuild from archive products

Use a system with gzip and symbolic links. Allow space for about 5.7 GB of uncompressed images plus temporary files and outputs. Use fresh output directories on the first run.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
code=findings/followups/ngc-3621-hsc-44261340-fade/code
python -m pip install -r "$code/multiband-fade-and-dust-models/requirements.txt"
python "$code/multiband-fade-and-dust-models/run.py" --fetch
python "$code/faint-counterpart-and-motion/reduce.py" --fetch
```

The [earlier reduction](../multiband-fade-and-dust-models/inputs.csv) prepares 130 FITS files and reference products in `ngc3621-work`. The second command reuses those files, fetches [66 more products](extra.csv), verifies the SHA-256 checksums of uncompressed images and writes results to `counterpart-work`. The [2MASS reference table](twomass.csv) is included. Use `--prior` to point the second command at an existing baseline directory and `--work-dir` to change its output directory. Omit `--fetch` when all inputs are present.

The reduction produces tables, per-stage logs, PNG figures, the complete `injected.csv` and its compact version `injections.csv`. See [the companion model analysis](../dust-survival-predictions/README.md) to explore possible interpretations.
